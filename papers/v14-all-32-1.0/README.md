# All 32 ranks | V14 on Tuna-9 and the cost of decoding

**Shafaet Brady Hussain** · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · Independent working paper · 21 December 2026

[Paper, 20 pages](All-32-Ranks-V14.pdf) · [Statistical supplement](All-32-Ranks-Tables.zip) · [BibTeX](cite.bib) · [Academia.edu](https://www.academia.edu/184560770/All_32_ranks_V14_on_Tuna_9_and_the_cost_of_decoding) · [Zenodo](https://doi.org/10.5281/zenodo.25506202) · [TalkToAI](https://talktoai.org/research/v14-all-32/)

## What we tested

Can a pattern in physical readout data lead to a faster CPU decoder? A 1,200,000-shot study on QuTech’s Tuna-9 covered every five-bit label. V14 recovered 238,539 of 240,000 labels. Its shot-matched Reed–Muller control recovered 239,120. V14 returned fewer wrong labels (49 versus 110) and requested more retries (1,412 versus 770).

An experimental ZMath Code compiler checks 32 groups of four readings together. When the proof fails, it selects individual or parallel table lookups. A compact table saves 12 KiB. On shuffled inputs, its earlier-to-new paired median time ratio was **2.40×** on a Windows Intel Core i5-6400.

| CPU comparison | Grouped | Shuffled |
| --- | ---: | ---: |
| Original layout-tuned controls, 120,000 readings, locked retest | 6/6 | Separate stress test |
| Same vector method transferred to C, C++ and Rust | 0/6 | 6/6 |
| Fresh 3,072-decision pilot against original tuned controls | 6/6 | 1/6 |

Each score counts smaller median times across two table sizes and three control languages. We report the reversals because the algorithm and packet order both matter. These are classical CPU timings on one host. They establish neither a quantum speed advantage nor a general programming-language ranking.

## What the smaller experiment added

Three more acquisitions supplied 6,144 fresh shots. They exposed the cost of mixing easy and difficult readings. An exploratory three-way dispatch cut compact time from 207.0 to 160.4 µs when mixing the original large packets two ranks at a time. It slightly slowed grouped compact input. Another independent sample is needed.

## Check the statistics

For the locked comparison, see pages 14–15 and the supplement’s timings/parity.csv. Pages 16–19 report paired, transferred and follow-up tests. The ZIP contains a guide, aggregate hardware counts, block timings, medians and checksums. [Verify these two files](SHA256SUMS.txt). The private compiler overlay, executables and raw provider records are excluded. This deposit covers the working paper and statistical evidence only.

OpenAI Codex assisted with design, experiments, implementation, analysis, figures and writing. The author is responsible for the interpretation. Independent non-commercial research, without peer review or provider endorsement. Original manuscript and figures © 2026 Shafaet Brady Hussain, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Provider terms](https://www.quantum-inspire.com/terms-and-conditions/) and third-party rights remain in force.
