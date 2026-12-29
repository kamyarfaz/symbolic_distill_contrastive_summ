# Frozen E2 · AlignScore comparison (s360905)

The [29 December scope change](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/blob/81908a9ffcd4d96dae292daa21c8ff4d94650e49/PROJECT_PLAN.md#scope-change-29-december-2026) assigns the automatic comparison to s360905. This directory is the comparison component of the shared Frozen package. It leaves the common `runs/` directory and the shared runner available to s364094. s351677 owns the human audit summary and final Section 5.5 text. No code here reads an annotation workbook.

## Results for the Section 5.5 author

On these 60 supplied pairs, AlignScore ranked every intended positive above its paired negative. The mean AlignScore gap was 0.6052 on the 0–1 score scale and the smallest gap was 0.1686. Consequently, agreement with AlignScore here equals preference for the teacher's intended positive. The two measures give the same evidence on this sample.

| Frozen checkpoint | Matches | Agreement | 95% dialogue interval |
| --- | ---: | ---: | ---: |
| FLAN-T5-small | 53/60 | 88.3% | 80.0–96.7% |
| FLAN-T5-base | 56/60 | 93.3% | 86.7–98.3% |

Three pairs from three different dialogues changed from disagreement to agreement, with none in the opposite direction. The paired increase was 5.0 percentage points (95% interval 0.0 to 10.0 points). The interval includes zero. This comparison uses 20 source dialogues and supplied alternatives. It cannot establish the factual accuracy of generated summaries or validate the teacher's labels. The manual audit is a separate source of evidence.

![Counts for both three-way decision tables](../analysis/metric_disagreement.png)

## Files for assembly

| File | Use |
| --- | --- |
| [alignscore_pairs.jsonl](../analysis/alignscore_pairs.jsonl) | 60 keyed rows, with the two candidate scores, signed gap and decision |
| [alignscore_meta.json](../analysis/alignscore_meta.json) | Evaluator source commit, weight hashes, tokenizer versions, settings, score digest and software |
| [metric_disagreement.csv](../analysis/metric_disagreement.csv) | One 3 × 3 count table per size, including zero cells. Rows are model decisions and columns are AlignScore decisions. |
| [metric_agreement.csv](../analysis/metric_agreement.csv) | Exact match counts, rates and paired intervals. The last row is base minus small, including the signed change in matches. |
| [metric_comparison.json](../analysis/metric_comparison.json) | Run IDs and hashes, decision counts, resampling protocol and results |
| [Figure for the report](../analysis/metric_disagreement.pdf) | Two decision matrices in one vector PDF, also available as a [PNG](../analysis/metric_disagreement.png) |
| [reference/](reference/) | Independent zero-update E2 runs for both sizes, kept outside the team's aggregate input directories |
| [Validation record](validation.txt) | Executed commands, checks and provenance |

The reference runs use the two pinned public FLAN-T5 checkpoints. These are independent measurements for the comparison while the team runs are unavailable. Do not count them as additional models, training seeds or E1 runs. Use the team check below once s364094 supplies both stress files.

## Check the delivered tables without any models

Run these commands in the repository root with LF line endings. Only Python 3.11 and NumPy are needed for these checks. The original data files and this comparison directory suffice.

```bash
MC=work_packages/frozen/metric_compare
uv venv --python 3.11 .venv-compare
source .venv-compare/bin/activate
uv pip install numpy==1.26.4
python "$MC/test_comparison.py" -v
python "$MC/run.py" check --seed 42
python "$MC/run.py" metric-compare --seed 42
```

`check` validates hashes, IDs, signs, tolerance, scores and settings, then recomputes and compares all three result files byte for byte. The last command rebuilds missing outputs. Existing different outputs are refused. The CLI lives inside this component to avoid a name collision in the shared package.

To regenerate the figure in the same comparison environment, install the plot dependencies with `uv pip install -r "$MC/requirements-figure.txt"`, then run `python "$MC/plot.py"`. For new comparison outputs, pass `--analysis "$OUT"`. The matrices display counts. Green cells indicate agreement, amber cells indicate disagreement and grey cells contain no observations.

## Compare against the team's Frozen scores

Use the same `analysis/alignscore_pairs.jsonl` with the two team `runs/flan-t5-{small,base}/seed-42/{config.json,stress_scores.jsonl}` exports. Run from the same environment as above. Point `RUNS` at a separate checkout if needed.

```bash
RUNS=work_packages/frozen/runs
OUT=$(mktemp -d)
python "$MC/run.py" metric-compare --seed 42 --runs-root "$RUNS" --out-dir "$OUT"
python "$MC/run.py" check --seed 42 --runs-root "$RUNS" --out-dir "$OUT"
```

The output records the number of decisions that changed from the independent replay for each size. If both counts are zero, both agreement matrices and all intervals match. Otherwise inspect the differences and use the team comparison for final assembly. Keep the corresponding input identities and hashes together with the tables. Never substitute fine-tuned checkpoints for the Frozen models.

## Reproduce the full CPU experiment

The measured environment was Linux x86-64, CPython 3.11.18, PyTorch 2.6.0+cpu, Transformers 4.30.2 and FP32. The [lock file](requirements-linux-cpu.txt) includes the Linux CPU wheel and the spaCy English model. The scoring stages use only [our own existing helpers](../../s360905/) and the two repository data files. The [asset lock](../../s360905/assets.lock.json) records immutable public revisions and weight hashes. No trained PairContrast checkpoint or paid service is required.

```bash
MC=work_packages/frozen/metric_compare
P=work_packages/s360905
uv venv --python 3.11.18 .venv-frozen
source .venv-frozen/bin/activate
uv pip install -r "$MC/requirements-linux-cpu.txt"
uv pip check
python "$P/setup_assets.py" --assets alignscore roberta small base --skip-nltk --skip-sources
(cd "$P" && python -c 'from setup_assets import checkout; checkout("AlignScore")')
python -m nltk.downloader -d "$P/.nltk" punkt_tab

REPLAY=$(mktemp -d)
python "$MC/run.py" reference --model small --seed 42 --root "$REPLAY"
python "$MC/run.py" reference --model base --seed 42 --root "$REPLAY"
python "$MC/run.py" alignscore --seed 42 --root "$REPLAY"
python "$MC/run.py" metric-compare --seed 42 --root "$REPLAY"
python "$MC/run.py" check --seed 42 --root "$REPLAY"
```

A fresh directory prevents overwriting the submitted run when the platform or floating-point results differ. For the automatic metric alone, only the `alignscore` and `roberta` assets and the official evaluator are needed. The verified legacy Lightning checkpoint is loaded with the pinned [adapter](../../s360905/metric_worker.py). Use the published hash-checked files only.

## Interpretation

We reconstruct the split from the two SHA-256-checked source files. Row 38 overlaps test ID 13809894. After excluding it, sort by the stable hash of the normalized dialogue and use the final 20 dialogues in order. Preserve candidate indices 0, 1 and 2. The join key is the full dialogue ID and the original pair index.

- **AlignScore** uses the full original dialogue and the supplied positive and negative summary separately. No teacher error explanations or reference summary enter the model. We use [official AlignScore-base](https://github.com/yuh-zha/AlignScore/tree/a0936d5afee642a46b22f6c02a163478447aa493) with RoBERTa-base and `nli_sp`. This revision uses NLTK sentence boundaries for that mode and loads spaCy's English model. It takes the best context-chunk entailment score for each candidate sentence and averages over sentences.
- **Frozen FLAN-T5** scores each full target under teacher forcing with the normalized, prefixed source truncated to 512 tokens. The score is the mean natural log probability of valid tokens, including EOS and excluding padding and decoder start. There is no training or checkpoint selection. An independent check compares the token-weighted reduction to the model's cross-entropy on each dialogue.
- **Agreement** compares the signs of the two positive-minus-negative gaps, since the metrics have different units. Gaps within ±1e−8 inclusive are ties. A tie matches only another tie. A match also includes cases where both systems prefer the intended negative. Exact agreement cannot establish factual accuracy.
- **Uncertainty** uses 2,000 draws of 20 dialogue IDs with replacement (NumPy PCG64, seed 2026). Each draw keeps all three pairs and both model sizes together. We take the 2.5th and 97.5th percentiles of each resampled rate and of the within-draw base-minus-small difference. These intervals reflect the 20-dialogue sample only.

ChatGPT/Codex assisted with implementation, execution, validation and documentation. The manual audit remains independent of these scores.
