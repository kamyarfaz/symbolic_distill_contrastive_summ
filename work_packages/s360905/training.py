"""Train only on the train split and select by generated development AlignScore."""
from common import (CFG, PKG, append, avg, checked_config, config_for, hardware, load, now,
                    require, rows, run_dir, save, save_rows, sha)
from data import inputs, sampling
from evaluation import Worker, join
from method import (generate, get_device, load_model, optimizer, peak, save_checkpoint,
                    seed_all, sync, update, verify_checkpoint)
import gc
import time
import torch


def choose(history):
    return max(history, key=lambda x:(x["alignscore"], -x["step"]))


def _restore(net, opt, path, device, cfg):
    old = torch.load(path, map_location="cpu", weights_only=True)
    require(old["signature"] == cfg["signature"], "Incompatible resume file")
    net.load_state_dict(old.pop("model"))
    opt.load_state_dict(old.pop("optimizer"))
    torch.set_rng_state(old.pop("cpu_rng"))
    if device.type=="cuda":
        torch.cuda.set_rng_state(old.pop("gpu_rng"), device)
    return old


def _snapshot(net, opt, path, device, progress):
    tmp = path.with_suffix(".tmp")
    torch.save(dict(**progress, model=net.state_dict(),optimizer=opt.state_dict(),
                    cpu_rng=torch.get_rng_state(),
                    gpu_rng=torch.cuda.get_rng_state(device) if device.type=="cuda" else None), tmp)
    tmp.replace(path)


def train(size, pilot=False):
    seed_all()
    device = get_device()
    data = inputs()
    dev = data["dev"][:2] if pilot else data["dev"]
    root = run_dir(size,pilot)
    cfg = config_for(size,pilot,device)
    cfgfile = root/"config.json"
    if cfgfile.exists():
        existing = checked_config(size,pilot)
        require(existing["signature"] == cfg["signature"], "Different run config. Use a fresh clone.")
        if existing["selected_update"]:
            verify_checkpoint(root/"checkpoints"/"best")
            return dict(reused=True,selected_update=existing["selected_update"])
    save(cfgfile,cfg)
    hp = cfg["settings"]["training"]
    net, tok = load_model(size,device)
    opt = optimizer(net)
    base_count = sum(p.numel() for p in net.t5.parameters())
    count = sum(p.numel() for p in net.parameters())
    folder = root/"checkpoints"
    folder.mkdir(exist_ok=True,parents=True)
    state = folder/"resume.pt"
    log = root/"training_log.jsonl"
    progress = dict(signature=cfg["signature"], history=[],wall=0.,dev_time=0.,step=0,peak_bytes=0)
    if state.exists():
        progress = _restore(net,opt,state,device,cfg)
    if log.exists():
        save_rows(log, [r for r in rows(log) if r["step"]<=progress["step"]])
    history = progress["history"]
    start_step = progress["step"]
    prior = progress["wall"]
    peak(device,reset=True)
    sync(device)
    started = time.perf_counter()
    print(now(),size,"pilot" if pilot else "training",device,"starting at",start_step,flush=True)
    with Worker("alignscore") as worker:
        for step,draws in enumerate(sampling(data["train"],hp["steps"],hp["gradient_accumulation"]),1):
            if step<=start_step:
                continue
            for params in opt.param_groups:
                params["lr"] = hp["lr"]*(1-(step-1)/hp["steps"])
            info = update(net,opt,draws,tok,device)
            if step == 1:
                for module in (net.project,net.t5.encoder,net.t5.decoder):
                    grad = sum(float(p.grad.detach().abs().sum()) for p in module.parameters()
                               if p.grad is not None)
                    require(grad > 0, "Training gradient did not reach a required module")
            append(log,dict(step=step,**info,elapsed=prior+time.perf_counter()-started))
            if step%10==0 or step==1:
                print(now(),size,step,"CE %.5f, contrast %.5f"%(info["ce"],info["contrast"]),flush=True)
            if step%hp["dev_every"]:
                continue
            sync(device)
            dev_start = time.perf_counter()
            preds = generate(net,tok,dev,device)
            scored = worker.score(join(preds,dev))
            this_score = avg(v["alignscore"] for v in scored["scores"])
            elapsed = time.perf_counter()-dev_start
            progress["dev_time"] += elapsed
            save(root/"dev_evaluator.json",scored["meta"])
            save_rows(root/"development"/f"step-{step:03d}.jsonl",
                      [dict(**p,alignscore=v["alignscore"]) for p,v in zip(preds,scored["scores"])])
            history.append(dict(step=step,alignscore=this_score,n=len(dev),seconds=elapsed))
            save(root/"dev_history.json",history)
            if choose(history)["step"]==step:
                save_checkpoint(net,folder/"best",step)
            print(now(),size, "dev",step,this_score,"best",choose(history)["step"],flush=True)
            progress.update(step=step,wall=prior+time.perf_counter()-started,
                            peak_bytes=max(progress["peak_bytes"],peak(device) or 0))
            if not pilot and step<hp["steps"]:
                _snapshot(net,opt,state,device,progress)
    sync(device)
    elapsed=prior+time.perf_counter()-started
    best=choose(history)
    hashes=verify_checkpoint(folder/"best")
    require(load(folder/"best"/"projection.json")["step"]==best["step"], "Selected step mismatch")
    params=dict(training_wall_seconds=elapsed,development_seconds=progress["dev_time"],
                training_peak_gpu_bytes=progress["peak_bytes"] or None,
                training_peak_gpu_reason="cpu_only" if device.type=="cpu" else None,
                training_hardware=hardware(device), trainable_parameters=sum(p.numel() for p in net.parameters() if p.requires_grad),
                total_parameters=count, generation_parameters=base_count,projection_parameters=count-base_count,
                model_weight_bytes=sum((folder/"best"/f).stat().st_size for f in hashes if f.endswith(".safetensors")),
                generation_weight_bytes=(folder/"best"/"model.safetensors").stat().st_size,
                optimizer_updates=hp["steps"], dialogue_draws=hp["steps"]*hp["gradient_accumulation"])
    save(root/"training_resources.json",params)
    cfg.update(selected_update=best["step"], selected_checkpoint="checkpoints/best",
               checkpoint_hashes=hashes, best_dev_alignscore=best["alignscore"])
    save(root/"checkpoint.json",dict(update=best["step"],files=hashes,location="checkpoints/best",
          reproduce=f"python work_packages/s360905/run.py {'pilot' if pilot else 'train'} --model {size} --seed 42"))
    save(cfgfile,cfg)
    if state.exists():
        state.unlink()
    return dict(model=size,selected_update=best["step"],best_dev=best["alignscore"],elapsed=elapsed)


def reload_selected(size,pilot=False):
    seed_all()
    device = get_device()
    root = run_dir(size,pilot)
    cfg=checked_config(size,pilot)
    require(cfg["selected_update"], "Select the dev checkpoint first")
    folder=root / cfg["selected_checkpoint"]
    require(cfg["checkpoint_hashes"] == load(folder/"sha256.json"), "Checkpoint lineage changed")
    net,tok=load_model(size,device,folder)
    net.eval()
    return net,tok,device,cfg


def predict(size, pilot=False):
    root = run_dir(size,pilot)
    net,tok,device,cfg = reload_selected(size,pilot)
    require(hardware(device)==cfg["hardware"],"Generation environment changed")
    predfile=root/"predictions.jsonl"
    resfile=root/"generation_resources.json"
    if resfile.exists():
        require(sha(predfile)==load(resfile)["predictions_sha256"],"Prediction checksum mismatch")
        return {"reused":True,"predictions":len(rows(predfile))}
    data = inputs(test=not pilot)
    examples = data["dev"][:2] if pilot else data["test"]
    generate(net,tok,data["dev"][:4],device)
    # The projection does not participate in generation or memory accounting.
    del net.project
    gc.collect()
    if device.type=="cuda":
        torch.cuda.empty_cache()
    peak(device,reset=True)
    sync(device)
    start = time.perf_counter()
    predictions=[]
    for i in range(0,len(examples),25):
        generated=generate(net,tok,examples[i:i+25],device)
        predictions.extend(dict(run_id=cfg["run_id"],**r) for r in generated)
        print(now(),size,"generated",len(predictions),"/",len(examples),flush=True)
    sync(device)
    wall=time.perf_counter()-start
    memory=peak(device)
    require([p["id"] for p in predictions]==[r["id"] for r in examples],"Prediction order changed")
    save_rows(predfile,predictions)
    res=dict(predictions_sha256=sha(predfile),generation_wall_seconds=wall,seconds_per_example=wall/len(examples),
             generated_tokens_per_second=sum(p["generated_tokens"] for p in predictions)/wall,
             generation_peak_gpu_bytes=memory,generation_peak_gpu_reason="cpu_only" if device.type=="cpu" else None,
             generation_hardware=hardware(device),batch_size=1,warmup_count=4)
    save(resfile,res)
    return dict(model=size,n=len(predictions),seconds=wall)
