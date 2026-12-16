# Reset transformations in Zero Boundary Algebra with exchanged anchors

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · Working paper 1.0 · 16 December 2026 · [DOI 10.5281/zenodo.25303238](https://doi.org/10.5281/zenodo.25303238)

[Read the 5-page paper](zba-exchanged-anchors-1.0.pdf) · [Try the example](https://talktoai.org/research/zba-exchanged-anchors/#try) · [Run the checks](../../artifacts/zba-exchanged-anchors-1.0/) · [LaTeX source](zba-exchanged-anchors-1.0.tex) · [BibTeX](cite.bib)

A rule on four states is enough to attain the upper bound. The rule `0001` sends three inputs to 0 and the last to 1. The mirror `1032` exchanges 0 with 1 and 2 with 3. These generate eight different maps, including two constant maps. A stable reset has at most six. In the mirrored data experiment, even a single state left fixed by the mirror forces a label conflict.

## Abstract

A mirror that fixes both reset destinations permits at most six transformations. If it exchanges them, the possible counts are four, six and eight. We prove a formula for larger groups of symmetries, count all rules for a single mirror and derive the minimum number of label conflicts under mirrored augmentation. We also determine when a repair can remove approvals without adding any. A closure test covers 92,832 exchanged-anchor cases. A separate audit tests 43,680 rules for label conflicts and repairs.

## Interpretation

Here the mirror really exchanges the destinations. The original ZBA 1.1 mirror fixes them. The eight-transformation case requires that a second reset can change the first answer.

Earlier work · [Zero Boundary Algebra 1.1](https://doi.org/10.5281/zenodo.21987913)

## Research and materials

Shafaet Brady Hussain supplied the original research, directed these tests and proposed analysing data for recursive fine-tuning. OpenAI Codex proposed the mathematical extensions, developed proofs and code, ran the calculations, assisted the literature search and drafted the text. The checks share that origin. The author takes responsibility for the record. Independent replication and external peer review remain open.

The original text and tables are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is MIT licensed. The archived package includes a checksum list and replication instructions.
