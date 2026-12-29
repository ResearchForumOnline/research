# Four-arm readout on a five-degree rotation grid

**Shafaet Brady Hussain · 29 December 2026 · Preprint 1.0 · CC BY-NC 4.0**

This folder is a self-contained offline analysis of the recorded measurements. It is separate from products, training data, advertising and paid material. No submission, provider login or network connection is needed to check the results. The preprint has not undergone peer review. See [rights and attribution](../REUSE.md).

- [PDF with vector figures and links](../output/pdf/Four-arm-readout-on-Tuna-9.pdf)
- [Editable Markdown reading copy](Manuscript.md)
- [Typeset manuscript source](manuscript.py) and [layout functions](layout.py)
- [Original hardware protocol](data/protocol.md) and [exploratory protocol](data/secondary-protocol.md)
- [Observed nine-bit counts](data/observations.json) and [circuit plan](data/plan.json)

## Read the evidence

Forty 100,000-shot hardware jobs returned four million physical outcomes. The two estimators have equal shot budgets. They use different jobs. Ten blocks contain only four orientations up to relabeling. The first block, setting 4, motivated the median reconstruction. Setting 5, fourth in collection order, contains the readout transition. Retaining all ten blocks is the primary analysis.

The local CPU, local RTX 3050 and private Tesla T4 simulations each contributed four million classical draws. The GPU checks used the same seed and code. No simulated draws are pooled with physical counts. The exact analytic calculation draws no samples. This package carries results from existing runs only.

## Reproduce without hardware

Open a shell in the source directory. Keep assertions enabled. On this PC use the environment versions below. The lightweight checks require only Python 3.10 or later.

~~~text
python -I -B data/reconstruct.py
python -I -B check_tables.py
python -I -B check_allocations.py --check
python -I -B check_thresholds.py
~~~

The first check recreates the cQASM input text and checks all 40 digests, shot totals and key RMSEs. It uses the 40 histograms in data/observations.json with wire 0 at the right. The second checks saturation, per-wire and per-axis statistics, circular errors, orientation sensitivity and leave-one-out ranges.

The third check verifies the [repeat allocations](data/allocation.json) behind the practical value section on page 2. Each setting has three whole jobs with identical circuit digests. One supplies the repeated endpoint for interpolation. Two supply the nearest estimate. The opposite endpoint stays fixed. Each estimator gets 200,000 shots per setting. Reassigning whole jobs preserves the joint measurement of all nine bits. The 59,049 choices across ten settings reuse the same data. They test sensitivity to the allocation and do not provide independent replications. The original assignment remains the primary analysis.

The fourth check verifies the analytic thresholds on page 8 using the recorded plan. It recomputes the mean squared errors over eight coordinates at every setting, including the integers immediately below and above the point of equality. For a target at the nearer offset of 0.625°, interpolation first wins at 2,368 shots per job. For an offset of 1.875°, the threshold is 31. Both estimates consume two jobs each. This calculation assumes ideal independent sampling and uses no observed hardware outcomes.

For the numerical replay use Python 3.13.13 with NumPy 2.5.5, the version used for the matched histogram resampling.

~~~text
python -I -B analysis.py
~~~

This command rebuilds hardware and simulated means from saved counts, checks the analytic grid result and verifies the stored estimates. It resamples complete nine-bit histograms within jobs 2,500 times with NumPy default_rng seed 2912033, in the stored plan order, sorted by bit string, in batches of up to 128. Percentile ranges are conditional on the observed histograms. Its output is recorded in [audit.json](data/audit.json).

The random number implementation matters. The manuscript’s shot percentiles replayed to the check tolerance under NumPy 2.5.5. NumPy 2.3.5 produced slightly different empirical percentiles with the same seed. This difference does not affect the observed outcome counts or point estimates. The strict interval check deliberately exposes that difference.

## Measurement and control files

- data/geometry.json contains the fitted circles, square edges and Fourier search results. The source artwork is excluded. The optional measure.py script expects a Python interpreter with Pillow as argument one and a 1200 by 1200 RGB source image as argument two. The outer interpreter needs NumPy. Its output is separate from the frozen data folder.
- data/scores.json contains 80 signed components per source with target values, job means, matched estimates and breakdowns. data/matched-controls.json and data/secondary.json record the control statistics and circular errors. data/phase-diagnostics.json records the original post hoc groupings.
- The four orientation omissions on all ten settings in phase-diagnostics.json differ from the additional nine-setting check in Table 8’s discussion. The latter explicitly excludes ID 4 first. The check_tables.py script reproduces the nine-setting variant from the saved per-block RMSEs.
- data/cpu-sim-counts.json stores the CPU samples in nine-bit order. data/rtx.json and data/gpu.json store the eight-wire draws in logical order. Rows follow setting ID and then N0, L, U, N1. The audit maps these draws to the physical index convention. The CPU sampled 512 bins for nine wires with wire 7 fixed to zero. The GPUs used float64 sampling from a cumulative distribution over 256 outcomes for eight active wires. The CPU used NumPy 2.5.5. The GPU runs used PyTorch 2.14.1+cu130 and 2.11.0+cu130 respectively. Sampler seed 261229 was shared.
- gpu_sampler.py records the earlier local tensor sampling procedure. synthetic.py describes the independent axis replacement and binomial checks. Neither script is required to replay the empirical findings. The fixed synthetic counts are in data/synthetic-controls.json. The synthetic noise experiment used seed 1261229. One common 7-degree offset defeats the symmetry check.
- data/readout.zm contains the independent ZMath calculations. data/crosscheck.json stores the numerical cross-checks without a compiled dependency. No product code, credentials, private identifiers or submission scripts are included.
- The primary plan SHA-256 is 710145872e342fce3c65aa822a20c1527a831f4260f01edf0f3d9f3c9cb1d00c. The secondary protocol SHA-256 is 27159d4c40bd377b59c350148e19c0d573c8a5dbe8cc078bbb0d5de731acc3d7. The archive manifest covers the submitted plan, data and paper.

## Rebuild the manuscript

The PDF was prepared on Windows with ReportLab 4.4.9. It uses locally installed Cambria, Calibri and Consolas. Set PAPER_FONTS to a directory with the required font files if necessary. The output directory is relative to the source tree. Make a working copy first to keep the checked PDF intact.

~~~text
python -I -B manuscript.py
python -I -B export_markdown.py
~~~

The two scripts generate the PDF and the editable reading copy respectively. The authoritative text and layout live in manuscript.py. Edits made directly in the Markdown file are independent of the PDF. The PDF links ten references and resources. Manuscript.md lists the same links in plain text. The paper and original study data carry a CC BY-NC 4.0 licence. The original artwork is excluded. See REUSE.md for scope.
