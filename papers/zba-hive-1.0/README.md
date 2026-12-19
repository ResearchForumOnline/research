# ZBA Hive | Three local reviewers, one disagreement bit each

Shafaet Brady Hussain · Independent lab note · 19 December 2026

[Lab note](hive-note.pdf) · [Replication ZIP](hive.zip) · [Zenodo · 10.5281/zenodo.25432843](https://doi.org/10.5281/zenodo.25432843) · [Academia.edu](https://www.academia.edu/184408897/ZBA_Hive_Three_local_reviewers_one_disagreement_bit_each) · [TalkToAI](https://talktoai.org/research/zba-hive/)

On balanced inputs the GHZ circuit scored 83.14% against a 75% classical limit for isolated players. Weighting the same results by Muse Q disagreements reversed the ranking. A single classical message bit solved every eligible case.

The circuit test uses two three-qubit paths on the same QuTech Tuna-9 chip and 8,192 additional shots. The prototype replays these measurements through three local software processes. The model answers were recorded previously. No distributed quantum link or enhancement of model intelligence has been established. OpenAI Codex assisted with derivations, design, hardware execution, analysis, software, testing and writing.

Use Python 3.12. Run python verify.py, python hive.py and python network.py --simulate. Only standard libraries needed. Three child processes exchange bits over local pipes with a controller. No hosted assistant or remote network connection is needed. No message or user data is sent outside this computer. Replays contain repeated cases and cannot estimate performance on new users.

agents.json retains equality classes, row identifiers, exact flags and source commit from the author's public Muse Q study at https://doi.org/10.5281/zenodo.25402902 . To rederive it, place the ResearchForumOnline/research git checkout with the recorded revision in ../site-update/lf or change that path in extract.py. Run extract.py in a scratch folder. Each valid response is labelled by the first matching worker index after stripping whitespace. All-different or missing data returns hold. The formal target is split detection, not answer correctness.

hive_circuits.py generates cQASM and checks its ideal equivalent using Qiskit and libqasm. See the paper for interpretation. No hardware submission script is included. OpenAI Codex helped with design, implementation, testing and writing. Original code MIT, original paper and data CC BY 4.0 as in LICENSE.md. QuTech (2025) Quantum Inspire supplied the processor.

Hardware release. Extract foundations.zip from the main study and this ZIP into one scratch directory. Run python audit.py, then python network.py. The verifier uses the shared pilot and checks all 41 completed jobs. For checksums verify each archive separately before combining.

The panel and routing programs read five-arms.json, derived from the five primary arms in comparison.html in the public Muse Q archive. Remove this JSON only in a scratch copy to rederive it from a checkout at clean/ on the recorded commit. Model output content is excluded. The primary replication files are at https://doi.org/10.5281/zenodo.25432499 .

Standalone hardware replay. Run python hive_audit.py for the 8 new jobs and the shared pilot, then python network.py. Only the pilot from the primary study is duplicated here. Count it only once. For all 41 jobs use the combined method above. The main collection provides lane-counts.csv to reproduce the complete figure set.
