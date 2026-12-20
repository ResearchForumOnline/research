# Quantum Seal V

**Six symbols, four bits and 2.4 million shots**  
Shafaet Brady Hussain · TalkToAI · 20 December 2026  
AI-assisted working paper 1.0 · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544). Open, non-commercial research. No peer review or independent laboratory replication.

Start with **Quantum-Seal-V.pdf** or open **Boundary-Lab.html** in a browser. The interactive lab runs offline. **What-ran-where.md** explains which work used the language model, the local computer and the quantum processor. For the standalone lossless encoder and reader, see **ARCHIVE.md**.

[Read the paper](Quantum-Seal-V.pdf) · [Try the interactive lab](https://talktoai.org/research/quantum-seal-v/Boundary-Lab.html) · [Download replay ZIP](Quantum-Seal-V-replay.zip) · [TalkToAI](https://talktoai.org/research/quantum-seal-v/) · [Zenodo · 10.5281/zenodo.25464668](https://doi.org/10.5281/zenodo.25464668) · [Academia.edu](https://www.academia.edu/184465787/Quantum_Seal_V_Six_symbols_four_bits_and_2_4_million_shots)

[Compression protocol](ARCHIVE.md) · [Standalone Python tool](seal_archive.py) · [Vocabulary](vocabulary.csv) · [Size comparison](deflate.csv) · [Block results](routes/blocks.csv) · [Route comparisons](routes/contrasts.csv) · [Mathematical supplement](BOUND.md)

**To reproduce the results**, extract the full ZIP. This GitHub folder includes the standalone codec and a selection of files for quick inspection. The instructions below use the full archive.

## Practical value

**Zero Boundary Algebra (ZBA)** uses six labels arranged as three mirror pairs. Two labels give 36 possible ordered pairs. Keeping 32 gives a five-bit payload. For example, 00001 selects (−0, 0) and V14 stores 01110001011001. This balanced 14-bit word catches every pattern of up to five changed bits in strict mode. IV16 needed 16 bits and guaranteed detection through three. The saving is 12.5% when packed and zero when every word occupies its own two-byte slot.

Four V14 words fit in seven bytes. A change confined to any 36 consecutive stored positions is detectable when the bits are reordered and interleaved. That reaches the counting limit for a self-contained 56-bit frame carrying 20 data bits. A conventional punctured Reed–Muller code matches the burst guarantee. The contribution is the mapping, bit order and tested implementation. The six names alone do not add protection.

**DEFLATE** works best here when repeated readings from the same qubit are grouped before compression and the protected words are added last. For the full nine-bit stream, the level-9 archive saved 580,804 bytes against ordinary DEFLATE with the same V14 framing, including headers. The result was 9.05% smaller than even the packed, unprotected source. Ordinary DEFLATE without V14 occupied just 1,058,488 bytes. The extra space buys error detection. No compression gain appeared on the pseudorandom control.

**The quantum comparison is a separate result.** The processor supplied measurement outcomes for a four-bit communication task. Neither the storage format nor DEFLATE entered that message. The best observed route exceeded the historical score, while the simultaneous comparison remained uncertain. This study provides no evidence that the compression changes encryption strength.

## Findings

- **Routing.** Q4 as Alice and Q1 as Bob (B) reached 83.235971% under the four-bit uniform-input formula. This exceeded the 83.200944% historical baseline in all six blocks. The original Q1 to Q4 placement (A) scored 83.210961% this time. B beat A in four blocks. The mean difference of +0.02501 percentage points has a 97.5% paired interval of −0.00505 to +0.05507 points. It misses the predefined improvement rule. No history-only placement rule beat staying on B.
- **Observed counts.** The split decoder on B returned 1,997,586 correct guesses out of 2,400,000 (83.23275%) and 259,555 completely correct groups out of 600,000. The original IV decoder on B completed 257,022 groups. Redistributing errors increased complete groups by 2,533 while preserving the same uniform mean. The III tie rule did better on all-four success, at the cost of a lower mean. The optimal four-bit classical mean is 82.8125% under these restrictions.
- **Timing and controls.** All 96 jobs succeeded on Tuna-9 with 25,000 raw shots each, 24 jobs per arm. No job failed or needed replacement. Job execution times total 1,212.97 seconds over 86.18 minutes from the first provider job queue timestamp to the last completion. The longest gap was 30.52 minutes between completed jobs in block 2. The polls recorded two calibration periods. D, the Q1 to Q0 alternative, showed both marginal warnings. The no-CZ control stayed below the classical benchmark in every block. There was no postselection.
- **Storage.** V14 uses 12.5% less packed space than IV16 while preserving five input bits per word. It catches all one-to-five substitutions in strict mode, or corrects through two in a different mode. Reordering bits and interleaving four words detects every burst spanning at most 36 stored positions in 56. Punctured Reed–Muller matches this. Names alone add no redundancy.
- **Compression.** On all 2.4 million fresh readouts, level-9 DEFLATE with bit-plane selection, V14, padding and headers used 2,455,740 bytes for the nine-bit stream, down from 7,562,352 with the same protection and no compression. The original nine-bit data occupied 2,700,000 bytes. The selected pair stream went from 1,680,560 protected bytes to 1,422,120, still above its unprotected 600,000 bytes. Pseudorandom bytes showed no gain. The hardware experiments have different mixtures of circuits, controls and largely idle qubits. Do not interpret compressibility as a security measure.
- **Dual keys.** Two ordinary software keys recovered all 512 disposable test records. Both settings were available at one provider. This experiment establishes no quantum necessity for encryption, private randomness, proof of isolation, or advantage over an unrestricted computer. No prompt, key or user file was sent to the processor.

## Replay from the extracted archive

Use normal Python with assertions enabled, NumPy, SciPy, cryptography, Qiskit and Node.js. The test system used Python 3.12.14, Windows, Node.js 24.24.0 and zlib 1.3.2. The version list is in requirements.txt. The standard library alone runs seal_archive.py. The main replay makes a temporary copy, verifies the archive manifest, performs the computation there and checks it against this copy. No web connection, cloud account, login or submission is required after installing the dependencies.

```text
python -m pip install -r requirements.txt
python replay.py
```

Two optional switches extend the offline checks. The first repeats 4,800 and 1,800 seeded searches, checking their best objective values. The second uses the original [Quantum Seal IV release](https://doi.org/10.5281/zenodo.25460844), verifies its archive hash, rechecks its 48 hardware jobs, reconstructs its bytes and measures its compression. The old raw records remain in the previous archive. The new 96 raw records are all present here.

```text
python replay.py --full --iv PATH_TO_QUANTUM_SEAL_IV_REPLAY_ZIP
```

Run from the extracted Quantum-Seal-V directory. Keep working files in a separate copy. If your zlib version differs, DEFLATE sizes can differ. The reader still checks every supplied example and a fresh round trip. The performance table describes local measurements and is separate from the exact checks. Use cost.py to remeasure it in a working copy.

The optional PDF renderer uses ReportLab 4.4.9 and Windows Georgia, Calibri and Consolas fonts. The optional logic rebuild uses yowasp-yosys 0.72.0.0.post1310. The supplied circuit netlists can be evaluated without rebuilding. The study shipped the original submission and audit scripts to document provenance. **Do not use routes/run.py, submit.py, prepare.py, audit.py or readback.py for offline replay.** Some of those scripts can contact a provider or enqueue new jobs. They are not invoked by replay.py. The hardware run used the official Quantum Inspire SDK 4.2.0.

## Reading the evidence

| Files | Contents |
|---|---|
| DECISION.md, simulation.json, simulated-studies.csv | Initial angle study and its failed power criterion. No fitted angle was submitted. |
| BOUND.md, converse.py, bound*.json | Restricted mathematical argument, finite enumeration and exclusions. |
| bloch-search.csv, schmidt-search.csv | Wider numerical searches with no universal optimality guarantee. |
| vocabulary.csv, storage.csv, wiring.csv, correct.csv, channel.csv | All 32 pairs, storage demands, error modes and burst measurements. Word-index labels are unchanged between designs. |
| logic.csv, projected.csv, *.v, *.map.json | Two logic implementations, mapped table counts and exhaustive input checks. |
| archive-packing.csv, deflate-iv.csv | Historical IV evidence. The scripts that prepare these do not submit new measurements. |
| deflate.csv, deflate-blocks.csv, examples, timing-local.csv | Lossless storage, per-block decisions, six compressed examples and one-host wall times. |
| dual-key.csv, witness.csv, receipts.json | Functional tests with expendable local keys, simulated approvals and conditional isolation calculations. |
| routes/PROTOCOL.md, freeze.json, contexts.json, circuits | Separate placement study after the author asked for a useful new hardware experiment. Local design commitment, no external preregistration. |
| routes/data, hardware.json, online.json | Raw measurements, provider job identifiers and source and result readback checks. Archive files allow consistency checks. They are not independent third-party signatures. |
| routes/roster.bin | Blocks 0–5 then settings 0–3. Each challenge is two bytes. Byte one gives eight source bits, least significant first. Byte two gives the four selectors followed by two rotation bits and two zeros. Each of the 24 lists of 25,000 entries is shared by the four arms. |
| routes/cells.csv, blocks.csv, methods.csv, contrasts.csv | Job, block, aggregate and matched comparisons. Rates are fractions. Multiply differences by 100 for percentage points. Paper block 1 corresponds to CSV block 0. |
| routes/status.csv, timing.csv, timing.json, omit.csv, by-setting.csv | Separate local observations and provider timestamps, omitted-block sensitivity and settings. Local and provider clocks differ slightly. Gaps do not show which other jobs ran or the cause of any change. |
| routes/PLACEMENT.md, extra-design.json, placement.csv | Extra retrospective analysis specified after 12 returns and before examining scores. Block order permitted replay of previous outcomes. The actual jobs had been created in advance. This is not a live scheduler. |
| routes/packed.csv | Ordinary and interleaved reconstruction of both selected bits in each of the 96 new jobs. All eleven layouts had zero mismatches. |

The software strategies reuse physical shots. There were 2,400,000 new measurements in total, with 600,000 in each physical arm. There were 9,600,000 binary guesses per decoder across all arms. The records are separate from IV. A codeword, a detector outcome and a generated answer are different units.

## Credit and scope

Shafaet Brady Hussain supplied the six symbols and research questions. OpenAI Codex helped with mathematical analysis, implementations, hardware submission, validation, visualization and drafting. The author described the session setting during drafting and verification as “Daybreak Sol 6”. The underlying model identity was not independently verified. See LICENSE.md for the licences for the original work. Provider and third-party terms remain in force.

QuTech (2025), [Quantum Inspire Home](https://www.quantum-inspire.com/). Hardware outputs are for non-commercial science under the [Quantum Inspire conditions](https://www.quantum-inspire.com/terms-and-conditions/). Third-party terms and pre-existing rights remain in force. The provider has not endorsed any conclusion.
