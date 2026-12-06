# s341418 contribution statement — working draft

## E1: MLE small/base adaptation and source-length analysis

Owned package: `work_packages/s341418/`. The implementation covers the independently
reconstructed data split, human-only MLE training, checkpoint selection/reload,
ID-aligned quality/resource evaluation and source-length analysis.

Evidence files: `data.py`, `method.py`, `evaluation.py`, `analysis.py`, the two final
run directories, and `analysis/source_length.csv` when generated from completed runs.
Actual executed final experiments: **PENDING**. See `status.md` and command logs.

## E2: MLE likelihood preference and factual-error difficulty

The implementation scores full positive/negative targets, ignores padding, uses the
fixed tie tolerance and edit bins, groups by signed length difference, and calculates
dialogue-cluster confidence intervals and paired small/base differences.

Evidence files: `evaluation.py`, `analysis.py`, `stress_scores.jsonl`,
`analysis/mle_difficulty.csv`, and reviewed failure examples when available.
Actual final results/source-based interpretations: **PENDING**.

## Assistance, ownership and review

AI assisted code and documentation preparation. This statement must be reviewed by
s341418 to describe their actual ideas/design, implementation review and executed
experiments accurately. The main contribution is the MLE component of both extensions;
no main ownership is claimed over teammates' methods or duplicated metric definitions.
