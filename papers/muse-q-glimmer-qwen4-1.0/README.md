# Muse Q vs SpectraMind Q on Qwen4

**Muse Glimmer 1.5 30B Q4 and Q5 GGUF versus Qwen4 35B-A3B**

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · TalkToAI Research · Preprint 1.0 · December 2026

[Read the PDF](SpectraMind-Q-Glimmer-1.5-study.pdf) · [Cite on Zenodo](https://doi.org/10.5281/zenodo.25402902) · [Reproduce the analysis](../../artifacts/muse-q-glimmer-qwen4-1.0/) · [Muse Q GGUF files](https://huggingface.co/shafire/SpectraMind-Q-Muse-Glimmer-1.5-30B-GGUF)

We compared SpectraMind Q - Muse Glimmer 1.5 30B (Muse Q) with the earlier SpectraMind Q on Qwen4 35B-A3B using 64 matched questions. Muse Q passed 35 exact answers in Q4_K_M, 31 in Q5_K_M and 29 in Q3_K_M. The archived SpectraMind Q on Qwen4 passed 32. Under an exploratory value check, the same systems passed 37, 33, 31 and 35, respectively.

A separate Q4 experiment held the parent conversion fixed. With native instructions the original weights passed 29 questions and the adapted weights passed 35. Project notes changed the input on seven questions. With those notes enabled the corresponding counts were 28 and 35. We report paired gains and losses, the actual replies and throughput on an RTX 3050 with 8 GB VRAM and 32 GB system RAM.

The 64 items cover research methods, quantum mechanics, logic and data, and a small GSM8K sample. The two model families differ in architecture, precision and instructions. This fixed short-answer test cannot establish general intelligence or performance on long research tasks. The training and development records remain private. OpenAI Codex assisted with implementation, measurement, analysis and writing.

![Exact and value matches on the 64 questions](muse-q-vs-qwen4.png)

## Availability

The companion archive contains evaluation evidence and verification scripts. Review the [study plan](../../artifacts/muse-q-glimmer-qwen4-1.0/PROTOCOL.md), the [Q4 control](../../artifacts/muse-q-glimmer-qwen4-1.0/CONTROL.md) and the [16 December Qwen4 archive](../../artifacts/spectramind-q-stock-2026-12-16/). The article and original figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This preprint has not been peer reviewed.
