# Counting collisions and ambiguous parameters in the Quantum Key Equation

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · Working paper 1.0 · 16 December 2026 · [DOI 10.5281/zenodo.25303251](https://doi.org/10.5281/zenodo.25303251)

[Read the 6-page paper](qke-collisions-1.0.pdf) · [Try the example](https://talktoai.org/research/qke-collisions/#try) · [Run the checks](../../artifacts/qke-collisions-1.0/) · [LaTeX source](qke-collisions-1.0.tex) · [BibTeX](cite.bib)

When both observed products equal 6 on the grid 1 to 8, Q can be 1, 2, 3 or 6. Those four settings make one curve and six pairs. Across the 512 settings, a lookup using only the curve can be right on at most 422 original labels. Rewriting each target to match its own prediction removes 90 visible errors without recovering a single additional original label.

## Abstract

In the normalized Quantum Key Equation, a curve identifies two products of three positive parameters. We count settings with another explanation using primitive vectors and rectangular multiplication tables. We give a convergent formula for the limiting fraction under uniform integer sampling. At grid side 2,048, exactly 2,977,721,538 of 8,589,934,592 settings are ambiguous. We then test how a deterministic lookup scores when its predictions replace its targets. The source labels stay separate throughout.

## Interpretation

These counts assume exact curves on a uniform positive integer grid. The continuous model has infinitely many rescalings. The label experiment tests a lookup rule. It measures neither a neural network nor a physical quantum device.

Earlier work · [Can a response curve identify Q?](https://doi.org/10.5281/zenodo.25245604)

## Research and materials

Shafaet Brady Hussain supplied the original research, directed these tests and proposed analysing data for recursive fine-tuning. OpenAI Codex proposed the mathematical extensions, developed proofs and code, ran the calculations, assisted the literature search and drafted the text. The checks share that origin. The author takes responsibility for the record. Independent replication and external peer review remain open.

The original text and tables are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is MIT licensed. The archived package includes a checksum list and replication instructions.
