# Four-arm readout on a five-degree rotation grid

**[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · 29 December 2026 · Preprint 1.0 · [CC BY-NC 4.0](REUSE.md)**

[Read the paper](output/pdf/Four-arm-readout-on-Tuna-9.pdf) · [Read as text](source/Manuscript.md) · [Reproduce the results](source/README.md) · [Check the files](SHA256SUMS.txt)

## When a better score can hide a change in readout

How much of a gain survives a change in the readout of one qubit? Forty jobs on Quantum Inspire’s Tuna-9 returned 4,000,000 physical shots. The experiment compared nearest-grid rounding with sine-weighted interpolation at the same shot budget.

| Analysis | Nearest RMSE | Weighted RMSE | Interpretation |
| --- | ---: | ---: | --- |
| All ten settings | 0.333097 | 0.312485 | Planned comparison |
| Nine settings after the first | 0.021489 | 0.008291 | Exploratory normalized median, using known symmetry |
| Same median, also omit the transition | 0.020157 | 0.008353 | Sensitivity check on eight settings |

**Practical value.** The raw error fell 6.19% overall. When the block containing the readout change was omitted, the reduction was 0.14%. Page 2 shows how to use per-wire counts, repeated jobs and job order to investigate a result like this before collecting more data. The 59,049 ways of assigning repeat jobs all favored weighting, but each reuses the same observations.

The reconstruction requires four known quarter turns and a unit-length target. A shared angular bias can pass the symmetry check. The study tests readout accuracy on prepared directions. It establishes no computing speedup or quantum advantage.

The hardware histograms and three simulation runs are recorded separately. The [protocol](source/data/protocol.md), [secondary plan](source/data/secondary-protocol.md), [allocation results](source/data/allocation.json) and [ZMath arithmetic](source/data/readout.zm) are available offline. The preprint has not undergone peer review. The acknowledgment on page 12 describes AI assistance.
