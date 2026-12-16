"""Audit published evidence offline. The complete check also replays local checkpoints."""
import math
import re
from common import (ASSETS, CFG, METRICS, PKG, QUALITY, SIZES, avg, checked_config,
                    ident, load, read, require, rows, run_dir, sha)
from data import FILES, inputs, sampling
from stress import edit, preference, summarize


def equal(value, expected, label):
    if isinstance(expected, float):
        require(isinstance(value, (int, float)) and math.isclose(value, expected, rel_tol=1e-10,
                abs_tol=1e-12), f"{label} mismatch: {value} vs {expected}")
    elif isinstance(expected, dict):
        require(isinstance(value, dict) and value.keys() == expected.keys(), f"{label} keys")
        for key in expected:
            equal(value[key], expected[key], f"{label}.{key}")
    elif isinstance(expected, list):
        require(isinstance(value, list) and len(value) == len(expected), f"{label} length")
        for i, (a, b) in enumerate(zip(value, expected)):
            equal(a, b, f"{label}[{i}]")
    else:
        require(value == expected, f"{label} mismatch")


def ordered(records, ids, run_id, label, key="id"):
    require([r[key] for r in records] == ids, f"Missing, duplicate or reordered {label}")
    require(all(r["run_id"] == run_id for r in records), f"Foreign run in {label}")


def check_selection(size, cfg, root, sets):
    hp = cfg["settings"]["training"]
    n = hp["steps"]
    logs = rows(root / "training_log.jsonl")
    require([v["step"] for v in logs] == list(range(1, n + 1)), "Training step coverage")
    for step, draws in zip(logs, sampling(sets["train"], n, hp["gradient_accumulation"])):
        require(step["target_indices"] == [j for _, j in draws], "Unexpected target sampling")
        require(step["ce_tokens"] > 0 and math.isfinite(step["grad_norm"]) and step["grad_norm"] > 0
                and step["ce"] >= 0 and step["contrast"] >= 0, "Invalid losses/gradients")
        equal(step["total"], step["ce"] + hp["alpha"] * step["contrast"], "total loss")
        equal(step["lr"], hp["lr"] * (1 - (step["step"] - 1) / n), "learning rate")
    history = load(root / "dev_history.json")
    dev = sets["dev"][:2] if cfg["pilot"] else sets["dev"]
    require([r["step"] for r in history] == list(range(hp["dev_every"], n+1, hp["dev_every"])),
            "Development step coverage")
    for r in history:
        pred = rows(root / "development" / f'step-{r["step"]:03d}.jsonl')
        require(r["n"] == len(dev) and [p["id"] for p in pred] == [x["id"] for x in dev],
                "Incorrect development set")
        require(all(0 <= p["alignscore"] <= 1 for p in pred) and r["seconds"] > 0, "Bad dev results")
        equal(r["alignscore"], avg(p["alignscore"] for p in pred), "dev AlignScore")
    best = min(history, key=lambda x: (-x["alignscore"], x["step"]))
    require(best["step"] == cfg["selected_update"], "Wrong checkpoint selection")
    equal(cfg["best_dev_alignscore"], best["alignscore"], "selected score")
    loc = load(root / "checkpoint.json")
    require(loc["update"] == best["step"] and loc["files"] == cfg["checkpoint_hashes"] and
            loc["location"] == cfg["selected_checkpoint"] == "checkpoints/best" and
            f"--model {size} --seed 42" in loc["reproduce"], "Bad checkpoint locator")
    require({"model.safetensors", "projection.safetensors", "projection.json", "config.json"}
            <= set(loc["files"]) and all(re.fullmatch("[0-9a-f]{64}", v) for v in loc["files"].values()),
            "Missing checkpoint digests")


def check_e1(cfg, root, examples):
    pilot = cfg["pilot"]
    rid = cfg["run_id"]
    ids = [r["id"] for r in examples]
    pred = rows(root / "predictions.jsonl")
    scores = rows(root / "per_example_scores.jsonl")
    ordered(pred, ids, rid, "predictions")
    ordered(scores, ids, rid, "quality scores")
    metrics = load(root / "metrics.json")
    require(all(metrics[k] == cfg[k] for k in ("method", "protocol", "schema_version", "student_id",
            "run_id", "seed", "model", "pilot")), "Metrics identity")
    require(metrics["status"] == ("pilot" if pilot else "complete") and
            metrics["n_test"] == (0 if pilot else 819), "Incomplete metrics")
    for p, s, ex in zip(pred, scores, examples):
        require(p["prediction"].strip() and 0 < p["generated_tokens"] <= CFG["decoding"]["max_new_tokens"]
                and p["source_tokens_before_truncation"] > 0 and
                p["source_truncated"] is (p["source_tokens_before_truncation"] > CFG["source_limit"]),
                "Bad generation record")
        require(s["prediction_words"] == len(p["prediction"].split()) and
                s["reference_words"] == len(ex["reference"].split()), "Joined text length error")
        require(all(0 <= s[k] <= 1 and math.isfinite(s[k]) for k in QUALITY), "Bad quality score")
    equal(metrics["quality"], {k: avg(s[k] for s in scores) for k in QUALITY}, "quality")
    require(metrics["units"] == cfg["units"] and metrics["limitations"], "Missing units/limitations")
    res = metrics["resources"]
    equal(res, {**load(root / "training_resources.json"), **load(root / "generation_resources.json")}, "resources")
    require(res["predictions_sha256"] == sha(root / "predictions.jsonl"), "Predictions changed")
    for key, fields in METRICS.items():
        raw = load(root / f"metric_{key}.json")
        require(raw["predictions_sha256"] == res["predictions_sha256"] and
                raw["meta"] == metrics["metric_versions"][key] and
                [r["id"] for r in raw["scores"]] == ids, f"Incompatible {key} evidence")
        require(all(s[k] == r[k] for s, r in zip(scores, raw["scores"]) for k in fields),
                f"{key} scores changed")
    meta = metrics["metric_versions"]
    align = meta["alignscore"]
    require(align == load(root / "dev_evaluator.json") and align["checkpoint"] == ASSETS["models"]["alignscore"]
            and align["source"] == ASSETS["sources"]["AlignScore"] and align["mode"] == "nli_sp"
            and align["model"] == "roberta-base" and align["spacy_model"], "AlignScore protocol changed")
    require(meta["unieval"]["source"] == ASSETS["sources"]["UniEval"]
            and meta["unieval"]["model"] == ASSETS["models"]["unieval"] and
            meta["unieval"]["dimensions"] == ["coherence", "fluency", "relevance"]
            and meta["rouge"]["stemming"] is False, "UniEval or ROUGE changed")
    require(res["training_hardware"] == res["generation_hardware"] == cfg["hardware"]
            and res["batch_size"] == 1 and res["warmup_count"] == 4, "Unmatched execution settings")
    require(res["optimizer_updates"] == cfg["settings"]["training"]["steps"]
            and res["dialogue_draws"] == 8 * res["optimizer_updates"], "Training budget mismatch")
    require(res["trainable_parameters"] == res["total_parameters"] ==
            res["generation_parameters"] + res["projection_parameters"] and res["projection_parameters"] > 0
            and res["model_weight_bytes"] > res["generation_weight_bytes"] > 0, "Parameter or byte counts")
    require(res["training_wall_seconds"] >= res["development_seconds"] > 0, "Training wall time")
    equal(res["development_seconds"], sum(r["seconds"] for r in load(root / "dev_history.json")), "dev time")
    for name in ("generation", "training"):
        value = res[name + "_peak_gpu_bytes"]
        if cfg["hardware"]["device"] == "cpu":
            require(value is None and res[name + "_peak_gpu_reason"] == "cpu_only", "CPU memory accounting")
        else:
            require(value > 0, "Missing GPU memory")
    wall = res["generation_wall_seconds"]
    require(wall > 0, "Generation time")
    equal(res["seconds_per_example"], wall / len(ids), "latency")
    equal(res["generated_tokens_per_second"], sum(r["generated_tokens"] for r in pred) / wall, "throughput")


def check_e2(size, cfg, root, examples):
    pairs = rows(root / "stress_scores.jsonl")
    reps = rows(root / "representations.jsonl")
    ids = [r["id"] for r in examples]
    ordered(reps, ids, cfg["run_id"], "representations", "dialogue_id")
    ordered(pairs, [key for key in ids for _ in range(3)], cfg["run_id"], "pairs", "dialogue_id")
    for n, (ex, rep) in enumerate(zip(examples, reps)):
        group = pairs[n*3:n*3+3]
        for j, p in enumerate(group):
            require(p["pair_index"] == j and all(p[k] > 0 for k in ("positive_tokens", "negative_tokens")),
                    "Pair index or lengths")
            require(all(math.isfinite(p[k]) and p[k] <= 0 for k in ("positive_score", "negative_score")),
                    "Invalid log likelihood")
            equal(p["gap"], p["positive_score"] - p["negative_score"], "pair gap")
            equal(p["preference"], preference(p["gap"]), "pair preference")
            for k, v in edit(ex["pos"][j], ex["neg"][j]).items():
                equal(p[k], v, k)
        require(rep["model"] == size and all(-1.00001 <= rep[k] <= 1.00001
                for k in ("positive_positive", "positive_negative")), "Invalid representation")
        equal(rep["representation_gap"], rep["positive_positive"] - rep["positive_negative"], "cosine gap")
        for k in ("gap", "preference"):
            equal(rep["mean_likelihood_gap" if k == "gap" else "mean_preference"],
                  avg(p[k] for p in group), "dialogue " + k)
    summary = load(root / "stress_summary.json")
    expected = {**ident(size, cfg["pilot"]), **summarize(pairs, cfg["pilot"])}
    equal({k: summary[k] for k in expected}, expected, "stress summary")


def check_run(size, sets, pilot=False):
    cfg = checked_config(size, pilot)
    root = run_dir(size, pilot)
    require(cfg["source_files"] == FILES and cfg["split_version"] == CFG["split_protocol"]
            and cfg["seed_count"] == 1 and cfg["source_commit"]
            and cfg["model_revision"] == cfg["tokenizer_revision"] == ASSETS["models"][size]["revision"],
            "Missing or inconsistent lineage")
    check_selection(size, cfg, root, sets)
    check_e1(cfg, root, sets["dev"][:2] if pilot else sets["test"])
    check_e2(size, cfg, root, sets["dev"][:2] if pilot else sets["stress"])
    return cfg


def replay(size, sets):
    from method import collate, generate
    from training import reload_selected
    root = run_dir(size)
    net, tok, device, cfg = reload_selected(size)
    require(str(device) == cfg["hardware"]["device"], "Use original device for local replay")
    folder = root / cfg["selected_checkpoint"]
    projection = load(folder / "projection.json")
    require(projection["widths"] == [net.t5.config.d_model] * 3 and projection["step"] == cfg["selected_update"]
            and projection["activation"] == "tanh" and projection["pool"] == "valid-token mean", "Projection config")
    res = load(root / "training_resources.json")
    require(res["generation_parameters"] == sum(p.numel() for p in net.t5.parameters()) and
            res["projection_parameters"] == sum(p.numel() for p in net.project.parameters()) and
            res["model_weight_bytes"] == sum((folder / f).stat().st_size for f in cfg["checkpoint_hashes"]
                                             if f.endswith(".safetensors")), "On-disk model size mismatch")
    expected = rows(root / "predictions.jsonl")[0]
    regenerated = generate(net, tok, sets["test"][:1], device)[0]
    equal(dict(run_id=cfg["run_id"], **regenerated), expected, "first test prediction")
    pairs = rows(root / "stress_scores.jsonl")
    reps = rows(root / "representations.jsonl")
    for i, ex in enumerate(sets["stress"]):
        scores, sim, counts = net.stress(*(x.to(device) for x in collate(tok, ex)))
        for j in range(6):
            key = "positive" if j < 3 else "negative"
            p = pairs[i * 3 + j % 3]
            require(p[key + "_tokens"] == counts[j] and abs(p[key + "_score"] - scores[j]) < 1e-5,
                    "Likelihood replay")
        pp = avg(sim[a][b] for a, b in ((0, 1), (0, 2), (1, 2)))
        pn = avg(sim[a][b] for a in range(3) for b in range(3, 6))
        require(abs(pp - reps[i]["positive_positive"]) < 1e-6 and
                abs(pn - reps[i]["positive_negative"]) < 1e-6, "Projection replay")
    return {"generated_test_examples": 1, "stress_dialogues": 20, "teacher_summaries": 120,
            "update": cfg["selected_update"], "projection_and_backbone": "verified"}


def validate(stage):
    from analysis import OUT, csv_text, example_text, rank, tables
    sets = inputs(test=True)
    configs = {size: check_run(size, sets) for size in SIZES}
    require(configs["small"]["hardware"] == configs["base"]["hardware"], "Different hardware")
    records, summaries, logs, reps, pairs = tables()
    for name, table in records.items():
        require(read(OUT / name) == csv_text(table), f"Stale table {name}")
    for size in SIZES:
        equal(load(run_dir(size) / "stress_summary.json"), summaries[size], "paired summary")
    require(read(OUT / "examples.md") == example_text(reps, pairs), "Stale examples")
    for name in ("loss_curves", "representation"):
        require((OUT / (name + ".png")).read_bytes().startswith(b"\x89PNG") and
                (OUT / (name + ".pdf")).read_bytes().startswith(b"%PDF-"), f"Figure {name}")
    result = {"stage": stage, "models": list(configs), "predictions": 1638, "score_rows": 1638,
              "stress_pairs": 120, "representation_rows": 40, "tables": list(records)}
    if stage == "complete":
        for name in ("method_notes.md", "contribution.md", "status.md", "README.md", "report.tex",
                     "requirements.txt", "requirements-evaluation.lock.txt", "requirements-radeon.lock.txt"):
            require(read(PKG / name).strip(), f"Missing {name}")
        notes = load(OUT / "interpretations.json")
        for size in SIZES:
            check_run(size, sets, pilot=True)
            require(all(notes.get(r["dialogue_id"], "").strip() for r in rank(reps[size])[:3]),
                    "Review the top three dialogues from this run")
        result["local_replay"] = {size: replay(size, sets) for size in SIZES}
    return result
