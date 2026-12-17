# Evidence and data lineage

The [starting revision](https://github.com/ResearchForumOnline/research/tree/a39e9eabdfb2b7f8d9c96edde8985d3db0dde3d3) fixes the source archive for this work. The papers contain linked references and identify which results use those sources. A targeted prior-art search does not establish priority.

## Starting ideas and data

- [Zero Boundary Algebra 1.1](https://doi.org/10.5281/zenodo.21987913), [cycle memory](https://github.com/ResearchForumOnline/research/blob/a39e9eabdfb2b7f8d9c96edde8985d3db0dde3d3/papers/ZBA_368_Boundary_Completion_and_Cycle_Memory.pdf) and [exchanged anchors](https://doi.org/10.5281/zenodo.25303238) motivate distinct endpoint, record and mirror operations.
- [Evidence and Computation](https://github.com/ResearchForumOnline/research/tree/a39e9eabdfb2b7f8d9c96edde8985d3db0dde3d3/papers/evidence-and-computation-2026) supplies the recursive sums and guarded path questions in studies 02 and 05.
- [Identifiability](https://doi.org/10.5281/zenodo.25245604) and [collisions](https://doi.org/10.5281/zenodo.25303251) define the response curve, observable products and original integer grid. This is a synthetic mathematical model.
- [SpectraMind Q](https://doi.org/10.5281/zenodo.25304887) supplies the two unchanged CC BY 4.0 CSV inputs, by Shafaet Brady Hussain. [Upstream files](https://github.com/ResearchForumOnline/research/tree/a39e9eabdfb2b7f8d9c96edde8985d3db0dde3d3/artifacts/spectramind-q-recursive-labels-1.0/results) and [original checksums](https://github.com/ResearchForumOnline/research/blob/a39e9eabdfb2b7f8d9c96edde8985d3db0dde3d3/artifacts/spectramind-q-recursive-labels-1.0/SHA256SUMS). The comparison reproduces choices and uses published loss summaries. It does not rerun fine-tuning.
- [Offline Circuit Research Protocol](https://github.com/ResearchForumOnline/research/tree/a39e9eabdfb2b7f8d9c96edde8985d3db0dde3d3/artifacts/offline-circuit-protocol-1.0) motivates bit-order and independent reference checks. The controller and programs in this release are new implementations.

## Simulations and sensitivity checks

The Qiskit test uses a [historical fake backend](https://quantum.cloud.ibm.com/docs/en/api/qiskit-ibm-runtime/fake-provider-fake-manila-v2) with [Aer noise models](https://qiskit.github.io/qiskit-aer/tutorials/2_device_noise_simulation). Installed provider data identify the archived calibration on 27 May 2024. The test makes no calls to real hardware. It uses all eight directed connected pairs, 8,192 shots each per design and no postselection. Pair order is control and target in the logical layout. The simulator draws counts. It cannot establish present-day QPU behavior.

The classical process laws, phase settings, random states, graphs and timing perturbations are defined by the scripts. The measurement table contains 500 simulated matrices with multiple observations on each. It is not a survey of real devices. Each paired bootstrap resamples the 500 matrices. The bounds and optimization statements in the papers are conditional on their specified assumptions.

## Reading the compact summaries

- wrap_summary arrays give number of cases, counts of strict improvement over pooling and Cauchy, point intervals, then the mean widths for pooled, stratified Cauchy and sharp.
- gaussian_summary arrays give number of cases, two strict improvement counts, median width ratios for four-moment Taylor and Chebyshev, largest computed reference width, strict improvement count against five-moment Taylor and its median ratio. A zero reference width can reflect rounding at working precision.
- quantum_summary information arrays give rank, intact trace, worst loss of one and worst loss of two. Error medians give intact and jittered, followed for eight rows by one lost and one lost with jitter. History errors compare enumeration, direct phase, Fourier average, joint marker and normalization in that order.
- clock.csv lists normalized counts, exact dimension and cyclic requirement. Blank fields indicate inapplicable or unevaluated comparisons. Composite periods in period.csv are numerical unless resolved in the paper. The short three-mode search is a diagnostic, not a global optimizer.
- For design.csv, impossible counts original rows that belong to cells no finite shift can resolve. When positive, no finite total policy is reported. The last column counts lost worst-case guarantees if the assumed ratio error doubles.
- The suite evaluates numerical tolerances with assertions. The paper proofs and independent implementation checks serve different purposes. Questions of originality, device implementation and measurable deployment gains remain open.
