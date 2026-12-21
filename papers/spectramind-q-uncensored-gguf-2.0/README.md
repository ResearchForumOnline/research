# SpectraMind Q on Muse Glimmer 1.5 30B Uncensored

## A 200-question comparison of ten GGUF models

Shafaet Brady Hussain · 2026-12-21 · Preprint 2.0 · [ORCID](https://orcid.org/0009-0003-3420-7544)

[Read the revised paper](SpectraMind-Q-Muse-Glimmer-Uncensored-GGUF-study.pdf) · [Evaluation archive](SpectraMind-Q-200-question-evaluation-2.0.zip) · [Zenodo](https://doi.org/10.5281/zenodo.25502516) · [Model files](https://huggingface.co/shafire/SpectraMind-Q-Muse-Glimmer-1.5-30B-Uncensored-GGUF)

We compared ten GGUF models on 200 short questions spanning research methods, quantum mechanics, logic and data, school arithmetic and science. The earlier Qwen4-based SpectraMind Q scored 146/200. The new Muse Glimmer Q5 answered 143 correctly, one fewer than both AtomicChat’s original Q5 and the earlier SpectraMind Muse Q5. Against AtomicChat, the new Q5 gained five answers and lost six. Strict text matching reversed their order. Among the four new files, Q5 led Q4 by two answers while requiring 2.79 GB more storage. The small gaps depend on the questions and grading rule. The analysis covers 2,000 replies. We excluded an incomplete F16 run of the older Zephyr model. The earlier 64-item matched study is reported separately.

## Scores

Primary and strict scores are out of 200. The five topic counts use primary scoring and each has 40 items.

| Model | Primary | Strict | Research | Quantum | Logic | GSM8K | ARC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen4 UD-IQ3_S | 146 | 141 | 33 | 26 | 31 | 17 | 39 |
| Earlier Muse Q5_K_M | 144 | 142 | 30 | 30 | 30 | 15 | 39 |
| AtomicChat Q5_K_M | 144 | 140 | 32 | 26 | 31 | 15 | 40 |
| New Q5_K_M | 143 | 141 | 31 | 26 | 31 | 16 | 39 |
| New Q4_K_M | 141 | 140 | 32 | 25 | 30 | 14 | 40 |
| Earlier Muse Q4_K_M | 140 | 138 | 30 | 27 | 30 | 14 | 39 |
| Earlier Muse Q3_K_M | 129 | 126 | 28 | 23 | 28 | 12 | 38 |
| New Q3_K_M | 127 | 125 | 29 | 22 | 28 | 9 | 39 |
| New Q2_K | 121 | 120 | 28 | 19 | 26 | 10 | 38 |
| Zephyr 7B Q8 | 15 | 15 | 2 | 0 | 6 | 0 | 7 |

## Reproduce the counts

[Browse the responses and scripts](https://github.com/ResearchForumOnline/research/tree/main/artifacts/spectramind-q-uncensored-gguf-2.0/) or extract the archive and run `python verify.py` in the evaluation directory. Verification uses Python 3.11 or later and requires no model download. See [SHA256SUMS](SHA256SUMS) for the PDF, ZIP and citation checksums.

The [first version](https://doi.org/10.5281/zenodo.25496189) documents 64 earlier items with a matched precision control. Its 512 responses are separate from these 2,000 replies. The revised paper covers both designs.

[Citation](CITATION.bib) · [Article license](https://creativecommons.org/licenses/by/4.0/) · [Code and dataset notices](https://github.com/ResearchForumOnline/research/tree/main/artifacts/spectramind-q-uncensored-gguf-2.0/README.md)

OpenAI Codex assisted with the implementation, questions, analysis, verification and writing. This preprint has not been peer reviewed.
