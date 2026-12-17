# Testing a ZBA changing wall on Tuna-9

**Shafaet Brady Hussain** · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · 17 December 2026 · AI-assisted working paper

[Paper](Tuna-9-transfer.pdf) · [Download the full experiment](https://github.com/ResearchForumOnline/research/raw/main/papers/tuna9-transfer-1.0/Tuna-9-replication.zip) · [Earlier theory and simulations](https://doi.org/10.5281/zenodo.25341807)

## Which circuit to use

On the [Tuna-9 superconducting processor](https://www.quantum-inspire.com/backends/transmons/) we compared implementations of a three-site transfer using a two-qubit encoding. Direct gave the best delivery in the main test. Use the four-CZ Pair version when you need a midpoint. Keep the ten-CZ Wall when you need every sign boundary. This experiment did not change the frequency of a physical middle site or establish a speedup.

| Primary method | Core CZ gates | Right arrivals / 32,768 | Rate |
| --- | ---: | ---: | ---: |
| Fixed at the same modeled duration | 10 | 13,930 | 42.51% |
| Wall with all four signs | 10 | 15,869 | 48.43% |
| Pair with a midpoint | 4 | 18,642 | 56.89% |
| Direct endpoint | 1 | 23,688 | 72.29% |

Pair was ahead of Fixed by 14.38 percentage points and behind Direct by 15.40. The comparison across eight jobs has wide intervals. The rule for beating both controls failed. The raw observations include a serious preparation or readout anomaly on Q3. We kept every shot.

An exploratory follow-up on two pilot-selected connections used 40 separate single-pair jobs. In each block all five methods ran on the same ordered qubits. Among 8,192 observations per arm, Direct reached 92.70%, Pair 88.94%, Wall 64.23%, Fixed 53.85% and the two-CZ fixed circuit at its ideal best time (Peak) 69.56%. Pair was ahead of Peak in 8 of eight blocks and ahead of Direct in 0. The final three blocks took place after a provider calibration and benchmarking interval. These are selected, repeated measurements on one chip.

On a different test of six input states, Direct had a mean observed projection rate of 58.93%, followed by Peak at 46.70%, Pair at 43.43% and Wall at 41.47%. The fixed control at its optimal time exceeded Pair on this metric. This includes state preparation, analysis gates and readout, so it does not isolate channel fidelity.

For this exact midpoint on arbitrary two-bit inputs, four CZ gates are minimal with only local gates and CZ, without ancillas, measurement or feedback. The paper proves the bound. [Numerical rank checks](tables/ranks.csv) cover the analytic angle and all 72 grid settings. The direct endpoint alone needs one CZ. None of these bounds is a claim about device runtime.

For a mechanism check we independently changed the axis in each half of Pair. Equal axes gave 49.67% and 49.44% across all connections. Axis differences of 90 and 180 degrees gave 22.18% and 9.44%. Two connections showed a clear decrease. The other two illustrate the limitations of this device run.

[All placements](tables/edges.csv) · [All jobs](tables/jobs.csv) · [Marginal preparation checks](tables/basis.csv) · [Paired contrasts](tables/contrasts.csv) · [Single-pair follow-up](tables/blocks.csv) · [State projections](tables/probes.csv) · [Axis check](tables/axis.csv)

## Recount the observations

Download and extract **Tuna-9-replication.zip** first. The ZIP contains all raw observations, emitted cQASM, circuit definitions, source files, tables and manuscript. The GitHub folder offers a browsable subset. Run the commands inside the extracted folder using Python 3.12 with assertions enabled.

```sh
python verify.py
```

This first check uses only the Python standard library. Open **Tuna-9-explorer.html** locally to inspect one orientation or connection at a time. The optional filter test uses Node.js. To regenerate the calculations, use a separate copy of the extracted folder and run the following commands.

```sh
python -m pip install -r requirements.txt
python check_circuits.py
python check_cut.py
python analyze.py
python figures.py
python viewer.py
node check-view.cjs
```

For exact regeneration of the cQASM, run design.py, diagnostics.py, basis.py, isolated.py and balance.py in that order. The original order pilot is a standalone X pattern in circuits/order.cq. The numerical checks use SciPy, Qiskit and OpenSquirrel. To typeset the paper, run Tectonic on manuscript/paper.tex inside that directory. All of these steps run offline after dependency installation. Regenerated file hashes can differ with tool versions and newline conventions.

## Read the records

The archive holds 85 separate hardware job outputs. The 149,504 shots are nine-bit readouts. In the concurrent jobs each readout supplies four two-bit observations. They share a physical shot. The calibration jobs and single-pair follow-up have different roles. Use job IDs as cross-references within the [provenance table](data/provenance.json). The provider account is required for live inspection. The archive includes the timestamped device status samples from the queue and collection monitors in `data/provider-status.csv`. Backend status is sampled at the times shown. It does not identify any changes in individual qubit calibrations. The data files contain the supplied result histograms and shot strings. Account configuration and private identifiers are excluded.

* [Main plan](PROTOCOL.md) and primary-manifest.json fix the first comparison. This was a local plan, with no independent preregistration.
* [Diagnostics](DIAGNOSTICS.md) describes phase, midpoint and state checks. [Balance](BALANCE.md) adds the complementary inputs to cover every location.
* [Pilot response](PILOT.md) gives the basis controls. [Isolated comparison](ISOLATED.md) describes the separate follow-up on selected locations.
* The online scripts submit.py, batch.py, collect.py and provenance.py target the Quantum Inspire SDK 4.2.0. They are optional. Submitting a new study requires a separate empty results folder, Quantum Inspire authorization, an available device, and respect for queue limits. Existing receipts intentionally protect recorded runs from resubmission. No online submission is required for verification.

## Credit

QuTech (2025). [Quantum Inspire Home](https://www.quantum-inspire.com/). See [Tuna operating details](https://www.quantum-inspire.com/kbase/tuna-operational-specifics/). Shafaet Brady Hussain supplied the model and research question and authorized the physical test. OpenAI Codex assisted with design, derivation, execution, analysis, verification, writing and figures. The measured observations came from the processor. The manuscript has not undergone independent peer review. See [licenses](LICENSE.md).
