# PairContrast results

Both sizes trained for 300 updates on the same 159 dialogues with seed 42. The selected checkpoint maximized mean AlignScore on 20 development dialogues. No test results entered this choice.

## E1 · size, quality and cost

### Generated summary quality

Base had higher means on all seven metrics in this single-seed comparison. The largest numerical change within UniEval was relevance. Its mean increased from 0.475 to 0.759. The table shows arithmetic means on a 0–1 scale across the same 819 dialogue IDs. ROUGE values are F1 without stemming.

| Metric | Small | Base | Base minus small |
| --- | ---: | ---: | ---: |
| AlignScore-base, NLI sentence pairs | 0.7577 | 0.8188 | +0.0611 |
| UniEval coherence | 0.6475 | 0.8928 | +0.2453 |
| UniEval fluency | 0.8028 | 0.9018 | +0.0990 |
| UniEval relevance | 0.4748 | 0.7590 | +0.2841 |
| ROUGE-1 | 0.3880 | 0.4452 | +0.0572 |
| ROUGE-2 | 0.1659 | 0.2057 | +0.0398 |
| ROUGE-L | 0.3187 | 0.3611 | +0.0424 |

Test ID `13728958` illustrates the limits of these scores. Beth discusses a birthday weekend and work experience at her aunt's salon. Small repeats the birthday question until the output limit. Its AlignScore is still 0.899, whereas ROUGE-L is 0.131. Base mentions the weekend and beauty therapy but misses the proposed Saturday hours. Its scores are 0.933 and 0.238 respectively. The prefixed dialogue has 595 tokens, so the 512-token input limit removes part of the closing exchange. This single case illustrates how repetition can coexist with a high consistency score.

### Resource comparison

| Same Radeon RX 7900 XTX, FP32 | Small | Base |
| --- | ---: | ---: |
| Trainable parameters including projection | 77,486,464 | 248,759,040 |
| Projection parameters | 525,312 | 1,181,184 |
| Generation parameters | 76,961,152 | 247,577,856 |
| Selected weights, total / backbone only (MiB) | 295.6 / 293.6 | 949.0 / 944.5 |
| Training including development (s) | 385.7 | 483.5 |
| Development within training (s) | 212.9 | 227.3 |
| Peak allocated training memory (GiB) | 2.514 | 7.171 |
| Test generation (s) | 551.3 | 673.5 |
| Seconds per example | 0.673 | 0.822 |
| Generated tokens per second | 69.12 | 55.84 |
| Peak allocated generation memory (GiB) | 0.386 | 1.157 |
| Total generated tokens | 38,106 | 37,607 |
| Outputs reaching 128 tokens | 30 | 16 |

Base used 3.21 times as many trainable parameters and 2.85 times as much peak training memory. Its test pass took 22.2% longer despite emitting slightly fewer tokens. Both models used four beams, batch size one and four untimed development warm-ups. Eleven of 819 sources exceeded the 512-token input limit for both sizes. These timings describe one machine and one full run per size. They exclude loading and final metric computation.

### Development selection

| Update | Small | Base |
| ---: | ---: | ---: |
| 50 | 0.6860 | **0.8798** |
| 100 | **0.7044** | 0.8629 |
| 150 | 0.7025 | 0.8138 |
| 200 | 0.6600 | 0.8584 |
| 250 | 0.6906 | 0.8547 |
| 300 | 0.6956 | 0.8723 |

The first 20 and last 20 updates averaged 2.255 and 1.984 CE for small, and 1.852 and 1.522 for base. Later reductions in training loss did not reliably improve development consistency. Both selections occurred in the first third of training.

![Twenty-update moving averages of token cross-entropy and PairContrast loss](analysis/loss_curves.png)

## E2 · teacher preference and lexical editing

The conditional log score averages the log probability of each correct target token, including EOS. A positive gap means the model assigned the teacher positive a higher average log probability than its paired negative. Each row below uses 20 held-out dialogues with three pairs each.

| Model or paired contrast | Mean gap, nats/token [95% CI] | Preference [95% CI] | Wins / ties / losses |
| --- | ---: | ---: | ---: |
| Small | 0.497 [0.380, 0.608] | 0.917 [0.833, 0.983] | 55 / 0 / 5 |
| Base | 0.641 [0.524, 0.752] | 0.967 [0.917, 1.000] | 58 / 0 / 2 |
| Base minus small | +0.144 [0.101, 0.185] | +0.050 [0.000, 0.133] | Three additional wins |

Of the 16 dialogues where both models favored all three positives, 15 had a larger mean gap for base. The five-percentage-point preference increase comes from **two dialogues**. Base recovered both small-model losses in `f2d92c01` and one in `fbf2f9ad`. The paired preference interval includes zero. Its upper limit is rounded to 13.3 percentage points. The intervals use 2,000 percentile bootstrap resamples of dialogue IDs with seed 2026. They reflect sampling variation across dialogues, with no information about variation across training seeds.

| Normalized word edits | Pairs | Small gap | Small preference | Base gap | Base preference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Low, at most 0.15 | 2 | 0.328 | 1.000 | 0.413 | 1.000 |
| Medium, above 0.15 through 0.30 | 11 | 0.571 | 1.000 | 0.682 | 1.000 |
| High, above 0.30 | 47 | 0.487 | 0.894 | 0.642 | 0.957 |

Every loss occurs in the largest bin. Only two pairs have low edit ratios, so the perfect score there says little about sensitivity to minimal changes. Two failures persist for both models. In `f4b2f6e6` pair 2 the corrupted text swaps whose cousin Colin is and describes him as funny. In `f957f7ef` pair 2 it blames Pat for incompetence, although Pat only worries about further work. Both examples show how a fluent false assertion can receive a high score. See [the full rows for small](runs/flan-t5-small/seed-42/stress_scores.jsonl) and [for base](runs/flan-t5-base/seed-42/stress_scores.jsonl).

### Do the projected states tell the same story?

For each dialogue, subtract the mean of nine positive-negative cosines from the mean of three unordered positive-positive cosines. The second measurement in each plot is the average of that dialogue's three likelihood gaps. The horizontal scales differ across panels.

| Diagnostic across 20 dialogues | Small | Base |
| --- | ---: | ---: |
| Mean positive-positive cosine | 0.999719 | 0.998632 |
| Mean positive-negative cosine | 0.999586 | 0.998153 |
| Mean difference using full precision | +0.000133 | +0.000478 |
| Dialogues with a positive cosine difference | 15 | 16 |
| Dialogues with a positive mean likelihood gap | 20 | 20 |
| Dialogues where the signs match | 15 | 16 |

![Cosine difference versus conditional likelihood gap for each held-out dialogue](analysis/representation.png)

Cosines are close to one for both candidate groups. The average contrastive losses across training were 1.609463 and 1.609197, close to the equal-similarity value of ln(5) = 1.609438. The small differences in representation space coexist with large likelihood preferences. They give little evidence of strong separation. Without a matched ablation, these runs cannot isolate a benefit from the contrastive term.

[The example review](analysis/examples.md) covers the three largest representation differences per size. Two selections overlap. In the Jackson conversation, small's third-ranked cosine gap is positive, yet two of three pairwise preferences go against the teacher. The mean likelihood gap stays positive because the third pair includes a long composite negative with a visible editing marker. The score for that pair outweighs both losses. Base favors all three positives, one by just 0.032 nats per token. This case also shows why the teacher labels require care. Expecting to fail is different from intending to fail.

### Interpretation limits

Both experiments use a single seed and fixed loss constants. The held-out contrast labels come from a teacher, and lexical edits can alter fluency or formatting alongside facts. E2 measures conditional preferences for supplied texts. E1 measures generated summaries with automatic evaluators. Neither score is a verified proportion of facts. Exact means and intervals are available in [E1](analysis/e1.csv), [E2](analysis/e2.csv), [edit bins](analysis/edit_bins.csv), [representations](analysis/representation.csv) and [diagnostics](analysis/diagnostics.csv).
