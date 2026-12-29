"""Compare frozen likelihood decisions to AlignScore, with paired dialogue resampling."""
import csv
import io
from collections import Counter
from pathlib import Path

import numpy as np

from pairs import (EPS, FILES, HERE, PROTOCOL, SIZES, SPLIT, as_json, check, digest, index,
                   publish, read_json, read_rows, stress_set)

LABELS = {1.0: "positive", 0.5: "tie", 0.0: "negative"}
REPS = 2000
SEED = 2026
CKPT = "6aedb637f0596ab29baef91e94466a57f032e02feea654978518919fe0981607"
REV = "a0936d5afee642a46b22f6c02a163478447aa493"


def read_metric(folder, dialogues):
    path = folder / "alignscore_pairs.jsonl"
    meta = read_json(folder / "alignscore_meta.json")
    cfg = meta["settings"]
    check(meta["protocol"] == PROTOCOL and meta["source_files"] == FILES and meta["seed"] == 42
          and meta["split_version"] == SPLIT and meta["n_candidates"] == 120
          and meta["n_dialogues"] == 20 and meta["n_pairs"] == 60, "Different AlignScore protocol")
    check(cfg["checkpoint"]["checkpoint_sha256"] == CKPT and cfg["source"]["revision"] == REV
          and cfg["mode"] == "nli_sp" and cfg["model"] == "roberta-base", "Wrong AlignScore settings")
    check(digest(path) == meta["scores_sha256"], "AlignScore file changed")
    for name in ("pairs.py", "scorers.py"):
        check(digest(HERE / name) == meta["scoring_code_sha256"][name], f"Scoring file changed: {name}")
    return index(read_rows(path), dialogues), meta["scores_sha256"]


def read_likelihood(root, size, dialogues):
    folder = root / f"flan-t5-{size}" / "seed-42"
    path = folder / "stress_scores.jsonl"
    cfg = read_json(folder / "config.json")
    run_id = cfg["run_id"]
    check(cfg["method"] == "frozen" and cfg["seed"] == 42 and cfg["protocol"] == PROTOCOL
          and cfg["schema_version"] == "rawr-results-v1" and not cfg.get("pilot")
          and cfg.get("optimizer_steps") in (0, None) and cfg.get("selected_update") in (0, None)
          and cfg.get("selected_step") in (0, None)
          and (cfg.get("training") or {}).get("steps") in (None, 0)
          and cfg["model"] in (size, f"flan-t5-{size}", f"google/flan-t5-{size}")
          and run_id == f'{cfg["student_id"]}__frozen__flan-t5-{size}__seed42', "Not a matching frozen run")
    if "source_files" in cfg:
        check(cfg["source_files"] == FILES, "Wrong input file hashes in frozen config")
    for field in ("split_version", "split_protocol"):
        check(cfg.get(field, SPLIT) == SPLIT, "Different split version in frozen config")
    settings = cfg.get("settings", {})
    check(settings.get("source_limit", cfg.get("max_source_tokens", 512)) == 512
          and settings.get("prefix", cfg.get("source_prefix", "summarize: ")) == "summarize: "
          and not cfg.get("evaluation", {}).get("stress_target_truncation", False),
          "Inconsistent input prefix, length or stress target truncation")
    checksum = digest(path)
    check(cfg.get("scores_sha256", checksum) == checksum, "Changed stress scores")
    scores = index(read_rows(path), dialogues, run_id)
    for (dialogue_id, i), score in scores.items():
        pair = dialogues[dialogue_id]["summaries"][i]
        for field, side in (("positive", "pos"), ("negative", "neg")):
            count = score[field + "_tokens"]
            check(type(count) is int and count > 0, "Missing target token count")
            check(score[field + "_words"] == len(pair[side].split()), "Candidate word count mismatch")
    return scores, dict(
        run_id=run_id, scores_sha256=checksum, config_sha256=digest(folder / "config.json"))


def interval(block_counts, draws):
    # Sum the integer counts before dividing to keep a zero paired difference exact.
    means = block_counts[draws].sum(axis=1) / (3 * draws.shape[1])
    return np.percentile(means, [2.5, 97.5], method="linear").tolist()


def statistics(metric, models):
    """Inputs are keyed, validated maps. Axes: LM rows, AlignScore columns."""
    keys = sorted(metric)
    ids = sorted({d for d, _ in keys})
    check(keys == [(d, i) for d in ids for i in range(3)] and len(ids) == 20, "Require 20 full dialogues")
    check(all(set(models[s]) == set(keys) for s in SIZES), "Unpaired inputs")
    draws = np.random.default_rng(SEED).integers(0, len(ids), size=(REPS, len(ids)))
    decisions = [metric[k]["preference"] for k in keys]
    matrices, agreements, correct = [], [], {}
    for size in SIZES:
        lm = [models[size][k]["preference"] for k in keys]
        counts = Counter(zip(lm, decisions))
        for choice, label in LABELS.items():
            row = {f"alignscore_{name}": counts[choice, value] for value, name in LABELS.items()}
            matrices.append(dict(model=size, model_decision=label, **row, total=sum(row.values())))
        matches = np.equal(lm, decisions).reshape(len(ids), 3)
        correct[size] = matches.sum(axis=1)
        lo, hi = interval(correct[size], draws)
        agreements.append(dict(comparison=size, n_pairs=len(keys), matches=int(matches.sum()),
                               rate=float(matches.mean()), ci95_low=lo, ci95_high=hi))
    # Subtract the paired counts first. Keep the same sampled IDs for both sizes.
    diff = correct["base"] - correct["small"]
    lo, hi = interval(diff, draws)
    agreements.append(dict(comparison="base_minus_small", n_pairs=len(keys),
                           matches=int(diff.sum()), rate=float(diff.sum() / len(keys)),
                           ci95_low=lo, ci95_high=hi))
    return matrices, agreements


def table(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def compare(root, runs_root=None, out_dir=None, *, verify=False):
    root = Path(root)
    analysis = root / "analysis"
    destination = out_dir or analysis
    reference = root / "metric_compare/reference"
    runs = Path(runs_root) if runs_root else reference
    dialogues = stress_set()
    metric, checksum = read_metric(analysis, dialogues)
    models, records = {}, {}
    for size in SIZES:
        models[size], records[size] = read_likelihood(runs, size, dialogues)
    matrices, rates = statistics(metric, models)
    using_reference = runs.resolve() == reference.resolve()
    meta = dict(protocol=PROTOCOL, split_version=SPLIT, student_id="s360905", seed=42,
                likelihood_source="independent frozen replay" if using_reference else "supplied frozen runs",
                runs=records, alignscore_sha256=checksum, n_pairs=60, n_dialogues=20,
                decision="positive if gap > epsilon, negative if gap < -epsilon, otherwise tie",
                epsilon=EPS, definition="exact three-way match, including tie vs tie",
                rows="frozen model", columns="AlignScore", contrast="base minus small",
                bootstrap=dict(unit="whole dialogue", pairs_per_dialogue=3, resamples=REPS,
                               seed=SEED, generator="NumPy default_rng PCG64",
                               interval="paired 95% percentile, linear interpolation"),
                alignscore_counts={label: sum(row["preference"] == p for row in metric.values())
                                   for p, label in LABELS.items()}, agreement=rates)
    if not using_reference and reference.is_dir():
        # Reconcile the team files by identity, even if row order or hardware differs.
        differences = {}
        for size in SIZES:
            replay, _ = read_likelihood(reference, size, dialogues)
            differences[size] = sum(replay[k]["preference"] != models[size][k]["preference"] for k in metric)
        meta["preference_changes_vs_replay"] = differences

    files = {destination / "metric_disagreement.csv": table(matrices),
             destination / "metric_agreement.csv": table(rates),
             destination / "metric_comparison.json": as_json(meta)}
    if verify:
        for path, expected in files.items():
            check(path.read_bytes() == expected.encode(), f"Missing or stale comparison: {path.name}")
    else:
        publish(files)
    return meta
