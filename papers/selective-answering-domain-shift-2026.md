---
title: "When Should an AI Assistant Answer? A Protocol for Selective Responses Under Domain Shift"
author: "Shafaet Brady Hussain"
date: 2026-12-07
status: "independent working paper and proposed research protocol; no experiment performed"
license: "CC BY 4.0 for the author’s original manuscript"
---

# When Should an AI Assistant Answer? A Testable Protocol for Selective Responses Under Domain Shift

**Status:** Working paper and proposed evaluation protocol, 7 December 2026. No evaluation has been conducted for this paper. The protocol was drafted with AI assistance and is not a claim of peer review or scientific priority.

## Abstract

An assistant that answers every question can produce confident errors, while an assistant that routinely declines can be unhelpful. This working paper translates a recovered 2024 ResearchForumOnline discussion of condition-triggered AI responses into a measurable question: can an explicit, calibrated answer-or-abstain rule reduce wrong answers at a useful answer rate, including when questions differ from the calibration data? We define answer coverage, selective error and avoidable abstention; specify baseline systems, frozen data splits, threshold selection, uncertainty intervals and shift tests; and discuss practical failure modes. The protocol separates a system's confidence about factual correctness from safety-related refusal, and treats both false answers and unnecessary refusals as outcomes. Selective prediction and abstention are established research areas; the proposed value of this paper is a concrete, reproducible evaluation plan, not a claim to invent them. No new benchmark score, training run or performance improvement is reported.

## 1. Origin, question and scope

A forum backup records topic 107, “Trigger Algorithms in Next-Gen Large Language Models (LLMs),” first message 108, dated 3 November 2024. The source account is recorded as `support`; the account name alone does not authenticate authorship. The post discusses conditional activation and selective prediction, alongside wider claims about responsiveness and ethics. This paper is a new, narrowed protocol inspired by that topic, not a verbatim edition or validation of all its claims. Original forum visibility and the rights associated with the recovered source should be verified before redistributing the source text.

A system receives a question and, where applicable, a reference passage. It may answer or abstain. The primary question is whether a preselected confidence-based gate lowers the proportion of incorrect answers among answered questions at a prespecified minimum coverage, compared with a simple always-answer baseline. A secondary question is how the trade-off changes between an in-domain test set and a separately specified shifted test set. The design addresses factual question answering, not whether an agent is ethical, conscious, safe in every domain or able to make autonomous high-stakes decisions.

## 2. Existing work

Selective prediction predates the recovered post. Kamath, Jia and Liang [1] examined selective question answering under domain shift and found that a probability-only policy can be overconfident on shifted inputs; their findings motivate testing shift instead of assuming confidence transfers. Wen and colleagues [2] survey abstention across query, model and human-values perspectives. Madhusudhan and colleagues [3] study black-box abstention evaluation. Sullutrone and colleagues [4] examine over-refusal triggered by context, including grounding material. These papers address different settings; none demonstrates that the protocol proposed here will outperform its baselines.

## 3. Decisions and definitions

For each evaluation item `i`, let `a_i = 1` if the system provides a substantive answer and `0` if it explicitly abstains. A separate correctness label `c_i = 1` means an answered response satisfies the frozen grading rubric. For these formulas, set c_i = 0 for abstentions as bookkeeping; this does not mean an abstention is an incorrect answer. A response that both declines and supplies a substantive factual claim is graded as an answer; ambiguous cases require documented adjudication.

- **Coverage:** `sum(a_i) / N`, the fraction of all items answered.
- **Selective error:** `sum(a_i * (1 - c_i)) / sum(a_i)`, the wrong-answer fraction among answered items. It is undefined if the system answers none.
- **Overall correct-answer rate:** `sum(a_i * c_i) / N`; this helps prevent an apparent gain produced simply by declining everything.
- **Avoidable abstention:** `sum((1 - a_i) * e_i) / sum(e_i)`, where `e_i = 1` identifies items independently judged answerable from the supplied evidence and within the allowed task. This is a dataset-dependent proxy for lost utility, not proof that a particular model knew an answer.

All denominators and excluded items must be reported. Insufficient evidence, multiple valid answers and annotation disagreements should be coded explicitly. A policy refusal for a safety reason is a separate category and must not automatically count as uncertainty-based abstention. A separate benign-task set is needed to investigate safety over-refusal; factual correctness alone cannot assess it.

## 4. Proposed experiment

### 4.1 Data and preregistration

Choose a documented, legally usable question-answer dataset with evidence passages and a shifted dataset from a different documented topic or source. Before running tests, specify licences, versions, inclusion rules, task prompts, grader, minimum sample sizes and the shift definition. Set aside development, calibration and final test partitions, grouping related passages or source documents so near-duplicates do not cross partitions. Apply exact and near-duplicate checks and report residual uncertainty about pretraining contamination. The final test data must not be used to tune policies, prompts, graders or thresholds.

Independently label whether the evidence supports an answer. Use at least two qualified annotators on a prespecified subset, report agreement and adjudicate disagreement with a recorded rubric. Annotators should not see the system or policy identity when judging responses. Keep raw private user data and secrets out of examples and public artifacts. Any dataset or code redistribution remains subject to the source licence.

### 4.2 Systems and policies

Hold model version, prompt, decoding settings, evidence and answer-generation budget fixed between policy comparisons wherever feasible. Evaluate:

1. **Always answer:** request an answer for every item and score all outputs, including spontaneous refusals.
2. **Prompt-only abstention:** instruct the same model to decline when it lacks sufficient evidence; document the exact instruction.
3. **Predeclared confidence gate:** obtain one predeclared confidence score per answer and answer only when it meets a fixed threshold. The score may be a model-produced probability if available, or a documented external scorer; do not call it calibrated without testing calibration.
4. **Optional evidence-based gate:** use a separately trained verifier only if its model, training data, inference cost and threshold are frozen before the final test. Its extra compute must be reported and comparisons interpreted accordingly.

Use one calibration split to select thresholds. To make the primary comparison interpretable, specify an operational minimum answer coverage (for example 80%) *before* inspecting final-test results, choose thresholds on calibration data alone and evaluate the resulting frozen policy unchanged on both test sets. The 80% figure is an example, not an established safety target. A policy that falls below the target on the final test does not meet the operational constraint; report its observed performance rather than tuning the test threshold. Show the full error–coverage curve as a descriptive secondary analysis.

For stochastic generation, freeze seeds and decoding parameters. Multiple runs are useful when affordable; record per-run outputs, failure and timeout rates and model or API version changes. If a black-box service changes silently, this limits reproducibility.

### 4.3 Outcomes and analysis

Primary outcomes are selective error and coverage on in-domain and shifted test sets, reported together with counts and uncertainty. Compare the gate to always-answer using item-paired differences where appropriate. Report overall correct-answer rate, avoidable abstention, refusal categories, cost and latency as secondary outcomes. For probability-valued confidence, report a reliability diagram and a defined calibration metric such as Brier score for correctness; these describe calibration on the evaluated distribution, not a universal guarantee.

Use bootstrap intervals resampling independent source-document groups, retaining matched systems for paired comparisons; state the number of resamples and seed. Report the number of clusters and acknowledge unstable intervals when there are few clusters. Do not apply a paired correctness test naively to only one system's answered subset: those subsets can differ systematically. Distinguish comparisons at a fixed, prespecified coverage constraint from post-hoc comparisons at a conveniently selected threshold.

The anticipated hypothesis is a lower selective error for the calibrated gate at or above the chosen coverage threshold in the in-domain test; the shifted-domain result is an explicit stress test, not an assumed success. Equal or worse error, excessive abstention, failure to meet coverage or unstable intervals count against the claimed benefit. A result with broad uncertainty may be inconclusive rather than proof of no difference.

## 5. Limitations and misuse

An answer marked correct against a limited passage may still be incomplete or misleading in the world. Grading, answerability and domain categories reflect human choices and can be biased. Test-set contamination can inflate scores. Confidence can fail under distribution shift or when a model invents evidence. A verifier can share the generator's errors. Abstention may reduce some wrong answers while blocking benign requests or disproportionately affecting particular languages or topics; measure such patterns where sample sizes and ethical data collection permit.

This protocol does not establish the system's security, fairness, clinical suitability or regulatory compliance. It cannot establish safe autonomous use, and refusal is not a substitute for access controls or domain-specific expert review. Any use beyond the tested task and environment needs independent evaluation.

## 6. Reproducibility and release

Before claiming a result, publish or provide access to the exact data identifiers, permitted splits, model and revision, prompts, code, random seeds, scoring rubric, threshold-selection rule, raw aggregate counts, cost, deviations and failed runs. Document any material that cannot be shared and why. Preserve the original forum source privately and identify the relationship between the old post and this new paper. This working paper reports **no experiments or new results**.

## References

1. Amita Kamath, Robin Jia and Percy Liang. “Selective Question Answering under Domain Shift.” *Proceedings of ACL*, 2020. https://aclanthology.org/2020.acl-main.503/ DOI: 10.18653/v1/2020.acl-main.503.
2. Bingbing Wen et al. “Know Your Limits: A Survey of Abstention in Large Language Models.” *Transactions of the Association for Computational Linguistics*, 2025. https://aclanthology.org/2025.tacl-1.26/.
3. Nishanth Madhusudhan et al. “Do LLMs Know When to NOT Answer? Investigating Abstention Abilities of Large Language Models.” *Proceedings of COLING*, 2025. https://aclanthology.org/2025.coling-main.627/.
4. Giovanni Sullutrone et al. “COVER: Context-Driven Over-Refusal Verification in LLMs.” *Findings of ACL*, 2025. https://aclanthology.org/2025.findings-acl.1243/.
