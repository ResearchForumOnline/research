[Read all three](Three-tests-on-Tuna-9.pdf) · [Full archive](Tuna9-three-studies.zip) · [Zenodo · 10.5281/zenodo.25434733](https://doi.org/10.5281/zenodo.25434733) · [Academia.edu](https://www.academia.edu/184410340/Three_tests_on_Tuna_9)

- [Does a changing wall still help?](z.pdf) · [TalkToAI](https://talktoai.org/research/transfer-replication/)
- [Can a measurement survive the trip?](e.pdf) · [TalkToAI](https://talktoai.org/research/quantum-record-transport/)
- [The price of a rare disagreement](h.pdf) · [TalkToAI](https://talktoai.org/research/hive-replication/)

# Three replication studies on Tuna-9

Shafaet Brady Hussain · TalkToAI Research · Independent working papers
[ORCID](https://orcid.org/0009-0003-3420-7544) · [Research library](https://talktoai.org/research/)

## What to read

- z.pdf · Does a changing wall still help? Three primary pairs and one warning pair run a ZBA control comparison.
- e.pdf · Can a measurement survive the trip? A source and authenticated-transport acceptance test.
- h.pdf · The price of a rare disagreement. Four contexts on two three-qubit paths, plus a classical communication bound.

Each paper uses a different set of 16 hardware jobs. One shot returns nine bits, even when multiple circuits run concurrently. Files contain public computational data only. The only shared input to indexing is the orientation check described in PLAN.md. The plan was frozen locally, with no third-party registration. Times are UTC. The local processor.csv records sampled backend statuses, not exact calibration boundaries. See jobs.csv for individual completion timestamps. All device observations come from [QuTech (2025), Quantum Inspire](https://www.quantum-inspire.com/). They do not establish spatial separation, changes to physical laws, secret entropy, cryptographic strength or runtime speedups.

## Reproduce locally

Use Python 3.12 on a copy of the extracted archive. Paths below are relative to its root. Use normal assertion-enabled Python. Run python verify.py before regenerating outputs. Install the analysis dependencies in requirements.txt in a separate environment. Run python replay.py for all analysis stages. If Tectonic is installed, python replay.py --papers also regenerates the three manuscripts. The first TeX run may need to retrieve packages. The computation scripts do not submit jobs. PDF metadata or library version differences may change bytes. Compare numerical tables and the reported counts.

0. evidence.py reconciles job IDs and the SHA-256 of each submitted circuit with data/provenance.json. That file was assembled by a separate online read of job, batch, backend and source records. It is an audit export, not a digitally signed attestation. physical_audit.py is the optional read-only online check for the submitting account using quantuminspire 4.2.0. It is excluded from offline replay. Do not include account credentials in a research archive.
1. analyse.py verifies all receipts, 48 circuit hashes, all raw nine-bit outcomes and provider histograms, then writes jobs.csv, transfer.csv, source.csv, review.csv and metrics.json. Histograms have integer counts. The leftmost bit is Q8. Lane ordering, input signs, settings and control identity are in manifest.json. A result file belongs to a job only if the IDs and label match the submitted record.
2. signs.py derives the exploratory outer-minus-inner transfer contrasts. independent.py reads histogram keys directly into numerical arrays and checks the pooled results against the first decoder, enumerates 64 local policies under two context distributions and exports paired.csv. Its same-shot covariances are exploratory diagnostics and should not be treated as a causal effect.
3. transport.py checks the standard AESGCM interface using an independent locally generated temporary key. Neither keys nor ciphertext are archived. The index within a job runs from zero to 74,999. Only received measurement strings serve as payloads. Additional local acceptance tests do not add quantum shots. See transport.csv.
4. tables.py regenerates the charts, numbers.json, typeset tables and manuscript sources from the verified results and the three .in templates. Interpret the computed directions through the stated design limits. No automatic inference of physical causes is intended.

The submitted cQASM 3.0 files are in circuits. For optional regeneration use a clean scratch directory containing generate.py, hive_circuits.py and design.py, with dependencies in circuits-requirements.txt. Run python generate.py and compare the 48 named circuit hashes. The eight intermediate i-prefix source files are helpers only. The manifest also includes ideal amplitudes for some circuits, which can differ by a last decimal place between platforms. Never copy a regenerated manifest over the archived one.

## Attribution and context

The transfer circuit code derives from [the earlier transfer experiment](https://doi.org/10.5281/zenodo.25349630) and the three-qubit code from [the first Hive lab](https://doi.org/10.5281/zenodo.25432843), both by Shafaet Brady Hussain. The Hive weighting applies counts from the same 58 previously eligible questions. Those workloads were not collected again. [The five-paper collection](https://doi.org/10.5281/zenodo.25432499) supplies the prior mathematical context. ZBA means Zero Boundary Algebra.

Shafaet Brady Hussain provided the research direction, prior work and the request for three large-scale comparisons. OpenAI Codex assisted substantially with design, derivations, literature review, circuit implementation, execution, data checks, interpretation and writing. This release has not undergone independent peer review. See LICENSE.md for attribution and terms.
