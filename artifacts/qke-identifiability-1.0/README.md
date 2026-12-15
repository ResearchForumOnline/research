# Reproducing “Can a response curve identify Q in the Quantum Key Equation?”

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · [Paper](https://github.com/ResearchForumOnline/research/tree/main/papers/qke-identifiability-1.0) · [Version 1.0 on Zenodo](https://doi.org/10.5281/zenodo.25245604)

Extract the package and open this directory in a terminal. Use Python 3.10 or later, with assertions enabled. The default command reads the included tables and checks them against fresh calculations. The second command rewrites the four generated tables. Neither command downloads anything.

```console
python check.py
python check.py --write
```

## Source and assumptions

The functional form comes from [line 169 of the 19 November 2024 Agent Zero manuscript](https://github.com/ResearchForumOnline/agentzero-the-real-q-strawberry/blob/1e786f0f21bfb8727da7e7d25d7483bbf8dc1962/research-paper-talktoai#L169). For an optional provenance check, save the [original bytes](https://raw.githubusercontent.com/ResearchForumOnline/agentzero-the-real-q-strawberry/1e786f0f21bfb8727da7e7d25d7483bbf8dc1962/research-paper-talktoai) without line-ending conversion and run `python check.py --source FILE`. Expected SHA-256 is `f331d768e016c4894f335fbcce1e98ea4b3927334258616fbbf452063cf8a46a`.

The source supplies F and the related Z and C expressions. The normalized subfamily, the positive integer grid, slope interventions and error box are choices made in this paper. No model weights or user data enter the analysis.

## Files and checks

- **classes.csv** lists all 422 product pairs, their multiplicities and admissible Q values. Each row is checked independently by divisibility.
- **designs.csv** groups the same 512 starting triples under five observation rules. Exact Taylor coefficients distinguish the product pairs. A pair count sums k(k−1)/2 over classes of size k.
- **conditioning.csv** records exact rational error bounds at eight relative shifts for 1% error per slope. The script checks for a pole before comparing the four corners. A percentage is rounded to two decimals.
- **curves.csv** supplies Figure 1 at increments of 1/32. Floating-point values are rounded to ten decimal places. Curves are never classified using a floating-point tolerance.

A successful run prints row counts 422, 5, 8 and 65. The algebraic argument is in the paper. The finite tests cannot by themselves prove a statement for all real inputs.

## Reuse

See [LICENSE.txt](LICENSE.txt) for CC BY 4.0 text and tables and MIT code. AI assistance is disclosed in the paper.
