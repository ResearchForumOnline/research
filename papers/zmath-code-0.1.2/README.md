# ZMath Code | Six symbols, a compiler and a live website

Shafaet Brady Hussain · 21 December 2026 · Working paper · 17 pages

[Paper](ZMath-Code-0.1.2.pdf) · [Source and replay](ZMath-Code-0.1.2-replay.zip) · [Zenodo](https://doi.org/10.5281/zenodo.25468550) · [Academia.edu](https://www.academia.edu/184475357/ZMath_Code_Six_symbols_a_compiler_and_a_live_website) · [Read online](https://talktoai.org/research/zmath-code/) · [Browser editor](https://talktoai.org/zmath-code/) · [Cite](cite.bib)

ZMath Code 0.1.2 recorded lower median times in all 45 batch comparisons and all 45 single-launch comparisons against the tested C, C++ and Rust programs. The five tasks process V14 signals on macOS, Linux and Windows.

## Practical value

A compiler can halve the storage used by these arrays while preserving their values. The same-Mac test measured the difference an upgrade made for two operations that had previously fallen behind. On one virtual Apple M1 the median time per fresh launch fell by 8.3% for mirror counting and 6.1% for invalid words relative to version 0.1.1.

## What the numbers mean

The [0.1.2 measurement plan](https://github.com/ResearchForumOnline/ZMath-Code/blob/v0.1.2/docs/PROTOCOL-012.md) fixes counts and scoring. The optimizer emits C17. The C and C++ controls share a source. These tests measure related signal operations. Other programs may perform differently. The [main job](https://github.com/ResearchForumOnline/ZMath-Code/actions/runs/50710426883) and [two-version experiment](https://github.com/ResearchForumOnline/ZMath-Code/actions/runs/50710808680) answer different questions.

Open READ-FIRST.txt in the archive. From its root run python bench/medians.py and python bench/version_report.py. With Zig installed, run python bench/replay.py. The separate C verifier matched all 8,020 distinct answers. The repeated schedules across four primary rounds account for 56,850 requests per implementation.

[Source release](https://github.com/ResearchForumOnline/ZMath-Code/tree/v0.1.2) · [Download the compiler](https://github.com/ResearchForumOnline/ZMath-Code/releases/tag/v0.1.2) · [Raw medians](medians.csv) · [Same-Mac comparison](mac-versions.csv)

OpenAI Codex assisted with implementation, test design, execution, analysis, deployment, figures and writing. Shafaet Brady Hussain directed and reviewed the study. This working paper has not undergone independent peer review.

Original text, figures and measurement tables use CC BY 4.0. Original software uses Apache 2.0. The V14 vocabulary from Quantum Seal V retains CC BY 4.0 attribution. Third-party terms remain in force.
