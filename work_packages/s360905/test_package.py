"""Small independent checks. Random T5s here are fixtures, never experiment results."""
import math
import random
import shutil
from itertools import permutations
from types import SimpleNamespace

import numpy as np
import pytest
import torch
from torch.nn import functional as F
from transformers import T5Config, T5ForConditionalGeneration

from common import PKG, REPO, load
from data import FILES, group, inputs, normalize, sampling, split, stable_id
from evaluation import join
import method
from method import (PairContrast, contrastive, encode_targets, mean_pool, optimizer, save_checkpoint,
                    scores_from_logits, seed_all, update, verify_checkpoint)
from stress import bootstrap, edit, preference, summarize
from training import choose


def test_split_and_overlap():
    sets, manifest = split(include_test=True)
    assert manifest == load(PKG / "split_manifest.json")
    assert [len(rows) for rows in sets.values()] == [159, 20, 20, 819]
    sources = [{normalize(x["dialogue"]) for x in part} for part in sets.values()]
    assert all(not left & right for left, right in permutations(sources, 2))
    assert manifest["excluded"][0]["augmented_row"] == 38
    assert manifest["excluded"][0]["test_id"] == "13809894"
    assert stable_id(" \nx\r\ny ") == stable_id("x\ny") != stable_id("X\ny")
    assert "test" not in inputs()


def test_refuse_tamper(tmp_path):
    for name in FILES:
        shutil.copyfile(REPO / "data" / name, tmp_path / name)
    with (tmp_path / next(iter(FILES))).open("ab") as f:
        f.write(b" ")
    with pytest.raises(ValueError, match="hash mismatch"):
        split(tmp_path)


def test_membership_even_when_text_is_identical():
    row = dict(reference="A", pos=["B", "A", "C"], neg=["a", "b", "c"])
    for selected, expected in enumerate(["ABAC", "BAAC", "AABC", "CABA"]):
        assert group(row, selected) == list(expected + "abc")
    with pytest.raises(ValueError):
        group(row, 4)


def test_sampling_is_reproducible_and_target_rng_is_separate():
    def first_draws(length):
        return [v for batch in sampling(list(range(length)), 20, 8) for v in batch]
    a = first_draws(159)
    random.seed(7)
    assert a == first_draws(159)
    assert sorted(x[0] for x in a[:159]) == list(range(159))
    assert [x[1] for x in first_draws(17)] == [x[1] for x in a]
    assert set(x[1] for x in a) == set(range(4))
    seed_all()
    before = (random.random(), np.random.rand(), torch.rand(1).item())
    seed_all()
    assert before == (random.random(), np.random.rand(), torch.rand(1).item())


def test_ordered_pairs_exact_denominators_and_independent_dialogues():
    seed_all()
    z = torch.randn(2, 6, 11)
    expected = []
    for group_z in z:
        sim = lambda i, j: F.cosine_similarity(group_z[i], group_z[j], dim=0).item()
        terms = []
        for i, j in permutations(range(3), 2):
            denom = sum(math.exp(sim(i, k)) for k in range(6) if k != i)
            terms.append(math.log(denom) - sim(i, j))
        expected.append(sum(terms) / 6)
    assert contrastive(z).item() == pytest.approx(sum(expected)/2)
    assert contrastive(z[:1]).item() == pytest.approx(expected[0])
    assert contrastive(torch.ones_like(z)).item() == pytest.approx(math.log(5))
    assert torch.isfinite(contrastive(z, temperature=1e-5))
    with pytest.raises(ValueError):
        contrastive(torch.randn(1, 7, 4))


def test_padding_and_eos():
    labels = torch.tensor([[2, 1, -100], [1, -100, -100]])
    h = torch.tensor([[[1., 0.], [3., 2.], [999., 999.]],
                      [[5., 3.], [999., 999.], [999., 999.]]])
    assert torch.equal(mean_pool(h, labels), torch.tensor([[2., 1.], [5., 3.]]))
    logits = torch.randn(2, 3, 5)
    scores = scores_from_logits(logits, labels)
    for i, n in enumerate((2, 1)):
        expected = -F.cross_entropy(logits[i, :n], labels[i, :n])
        torch.testing.assert_close(scores[i], expected)
    logits[labels == -100] = 10000.
    torch.testing.assert_close(scores_from_logits(logits, labels), scores)


def test_full_targets_only_for_e2():
    def tokenizer(strings, padding, return_tensors, truncation, max_length=None):
        n = max_length if truncation else 161
        values = torch.ones(len(strings), n, dtype=torch.long)
        mask = torch.ones_like(values)
        mask[0, -1] = 0
        return SimpleNamespace(input_ids=values, attention_mask=mask)
    assert encode_targets(tokenizer, ["a", "b"], True).shape == (2, 128)
    full = encode_targets(tokenizer, ["a", "b"], False)
    assert full.shape == (2, 161) and full[0, -1] == -100 and full[1, -1] == 1


def tiny(tied=True):
    seed_all()
    cfg = T5Config(vocab_size=29, d_model=16, d_ff=32, d_kv=8, num_layers=1,
                   num_decoder_layers=1, num_heads=2, dropout_rate=0., eos_token_id=1,
                   decoder_start_token_id=0, pad_token_id=0, tie_word_embeddings=tied)
    return PairContrast(T5ForConditionalGeneration(cfg)).eval()


def batch():
    return (torch.tensor([[2, 5, 1, 0]]), torch.tensor([[1, 1, 1, 0]]),
            torch.tensor([[3, 1, -100], [4, 5, 1], [6, 1, -100], [7, 8, 1],
                          [9, 1, -100], [10, 11, 1], [11, 1, -100]]))


@pytest.mark.parametrize("tied", [True, False])
def test_against_stock_t5_and_no_ce_leakage(tied):
    net = tiny(tied)
    x, mask, labels = batch()
    stock = net.t5(input_ids=x.expand(7, -1), attention_mask=mask.expand(7, -1),
                   decoder_attention_mask=labels.ne(-100).long(), labels=labels,
                   output_hidden_states=True, use_cache=False)
    h = stock.decoder_hidden_states[-1]
    direct = torch.stack([state[y != -100].mean(0) for state, y in zip(h[1:], labels[1:])])
    ce, loss = net(x, mask, labels)
    torch.testing.assert_close(ce, F.cross_entropy(stock.logits[0], labels[0], reduction="sum"))
    torch.testing.assert_close(loss, contrastive(net.project(direct)[None]))
    scores, _, lengths = net.stress(x, mask, labels[1:])
    assert lengths == [3, 2, 3, 2, 3, 2]
    torch.testing.assert_close(torch.tensor(scores), scores_from_logits(stock.logits[1:], labels[1:]))
    other = labels.clone()
    other[0] = torch.tensor([12, 14, 1])
    torch.testing.assert_close(loss, net(x, mask, other)[1])
    pce, ploss = net(x, mask, F.pad(labels, (0, 3), value=-100))
    torch.testing.assert_close(ce, pce)
    torch.testing.assert_close(loss, ploss)
    loss.backward()
    for module in (net.project, net.t5.encoder, net.t5.decoder):
        assert any(p.grad is not None and p.grad.isfinite().all() and p.grad.abs().sum() > 0
                   for p in module.parameters())


def test_update_token_weighting(monkeypatch):
    net = tiny()
    x, mask, labels = batch()
    other = labels.clone()
    other[0] = torch.tensor([13, 14, 1])
    ce_a, cl_a = net(x, mask, labels)
    ce_b, cl_b = net(x, mask, other)
    monkeypatch.setattr(method, "collate", lambda tok, row, idx: (x, mask, row))
    opt = optimizer(net)
    exempt = {id(p) for g in opt.param_groups if g["weight_decay"] == 0 for p in g["params"]}
    assert all(id(p) in exempt for name, p in net.named_parameters() if "norm" in name or name.endswith("bias"))
    stats = update(net, opt, [(labels, 0), (other, 2)], None, torch.device("cpu"))
    assert stats["ce_tokens"] == 5
    assert stats["ce"] == pytest.approx((ce_a.item() + ce_b.item()) / 5)
    assert stats["contrast"] == pytest.approx((cl_a.item() + cl_b.item()) / 2)
    assert stats["grad_norm"] > 0


def test_reload_both_parts_and_detect_corruption(tmp_path, monkeypatch):
    net = tiny()
    x, mask, labels = batch()
    opts = dict(input_ids=x, attention_mask=mask, num_beams=4, max_new_tokens=5)
    before = net.t5.generate(**opts)
    s, cos, _ = net.stress(x, mask, labels[1:])
    hashes = save_checkpoint(net, tmp_path, 50)
    assert hashes == verify_checkpoint(tmp_path)
    monkeypatch.setattr(method.AutoTokenizer, "from_pretrained", lambda *a, **k: None)
    reloaded, _ = method.load_model("small", torch.device("cpu"), tmp_path)
    reloaded.eval()
    assert torch.equal(before, reloaded.t5.generate(**opts))
    new_scores, new_cos, _ = reloaded.stress(x, mask, labels[1:])
    assert new_scores == s and new_cos == cos
    with (tmp_path / "projection.safetensors").open("ab") as f:
        f.write(b"x")
    with pytest.raises(ValueError, match="Corrupted"):
        verify_checkpoint(tmp_path)


def test_join_and_development_ties():
    examples = [dict(id=i, dialogue="d", reference="r") for i in ("a", "b")]
    pred = [dict(id=i, prediction=i) for i in ("b", "a")]
    assert [r["prediction"] for r in join(pred, examples)] == ["a", "b"]
    for bad in (pred[:1], pred[:1] * 2, pred + pred):
        with pytest.raises(ValueError):
            join(bad, examples)
    assert choose([dict(step=100, alignscore=.5), dict(step=50, alignscore=.5)])["step"] == 50


def test_word_edit_boundaries_and_preference_ties():
    assert [preference(v) for v in (-1.1e-8, -1e-8, 0, 1e-8, 1.1e-8)] == [0, .5, .5, .5, 1]
    assert edit("A. B", "a B")["edit_ratio"] == .5
    assert edit("a " * 20, "a " * 17)["edit_bin"] == "low"
    assert edit("a " * 20, "a " * 14)["edit_bin"] == "medium"
    assert edit("a " * 20, "a " * 13)["edit_bin"] == "high"


def test_dialogue_bootstrap_keeps_pairs_and_matches_ids():
    values = [dict(dialogue_id=d, pair_index=i, gap=g, preference=preference(g), edit_bin="low")
              for d, g in (("x", -2.), ("y", 2.)) for i in range(3)]
    result = summarize(values)
    assert result["bootstrap"]["gap"]["ci95"] == [-2., 2.]
    assert result["edit_bins"]["high"] == dict(count=0, mean_gap=None, mean_preference=None)
    other = [dict(v, gap=v["gap"] + .5) for v in reversed(values)]
    assert bootstrap(other, values)["gap"] == dict(mean=.5, ci95=[.5, .5])
    for bad in (other[:-1], other + other, other[:3]):
        with pytest.raises(ValueError):
            bootstrap(bad, values)


def test_missing_foreign_duplicate_or_reordered_export_is_rejected():
    from validation import ordered
    valid = [dict(id="a", run_id="run"), dict(id="b", run_id="run")]
    ordered(valid, ["a", "b"], "run", "predictions")
    for bad in (valid[:1], valid[:1] * 2, valid[::-1], [valid[0], dict(id="b", run_id="other")]):
        with pytest.raises(ValueError):
            ordered(bad, ["a", "b"], "run", "predictions")


def test_representation_rank_and_csv_preserve_missing_values():
    from analysis import csv_text, rank
    items = [dict(dialogue_id=d, representation_gap=g) for d, g in [("b", 1), ("a", 1), ("c", 2)]]
    assert [row["dialogue_id"] for row in rank(items)] == ["c", "a", "b"]
    assert csv_text([dict(model="small", count=0, mean=None)]) == "model,count,mean\nsmall,0,\n"
