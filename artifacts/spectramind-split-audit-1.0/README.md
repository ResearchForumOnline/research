# How much test text has a training copy? A ten-fold audit of SpectraMind

Shafaet Brady Hussain · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · 15 December 2026

[Paper](../../papers/spectramind-split-audit-1.0/README.md) · [Archived version 1.0](https://doi.org/10.5281/zenodo.25247746) · [Citation](CITATION.cff) · [Licenses](LICENSE.txt)

## Generate and check the folds

Run in this directory with CPython 3.12 and its Unicode 15.0.0 database. Only the standard library is needed. Use a new output filename for each map. The scripts require assertions, so leave Python optimization disabled.

```sh
python audit.py corpus --fetch --map assignment.csv
python verify_map.py corpus assignment.csv
```

The first command downloads missing files from the [pinned SpectraMind revision](https://huggingface.co/datasets/shafire/SpectraMind/tree/129934c1f31e67dd006de034d285bef8b2077cff), checks each against [inputs.csv](inputs.csv) and compares the regenerated tables to this release. Allow about 135 MB for the inputs plus working memory. For an offline rerun put those same files in the corpus directory, omit `--fetch` and use a fresh map name. No text from the dataset is included here. Observe the source terms.

The map uses one-based file numbers in filename order 1 through 10, one-based CSV data records after the header including blank-valued records, and one-based folds. The export omits whitespace-only values and retains other duplicates. Join on both coordinates. Never use a physical line number for CSV with embedded newlines. Hold out one assigned fold and train on the other nine for a rotation. The map SHA-256 with LF endings is `b9a29c07f0c220e89ccf35ac339ed7f9903a7fce07f607df54b3fa5af7dcd0da`.

The second command uses a new CSV reader to verify row identity, group ownership and fold counts. It expects 261,686 normalized keys, 58,067 records per fold and a one-character range across ten totals. For groups of the same frequency and length the exchange routine pops the most recently inserted group. Fold index breaks ties between equally loaded folds.

## Read the results

- [files.csv](files.csv) gives parsing and equality checks per file.
- [overlap.csv](overlap.csv) compares five assignments under two definitions of equality. The normalized rows supply Figure 1. Divide overlap_rows by rows.
- [folds.csv](folds.csv) records each rotation. [lengths.csv](lengths.csv) stratifies by normalized code points.
- [multiplicity.csv](multiplicity.csv) is the raw and normalized key-frequency histogram. The script prints the independent-assignment expectation and exchange counts.

Use `--write` only to replace the five result tables in a working copy. The default compares them. The audit cannot establish historical leakage or evaluate a checkpoint.
