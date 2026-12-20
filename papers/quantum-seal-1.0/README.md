[Paper](Quantum-Seal.pdf) · [Check one signed receipt](https://talktoai.org/research/quantum-seal/Inspect.html) · [Full archive](Quantum-Seal-archive.zip) · [Zenodo · 10.5281/zenodo.25439752](https://doi.org/10.5281/zenodo.25439752) · [Academia.edu](https://www.academia.edu/184439422/Quantum_Seal_Two_keys_one_receipt_and_4_8_million_measurements)

On Quantum Inspire’s Tuna-9, the pair met the 85% threshold in both settings in 14 of 14 blocks. The references passed 0 of 14. A separate local test recorded 144 distinct deliveries and returned the same signed receipt on every retry.

# Quantum Seal

## Two keys, one receipt and 4.8 million measurements

Shafaet Brady Hussain · Independent working paper · 20 December 2026 · [ORCID](https://orcid.org/0009-0003-3420-7544)

Start with **Quantum-Seal.pdf**. **Inspect.html** checks the signed example in a current browser without an upload. The browser needs local Web Crypto support for Ed25519. The first check uses one real 4,096-shot example. The source plot covers all 56 fresh jobs. The final slider illustrates a mathematical bound on subsets with known multiplicities.

### What is here

* Two physical cohorts of 2,400,000 shots each, both on QuTech's Quantum Inspire Tuna-9. The Seal cohort uses the zero reference. The Custody cohort uses the plus reference. Every new job enters the source tables. An additional 1,200,000 records come from the earlier [measurement transport experiment](https://doi.org/10.5281/zenodo.25434733).
* A classical two-worker transaction exercise using 144 intentional deliveries of 72 files. The local journal returns the earlier signed decision on retry. Simulated approvals and clocks run on a single research computer.
* A separate all-binary file format with encrypted data (.qsb), two approvals (.qsa) and a receiver receipt (.qsr). Both the Python implementation and a Node.js decoder processed the 72 measurement files and 33 synthetic lengths. The public archive includes reproducible evidence, with no secret keys.
* A proof and a small index for a roster containing two offers of each file. If the roster and acceptance counts are known, each singleton requires one extra bit to identify the accepted offer. This index does not replace a receipt.

### Reproduce without any cloud account

Extract the entire archive. In a current terminal inside the extracted directory use Python 3.12 and Node.js 24. Python 3.12.14 and Node.js 24.24.0 were used for the study. Use a virtual environment. The checksum inventory checks bytes relative to the archive. An external trust anchor is still needed for attribution.

    python verify.py
    python -m pip install -r requirements.txt
    python receipt_check.py
    python verify_capsules.py
    node check_view.cjs
    python replay.py

After installing dependencies all checks run offline. The final command repeats the experiments in a separate temporary directory. It verifies the original signed evidence and compares regenerated tables. Temporary keys change, so newly generated encrypted files and signatures will differ. To check a trusted key set, optionally pass its 64 hexadecimal characters as the only argument to verify_capsules.py. The digest covers the receiver public key followed by the three operator keys in A, B, E order. See page 10 of the paper.

**Preserve the extracted originals.** Run replay.py for a safe rerun. Running exercise.py or binary_test.py directly creates new local evidence. The binary test with --node uses a short-lived local pipe for generated test keys. Do not save the pipe contents. Use only the supplied public demonstrations. The archive does not provide a service for real messages.

Optional circuit checks use the separate circuits-requirements.txt in a fresh Python environment. Run design.py and extended.py on a working copy in that order. They re-create the cQASM manifests and check the ideal probabilities. The acquisition scripts used the Quantum Inspire SDK 4.2.0. No submission is needed for replication. The account-side audit scripts require the original submitting account. Offline evidence includes the resulting metadata. No access credentials are part of the archive.

Optional typesetting uses paper-requirements.txt and Tectonic with its TeX packages available. Run python replay.py --paper to rebuild the figures and PDF in a temporary directory. Publication timestamps in generated PDFs may differ. The generated TeX should agree exactly.

### Where to look

| Files | Purpose |
| --- | --- |
| PLAN.md, EXTENSION.md, SUPPLEMENT.md | Original local plan, revised shot allocation, exploratory software extension |
| manifest.json, circuits/, data/ | First 16 Seal jobs and their submitted programs |
| extension/ | 40 more fresh jobs in two interleaved cohorts |
| earlier/ | 16 previously published replay jobs |
| jobs.csv, quality.csv, blocks.csv, strata.csv, pooled.csv | Source timestamps, fingerprints, orientation and agreement |
| source.py, findings.py, thresholds.csv | Recalculation from public records, second bit-order check, floor sensitivity |
| GAP.md, backend-status.csv, gap.py, gap.csv | Exploratory stability check across the status interval |
| policy.py, exercise.py, receipt_check.py | Two workers, approvals, frame transport and single database decision |
| delivery.csv, delivery-summary.csv, receipts.json | Delivery outcomes and public signed evidence |
| authority.py, controllers.csv, controller-summary.csv | Exhaustive recovery sets under five policies |
| ambiguity.csv, incidence.py, selector.csv | Content counts, possible subsets and the conditional index |
| binary_seal.py, binary_roles.py, binary_test.py, check_binary.cjs | QSB1 file, QSA1 policy, QSR1 receipt and second decoder |
| capsules/, verify_capsules.py | All 72 signed examples and an independent, key-free public check |
| findings.json, binary.csv, binary-summary.json | Sizes, outcomes and public key fingerprint |
| inspector.py, inspector.in, check_view.cjs | Self-contained companion and JavaScript checks |

### Scope and provenance

The QPU produced observations. Public observations serve as data and source context. The examples use standard classical library routines with locally generated test keys. The application signatures establish consistency against the supplied public keys. They do not certify the provider, the identity of a human, organizational separation, secrecy from this computer, or cryptographic strength. One acceptance in a local database does not assert one external delivery. The research format is separate from earlier ZMath products.

QuTech (2025). [Quantum Inspire Home](https://www.quantum-inspire.com/). This is open, non-commercial scientific work. Third-party services retain their terms. See LICENSE.md for the terms on original material.

The author initiated the research and supplied the previous work, scale request and binary receipt objective. OpenAI Codex assisted substantively with experimental design, implementation, submission, verification, figures, analysis and writing. Provider observations, modeled policy cases and synthetic strings are identified separately. This working paper has not been peer reviewed.
