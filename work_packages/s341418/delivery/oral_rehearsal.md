# s341418 oral preparation

Prepared from the saved MLE evidence on 12 December. This is a practice script and
answer guide; it does not record a completed human rehearsal. Read the code and
original examples, then explain them in your own words. Aim for roughly three minutes,
leaving time for questions in the team's 20-minute overall discussion.

## Three-minute speaking draft

**0:00–0:35 — Problem and assigned role**

Our project studies factual dialogue summarization: turning a conversation into a
short summary while preserving who said or did what. The paper learns from a large
teacher's positive summaries and factual corruptions. My assigned component is the
human-reference maximum-likelihood baseline for both extensions. It provides a
comparison for the team's distilled, contrastive and frozen-model conditions.

**0:35–1:10 — Implementation and data**

The MLE loss is negative log probability averaged over valid human-summary tokens,
including EOS and excluding padding. Teacher-generated summaries never enter its
training targets. We excluded one exact test overlap and fixed 159 training, 20
development and 20 stress dialogues. Small and base each received 300 updates with
seed 42 and an effective batch of eight. Six development AlignScore evaluations
selected small update 150 and base update 50. Test references did not select checkpoints.

**1:10–1:50 — E1 result and interpretation**

Both models generated all 819 test summaries. Base scored higher on all seven
automatic quality measures. AlignScore was approximately 0.767 versus 0.811;
ROUGE-L was 0.366 versus 0.408. This improvement came with higher resource use:
about 77 versus 248 million parameters, and 0.470 versus 0.656 seconds per summary
on the same GPU. I also grouped sources by token length. Only eleven exceeded the
512-token input limit, so their lower ROUGE-L cannot establish a causal truncation effect.

**1:50–2:35 — E2 result and error example**

We compared full-summary conditional likelihoods for 60 held-out positive/corrupted
pairs. Length normalization uses all valid target tokens. Small preferred 53 intended
positives and base 56. The five-percentage-point difference has a paired confidence
interval from zero to ten, so the preference improvement is uncertain. We resampled
twenty dialogue clusters, keeping each dialogue's three pairs together. In one failure,
the corrupted summary moves Colin's cousin relationship from Troy to Courtney. Both
models preferred it despite the speaker error. Another intended positive overstates
Jackson's expectation of failure as an intention to fail, showing label uncertainty.

**2:35–3:00 — Limits and contribution transparency**

This is a low-data, single-seed adaptation. Automatic metrics and teacher labels are
imperfect, and likelihood preference is not verified factual accuracy. The repository
records actual outputs, settings, hashes and reproduction commands. AI assisted code,
execution and drafting. Before the exam I must explain my actual personal review and
decisions accurately, and understand how all five conditions fit the shared studies.

## Questions to practise without reading answers

1. **Why weight microbatch losses by target-token count?** Each microbatch mean has
   a different denominator. Weighting by valid tokens over the effective batch gives
   the specified token-level mean; averaging eight means equally would not.
2. **Why not select step 300 automatically?** Selection is based on the best of six
   development AlignScore measurements, with the earliest step resolving a tie.
3. **Did you use teacher knowledge?** The MLE training signal is human references.
   Teacher pairs are used only in the held-out E2 analysis; the public pretrained
   FLAN-T5 checkpoint already contains knowledge from its original training.
4. **What does teacher forcing mean?** Predict each target token conditioned on the
   correct preceding target tokens. It is different from generating a free-running summary.
5. **What does a negative E2 gap show?** The corrupted candidate has higher average
   conditional token log probability. It does not show the model generated that text.
6. **Why score complete E2 targets?** Truncating at 128 tokens could remove a corruption
   near the end. Training and E2 intentionally have different target-cutoff behavior.
7. **Does normalization remove length bias?** It removes the simple sum-length effect,
   but lexical predictability and content still vary. Group differences are descriptive.
8. **Why twenty bootstrap clusters, not sixty independent pairs?** Three pairs share
   one dialogue. Resampling pairs independently ignores their dependence. The paired
   size comparison uses the same resampled dialogue IDs for both models.
9. **Is base statistically better?** All seven E1 means are higher in this run, without
   a multi-seed robustness claim. The E2 preference-difference interval includes zero;
   the mean-gap difference interval excludes zero and measures a different quantity.
10. **Are AlignScore and ROUGE factual accuracy?** No. AlignScore is an automatic
    consistency proxy; ROUGE is reference overlap. UniEval adds other quality dimensions.
11. **How did you address leakage?** Exact normalized-source overlap removal, fixed
    dialogue-level splits, dev-only checkpoint choice and final test/stress evaluation.
    Exact matching does not rule out all semantic near duplicates.
12. **What did teammates do?** Explain the planned SeqDistill four-target sampling,
    likelihood-margin objective, representation contrastive objective and frozen
    reference condition. Replace planned descriptions with verified implementation
    details after their deliveries; do not claim those packages have run yet.

## Evidence drill

Open `../method.py`, locate `backward_mle`, `train` and `generate_rows`; open
`../evaluation.py` for full-target scoring and `../analysis.py` for bootstrap.
Find the selected checkpoint, all six dev scores, one actual test prediction and
the Colin/Jackson source dialogues. Explain what each artifact establishes and
what it cannot establish. Use the ready-to-run example in `demo.md` if demonstrating.

## Rehearsal record — fill only after it happens

- Student practice date and measured duration: pending.
- Questions answered independently and topics needing more study: pending.
- Corrections to the contribution statement: pending.
- Team rehearsal date and final shared findings reviewed: pending.
