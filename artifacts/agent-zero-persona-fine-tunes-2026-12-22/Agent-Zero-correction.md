# Audit correction for the two Agent Zero fine-tunes

**23 December 2026** · [Original working paper](https://doi.org/10.5281/zenodo.25542661)

The original comparison from 52% to 95.5% is withdrawn in this revision. The first percentage is a displayed score. The second is a fraction of examples passing screening. The examples also differed. The records cannot establish how much a change of instructions helped.

| Saved group | Displayed score | Passed | Flagged | Pass rate |
|---|---:|---:|---:|---:|
| Separate Agent Zero pilot | 52% | 7 of 49 | 42 | 14.3% |
| AI Person imported seed | 76% | 38 of 61 | 23 | 62.3% |
| AI Person nine generated batches | 81–96% | 1,976 of 2,250 | 274 | 87.8% |
| **AI Person total including seed** | **76–96%** | **2,014 of 2,311** | **297** | **87.1%** |
| **Agent Zero final project** | **82–100%** | **2,345 of 2,455** | **110** | **95.5%** |

The final projects contain 4,766 entries across 21 batches. The separate pilot adds one audit record. The seed and nine generated batches are components of the AI Person total. The 43 issues recorded in the pilot concerned 42 flagged examples. The project registries also show administrative approval, a separate status. No new generation or training was needed.

**How to check.** In [the batch table](Agent-Zero-counts.csv), add passed and flagged within each row, then divide passed by that total. For a project, divide the sum passed by the sum of examples. The table keeps the order displayed in each project. It contains no prompts, account identifiers or credentials. The saved batch summaries and split counts were checked on 23 December. The SFT Studio tester report of 21 December, page 3, also records the pilot counts. The underlying records are private. These are author records without external replication.

The original totals and training receipts stand. Passing counts equal 1,813 + 201 and 2,110 + 235. Counts alone cannot verify individual row membership or model quality. No results from unrelated simulation runs enter these denominators.
