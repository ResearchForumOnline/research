# SpectraMind Q and recursive labels

Shafaet Brady Hussain · 16 December 2026 · Analysis plan 1.0

This plan is fixed during input extraction, before fitting any updates or inspecting any accuracy results. The motivating arithmetic and the lookup ceiling were known in advance. The experiment asks whether agreement with a model's own replacement labels tracks recovery of the original Q labels. The direction of a test-set change is open.

## Model and data

Use the published shafire/SpectraMind-Q UD-IQ3_S model (SHA-256 714ef140c7618cd8f988097fbd2ae4923b097adafb98f8b7efe57eca7418d1a2) and its embedded chat template with reasoning off. Reconstruct the public normalized Quantum Key Equation grid used in [the earlier paper](https://doi.org/10.5281/zenodo.25245604) and check it against the 422 known classes. Each of the 512 ordered triples (Q, eta, theta) from 1 through 8 receives weight one. The only observed inputs are the products (Q eta, Q theta) in that order. One shared prompt is used per product pair. Keep all its source labels, including conflicting ones. Q is a single token from 1 through 8. No random decoding or free-form grading.

Use this prompt with the products substituted in decimal.

```
Q, eta and theta are integers from 1 to 8. Q times eta and Q times theta are given. Predict Q. If several values fit, choose one. Reply with a single digit.
Products: {a}, {b}
Q =
```

## Fitting and evaluation

Only the eight corresponding output weight rows are trainable. The quantized forward pass is frozen. Add a floating-point weight update of shape 8 by 2048 to these rows using the exact pre-projection states. Check that the captured states predict the original logits with the quantized output weights before fitting. This is restricted language-model head fine-tuning. No hidden layer or token embedding updates. Measure single-token forced choice. No claim about free-form reasoning.

Partition all distinct product pairs by sorting on SHA-256 of the UTF-8 string smq-recursion-v1|a|b and assigning index modulo 5, zero based. Use five training complements and concatenate predictions for the excluded pairs to give each source row exactly one out-of-fold prediction at each checkpoint. This holds out entire product pairs, allowing individual factors and products to recur. Also fit the whole table separately to study label reuse on the training rows and retention on original private examples. Never pool that run into the held-out result.

Record the released model then fit 40 full-batch Adam steps to the true training labels for a shared supervised start (round 0). Use six further rounds, 20 steps each. Reset Adam moments for each round. Use the mean conditional cross-entropy on the eight digits, feature scaling by the training root mean squared vector norm, no bias or weight decay, beta values 0.9 and 0.999, epsilon 1e-8, and a step size of 0.01. Repeat at 0.005 and 0.02 for sensitivity. These are separate fixed settings, with no selection on the test set.

- Original-only uses the unchanged training labels throughout.
- Replace uses a hard prediction from the preceding checkpoint of that arm for each training row. Freeze those predictions for the round.
- Half-original uses half the original target distribution and half that arm's previous hard prediction for each row.

Use the smallest digit on exact ties. Preserve the initial reference row multiplicities in every arm. Never use held-out labels in a gradient or choose a checkpoint using any evaluation score.

## Outcomes

Primary contrast is replacement minus original-only on exact source-row matches at round six under five-fold exclusion, default step size. Report numbers of original matches at each checkpoint, paired gains and losses at the primary endpoint and the same contrast at the two sensitivity settings. Record mean negative log probability of the source label and results on singleton versus ambiguous product pairs. Report agreement against each arm's own previous training predictions separately, including the whole-table fit. This is a moving reference. In the whole-table run evaluate against all 512 original rows each round.

As a private retention check where the original model training records are available, score the 370 original training and 28 development records of SpectraMind Q separately, with their final reply teacher-forced and the preceding context fixed. Use all final answer tokens including the assistant end marker and exclude trailing newline. Report full-vocabulary top-1 token accuracy and mean negative log probability before and after every default-step whole-table checkpoint. Preserve the prior data privately. These are retention measures on previously used data. They are not a clean external test.

All 512 source rows constitute a finite census. Do not treat duplicates, folds or optimization steps as independent replicates. Report raw counts, effect sizes and sensitivity rather than significance tests on correlated rows. Keep any deviations and additional analyses explicit. The study updates only research copies in memory. Do not release replacement weights as a production model.
