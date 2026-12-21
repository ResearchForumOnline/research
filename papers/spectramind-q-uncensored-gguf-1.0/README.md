# SpectraMind Q on Muse Glimmer 1.5 30B Uncensored

**Matched GGUF controls from Q2 to Q5**

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · TalkToAI Research · 21 December 2026 · Preprint 1.0

[Read the six-page paper](SpectraMind-Q-Muse-Glimmer-Uncensored-GGUF-study.pdf) · [Cite the preprint](https://doi.org/10.5281/zenodo.25496189) · [Browse the evidence](../../artifacts/spectramind-q-uncensored-gguf-1.0/) · [Download the evaluation ZIP](SpectraMind-Q-matched-GGUF-evaluation-1.0.zip) · [Get the models](https://huggingface.co/shafire/SpectraMind-Q-Muse-Glimmer-1.5-30B-Uncensored-GGUF)

## What changed when the adapter was applied?

We trained one rank-8 attention adapter on 406 SpectraMind Q examples, then merged the update into four GGUF files. For each file, a matched control retains the same template, the same 683 unmodified tensors and the same FP16 storage for 48 target matrices. The control omits the learned numerical update. Each of the eight runs answered the same 64 questions.

| GGUF | Control | Tuned | Gains | Losses |
| --- | ---: | ---: | ---: | ---: |
| Q2_K | 23 | 24 | 4 | 3 |
| Q3_K_M | 28 | 28 | 3 | 3 |
| Q4_K_M | 30 | 31 | 3 | 2 |
| Q5_K_M | 29 | 37 | 8 | 0 |

Q5 gave eight additional exact answers. One involves an ambiguous name change in a math problem. Removing that question leaves seven gains and no losses. At Q4, ignoring capitalization on yes/no answers produces a tie. These exploratory results cover one training run, a previously published question set and a single direct-answer protocol.

Run `python verify.py` in the [evaluation directory](../../artifacts/spectramind-q-uncensored-gguf-1.0/) to check all 512 replies and recompute the tables. The archive also includes instructions for reconstructing the controls and replaying the tests. The private curriculum and Kaggle notebook are excluded. [BibTeX](CITATION.bib) · [Checksums](SHA256SUMS)

The preprint and original measurements use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [evaluation archive](../../artifacts/spectramind-q-uncensored-gguf-1.0/) for code and GSM8K licenses. OpenAI Codex assisted with implementation, analysis, verification and writing. The preprint has not been peer reviewed.
