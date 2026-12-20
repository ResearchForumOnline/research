# Quantum Seal III | Four requests, four bits

Shafaet Brady Hussain · Independent researcher · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · Working paper 1.0 · 20 December 2026

[Paper](Quantum-Seal-III.pdf) · [Compare strategies](https://talktoai.org/research/quantum-seal-iii/Four-requests.html) · [Download replay ZIP](Quantum-Seal-III-replay.zip) · [TalkToAI](https://talktoai.org/research/quantum-seal-iii/) · [Zenodo · 10.5281/zenodo.25457796](https://doi.org/10.5281/zenodo.25457796) · [Academia.edu](https://www.academia.edu/184458744/Quantum_Seal_III_Four_requests_four_bits)

With four message bits for four requests, a shared pair helped most when it served just one request. The hybrid scored 83.041% against the 82.8125% classical limit for uniform inputs.

**To reproduce the results**, extract the full ZIP. The instructions and filenames below refer to its contents. This GitHub folder contains a selection of the tables for quick inspection.

## Practical value

One shared pair and a three-request classical table scored 83.041% under uniform inputs. The exact classical limit is 82.8125% with four bits and four independent requests. The fixed-list replay gave 10,768 additional correct answers over 4.8 million requests. Four separate pairs scored 82.164%. The controller knew both settings, so an independent-station demonstration remains open.

## Scope and disclosure

The author directed the research question and follow-up. OpenAI Codex assisted with study design, calculations, code, device job submission, analysis, checks and writing. This working paper has not been peer reviewed. All jobs used free Quantum Inspire hardware for open, non-commercial scientific research. No production vault or personal payloads were used. See LICENSE.md for the scope of the licences.

## Reproduce without a provider account

Extract the ZIP, keep original line endings, and start in its top-level folder with Python 3.12.14. The first command in each pair installs packages. Only installation requires network access.

    python -m pip install -r requirements.txt
    python replay.py

For a separate implementation with no packages, use Node 24.24.0.

    node verify.cjs

For the original circuit syntax checks, statevector and stress simulations too, run the longer check.

    python -m pip install -r simulation-requirements.txt
    python replay.py --full

The Python reconstruction hashes every file in SHA256SUMS. It recomputes the measurement score, the classical benchmark, the complete matched four-bit test, the separate four-pair replay and the linear mixing comparison. The full run places regenerated simulations and circuits in a temporary folder. Node reads the public binary list, re-implements both encoders and receivers on integers, recounts every measurement and compares the hashes of the transmitted messages. Neither replay authenticates an external device independently.

## Study files

- PLAN.md fixes the proposed arithmetic and the main decision before new submissions. freeze.json is the local preflight file inventory. The prior summary previous.csv is copied from the separate Quantum Seal II record, and none of those original observations contribute to the new test counts. SUPPLEMENT.md records a secondary question added after submission and before new results were returned locally. Neither is a public registration.
- model.py builds the cQASM programs and the grouped task. simulate.py performs 65,536 software cases covering four possible assisted positions, 256 input strings, 16 selector vectors and four measurement pairs. The 20,000 six-block studies for each noise scenario are conditional independent binomial simulations.
- classical.csv gives the tight mean-accuracy ceilings. Each classical response label supplies one guess for each of the 2m candidate input bits. Conditioning on other independent selectors cannot improve the expected per-bit score for a fixed label. A shared random seed only mixes deterministic strategies. Each of M responses covers at most one of the 2^(2m) input strings exactly and 1+2m within one wrong bit. Summing the number with at least one and at least two errors gives a lower bound on total errors. The supplied tables attain that bound for m from 1 to 4. For m=4 this is 240+112=352 errors over 2,048 bit positions. For m=3 this is 56+8=64 errors over 384 bit positions. This proof does not optimize the probability of recovering all four answers together.
- truth.csv gives the exhaustive conditional software scores. simulations.csv and splits.csv report results before the new hardware sample. An ideal one-pair group scores 83.84%. The older device data forecast about 83.09%. A 0.005 stress is subtracted from each previous success probability. It is a scenario assumption.
- contexts.json and manifest.json pin 24 synthetic challenge lists to the 48 .cq files. Key p denotes the Bell preparation and c the control with no CZ. The middle digit denotes a zero-based block. The last digit is submission position within a block and arm. Always look up the physical setting in the manifest. Each arm has four jobs per block, 50,000 shots per job, and Q2 as a readout-order marker. The same cell's list is used for both arms. The compiled device was centrally programmed, with no actual independent stations. The circuit runs the two active measurements only. The other three requests and all message passing happen in offline software.
- roster.bin contains 24 contiguous lists in block order 0 through 5, then cell order 00, 01, 10, 11. Each list contains 50,000 two-byte records. In byte one, bits 2j and 2j+1 are the first and second source bits of request j, counting from bit zero. In byte two, the low four bits are the four requested indices and the next two bits specify the assisted position. All remaining bits are zero. The 1,024 conditional cases appear 48 or 49 times per cell. The position is balanced exactly. Public deterministic lists instantiate the ideal input law with small finite imbalances. None of this routing is chosen from the returned measurements.
- The four-bit message contains a three-bit label for the six ordinary source bits in cyclic order after the assisted position. The low message bit is the first assisted source bit XOR the Q1 outcome. The sender does not receive the selector vector. The decoder looks up three answers and XORs the last message bit with Q4 for its remaining answer. For ties we take the first closest entry. The full classical control uses the original 16-entry table. A second baseline transmits the first assisted bit directly in place of the pair protocol.
- data includes the 48 raw provider results, 48 submission records and provenance.json. Program contents, batch membership, unique IDs and backend type were compared with the provider. All returned histograms were checked against raw strings, with Q0 at the right. online.json records a second authenticated read of the provider results. It is a local audit log, with no claim of remote attestation. No credentials are included. polls.csv, calibration.csv and windows.csv show the sampled status and job windows. Client and provider clocks are distinct. Times of status observations are approximate. The last column of windows.csv is the score on the active request.
- cells.csv, blocks.csv, study.json and resources.csv summarize all shots. The main score integrates the three classical answers exactly and uses the measured rate on the fourth. The literal score uses the actual finite rosters, one measured answer per group. The matched difference compares on those same inputs. These are two views of one experiment, not separate replications. Position and role columns show overall accuracy at each position and accuracy when that position is assisted. Arm labels in tabular files start at zero, while the note displays blocks 1 to 6.
- four.py repacks the existing 1.2 million paired records into 300,000 distinct groups of four for a secondary comparison. It applies no selection and uses each observation once in that replay. This is a software grouping across jobs. It is not a simultaneous eight-qubit experiment. parallel.csv and parallel.json give the counts. All-correct rates depend on the particular response table and have a different objective from mean accuracy.
- mixing.json treats four independently noisy pairs as a model, with a uniform error rate fitted to the selected scenario. Each binary transform is applied identically to the two length-four source vectors. Rows of the inverse matrix tell the receiver which returned bits to combine. For a specific desired answer, using any wrong source index in that row makes the result fair on uniform inputs. With all indices correct the success rate is (1+(2p-1)^d)/2 for row weight d. The code tests all 16 query patterns for each desired selector vector and all 20,160 invertible maps. This covers one family of linear transforms and inverse decoders. Other joint protocols are outside the comparison.
- run.py, submit.py, readback.py and audit.py are historical provider scripts using Quantum Inspire SDK 4.2.0. They are not replay steps. Do not submit jobs from the archive. The status and primary files are included for inspection.
- AI assistance covered design, mathematical derivation, code, device job operation, analysis, checking and writing. The authors of the established entanglement-assisted random access protocol are credited below. No novelty, speed, energy efficiency, stronger encryption or general quantum advantage is claimed.

## References

Pawłowski and Żukowski (2010). Entanglement assisted random access codes. https://doi.org/10.1103/PhysRevA.81.042326 and https://arxiv.org/abs/0906.0524

QuTech (2025). Quantum Inspire Home. Retrieved from Quantum Inspire, https://www.quantum-inspire.com/ . See also https://www.quantum-inspire.com/kbase/tuna-operational-specifics/ and https://www.quantum-inspire.com/terms-and-conditions/ .
