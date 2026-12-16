"""Shared file, environment and run metadata for the s360905 package only."""
from pathlib import Path
import contextlib
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone

PKG = Path(__file__).resolve().parent
REPO = PKG.parents[1]
CACHE = PKG / ".cache"
for key, value in {"HF_HOME": CACHE / "hf", "MPLCONFIGDIR": CACHE / "mpl",
                   "NLTK_DATA": PKG / ".nltk", "TORCH_HOME": CACHE / "torch",
                   "HF_HUB_OFFLINE": "1", "TOKENIZERS_PARALLELISM": "false",
                   "HF_HUB_DISABLE_TELEMETRY": "1", "CUBLAS_WORKSPACE_CONFIG": ":4096:8"}.items():
    os.environ.setdefault(key, str(value))
def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read(path):
    return Path(path).read_text(encoding="utf-8")


def load(path):
    return json.loads(read(path))


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False)


def rows(path):
    return [json.loads(row) for row in read(path).splitlines() if row.strip()]


def write(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8", newline="\n")
    tmp.replace(path)


def save(path, obj):
    write(path, json.dumps(obj, indent=2, allow_nan=False, ensure_ascii=False) + "\n")


def save_rows(path, data):
    write(path, "".join(dump(item) + "\n" for item in data))


def append(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(dump(obj) + "\n")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


CFG = load(PKG / "config.json")
ASSETS = load(PKG / "assets.lock.json")
QUALITY = ["alignscore", "unieval_coherence", "unieval_fluency", "unieval_relevance", "rouge1", "rouge2", "rougeL"]
SIZES = ("small", "base")
METRICS = {"alignscore": QUALITY[:1], "unieval": QUALITY[1:4], "rouge": QUALITY[4:]}


def run_dir(size, pilot=False):
    return PKG / ("pilot" if pilot else "runs") / f"flan-t5-{size}" / "seed-42"


def ident(size, pilot=False):
    require(size in SIZES, "Unknown model")
    fields = {k: CFG[k] for k in ("schema_version", "student_id", "method", "protocol", "seed")}
    return dict(**fields, model=ASSETS["models"][size]["repo_id"], pilot=pilot,
                run_id=f"s360905__paircontrast__flan-t5-{size}__seed42" + ("__pilot" if pilot else ""))


def git_head():
    try:
        return subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def software():
    packages = {}
    for pkg in ("transformers", "tokenizers", "torch", "numpy", "sentencepiece", "safetensors", "scipy",
                "rouge-score", "pytorch-lightning", "spacy", "en-core-web-sm", "nltk", "matplotlib"):
        with contextlib.suppress(importlib.metadata.PackageNotFoundError):
            packages[pkg] = importlib.metadata.version(pkg)
    return dict(python=platform.python_version(), platform=platform.platform(), packages=packages)


def hardware(device):
    import torch
    cpu = platform.processor() or platform.machine()
    if sys.platform == "win32":
        import winreg
        with contextlib.suppress(OSError):
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                cpu = winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
    return dict(device=str(device), gpu=torch.cuda.get_device_name(device) if str(device).startswith("cuda") else None,
                cpu=cpu, threads=torch.get_num_threads(), precision="float32", cuda_runtime=torch.version.cuda,
                hip_runtime=getattr(torch.version, "hip", None), software=software())


def config_for(size, pilot, device):
    model = ASSETS["models"][size]
    settings = json.loads(dump(CFG))
    if pilot:
        settings["training"].update(steps=1, dev_every=1)
    cfg = dict(**ident(size, pilot), source_commit=git_head(), settings=settings, seed_count=1,
               model_revision=model["revision"], tokenizer_revision=model["revision"],
               source_files=load(PKG / "split_manifest.json")["source_files"],
               split_version=CFG["split_protocol"], assets=ASSETS, hardware=hardware(device),
               code_sha256={p.name: sha(p) for p in sorted(PKG.glob("*.py"))},
               evaluator_revisions=ASSETS["sources"], selected_update=None, selected_checkpoint=None,
               units={"time": "seconds", "memory": "bytes", "quality": "0-1", "gap": "nats per valid token"},
               deviations=[])
    if cfg["hardware"]["software"]["packages"]["transformers"] != "4.30.2":
        cfg["deviations"].append("Updated Transformers for platform compatibility. See method_notes.md.")
    cfg["signature"] = hashlib.sha256(dump([settings, ASSETS, cfg["hardware"], cfg["source_files"], size, pilot]).encode()).hexdigest()
    return cfg


def checked_config(size, pilot=False):
    root = run_dir(size, pilot)
    cfg = load(root / "config.json")
    require(all(cfg.get(k) == v for k,v in ident(size, pilot).items()), "Run metadata mismatch")
    expected = json.loads(dump(CFG))
    if pilot:
        expected["training"].update(steps=1, dev_every=1)
    require(expected == cfg["settings"] and ASSETS == cfg["assets"], "Run settings or asset versions changed")
    return cfg


def avg(values):
    xs = list(values)
    return math.fsum(xs) / len(xs) if xs else None
