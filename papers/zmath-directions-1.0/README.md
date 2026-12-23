# Six labels suffice for exact direction scores from V14 differences

**Shafaet Brady Hussain** · Independent researcher, Nottingham, United Kingdom · [ORCID](https://orcid.org/0009-0003-3420-7544)

[Preprint v1.0](ZMath-Directions.pdf) · [Zenodo DOI](https://doi.org/10.5281/zenodo.25567741) · [Academia.edu](https://www.academia.edu/184746683/Six_labels_suffice_for_exact_direction_scores_from_V14_differences) · [Complete replay package](ZMath-Directions-replay.zip) · [BibTeX](cite.bib) · [Checksums](SHA256SUMS.txt)

23 December 2026. This is a preprint awaiting independent peer review.

**Follow-up on 23 December.** Two additional Tuna-9 jobs repeated the same circuits after a reported Q7 drive calibration problem. Q7 returned 93.181% ones against a 100% target and 48.882% against 50%. The original analysis remains unchanged. [Read the follow-up](Q7-follow-up.txt) · [All qubit comparisons](comparison.csv) · [Repeat data and verifier](ZMath-Q7-follow-up.zip)

## What can a changed-bit pattern tell us?

The receiver knows which positions changed between two V14 words. It wants the signed direction score. With uniformly weighted ordered inputs, the best rule based on the pattern alone recovers 728 scores out of 1,024. If the sender sees only the first word, six possible messages suffice for exact recovery. A clique of six conflicting inputs proves that fewer cannot work. All 15 possible opposite-pair assignments are checked.

## Check the proof locally

Run the Python command from this directory in a checkout, with assertions enabled. The second command uses [the ZMath directions revision](https://github.com/ResearchForumOnline/ZMath-Code/tree/a725c601b1e9c257bca82c6b6dd556a70a18fdab) or a compatible build.

~~~text
python check.py
zmath run certificate.zm
~~~

For the full study, extract the ZIP and start with START-HERE.txt. The checks run offline. The QPU results use 37 Quantum Inspire Tuna-9 jobs, including an ordering control. The primary analysis retains Q7 and yields 992 of 1,024 derived scores within half a unit. An exploratory median yields 1,024. Those scores reuse 36 measured comparisons.

The separate CPU experiment used 800 configurations and one trillion simulated transmissions. A second implementation audited 1.25 billion repeated draws. The file tests report both the savings and the cost of restoring data. The physical device supplied measurements for noncommercial research. It did not run the classical compression or timing tests.

## Reuse and disclosures

The manuscript and original study data use [CC BY-NC 4.0](REUSE.md). Existing software and third-party licenses remain in force. The author created ZMath Code and has an interest in the related Store app. Free research access came from [Quantum Inspire](https://www.quantum-inspire.com/). OpenAI Codex assisted with software, experiments, proofs, analysis and drafting. See the paper for the full disclosures and limitations.
