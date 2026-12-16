# Reproduce “Counting collisions and ambiguous parameters in the Quantum Key Equation”

Shafaet Brady Hussain · 16 December 2026 · v1.0 · [Article](https://talktoai.org/research/qke-collisions/) · [LaTeX and PDF](https://github.com/ResearchForumOnline/research/tree/main/papers/qke-collisions-1.0)

When both observed products equal 6 on the grid 1 to 8, Q can be 1, 2, 3 or 6. Those four settings make one curve and six pairs. Across the 512 settings, a lookup using only the curve can be right on at most 422 original labels. Rewriting each target to match its own prediction removes 90 visible errors without recovering a single additional original label.

## Run the checks

Extract the package, open this directory and use Python 3.11+ with assertions enabled and Node.js 20+. No dependencies or network access are required for the tests.

```console
python verify.py
python labels.py
node crosscheck.mjs
node intervals.mjs
```

The Python program checks 56 small equal grids by direct enumeration, five unequal boxes, 1,800 individual unions and 45 larger grid summaries. The first JavaScript program builds incremental product tables, verifies every histogram and checks 12 limit blocks by periodic counting. The second partitions the scaled interval for q and checks all 24 blocks and 25 enclosing intervals exactly.

- **grids.csv** counts settings, outputs, singleton outputs, ambiguous settings, unordered pairs and largest multiplicity.
- **fibres.csv** gives the number of output keys at each nonzero multiplicity.
- **blocks.csv** stores the rational limiting row counts. **limits.csv** stores outward-rounded bounds on the limiting probability, with different cutoffs.
- **labels.csv** compares lookup accuracy on the current rows and fixed original rows through four passes. The known-factor control counts correct source rows.

For an optional source comparison, save the [previous classes.csv](https://github.com/ResearchForumOnline/research/blob/58ec8d51ad5ebdef7783235056b66afcbde24eec/artifacts/qke-identifiability-1.0/classes.csv) nearby and run python labels.py --baseline classes.csv. Each of the 422 keys and its entire ordered list of possible Q values must agree. No model training, private training data or API keys are involved.

Runs compare against the released tables by default. Add --write to either Python program to regenerate its tables. SHA256SUMS covers the unmodified files. To typeset the manuscript use Tectonic with the supplied .tex source.

## Scope and credit

These counts assume exact curves on a uniform positive integer grid. The continuous model has infinitely many rescalings. The label experiment tests a lookup rule. It measures neither a neural network nor a physical quantum device.

Shafaet Brady Hussain supplied the original research, directed these tests and proposed analysing data for recursive fine-tuning. OpenAI Codex proposed the mathematical extensions, developed proofs and code, ran the calculations, assisted the literature search and drafted the text. The checks share that origin. The author takes responsibility for the record. Independent replication and external peer review remain open.

Original text and tables are CC BY 4.0. Original code is MIT. See LICENSE.txt.
