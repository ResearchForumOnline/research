[Paper](Quantum-AI-Testing.pdf) · [Interactive chart](https://talktoai.org/research/quantum-ai-testing/Explore.html) · [Archive](Quantum-AI-Testing-archive.zip) · [Zenodo · 10.5281/zenodo.25435881](https://doi.org/10.5281/zenodo.25435881) · [Academia.edu](https://www.academia.edu/184417492/Quantum_AI_Testing_Can_ZBA_Hive_catch_the_lone_dissenter)

On 1,200,000 Tuna-9 shots the compact circuit scored 86.75% on the Muse Q mix. The best local XOR rule scored 94.83% overall and 82.07% when required to detect at least 70% of each kind of dissent. A central OR check solves all eligible cases.

# Quantum AI Testing | Can ZBA Hive catch the lone dissenter?

Shafaet Brady Hussain · Independent working paper · 20 December 2026 · [ORCID](https://orcid.org/0009-0003-3420-7544)

## Reading order

Open Quantum-AI-Testing.pdf for the paper and Explore.html for the interactive chart. The latter operates offline. Setting the minimum detection rate to zero restores the primary benchmark. Holding all 58 workload weights fixed, compare what happens at 50%, two thirds, 70%, 80% and 100%. The 70% floor was an illustrative design choice before submission. It does not describe a known application requirement.

- 24 Quantum Inspire Tuna-9 jobs, 6 blocks, 1,200,000 nine-bit records. The two circuit paths share each recording. Use jobs.csv for job IDs, counts and UTC times.
- Input data are the four agreement patterns of 58 eligible questions from 64 stored Q4/Q5/Q3 responses in the [Muse Q study](https://doi.org/10.5281/zenodo.25402902). There are no new language model generations. Input order is Q4, Q5, Q3. The model variant labels must be distinguished from physical qubit numbers. Answer labels do not enter the parity test.
- The comparison assumes one bit observed and one bit returned by each node, no messages, input-independent common randomness, and an XOR-only verifier. It does not bound an unrestricted computer. A central OR or one message bit is exact. No remote quantum communication, AI answer-quality gain or speedup was demonstrated.
- The larger collection [Three tests on Tuna-9](https://doi.org/10.5281/zenodo.25434733) and [ZBA Hive](https://doi.org/10.5281/zenodo.25432843) provide the earlier comparisons and motivated the present experiment.

## Reproduction

Extract the ZIP to a new directory. From that directory use Python 3.12 with assertions enabled. The working files regenerate in place, so keep the original archive.

1. Run `python verify.py` to verify the supplied files against SHA256SUMS. The hashes check integrity against this copy. They are not a signature or an independent timestamp.
2. Create a separate environment and install `python -m pip install -r requirements.txt`. Then `python replay.py` recalculates the classical policies and mixtures, verifies the job and result links, decodes raw shots and histograms separately, replays the row assignments and recomputes the downstream illustrative costs. Python does not submit jobs in this workflow. Compare with the released CSVs and metrics. Solver choices among tied policies and floating point tails may vary by platform.
3. Optional. With Tectonic available, `python replay.py --paper` also creates the vector charts and typesets the PDF. Tectonic may need internet access for packages. PDF metadata can change. With Node installed, `node check_view.cjs` checks the HTML formula against the full local table.
4. Optional circuit check. Add `python -m pip install -r circuits-requirements.txt`, then run `python design.py`. It regenerates the manifest, checks the stored cQASM programs, and verifies ideal output distributions and measurement equivalence. This is a software check of the submitted intent. It does not certify a provider's physical pulse schedule.
5. Optional input check. With [ResearchForumOnline/research](https://github.com/ResearchForumOnline/research) cloned including commit c7f25eca78f2fc6ae9bc6a3ff3854258ef78aca0, run `python inputs.py /path/to/research` and `python truth.py /path/to/research`. This reproduces the equality and exact-match tables separately from the public response records.

## Evidence map

PLAN.md, manifest.json, lock.txt and the cQASM files document the pre-submission design, locked locally without external registration. The hardware snapshot includes the Q3/Q7 warning. processor.csv lists sampled statuses, not exact maintenance boundaries. The data directory contains submission metadata, raw provider readings and the online source-check ledger. Q0 is on the right of a returned string. The probe uses physical Q5. No outcomes were discarded.

The submission code run.py and submit.py is included for inspection only. It uses an authenticated Quantum Inspire SDK 4.2.0 and creates real jobs under the explicit launch flag in a fresh study directory. Do not execute for offline reproduction. audit.py rechecks files against the provider using the submitting account. There are no credentials in the release. Independent readers can compare the stored links, hashes and data directly.

CSV columns with rates are proportions. Counts and errors are unscaled. counts.csv provides raw path wins and paired covariances. row-replay.csv uses zero-based positions and strides within each returned list, not a physical record of individual prompt submissions. scores.csv gives pooled, block and leave-one-block-out values. Check minimum recall before comparing any score at a specified floor. The hybrid is an expectation using the measured rates and one classical table.

Additional diagnostics are exploratory. marginals.csv compares the same local input in different global contexts. prompt-sensitivity.csv omits each prompt family or one prompt of a given type and keeps the measured conditional rates. exploratory-mixtures.csv fits a mixture of the observed vector and local strategies on the same data, which is optimistic. Its fitted results were not used for the fixed tests. downstream.csv uses earlier exact labels, a hypothetical perfect reviewer and a linear cost. The last row for each price is an in-sample oracle. An always-release policy still holds the six excluded prompts.

## Credit

Shafaet Brady Hussain supplied the research direction and earlier Zero Boundary Algebra work. OpenAI Codex assisted substantially with literature, derivation, study design, programming, hardware execution, verification, analysis and writing. This is an independent working paper without external peer review. The experiment is open non-commercial scientific research. Hardware reference [QuTech (2025), Quantum Inspire Home](https://www.quantum-inspire.com/). See LICENSE.md and [platform conditions](https://www.quantum-inspire.com/terms-and-conditions/).
