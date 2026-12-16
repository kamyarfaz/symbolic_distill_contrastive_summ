"""Independent evaluator adapters and ID-based measurements for E1."""
import json
import os
import subprocess
import sys
import time
from common import (CFG, PKG, QUALITY, METRICS, avg, checked_config, dump, ident, load, require, rows,
                    run_dir, save, save_rows, sha)
from data import inputs


class Worker:
    """Keep the official evaluator process alive across development checkpoints."""
    def __init__(self, metric):
        self.metric = metric

    def __enter__(self):
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        exe = env.get("PAIR_"+self.metric.upper()+"_PYTHON", env.get("PAIR_METRIC_PYTHON",sys.executable))
        env["PAIR_METRIC_DEVICE"] = env.get("PAIR_"+self.metric.upper()+"_DEVICE",env.get("PAIR_METRIC_DEVICE","cpu"))
        self.proc = subprocess.Popen([exe,"-u",str(PKG/"metric_worker.py"),self.metric], env=env,
                                     stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf-8")
        return self

    def score(self, batch):
        self.proc.stdin.write(dump(batch)+"\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        require(line, f"{self.metric} worker stopped. See stderr.")
        result = json.loads(line)
        require("error" not in result, result.get("error",""))
        require([v["id"] for v in result["scores"]]==[v["id"] for v in batch], "Metric ID mismatch")
        return result

    def __exit__(self, *exc):
        self.proc.stdin.close()
        self.proc.stdout.close()
        code = self.proc.wait()
        if exc[0] is None:
            require(code==0, f"{self.metric} exited {code}")


def join(predictions, examples):
    diff = {r["id"]:r for r in predictions}
    require(len(diff)==len(predictions)==len(examples) and set(diff)=={r["id"] for r in examples},
            "Missing, duplicate or unexpected prediction IDs")
    return [dict(id=r["id"],dialogue=r["dialogue"],reference=r["reference"],
                 prediction=diff[r["id"]]["prediction"]) for r in examples]


def score(size, metric, pilot=False):
    root = run_dir(size,pilot)
    cfg = checked_config(size,pilot)
    require(cfg["selected_update"],"Select a checkpoint first")
    sets = inputs(test=not pilot)
    examples = sets["dev"][:2] if pilot else sets["test"]
    pred = root / "predictions.jsonl"
    pred_sha = sha(pred)
    require(pred_sha==load(root/"generation_resources.json")["predictions_sha256"],"Prediction checksum changed")
    batch = join(rows(pred), examples)
    path = root / f"metric_{metric}.json"
    if path.exists():
        require(load(path)["predictions_sha256"]==pred_sha,"New predictions need a new run directory")
    else:
        start = time.perf_counter()
        vals = []
        partial = root / f"metric_{metric}.part"
        if partial.exists():
            prev = load(partial)
            require(prev["predictions_sha256"]==pred_sha, "Unrelated partial scores")
            vals = prev["scores"]
        with Worker(metric) as worker:
            for i in range(len(vals),len(batch),32):
                result = worker.score(batch[i:i+32])
                vals.extend(result["scores"])
                record = dict(predictions_sha256=pred_sha, scores=vals, meta=result["meta"])
                save(partial,record)
                print(metric, len(vals), "/",len(batch),flush=True)
        record=load(partial)
        record["wall_seconds_this_invocation"]=time.perf_counter()-start
        save(path, record)
        partial.unlink()
    return collect(size, pilot)


def collect(size, pilot=False):
    root = run_dir(size,pilot)
    cfg = checked_config(size,pilot)
    sets = inputs(test=not pilot)
    examples = sets["dev"][:2] if pilot else sets["test"]
    pred = root / "predictions.jsonl"
    pred_sha = sha(pred)
    joined = join(rows(pred), examples)
    records = {r["id"]:dict(run_id=cfg["run_id"],id=r["id"],
                             prediction_words=len(r["prediction"].split()),reference_words=len(r["reference"].split()),
                             **dict.fromkeys(QUALITY)) for r in joined}
    metrics = {}
    for key in METRICS:
        path = root / f"metric_{key}.json"
        if not path.exists():
            continue
        data = load(path)
        require(data["predictions_sha256"]==pred_sha and len(data["scores"])==len(records)
                and {r["id"] for r in data["scores"]}==set(records),f"Invalid {key} joins")
        for r in data["scores"]:
            for col in METRICS[key]:
                require(0<=r[col]<=1, f"Bad {col}")
                records[r["id"]][col] = r[col]
        metrics[key] = data["meta"]
    save_rows(root/"per_example_scores.jsonl",records.values())
    quality = {key:avg(r[key] for r in records.values()) if next(iter(records.values()))[key] is not None
               else None for key in QUALITY}
    resources = {**load(root/"training_resources.json"),**load(root/"generation_resources.json")}
    result = dict(**ident(size,pilot), status="complete" if len(metrics)==3 and not pilot else ("pilot" if pilot else "incomplete"),
                  n_test=0 if pilot else len(joined),n_dev_pilot=len(joined) if pilot else 0,
                  quality=quality,resources=resources,metric_versions=metrics,units=cfg["units"],
                  limitations=["Low-data SAMSum adaptation", "Fixed constants and a single seed", "Automatic factuality proxy"])
    save(root/"metrics.json",result)
    return dict(status=result["status"],quality=quality)
