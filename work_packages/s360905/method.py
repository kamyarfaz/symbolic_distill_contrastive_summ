"""FLAN-T5 with a training-only per-dialogue projection head. See method_notes.md."""
from common import ASSETS, CFG, PKG, load, require, save, sha
from data import group, prefixed
import os
import random
import time
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from transformers import AutoTokenizer, T5ForConditionalGeneration
from safetensors.torch import load_file, save_file


def seed_all(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
    torch.set_num_threads(int(os.environ.get("PAIR_THREADS", "6")))


def get_device():
    name = os.environ.get("PAIR_DEVICE", "cuda:0" if torch.cuda.is_available() else "cpu")
    return torch.device(name)


def sync(device):
    if device.type == "cuda":
        torch.cuda.synchronize(device)


def peak(device, reset=False):
    if device.type != "cuda":
        return None
    sync(device)
    if reset:
        torch.cuda.reset_peak_memory_stats(device)
    return torch.cuda.max_memory_allocated(device)


def contrastive(z, temperature=1.0):
    """z = [B,6,D], ordered P0..P2,N0..N2. R is already removed."""
    require(z.ndim == 3 and z.shape[1] == 6 and temperature > 0, "Expected 3 positives and 3 negatives")
    unit = F.normalize(z.float(), dim=-1, eps=1e-8)
    cos = unit[:, :3] @ unit.transpose(1,2)
    same = torch.eye(3, 6, device=z.device, dtype=torch.bool)
    scaled = cos / temperature
    log_denom = torch.logsumexp(scaled.masked_fill(same, -torch.inf), dim=-1, keepdim=True)
    # Two distinct partners per anchor. Sum six terms before averaging dialogues.
    pair_losses = (log_denom - scaled[:, :, :3]).masked_fill(same[:, :3], 0.)
    return (pair_losses.sum((1,2)) / 6).mean()


def mean_pool(states, labels):
    valid = labels.ne(-100).unsqueeze(-1)
    return states.masked_fill(~valid, 0).sum(1) / valid.sum(1).clamp_min(1)


def scores_from_logits(logits, labels):
    valid = labels != -100
    selected = labels.masked_fill(~valid, 0).unsqueeze(-1)
    logp = F.log_softmax(logits.float(), -1).gather(-1, selected).squeeze(-1)
    return logp.masked_fill(~valid, 0).sum(-1) / valid.sum(-1).clamp_min(1)


def encode_targets(tokenizer, strings, training):
    kwargs = dict(max_length=CFG["target_limit"], truncation=True) if training else dict(truncation=False)
    batch = tokenizer(strings, padding=True, return_tensors="pt", **kwargs)
    return batch.input_ids.masked_fill(batch.attention_mask == 0, -100)


def collate(tokenizer, row, selected=None):
    """One dialogue per microbatch. A None selection yields the six E2 candidates."""
    enc = tokenizer(prefixed(row), truncation=True, max_length=CFG["source_limit"], return_tensors="pt")
    strings = group(row, selected) if selected is not None else row["pos"] + row["neg"]
    labels = encode_targets(tokenizer, strings, selected is not None)
    return enc.input_ids, enc.attention_mask, labels


class PairContrast(nn.Module):
    def __init__(self, backbone):
        super().__init__()
        self.t5 = backbone
        d = backbone.config.d_model
        self.project = nn.Sequential(nn.Linear(d, d), nn.Tanh(), nn.Linear(d, d))

    def states(self, source, mask, labels):
        # Reuse the encoder exactly once, with cross-attention masks for each target.
        original = self.t5.encoder(input_ids=source, attention_mask=mask, return_dict=True).last_hidden_state
        n = len(labels)
        decoder = self.t5.decoder(input_ids=self.t5.prepare_decoder_input_ids_from_labels(labels=labels),
                                  attention_mask=labels.ne(-100).long(),
                                  encoder_hidden_states=original.expand(n, -1, -1),
                                  encoder_attention_mask=mask.expand(n, -1),
                                  use_cache=False, return_dict=True)
        return decoder.last_hidden_state

    def logits(self, hidden):
        if self.t5.config.tie_word_embeddings:
            hidden = hidden * (self.t5.config.d_model ** -0.5)
        return self.t5.lm_head(hidden)

    def forward(self, source, mask, labels):
        require(labels.shape[0] == 7, "Need R + three P + three N")
        hidden = self.states(source, mask, labels)
        # Only R needs vocabulary logits during training.
        ce_sum = F.cross_entropy(self.logits(hidden[0]).float(), labels[0], ignore_index=-100, reduction="sum")
        z = self.project(mean_pool(hidden[1:], labels[1:]))
        return ce_sum, contrastive(z.unsqueeze(0), CFG["training"]["temperature"])

    @torch.no_grad()
    def stress(self, source, mask, labels):
        require(len(labels) == 6, "E2 needs all six teacher summaries")
        hidden = self.states(source, mask, labels)
        scores = scores_from_logits(self.logits(hidden), labels)
        z = F.normalize(self.project(mean_pool(hidden, labels)).float(), dim=-1, eps=1e-8)
        return scores.cpu().tolist(), (z @ z.T).cpu().tolist(), labels.ne(-100).sum(1).cpu().tolist()


def load_model(size, device, folder=None):
    public = PKG / "assets" / size
    if folder is None:
        asset = ASSETS["models"][size]
        require(sha(public / asset["weight_file"]) == asset["weight_sha256"], "Unexpected pretrained weights")
    else:
        verify_checkpoint(folder)
    tokenizer = AutoTokenizer.from_pretrained(str(public), local_files_only=True, use_fast=True)
    net = PairContrast(T5ForConditionalGeneration.from_pretrained(str(folder or public), local_files_only=True))
    if folder is not None:
        net.project.load_state_dict(load_file(str(folder / "projection.safetensors")))
    return net.to(device), tokenizer


def save_checkpoint(net, folder, step):
    folder.mkdir(parents=True, exist_ok=True)
    net.t5.save_pretrained(folder, safe_serialization=True)
    save_file(net.project.state_dict(), str(folder / "projection.safetensors"))
    d = net.t5.config.d_model
    save(folder / "projection.json", {"widths":[d,d,d], "activation":"tanh", "pool":"valid-token mean", "step":step})
    files = {f.name:sha(f) for f in folder.iterdir() if f.is_file() and f.name != "sha256.json"}
    save(folder / "sha256.json", files)
    return files


def verify_checkpoint(folder):
    expected = load(folder / "sha256.json")
    require({"model.safetensors", "projection.safetensors", "projection.json", "config.json"} <= set(expected),
            "Checkpoint incomplete")
    for name, value in expected.items():
        require(sha(folder / name) == value, f"Corrupted checkpoint {name}")
    return expected


def optimizer(net):
    cfg = CFG["training"]
    exempt, decay = [], []
    for name, param in net.named_parameters():
        (exempt if param.ndim == 1 or name.endswith("bias") else decay).append(param)
    return torch.optim.AdamW([{"params": decay, "weight_decay":cfg["weight_decay"]},
                              {"params": exempt, "weight_decay":0.0}], lr=cfg["lr"],
                             betas=tuple(cfg["betas"]), eps=cfg["eps"], foreach=False)


def update(net, opt, draws, tokenizer, device):
    cfg = CFG["training"]
    net.train()
    opt.zero_grad(set_to_none=True)
    batches = [collate(tokenizer, row, idx) for row,idx in draws]
    token_count = sum(int((labels[0] != -100).sum()) for _,_,labels in batches)
    stats = torch.zeros(2, device=device)
    for batch in batches:
        ce_sum, contrast = net(*(t.to(device) for t in batch))
        # Normalize CE over the entire effective batch, even though length varies.
        ce, cl = ce_sum / token_count, contrast / len(batches)
        (ce + cfg["alpha"] * cl).backward()
        stats += torch.stack([ce.detach(),cl.detach()])
    grad_norm = torch.nn.utils.clip_grad_norm_(net.parameters(), cfg["gradient_clip"], error_if_nonfinite=True)
    opt.step()
    ce, cl = stats.tolist()
    return dict(ce=ce, contrast=cl, total=ce + cfg["alpha"] * cl, grad_norm=float(grad_norm),
                ce_tokens=token_count, target_indices=[idx for _,idx in draws], lr=opt.param_groups[0]["lr"])


@torch.inference_mode()
def generate(net, tokenizer, examples, device):
    net.eval()
    out = []
    for item in examples:
        full = tokenizer(prefixed(item), truncation=False, verbose=False).input_ids
        enc = tokenizer(prefixed(item), truncation=True, max_length=CFG["source_limit"], return_tensors="pt")
        ids = net.t5.generate(input_ids=enc.input_ids.to(device), attention_mask=enc.attention_mask.to(device),
                              **CFG["decoding"])[0,1:].tolist()
        n = sum(t != tokenizer.pad_token_id for t in ids)
        out.append(dict(id=item["id"], prediction=tokenizer.decode(ids, skip_special_tokens=True).strip(),
                        generated_tokens=n, source_tokens_before_truncation=len(full),
                        source_truncated=len(full) > CFG["source_limit"]))
    return out
