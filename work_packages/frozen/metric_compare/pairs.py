"""Canonical stress keys and decision rules. No annotation workbook is used."""
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parent
REPO = FROZEN.parents[1]
OWNER = FROZEN.parent / "s360905"
PROTOCOL = "rawr-fast-2026-12-06"
SPLIT = "rawr-2026-v2"
FILES = {
    "samsum_contrast_200.jsonl": "0d0ed8923cc2cd1066e58292b7d1f8c5b5af1fc68f67d4f127a66c2db5383020",
    "samsum.test.json": "020c2fc43360a2c5d4655cf32e818f2ca48c3511dcd3a0433b74ebae19e2061f",
}
EPS = 1e-8
SIZES = ("small", "base")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_rows(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def as_json(value):
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def as_lines(rows):
    return "".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n" for row in rows)


def publish(files):
    """Immutable outputs. Permit an identical replay, never clobber another configuration."""
    for path, content in files.items():
        if path.exists():
            check(path.read_bytes() == content.encode(), f"Different file exists at {path}. Use a fresh output directory.")
    for path, content in files.items():
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(path.suffix + ".tmp")
            tmp.write_text(content, encoding="utf-8", newline="\n")
            tmp.replace(path)


def normalize(src):
    return src.replace("\r\n", "\n").strip()


def stress_set():
    """Derive IDs from normalized text. Keep the original dialogue for AlignScore."""
    data = REPO / "data"
    check(all(digest(data / name) == expected for name, expected in FILES.items()), "Wrong input file hashes")
    aug, test = (read_rows(data / file) for file in FILES)
    check(len(aug) == 200 and len(test) == len({r["id"] for r in test}) == 819, "Input counts")
    held_out = {normalize(t["text"]): t["id"] for t in test}
    by_id, excluded = {}, []
    for idx, record in enumerate(aug, start=1):
        src = normalize(record["dialogue"])
        if src in held_out:
            excluded.append((idx, held_out[src]))
            continue
        key = hashlib.sha256((SPLIT + "\n" + src).encode()).hexdigest()
        check(key not in by_id and len(record["summaries"]) == 3, "Invalid dialogue or pair count")
        by_id[key] = record
    check(len(by_id) == 199 and excluded == [(38, "13809894")], "Split or overlap mismatch")
    return {key: by_id[key] for key in sorted(by_id)[159 + 20:]}


def preference(gap):
    return 1.0 if gap > EPS else 0.0 if gap < -EPS else 0.5


def decision(key, i, pos, neg):
    gap = pos - neg
    return dict(dialogue_id=key, pair_index=i, positive_score=pos, negative_score=neg,
                gap=gap, preference=preference(gap))


def index(rows, dialogues, run_id=None):
    """Validate by key, never join by file position. A missing run_id denotes AlignScore."""
    found = {}
    for row in rows:
        key = row["dialogue_id"], row["pair_index"]
        check(type(key[1]) is int and key not in found, "Invalid or duplicate pair key")
        for field in ("positive_score", "negative_score", "gap", "preference"):
            v = row[field]
            check(type(v) in (int, float) and math.isfinite(v), f"Non-finite or invalid {field}")
        pos, neg = row["positive_score"], row["negative_score"]
        if run_id is None:
            check(0 <= pos <= 1 and 0 <= neg <= 1, "AlignScore outside [0,1]")
        else:
            check(row["run_id"] == run_id and max(pos, neg) <= 0, "Unexpected run or log probability")
        check(math.isclose(row["gap"], pos - neg, abs_tol=1e-10, rel_tol=1e-7), "Inconsistent gap")
        check(row["preference"] == preference(pos - neg) == preference(row["gap"]), "Inconsistent preference")
        found[key] = row
    check(set(found) == {(d, i) for d in dialogues for i in range(3)}, "Wrong or incomplete key set")
    return found
