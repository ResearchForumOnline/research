# Quantum Seal IV

Shafaet Brady Hussain · 20 December 2026 · AI-assisted working paper 1.0 · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544). This archive concerns open, non-commercial science. It is separate from any business work. Use the physical results only in accordance with the [Quantum Inspire conditions](https://www.quantum-inspire.com/terms-and-conditions/). Hardware credit to QuTech (2025), [Quantum Inspire Home](https://www.quantum-inspire.com/). No endorsement is implied.

[Paper](Quantum-Seal-IV.pdf) · [Explore the results](https://talktoai.org/research/quantum-seal-iv/Four-bits.html) · [Download replay ZIP](Quantum-Seal-IV-replay.zip) · [TalkToAI](https://talktoai.org/research/quantum-seal-iv/) · [Zenodo · 10.5281/zenodo.25460844](https://doi.org/10.5281/zenodo.25460844) · [Academia.edu](https://www.academia.edu/184462624/Quantum_Seal_IV_When_should_you_use_a_shared_pair)

One of four message bits tells the receiver when to use a shared pair. The protocol scored 83.2009% against a classical limit of 82.8125% on uniform inputs. A separate Zero Boundary Algebra (ZBA) format detects up to three bit changes per 16-bit word.

[ZBA vocabulary](lab/vocabulary.csv) · [Word tests](lab/frame-tests.csv) · [Measurement blocks](blocks.csv) · [Protocol](PLAN.md) · [Model and proof](PROOF.md)

**To reproduce the results**, extract the full ZIP. The instructions and filenames below refer to its contents. This GitHub folder contains a selection of the tables for quick inspection.

## Practical value

A sender has eight bits and can send only four. The receiver wants one answer from each of four pairs. A single routing bit inside the message lets the sender use a shared pair selectively. The other route uses a fixed prediction. Both routes always answer all four questions.

Across 2.4 million physical shots on QuTech’s Quantum Inspire Tuna-9, the integrated mean was **83.2009%**, up from III’s historical 83.0410% under the same uniform scoring rule. The measured paired rate came from 1.2 million trials. Another 1.2 million omitted the CZ gate as a control. Direct counting gave 3,993,300 correct answers out of 4,800,000, up 7,803 against the earlier decoder and 18,354 against the classical table on the same inputs. One controller knew both settings. Independent stations remain untested.

## What the new ZBA binary does

ZBA means **Zero Boundary Algebra**. Three phases each have a mirror. Entry uses −0 and −-0, the boundary uses 0 and +.0, and emergence uses +0 and ++0. Each symbol is a label. Its mirror flips every bit of its code. The original contribution here is the mapping and its use in the workflow. It draws on existing balanced binary and Reed–Muller codes.

Two symbols give 36 combinations. We use 32 to carry five bits and reserve four. For example, 00001 becomes the pair (−0, 0). The compact version sends 0011 0101 and the robust version sends 01010101 00110011. Each word has equally many zeros and ones. The robust decoder rejects every pattern of up to three bit changes in a word. It uses twice the compact space, and extended Hamming reaches the same minimum distance with less storage. See pages 7–8 and the vocabulary in lab/vocabulary.csv.

The placement experiment and the byte format answer different questions. Moving two error positions apart gave 4,570 more perfect groups in an exploratory replay, with the same theoretical mean. Improving III’s tie-breaking produced more perfect groups still. The longer packet format never entered the four-bit communication benchmark.

A separate local test recovered all 640 disposable Muse Q records across five modes. An exact copy of a bound record worked offline. Two conventional secret roots and standard encryption remained essential to the prototype. The trials establish no extra secrecy, physical quantum necessity or speed advantage.

## Start here

Read the PDF first, then open Four-bits.html locally for the trade between mean accuracy and complete groups. Moving the slider changes only the uniform model. All actual observations are fixed. This is a communication experiment and a separate functional test of file wrapping. There is no measured improvement in the security of encryption, no key-distribution service and no separated-station experiment.

To check the numbers offline, extract the full archive. Use an isolated environment with Python 3.12 and Node 24. The originals used Python 3.12.14 and Node 24.24.0 on Windows. Install dependencies if needed. Then run the checks from the root with normal assertions enabled.

    python -m pip install -r replay-requirements.txt
    python replay.py
    python replay.py --full

The first command requires a package source. The replays require no cloud account, model files, API keys, hardware submissions or external network. The ordinary replay reconstructs allocation, verification, paired and control scores, tie controls, placement changes, alignment sensitivity, logic simulation, AI decisions, temporary envelopes and the interactive views. The full replay additionally repeats all eleven simulation scenarios, the finite certificates for the template bounds, the 58,320 exploratory variants and 2,400 local search starts. Trigonometric and search results may differ at roundoff scale across platforms. No files outside the extracted archive are needed. New file tests use fresh random keys and compare recovery and counts, never the raw ciphertext.

For the two independent JavaScript checks use node verify.cjs and node bound.cjs. The former reconstructs the messages, guesses and counts independently from the saved raw data and roster. The latter checks the fixed-pair part of the endpoint proof independently. It does not certify all possible quantum protocols.

## How to read the archive

| Evidence | Contents |
|---|---|
| PLAN.md and freeze.json | Local protocol, decisions and file digests fixed before hardware. The hashes offer internal consistency only. |
| model.py, history.csv, simulate.py and gate.json | Prior profiles from II and III, exact counting, statevectors, rosters and prospective threshold tests. |
| circuits/, contexts.json, manifest.json and roster.bin | Submitted cQASM, setting commitments and 24 rosters. Two bytes per challenge. The first encodes the 8-bit source and the second packs four selector bits under a two-bit rotation. Lists index block, setting, then assigned order. |
| data/ | Exactly 48 submitted job descriptions, raw measurement results and provider provenance. Numeric job and file IDs support an account-holder comparison. |
| hardware.json, online.json | Device snapshot and the digests from the second fetch of all 48 results. The readback hashes were checked against the saved provider results. The second check re-parses the first saved file after equality was verified. |
| polls.csv, windows.csv and calibration.csv | Selected local UTC status polls, provider queue and finish times. Polls are samples. A local or provider clock offset and coarseness of observation preclude identifying exact calibration boundaries. |
| score.py, measure.py, study.json, cells.csv and blocks.csv | Primary raw and integrated outcomes. Tags p0 through p5 are paired batches. c0 through c5 omit CZ. The last job digit is submission position. Consult the cell column for actual settings. |
| PROOF.md, packing.py, mobile.py, bound.cjs and adaptive.py | Restricted proof, counts and a separate heuristic search. A failed heuristic search is not a proof. |
| ZBA-PLAN.md, SYMBOLS.md, opposites.py, six.json and six-replay.csv | Exploratory scan and measured replays. The first paired block was visible when this part began. The selected coordinate change comes from the uniform calculation at the historical rate. |
| FAIR.md, fair.py, fair.csv | Additional rearranged classical and III tables designed for complete groups without sacrificing their own mean. These follow-up comparisons were added after three paired blocks. |
| stability.py and stability.json | Exploratory circular offsets of the assigned measurement arrays relative to each job’s fixed inputs. All 50,000 offsets are applied identically across the paired jobs. This stress test preserves each setting, histogram and length. It is not a randomisation test. The only primary offset is zero. |
| route_rtl.py, logic.json and the Verilog modules | The two communication endpoints in the public local rotation. Only four message bits travel between them. |
| map_router.py, router.json, mapped_replay.py and mapped.json | Technology mapping and lookup-table evaluation for both placements over all recorded groups. Truth tables were compiled from generic four-input LUTs and compared with the reference messages. |
| SUPPLEMENT.md, dependency.py and dependency.csv | Local record-binding tests. Q1 and Q4 form the low and high bits in each public byte. The rest are zero. No measurement is used as secret key material. |
| bridge.py and bridge.csv | Same recorded replies under all five modes. In this experiment the packet includes one mode byte, 32 salt bytes, 12 nonce bytes, 48 wrapped key bytes and the sealed payload. This is distinct from the smaller local packet in lab/. Neither format goes into the communication game. |
| lab/ | A separate local fixture set including software, signed binary formats, mapped logic and actual recorded model outputs. See its README and third-party notices. The model inputs, text and file contents never went to Quantum Inspire. The model weights and runtime are excluded. |
| future.py and future.json | Planning bound for a possible later trial under strictly stronger physical conditions. Do not treat it as a p-value for the current run. |
| paper.py and layout.py | Typesetting source. Rebuilding the optional PDF uses ReportLab 4.4.9 and locally installed Windows fonts. |

The research code includes the frozen historical provider scripts solely to verify their hashes. **Do not execute run.py, submit.py, audit.py or readback.py for replay.** The first two are live submission tools. They require separate setup and could create jobs. No account configuration is distributed. The originals used the Quantum Inspire SDK 4.2.0. The supplied hashes are not a signed attestation.

## Scope, references and responsibility

The approach builds on Hussain’s [Zero Boundary Algebra 1.1](https://doi.org/10.5281/zenodo.21987913), [Quantum Seal II](https://doi.org/10.5281/zenodo.25457792) and [Quantum Seal III](https://doi.org/10.5281/zenodo.25457796) and the literature on [entanglement-assisted random access codes](https://doi.org/10.1103/PhysRevA.81.042326). Hardware details come from [Tuna operational specifics](https://www.quantum-inspire.com/kbase/tuna-operational-specifics/). Neither a single controller nor conditional replays establish the station independence of a [separated Bell experiment](https://www.nist.gov/publications/significant-loophole-free-test-bells-theorem-entangled-photons). For finite tests with memory see [Elkouss and Wehner](https://arxiv.org/abs/1510.07233).

The file experiments use [RFC 5869](https://www.rfc-editor.org/rfc/rfc5869), [AES Key Wrap](https://csrc.nist.gov/pubs/sp/800/38/f/final) and [GCM](https://csrc.nist.gov/pubs/sp/800/38/d/final) through established libraries. They test functional recovery of dummy records. Only one host models custody. No independent key stores, legal authorisations, origin attestation, certified randomness, extra secrecy, production review or proposed replacement cipher are part of this package.

Shafaet Brady Hussain supplied the research questions, six signed-zero labels, earlier work and fine-tuned models. OpenAI Codex assisted with design, derivations, programming, hardware submissions, analysis, figures, verification and writing. This is a working paper without peer review. See LICENSE.md for the terms for original contributions. The provider and other third-party terms remain in force.
