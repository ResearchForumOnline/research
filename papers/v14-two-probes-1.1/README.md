# Two probes after the difference is known — Direction scores and erasures in V14

**Shafaet Brady Hussain** · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · Independent researcher and founder, TalkToAi · Nottingham, UK

Preprint 1.1 · 1 January 2027

[Read the paper](V14-Two-Probes-v1.1.pdf) · [Download the reproducibility archive](V14-Reproducibility-v1.1.zip) · [Cite this work](cite.bib) · [Earlier V14 verification study](https://doi.org/10.5281/zenodo.25809432)

## Changes from [version 1.0](../v14-two-probes-1.0/)

Theorem 8 and its proof appear on pages 11–12. The extension count and the classification of the unlabelled sets concern the constraints of Section 8. Pages 13–14 give two applications. Page 17 proves the count-based purity calculation and documents the additional checks. The AI example is a finite classification problem. The quantum example uses ideal probabilities and synthetic counts.

## Abstract

Two valid 14-bit words encode pairs of signed coordinate directions. A reader knows exactly which bits changed and can inspect selected bits of the old word. How many inspections determine the two direction comparisons? For the published 32-word V14 table, two suffice even when any five known positions of the old word are unavailable. Some differences require both probes. With six erasures, exactly 2,945 of the 3,003 erasure sets retain the two-probe guarantee, two require three probes and 56 make exact recovery impossible for some difference.

For 896 of the 1,024 ordered writes, two unchanged coordinates identify the entire unordered pair in the absence of erasures. The other 128 writes have fixed comparisons given the difference. A four-element translation group explains this split. A Hadamard construction extends the argument to other lengths. Under the specified tags, symmetries and distance condition, the sharp size limits at length 14 are 40 balanced words and 44 words with unrestricted weights. Every balanced 32-word family under these constraints has exactly two extensions to 44, intersecting in its unique balanced 40-word completion. Adding four words to the published table suffices to encode all 36 two-qubit local Pauli records. We illustrate the distinction between the two scores and their sum in a classical purity estimator and a feature map. Fourteen ZMath Code programs accompany the proofs.

## Value

A device that already receives an exact change pattern can recover two signed comparisons by probing at most two old coordinates. The paper identifies the first failures and supplies a decoder. The bound counts old-word probes only. Producing the difference, reading whole memory words and timing real implementations require separate accounting.

## Reproduce the results

Extract the ZIP and open its README. It contains the LaTeX manuscript source, all fourteen ZMath Code programs, archived inputs, transcripts, an offline compiler source bundle and instructions for Linux and Windows. With ZMath Code 0.1.17 installed, run `sh reproduce.sh` from the extracted directory on Linux. The historical data analysis reuses existing public results. No new quantum hardware jobs were run.

## Provenance and licences

Hussain developed V14 and directed the investigation. OpenAI ChatGPT and Codex assisted with conjectures, proofs, checks, literature review, programs and writing. This preprint has not undergone external peer review. Priority remains open.

The manuscript, figures and new result tables use [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). New verification software uses [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0). Source data and bundled compiler files retain the licences and notices described in the archive.
