# Memory reuse and scheduling in ZChip Auto

*Verified ZIP creation under competing work on a four-core Windows PC*

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · Preprint 1.0 · 30 December 2026 · [CC BY-NC 4.0](REUSE.md)

[Read the 15-page paper](./output/pdf/ZChip-Auto-Verified-ZIP-Memory.pdf) · [Read as text](Manuscript.md) · [Numerical replication package](./output/ZChip-ZIP-replication-v1.0.zip) · [Rights and attribution](REUSE.md)

[Zenodo](https://zenodo.org/records/25787755) · [DOI 10.5281/zenodo.25787755](https://doi.org/10.5281/zenodo.25787755) · [Academia.edu](https://www.academia.edu/185161961/Memory_reuse_and_scheduling_in_ZChip_Auto_Verified_ZIP_creation_under_competing_work_on_a_four_core_Windows_PC)

## What changed

Two files selected before the final test used 34.07% and 35.48% less peak memory at the paired median with the revised writer. Both comparisons held the verification method fixed. All 234 ZIPs in the six-file series passed independent extraction and byte comparison.

## Value

The writer uses space it already has for stored DEFLATE blocks. There is no change to the ZIP format. This matters on machines where spare memory is scarce. The same mechanism leaves a file made of zeros essentially unchanged.

The optional Quiet ZIPs action gives other work priority. In the later experiment, application time fell by 16.93% to 20.00% while ZIP time rose by 7.47% to 27.70% relative to ordinary saves. The paper gives all paired intervals, including unfavourable results. The data do not establish a general increase in computer speed.

## Read the evidence

1. Tables 2 and 3 distinguish verification memory from writer memory.
2. Tables 4 to 7 cover competing work and two, four and six workers.
3. Tables 8 to 11 cover the spiral, V14 history and the selection of an experimental queue limit.
4. Table 12 reports an independent repeat using two labels for the identical program. The initial three-competitor result did not replicate.

Extract the study ZIP and follow its README. Python 3.12 can reproduce the statistics offline from the recorded numerical observations. The ZIP contains no executables. For fresh trials, [ZChip Auto 0.3.8](https://github.com/ResearchForumOnline/ZChip/releases/tag/v0.3.8) supplies the final software and the separate study reference. Their hashes distinguish the versions.

[Earlier worker study](https://doi.org/10.5281/zenodo.25767296) · [Software source](https://github.com/ResearchForumOnline/ZChip/tree/8987de277/zchip-auto) · [BibTeX](CITATION.bib) · [File digests](SHA256SUMS.txt)

This independent preprint has not been peer reviewed. The author develops ZChip Auto and ZMath Code. OpenAI Codex assisted with implementation, experiments, analysis, writing and typesetting.
