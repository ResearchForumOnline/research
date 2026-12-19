# Quantum memory and the changing wall

Shafaet Brady Hussain · Independent working papers · 19 December 2026 · v1.0
[ORCID](https://orcid.org/0009-0003-3420-7544) · [TalkToAI](https://talktoai.org/research/quantum-foundations/) · [Illustrated volume](volume.pdf)

[Zenodo · 10.5281/zenodo.25432499](https://doi.org/10.5281/zenodo.25432499) · [Academia.edu](https://www.academia.edu/184408614/Quantum_memory_and_the_changing_wall)

ZBA = Zero Boundary Algebra. Three theoretical investigations and two applied studies.
The Tuna-9 experiment tests implementations of ordinary quantum mechanics. The pulse certificate is a mathematical result under stated control constraints.

- [When the same quantum state has two futures](memory.pdf) — Two distinct histories give the same local state. A second interaction recovers the sign. The paper gives an exact prediction bound and a Tuna-9 test.
- [How much Hilbert space does a reset consume?](reset.pdf) — An exact count gives the minimum hidden memory for a reversible reset under a limit on nonzero writes. A single repeated permutation meets the bound.
- [What eight phase settings can say about the Born rule](masks.pdf) — The eight-mask contrast was 0.01156 on the primary pairs. The analysis bounds hidden phase dependence and shows why a detector can imitate it.
- [The missing quarter turn](phase.pdf) — Tuna-9 measured 30.41% arrival at a positive quarter turn and 58.64% at a negative quarter turn. Four blocks agreed on the direction. The mechanism remains unresolved.
- [Four equal pulses win a bounded minimax contest](control.pdf) — Among 487,488 schedules with at most four runs, four equal holds maximize worst-case transfer in the specified three-site model. An integer calculation bounds the continuous minimum.

## Replication

Extract foundations.zip to a new directory. Use Python 3.12 without optimization. Run only on copies if you need to preserve the original output files.

1. Run python verify.py for file checks and python primary.py for all 33 real job records, raw strings, 128 lane rows and contrasts. Only the standard library is needed. PLAN.md was frozen locally before job submission. Its digest is checked. QuTech (2025), Quantum Inspire https://www.quantum-inspire.com/ provided the Tuna-9 processor. The primary study contains 67,584 shots. The pilot is shared across three independent questions. Lane outcomes in one shot can be correlated. A warning concerned Q3 and Q7. All observations are retained.
2. Install NumPy and run python checks.py, python pulse.py and python certificate.py. See control.pdf page 3 for the numerical enclosure. The fifth column after the schedule in pulse.json tests is the stress mean. The earlier angle-based bound in that file is exploratory. The integer certificate is decisive.
3. Optionally use the recorded package versions in requirements.txt to regenerate circuits with python lab.py. Use a separate scratch directory with design.py and lab.py. Manifest floating-point fields may vary by platform. No script connects to a processor. Individual circuits are cQASM 3.0. Historical round F comes from the author's earlier Tuna-9 archive https://doi.org/10.5281/zenodo.25349630 (CC BY 4.0, table edges.csv copied as historical.csv). design.py derives from that release under its MIT license.
4. Use python figures.py for vector plots and tectonic memory.tex (likewise reset, masks, phase and control) for the papers. The cover illustration is conceptual. The PDF volume retains the original page numbering. Read measured contrasts as descriptive. No independent replication or peer review is claimed.

Shafaet Brady Hussain supplied the questions, earlier ZBA framework, transfer design and research direction. OpenAI Codex assisted substantially with derivations, literature search, experiment design, execution, verification, interpretation and writing. Built-in OpenAI image generation produced the cover illustration. See illustration.txt and LICENSE.md.
