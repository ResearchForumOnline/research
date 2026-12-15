# Reproducing “Which message did the receiver accept? A finite analysis of ZeroSeal receipts”

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · [Paper](https://github.com/ResearchForumOnline/research/tree/main/papers/zeroseal-receipt-ambiguity-1.0) · [Version 1.0 on Zenodo](https://doi.org/10.5281/zenodo.25245638)

Extract the package and open this directory in a terminal. Use Python 3.10 or later, with assertions enabled. The default command reads the included tables and checks them against fresh calculations. The second command rewrites the four generated tables. Neither command downloads anything.

```console
python check.py
python check.py --write
```

## Source and assumptions

The offers are synthetic. The 11 source notes in section 4 of the [manuscript](https://github.com/ResearchForumOnline/research/tree/main/papers/zeroseal-receipt-ambiguity-1.0) motivate questions about evidence. They supply no observed receipt histories. The study uses only the phase vocabulary of [ZBA 1.1](https://github.com/ResearchForumOnline/research/blob/fb5588c941a94f9311088059af9de73adfb3c836/papers/zero-boundary-algebra-formal-specification-1.1.md). It does not execute a communication protocol.

To repeat the optional date audit for cases 006–008, save the [CISA catalogue JSON at revision 1f882a9](https://raw.githubusercontent.com/cisagov/kev-data/1f882a9b12d36d6d3d0d29e6b0a02ddba7b501cb/known_exploited_vulnerabilities.json) without line-ending conversion. Run `python check.py --kev FILE`. The catalogue version is 2026.12.11. Expected raw SHA-256 is `efe803f6ad8c0da7e5989c87c658b3ebc656f59d9b9bbc47e84506ddfc232c22`. Counts group records by dateAdded on 9, 10 and 11 December 2026, yielding 6, 4 and 1.

## Files and checks

- **roster.csv** contains six offers. S is session, N is number, D is the label of the digest of identical payload bytes. The receiver and event type are fixed.
- **complete-and-loss.csv** lists all eight field subsets. The first three result columns after bucket sizes count logs, unordered colliding history pairs and maximum class size in the complete model. The final four cells count resolved queries and all queries under each observation rule.
- **reused-number.csv** gives the same statistics after adding (A, 1, q).
- **schedule-sweep.csv** gives frequencies across the 64 binary payload schedules. Each numeric column after the first sums to 64. The row labelled 64 reports the schedules that separate all histories.

The script enumerates the accepted subsets or the three-state vectors and compares its counts to combinatorial identities. A successful run prints row counts 6, 8, 8 and 9.

## Reuse

See [LICENSE.txt](LICENSE.txt) for CC BY 4.0 text and tables and MIT code. AI assistance is disclosed in the paper.
