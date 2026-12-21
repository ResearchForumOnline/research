# ZMath Code | From six symbols to five file-processing tasks

Shafaet Brady Hussain · 21 December 2026 · Expanded working paper · 27 pages

[Paper](ZMath-Code-Files.pdf) · [Replay package](ZMath-Code-Files-replay.zip) · [Compare results](https://talktoai.org/research/zmath-code/files/) · [CSV](ZMath-Code-Files.csv) · [Zenodo](https://doi.org/10.5281/zenodo.25470268) · [Academia.edu](https://www.academia.edu/184475357/ZMath_Code_From_six_symbols_to_five_file_processing_tasks) · [BibTeX](cite.bib)

On five file tasks across Windows, Linux and macOS, the experimental ZMath compiler recorded lower medians in all 45 batch and all 45 single-launch comparisons against the tested C, C++ and Rust programs. Three single-launch intervals included a tie.

## Where time was saved

The five remaining losses in round 05 were all on numeric CSV. Sparse reductions, two-field decimal decoding and wider masks helped turn those five into leads of 17.738–21.864 µs on Linux and 75.459–95.167 µs on macOS. The controls, input files, driver, clock, schedule and scoring stayed fixed. Round 07 used one build revision across three hosts. All 459,060 timed outputs in seven rounds matched the Python/NumPy oracle.

The geometric mean of the fastest reference median divided by ZMath's median across 15 task and host groups was **1.589× for batches** and **1.058× for single launches**. The two Windows update comparisons against C++ and Rust and the macOS power peak against C need further replication. Their paired bootstrap intervals included 1.

The test covers literal HTML search, a two-field product sum, Sobel edge energy, update sizing and a 15-minute peak. It measures specific implementations on known inputs. ZMath emits C17 with explicit vector paths. C and C++ share source. These results cannot establish general language superiority or isolate the effect of six symbols. The experimental compiler postdates the released 0.1.2 binaries.

## Inspect or reproduce

[Measurement job](https://github.com/ResearchForumOnline/ZMath-Code/actions/runs/50720047558) · [Protocol and sources](https://github.com/ResearchForumOnline/ZMath-Code/tree/449e69c28753c67c72adf35aa224b20336b35fbc/bench/practical) · [Seven rounds](https://github.com/ResearchForumOnline/ZMath-Code/tree/449e69c28753c67c72adf35aa224b20336b35fbc/bench/practical/FOLLOWUP.md) · [Input credits](https://github.com/ResearchForumOnline/ZMath-Code/tree/449e69c28753c67c72adf35aa224b20336b35fbc/bench/practical/SOURCES.md) · [Download the offline report](ZMath-Code-Files.html)

Read README-REPLAY.md in the ZIP. Run the audit and report scripts under bench/practical from the enclosed ZMath-Code directory. The audit checks 21 raw archives and regenerates all 630 comparisons. See [the first edition](../zmath-code-0.1.2/) for the original 17-page V14 study, appended unchanged to this edition.

Shafaet Brady Hussain developed the ZBA vocabulary, directed the work, reviewed the results and takes responsibility for the paper. OpenAI Codex assisted with algorithm design, implementation, execution, verification, analysis, figures and writing. This working paper has not undergone independent peer review.

Original text, figures and tables use CC BY 4.0. Original software uses Apache 2.0. The V14 vocabulary from Quantum Seal V and the derived UCI power data retain CC BY 4.0 attribution. Other inputs and dependencies retain their own terms.
