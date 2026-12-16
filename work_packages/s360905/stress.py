"""Frozen-checkpoint E2 likelihood and projection analyses."""
from common import CFG, avg, ident, require, run_dir, save, save_rows
from data import inputs
import numpy as np


def distance(a,b):
    if len(b)>len(a):
        return distance(b,a)
    prev = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        curr=[i]
        for j,y in enumerate(b,1):
            curr.append(min(prev[j]+1,curr[-1]+1,prev[j-1]+int(x!=y)))
        prev=curr
    return prev[-1]


def edit(pos,neg):
    p,n=pos.split(),neg.split()
    ratio = distance(p,n)/max(len(p),len(n),1)
    lo,hi=CFG["stress"]["edit_boundaries"]
    return dict(edit_ratio=ratio,edit_bin="low" if ratio<=lo else ("medium" if ratio<=hi else "high"),
                positive_words=len(p),negative_words=len(n))


def preference(gap):
    eps=CFG["stress"]["tie"]
    return 1. if gap>eps else (0. if gap < -eps else .5)


def indexed(records):
    pairs={}
    for v in records:
        k=(v["dialogue_id"],v["pair_index"])
        require(k not in pairs, "Duplicate pair")
        pairs[k]=v
    ids=sorted({k[0] for k in pairs})
    require(set(pairs)=={(key,i) for key in ids for i in range(3)} and ids,"Incomplete dialogue groups")
    matrix=np.array([[[pairs[(key,i)][col] for col in ("gap","preference")] for i in range(3)] for key in ids])
    return ids,matrix.mean(axis=1)


def bootstrap(records, subtract=None):
    ids, values=indexed(records)
    if subtract is not None:
        other_ids,other=indexed(subtract)
        require(ids==other_ids, "Different dialogue sets")
        values=values-other
    hp=CFG["stress"]
    draws=np.random.default_rng(hp["bootstrap_seed"]).integers(0,len(ids),size=(hp["resamples"],len(ids)))
    ci=np.percentile(values[draws].mean(axis=1),[2.5,97.5],axis=0)
    return {col:{"mean":float(values[:,i].mean()),"ci95":ci[:,i].tolist()} for i,col in enumerate(("gap","preference"))}


def stats(records):
    return {"count":len(records), "mean_gap":avg(x["gap"] for x in records),
            "mean_preference":avg(x["preference"] for x in records)}


def summarize(records,pilot=False):
    ids,_=indexed(records)
    return dict(n_dialogues=len(ids),n_pairs=len(records),overall=stats(records),
                bootstrap=None if pilot else bootstrap(records), bootstrap_seed=2026,resamples=0 if pilot else 2000,
                bootstrap_unit="dialogue",tie_tolerance=CFG["stress"]["tie"],
                edit_bins={k:stats([x for x in records if x["edit_bin"]==k]) for k in ["low","medium","high"]})


def stress(size,pilot=False):
    from method import collate
    from training import reload_selected
    root=run_dir(size,pilot)
    net,tok,device,cfg=reload_selected(size,pilot)
    sets=inputs()
    examples=sets["dev"][:2] if pilot else sets["stress"]
    records,reps=[],[]
    for item in examples:
        batch=collate(tok,item)
        scores,similarity,lengths=net.stress(*(x.to(device) for x in batch))
        gaps=[]
        for i in range(3):
            gap=scores[i]-scores[i+3]
            gaps.append(gap)
            records.append(dict(run_id=cfg["run_id"],dialogue_id=item["id"],pair_index=i,
                positive_score=scores[i],negative_score=scores[i+3],gap=gap,preference=preference(gap),
                **edit(item["pos"][i],item["neg"][i]),positive_tokens=lengths[i],negative_tokens=lengths[i+3]))
        pp=avg(similarity[i][j] for i,j in [(0,1),(0,2),(1,2)])
        pn=avg(similarity[i][j] for i in range(3) for j in range(3,6))
        reps.append(dict(run_id=cfg["run_id"],model=size,dialogue_id=item["id"],positive_positive=pp,
                         positive_negative=pn,representation_gap=pp-pn,mean_likelihood_gap=avg(gaps),
                         mean_preference=avg(preference(g) for g in gaps)))
    summary=dict(**ident(size,pilot),**summarize(records,pilot))
    save_rows(root/"stress_scores.jsonl",records)
    save_rows(root/"representations.jsonl",reps)
    save(root/"stress_summary.json",summary)
    return dict(n=len(records),**summary["overall"])
