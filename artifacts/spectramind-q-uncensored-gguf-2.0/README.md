# SpectraMind Q on Muse Glimmer 1.5 30B Uncensored

## Evaluation files for version 2.0

Shafaet Brady Hussain · [Paper and data](https://doi.org/10.5281/zenodo.25502516) · [Model files](https://huggingface.co/shafire/SpectraMind-Q-Muse-Glimmer-1.5-30B-Uncensored-GGUF) · [Code and responses](https://github.com/ResearchForumOnline/research/tree/main/artifacts/spectramind-q-uncensored-gguf-2.0/)

This archive covers the 200-question comparison. The [version 1.0 archive](https://doi.org/10.5281/zenodo.25496189) contains the separate 64-question matched controls, all 512 earlier replies, the training summary, and instructions for rebuilding each control.

## Coverage and change to the plan

We planned eleven files. Ten completed all 200 questions. To limit compute, we stopped the additional Zephyr 7B F16 run (ZF) after 53 replies. It had four matches and 42 length stops. The file runs/ZF.jsonl is provided for transparency. All rankings and paired tests exclude it. The original protocol and manifest remain unchanged.

## Check 2,000 scores offline

Extract the archive, open its evaluation directory and run `python verify.py` with Python 3.11 or later. Use the standard interpreter with assertions enabled. No network, model download or external packages are needed to rescore. Each line of the report shows the file ID, primary count, strict count and five primary topic counts in the order R, Q, L, G, A.

- `models.json` identifies the 11 files by repository, revision, filename, size and SHA-256. `templates.json` identifies their embedded chat templates.
- `protocol.md` records the plan. `lock.json` contains the hashes of the input files and grading code saved before generation. This local record has no third-party timestamp.
- `question-index.json` records the answer keys, item order, prompt hashes, source row numbers starting at zero and the full reconstructed file hash.
- The `runs` directory has one JSONL per model in test order. Each row stores the visible answer, completion status, token counts, prompt and input hashes, model digest and timing. A withheld trace has an empty answer and misses the key.
- `scores.csv` pairs each answer key with two 0/1 columns per model. `summary.json` includes all 45 pairwise tables, nine comparisons with U5, topic scores and leave-one-topic-out rankings. For an A-B table, a win means only A was correct.
- `score.py` is the scoring rule. Trimming outer whitespace is the entire strict rule. The primary rule also allows specified wrappers, final punctuation, case variants and exact rational equivalents. Bit strings retain leading zeros. It rejects incomplete answers, prose around a number and approximate fractions. See the executable tests.
- `overlap.json` provides aggregate checks against the 406 private training inputs and 28 development inputs. We searched for complete question bodies and consecutive eight-word sequences after case folding. A31 and A34 were too short for the sequence check. We cannot rule out paraphrases, pretraining exposure or contamination of earlier models.
- `verify.py` checks the archive, recomputes scores, and reports the local selection. The paired two-sided exact test conditions on disagreements. Holm adjustment covers the nine U5 comparisons. Unadjusted 95% percentile intervals use the 250th and 9,750th values among 10,000 resamples of the paired difference in percentage points, with 40 draws per topic and random seed 16432076. These describe sensitivity to the sampled items. The authored items were not sampled at random from a population of all questions.

## Rebuild the questions

Use `python -m pip install duckdb==2.0.1` and then `python make_test.py`. The builder verifies both test splits against `datasets.json` and checks the final SHA-256. If the host is unreachable, provide the matching files as `data/gsm8k.parquet` and `data/ai2_arc.parquet` before running the command.

The authored items are in `authored.py`. For G and A, the script discards matching stems in `exclusions.json`, filters eligible formats, and takes the first 40 rows in seeded SHA-256 order for each split. A second hash sort interleaves all 200 questions. Downloaded public test text is omitted from the distribution. The sampled figures are not scores on either full benchmark.

## Replay inference

Obtain the Windows Vulkan llama.cpp [build b12969](https://github.com/ggml-org/llama.cpp/releases/tag/b12969) and the desired GGUF from the exact model revision in `models.json`. The script checks the executable and the entire model before launch. The reported run used four CPU threads, 32 GB system memory and an RTX 3050 with 8 GB VRAM. Other builds and devices can produce different tokens.

Create `locations.json` mapping one or more file IDs to your copies. For example, if both Q5 files are in a local folder named `models`, use this mapping.

```json
{
  "U5": "models/SpectraMind-Q-Muse-Glimmer-1.5-30B-Uncensored-Q5_K_M.gguf",
  "A5": "models/Muse-Glimmer-1.5-30B-Uncensored-Q5_K_M.gguf"
}
```

Run `python run_eval.py --engine /path/to/llama-server.exe --locations locations.json U5 A5`. To collect all files, list every ID in `models.json` except ZF. The default directory `replay` is separate from the published responses. Interrupted runs resume from the last complete line. To independently summarize a complete rerun, use `python verify.py --folder replay --write --destination new-report` with an empty destination. Do not compare elapsed times for exact equality. Generation seconds exclude startup, warm-up and template rendering. Server logs are local and may contain machine-specific paths.

## Attribution

- The paper, original questions and original research content by Shafaet Brady Hussain are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). New code uses the MIT license in `CODE-LICENSE.txt`.
- G is sampled from [GSM8K main test](https://huggingface.co/datasets/openai/gsm8k), Cobbe et al. (2021), [Training Verifiers to Solve Math Word Problems](https://arxiv.org/abs/2110.14168). See `GSM8K-LICENSE.txt`. Rebuilding selects questions, appends a short-answer instruction and isolates integer keys.
- A is sampled from [AI2 ARC-Challenge test](https://huggingface.co/datasets/allenai/ai2_arc), Clark et al. (2018), [Think you have Solved Question Answering? Try ARC, the AI2 Reasoning Challenge](https://arxiv.org/abs/1803.05457). The source and derived ARC material remain under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Rebuilding selects four-option items, formats choices and adds an answer-only instruction.
- Each model remains subject to its own terms. No GGUFs, private curriculum, Kaggle notebook, hidden reasoning or account credentials are distributed in this archive.
