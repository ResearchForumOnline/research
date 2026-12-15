---
title: "When should a local model stop calling tools?"
author: "Shafaet Brady Hussain"
date: "2026-12-12"
status: "AI-assisted working paper, version 1.0"
license: "CC BY 4.0"
---

# When should a local model stop calling tools?

**A paired evaluation of three TalkToAi Qwen4 GGUF releases**

Shafaet Brady Hussain · ResearchForumOnline · United Kingdom · 12 December 2026

**Follow-up, 15 December 2026** · [Explore the same 36 tasks on both hosts](../artifacts/qwen4-two-host-budgets/). Change the deadline and token limit in an offline chart, then check the task IDs with Python. [Archived model](https://doi.org/10.5281/zenodo.25095191) · [Data and budget study](https://doi.org/10.5281/zenodo.25148335)

## 1. What changed in Research v2?

A model reads a file containing three counts. Its next move should be to add the numbers and answer. In two recorded runs, the original Research model requested the file again. Research v2 returned the requested number, 23, both times. This paper asks how often that improvement survives across cases and machines.

We re-scored 216 recorded outcomes from three models on two systems. Each system ran the same 36 cases. Research v2 passed **19 of 20 tool cases on both systems**, including all four tasks that supplied a simulated tool result. It also passed more reasoning cases under strict scoring. Removing some formatting penalties narrowed that second advantage.

### Strict scores by system

| Model | Windows R | Windows T | Total | Kaggle R | Kaggle T | Total |
|---|---:|---:|---:|---:|---:|---:|
| Runtime | 2/16 | 14/20 | 16/36 | 4/16 | 15/20 | 19/36 |
| Research v1 | 5/16 | 14/20 | 19/36 | 6/16 | 12/20 | 18/36 |
| Research v2 | **9/16** | **19/20** | **28/36** | **8/16** | **19/20** | **27/36** |

R denotes structured reasoning. T covers tool selection, follow-up and decisions to answer directly. Windows used Vulkan. Kaggle ran Linux with CUDA. A case earned one point only when every step passed.

### Which comparison matters?

Runtime uses AtomicChat weights with TalkToAi's chat template. Research v1 added a first round of training. Research v2 continued from v1. The v1 comparison most closely tracks what changed after the continuation. The Runtime comparison includes both training stages. Neither isolates the effect of a particular example or training choice.

The test measures how often a host could consume the output it requested. It cannot establish general intelligence or predict how long a desktop agent will run. All six runs reused the same questions, so the evidence covers 36 distinct tasks.

## 2. Knowing when to stop

The 20 tool cases cover four behaviours. Twelve require one specific function with exact arguments. Four require another decision after a supplied result. Three require a direct answer even though functions are available. One asks the model to request a missing filename through a clarification function.

### Tool cases by behaviour

| Model and host | One call | Follow-up | Direct | Clarify |
|---|---:|---:|---:|---:|
| Runtime / Windows | 9/12 | 3/4 | 1/3 | 1/1 |
| Runtime / Kaggle | 10/12 | 3/4 | 1/3 | 1/1 |
| Research v1 / Windows | 11/12 | 2/4 | 0/3 | 1/1 |
| Research v1 / Kaggle | 9/12 | 2/4 | 0/3 | 1/1 |
| Research v2 / Windows | **11/12** | **4/4** | **3/3** | **1/1** |
| Research v2 / Kaggle | **11/12** | **4/4** | **3/3** | **1/1** |

On Windows, v1 and v2 each passed 11 single-call cases. All five points of net improvement came from follow-up and direct answers. On Kaggle these two groups accounted for five of seven additional points.

**Using a result.** In `fetch_then_count`, all three models first requested the file. The harness supplied 7 red, 12 teal and 4 grey items. On Windows, Runtime and v1 repeated the read. On Kaggle, Runtime gave the correct total inside explanatory text and a code block. V2 returned a bare JSON number on both hosts.

**Declining an unnecessary call.** In `unseen_result`, the record established only that a ticket had been queued. V2 returned the JSON literal `null`. V1 wrapped the same value in an object. Runtime gave a human-readable explanation. A strict parser rejected both alternatives even though the text conveyed uncertainty.

**One repeated miss.** In `conditional_save`, v2 selected the correct checked writer, path and absence condition. It proposed “North gate” while the answer key included a final full stop. The punctuation could reasonably end the instruction or belong to the file. We kept the original score. A future test should delimit the exact bytes.

The harness compared proposed calls and supplied fixed results. It never ran those proposed operations. A separate Windows check did execute one read through TalkToAi Code. V2 returned the fresh receipt from a temporary file. That single demonstration remains outside the 36-case score.

## 3. How much depends on output format?

Strict reasoning scoring requires one complete JSON value of the expected shape, type and content. A human can often recover a correct value from surrounding text that a parser rejects. The supplementary check accepts a single distinct JSON value from code fences or individual lines. It extracts the value before comparing it to the answer key. It leaves tool scores unchanged.

| Model | Windows strict | Flexible | Kaggle strict | Flexible |
|---|---:|---:|---:|---:|
| Runtime | 2/16 | 6/16 | 4/16 | 8/16 |
| Research v1 | 5/16 | 6/16 | 6/16 | 7/16 |
| Research v2 | 9/16 | 9/16 | 8/16 | 8/16 |

The gap between v2 and Runtime fell from seven cases to three on Windows and from four to zero on Kaggle. This diagnostic still misses some readable answers, including numbers embedded in prose. Several prompts specified a shape without explicitly requiring JSON. Strict scores therefore mix task reasoning with format adherence.

### Matching cases across systems

For each reference, a gain means v2 passed a case the reference missed on the same host. A loss means the reverse. Ties include shared successes and shared failures.

| Reference and host | Gains | Losses | Ties | Net |
|---|---:|---:|---:|---:|
| Runtime / Windows | 12 | 0 | 24 | +12 |
| Runtime / Kaggle | 10 | 2 | 24 | +8 |
| Research v1 / Windows | 10 | 1 | 25 | +9 |
| Research v1 / Kaggle | 11 | 2 | 23 | +9 |

V2 passed **26 distinct cases on both hosts**, compared with 16 for each reference. Its three changing verdicts were the probability task `lamps`, the scheduling task `queue` and the aggregation task `rounding`. No v2 tool verdict changed. These intersections and subgroups are descriptive analyses of the recorded cases.

**A substantive error.** The `join` task has three left rows. Two match the first key, one row lacks a match and one matches the third key. The left join yields four rows. V2 reported three on both hosts. A more permissive parser cannot repair that miscount.

## 4. Method and reproducibility

**Training.** The original Research release reports rank-4 LoRA on 361 examples. V2 used a rank-8 continuation with alpha 16, no dropout and 1,720,320 trainable parameters in 40 attention projections. The run used two Tesla T4 GPUs, one epoch, learning rate 0.00005, a cosine schedule, seed 20761 and up to 800 tokens per training sequence. Loss covered only the final assistant response. The selected checkpoint was step 176 of 177. Mean development loss fell from 0.762 to 0.288.

Of the 353 training records, 32 came from the [OpenZero curriculum](https://github.com/ResearchForumOnline/research-datasets/blob/main/cards/openzero-original-research-v1.md). The development set had 35 records. None of the 36 final user messages exactly matched either split after case folding and whitespace normalization. Similar patterns and earlier training exposure remain possible.

**Evaluation.** The team fixed the cases before the continuation run. Each GGUF used the same chat template and llama.cpp b12969, a context of 8,192 tokens, temperature zero and seed 913729. Reasoning cases allowed 640 output tokens and tool cases 448 per turn. Reasoning and the four follow-up cases requested high effort. Other tool cases disabled thinking. Generation stopped on the first failed step per case.

The release rule required v2 to match or beat each reference in each group and exceed both overall on both hosts. It met that rule. This project designed the tests and selected the release. One run per model per system gives no estimate of variation across seeds. The public suite should now serve as a regression test. A further model comparison needs new private questions and separate scores for answer content, syntax, execution, interruption and stopping.

### Implications for agent developers

After a read, test whether the next reply uses the returned data. After a write, check the resulting state independently. If a command yields the same output twice, inspect what changed before allowing a third attempt. Give users a stop control that works even when the model keeps promising to carry on. These are design recommendations. The study did not benchmark an interruption mechanism.

### Reproduce the numbers

Download the [evaluation files and audit script](https://github.com/ResearchForumOnline/research/tree/main/artifacts/talktoai-qwen4-paired-evaluation-1.0) and run `python audit.py` there. No model download or GPU is required. The [source ledger](https://github.com/ResearchForumOnline/research/blob/main/sources/talktoai-qwen4-evaluation-ledger.md) records exact files, revisions and evidence limits. A second script replays the original scorer or runs a verified GGUF locally.

**Availability.** [Runtime Edition](https://huggingface.co/shafire/Qwen4-35B-A3B-Uncensored-TALKTOAICODE) · [Research v1](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-GGUF) · [Research v2](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-v2-GGUF) · [Prior protocol study](https://github.com/ResearchForumOnline/research/blob/main/papers/tool-protocol-reliability-local-models-2026.md)

**Disclosure.** The author develops TalkToAi Code and releases the models. AI assisted the analysis, writing and code. This independent project working paper has not undergone peer review. Original manuscript © 2026 Shafaet Brady Hussain, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
