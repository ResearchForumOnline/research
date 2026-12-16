# Reproduce “Reset transformations in Zero Boundary Algebra with exchanged anchors”

Shafaet Brady Hussain · 16 December 2026 · v1.0 · [Article](https://talktoai.org/research/zba-exchanged-anchors/) · [LaTeX and PDF](https://github.com/ResearchForumOnline/research/tree/main/papers/zba-exchanged-anchors-1.0)

A rule on four states is enough to attain the upper bound. The rule `0001` sends three inputs to 0 and the last to 1. The mirror `1032` exchanges 0 with 1 and 2 with 3. These generate eight different maps, including two constant maps. A stable reset has at most six. In the mirrored data experiment, even a single state left fixed by the mirror forces a label conflict.

## Run the checks

Extract the package, open this directory and use Python 3.11+ with assertions enabled and Node.js 20+. No dependencies or network access are required for the tests.

```console
python verify.py
python labels.py
node crosscheck.mjs
```

The first command regenerates the expected transformation sets and compares them with the CSV tables. It checks 76,464 fixed-anchor and 92,832 exchanged-anchor cases, plus 6,048 group cases. The second command enumerates 43,680 mirrored label tables and all compatible anchored repairs in its range. The JavaScript implementation visits each labelled mirror through nine states, totalling 283,728 validator cases. These ranges overlap.

- **mirrors.csv** records counts by size, anchor action, idempotence and commutation. One representative per cycle type suffices up to relabelling.
- **groups.csv** records orders, attainable sizes and complement overlap in larger groups.
- **witness.csv** lists the eight output maps in the four-state example.
- **labels.csv** counts conflicts on the pooled table, nearest repairs and deletion-only feasibility. The field conflicts_total sums over all validators in that row. The repair_candidates count is per fixed mirror.

The earlier 496 cases can be checked with the [fixed-anchor package](https://github.com/ResearchForumOnline/research/tree/58ec8d51ad5ebdef7783235056b66afcbde24eec/artifacts/zba-reset-compatibility-0.1). Match states and mirror_orbits there to n and orbits in the fixed rows of mirrors.csv. All five distributions match.

Runs compare against the released tables by default. Add --write to either Python program to regenerate its tables. SHA256SUMS covers the unmodified files. To typeset the manuscript use Tectonic with the supplied .tex source.

## Scope and credit

Here the mirror really exchanges the destinations. The original ZBA 1.1 mirror fixes them. The eight-transformation case requires that a second reset can change the first answer.

Shafaet Brady Hussain supplied the original research, directed these tests and proposed analysing data for recursive fine-tuning. OpenAI Codex proposed the mathematical extensions, developed proofs and code, ran the calculations, assisted the literature search and drafted the text. The checks share that origin. The author takes responsibility for the record. Independent replication and external peer review remain open.

Original text and tables are CC BY 4.0. Original code is MIT. See LICENSE.txt.
