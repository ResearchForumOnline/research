# Quantum Seal II | When does a shared pair help?

Shafaet Brady Hussain · Independent researcher · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · Working paper 1.0 · 20 December 2026

[Paper](Quantum-Seal-II.pdf) · [Compare the rules](https://talktoai.org/research/quantum-seal-ii/Quantum-Seal-II-explorer.html) · [Download replay ZIP](Quantum-Seal-II-replay.zip) · [TalkToAI](https://talktoai.org/research/quantum-seal-ii/) · [Zenodo · 10.5281/zenodo.25457792](https://doi.org/10.5281/zenodo.25457792) · [Academia.edu](https://www.academia.edu/184458742/Quantum_Seal_II_When_does_a_shared_pair_help)

A two-approval service released three test files with fresh measurements and held all three new requests that reused old results. The shared pair also improved one-at-a-time retrieval.

**To reproduce the results**, extract the full ZIP. The instructions and filenames below refer to its contents. This GitHub folder contains a selection of the tables for quick inspection.

## Practical value

A two-approval service released three previously sealed test files with fresh provider results. It held all three later requests that reused old results. This tests a freshness rule enforced by the service. The ordinary two-key branch could also open those files. Stronger encryption was not established.

## Scope and disclosure

The author directed the research question and follow-up. OpenAI Codex assisted with study design, calculations, code, device job submission, analysis, checks and writing. This working paper has not been peer reviewed. All jobs used free Quantum Inspire hardware for open, non-commercial scientific research. No production vault or personal payloads were used. See LICENSE.md for the scope of the licences.

## Start here

Read Quantum-Seal-II.pdf and open Quantum-Seal-II-explorer.html locally. All explorer calculations use embedded aggregates. Read PLAN.md for the locally fixed criteria, PILOT.md for the timing supplement and NEXT.md for a prospective two-station experiment. The pilot began while collection was underway but before its six provider batches were submitted. These files were not deposited as an external registration.

The original Quantum Seal is at https://doi.org/10.5281/zenodo.25439752. The prior.csv axis summary came from the earlier study. All new hardware shots are independent jobs with their own identifiers. The score is an answer frequency in a communication game. The grouped observations on one chip cannot certify an isolated communication channel, quantum origin, randomness suitable for keys, stronger encryption or a net commercial benefit.

## Offline replay

Use Python 3.12.14 in a fresh environment. Extract the archive without editing its line endings. From this directory, install the minimal dependencies and replay the records.

    python -m pip install -r requirements.txt
    python replay.py

For a second public check, Node.js 24.24.0 requires no installed packages.

    node verify.cjs

For the complete simulation and replay, use the additional local packages.

    python -m pip install -r simulation-requirements.txt
    python replay.py --full

Only package installation needs internet access. The Python replay checks file hashes, regenerates every score from the raw observations and histograms, checks the two signed grants and receipt for each package, validates the timing traces, and repeats the main file experiments under newly sampled temporary secrets. It does not recover a historical secret. The full replay regenerates simulations in a temporary directory and leaves the supplied record alone. Node independently unpacks the provider bit strings, compares counts, recomputes stream digests and checks Ed25519 signatures. A successful signature check verifies consistency with the enclosed public keys. It is not external certification of the signer, the chip or the local clock.

## Reading the record

- study.json, blocks.csv and cells.csv hold pooled, block and job results. Pooling is by shot count. Each arm has six blocks of four 50,000-shot jobs. Labels beginning p denote paired jobs and c denote control jobs. The next digit is a zero-based block, and the final digit is a position in the rotated schedule. Always use manifest.json for the actual setting. The note and explorer display blocks 1 through 6.
- polls.csv, calibration.csv and windows.csv describe timing. At intervals the client sampled the backend status. Adjacent observations of the calibrating state are grouped. These are observed local clock times, with unknown exact start and end boundaries. The windows file compares provider queue and finish times with these observations, leaving a one-minute margin for possible clock differences. This exploratory annotation cannot attribute a score change to a calibration. It does not select or remove any data.
- circuits/ contains the exact 48 cQASM programs, each tagged with a context commitment. session.json contains only a public 16-byte experiment nonce. contexts.json binds the challenge roster, synthetic payload, block, nonce and plan. freeze.json lists preflight file checksums. There is no externally trusted time stamp on the local freeze.
- data/ contains the 48 submission records, 48 returned provider job/result pairs, and a source audit in provenance.json. Job results include every nine-character raw shot and its histogram. The rightmost digit is Q0. The source audit is a local copy of API observations. online.json holds a second readback comparison of the provider results. Neither is a provider-signed attestation. Local submission and provider times come from different clocks. The program text commits context, and does not contain presealed ciphertext or key material.
- model.py and simulate.py implement the plan. simulation.csv has conditional binomial simulations. The balanced roster repeats 25,000 values of each u per setting. The ideal circuit uses Q1 and Q4, and X on Q2 marks the readout order. A simulated isotropic visibility V interpolates between an ideal state and white noise, so mean success is 1/2 + V/(2 sqrt(2)). 85% is a sensitivity scenario. The prior-axis proxy approximates performance using the earlier two measured correlations and ignoring cross terms. Neither model is a calibration certificate. The symmetric 75% model is a particular noisy comparator. The exact upper bound is instead obtained from all 256 deterministic policies.
- budget.py checks one-request, grouped-request and centralized alternatives. Its four-request table achieves 82.8125% with a four-bit aggregate message. The optimized two-request table searches all 1,820 four-word sets. For a fixed message, each question can always be answered by a best fixed bit because other queries are independent of the inputs. Fewer distinct answers can be padded with unused entries. This justifies searching distinct response sets. The four-request table is an example, with no optimality claim. resources.csv contains central software and direct classical counts on the same roster. requests.csv reweights the observed paired rates and re-optimizes the single-request classical strategy. All of these use different assumptions as described in the note. No communication actually went between independent laboratories.
- measure.py, seal.py, custody.py and release.py contain offline evidence and custody checks. receipts.json holds public main packages and signatures. ordinary.json contains public test inputs only. The packed input to each wrapping-key derivation is 25,000 bytes in setting order 00, 01, 10, 11, most significant bit first within each byte. AES key wrapping is ordered A then B. The standard control uses the same file and two-role checks without the quantum source rule. The standard control does not need a performance score to open.
- preseal.json and deliveries.json capture the supplementary timing test. Each request is signed before the corresponding jobs and checked against a second, later signed request for the same ciphertext. The ordinary comparison uses an isolated copy of the initial service state in memory. Both branches operate under the same two synthetic roles. The pilot checks its local result log after readback. The service could always open its initial envelope with its two roots. There is no protected service boundary, durable counter or authenticated clock. Grant enforcement in the pilot happens within a trusted local process. Later offline replay verifies signatures and chronology and repeats eligibility checks. It cannot reproduce a past live event. Test keys were never serialized.
- prospective.csv and prospective.py cover a proposed future two-station test. Its tail probabilities cannot be assigned to these chip measurements. The lost-response budget is conditional on the hypothetical success rate specified in NEXT.md.
- run.py, submit.py, audit.py, readback.py and pilot.py are historical implementation records. They are not replay steps. No SDK is needed for offline verification. The recorded SDK version was Quantum Inspire 4.2.0. Only the submitting account can recheck the remote job records. Do not start hardware jobs in this archive.

## References

QuTech (2025). Quantum Inspire Home. Retrieved from Quantum Inspire, https://www.quantum-inspire.com/ . Operating details are at https://www.quantum-inspire.com/kbase/tuna-operational-specifics/ and terms at https://www.quantum-inspire.com/terms-and-conditions/ .

Pawłowski and Żukowski (2010). Entanglement assisted random access codes. https://arxiv.org/abs/0906.0524 . The shared-pair strategy is established. This work examines a particular lab workflow, hardware implementation and set of controls. For isolation conditions see https://www.nist.gov/publications/strong-loophole-free-test-local-realism .

The software uses established primitives described at https://www.rfc-editor.org/rfc/rfc5869.html , https://csrc.nist.gov/pubs/sp/800/38/f/final , https://csrc.nist.gov/pubs/sp/800/38/d/final and https://www.rfc-editor.org/rfc/rfc8032.html . It is experimental and has no production security assessment.
