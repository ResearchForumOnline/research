# Local Language Models

## Output budgets, decision consistency and response deadlines

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK · 13 December 2026 · Working papers, version 1.0

| Research question | Paper | Evidence |
| --- | --- | --- |
| [How much output does a correct answer cost?](papers/01-qwen4-efficiency.md) | [PDF](pdf/01-qwen4-efficiency.pdf) | 216 archived TalkToAi Qwen4 cases on two hosts |
| [A higher score with the same 96 choices](papers/02-openzero-choice-order.md) | [PDF](pdf/02-openzero-choice-order.pdf) | 192 new local outputs on 96 matched OpenZero prompts |
| [When does a slower local model earn its wait?](papers/03-spectra-deadlines.md) | [PDF](pdf/03-spectra-deadlines.pdf) | 130 unique OpenZero results and 10 ZeroThink requests |

### Three results worth checking

1. In the 36-task December evaluation, [Research v2](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-v2-GGUF) returned at least as many correct results as each earlier model at every observed completion budget on Windows and Kaggle. The time comparison has one short exception against v1.
2. A new CPU experiment on [OpenZero Qwen3 1.7B](https://huggingface.co/shafire/OpenZero-Qwen3-1.7B-Agentic-GGUF) raised exact matches from 52 to 81 by forcing one of two letters. All 96 initial choices were preserved. Nine of 24 scenarios passed after both an evidence change and an answer-order change.
3. [Spectra8](https://huggingface.co/shafire/Spectra8) and [TalkToAiZERO](https://huggingface.co/shafire/talktoaiZERO) together cover all ten July questions when an oracle can choose the correct response. This is an upper bound for the fixed panel.

### Reproduce the analyses

Download the folder and run the following commands with Python 3.12. The data are included. No GPU, model downloads or third-party Python packages are needed to check the scores.

    python verify.py
    python analyse.py

The [source notes](SOURCES.md) describe how to reproduce the optional fresh inference, check both historical tables against the archived source records and interpret each column. The [original plan](plan.md) predates the 96-response run. The [follow-up protocol](followup.md) records why the constrained condition was added.

| Table | Unit |
| --- | --- |
| [qwen4.csv](qwen4.csv) | Host, release, task, resource totals and strict pass |
| [choices.csv](choices.csv) | Matched synthetic prompt with ordinary and grammar-constrained outputs |
| [spectra.csv](spectra.csv) | Archived July task, alias, route, status and elapsed microseconds |

### Citation and attribution

Hussain, Shafaet Brady (2026). *Local Language Models. Output budgets, decision consistency and response deadlines*. TalkToAI, version 1.0. Cite the corresponding title and paper number. [GitHub collection](https://github.com/ResearchForumOnline/research/tree/main/papers/local-language-models-2026).

AI assisted experimental design, local inference, analysis, programming and writing. These are exploratory working papers. The tests use limited task sets and give no general model ranking. See [LICENSE.md](LICENSE.md) for manuscript, table and code terms.
