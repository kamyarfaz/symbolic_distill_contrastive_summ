# Implementation and execution notes

## 6 December 2026

- Scope: only s341418's MLE package, under `work_packages/s341418/`.
- Eight-hour progress review created: `dnlp-s341418-progress-check`, active in this chat.
- Input preparation and checks passed: 159 train / 20 dev / 20 stress / 819 test;
  exactly one overlap excluded, matching the team protocol.
- First focused validation run: **21 passed**. See `test_package.py` and validation logs.
- Isolated Python 3.11 environment created. Torch 2.6.0+cu124 and Transformers 4.30.2.
- `nvidia-smi` cannot initialize NVML because kernel module 595.99.02 and NVML 595.112
  differ. The user offered to restore the local GPU.
- Subsequent **actual CUDA forward/backward execution succeeded on the RTX 2080 Ti**;
  the synthetic probe is recorded in `logs/gpu_probe.json`. No system driver was changed.
  NVML's warning alone did not establish that CUDA computation was blocked.
- Public model/evaluator assets are downloaded and pinned in `assets.lock.json`.
- The small pilot passed training, checkpoint reload, all three metrics and six dev pairs.
  Its first UniEval attempt found missing `prettytable`; version 3.12.0 was installed
  and added to the setup requirements. The successful retry is preserved in the log.
- The base pilot and final experimental status must be read from `status.md` and command logs.

## Reproducibility limits

The package may be implementation-complete before experiments finish. Never treat
unit fixtures or the two-update development pilot as final evidence. Resource measurements
use PyTorch's allocated-memory counters and synchronized timing; these do not claim total
board memory or power measurements from NVML. See `method_notes.md` for dependency adaptations.
