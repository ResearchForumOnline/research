# Evidence and Computation

## Ten studies in mathematical modelling, local AI and encryption

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK · 13 December 2026 · Working papers, version 1.0

These studies revisit the Agent Zero and ZeroThink designs, Zero Boundary Algebra, ZMath and TalkToAi Code. The method varies by question. Papers 01 and 09 analyse classification data and archived outputs. Papers 02–05 establish results under explicit mathematical assumptions. Papers 06–08 examine encryption and measurement claims. Paper 10 tests a workflow model with synthetic records.

| No. | Read the manuscript | Print |
| --- | --- | --- |
| 01 | [When does a phase feature help?](papers/01-phase-features.md) | [PDF](pdf/01-phase-features.pdf) |
| 02 | [A faster sum for recursive Gaussian functions](papers/02-recursive-gaussians.md) | [PDF](pdf/02-recursive-gaussians.pdf) |
| 03 | [How much can five agents agree on?](papers/03-five-votes.md) | [PDF](pdf/03-five-votes.pdf) |
| 04 | [When distinct verdicts change meaning](papers/04-verdict-transformations.md) | [PDF](pdf/04-verdict-transformations.pdf) |
| 05 | [Which reset failures are reachable?](papers/05-guarded-resets.md) | [PDF](pdf/05-guarded-resets.pdf) |
| 06 | [How much uncertainty can a second factor add?](papers/06-vault-factors.md) | [PDF](pdf/06-vault-factors.pdf) |
| 07 | [Two encryption keys, one recovery authority](papers/07-device-custody.md) | [PDF](pdf/07-device-custody.pdf) |
| 08 | [Can a public quantum measurement add secrecy?](papers/08-measurement-secrecy.md) | [PDF](pdf/08-measurement-secrecy.pdf) |
| 09 | [Which local model successes travel across hosts?](papers/09-portable-coverage.md) | [PDF](pdf/09-portable-coverage.pdf) |
| 10 | [When an approval and an outcome belong together](papers/10-receipt-lineage.md) | [PDF](pdf/10-receipt-lineage.pdf) |

## Reproduce the calculations

Run from this folder using Python 3.12. The checked environment used Python 3.12.14, NumPy 2.3.5 and Node 24.24.0.

    python checks.py
    python -m pip install numpy==2.3.5
    python phase.py

The first script uses the standard library and reads data/paired.csv. Compare its output to data/results.json, allowing rounding error. The second downloads two pinned public CSVs unless already present and verifies their SHA-256 digests. It regenerates data/folds.csv. Use a copy if you want to preserve the archived output bytes. No account, model, API key or quantum hardware is needed. See [SOURCES.md](SOURCES.md) for the original test suites and limitations.

## Citation and disclosure

Hussain, Shafaet Brady (2026). *Evidence and Computation. Ten studies in mathematical modelling, local AI and encryption*. TalkToAI, version 1.0. Cite individual studies by number and title. [Archive on GitHub](https://github.com/ResearchForumOnline/research/tree/main/papers/evidence-and-computation-2026).

Working paper. Shafaet Brady Hussain develops the systems studied. AI assisted source recovery, derivations, programming, analysis and drafting. No independent validation is claimed. The public papers contain no provider experiment records or private correspondence. Manuscripts and original tables are CC BY 4.0. New analysis code is MIT. See [LICENSE.md](LICENSE.md) for terms.
