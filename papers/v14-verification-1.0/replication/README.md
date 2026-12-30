# Reproducing the V14 study

**Shafaet Brady Hussain, 30 December 2026** · [Preprint 1.0](https://doi.org/10.5281/zenodo.25809432) · [Paper online](https://talktoai.org/research/v14-verification/V14-verification.pdf) · [Terms](REUSE.md)

Use Python 3.10 or newer and a current Node.js, tested with Python 3.12 and Node.js 24. No packages, accounts or network access are needed for the mathematical checks. Extract the archive into a writable directory. From that directory run

```
python -IB run.py
```

The runner verifies the stored SHA-256 list, executes the five verification programs, and compares regenerated results with the archived JSON and CSV data, ignoring differences in line endings. Re-extract before running again if your platform changes file line endings. Never run Python with assertions disabled. For an interactive example, open [index.html](index.html) in a browser. The three download links on the web page refer to separately published files. Inside this ZIP the paper and replication links point to the public site.

## Follow a specific calculation

| Program | Check |
|---|---|
| [Burst/verify.cjs](Burst/verify.cjs) | Perfect matchings, parent selection, ordered ends, sliding windows and the burst limits. See the [derivation](Burst/REVIEW.md) and [45 solutions](Burst/solutions.json). |
| [Directions/verify.py](Directions/verify.py) | All 1,024 writes, minimum messages, maximal independent sets, assignment checks and projection costs. See [proof](Directions/README.md) and [anchor sets](Directions/anchor_sets.csv). |
| [labels.py](labels.py) | Second route to uniqueness by colouring all completions of a fixed clique and testing every small bit set. |
| [joint.py](joint.py) | Starts from the five-bit projections, exchanges coordinates one by one and visits each qualifying layout. Uses label-results.json. |
| [Burst/count_taps.cjs](Burst/count_taps.cjs) | Checks the two four-bit supports by testing all ordered ends and internal windows. |

## Checks that can falsify the results

The two programs for the joint count must agree at every start. In particular, exactly 2,304 layouts start at each of 0, 1, 9 and 10. A four-bit block with a different successful start, a third support of the unique six-class partition, or a second partition up to renaming would contradict the corresponding claims. In the paper's displayed order, the first undetected span is 10. The explicit pair is 0 and 1.

## Historical evidence

The [prior work appendix](Literature/Precedence.md) and [search history](Literature/Search-record.md) document a bounded search. Its two citation screens overlap and include later papers. They do not count independent full-text reviews. The optional metadata refresh in Literature uses online public services. It may reproduce different results or encounter rate limits. The offline study does not invoke it.

[Study history](STUDY.md) explains attribution, the earlier certificates and the limits of this AI-assisted internal replication. No external peer review or worldwide priority is claimed.

