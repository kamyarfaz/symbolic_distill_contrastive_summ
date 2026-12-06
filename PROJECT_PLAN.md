# RAWR — DNLP project plan

- **Team:** 32, RAWR
- **Topic:** T2 — Text Summarization / Paraphrasing
- **Member order:** s341418 → s351677 → s364094 → s360905 → s359602
- **Revised:** 6 December 2026
- **Independent work starts:** 6 December 2026, for all five members
- **Individual packages due:** 26 December 2026
- **Final internal deadline:** **30 December 2026, 18:00 Europe/Rome**

## 1. Working arrangement

**All five members can start immediately.** The member order above is the order in which the assignments are listed; it is not a sequence of waiting periods.

Each person owns an end-to-end study: local data loading, their method, experiments, evaluation, analysis and report text. Their required inputs are the files already in this repository and public pretrained checkpoints. No individual package requires another member's unfinished code, generated data, trained checkpoint, metric service or report section.

Everyone follows the fixed protocol in this document and exports results in the same format. The final team report combines the completed packages. That final assembly is shared work; it does not prevent anyone from completing their individual study independently.

### Changes from the 5 December plan

- s341418 owns the complete MLE study instead of being responsible for preparing inputs for everyone.
- s351677 owns the complete SeqDistill study.
- s364094 and s360905 own complete MarginContrast and PairContrast studies respectively, including their own scoring.
- s359602 owns a standalone frozen-model benchmark and metric analysis; their work does not require the other four members' predictions.
- E1 remains a student-size/efficiency study.
- **E2 becomes a factual-error stress study using existing positive/negative pairs.** This replaces the earlier plan to wait for a newly generated negative-training corpus. New negative generation is optional future work.
- The earlier shared-data handoffs, central evaluation bottleneck and serial prerequisites are removed. This revision supersedes the assignments and dates in the earlier PDF plan.

## 2. Professor's requirements

**The governing brief is `Projects2026-2027.pdf`.** The proposed organization, deadlines and experiments must follow that brief and any subsequent clarification from the professor.

| Requirement | Application in this plan |
| --- | --- |
| Assigned T2 paper | Understand and implement methods from *Factual Dialogue Summarization via Learning from Large Language Models*. |
| Extensions absent from the original paper | Propose E1 and E2 below. Discuss the revised scope with Lorenzo Vaiani at consulting; novelty here means an additional study beyond this paper, not a claim of novelty across the research literature. |
| Distinct individual contribution | Each member is the main contributor for their own method-specific component of **both extensions**. Record design, implementation and experiments without overlapping claims of main ownership. |
| Reproducibility | Include dependency versions, data/model references, configuration, commands, seeds, logs and results. |
| Report | English LaTeX using the IEEE conference template: maximum **4 main pages**, up to **3 pages for bibliography/appendices**, and up to **1 page for the mandatory individual-contribution statement**, placed last. Include the repository link. |
| Oral discussion | All five members attend and understand their own contribution and the full project. Prepare within the stated 20-minute overall discussion. |
| Official submission | Submit report and code through the Didactic Portal at least one week before the examination session ends. |

The grading categories are report (2 points), reproducibility (1), oral discussion (2), extensions (3), and individual contribution (2). Each extension can earn up to 1.5 extension points; the proposed studies do not guarantee full marks.

**30 December is our internal deadline.** The equal-effort estimate and the specific experimental choices below are team planning decisions, not additional professor requirements.

## 3. Goal and research questions

Build and analyze dialogue summarizers that produce informative summaries supported by the source conversation. The paper transfers textual knowledge from a large teacher through positive summaries and factually corrupted negatives.

| Study | Training signal |
| --- | --- |
| MLE | Human reference summaries and cross-entropy. |
| SeqDistill | Human references plus teacher-generated positive summaries and cross-entropy. |
| MarginContrast | Generation loss plus a margin separating positive and negative summary likelihoods. |
| PairContrast | Generation loss plus contrastive learning on decoder representations. |
| Frozen checkpoint benchmark | Public pretrained checkpoints used without project fine-tuning; a separate reference condition. |

### E1 — Student size and efficiency

Compare [FLAN-T5-small](https://huggingface.co/google/flan-t5-small) and [FLAN-T5-base](https://huggingface.co/google/flan-t5-base) within each member's study. Measure factuality and other quality dimensions alongside time, peak GPU memory, model size and generation speed.

**Question:** How does student size change quality and resource use for each training method and for the frozen reference condition?

The paper evaluates large student model families. This proposed within-family small/base study extends that setup. Repeating the paper's existing data-size or contrastive-pair-count experiments alone would not constitute this extension.

### E2 — Sensitivity to factual errors

Use a common held-out set of the released positive/negative summary pairs. Each member scores both alternatives using their own checkpoints and analyzes when the model prefers the intended positive summary.

**Question:** Does the model distinguish an intended factual summary from its corrupted version, and how does that preference change with student size and the amount of textual editing?

This is a proposed study of the student models' likelihood preferences and negative difficulty. It is separate from changing the number of contrastive pairs or repeating the paper's final generated-summary evaluation. No new teacher API calls or another member's data generator are needed.

## 4. Fixed inputs available to everyone

Use the existing repository files as the common starting point. Each member implements the small loader/adaptor needed by their own method. Reusing an available helper is optional; finishing a package must not require a helper that another person has yet to write.

| File | Contents | SHA-256 |
| --- | --- | --- |
| `data/samsum_contrast_200.jsonl` | 200 dialogues with a human reference and three positive/negative summary pairs each. | `0d0ed8923cc2cd1066e58292b7d1f8c5b5af1fc68f67d4f127a66c2db5383020` |
| `data/samsum.test.json` | 819 test records, stored as JSON Lines despite the `.json` extension. | `020c2fc43360a2c5d4655cf32e818f2ca48c3511dcd3a0433b74ebae19e2061f` |

### Deterministic split protocol

The 6 December data inspection found **one exact dialogue overlap after line-ending/outer-whitespace normalization**: augmented row 38 (1-based) also occurs as test ID `13809894`. Exclude that augmented record before building the experimental splits. This exact-match check does not establish that all semantic or near duplicates are absent.

Everyone independently follows these rules:

1. Parse both files as JSON Lines.
2. Normalize dialogue text by replacing `\r\n` with `\n`, then applying `strip()`; preserve internal spacing and case.
3. Remove augmented records whose normalized dialogue appears in the test file. Compare source text only; test reference summaries are not used to select training data or tune models.
4. For each remaining record, compute the hexadecimal SHA-256 of the UTF-8 string `"rawr-2026-v2\n" + normalized_dialogue`. Use this as its stable ID and sorting key.
5. Sort ascending by that key. The **first 159 records are training**, the **next 20 are development**, and the **last 20 are the E2 stress set**.
6. Keep all references and generated variants of one dialogue in its assigned split. The stress set contains **60 positive/negative pairs**. Never train on its dialogues or use it for checkpoint selection.
7. Use the 819-record test file for final generated-summary evaluation. Retain its original IDs in prediction exports.

This protocol is fully specified now; no member needs to wait for a split manifest from another person. Each package exports its own manifest so that matching inputs can be checked during final assembly.

The mandatory study is a **low-data adaptation**, not an exact numerical reproduction of the paper's full-data experiments. Larger datasets, new augmentation and additional architectures are optional after the independent packages are complete.

## 5. Five independent work packages

Use separate working branches and keep new scripts/configurations/results under an owned directory such as `work_packages/<student_id>/`. Each owner provides a runnable entry point. Method-specific upstream repairs can be carried locally in that package, with attribution, so no one must wait for another member to edit a shared file.

### 1 — s341418: MLE study

**Inputs:** the fixed repository data, this protocol and the two public student checkpoints.

- Implement the local split loader and human-reference-only training view.
- Repair or adapt the MLE entry point and supply its dependency file, seed handling, checkpoint saving/reloading and prediction command.
- **E1 ownership:** train and compare small/base MLE models; analyze quality, resource use and the effect of source-length/truncation groups.
- **E2 ownership:** measure positive/negative likelihood preference for the MLE checkpoints; analyze errors by edit distance and summary-length difference.
- Score your own generated summaries and stress pairs. Prepare your own figures, result table and report fragment.

**Done when:** another person can run the package from the stated inputs and reproduce a sample prediction, its scores and the MLE result table. No SeqDistill or contrastive-model result is required to finish this study.

### 2 — s351677: SeqDistill study

**Inputs:** the same fixed data/protocol and public checkpoints; no MLE checkpoint or converter is required.

- Implement the local training view using human references and teacher-positive summaries; keep all variants within their dialogue's split.
- Supply a standalone SeqDistill runner, environment, seed handling and prediction command.
- **E1 ownership:** compare small/base SeqDistill models; analyze quality, resource use and generated-summary length/overlap with references.
- **E2 ownership:** measure likelihood preference for the SeqDistill checkpoints; analyze failure cases where a fluent corrupted summary receives higher probability.
- Produce your own scores, figures and report fragment. Comparison against another member's model is reserved for final assembly.

**Done when:** the SeqDistill training, inference, evaluation and write-up are complete using only the fixed inputs.

### 3 — s364094: MarginContrast study

**Inputs:** the fixed nested contrastive records and public checkpoints; no baseline predictions or new negatives are required.

- Implement your local loader/collator and repair trainer imports, the missing utility import and custom forward/generation behavior.
- Audit padding-aware length normalization and target/contrast-set separation against the paper. Document methodological corrections.
- **E1 ownership:** compare small/base MarginContrast quality and resource use.
- **E2 ownership:** evaluate held-out likelihood preference and margin distributions; analyze which corrupted summaries still score above their positives.
- Run and score your own models; deliver your method-specific analysis and report fragment.

**Done when:** training, reload, generation, both extension analyses and the documented loss implementation are complete within this package.

### 4 — s360905: PairContrast study

**Inputs:** the fixed contrastive records and public checkpoints; no MarginContrast component or checkpoint is required.

- Implement your local loader/collator and repair the trainer import, pair masks, random seeding and custom T5 forward/generation behavior.
- Seed model/data construction before random sampling. Audit positive-set membership against the paper and record corrections.
- **E1 ownership:** compare small/base PairContrast quality and resource use.
- **E2 ownership:** evaluate likelihood preference for PairContrast checkpoints; relate failure cases to representation-level training without assuming that good representation separation guarantees correct generation.
- Produce your own scoring outputs, figures and report fragment.

**Done when:** the complete PairContrast package and both extension analyses run independently from the fixed inputs.

### 5 — s359602: Frozen-model benchmark and metric analysis

**Inputs:** the fixed source data and public small/base checkpoints; no teammate's trained model or predictions are required.

- Implement an independent inference/scoring package for the two frozen checkpoints using the same input prefix and decoding settings.
- **E1 ownership:** benchmark frozen-model quality, latency, throughput, memory and checkpoint size. These results provide a reference condition before project fine-tuning.
- **E2 ownership:** compute frozen-model likelihood preference; compare it with AlignScore discrimination on the same positive/negative pairs. Implement confidence intervals and audit a fixed sample of the provided contrast labels against the dialogue.
- Own the metric-disagreement analysis and its report fragment. Label the manual audit as a single-reviewer analysis unless additional independent ratings are actually obtained.
- Make any general aggregation tool accept the agreed result schema. Demonstrate it using your own real outputs; importing the other four packages is a later integration convenience.

**Done when:** both frozen-model studies, the metric comparison, uncertainty analysis and report fragment are complete without teammate outputs.

### Contribution matrix

| Member | Distinct main contribution to E1 | Distinct main contribution to E2 |
| --- | --- | --- |
| **s341418** | MLE small/base study and source-length analysis. | MLE likelihood-preference and difficulty analysis. |
| **s351677** | SeqDistill small/base study and output-length analysis. | SeqDistill likelihood-preference and failure analysis. |
| **s364094** | MarginContrast small/base study. | MarginContrast preference and margin-distribution analysis. |
| **s360905** | PairContrast small/base study. | PairContrast preference and representation/generation failure analysis. |
| **s359602** | Frozen small/base inference and resource benchmark. | Frozen-model versus AlignScore discrimination, uncertainty and label audit. |

Common evaluation rules are shared infrastructure. Main ownership is claimed for the distinct method-specific implementation, experiment and analysis, not for duplicating a common metric formula.

## 6. Experimental contract

### Common training and generation settings

- The released code targets `transformers==4.30.2`. Each owner pins a compatible environment for their package and records any version change; no central environment delivery is required.
- Use the exact same split protocol, source prefix `summarize: `, source limit 512 tokens and target limit 128 tokens.
- Initial training configuration: learning rate `3e-5`, effective batch size 8, up to 300 optimizer updates, development evaluation every 50 updates, seed 42. Record per-device batch size and gradient accumulation. These are bounded low-data project settings, not the paper's 15,000-update schedule.
- MLE samples only human targets. SeqDistill samples uniformly from the human target and three teacher positives for each selected dialogue. Contrastive owners use the paper's generation/contrast-set convention and record any corrections to the released code.
- Use development AlignScore for checkpoint choice. Any loss-weight/margin tuning uses only development data and a declared search budget. Keep the final test and E2 stress sets untouched during these choices.
- Disable recurring test-set generation in the released trainers. Training-time evaluation uses development data; final test generation runs after the checkpoint is frozen.
- Use four-beam deterministic generation and a consistent 128-token output limit; record the exact generation configuration and metric scale.
- Complete one run for each size first. Additional seeds 43 and 44 are optional when each owner's measured compute budget permits. Report the actual seed count; do not imply that one-seed results establish training stability.
- s359602 uses the same generation settings but does not fine-tune the frozen models.

There are **eight mandatory fine-tuning configurations** across the first four members and **two frozen inference configurations** for s359602. E2 uses each owner's existing checkpoints and adds scoring work, not extra training configurations. Three seeds for all trained configurations would require 24 fits and is a resource-dependent target.

### Scoring without another member's evaluator

Each owner supplies their own working scoring command using the released evaluation tools or a local adapter:

- AlignScore for generated-summary factual consistency.
- UniEval for coherence, fluency and relevance.
- ROUGE-1/2/L for reference overlap.
- Summary length, training time, generation time, peak GPU memory and output tokens per second for interpretation.

The included SAMSum test file must be loaded as JSON Lines with `text` as the dialogue column. Preserve record IDs and record evaluator checkpoint/library versions. A helper from s359602 may be reused when available, but is not a prerequisite.

Use matched hardware, precision, inference batch size, warm-up and decoding settings for speed comparisons. When hardware or metric versions differ, keep the corresponding comparisons separate. Keep enough compute time for scoring and failures rather than allocating the entire budget to training.

### E2 definition

For each held-out positive/negative pair, compute each summary's teacher-forced conditional log-likelihood under your own model, normalized by the number of valid target tokens. Ignore padding consistently and record the token convention.

- `gap = score(positive) - score(negative)`.
- Report average gap and preference agreement: 1 for a positive gap, 0 for a negative gap, and 0.5 for a tie, using a fixed numerical tolerance of `1e-8`.
- Measure difficulty using word-level Levenshtein distance divided by the larger word count. Use the same bins for everyone: at most 0.15, above 0.15 through 0.30, and above 0.30. Report counts and leave empty bins empty.
- Also report positive/negative length differences. Greater lexical similarity is an operational difficulty measure, not proof of semantic difficulty.
- For uncertainty, resample by **dialogue**, keeping its three pairs together. With only 20 stress dialogues, treat subgroup conclusions as exploratory.

The provided positives/negatives are teacher-generated labels. Report **agreement with the intended contrast labels**, not verified factual accuracy. s359602's independent audit documents label reliability; it is not needed to compute the other members' predefined metrics. The audit does not silently change the common evaluation set.

### Common output format

Each owner exports the following inside their package:

| Output | Required contents |
| --- | --- |
| `README.md` | Environment setup and commands for data preparation, training where applicable, generation and scoring. |
| `config.json` | Method, checkpoint/revision, seed, split protocol version, training/decoding settings and evaluator versions. |
| `split_manifest.json` | Stable IDs, assigned splits, source-file hashes and excluded overlap. |
| `predictions.jsonl` | One record per input: `id`, `method`, `model`, `seed`, `prediction`. |
| `metrics.json` | Quality/resource results, metric scales, hardware, sample counts and actual seed counts. |
| `stress_scores.jsonl` | Stable dialogue ID, pair index, positive/negative scores, gap, preference, edit-distance bin and lengths. |
| `report.tex` | Approximately half a main-report page of polished method/results text, with a compact result table or figure reference. |
| `contribution.md` | Owned implementation, experiments and analysis for E1 and E2, with code/result references. |

These are planned deliverables; no training or implementation is claimed complete by this plan.

## 7. Schedule — everyone starts together

All dates are December 2026. **Every row applies independently to every member.** Nobody waits for another row to be completed by someone else.

| Dates | Each member's deliverable |
| --- | --- |
| **6–9 Dec** | Read the paper/brief, prepare an individual environment and compute route, implement the fixed split protocol, and document the owned study. Discuss the revised extension scope at consulting. |
| **10–13 Dec** | Complete a small end-to-end pilot of the owned package, including generation and scoring. s359602 pilots frozen inference and metric analysis. |
| **14–18 Dec** | Complete E1 small/base runs and collect quality/resource measurements. |
| **19–22 Dec** | Complete E2 scoring, difficulty analysis and method-specific examples. Repeat seeds only within the available budget. |
| **23–26 Dec** | Finish the independent package, report fragment, figures, contribution statement and reproduction instructions. **Individual completion: 26 Dec.** |
| **27–29 Dec** | Combine completed exports and LaTeX fragments; check comparability, page limits and contribution ownership; rehearse the oral discussion. |
| **30 Dec** | Freeze and deliver the complete internal package by **18:00 Europe/Rome**. |

### Equal workload

Target approximately **40 focused hours per person**, excluding unattended GPU time:

| Work | Hours |
| --- | ---: |
| Reading, design and environment/data setup | 4 |
| Owned implementation and end-to-end runner | 12 |
| E1 experiments and analysis | 8 |
| E2 experiments and analysis | 8 |
| Report, reproduction instructions and final assembly | 8 |
| **Total per member** | **40** |

The first two members have simpler training objectives and therefore own additional length/difficulty analyses. s359602 has no training runs and instead owns the frozen benchmark, metric comparison, uncertainty tooling and label audit. These compensate for the additional repair work in the contrastive methods.

Review actual effort on 13 and 20 December. Rebalance optional analyses or discrete owned tasks if estimates are wrong, while retaining a distinct contribution to both extensions for each member. Equal hours are a planning target, not a claim that the methods have identical complexity.

## 8. Final assembly and completion criteria

A member's package is independently complete when all of the following hold:

- [ ] It starts from the fixed available inputs and does not require an unfinished teammate artifact.
- [ ] It includes both student sizes, the owner's E1 and E2 results, and reproducible commands.
- [ ] It contains genuine outputs, actual run counts and documented limitations.
- [ ] Its report fragment and contribution statement are ready to combine.

The final team package additionally requires:

- [ ] All five independently completed packages and matching result schemas.
- [ ] A combined comparison that separates training methods, frozen reference models, hardware differences and metric-version differences.
- [ ] A concise English IEEE-format LaTeX report within the professor's page limits, with an approximately 250-word abstract, problem formalization, methodology, experiments, conclusions and lessons learned.
- [ ] A mandatory final-page contribution statement identifying each member's main part of both extensions.
- [ ] Source code, data/model references, configurations, seeds, logs, checkpoint locations and reproduction commands.
- [ ] Preparation by all five members for the mandatory oral discussion.

Final report assembly necessarily combines completed work. It is not assigned as s359602's sole research contribution or as a service required by the other four packages. Each member supplies finished text/results and shares the final assembly workload.

If a package cannot be completed, document the missing evidence and address the scope with the team/professor; do not replace absent results with invented or fixture values. The rest of the members can continue their independent studies.

## 9. Resources and sources

Compute access remains an individual setup requirement. The local NVIDIA tool reported a driver/library mismatch during the 5 December review; that observation should be rechecked rather than treated as the current state of every member's machine. No package is assigned another member's environment as a prerequisite.

- **Professor's brief:** `Projects2026-2027.pdf`, supplied in the DNLP workspace and through course materials; it governs the project requirements.
- **Paper:** Rongxin Zhu, Jey Han Lau and Jianzhong Qi. [Factual Dialogue Summarization via Learning from Large Language Models](https://aclanthology.org/2025.coling-main.302/). COLING 2025, pp. 4474–4492, including the appendices.
- **Team repository:** [kamyarfaz/symbolic_distill_contrastive_summ](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ). This revision replaces the work allocation recorded in `b764c0c`.
- **Upstream:** [731935354/symbolic_distill_contrastive_summ](https://github.com/731935354/symbolic_distill_contrastive_summ); inherited implementation reviewed from `d29d2bc`.
- **Checkpoints:** Google's [FLAN-T5-small](https://huggingface.co/google/flan-t5-small) and [FLAN-T5-base](https://huggingface.co/google/flan-t5-base).
- **Membership:** supplied official-assignment roster for Team 32, RAWR.

This is a proposed independent-work organization under the professor's brief. Record agreed changes to scope and experimental settings here so all five packages remain interpretable together.
