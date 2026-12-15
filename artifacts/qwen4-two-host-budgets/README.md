# Which Qwen4 tasks pass on both machines?

**[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544)** · TalkToAI · 15 December 2026 · Reproducibility example

At 128 completion tokens and 30 seconds per task, Research v2 cleared **24 of 36** tasks on both hosts. Runtime cleared 13 and Research v1 cleared 12. Reduce the deadline to four seconds and **v1 is the only release to clear a task**.

![Each square represents one task. With 128 tokens and 30 seconds per host, 13 Runtime, 12 v1 and 24 v2 tasks pass on both machines.](comparison.svg)

## Try the same comparison

1. Save [explore.html](explore.html) with GitHub’s **Download raw file** button. Open the saved file in a browser. It includes all 216 rows and works offline.
2. Choose **4 seconds** and inspect `project_kind`. Each run used 15 tokens. The slower run of the two took 3.656 seconds for v1 and 4.063 for v2.
3. Choose **Tie at 4.063 s**. V2 now passes the same task. Try 14 tokens to see why time alone cannot decide the result.

For a separate check, put [check.py](check.py) beside the HTML file and run these commands with Python 3.10 or later. They use the standard library. No GPU, model weights, network or package installation is needed.

```sh
python check.py
python check.py --tokens 128 --ms 4000 --list
python check.py --tokens 15 --ms 4063 --list
```

| Tokens per task | Time per task | Runtime | Research v1 | Research v2 |
| ---: | ---: | ---: | ---: | ---: |
| 128 | 30 s | 13 | 12 | 24 |
| 128 | 4 s | 0 | 1 | 0 |
| 15 | 4.063 s | 0 | 1 | 1 |
| All recorded costs | All recorded times | 16 | 16 | 26 |

## What changes across the full range?

The suite uses the same 36 tasks on Windows with Vulkan and on Kaggle with CUDA. The checker keeps a task only if both runs passed the original strict scoring rules and **each** stayed within both limits, including equality. It sums tokens and milliseconds over the logged turns of each task on each host separately.

There are two ways to check the answer. Filter each host’s results and intersect the task IDs. Alternatively, keep tasks that passed on both hosts and compare the larger token count and the longer time against the two limits. The two maxima can come from different hosts. The checker compares the exact task sets produced by both methods.

A score changes only when a limit reaches one of those maxima. Including zero gives 34 token thresholds and 59 time thresholds. The 2,006 combinations cover every distinct interval of nonnegative budgets, including the range above the largest observed values.

- Research v2 matches or exceeds Runtime’s count throughout.
- Research v1 beats v2 only with at least 15 tokens and a deadline **from 3.656 seconds up to, but excluding, 4.063 seconds**. Its one qualifying task is `project_kind`.
- At 128 tokens and 30 seconds, two of v2’s 26 joint successes fall outside the limits. `dice_gate` uses up to 214 tokens. `check_then_write` uses up to 142 tokens and 34.766 seconds.

## Limits and a replication question

These are retrospective filters on six saved runs. The examples were selected after inspection. All thresholds reuse the same observations. The harness stopped at the first failed step, simulated tool results and excluded model loading and real tool execution. The calculation cannot predict how a model would respond under a newly enforced limit.

**A useful independent test** would keep the same scoring rules, fix the limits before the run and repeat on unseen tasks with the model order varied. Report the task IDs that move in or out of the intersection and the run-to-run spread of the timings. Does the short lead survive?

## Data and citation

- [Qwen4 data](../../papers/local-language-models-2026/qwen4.csv) · [Hugging Face tables](https://huggingface.co/datasets/shafire/local-language-model-studies) · [Original evaluation](../../papers/talktoai-qwen4-paired-evaluation-1.0.md) · [Run records and scoring code](../talktoai-qwen4-paired-evaluation-1.0/).
- For completion budgets cite *Local Language Models*, study 01, [DOI 10.5281/zenodo.25148335](https://doi.org/10.5281/zenodo.25148335). For the intersection rule cite *Evidence and Computation*, study 09, [DOI 10.5281/zenodo.25147338](https://doi.org/10.5281/zenodo.25147338).
- The [Research v2 model card](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-v2-GGUF) describes the [archived model](https://doi.org/10.5281/zenodo.25095191). For this combined calculation cite the Git commit you use alongside the source studies.

The embedded CSV matches the archived table byte for byte after normalising line endings to LF. The checker verifies the SHA-256 digest pinned in the [source manifest](../../papers/local-language-models-2026/SHA256SUMS.txt) and also compares the table directly in a full checkout.

Data by Shafaet Brady Hussain under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The chart and joint analysis were derived from that table with AI assistance. The code follows the archive’s [MIT licence](../../LICENSE.md).
