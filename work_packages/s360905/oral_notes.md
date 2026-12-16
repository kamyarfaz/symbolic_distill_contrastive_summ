# Preparing to explain PairContrast

Use the [results](RESULTS.md) and [source examples](analysis/examples.md) alongside these notes. Explain the method in your own words. Be precise about the AI-assisted work recorded in [the contribution draft](contribution.md).

## A three-minute walkthrough

**0:00–0:35 · The question.** A fluent dialogue summary can give a plan to the wrong person or invent an event. PairContrast adds a second training signal to ordinary next-token prediction. The aim is to group acceptable summaries of one conversation together in the decoder's representation space. The two experiments ask how model size changes generated summaries and whether the model prefers a supplied positive over a corrupted alternative.

**0:35–1:15 · One training draw.** Start with a human reference, three teacher positives and three negatives. Choose one of the first four uniformly for cross-entropy. The remaining three positives form the contrast set with all three negatives. Encode the dialogue once. For each of those six candidates, average the final decoder states over valid target positions and pass that average through two linear layers with tanh in between. Each positive has two positive partners and competes against five candidates. That gives three times two directed terms. Add their mean to the token loss with weight one.

**1:15–1:55 · E1.** Both models saw 159 training dialogues and 300 updates, with eight dialogue draws per update. Every 50 steps, they generated summaries for the same 20 development dialogues. The highest mean AlignScore selected step 100 for small and step 50 for base. On 819 test summaries per size, ROUGE-L increased from 0.319 to 0.361. Base took 22% longer to generate and used 2.85 times as much peak training memory. Training includes the projection. Generation only needs the original language model.

**1:55–2:40 · E2.** On 20 different dialogues, score three teacher pairs per dialogue. Give the model the actual previous tokens of each candidate and average the log probabilities of the correct next tokens, including EOS. Subtract the negative score from the positive. Small preferred 55 of 60 positives, base 58. The corresponding change in mean gap was +0.144 nats per token. Resample whole dialogues together for both sizes because three pairs from one source are related. The 95% interval for the five-point preference increase includes zero.

**2:40–3:00 · The counterexample.** Jackson shares a video and says he expects to fail. The small model groups the positives more closely on average, yet it prefers negatives inventing a motivational speech and a gaming career. A large win over the third negative makes the average likelihood gap positive. That average hides two wrong choices. Agreement with teacher labels does not prove that the model generates factually correct text.

## Questions to practice

| Question | What a good answer covers |
| --- | --- |
| Why remove the CE example by index? | The selected occurrence has its own token loss. Removing by string could also discard a separate, identical candidate. |
| Why is the denominator five? | Six candidates minus the anchor. Two are positive partners and three are negative. The CE target and other dialogues are excluded. |
| Why average before projecting? | Padding otherwise affects the vector. Tanh is nonlinear, so changing the order changes the computation. |
| Why does a contrast loss near 1.609 matter? | If five alternatives receive equal similarity, each gets probability 1/5 and the negative log probability is ln(5). Both losses sit near that reference. The small cosine gaps support a cautious interpretation. |
| What does teacher forcing mean? | Supply the true preceding candidate tokens. Beam search chooses its own preceding tokens when generating. |
| Why average the log probabilities? | Summed negative log probabilities tend to penalize longer texts. Normalizing by the number of valid tokens reduces that length effect. No training cutoff is applied during E2. |
| Why are there only 20 independent sampling units? | Each dialogue contributes three related pairs. Resample IDs and carry the entire set of three together. The same sampled IDs apply to both models. |
| Why can the gap interval exclude zero while the preference interval includes it? | The gap uses magnitudes. A model can increase confidence without flipping the winner. Three changed outcomes came from just two dialogues. |
| Did the contrastive term cause better results? | The two runs change backbone size. A controlled comparison against the same training setup with zero contrast weight would be needed to isolate the term. |
| How was leakage avoided? | Remove one exact test match before splitting. Keep a dialogue and all of its variants together. Choose checkpoints on development generations only. |
| Who did what? | Explain your own review and decisions truthfully. Name the AI assistance and distinguish the team's fixed design from the implementation choices here. |

## Know how the other studies fit

- **MLE** learns next-token prediction from human summaries only.
- **SeqDistill** samples the human or teacher positives for token prediction.
- **MarginContrast** encourages the likelihood of positives to exceed negatives by a margin.
- **PairContrast** compares projected decoder states during training. E2 measures ordinary language-model likelihood separately.
- **Frozen FLAN-T5** provides a no-update reference. Its owner also checks metric disagreement and audits labels.

Before the group discussion, trace [one grouped draw](data.py), [the loss](method.py), [checkpoint selection](training.py) and [the bootstrap](stress.py). Then reproduce the Jackson calculation from the three printed gaps. For the later team milestones, review s359602's delivered package on 23–24 December and check the assembled results and conclusions on 28 December.
