"""Heavy E2 stages. Reuse s360905's pinned evaluator and token-level scoring helpers."""
import hashlib
import sys

from pairs import (FILES, HERE, OWNER, PROTOCOL, SPLIT, as_json, as_lines, check,
                   decision, digest, index, normalize, publish, stress_set)


def initialize():
    # Only our own previously delivered helpers. No other student's package is imported.
    sys.path.insert(0, str(OWNER))
    from common import ASSETS, hardware, load
    from method import seed_all

    seed_all(42)
    manifest = load(OWNER / "split_manifest.json")
    dialogues = stress_set()
    check(list(dialogues) == manifest["splits"]["stress"], "Unexpected stress IDs")
    check(FILES == manifest["source_files"], "Manifest file hashes differ")
    helpers = ("assets.lock.json", "config.json", "common.py", "method.py", "metric_worker.py",
               "data.py", "stress.py", "split_manifest.json")
    meta = dict(schema_version="rawr-results-v1", student_id="s360905", seed=42, seed_count=1,
                protocol=PROTOCOL, split_version=SPLIT, source_files=FILES,
                n_dialogues=20, n_pairs=60, hardware=hardware("cpu"),
                source_commit="b35c1d492505b7a8e34a32fa55d9d2a9cde53f35",
                helper_sha256={name: digest(OWNER / name) for name in helpers},
                scoring_code_sha256={name: digest(HERE / name) for name in ("pairs.py", "scorers.py")})
    return dialogues, meta, ASSETS


def tokenizer_files(directory):
    return {p.name: digest(p) for p in sorted(directory.iterdir())
            if p.suffix in (".json", ".model", ".txt")}


def alignscore(output):
    dialogues, meta, _ = initialize()
    from metric_worker import make_alignscore
    import nltk

    # nli_sp actually uses NLTK sentence tokenization at this revision.
    nltk.data.path[:] = [str(OWNER / ".nltk")]
    punkt = OWNER / ".nltk/tokenizers/punkt_tab/english"
    scorer, settings = make_alignscore("cpu")
    rows = []
    for key, record in dialogues.items():
        requests = [dict(dialogue=record["dialogue"], prediction=pair[side])
                    for pair in record["summaries"] for side in ("pos", "neg")]
        values = [x["alignscore"] for x in scorer(requests)]
        check(len(values) == 6, "Missing AlignScore result")
        for i in range(3):
            rows.append(decision(key, i, values[2*i], values[2*i+1]))
        print(f"AlignScore: {len(rows) * 2}/120 candidates", flush=True)
    index(rows, dialogues)
    content = as_lines(rows)
    meta.update(metric="AlignScore-base", settings=settings, scale="0-1",
                dialogue="full original dialogue, unprefixed", n_candidates=120,
                tokenizer_files=tokenizer_files(OWNER / "assets/roberta-base"),
                punkt_tab_english={p.name: digest(p) for p in sorted(punkt.glob("*.txt")) + sorted(punkt.glob("*.tab"))},
                scores_sha256=hashlib.sha256(content.encode()).hexdigest())
    publish({output / "alignscore_pairs.jsonl": content, output / "alignscore_meta.json": as_json(meta)})


def score_dialogue(net, tokenizer, record):
    """Six full target sequences with one shared encoder pass and no training cutoff."""
    import torch
    from method import encode_targets, scores_from_logits
    from transformers.modeling_outputs import BaseModelOutput

    source = tokenizer("summarize: " + normalize(record["dialogue"]), truncation=True,
                       max_length=512, return_tensors="pt")
    texts = [pair[side] for pair in record["summaries"] for side in ("pos", "neg")]
    labels = encode_targets(tokenizer, texts, training=False)
    mask = labels.ne(-100)
    lengths = mask.sum(1)
    check((labels[torch.arange(len(texts)), lengths-1] == tokenizer.eos_token_id).all().item(),
          "Tokenized target is missing EOS")
    with torch.inference_mode():
        hidden = net.encoder(**source).last_hidden_state
        encoded = BaseModelOutput(last_hidden_state=hidden.expand(len(texts), -1, -1))
        output = net(encoder_outputs=encoded, attention_mask=source.attention_mask.expand(len(texts), -1),
                     labels=labels, decoder_attention_mask=mask.long(), use_cache=False)
        scores = scores_from_logits(output.logits, labels)
        # Independent reduction inside HF uses cross-entropy over all non-padding tokens.
        check(torch.allclose(-(scores * lengths).sum() / lengths.sum(), output.loss, atol=2e-6),
              "Likelihood does not match teacher-forced loss")
    return scores.tolist(), lengths.tolist()


def reference(size, root):
    """Independent public-checkpoint replay for comparison until the team exports arrive."""
    dialogues, meta, assets = initialize()
    from metric_worker import weights
    from stress import edit
    from transformers import AutoTokenizer, T5ForConditionalGeneration

    directory = weights(size).parent
    tok = AutoTokenizer.from_pretrained(str(directory), local_files_only=True, use_fast=True)
    model = T5ForConditionalGeneration.from_pretrained(str(directory), local_files_only=True)
    model.requires_grad_(False).eval()
    run_id = f"s360905__frozen__flan-t5-{size}__seed42"
    rows = []
    for key, record in dialogues.items():
        scores, counts = score_dialogue(model, tok, record)
        for i, pair in enumerate(record["summaries"]):
            j = 2*i
            rows.append(dict(run_id=run_id, **decision(key, i, scores[j], scores[j+1]),
                             positive_tokens=counts[j], negative_tokens=counts[j+1],
                             **edit(pair["pos"], pair["neg"])))
        print(f"Frozen {size}: {len(rows)}/60 reference pairs", flush=True)
    index(rows, dialogues, run_id)
    content = as_lines(rows)
    model_ref = assets["models"][size]
    meta.update(run_id=run_id, method="frozen", model=model_ref["repo_id"], pilot=False,
                role="E2 comparison replay only, excluded from the team run directories",
                optimizer_steps=0, selected_update=None, selected_checkpoint=None,
                model_revision=model_ref["revision"], tokenizer_revision=model_ref["revision"],
                tokenizer_files=tokenizer_files(directory), weights=model_ref,
                settings=dict(prefix="summarize: ", source_limit=512, target_limit=None,
                              include_eos=True, exclude_padding=True, score="natural log per valid token",
                              batch="one dialogue, six candidates", precision="float32"),
                scores_sha256=hashlib.sha256(content.encode()).hexdigest())
    run = root / f"flan-t5-{size}" / "seed-42"
    publish({run / "stress_scores.jsonl": content, run / "config.json": as_json(meta)})
