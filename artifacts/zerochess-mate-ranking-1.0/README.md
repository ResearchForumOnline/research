# Ranking mate in one across 3,960 ZeroChess positions

Shafaet Brady Hussain · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · 15 December 2026

[Paper](../../papers/zerochess-mate-ranking-1.0/README.md) · [Archived version 1.0](https://doi.org/10.5281/zenodo.25247750) · [Citation](CITATION.cff) · [Licenses](LICENSE.txt)

## Reproduce the evaluation

Use CPython 3.12 in a clean environment with assertions enabled. Run in this directory. Obtain the [pinned source](https://github.com/ResearchForumOnline/ZeroChess/blob/91281a5577be9fab3350ece883d3c04b07565f23/backend/app/services/analysis.py) separately. The commands below use curl to preserve raw bytes. On Windows PowerShell use curl.exe.

```sh
python -m pip install chess==1.11.2
curl -fL "https://raw.githubusercontent.com/ResearchForumOnline/ZeroChess/91281a5577be9fab3350ece883d3c04b07565f23/backend/app/services/analysis.py" -o analysis.py
python evaluate.py analysis.py --forward --positions positions.csv
python geometry.py positions.csv
```

The external file must have SHA-256 `54c9c039a4cc5079d13e0530745fcaec6aedf73955621f614dd7a40cb2a8780b`. The harness stops before executing code if that hash differs. It loads selected constants and four functions from lines 33–40, 42–60, 77–78, 150–155, 158–176 and 179–217 of the pinned file. The local enumeration substitutes for the two color labels. No live service or engine is needed. ZeroChess and the chess library retain their own licenses and are not bundled.

The reverse search is always run. `--forward` checks every eligible starting geometry from the other direction. Both searches use chess 1.11.2. Independently, [geometry.py](geometry.py) implements legal moves and mating tests by coordinates and rays for these two material classes. The main run compares every legal move and its mate flag to this checker. The final command rechecks the export using the standard library alone.

The full export is optional and requires a new filename. The 3,960-row LF CSV has SHA-256 `07d82f0e5edd5bbbc00eba636e114566917414429637d61193b7c643e99da5b8`. Its legal and mating move counts must sum to 93,856 and 5,448. Static validity and mate in one define the test set. Do not extrapolate the rates to games.

## Read the results

- [results.csv](results.csv) contains two cutoffs per material class. Figure 1 plots source_hits divided by roots. The uniform expectation is an exact rational.
- [ranks.csv](ranks.csv) counts positions by rank of the first mate.
- [examples.csv](examples.csv) includes the first mirror disagreements and worst ranks under deterministic enumeration. Its last three FENs supply Figure 2.

A normal run compares these three tables. Add `--write` to regenerate them in a working copy. To rerun without network access, retain the matching source file and installed dependency.
