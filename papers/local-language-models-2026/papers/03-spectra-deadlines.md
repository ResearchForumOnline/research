# When does a slower local model earn its wait?

*Deadline coverage, complementary errors and timeouts in Spectra8 and TalkToAiZERO*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 03 · v1.0 · CC BY 4.0

[PDF](../pdf/03-spectra-deadlines.pdf) · [Reproduction](../analyse.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

Two July 2026 OpenZero snapshots contain 190 score rows, 60 of which appear in both files. Reconstructing the 130 distinct model-task observations gives a matched ten-question panel for 13 served aliases. Spectra8 records the most passes, nine, yet only five arrive within 20 seconds. Gemma3 records eight within five seconds. TalkToAiZERO solves the one task that Spectra8 misses and belongs to the least time-consuming pair whose archived correct answers cover all ten questions. A separate ZeroThink follow-up contains six timeout records that account for 71.5% of elapsed time. These observations support measuring coverage by deadline, keeping route failures visible and reporting the overlap of archived score files.

## 1. Two superficially similar questions

A researcher asking which model solved the most of a small test may prefer a different system from a user who needs a correct response in five seconds. A third question arises for an agent that can ask a second model. Does that model tend to fail on the same inputs as the first?

The July OpenZero archive [1,2] permits a small reconstruction of these questions. It includes TalkToAiZERO and Spectra8 as well as several earlier variants that had trouble following the serving template. The original reports attribute these data to the OpenZero CPU route using Ollama, temperature zero and a request limit of 64 generated tokens. Correctness here means the original pass field under that route's exact or contains check. No earlier reply is reinterpreted using a new answer key.

## 2. Detecting duplicated observations

We compare the two source CSVs after parsing quoted fields, including multiline answers. For a duplicate, the model, question identifier, category, verdict, printed elapsed time, HTTP code and response must all agree. All 60 shared rows match on every field. The retained public table omits response text and assigns each row a source flag. Each of the 13 aliases occurs exactly once for every question.

## 3. Why combining snapshots changes the apparent result

The first release contains 80 rows, the extension 110. Their intersection contributes 43 successes across 60 rows. Direct concatenation therefore gives 98 successes in 190 rows, or 51.6%. Counting each observation once gives 55 in 130, or 42.3%. This nine-point difference is a property of the mixture of aliases. Neither pooled rate describes a single model.

| Snapshot membership | Unique rows | Interpretation |
| --- | --- | --- |
| Only first | 20 | Two additional Gemma4 aliases |
| Both files | 60 | Six shared sets of ten answers |
| Only extension | 50 | Five extra served aliases |
| Combined once | 130 | Thirteen sets of ten answers |

The unit of analysis is a served alias paired with a task. Model names alone cannot establish identical quantisation, backend settings or file contents across dates. The older releases [4,5] remain traceable through their model cards and the July reports.

## 4. Correct responses by deadline

For each alias, count the successful replies whose recorded elapsed times lie at or below a common deadline. A reply one millisecond late earns no credit at that threshold. The deadline is applied separately to each request. No replay attempts to cancel a running model.

| Alias | At 5 s | At 10 s | At 20 s | Full | Total s |
| --- | --- | --- | --- | --- | --- |
| Qwen2.5 1.5B | 7 | 7 | 7 | 7 | 12.360 |
| TalkToAiZERO Q6 | 7 | 7 | 7 | 7 | 40.963 |
| Gemma3 12B | 8 | 8 | 8 | 8 | 57.479 |
| Hermes3 8B | 5 | 7 | 7 | 8 | 75.047 |
| Spectra8 Q8 | 0 | 2 | 5 | 9 | 150.350 |

The table selects five rows for interpretation. The downloadable data and script retain all 13, including configurations with no credited answers. Total time includes failures. No correction is made for model loading, cache state or run order.

## 5. A change of winner at 23.432 seconds

Qwen2.5 1.5B first reaches six timely successes at 0.966 seconds. Qwen2.5 3B first reaches seven at 1.376 seconds. Gemma3 first achieves eight at 4.139 seconds. Spectra8 reaches nine at 23.432 seconds. These are breakpoints in ten archived tasks per alias. A later request could fall anywhere relative to them.

A second criterion is whether any competing alias reaches at least the same full score using no more total time, with a strict gain on at least one dimension. Exactly three aliases remain undominated by this rule. They are Qwen2.5 1.5B, Gemma3 and Spectra8. TalkToAiZERO lies outside this set. Yet excluding it before a two-model study would remove a useful partner.

## 6. A complementary older model

Spectra8 and TalkToAiZERO share six successes. Spectra8 alone passes math_001, math_004 and logic_002. TalkToAiZERO alone passes logic_001. Their union covers all ten. More generally, two correct-answer sets A and B cover the full suite exactly when no task lies in both of their failure sets. This identity makes it possible to inspect all 78 unordered pairs without running a third model.

## 7. What a perfect union costs

Five pairs cover all ten questions. The table reports the three smallest sums of recorded elapsed time among those pairs. The time is what the two recorded sequences add up to. It excludes the costs of switching models, comparing replies and deciding which answer to trust.

| Pair | Time for both sequences | Union |
| --- | --- | --- |
| TalkToAiZERO and Hermes3 | 116.010 s | 10 / 10 |
| Gemma3 and Hermes3 | 132.526 s | 10 / 10 |
| TalkToAiZERO and Spectra8 | 191.313 s | 10 / 10 |

The first pair uses 34.340 fewer recorded seconds than Spectra8 alone. This is an oracle upper bound because it uses the answer key to identify whether at least one response is correct. A practical routing method [6] must choose without that information. A prospective trial should freeze a router on separate questions, include a rejection option and charge both queries whenever both are made.

## 8. A second route with a different suite

The 9 July ZeroThink Spectra8 follow-up [3] has ten different task identifiers and different prompts. Four requests return a successful application status and three of those pass. Six application errors report timeouts even though the HTTP status is 200. The six consume 541.518 of 757.026 seconds. The observed service score factors exactly as

> `3/10 = (4/10 with successful status) x (3/4 correct given successful status).`

The second factor is selected by which requests finished. It cannot estimate the accuracy of the six missing replies. If those could be completed while fixing the other four outcomes, the total could range from three to nine. Comparing the July 8 and 9 totals as a measured change in model quality would confound route, task content and timing policy. A clean follow-up needs the same GGUF digest, task texts, scoring rules and host conditions across both routes.

## References

1. [Hussain, S. B. Shafire and OpenZero local benchmark snapshot. 8 July 2026.](https://github.com/ResearchForumOnline/research/blob/da7434c641da16f7f4307cca5a0308a05d2829c1/papers/shafire-openzero-local-benchmark-2026-07-08.md)

2. [Hussain, S. B. Spectra8, TalkToAiQ and SpectraMind OpenZero benchmark. 8 July 2026.](https://github.com/ResearchForumOnline/research/blob/da7434c641da16f7f4307cca5a0308a05d2829c1/papers/spectra-talktoaiq-openzero-benchmark-2026-07-08.md)

3. [Hussain, S. B. ZeroThink authenticated intelligence benchmark. 9 July 2026.](https://github.com/ResearchForumOnline/research/blob/da7434c641da16f7f4307cca5a0308a05d2829c1/papers/zerothink-authenticated-intelligence-benchmark-2026-07-09.md)

4. [Hussain, S. B. Spectra8 model card.](https://huggingface.co/shafire/Spectra8)

5. [Hussain, S. B. TalkToAiZERO model card.](https://huggingface.co/shafire/talktoaiZERO)

6. [Chen, Zaharia and Zou. FrugalGPT. 2023.](https://arxiv.org/abs/2305.05176)

---

AI-assisted working paper. Shafaet Brady Hussain developed the releases. An AI assistant designed the analyses, ran the tests and drafted the manuscripts. These results have not been independently replicated.
