"""Download versioned public models and check out the evaluators without modifying shared files."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
LOCK = json.loads((ROOT / "assets.lock.json").read_text(encoding="utf-8"))


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def asset_path(key):
    return ROOT / "assets" / ("roberta-base" if key == "roberta" else key)


def download(key, name):
    item = LOCK["models"][key]
    target = asset_path(key) / name
    target.parent.mkdir(exist_ok=True, parents=True)
    checksum = item.get("weight_sha256", item.get("checkpoint_sha256")) if name == item.get("weight_file", "AlignScore-base.ckpt") else None
    if target.is_file() and target.stat().st_size and (not checksum or digest(target) == checksum):
        return
    url = f'https://huggingface.co/{item["repo_id"]}/resolve/{item["revision"]}/{name}'
    part = target.with_name(name + ".part")
    for attempt in range(5):
        try:
            done = part.stat().st_size if part.exists() else 0
            req = urllib.request.Request(url, headers={"Range": f"bytes={done}-"} if done else {})
            with urllib.request.urlopen(req, timeout=160) as response:
                append = done and response.status == 206
                if append and not response.headers.get("Content-Range", "").startswith(f"bytes {done}-"):
                    raise ValueError("Unexpected content range")
                length = response.headers.get("Content-Length")
                with part.open("ab" if append else "wb") as f:
                    shutil.copyfileobj(response, f, length=1024**2)
                if length and part.stat().st_size != int(length) + (done if append else 0):
                    raise IOError("Truncated file")
            if checksum and digest(part) != checksum:
                part.unlink()
                raise ValueError(f"{name} checksum failed")
            if name.endswith(".json"):
                json.loads(part.read_text(encoding="utf-8"))
            part.replace(target)
            print(key, name, target.stat().st_size, "verified" if checksum else "downloaded", flush=True)
            return
        except Exception as exc:
            if getattr(exc, "code", None) == 416 and part.exists():
                part.unlink()
            if attempt == 4:
                raise
            print(f"{key} {name} retry {attempt+1}: {type(exc).__name__}", flush=True)
            time.sleep(2**attempt)


def checkout(name):
    version = LOCK["sources"][name]
    dest = ROOT / "external" / name
    dest.parent.mkdir(exist_ok=True, parents=True)
    if not dest.exists():
        subprocess.run(["git", "clone", "-c", "core.autocrlf=false", "--no-checkout", version["url"], str(dest)], check=True)
        subprocess.run(["git", "-C", str(dest), "checkout", "--detach", version["revision"]], check=True)
    if subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"], text=True).strip() != version["revision"]:
        raise ValueError(f"Unexpected revision in {dest}. Preserve the checkout and inspect it.")
    print(name, version["revision"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--assets", nargs="+", choices=list(LOCK["models"]), default=list(LOCK["models"]))
    parser.add_argument("--skip-sources", action="store_true")
    parser.add_argument("--skip-nltk", action="store_true")
    args = parser.parse_args()
    base = ["config.json", "special_tokens_map.json", "spiece.model", "tokenizer.json", "tokenizer_config.json"]
    files = {"small": base+["generation_config.json"], "base": base+["generation_config.json"],
             "roberta": ["config.json", "merges.txt", "tokenizer_config.json", "vocab.json", "tokenizer.json"],
             "unieval": base, "alignscore": []}
    with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
        jobs = [] if args.skip_sources else [pool.submit(checkout, n) for n in LOCK["sources"]]
        for key in args.assets:
            for fn in files[key]+[LOCK["models"][key].get("weight_file", "AlignScore-base.ckpt")]:
                jobs.append(pool.submit(download, key, fn))
        for job in concurrent.futures.as_completed(jobs):
            job.result()
    if not args.skip_nltk:
        import nltk
        for name in ["punkt", "punkt_tab"]:
            nltk.download(name, download_dir=str(ROOT / ".nltk"), raise_on_error=True)


if __name__ == "__main__":
    main()
