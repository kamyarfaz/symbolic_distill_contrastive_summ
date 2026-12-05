# RAWR — DNLP project plan

- **Team:** 32, RAWR
- **Topic:** T2 — Text Summarization / Paraphrasing
- **Members:** s341418, s351677, s364094, s360905, s359602
- **Planning window:** 4–30 December 2026
- **Internal completion deadline:** **30 December 2026, 18:00 Europe/Rome**
- **Prepared:** 5 December 2026; unfinished 4 December kickoff tasks move into 5–6 December.

This document records the proposed team plan. Work is divided into five parts with approximately equal effort. Everyone implements code, contributes to both extensions, analyzes results, writes part of the report, and prepares for the oral discussion.

## 1. Governing requirements

**The professor's `Projects2026-2027.pdf` is the governing project brief.** This plan organizes our work around that brief. If a planning choice conflicts with the brief or a subsequent clarification from the professor, update the plan accordingly.

| Course requirement | How we address it |
| --- | --- |
| Assigned T2 paper | Understand and implement the dialogue summarization methods in *Factual Dialogue Summarization via Learning from Large Language Models*. |
| Extensions must explore something absent from the original paper | Propose student-size/efficiency and controlled-negative studies. Discuss their scope with Lorenzo Vaiani at the 9 December consulting session. |
| Distinct individual contributions | Give each member main ownership of a component of **each extension**. Record ideas/design, code and experiments; avoid overlapping claims of main ownership. |
| Reproducibility | Provide repository setup, dependency versions, data/model references, configurations, commands and reproducible results. |
| Report | English LaTeX using the IEEE conference template: maximum **4 main pages**, up to **3 pages for bibliography/appendices**, and up to **1 page for the mandatory individual-contribution statement**, placed last. Include an explicit repository link. |
| Oral discussion | All members attend and can explain both their own contribution and the full project. Prepare within the stated 20-minute overall discussion. |
| Official submission | Submit the report and code through the Didactic Portal at least one week before the examination session ends. |

The grading categories are report (2 points), reproducibility (1), oral discussion (2), extensions (3), and individual contribution (2), for a maximum of 10 points. Each extension can earn up to 1.5 extension points; the proposed studies do not guarantee full marks.

**Planning choices:** 30 December is our internal deadline, the approximately 40 hours per member is an effort estimate, and the particular extensions/models below are recommendations. These are separate from the professor's mandatory requirements.

## 2. Project goal and recommended scope

Build a reproducible dialogue summarization system that produces concise, informative summaries supported by the conversation.

The assigned paper uses a large teacher to generate positive summaries and factually corrupted negative summaries, then teaches smaller models to distinguish them. Paraphrasing appears in the alternative generated summaries; the main evaluated task is factual dialogue summarization.

| Method | Training signal |
| --- | --- |
| **MLE** | Human reference summaries, trained with cross-entropy. |
| **SeqDistill** | Human references plus teacher-generated positive summaries. |
| **MarginContrast** | Generation loss plus a margin separating positive and negative summary likelihoods. |
| **PairContrast** | Generation loss plus contrastive learning on decoder representations. |

The recommended scope is **SAMSum, one model family, four methods and two complete extensions**. Start with the released 200-example augmentation for development. Target a larger training-only augmented set if it can be secured by 7 December. Record smaller data/model settings and other changes as deviations from the original paper.

Additional datasets, model families, paid G-Eval and an application interface are stretch work after the required experiments and report are complete.

### Extension E1: Student size and efficiency

Compare [FLAN-T5-small](https://huggingface.co/google/flan-t5-small) and [FLAN-T5-base](https://huggingface.co/google/flan-t5-base) across the four training methods.

Measure factual consistency and other summary-quality dimensions alongside training time, peak GPU memory and generation latency. The research question is how much factuality the smaller student retains and what resources it saves.

The paper compares large model families; it does not report this within-family small/base efficiency study. Its existing experiments on training-data size and number of contrastive pairs should not be presented as our new extensions.

### Extension E2: Controlled negative summaries

Compare the released teacher negatives with a replacement set built using checked speaker/entity, number/date and negation edits.

Keep the dialogues, positive summaries, negative count and training budget matched. Study whether negative construction changes factuality and error types for MarginContrast and PairContrast. Do not assume the controlled negatives will improve performance; an adequately analyzed negative result is still useful.

## 3. Five balanced implementation parts

### Part 1 — s341418: Data and augmentation

- Prepare canonical data records, split manifests and baseline/contrastive converters.
- Check duplicates, source-dialogue provenance and train/dev/test separation.
- Implement the controlled negative generator and its edit/provenance log.
- Deliver data preparation commands, a dataset card and a data-quality analysis.
- Own the data and problem-description contribution to the report.

### Part 2 — s351677: Baselines and run configuration

- Pin a usable training environment and document compute access.
- Repair and run MLE and SeqDistill.
- Implement shared model, seed and decoding configurations and run manifests.
- Implement independent negative-validity checks and matched-set selection for E2.
- Deliver baseline predictions, baseline analysis and the experimental-setup report text.

### Part 3 — s364094: MarginContrast

- Repair the entry point, custom forward/generation path and loss computation.
- Check token-length normalization and separation of the generation target from contrastive positives against the paper.
- Own MarginContrast training and its experiments in both extensions.
- Deliver configurations, predictions, logs and method-specific result analysis.
- Own the corresponding methodology and extension-analysis report text.

### Part 4 — s360905: PairContrast

- Repair trainer imports, the custom forward/generation path and positive-pair masks.
- Seed random operations before dataset and model construction.
- Own PairContrast training and its experiments in both extensions.
- Deliver configurations, predictions, logs and method-specific result analysis.
- Own the corresponding methodology and extension-analysis report text.

### Part 5 — s359602: Evaluation and analysis

- Repair evaluation input loading and implement ID-aligned metric scoring.
- Implement a shared timing/memory benchmark, result aggregation and paired confidence intervals.
- Prepare blinded annotation assignments and aggregate error analysis.
- Own evaluation-method text, consolidated result tables and quality/efficiency plots.
- Maintain the reproducibility command index; each implementation owner supplies their own working commands.

### Distinct ownership within both extensions

| Member | E1: Student size and efficiency | E2: Negative construction |
| --- | --- | --- |
| **s341418** | Fixed split manifests, identical data exposure, and input-length/truncation audit. | Corruption operators, edit provenance and negative-set generation. |
| **s351677** | MLE and SeqDistill small/base configurations, runs and baseline comparison. | Independent validity checks and matched dialogue/negative-count sampler. |
| **s364094** | MarginContrast small/base adaptation, runs and method-specific analysis. | MarginContrast original-versus-controlled negative runs and analysis. |
| **s360905** | PairContrast small/base adaptation, runs and method-specific analysis. | PairContrast original-versus-controlled negative runs and analysis. |
| **s359602** | Comparable resource benchmarking and quality/efficiency plots. | Blinded error-annotation protocol, scoring and aggregate error-type analysis. |

Reviewers may help, but every task has one recorded main owner. All five members complete equal annotation batches and contribute to interpretation. Every run owner produces their own prediction files, configuration, logs and method-specific analysis.

## 4. Milestones and individual deadlines

Complete research work by **22 December**, leaving the final week for writing, checking and recovery. All dates below are in December 2026.

| Due | s341418 | s351677 | s364094 | s360905 | s359602 |
| --- | --- | --- | --- | --- | --- |
| **6 Dec** | Data inventory and split design. | Environment and GPU-access decision. | Loss/paper mapping and repair list. | Mask/forward mapping and repair list. | Metric dependencies and output schema. |
| **7 Dec** | Shared sample files and dataset-access decision. | Common configuration template and initial runtime estimate. | Consume sample schema; agree loss conventions. | Consume sample schema; agree loss conventions. | Publish prediction/score schema. |
| **10 Dec** | Converters and split checks complete. | MLE/SeqDistill end-to-end pilot. | Margin training, reload and generation pilot. | Pair training, reload and generation pilot. | Scoring and resource benchmark pilot. |
| **14 Dec** | Controlled negatives generated; extension data frozen. | Core baseline results; matched-set validator complete. | Core Margin results; E1/E2 configurations ready. | Core Pair results; E1/E2 configurations ready. | Core result table; blinded audit prepared. |
| **19 Dec** | Data audit and E1 truncation study. | E1 baseline runs and E2 validity analysis. | E1/E2 Margin runs completed. | E1/E2 Pair runs completed. | Score all delivered runs and compare resources. |
| **22 Dec** | Final manifests and data analysis. | Final baseline analysis and configurations. | Final Margin analysis and predictions. | Final Pair analysis and predictions. | Final metrics, plots, uncertainty and audit results. |
| **23 Dec** | Data/problem report text. | Setup/baseline report text. | Margin and owned E2 report text. | Pair and owned E1 report text. | Metrics and results report text. |

Shared deadlines for all five members:

- **24–26 December:** holiday/recovery buffer and light editing.
- **27–28 December:** integrate the report, reproduce a peer's commands and rehearse the oral discussion.
- **29 December:** freeze code, results and report; fix only issues that prevent completing the final package.
- **30 December, 18:00 Europe/Rome:** all five members deliver and approve the final internal package.

### Equal effort budget

Plan approximately **40 focused hours per person**, or 200 team hours:

| Activity | Hours per member |
| --- | ---: |
| Reading and setup | 4 |
| Core implementation | 12 |
| Extension work and experiment management | 12 |
| Analysis and writing | 8 |
| Peer review and rehearsal | 4 |
| **Total** | **40** |

This is an estimate, excluding unattended GPU time. Rebalance discrete tickets on **10 and 17 December** if one owner is overloaded. Update the contribution log when ownership changes.

Use this peer-review cycle:

1. s341418 reviews s351677.
2. s351677 reviews s364094.
3. s364094 reviews s360905.
4. s360905 reviews s359602.
5. s359602 reviews s341418.

Rotate meeting and release coordination so it does not become an extra permanent responsibility for s341418.

## 5. Experimental design

Freeze comparisons before final test evaluation.

| Experiment block | Configurations | Controls |
| --- | --- | --- |
| Core + E1 | Four methods × two student sizes = eight configurations. | Same dialogue IDs, available positive summaries for the methods that use them, seeds, decoding settings and declared update budget. |
| E2 | Two contrastive methods × two negative types at one preselected student size. | Match positives, dialogues and negative count. Reuse two core runs only when their data match exactly. If eligibility filtering changes the data, rerun both original-negative controls. Choose size using memory/runtime. |

Complete one pass of the **10–12 distinct configurations** first. Target three seeds per configuration (**30–36 fits**) only if the measured pilot budget fits by 22 December. Freeze the feasible seed count and step/data budget on **10 December**.

Reserve at least 25% of available GPU time for evaluation and failures. If only one seed is feasible, call the study exploratory and report that limitation. Bootstrap intervals do not measure variability across training seeds.

### Data and negative-quality controls

- Obtain the original SAMSum training/development splits and map the 200 released augmented records back to source dialogues.
- Split by dialogue before creating multiple training rows. Use a held-out training subset for contrastive development loss if needed; never reuse training examples as validation.
- Target at least 1,000 augmented training dialogues only if released data or an agreed generation budget is available. If only 200 are available, use a documented low-data protocol and limit generalization claims.
- Record any replacement teacher as a methodological change.
- For E2, use the same eligible dialogue subset in both conditions. Replace negatives one-for-one and check that edits genuinely contradict the dialogue.
- Audit 100 sampled negative pairs with two reviewers each: **40 assignments per member**. Keep invalid or ambiguous examples out of both matched conditions; report coverage and rejection rates.

### Evaluation protocol

- Choose checkpoints and hyperparameters using development data only. Disable recurring test-set generation in the original trainers; evaluate frozen runs on the test set at the end.
- Use **AlignScore** for factual consistency; **UniEval** for coherence, fluency and relevance; **ROUGE-1/2/L** for overlap; and summary length plus runtime/memory for interpretation. AlignScore is a proxy, not a percentage of correct facts.
- Use identical hardware, precision, batch settings, beam width and warm-up protocol for efficiency comparisons. If hardware differs, show separate results rather than pooling speed rankings.
- Log data size, updates, target-token exposure and elapsed time.
- Blindly compare PairContrast versus MLE and controlled-negative PairContrast versus original-negative PairContrast on the same 50 held-out dialogues. Use two raters per comparison: **40 paired judgments per member**.
- Judge factual consistency and information coverage separately; report agreement and examples. Keep this final audit out of model selection.
- Discuss limitations when metrics disagree or outputs become longer. Paid G-Eval and a second dataset remain optional additions.

## 6. Repository readiness

The existing implementation is organized into baseline fine-tuning, MarginContrast, PairContrast and evaluation modules, with sample data and logging callbacks.

The following items were identified through static review and must be addressed before full experiments:

| Owner | Required preparation |
| --- | --- |
| **s341418** | Provide nested-contrastive and flat-baseline data converters; confirm split provenance and data availability. |
| **s351677** | Fix the absent `src.finetuning` import path; provide complete dependency pins and usable MLE/SeqDistill commands. Standardize generation settings and baseline data loading. |
| **s364094** | Resolve the `MarginContrastTrainer` / `SeqUnlikelihoodTrainer` name mismatch and missing `utils` import. Audit padding-aware score normalization, positive-pool membership and T5 forward/generation behavior. |
| **s360905** | Import `ContrastiveTrainer` from the trainer module. Seed construction before random sampling; audit positive masks and T5 attention-mask/inference behavior. |
| **s359602** | Read the included JSON Lines test data correctly and use its `text` column; preserve prediction IDs, metric versions and scoring commands. |

Each model owner must verify a short **train → checkpoint → reload → generate → score** path and document deviations from the paper before a full run. Shared concerns include target/contrast-set separation, consistent beam settings and development-only selection.

These are review findings and planned checks. No project training or implementation tests were run when preparing this plan.

### Resource decisions by 6–7 December

The paper used A100 GPUs and reports 4–72 hours per training task. Local GPU availability was unconfirmed during the 5 December review: `nvidia-smi` returned a driver/library mismatch. This observation is time-specific and should be rechecked.

s351677 records a working local or institutional compute route by **6 December**. CPU is sufficient for data work; benchmark training capacity before committing to the run grid. If no GPU/data route is secured, raise the scope issue at consulting and revise the experiment budget early.

## 7. Final package — due 30 December

- [ ] **Code and reproduction:** tagged repository revision, dependency versions, data preparation instructions/manifests, training/inference/evaluation commands, configurations, seeds, logs and checkpoint locations. A peer can regenerate a sample prediction and its scores.
- [ ] **Experimental evidence:** baseline and extension result tables; quality/efficiency plot; E2 comparison and error analysis; exact run counts, hardware, times and deviations. Present only experiments actually completed.
- [ ] **Report:** English LaTeX using the IEEE conference template, within the course page limits. Include the repository link, an abstract of approximately 250 words, problem formalization, methodology, experiments, conclusions, challenges and lessons learned.
- [ ] **Contribution statement:** mandatory final page, within one page. State distinct main ownership of ideas/design, coding and experiments for both extensions, with references to the relevant work.
- [ ] **Oral preparation:** every member provides a subsection draft, reviews a peer's work and can explain their own contribution and the full pipeline. Rehearse equal speaking time within the course's overall discussion time.

## 8. Sources and planning basis

- **Professor's brief:** `Projects2026-2027.pdf`, supplied in the DNLP workspace and available through the course materials. It governs the T2 assignment, grading, extensions, contributions, report and submission rules.
- **Assigned paper:** Rongxin Zhu, Jey Han Lau and Jianzhong Qi. [Factual Dialogue Summarization via Learning from Large Language Models](https://aclanthology.org/2025.coling-main.302/). COLING 2025, pp. 4474–4492, including appendices A.4, A.6 and A.7.
- **Team repository:** [kamyarfaz/symbolic_distill_contrastive_summ](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ). Initial planning review at commit `713de22`, with inherited implementation from `d29d2bc`.
- **Upstream repository:** [731935354/symbolic_distill_contrastive_summ](https://github.com/731935354/symbolic_distill_contrastive_summ).
- **Team membership:** the supplied official-assignment roster image for Team 32, RAWR.
- **Student checkpoints:** Google's [FLAN-T5-small](https://huggingface.co/google/flan-t5-small) and [FLAN-T5-base](https://huggingface.co/google/flan-t5-base) model cards.

The planning window, effort estimates, detailed allocation and proposed extensions are team planning choices. Confirm the extension scope during consulting and record subsequent decisions here.
