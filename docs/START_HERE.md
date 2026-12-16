# Start with the research you can run

This archive brings together working papers, code, fixtures and evaluations by Shafaet Brady Hussain. Use the paths below to find an example for a class, a review or an independent reproduction.

| If you want to… | Start here | What you can check |
| --- | --- | --- |
| Test a model against unchanged answers | [SpectraMind Q recursive fine-tuning](../artifacts/spectramind-q-recursive-labels-1.0/) | Check how the 512 original labels, 422 distinct inputs and six rounds affect accuracy and probabilities. [Replay four examples](https://talktoai.org/research/spectramind-q-recursive-labels/#replay) |
| Find the eight maps and test repairs | [Zero Boundary Algebra](../artifacts/zba-exchanged-anchors-1.0/) | Four states can generate eight transformations. A reset that preserves its own verdict rules out eight. [Try the example](https://talktoai.org/research/zba-exchanged-anchors/#try) |
| Count ambiguous settings and replay labels | [Quantum Key Equation](../artifacts/qke-collisions-1.0/) | One label lookup scores 512/512 against rewritten targets and 422/512 against the originals. [Try the example](https://talktoai.org/research/qke-collisions/#try) |
| Build a grouped text split | [Fold generator and independent check](../artifacts/spectramind-split-audit-1.0/) | Verify ten fold counts and confirm that normalized text never spans two folds. |
| Check a chess recommendation | [Move enumeration and tie bounds](../artifacts/zerochess-mate-ranking-1.0/) | Compare two move generators and reproduce the ranks of immediate mates. |
| Explain a GGUF file size | [Directory readers and byte accounting](../artifacts/gguf-storage-audit-1.0/) | Attribute the gap from a four-bit storage budget with the offline decomposition. |
| Compare local models under a deadline | [Interactive Qwen4 chart and Python checker](../artifacts/qwen4-two-host-budgets/) | See which tasks pass on two hosts and why the leading release changes at four seconds. |
| Test a Zero Boundary Algebra validator | [Repeated resets](../papers/zba-phase-reset-0.1.md) and [Python verifier](../artifacts/zba-phase-reset-0.1/README.md) | Enter a 36-bit rule and find the shortest sequence that sends all states to one destination, if one exists. |
| Reproduce a result with standard Python | [Flower Patterns Revisited](../papers/flower-patterns-synthetic-spacing-2026.md) and [source](../artifacts/phyllotaxis-spacing-2026/README.md) | Recompute the nearest-neighbour distances for three synthetic arrangements of 200 points. Change the angle or point count and compare how the results move. |
| Check an offline quantum-circuit benchmark | [Offline Circuit Research Protocol](../artifacts/offline-circuit-protocol-1.0/README.md) | Verify file hashes, reproduce the expected distributions for ten circuits, and run checks for bit ordering and fixture integrity. The results come from an exact local simulator. |
| Inspect duplicate sources and missing citations | [Evidence Ledger Audit](../artifacts/evidence-ledger-audit-2026/README.md) | Use synthetic records to see how note counts, distinct source counts and locator coverage respond to changes in the bibliography. |
| Compare spiral spacing interactively | [Phyllotaxis Explorer](https://talktoai.org/tools/phyllotaxis/) and [source](../artifacts/phyllotaxis-explorer-2026/README.md) | Change the angle and point count, see a closest pair, and download the comparison as CSV. |
| Design an AI reliability evaluation | [Tool-protocol reliability](../papers/tool-protocol-reliability-local-models-2026.md) and [selective answering under domain shift](../papers/selective-answering-domain-shift-2026.md) | Compare tool-call failure categories and design an answer-or-abstain evaluation that reports coverage alongside error. The selective-answering paper is a proposed study. |

## Reproduce two examples

Clone this repository and use Python 3.10 or later. Run each command from the repository root.

```console
python artifacts/phyllotaxis-spacing-2026/spacing.py
python artifacts/offline-circuit-protocol-1.0/verify_release.py
python artifacts/offline-circuit-protocol-1.0/protocol.py
```

The spacing script prints three CSV data rows. The circuit commands check the package hashes and report ten local circuits with zero external jobs. Each artifact's README explains the test commands and how to interpret the output.

## Cite, review and contribute

- Cite the specific paper or artifact you used. Include the release tag or commit when reproducing code. Use the [repository citation](../CITATION.cff) for the archive as a whole and the artifact's own citation file where available.
- Use the [research and reuse catalog](OPEN_RESEARCH.md) to check whether an item is a proposal, a working paper, a source release or an evaluation. Follow its applicable licence and attribution notices.
- If an example behaves differently on your machine, [open a research issue](https://github.com/ResearchForumOnline/research/issues/new) with the artifact, commit, Python or Node.js version, and expected and observed outcomes.
- [Sponsor the work](https://github.com/sponsors/ResearchForumOnline) to help maintain public examples, documentation and reproducibility checks.

Browse the [full research index](../README.md) for more papers and supporting software.
