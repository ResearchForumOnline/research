# Cycle memory in probability, quantum mechanics and control

**Shafaet Brady Hussain** · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · Working papers 1.0 · 17 December 2026

> theory is good but non actionable theory is close to useless
>
> Shafaet Brady Hussain

## Try the transfer first

Download [Transfer-lab.html](Transfer-lab.html) and open it locally. This offline calculator compares a fixed middle energy with a sign change between intervals. It draws the populations, chooses the fastest exact schedule within a stated family and exports a binary control word for rounded timing. It requires no account or installation.

For a three-site chain with equal links and middle energy restricted to ±J, either constant sign has maximum arrival probability 0.75. Four timed intervals give unit arrival in the ideal Hamiltonian. The rounded bytes A4 24 A4 24 give 0.999884. A path held at zero detuning is faster when available. On a gate processor with no trajectory requirement, a direct compilation uses one entangling gate instead of ten. The circuit study includes a noise simulation with historical calibration data. **No quantum processor was run.**

## Read the three papers

| Working paper | What it establishes |
| --- | --- |
| [A binary switch for three-site quantum transfer](Binary-quantum-transfer.pdf) | Four equal pulses, a speed bound, binary timing, alternate dynamics, full-unitary tests, calibration sensitivity and a hardware test plan. |
| [Probability and quantum mechanics with cycle memory](Probability-and-quantum-mechanics.pdf) | A finite reformulation and five mathematical systems for wrap probabilities, phase measurements, inverse observations, Gaussian tails and shared guard repair. |
| [How many states must a quantum counter have?](Quantum-counters.pdf) | An exact three-or-four mode construction, quantitative overlap bounds, period constraints and a two-qubit test. |

The numerical results concern the explicit models in the papers. The five systems build on established mathematics. No universal superiority, new physical law, independent experimental validation or priority is claimed.

## Run the experiments

In a fresh directory containing the replication files, use Python 3.12 with assertions on. The base suite needs NumPy only. The optional SDK replay runs entirely offline after dependency installation.

```sh
python -m pip install numpy==2.3.5
python run.py
python code/plan.py --ratio 1 --delay 0.01 --max-pairs 32
```

For all simulations, install the additional dependencies listed in requirements-sdk.txt and rerun. No account, backend credentials or network submissions are used.

```sh
python -m pip install -r requirements-sdk.txt
python run.py --snapshot --out full-replay
node code/check-lab.cjs
```

Use `--sdk` instead of `--snapshot` to check only the ideal SDK tests in addition to the base suite. The optional calculator test uses Node.js. The main suite takes roughly one to several minutes on a desktop. It writes new tables to rerun/ by default and never updates the published results. Run `python verify.py` to check file integrity. Run `python verify.py full-replay` to compare a complete replay to the published tables. Exact bytes can vary across numerical libraries, time zones and equivalent word choices. Review any mismatch before drawing conclusions.

## Using the files

The [circuits](circuits/) folder contains switch.qasm, fixed.qasm and ticks.qasm for equal-budget comparisons, direct.qasm for the optimized final operation and four marker examples. All use OpenQASM 2. The bit order in a measurement string is q1 then q0. Transfer starts at 00 and succeeds at 01. For the marker circuit, decode any string ending in 0 as count zero. Decode 01 as one and 11 as three. Count four aliases to zero deliberately. The binary file is a parameter stream for the defined simulator, with one sign bit and seven duration bits per byte. It is not a hardware executable.

| Script in code/ | Numeric outputs in results/ |
| --- | --- |
| wall.py, plan.py | words, wall_grid, wall_noise, split, planner and summaries |
| qasm_check.py, snapshot.py, marker.py | Full matrix comparisons, simulated counts, all eight historical layouts and marker readings |
| wraps.py | 768 exact comparisons and integer and rational checks |
| quantum.py, synthesis.py | Phase designs, sampled losses, path enumeration and coefficient reconstruction |
| inverse.py | Candidate probabilities, 60 archived score checks and intervention budgets |
| gaussian.py | Positive quadrature brackets and Taylor and Chebyshev controls |
| guards.py | Exact costs against exhaustive label deletion |
| clocks.py | Exact, approximate and period-constrained dimensions |
| challenges.py | Extra rational phase, graph, tick, bootstrap and missing-row checks |

[Study design](PROTOCOL.md) · [Evidence and data lineage](SOURCES.md) · [Rights](LICENSE.md)

The tex/ folder contains the manuscripts, vector figures and shared style. To rebuild the PDFs, run Tectonic on wall.tex, returns.tex and clocks.tex from inside tex/. The sources map to the papers in the order above. The optional code/figure.py regenerates the two vector figures with ReportLab. For the online release the PDFs are at this folder's top level. The smaller replication archive retains the PDF sources and links to [the papers](https://github.com/ResearchForumOnline/research/tree/main/papers/cycle-memory-1.0).

## Research disclosure

The work extends the author's public Zero Boundary Algebra, cycle memory, guarded resets, Quantum Key Equation, recursive Gaussian and offline circuit research, and his proposal to test a changing barrier with binary control. He reviewed the papers. OpenAI Codex contributed to literature searches, proposed extensions, derivations, programming, numerical comparisons, drafting and typesetting. Computed results and archived measurements are distinguished in the text. The papers have not been independently peer reviewed.
