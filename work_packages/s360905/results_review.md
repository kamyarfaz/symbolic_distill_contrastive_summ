# Results and conclusions review · 29 December 2026

s360905 reviewed the four available method fragments against the scores on their respective branches. The combined IEEE report and final archive were unavailable at the time of this check. These notes are for assembly. The official combined tables and uncertainty analysis belong to s341418.

## Checks against the individual exports

Each of the eight runs contains all 819 test IDs in the original prediction order, the same set of per-example score IDs and all 60 expected stress keys. The seven recomputed means match each run's `metrics.json` within 1e−7. The mean stress gap and preference match the corresponding `stress_summary.json`. No ties occurred in these eight runs.

Each cell below gives small / base. The first two columns of scores are arithmetic means on the 0–1 scale. A win means that the intended positive has the higher length-normalized log likelihood on a supplied pair.

| Method and reviewed revision | AlignScore | ROUGE-L | E2 wins out of 60 | Gap in nats/token |
| --- | ---: | ---: | ---: | ---: |
| [MLE](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/tree/81908a9ffcd4d96dae292daa21c8ff4d94650e49/work_packages/s341418) | 0.767 / 0.811 | 0.366 / 0.408 | 53 / 56 | 0.441 / 0.557 |
| [SeqDistill](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/tree/0e68e6528a526cc817d81291a448d31f2bb9d1b9/work_packages/s351677) | 0.763 / 0.827 | 0.308 / 0.355 | 55 / 57 | 0.520 / 0.634 |
| [MarginContrast](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/tree/159e87f941ce8f8d8a0d4e5966b1f9a5e0ebcb69/work_packages/s364094) | 0.779 / 0.839 | 0.338 / 0.380 | 55 / 58 | 0.647 / 0.748 |
| [PairContrast](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/tree/b35c1d492505b7a8e34a32fa55d9d2a9cde53f35/work_packages/s360905) | 0.758 / 0.819 | 0.319 / 0.361 | 55 / 58 | 0.497 / 0.641 |

## Suggested conclusions for the report

Across the four fine-tuning objectives, base improved all seven automatic metrics relative to small in this single-seed study. The choice of metric changed the ranking. MarginContrast had the highest mean AlignScore at both sizes, while MLE led on ROUGE-L. In the supplied-pair test, MarginContrast and PairContrast made identical decisions on every pair at each size, despite their different mean likelihood gaps. A wider gap therefore did not always translate into a different choice.

## Final checks for assembly

- Use “intended positive” when describing the stress pairs. The automatic decision, the human audit and the factuality of generated summaries answer different questions.
- Do not compare raw speed across the RTX 2080 Ti, Tesla T4 and Radeon RX 7900 XTX. Keep timing comparisons within matched hardware and settings.
- In the MarginContrast paragraph, “no dialogue reached the margin” should refer to the measured stress dialogues. A statement about every training update would require separate evidence.
- All observed errors in these eight runs were in the high-edit bin, which contains 47 of 60 pairs. The low and medium bins have only two and eleven pairs. Treat subgroup patterns as exploratory.
- Once the canonical Frozen exports arrive, use the [comparison instructions](../frozen/metric_compare/README.md) to check both model decisions. Count one Frozen reference per size in the team tables. The independent replay has no E1 generation cost or generated-summary metrics.
- Recheck the captions and claims in the final compiled report. Keep 95% confidence intervals in the correct units, and distinguish a percentage-point change from a relative percentage increase.

This check used code and drafting assistance from ChatGPT/Codex. It has no dependency on the human audit.
