# Fusion Reactor Quantum Tests for West Burton STEP

**ZMath and ZChip for diagnostic data and maintenance checks**

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · Independent researcher, Nottingham · 27 December 2026 · Preprint 1.0

[Read the paper](Fusion-Reactor-Quantum-STEP.pdf) · [Zenodo DOI](https://doi.org/10.5281/zenodo.25673025) · [Download the offline replay](https://github.com/ResearchForumOnline/research/raw/refs/heads/main/papers/fusion-reactor-quantum-1.0/Quantumfied-STEP-Replay.html) · [Download the evidence ZIP](https://github.com/ResearchForumOnline/research/raw/refs/heads/main/papers/fusion-reactor-quantum-1.0/STEP-evidence.zip) · [Checksums](SHA256SUMS.txt)

## Start with the decision

A reviewer can check one simulation export, compare diagnostic recovery and forecasting baselines, and reproduce a guarded storage decoder. Pages 18–20 set out the practical value, instructions and evidence needed for a pilot. This is an independent, AI-assisted preprint. No STEP affiliation, peer review, safety qualification, quantum advantage or project time saving is claimed.

| Test | Reproducible observation | Boundary |
|---|---|---|
| ZMath direction scores | 36 Tuna-9 circuits returned 2,359,296 joint shots. Both estimates reproduced 1,024 of 1,024 scores on rounding. | Best device-based forecast over nine MAST-U discharges gave 17.449 mm mean absolute error at about 10 ms. Last observation gave 17.100 mm. |
| ZChip data recovery | For this 112-bit layout the guarded decoder restored single fully inverted intervals through 111 bits and refused full inversion. | Equal-size specialised Reed–Solomon also separated the single intervals. Eight scattered flips led to 177 wrong acceptances in 10,000 guarded trials. |
| Missing diagnostic views | After a simulated 40 ms loss of three views the recent fit preserved 96.72% of rounded crossings, against 94.25% with carry-forward. | The gap must be known. This reconstructs virtual signals using the nine remaining channels. A shorter gap favoured carry-forward. |
| Geometry | Checking sampled poses missed 419 contacts. Adaptive refinement matched 57,344 fixed-radius decisions and used 94.8% fewer segments than uniform fine sampling. | Artificial paths against a public MAST contour. The original timing is machine-specific. A separate exact-tangency set required review. |
| STEP simulation export | Two labelled views share a stored path. Removing view 12 leaves the rounded position at 7. | Ask how the original file was constructed before assigning a cause. No current equipment failure is established. |

## Three ways to repeat the work

1. **Browser only.** Save Quantumfied-STEP-Replay.html locally. Open it in a modern browser and choose **Run all checks**. Try the ZChip presets for 16, 111 and 112 flips, change the input message and save all 1,024 ZMath scores. The page recalculates results from histograms, predictions and counts. The [original Quantumfied app](https://github.com/ResearchForumOnline/Quantumfied) has different experiments.
2. **Raw records.** Unpack the ZIP, open a terminal in STEP-evidence and run `python verify_value.py` with Python 3.12. It uses the standard library, recounts the joint returns, checks the six shot budgets and validates the results in the main tables. The archive contains the raw records, circuits, all 180 estimates and the earlier ZMath study in a separate archive. The earlier 3,604,096 measurements do not count towards this run.
3. **Full calculations.** In that folder with a fresh Python 3.12 environment, run the commands below. Installation needs network access. The numerical replay runs offline, including independent Python checks of both codebooks. To add the original Go scanner and ZMath export, install trusted copies of those tools and append `--go go --zmath zmath` to the second command. Do not submit hardware jobs for a replay.

```text
python -m pip install -r requirements.txt
python reproduce.py
```

### Diagnostic review

Run `python study/test_views.py` followed by `python study/audit_views.py`. The second command deliberately exits with status 1 on the supplied data. The review flags are channel 12 (declared −110°, stored −70°) and coincident views 10 and 12. Regenerate the CSV from the original input geometry, check the sign convention, and compare before drawing a conclusion. The archive README gives the column definitions.

See the archive’s METHODS.md for derivations and controls, PROGRAMME.md for thirteen engineering questions and SOURCES.md for provenance. The paper discusses public measurements and computational tests. No new physical plasma experiments took place. Independent reproductions, including contrary results, are welcome.

## Attribution

[ZMath Directions](../zmath-directions-1.0/) · [ZChip](https://github.com/ResearchForumOnline/ZChip) · [Earlier clearance study](../quantumfied-1.0/West-Burton-STEP.pdf) · [MAST-U and STEP source data](https://doi.org/10.14468/7fjj-p470) · [Quantum Inspire](https://www.quantum-inspire.com/)

Research questions and prior work by Shafaet Brady Hussain. OpenAI Codex assisted with study design, code, submission of the quantum jobs, analysis, writing and release. The author develops ZMath and ZChip and has an interest in their use. See [reuse and licensing](REUSE.md) for the separate terms. [BibTeX](cite.bib).
