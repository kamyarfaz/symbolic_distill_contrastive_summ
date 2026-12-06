# What s341418 should be able to explain

1. **Task:** a dialogue goes in; a short summary supported by that dialogue comes out.
2. **Your method:** maximum-likelihood training increases the probability of tokens in the
   human reference. Unlike teammates' distilled/contrastive methods, it never trains on
   teacher-generated positive or negative summaries.
3. **Objective:** average negative log probability across valid human-target tokens. Teacher
   forcing supplies the preceding correct tokens. Padding is ignored; EOS is included.
4. **E1 contribution:** compare FLAN-T5 small/base with the same data and update budget;
   measure factuality, other quality dimensions and resources. Inspect short/long sources
   because the model sees at most 512 source tokens.
5. **E2 contribution:** give each frozen MLE model an intended positive summary and its
   corruption, and compare full-target length-normalized conditional likelihoods. Analyze
   lexical-edit and length groups. Fluency/frequency can favor a factual error even when
   the sequence is plausible; that is an explanation to investigate, not an assumed result.
6. **No leakage:** remove the known exact overlap; hold out 20 dev and 20 stress dialogues;
   select checkpoints on dev AlignScore; inspect test/stress only after selection is fixed.
7. **Metrics:** AlignScore is an automatic consistency proxy; UniEval measures coherence,
   fluency and relevance; ROUGE measures reference word overlap. Their meanings differ.
8. **Uncertainty:** three pairs from one dialogue are related. Resample 20 dialogue clusters,
   keeping each triplet together. Pair the resamples when comparing sizes. These intervals
   do not measure variation across training seeds.
9. **Limits:** 159 training dialogues, one seed, teacher-label noise, source truncation,
   imperfect metrics and hardware-dependent timings. Do not claim full-paper reproduction.
10. **Evidence:** locate your actual selected step, parameter count, metric values, failure
    examples, code changes and command logs. Explain negative results as carefully as gains.

Prepare approximately three minutes on your own work, then understand how the four other
methods/reference conditions contribute to the two common extensions. All five members
share the professor's overall 20-minute discussion. Review the real tables before giving
numeric answers; this guide deliberately contains no invented scores.
