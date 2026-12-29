# PairContrast · s360905 · RAWR Team 32

This is the [Section 5.4 study](../../PROJECT_PLAN.md) for SAMSum. The question is whether increasing FLAN-T5 size changes the quality and cost of summarization (E1) or its preference for the teacher's intended positive summary (E2).

Start with [the findings](RESULTS.md), [implementation notes](method_notes.md) and [the command record](status.md). The article fragment is [report.tex](report.tex). See [contribution.md](contribution.md) for attribution and [oral_notes.md](oral_notes.md) for a short walkthrough.

The [29 December scope change](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/blob/81908a9ffcd4d96dae292daa21c8ff4d94650e49/PROJECT_PLAN.md#scope-change-29-december-2026) also assigns s360905 the [Frozen E2 metric comparison](../frozen/metric_compare/README.md). The [results and conclusions review](results_review.md) checks the available fine-tuned method fragments for assembly. The original PairContrast experiments are unchanged.

| Evidence | Contents |
| --- | --- |
| [E1](analysis/e1.csv) | Seven quality means, selected update, training and generation resources |
| [E2](analysis/e2.csv) and [edit bins](analysis/edit_bins.csv) | Dialogue bootstrap intervals, paired base minus small, lexical edit subgroups |
| [Representation rows](analysis/representation.csv) and [examples](analysis/examples.md) | Three positive-positive and nine positive-negative cosines per dialogue, compared with language model preferences |
| [Diagnostics](analysis/diagnostics.csv) | Pair wins, ties and losses, cosine means, loss summaries and generation length checks |
| [Training curves](analysis/loss_curves.pdf) and [representation figure](analysis/representation.pdf) | Vector plots for report assembly, with PNG previews in the same folder |
| [Small](runs/flan-t5-small/seed-42/) and [base](runs/flan-t5-base/seed-42/) | Resolved configuration, development history, training log, checkpoint digests, predictions, raw metrics, per-item joins, resource measurements, E2 scores |
| [Pilot evidence](pilot/) | Separate train/dev smoke tests with one update per size. Excluded from final analysis. |

## Inspect the saved results without retraining

Run PowerShell from the repository root. Clone with LF line endings. On a pre-existing Windows checkout with converted input files, use a fresh clone to preserve the byte hashes. Git and [uv](https://docs.astral.sh/uv/) are prerequisites. The recorded versions were Git 2.55.0.windows.5 and uv 0.12.23.

```powershell
git clone -c core.autocrlf=false --branch work/s360905 https://github.com/kamyarfaz/symbolic_distill_contrastive_summ.git rawr-inspect
Set-Location rawr-inspect
$p = 'work_packages/s360905'
uv venv --python 3.11.17 "$p/.venv-eval"
$eval = (Resolve-Path "$p/.venv-eval/Scripts/python.exe").Path
uv pip install --python $eval -r "$p/requirements-alignscore.txt"
& $eval "$p/run.py" check --stage data
& $eval -m pytest -q -p no:cacheprovider "$p/test_package.py" --disable-warnings --tb=short
& $eval "$p/run.py" check --stage exports
```

`exports` checks both final runs without downloading model weights. It checks hashes, selection, counts, order, quality scores, timing identities, edit distances, bootstrap intervals and analysis tables. Every CLI call appends a record to [logs/commands.jsonl](logs/commands.jsonl). To rebuild the figures and tables locally, run `& $eval "$p/run.py" analyze --seed 42`. This also adds the paired bootstrap result to both summaries. The prose readings of the selected dialogues live in [analysis/interpretations.json](analysis/interpretations.json).

## Train in a fresh checkout

Start in a separate parent directory. The sparse checkout below keeps saved results out of the rerun directories while retaining the same code, inputs and report files. This protects the delivered evidence. Large weights and local environments are ignored. If using the merged commit later, substitute its branch for `work/s360905`.

```powershell
git clone -c core.autocrlf=false --no-checkout --branch work/s360905 --single-branch https://github.com/kamyarfaz/symbolic_distill_contrastive_summ.git rawr-retrain
Set-Location rawr-retrain
git sparse-checkout set --no-cone '/data/' '/work_packages/s360905/' '!/work_packages/s360905/runs/' '!/work_packages/s360905/pilot/' '!/work_packages/s360905/logs/'
git checkout
$p = 'work_packages/s360905'
uv venv --python 3.11.17 "$p/.venv-eval"
uv venv --python 3.12.15 "$p/.venv-radeon"
$eval = (Resolve-Path "$p/.venv-eval/Scripts/python.exe").Path
$train = (Resolve-Path "$p/.venv-radeon/Scripts/python.exe").Path
uv pip install --python $eval -r "$p/requirements-alignscore.txt"
uv pip install --python $train -r "$p/requirements.txt"
uv pip check --python $eval
uv pip check --python $train
& $train -c "import torch; assert torch.cuda.is_available(); print(torch.__version__, torch.version.hip, torch.cuda.get_device_name(0))"
& $eval "$p/setup_assets.py"
```

This setup targets the recorded Windows 11 x86-64 machine with AMD Ryzen 7 7800X3D and Radeon RX 7900 XTX. It assumes an already compatible driver. The [Radeon lock](requirements-radeon.lock.txt) pins the official Windows ROCm 7.2.1 wheels, torch 2.9.1+rocm7.2.1 and Transformers 4.57.3. HIP reports 7.2.53211-158bd99533. PyTorch exposes the AMD device through `cuda:0`. Its CUDA runtime field is null. The [CPU lock](requirements-evaluation.lock.txt) pins torch 2.6.0, Transformers 4.30.2, Lightning 1.9.5, spaCy 3.7.5 with en_core_web_sm 3.7.1, rouge-score 0.1.2, NLTK 3.9.1 and plotting dependencies. See [method notes](method_notes.md) for the version choice.

[setup_assets.py](setup_assets.py) fetches public files by exact revision, verifies all five weight SHA-256 values, checks out the official evaluator sources and downloads NLTK punkt and punkt_tab. Run it in the evaluator environment. It can resume interrupted downloads. No paid evaluator, teacher API or teammate package is needed. A few GB of free storage beyond the environments are needed for model assets, retained checkpoints and training state. Allow additional room for the package manager cache.

| Asset | Pinned revision |
| --- | --- |
| [google/flan-t5-small](https://huggingface.co/google/flan-t5-small) | `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab` |
| [google/flan-t5-base](https://huggingface.co/google/flan-t5-base) | `7bcac572ce56db69c1ea7c8af255c5d7c9672fc2` |
| [AlignScore source](https://github.com/yuh-zha/AlignScore) | `a0936d5afee642a46b22f6c02a163478447aa493` |
| [yzha/AlignScore](https://huggingface.co/yzha/AlignScore) | `8509e78d25bb914939fc585c626500c9b2944249` |
| [FacebookAI/roberta-base](https://huggingface.co/FacebookAI/roberta-base) | `e2da8e2f811d1448a5b465c236feacd80ffbac7b` |
| [UniEval source](https://github.com/maszhongming/UniEval) | `d33e7b6cfebe97b2bafe435adbd818230d5a416a` |
| [MingZhong/unieval-sum](https://huggingface.co/MingZhong/unieval-sum) | `ed8da5a8aa01b19d49a5f8738d382ced54b73ad0` |

## Run both extensions

Keep these variables set in the same PowerShell window. AlignScore during training and final evaluation and ROUGE run in the CPU worker. UniEval runs in the Radeon worker. The workers are subprocesses of the named interpreter. Use the same hardware for both sizes.

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PAIR_METRIC_PYTHON = $eval
$env:PAIR_METRIC_DEVICE = 'cpu'
$env:PAIR_UNIEVAL_PYTHON = $train
$env:PAIR_UNIEVAL_DEVICE = 'cuda:0'
$env:PAIR_DEVICE = 'cuda:0'
$env:PAIR_THREADS = '6'
$env:PAIR_METRIC_THREADS = '6'

function Invoke-PairContrastRun {
    & $train -u "$p/run.py" @args
    if ($LASTEXITCODE -ne 0) { throw "PairContrast command failed ($LASTEXITCODE)" }
}
Invoke-PairContrastRun prepare --data-root data
Invoke-PairContrastRun check --stage data
Invoke-PairContrastRun pilot --model small --seed 42
Invoke-PairContrastRun pilot --model base --seed 42
foreach ($size in @('small','base')) {
    Invoke-PairContrastRun train --model $size --seed 42
    Invoke-PairContrastRun predict --model $size --seed 42 --split test
    Invoke-PairContrastRun stress --model $size --seed 42
    Invoke-PairContrastRun score --model $size --seed 42 --metric unieval
    Invoke-PairContrastRun score --model $size --seed 42 --metric alignscore
    Invoke-PairContrastRun score --model $size --seed 42 --metric rouge
}
& $eval "$p/run.py" analyze --seed 42
Invoke-PairContrastRun check --stage exports
Invoke-PairContrastRun check --stage complete
```

All subcommands have `--help`. [run.py](run.py) dispatches to [data.py](data.py), [method.py](method.py), [training.py](training.py), [evaluation.py](evaluation.py), [metric_worker.py](metric_worker.py), [stress.py](stress.py), [analysis.py](analysis.py) and [validation.py](validation.py). [config.json](config.json) defines the agreed protocol and [assets.lock.json](assets.lock.json) defines download identities.

The pilot and small configurations record local source commit `efed33e256cdb7a87e063b69d9f3d8876c9c0ad7`. The identical Git tree `a24e67a2e6417e1696aa94ecb39c53286ce63210` is published as [47af853](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/commit/47af853d5265babeee3348d88fcad7b793fe8c26). The two commit IDs differ because the browser upload combined two local commits. Base training started from [93fa84a](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/commit/93fa84af75ee333ba663273b1146978acba8bc33). Each configuration also records file-level SHA-256 digests. The extra diagnostic table and example formatting were added during analysis. They do not affect either model or its scores.

- Repeat the same command after an interruption. Training snapshots at development boundaries and resumes the data streams and torch RNG state. Scoring saves partial batches of 32 with a prediction digest. Completed predictions and scores are reused only when compatible. Use a fresh checkout for a different configuration.
- The selected weights stay in each local `checkpoints/best` directory. The adjacent tracked `checkpoint.json` gives the exact training command and digests. A clone carries the exports and reproduction recipe. `complete` additionally requires the local weights, pilots, report files and top-three readings. It verifies both heads, regenerates one test example and replays all stress candidates for each size.
- Hardware, kernel and library changes may change the selected updates and the top three example IDs. Re-read those examples and update their interpretations on a new run before claiming a complete review. Keep any regenerated metrics separate from the recorded results.
- **CPU alternative.** With only the evaluation environment, set `$train = $eval` before setting the variables, set both device variables to `'cpu'` and omit the Radeon install and GPU assertion. The CPU path was checked on short updates for both model sizes. The published runs used the Radeon setup. CPU runtimes are not comparable with the reported ones.
