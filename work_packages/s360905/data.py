"""Independent, immutable SAMSum split and grouped PairContrast targets."""
import hashlib
import random
from pathlib import Path
from common import CFG, PKG, REPO, load, require, rows, save, sha

FILES = {"samsum_contrast_200.jsonl": "0d0ed8923cc2cd1066e58292b7d1f8c5b5af1fc68f67d4f127a66c2db5383020",
         "samsum.test.json": "020c2fc43360a2c5d4655cf32e818f2ca48c3511dcd3a0433b74ebae19e2061f"}


def normalize(dialogue):
    return dialogue.replace("\r\n", "\n").strip()


def stable_id(text):
    return hashlib.sha256((CFG["split_protocol"] + "\n" + normalize(text)).encode("utf-8")).hexdigest()


def split(root="data", include_test=False):
    folder = REPO / root
    hashes = {name: sha(folder / name) for name in FILES}
    require(hashes == FILES, "Input hash mismatch. Use the original files, preserving LF line endings.")
    augmented, original = [rows(folder / name) for name in FILES]
    require(len(original) == 819 and len(augmented) == 200, "Unexpected input counts")
    ids = [r["id"] for r in original]
    require(len(set(ids)) == 819, "Duplicate test IDs")
    test_sources = {normalize(r["text"]): r["id"] for r in original}
    candidates, excluded = [], []
    for i, record in enumerate(augmented, 1):
        source = normalize(record["dialogue"])
        key = stable_id(source)
        if source in test_sources:
            excluded.append(dict(augmented_row=i, test_id=test_sources[source], dialogue_id=key))
            continue
        variants = record["summaries"]
        require(len(variants) == 3 and source and record["reference_summary"].strip() and
                all(x["pos"].strip() and x["neg"].strip() and "factual_errors_of_neg" in x for x in variants),
                f"Bad row {i}")
        candidates.append(dict(id=key, dialogue=source, reference=record["reference_summary"],
                               pos=[v["pos"] for v in variants], neg=[v["neg"] for v in variants]))
    require([(e["augmented_row"],e["test_id"]) for e in excluded] == [(38,"13809894")], "Overlap changed")
    candidates.sort(key=lambda r:r["id"])
    require(len(set(r["id"] for r in candidates)) == len(candidates) == 199, "Duplicate dialogue")
    sets = dict(train=candidates[:159], dev=candidates[159:179], stress=candidates[179:])
    manifest = dict(protocol=CFG["split_protocol"], source_files=hashes,
                    normalization="replace CRLF with LF, then strip outer whitespace; preserve case/internal spacing",
                    splits={k:[r["id"] for r in v] for k,v in sets.items()}, test_ids=ids, excluded=excluded,
                    counts=dict(train=159,dev=20,stress=20,stress_pairs=60,test=819))
    if include_test:
        sets["test"] = [dict(id=r["id"], dialogue=r["text"], reference=r["summary"]) for r in original]
    return sets, manifest


def prepare(root="data"):
    _, manifest = split(root)
    save(PKG / "split_manifest.json", manifest)
    return manifest["counts"]


def inputs(test=False):
    sets, manifest = split(include_test=test)
    require(manifest == load(PKG / "split_manifest.json"), "Run prepare first. Split mismatch.")
    return sets


def group(row, selected):
    positive = [row["reference"], *row["pos"]]
    require(0 <= selected < 4 and len(positive) == 4 and len(row["neg"]) == 3, "Bad target membership")
    return [positive[selected]] + [x for i,x in enumerate(positive) if i != selected] + row["neg"]


def sampling(train, steps, batch, seed=42):
    """Shuffle dialogue epochs. Draw a fresh independent indexed target per visit."""
    order = random.Random(seed)
    target = random.Random(seed + 1)
    deck = []
    for _ in range(steps):
        draws = []
        for _ in range(batch):
            if not deck:
                deck = list(range(len(train)))
                order.shuffle(deck)
            draws.append((train[deck.pop()], target.randrange(4)))
        yield draws


def prefixed(row):
    return CFG["prefix"] + normalize(row["dialogue"])
