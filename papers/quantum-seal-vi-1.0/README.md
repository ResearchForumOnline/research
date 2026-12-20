# Quantum Seal VI | Can four answers authorize two keys?

Shafaet Brady Hussain · 20 December 2026 · working paper 1.0  
Open non-commercial work. AI-assisted and reviewed by the author. No peer review. No new hardware jobs. No live keys or messages.

[ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · [Study page](https://talktoai.org/research/quantum-seal-vi/) · [Licence information](LICENSE.md)

[Read the paper](Quantum-Seal-VI.pdf) · [Try the shot calculator](https://talktoai.org/research/quantum-seal-vi/Shot-Lab.html) · [Download replay ZIP](Quantum-Seal-VI-replay.zip) · [TalkToAI](https://talktoai.org/research/quantum-seal-vi/) · [Zenodo · 10.5281/zenodo.25465593](https://doi.org/10.5281/zenodo.25465593) · [Academia.edu](https://www.academia.edu/184467275/Quantum_Seal_VI_Can_four_answers_authorize_two_keys)

[Finite bound](BOUND.md) · [Design](PLAN.md) · [Shot decision](power.csv) · [Referee protocol](CHALLENGE.md) · [Simulated sessions](witness.csv) · [Loss sensitivity](missing.csv)

**To reproduce the results**, extract the full ZIP. This folder includes selected source files and tables for quick inspection. The instructions below use the full archive.

## Where to start

Read Quantum-Seal-VI.pdf or open Shot-Lab.html in a browser with JavaScript enabled. The calculator uses embedded numerical tables. No server is required. Switch between the middle and high error scenarios, then give the central process both inputs or increase missing groups. Only existing simulations are displayed.

**Decision.** Keep the 2.4 million physical shots in reserve. The computed uniform score from the V record is 83.235971%. The broader searches tied it. The shortened circuit gave 83.245693% only under the middle assumed noise model. Its probability of clearing the historical number was 98.91%, while its probability of also establishing a matched lead with the controls was just 40.39%. Adding arm-by-block noise reduced this to 18.43%. The advance requirement was 80% in the middle and conservative models. The assumed removable error remains unknown. No scores were postselected.

**Practical value.** The finite bound in BOUND.md identifies a family in which changing the message assignment, assisted position and measurement angles cannot improve the V mean at the historical noise level. A simpler circuit is ready to assess once relevant calibration data exist. The four-answer statistical test defines an experiment for a genuinely separated two-site laboratory. In the software test both ordinary keys still suffice for recovery. It would be misleading to infer an intrinsic quantum requirement for encryption. Never use these scores or example software for actual key release.

## Offline reproduction

Extract the folder. Use Python 3.12 with assertions enabled. Install the listed dependencies in an isolated environment. The calculation then works offline. Set the working directory to this folder and run the following commands.

```
python -m pip install -r requirements.txt
python -B replay.py
```

A full replay runs the floating and integer enumerations, repeats the heuristic optimizations, recomputes noise scenarios and session simulations, generates synthetic records and checks the results in a temporary directory. It may take several minutes. The pinned versions were tested on 64-bit Windows with Python 3.12.14. Additional numerical libraries or different CPU architectures can change heuristic tie ordering. The saved realizations and the exact endpoint calculation are included.

- `python -B replay.py --fast` reuses the saved search and certification tables. It checks the selected lookup tables and repeats the other experiments.
- `node test_lab.cjs` checks the local calculator logic against its embedded tables. Tested with Node.js 24. Browser rendering is a separate step.
- `python -B lab.py` rebuilds the embedded calculator from the CSVs and template if desired.
- SHA256SUMS.txt covers all packaged files except itself. The code does not submit jobs. The .cq files are syntax-checked offline examples only. The graph receiver uses b XOR y when scoring. Executing circuit text alone omits this software convention.

## Data lineage

The primary input is prior.csv, 96 aggregate rows derived from the [Quantum Seal V record](https://doi.org/10.5281/zenodo.25464668). The raw provider returns remain in the V deposit. Only numeric summary counts are required to reproduce VI. To rebuild those counts optionally, obtain the V replay archive and verify SHA-256 2ae227de3bceab8d8045e45055e5271cb4d3666999d92464b12160e2003724b7. Extract it separately. From this folder run `python -B prior.py "path/to/Quantum-Seal-V/routes"`. This optional command imports the original offline verification and scoring routines from that verified source and regenerates prior.csv. Expected SHA-256 26ee599b556c8eb7210fb3f7f297c530263eb01b4c02c801842c4f73f3bbbafb. No cloud login is required. The original job integrity checks and the four historical route summaries are in prior.log.

## Reading the evidence

- PLAN.md records the decision criteria before the VI searches. CHALLENGE.md records additional release-test assumptions before that simulation. Neither document is an external registration. The numerical noise scenarios were chosen for sensitivity analysis rather than estimated from native-gate calibrations.
- movable.py, integer_check.py and BOUND.md cover the model-specific result. The latter program uses integer enclosures at p=413/500. The programs share the symmetry table. This calculation is not a general theorem of quantum optimality.
- response.py uses two possible binary measurement settings each. Alice chooses one setting per source and a message per local result. Bob chooses a local setting from the received message and selectors, and returns four signs per result. Each side optimizes while holding the other side fixed. The fitted models remove remote-setting dependence of the marginals by averaging in moment coordinates, preserving the measured parity correlations. This modelling choice presumes neither that the device was isolated nor that the fitted box captures all physical responses. The search uses four models, 300 starts and ten steps per start. Repeated or tied trials are included. No global optimality follows. search.csv is the optimization trace. The four NPZs store the lookup tables.
- physical.py checks 16 source texts and the equivalent observables with and without CZ. The planar fit interpolates a two-axis correlation tensor from four measured averages. It optimizes the two receiver choices independently at each sender-axis pair, covering 72⁴ combinations per fit. It is a response model, with no new gate measurements. The 5° step and nominal 20 ns single-qubit timing come from [Quantum Inspire](https://www.quantum-inspire.com/kbase/tuna-operational-specifics/).
- power.csv holds eight choices of the removed layer and two drift cases. Each simulated arm draws aggregate binomial counts for all settings. The design fits the residual visibility to each V block and setting after accounting for the assumed removable one-qubit depolarization and a simultaneous idle channel. In projected trials the residual visibility and all other hardware effects are held fixed except for the indicated Gaussian drift. The conservative case allows every error to arise elsewhere. The middle scenario is illustrative. No information establishes its likelihood. The t comparison uses six unweighted paired differences, five degrees of freedom and a one-sided 95% lower limit. The historical value is a fixed target, with no uncertainty correction. The controls are checked on the integrated score. Thresholds in physical.json and crosscheck.json are normal-model approximations, separate from the simulations.
- witness.py enumerates 65,536 cases for the V split rule and simulates 50,000 session histograms per model plus one explicit 960,000-group simulation per model. Both are classical calculations. Each Monte Carlo session uses a multinomial draw from the enumerated distribution. It also simulates independent missing groups. Neither the original batch schedule nor a single provider can certify fresh secret inputs at isolated sites. The numbers in witness.csv model a possible future experiment. The central control is explicitly outside the four-bit information restriction.
- custody.py uses disposable AES-GCM, AES Key Wrap and test-only Ed25519 receipts. Checks include fresh challenges, matching objects, approvals and replay. All keys and single-use state are local to one test process. There is no durable store, enforced isolation or real attestation. The receipt is a statement by a simulated referee. It is not a physical proof. The maximum 512-file test result is a functional check.
- The PDF contains linked references. Code and draft prepared with OpenAI Codex assistance. Provider and third-party terms remain in force. No peer review, security audit, external replication, financial commitment or commercial use is implied.
