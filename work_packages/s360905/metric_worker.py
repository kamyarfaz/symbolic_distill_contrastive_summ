"""Separate interpreter for official AlignScore, UniEval and ROUGE. No test access during training."""
from common import PKG, ASSETS, METRICS, dump, require, sha, software
import contextlib
import json
import math
import os
import subprocess
import sys
import traceback


def source(name):
    where = PKG / "external" / name
    actual = subprocess.check_output(["git", "-C", str(where), "rev-parse", "HEAD"],text=True).strip()
    require(actual == ASSETS["sources"][name]["revision"], f"{name} source revision mismatch")
    subprocess.run(["git","-C",str(where),"diff","--quiet","HEAD","--"],check=True)
    return where


def weights(key):
    item = ASSETS["models"][key]
    folder = PKG / "assets" / ("roberta-base" if key == "roberta" else key)
    file = folder / item.get("weight_file", "AlignScore-base.ckpt")
    require(sha(file) == item.get("weight_sha256", item.get("checkpoint_sha256")), f"Bad weights for {key}")
    return file


def make_alignscore(device):
    ckpt = weights("alignscore")
    roberta = str(weights("roberta").parent)
    sys.path.insert(0,str(source("AlignScore") / "src"))
    from alignscore import AlignScore
    from alignscore import inference

    # Lightning otherwise resolves the model name in the checkpoint against the network.
    # Restrict deserialization of legacy hyperparameters to the hash-checked official asset.
    class LocalBackbone(inference.BERTAlignModel):
        @classmethod
        def load_from_checkpoint(cls, checkpoint_path, **kwargs):
            require(str(checkpoint_path) == str(ckpt), "Unexpected checkpoint")
            kwargs["model"] = roberta
            with contextlib.ExitStack() as stack:
                from unittest.mock import patch
                stack.enter_context(patch.dict(os.environ, {"TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD":"1"}))
                return super().load_from_checkpoint(checkpoint_path, **kwargs)

    inference.BERTAlignModel = LocalBackbone
    evaluator = AlignScore(model=roberta, batch_size=1, device=device, ckpt_path=str(ckpt),
                           evaluation_mode="nli_sp", verbose=False)
    def score(batch):
        values = evaluator.score(contexts=[r["dialogue"] for r in batch], claims=[r["prediction"] for r in batch])
        return [{"alignscore":float(v)} for v in values]
    return score, dict(mode="nli_sp",model="roberta-base",checkpoint=ASSETS["models"]["alignscore"],
                       backbone=ASSETS["models"]["roberta"],source=ASSETS["sources"]["AlignScore"],
                       spacy_model=evaluator.model.spacy.meta["version"], batch_size=1)


def make_unieval(device):
    directory = weights("unieval").parent
    sys.path.insert(0,str(source("UniEval")))
    from metric import evaluator
    from metric.scorer import UniEvaluator
    from utils import convert_to_json

    class LocalScorer(UniEvaluator):
        def __init__(self, model_name_or_path, **kwargs):
            super().__init__(str(directory), **kwargs)

        def score(self, inputs, batch_size=1):
            return super().score(inputs, batch_size=1)

    evaluator.UniEvaluator = LocalScorer
    engine = evaluator.SumEvaluator(device=device)
    dims = ["coherence","fluency","relevance"]
    def score(batch):
        examples = convert_to_json([x["prediction"] for x in batch], [x["dialogue"] for x in batch],
                                   [x["reference"] for x in batch])
        try:
            values = engine.evaluate(examples, dims=dims, overall=False)
        except SystemExit as exc:
            raise RuntimeError("UniEval scorer exited early") from exc
        return [{"unieval_"+k:float(v[k]) for k in dims} for v in values]
    return score, dict(model=ASSETS["models"]["unieval"],source=ASSETS["sources"]["UniEval"],
                       dimensions=dims,max_input_length=1024,batch_size=1)


def make_rouge(device):
    from rouge_score.rouge_scorer import RougeScorer
    scorer = RougeScorer(["rouge1","rouge2","rougeL"], use_stemmer=False)
    def score(batch):
        return [{k:float(v.fmeasure) for k,v in scorer.score(x["reference"],x["prediction"]).items()}
                for x in batch]
    return score, dict(stemming=False, aggregation="mean per-example F1", tokenizer="rouge_score default")


def main():
    key = sys.argv[1]
    require(key in METRICS, "Unsupported metric")
    device = os.environ.get("PAIR_METRIC_DEVICE","cpu")
    worker = None
    for line in sys.stdin:
        try:
            batch = json.loads(line)
            require(batch and len({r["id"] for r in batch}) == len(batch), "Empty or repeated IDs")
            require(key == "rouge" or all(x["prediction"].strip() for x in batch), "Blank candidate")
            with contextlib.redirect_stdout(sys.stderr):
                if worker is None:
                    import torch
                    torch.set_num_threads(int(os.environ.get("PAIR_METRIC_THREADS","6")))
                    worker, meta = globals()["make_"+key](device)
                    meta.update(software=software(),device=device,scale="0-1")
                values = worker(batch)
                require(len(values)==len(batch),"Evaluator length error")
                for v in values:
                    require(set(v)==set(METRICS[key]) and all(math.isfinite(x) and 0<=x<=1 for x in v.values()),
                            f"Invalid {key} value")
                result = dict(scores=[dict(id=r["id"],**v) for r,v in zip(batch,values)],meta=meta)
        except Exception as exc:
            traceback.print_exc(file=sys.stderr)
            print(dump({"error":str(exc)}),flush=True)
            return 1
        print(dump(result),flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
