# Delivery status · s360905

The individual PairContrast package was completed on 16 December 2026. The [29 December revision](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/blob/81908a9ffcd4d96dae292daa21c8ff4d94650e49/PROJECT_PLAN.md#scope-change-29-december-2026) adds the shared Frozen E2 comparison. The internal deadline is 30 December at 18:00 Europe/Rome.

**Code, training, evaluation and analysis complete.** Both final metric files report complete. The exported results and local checkpoint replays passed. The personal review and shared milestones below remain open.

## Execution evidence

- [x] Prepared the hash-checked split and removed the single exact test match. All partitions are disjoint.
- [x] Pinned both environments, five weight files and the two public metric checkouts. Both environments passed dependency checks and 16 focused tests each.
- [x] Ran both one-update pilots on training data with two development examples and six development pairs each. Small took 101.3 seconds and base 94.0 seconds for their respective pilot commands. No pilot scores enter the experimental tables.
- [x] Trained small and base from the separate public checkpoints, 300 updates and 2,400 dialogue draws per size. Each used six 20-dialogue evaluations. Highest mean development AlignScore selected updates 100 and 50 respectively.
- [x] Generated two complete sets of 819 test summaries. Verified original ID order, no blank candidates and prediction digests. Timed runs took 551.3 and 673.5 seconds.
- [x] Scored every summary with AlignScore-base, UniEval summarization and ROUGE. Independent recalculation confirmed all seven means per size. The final E1 table contains no missing measurements.
- [x] Reloaded the selected models for 60 held-out pairs and 20 representation rows per size. Computed 2,000 dialogue-level resamples, paired differences and edit bins. An independent check that explicitly gathered all 60 rows on each draw reproduced all six confidence intervals.
- [x] Inspected the three largest representation gaps per size and the underlying candidate texts. Two examples overlap, giving four distinct dialogues. The separate label audit is now shared by four human reviewers.
- [x] Rebuilt the five analysis CSVs, two plots, paired summaries and example review. Compiled the LaTeX fragment with the IEEEtran conference class and checked the rendered table and references.
- [x] Passed `check --stage exports` and `check --stage complete`. The latter verified file hashes, reloaded projection and backbone, regenerated one test summary per size and replayed all 240 teacher summaries from the 40 model-dialogue combinations.

[The command log](logs/commands.jsonl) records the actual argument lists, UTC start and end times, durations, exit codes and returned results. [Validation output](logs/validation.txt) records both environments and the focused tests. [README.md](README.md) contains exact PowerShell setup and reproduction commands. All experiments used local hardware with free public checkpoints. There were no paid API or cloud-compute calls.

### Compute budget

The table gives elapsed seconds per successful CLI invocation, including loading and startup. All listed calls returned exit 0. The model-only and development timings in [the E1 table](analysis/e1.csv) have narrower measurement boundaries. Allow about 80 minutes for the recorded pilots and runs on this system with warm caches, plus setup and validation time. No further compute is required for the mandatory individual runs.

| Command | Small (s) | Base (s) |
| --- | ---: | ---: |
| Pilot | 101.3 | 94.0 |
| Train including all six dev calls | 395.0 | 494.1 |
| Predict | 571.0 | 703.7 |
| Stress | 14.3 | 33.7 |
| Score UniEval | 214.7 | 233.3 |
| Score AlignScore | 954.4 | 990.2 |
| Score ROUGE | 6.0 | 6.1 |

### Recovery record

The first base generation process ended during the session interruption after [525 reported generations](logs/base_predict_interrupted.txt). It produced no finalized prediction file, wall-time record or normal command exit. The selected checkpoint was intact. E2 was run from it, then the timed generation was restarted from the first test ID. This is why the log contains one completed base generation entry and no exit code for the interrupted attempt. No partial data or downtime enters the reported rate. The models were never retuned after evaluation.

### Shared work under the revised plan

- [x] Independently scored all 60 stress pairs with each untouched FLAN-T5 model. The [reference files](../frozen/metric_compare/reference/) stay outside the main Frozen runs. The team comparison can use s364094's files when both are available.
- [x] Scored 120 supplied summaries with AlignScore-base and exported [60 paired scores](../frozen/analysis/alignscore_pairs.jsonl). Produced two three-way decision tables and paired 95% intervals over 2,000 dialogue resamples. Agreement was 53/60 for small and 56/60 for base. All 12 comparison tests passed. The [validation record](../frozen/metric_compare/validation.txt) includes commands and timing.
- [x] Checked the [results and conclusions](results_review.md) of the four available method fragments against eight sets of individual scores and retested the existing PairContrast exports.

### Remaining human and group work

- [ ] The student must read the [contribution draft](contribution.md), check the results, confirm their own decisions and practice the [oral explanation](oral_notes.md).
- [ ] Complete the assigned workbook tab independently, using only the supplied dialogues and shuffled summaries. Keep annotation decisions separate from the automatic comparison.
- [ ] Reconcile the two team Frozen stress files when delivered. Check the results and conclusions in the assembled report, verify the final archive and rehearse with the group. The former s359602 package review no longer applies.
