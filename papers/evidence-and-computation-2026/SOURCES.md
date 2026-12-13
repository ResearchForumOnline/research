# Source ledger and verification notes

**Evidence and Computation** · Shafaet Brady Hussain · 13 December 2026

References in each paper identify background literature. The studies below are new analyses or reconstructions. No claim of historical priority is made. No raw email, user record, provider telemetry, operational configuration or personal key material is part of this release.

## 01 | Classical phase features

The [31 August 2024 Agent Zero text](https://github.com/ResearchForumOnline/agentzero-the-real-q-strawberry/blob/39c30bfbca9a7237e4751f46753c6c72e0a95f59/AgentZero) supplies the historical phase and Gaussian terms. The tested feature maps and tuning protocol were constructed for this study. The CSV files come from [scikit-learn release 1.6.1](https://github.com/scikit-learn/scikit-learn/tree/1.6.1/sklearn/datasets/data). Original datasets are Fisher's Iris and the UCI Wine recognition data. The exact two CSV inputs are named and digest-checked in phase.py. The raw CSVs remain upstream. Normalise CRLF to LF and retain one final newline when checking. The script reads only the numeric data below each header. Fold identifiers start at zero. The 800 rows in data/folds.csv are 2 datasets × 10 repetitions × 5 held-out folds × 8 methods. Numeric comparisons across environments may depend on floating-point ties.

## 02–03 | Recovered mathematical models

The June 2025 Zero Lattice Maximus text contains the Gaussian dilation recurrence. Section 11.2 of a 4 November 2025 expansion contains the weighted estimate addressed by paper 02. The paper states the equation and all assumptions in full so the archived drafts are unnecessary for verification. The [earlier ZeroThink architecture](https://zenodo.org/records/18305187) motivates the five-way voting control. That paper models binary correctness and does not report a deployed model experiment.

## 04–05 | Finite transformations

These extend the [2026 phase-reset draft](https://github.com/ResearchForumOnline/research/blob/8408b42c7b0d193b75b11fbc187ec6053bca1851/papers/zba-phase-reset-0.1.md). Section 04 of checks.py reports identity, permutation-only, partial merger and synchronising counts in that order. Section 05 reports stable without guards, stable only under guards and reachable change. The simplified guards are stated in full. Neither enumeration is an audit of a deployed policy.

## 06–07 | Input choice and authority

The nine-point input rule in paper 06 comes from the public [ZMath Shield dual-key project](https://github.com/ResearchForumOnline/ZMath/tree/c0282a73df572314a1a4738511a2d8bccef65492/dual-key). Only a mathematical counting model is used. The hypothetical groups of trustees in paper 07 are defined from scratch. No correspondence, encryption software, device records or credentials are used by either calculation.

Section 06 in checks.py reports the three min-entropies in manuscript order. Section 07 returns the bundled and split probabilities for synthetic devices. Each study gives a separate short proof of optimal allocation under its assumptions.

## 08 | Measurement model

All inputs are mathematical examples. Rows in section 08 give guessing probability and conditional min-entropy for the stated overlap. The result concerns the conditioning assumptions and gives no measured rate of private randomness.

## 09 | Secondary analysis

The [six original runs and scorer](https://github.com/ResearchForumOnline/research/tree/8408b42c7b0d193b75b11fbc187ec6053bca1851/artifacts/talktoai-qwen4-paired-evaluation-1.0) are preserved in the parent research archive. For each host and release, data/paired.csv records the original rows[].passed field as 0 or 1 after matching the case ID to fresh-evaluation.json. The labels base, research and candidate mean Runtime, v1 and v2 respectively. Run the earlier audit.py in that archive to inspect original scoring. The new analysis uses no additional inference and reports a retrospective comparison. Section 09 records set membership changes by case.

## 10 | Receipt model

The four coordinates are synthetic binary labels. An independent attempt identifier is held fixed. Section 10 enumerates all ordered pairs and checks all subsets at each width. No production actions, deployments or third-party technical correspondence are reported.

## Disclosure

Shafaet Brady Hussain originated the underlying projects and requested this AI-assisted series. An AI system drafted these manuscripts and analysis programs, derived extensions and ran the calculations. No third-party endorsement, author sign-off on the generated text, independent replication or security certification is implied. Corrections can be proposed through the research repository.
