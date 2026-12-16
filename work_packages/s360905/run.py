"""Reproducible small/base PairContrast experiments for RAWR s360905."""
import argparse
import gc
import os
import sys
import time
from common import METRICS, PKG, SIZES, append, dump, now, require


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    subs = cli.add_subparsers(dest="action",required=True)
    subs.add_parser("prepare",help="Validate both source files and create the split manifest").add_argument("--data-root",default="data")
    subs.add_parser("check",help="Validate data, saved exports or the full local package").add_argument(
        "--stage",choices=["data","exports","complete"],required=True)
    for name in ("pilot","train","predict","score","stress","analyze"):
        s = subs.add_parser(name,help={"pilot":"Short train/dev-only run through all stages",
            "train":"Fine-tune with selection on dev", "predict":"Generate test summaries",
            "score":"Compute one official metric", "stress":"Measure preference and representation gaps",
            "analyze":"Compare sizes, generate tables, uncertainty and figures"}[name])
        s.add_argument("--seed",type=int,choices=[42],required=True)
        if name != "analyze":
            s.add_argument("--model",choices=SIZES,required=True)
        if name=="predict":
            s.add_argument("--split",choices=["test"],required=True)
        if name=="score":
            s.add_argument("--metric",choices=list(METRICS),required=True)
    return cli


def execute(args):
    import data
    action = args.action
    if action=="prepare":
        return data.prepare(args.data_root)
    if action=="check":
        if args.stage=="data":
            return {k:len(v) for k,v in data.inputs(True).items()}
        from validation import validate
        return validate(args.stage)
    if action=="analyze":
        from analysis import analyze
        return analyze()
    size = args.model
    if action=="score":
        from evaluation import score
        return score(size,args.metric)
    if action=="stress":
        from stress import stress
        return stress(size)
    from training import train, predict
    if action=="train":
        return train(size)
    if action=="predict":
        return predict(size)
    import torch
    from evaluation import score
    result=dict(train=train(size, True))
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    result["predict"]=predict(size, True)
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    for metric in METRICS:
        result[metric]=score(size,metric,True)
    from stress import stress
    result["stress"]=stress(size,True)
    return result


if __name__=="__main__":
    args = parser().parse_args()
    start=time.perf_counter()
    log = {"start":now(),"argv":sys.argv[1:]}
    try:
        log["result"]=execute(args)
        log["exit"]=0
        print(dump(log["result"]),flush=True)
    except BaseException as e:
        log.update(exit=1,error=type(e).__name__)
        raise
    finally:
        log.update(end=now(),seconds=time.perf_counter()-start)
        append(PKG/"logs"/"commands.jsonl",log)
