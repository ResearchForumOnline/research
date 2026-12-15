# How much test text has a training copy? A ten-fold audit of SpectraMind

**Shafaet Brady Hussain** · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544)

Independent working paper · 15 December 2026 · Version 1.0 · [DOI 10.5281/zenodo.25247746](https://doi.org/10.5281/zenodo.25247746)

[Read the PDF](spectramind-split-audit-1.0.pdf) · [Download the paper and replication package](https://zenodo.org/records/25247746) · [Code and tables](../../artifacts/spectramind-split-audit-1.0/)

### Abstract

When a corpus arrives as ten files, a tempting evaluation is to hold out each file in turn. How often would a test row already have a copy in the other nine? In SpectraMind, only 2.83% of distinct normalized strings occur in multiple files. Yet those strings account for **92,897 of 580,670 nonblank test rows** across the ten rotations. Assigning rows individually by hash raises that count to 510,449. Grouping identical raw strings still leaves 11,436 normalized matches.

This study constructs a reusable alternative. It keeps every nonblank occurrence, assigns each normalized string to one fold and swaps groups of equal frequency to balance text length. All ten folds have 58,067 rows. Their character totals differ by at most one. A separate pass through the input and the assignment checks every row. The result concerns candidate splits. No model was trained or evaluated.

![Normalized overlap by assignment method](figure-1.svg)

*Figure 1. Share of nonblank test rows with a normalized match in another fold. Percentages pool the ten rotations. Zero means that a normalized string never crosses a fold boundary.*

### Why the denominator matters

A frequent string counts once in a vocabulary and many times in a row-weighted score. Reporting only the percentage of shared strings would obscure how often the evaluation encounters one.

## 1. The unit of observation

### From CSV records to matching keys

The [pinned dataset](https://huggingface.co/datasets/shafire/SpectraMind/tree/129934c1f31e67dd006de034d285bef8b2077cff) contains ten numbered CSV inputs for this experiment. The reader verifies byte lengths and SHA-256 digests, decodes UTF-8 with optional byte-order mark and parses quoted records, including embedded newlines. The fields Content and text agree in every one of 901,183 data records. Each pair contributes one observation. After whitespace processing, 320,513 records (35.57%) are empty and excluded from all denominators below.

The raw key is the decoded field. The normalized key applies [Unicode NFC](https://www.unicode.org/reports/tr15/), splits on Python whitespace and joins the pieces with one space. This removes boundary whitespace and collapses runs. Case and punctuation remain significant. The resulting 262,428 raw and 261,686 normalized keys have different equivalence classes. Length counts normalized Unicode code points in every analysis.

### Ten rotations with explicit denominators

Hold one fold out, take the union of the other nine for training, then rotate. A row matches if any training row has the same key. Equivalently, every occurrence of a key counts as exposed exactly when that key spans at least two folds. Repetitions confined to the held-out fold contribute zero. The three measures below weight exposed keys by one, frequency and total text length respectively.

| Unit under file holdout | Exposed | Total | Share |
|---|---:|---:|---:|
| Normalized strings | 7,393 | 261,686 | 2.83% |
| Nonblank rows | 92,897 | 580,670 | 16.00% |
| Normalized characters | 5,983,712 | 61,786,023 | 9.68% |

For example, a string occurring 99 times in one fold and once elsewhere contributes one exposed key and 100 exposed rows. The table describes the complete pinned inputs. No sampling model is needed to count them. The files serve as a baseline here, without assuming that any published checkpoint used them as evaluation folds.

## 2. How the split changes the answer

### Five allocations on the same observations

The file allocation follows the numbered inputs. The row hash takes the first eight bytes of SHA-256 in big-endian order, modulo ten. Its input is the decimal file number, a colon and the one-based data record number including blanks. Both group allocations sort keys by decreasing frequency, then by SHA-256 digest and key. Each intact group goes to the fold with the fewest rows, breaking ties by fold index.

| Allocation | Raw hits | Normalized hits | Shared normalized keys |
|---|---:|---:|---:|
| Source file | 91,205 | 92,897 | 7,393 |
| Row hash | 510,275 | 510,449 | 214,537 |
| Raw groups | 0 | 11,436 | 534 |
| Normalized groups | 0 | 0 | 0 |
| After length balancing | 0 | 0 | 0 |

The raw-group result isolates sensitivity to the equality rule. A raw-only check would pass, while 1.97% of rows and 0.23% of normalized characters still have matches. Under file holdout the normalized row rate ranges from 12.46% to 17.52% across folds.

### A check against independent allocation

For a key of multiplicity m, condition on one occurrence’s fold. If rows are assigned independently and uniformly, the probability that all other copies stay there is 10 raised to the power 1 minus m. With n(m) keys occurring m times, the expected exposed row count is

> E[exposed rows] = sum over m of n(m) × m × (1 − 10^(1 − m)).

There are 24,092 singleton keys and 229,161 pairs after normalization. Pairs alone contribute 412,489.8 expected exposed rows. Summing the [full histogram](../../artifacts/spectramind-split-audit-1.0/multiplicity.csv) gives 510,722.24. The fixed row hash gives 273.24 fewer. This is a scale check for one deterministic allocation, without assuming independent outcomes for rows sharing a key.

## 3. Balancing a split without dropping copies

### A constructive result for this corpus

The initial normalized assignment gives equal row counts, yet the shortest fold contains 5,877,075 characters and the longest 8,335,010. For workloads sensitive to length, a row count alone is a poor budget.

Dividing 61,786,023 characters by ten gives a quotient of 6,178,602 and remainder three. Assign one extra character to each of the first three target totals. Pick the fold furthest above its target and the one furthest below. For a group of frequency m and key length a exchanged with a group of the same frequency and length b, the net transfer is

> transferred characters = m × (a − b), with a > b.

Choose the largest transfer that overshoots neither target. Resolve equal transfers by preferring longer keys, with group order fixed by the initial sort. Work through frequency two first, then frequency one. Stop each pass when no feasible exchange remains between the selected folds. Each exchange reduces the sum of absolute target errors by twice the transfer. Since this measure is a nonnegative integer, the search terminates. A local stopping point can still miss a feasible solution on other data.

| Stage | Minimum characters | Maximum characters | Within-fold row count |
|---|---:|---:|---:|
| Initial groups | 5,877,075 | 8,335,010 | 58,067 |
| After exchanges | 6,178,602 | 6,178,603 | 58,067 |

The run exchanged 4,194 pairs of doubleton groups and five pairs of singleton groups. Every exchange preserved the ten row counts and single-fold ownership. Three folds reached the upper total and seven the lower. A smaller range would require all ten integer totals to be equal, impossible given the remainder. Optimality here concerns this single length objective.

### Independent read-back

A second program streams the original fields and the exported coordinates together. It checks consecutive nonblank records, one owner per normalized key, no extra assignments and both final histograms. This verifies the saved allocation without replaying the search.

## 4. What the audit can and cannot establish

### Long rows deserve a separate check

Under source-file holdout the match rate falls sharply through the first three length bands, then rises again. The longest band contributes 2,969,244 of 5,983,712 exposed characters, nearly half of the total. Discarding short strings alone would leave a material amount of repeated text.

| Normalized length | Rows | Exposed rows | Row share |
|---|---:|---:|---:|
| 1–15 | 24,138 | 15,047 | 62.34% |
| 16–63 | 260,193 | 58,816 | 22.60% |
| 64–255 | 237,179 | 9,136 | 3.85% |
| 256 and above | 59,160 | 9,898 | 16.73% |

### Using the result

[Lee et al. (ACL 2022)](https://aclanthology.org/2022.acl-long.577/) investigate deduplication in language model training and evaluation. Here every nonblank copy remains available and can still weight a score repeatedly. The approach shares the group separation principle of [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) and adds a corpus-specific exchange pass to balance code points.

A sentence can be embedded in a longer passage in another fold. Rows can share a source document, paraphrase one another or differ only in punctuation. Conversely, whitespace can change meaning in code. For a document-level claim, group by provenance where available and test substring and near-duplicate overlap separately. Token counts depend on a chosen tokenizer. No score difference, memorization rate or historical training exposure follows from this audit.

### Replication

The [replication guide](../../artifacts/spectramind-split-audit-1.0/) specifies CPython 3.12 and the input hashes. It generates the fold map on demand and compares five aggregate tables. The archive contains no corpus text.

*The author publishes the dataset examined here. At the author’s request, OpenAI Codex designed and ran the analysis, checked the outputs and drafted the manuscript. This independent working paper has not undergone peer review. Original text, tables and figure are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is MIT licensed.*
