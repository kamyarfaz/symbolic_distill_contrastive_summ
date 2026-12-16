# Individual contribution draft · s360905

This text records the scope and evidence for the contribution page. The student should check the technical claims, describe any personal design decisions and confirm what they can defend before submission.

## E1 · student size and generation

The s360905 package owns the PairContrast comparison between FLAN-T5-small and FLAN-T5-base. Its design keeps the CE target outside the contrast set, reuses one encoder pass per dialogue and saves the projection separately so its training cost can be isolated from backbone-only decoding. [data.py](data.py), [method.py](method.py), [training.py](training.py) and the [evaluation adapter](evaluation.py) implement this component. Two seed-42 runs completed 300 updates each. Development AlignScore selected [small at update 100](runs/flan-t5-small/seed-42/dev_history.json) and [base at update 50](runs/flan-t5-base/seed-42/dev_history.json). The [E1 table](analysis/e1.csv) compares 819 test generations per model with parameter counts, weight bytes, runtime, throughput and peak memory.

## E2 · likelihood and representations

The distinctive analysis is to compare within-dialogue cosine separation with the conditional likelihood of the same teacher alternatives. [stress.py](stress.py) scores full targets with the LM head and measures projected decoder similarities independently. [analysis.py](analysis.py) contrasts model sizes using paired dialogue resampling and ranks examples by the representation gap. Across 60 pairs, small preferred 55 intended positives and base preferred 58. The [examples](analysis/examples.md) explain why two wins in the same conversation account for much of the apparent difference. The [paired intervals](analysis/e2.csv) and [edit bins](analysis/edit_bins.csv) keep uncertainty and lexical difficulty visible.

## Evidence and attribution

- [Training and scoring code](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/commit/47af853d5265babeee3348d88fcad7b793fe8c26), [initial tests and methods](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/commit/c331927ed7dfb36b991f4c9e325a0343a16a860b) and [completed pilot snapshot](https://github.com/kamyarfaz/symbolic_distill_contrastive_summ/commit/93fa84af75ee333ba663273b1146978acba8bc33).
- [Command outcomes](logs/commands.jsonl), [validation evidence](logs/validation.txt), [small run](runs/flan-t5-small/seed-42/) and [base run](runs/flan-t5-base/seed-42/). The [method notes](method_notes.md) separate the team's protocol, upstream ideas and local implementation.
- **AI assistance.** At the student's request, ChatGPT/Codex implemented the package, set up the environments, executed the runs, checked outputs, inspected examples and drafted the analysis and written material. The measurements come from the saved model runs. This draft makes no claim that the student independently wrote the code, manually completed the experiments or has already verified the interpretation. Student review and oral preparation remain personal responsibilities.

## Short version for the contribution page

s360905 is responsible for the PairContrast components of E1 and E2. E1 compares FLAN-T5-small and base under matched training and decoding, with separate accounting for projection and backbone costs. E2 compares full-summary likelihood against projected representation separation, using paired dialogue bootstrap intervals and source-level examples. ChatGPT/Codex assisted with implementation, execution, validation, interpretation and drafting under the team's fixed protocol.
