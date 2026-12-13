# How much output does a correct answer cost?

*Completion budgets and deadline coverage in TalkToAi Qwen4 Research v2*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 01 · v1.0 · CC BY 4.0

[PDF](../pdf/01-qwen4-efficiency.pdf) · [Reproduction](../analyse.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

The earlier TalkToAi evaluation scored 36 tasks per model on each of two hosts. Its archived logs also record time and token use. At every observed per-case completion allowance, Research v2 delivers at least as many correct cases as either earlier release on each host. Its total completion count falls from 6,318 to 1,845 on Windows and from 5,806 to 2,192 on Kaggle relative to Runtime, while pass counts rise from 16 to 28 and from 19 to 27. The reductions persist within cases both releases pass. Structured reasoning accounts for over 94% of the tokens saved on each host. A time-based version of the comparison has a short interval in which Research v1 leads on Windows. These findings describe archived runs with their original stopping rules.

## 1. The resource question

Consider a local assistant that must return a usable result before a deadline. Two aggregate numbers, average latency and accuracy, leave a key question unresolved. Were the fast responses the correct ones? A model can reduce average time by failing quickly. A second model can improve accuracy while generating so much more text that operators cannot use the extra answers.

This study asks how many of the same tasks each release completes correctly below a specified output or time allowance. The analysis uses records from the 12 December 2026 evaluation [1,2]. The earlier paper tests stopping decisions. An accompanying study in Evidence and Computation examines which cases pass on both hosts [3]. Here the unit is a case on one host, with its resource costs attached.

## 2. A comparison that includes failures

Let y be the original binary verdict and c the sum of completion tokens across recorded turns. For model m on a fixed host define

> `S_m(b) = sum over cases i of y_i times 1[c_i <= b].`

A fast failure never earns credit. Replacing c with elapsed milliseconds gives a second curve. Both are retrospective filters. The test did not truncate new requests at each candidate budget. A different stopping rule might change the generated answer.

## 3. The three releases and the measurements

The Runtime, Research v1 and Research v2 GGUF files have distinct hashes. Research v1 used a rank-4 update. The archived v2 continuation used rank 8, 1,720,320 trainable parameters and 353 training examples with 35 development examples. The selected checkpoint was step 176 of 177. These details identify the intervention. They do not isolate the contribution of rank, data or model selection.

All six runs used llama.cpp b12969, an 8,192-token context, greedy generation and the same chat template. Windows used Vulkan. Kaggle used Linux and CUDA. Each run had 16 structured reasoning cases and 20 tool cases, including four follow-ups. Proposed tool calls were scored against expected actions and supplied observations. No external operation is timed. The original ceilings were 640 completion tokens on a reasoning case and 448 per tool turn.

The harness stopped each case at its first failed step. V1 therefore has 39 recorded requests on each system. Runtime and v2 each have 40. The latter two also have the same aggregate prompt count of 22,024 per host. The clock covers the recorded requests. Unlogged attempts, model loading and real tool execution are outside the measure.

## 4. Cost beside correctness

| System and release | Pass / 36 | Output tokens | Seconds | Tokens per pass |
| --- | --- | --- | --- | --- |
| Windows Runtime | 16 | 6,318 | 1,318.436 | 394.9 |
| Windows v1 | 19 | 3,920 | 997.561 | 206.3 |
| Windows v2 | 28 | 1,845 | 596.779 | 65.9 |
| Kaggle Runtime | 19 | 5,806 | 307.934 | 305.6 |
| Kaggle v1 | 18 | 6,387 | 205.783 | 354.8 |
| Kaggle v2 | 27 | 2,192 | 98.363 | 81.2 |

Tokens per pass divides all generated tokens, including those spent on failures, by the number of passes. The Windows reduction from Runtime to v2 is 83.3% on this measure. The corresponding Kaggle reduction is 73.4%. V1 on Kaggle uses more output than Runtime yet finishes sooner. Tokens alone do not explain elapsed time.

## 5. Comparing every recorded budget

The curves change only when the allowance crosses the cost of a success. Checking zero and every distinct cost therefore proves the ordering for all nonnegative allowances on these records. Equivalently, sort the costs of successful responses. Compare the first success with the first success, the second with the second, and so on. A release leads everywhere if it has at least as many successes and every matched rank costs no more.

On Windows the largest v2 lead over Runtime is 13 correct cases, first reached at 73 tokens. On Kaggle the largest lead is 10, first reached at 103 tokens. These thresholds were found by examining the curves. They would need a separate study before use as default settings.

Elapsed time is a stricter test of the claim. The Runtime comparison still holds across the full range. Against v1 on Windows, v2 trails by one from 3.656 seconds up to but excluding 4.063 seconds. V1 completes project_kind first. At 4.063 seconds v2 catches up. A claim of universal time dominance across releases would overlook this interval.

For any distribution of allowances shared across equally weighted tasks, pointwise dominance implies at least as many expected successes by averaging the curves. A workload that gives different tasks different weights can reverse this comparison. The curves can also order models that solve different individual questions.

## 6. Where the savings come from

The reasoning group accounts for 4,281 of 4,473 saved completion tokens on Windows and 3,409 of 3,614 on Kaggle. In contrast, the tool group moves from 14 to 19 passes on Windows while saving 192 tokens. On Kaggle the tool count moves from 15 to 19 while saving 205. For this suite the largest output savings and the strongest tool performance arise in different groups.

## 7. Three sensitivity checks

First, restrict attention to cases that both Runtime and v2 passed. This is a selected subset, useful for asking whether shorter responses occur even when both versions succeed.

| Common successes | n | Runtime tokens | V2 tokens | V2 lower / equal / higher |
| --- | --- | --- | --- | --- |
| Windows | 16 | 974 | 757 | 7 / 9 / 0 |
| Kaggle | 17 | 1,026 | 799 | 6 / 11 / 0 |

Second, remove any one case. The remaining Windows saving ranges from 3,848 to 4,502 tokens. The Kaggle range is 3,210 to 3,643. Third, remove every pair in which either model reports a length stop. The remaining 34 Windows pairs save 3,452 tokens and the 35 Kaggle pairs save 3,274. A small number of capped generations cannot explain the aggregate result.

## 8. Interpretation

The most useful next experiment would assign previously unseen requests to alternating model orders with warm-up, identical host state and repeated measurements. A new evaluation should record retries, time to first token, energy and total user wait. The observed time reductions of 54.7% and 68.1% apply to the recorded sequences and carry no throughput guarantee. This distinction matters when connecting model-level evaluation [4] to serving objectives [5].

## References

1. [Hussain, S. B. When should a local model stop calling tools? Archived suite, labels and timings.](https://github.com/ResearchForumOnline/research/tree/da7434c641da16f7f4307cca5a0308a05d2829c1/artifacts/talktoai-qwen4-paired-evaluation-1.0/)

2. [Hussain, S. B. TalkToAi Qwen4 Research v2. Model card and release.](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-v2-GGUF)

3. [Hussain, S. B. Evidence and Computation, study 09. Zenodo, 2026.](https://doi.org/10.5281/zenodo.25147338)

4. [Liang et al. Holistic Evaluation of Language Models. 2022.](https://arxiv.org/abs/2211.09110)

5. [Zhong et al. DistServe. Goodput-optimised language model serving. 2024.](https://arxiv.org/abs/2401.09670)

---

AI-assisted working paper. Shafaet Brady Hussain developed the releases. An AI assistant designed the analyses, ran the tests and drafted the manuscripts. These results have not been independently replicated.
