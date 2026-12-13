# Which local model successes travel across hosts?

*Intersection, oracle coverage and case substitution on 36 tasks*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 09 · v1.0 · CC BY 4.0

[PDF](../pdf/09-portable-coverage.pdf) · [Reproduction](../checks.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

The same local language model can succeed on different questions on different machines. How many tasks survive a change of host? Reanalysing 216 saved task outcomes gives 26 of 36 strict successes on both hosts for TalkToAi Research v2. The union of all four earlier reference runs covers 24. The difference of two hides six additional cases and four cases outside the new intersection. Separating tool tasks from reasoning reveals that the net advantage in this deliberately asymmetric comparison comes entirely from the tool group. A cost-sensitive rule identifies when the apparent improvement reverses.

## 1. Evidence and scope

The source evaluation [1] used Windows with Vulkan and a Linux Kaggle system with CUDA. Each ran the same 16 reasoning and 20 tool tasks on Runtime, Research v1 and Research v2. A case passed only when every required step conformed to its prescribed representation. Tool responses in the suite were simulated. The recorded outcomes establish compliance with that harness.

Runtime used the TalkToAi template with the source weights. V1 used a rank-four adaptation. V2 continued from v1 with a rank-eight update to 1,720,320 trainable parameters. The frozen suite preceded this continuation. Neither the original release selection nor this retrospective analysis isolates an individual training example's causal effect.

## 2. An asymmetric comparison

For a model m let W_m and K_m be its passing case sets on the two hosts. Define robust coverage R_m as their intersection and attainable coverage U_m as their union. Compare the candidate's intersection C with B, the union of the two earlier models' unions. B represents an oracle that can select any successful earlier recorded answer after seeing the verdict. It is unavailable to an ordinary user.

The comparison is intentionally demanding. It asks whether the candidate's observed two-host coverage exceeds the most favourable coverage assembled from the earlier records. It makes no assertion about all machines, all seeds or repeated execution.

## 3. Intersection and union

| Model | Both | Either | Only one | Neither |
| --- | --- | --- | --- | --- |
| Runtime | 16 | 19 | 3 | 17 |
| Research v1 | 16 | 21 | 5 | 15 |
| Research v2 | 26 | 29 | 3 | 7 |

V2 passes ten more distinct cases on both machines than either prior model. Its disagreement count equals Runtime's. Greater coverage here reflects which outcomes became successful, rather than a universal reduction in disagreement.

| Group | Earlier union B | V2 both C | Shared | C only | B only |
| --- | --- | --- | --- | --- | --- |
| Tools | 17 | 19 | 16 | 3 | 1 |
| Reasoning | 7 | 7 | 4 | 3 | 3 |
| All | 24 | 26 | 20 | 6 | 4 |

The net change is two. The symmetric difference has size ten. Reporting only totals would conceal a change in case membership affecting 27.8% of the suite.

## 4. Inspecting the changed cases

The three tool additions are fetch_then_count, known_result and unseen_result. They require using a supplied read result, returning an already available total and producing a bare null when completion is unobserved. In the saved records, several earlier answers contain the relevant value in prose or an object. Strict success in those cases measures whether software can consume the output as requested.

The one tool case outside C is conditional_save. The candidate omitted a final full stop in proposed file content. The instruction was ambiguous about whether the punctuation belonged to the literal. Preserve the original scoring rule for comparability and delimit exact content explicitly in future suites.

Reasoning additions are sensor_lag, relay and revision. The opposing cases are lamps, queue and rate_switch. Two of those passed on one v2 host. Thus absence from the intersection must not be interpreted as failure everywhere.

## 5. A decision rule for different error costs

Suppose each of the six additions has unit value and missing any of the four earlier-only cases costs c. The incremental value of the candidate intersection relative to the reference oracle is

> `V(c) = 6 − 4c.`

The sign changes at c = 1.5. If the single lost tool case is mandatory, no aggregate score compensates for it. If every tool case is weighted equally within its group, the tool-only threshold is three. The reasoning-only threshold is one. These are explicit preference assumptions, not learned costs.

A practical alternative is to mark a small set of mandatory tasks before training, then compare robust coverage on the rest. A regression report should list transitions by case, distinguish malformed from substantively incorrect responses, and reserve a separate test for executed actions [2].

## 6. Limits and reproduction

This is a secondary analysis of one selected release and a fixed case bank. The 216 cells are repeated observations on 36 questions. There is no new model run. Strict parser conformity and cognitive reasoning should be reported separately. In the earlier paper, flexible extraction reduced the reasoning gap with Runtime to zero on Kaggle. Stronger conclusions require fresh tasks and repeated seeds.

The included paired.csv gives the six binary verdicts for each named case, in model order with Windows followed by Kaggle. Section 09 of checks.py reconstructs both coverage tables and names every asymmetric transition. The source archive [3] includes visible responses and the original scoring procedure, so a reader can audit the reduction before changing the scoring policy.

## References

1. [Hussain, S. B. When should a local model stop calling tools? (12 December 2026).](https://github.com/ResearchForumOnline/research/blob/8408b42c7b0d193b75b11fbc187ec6053bca1851/papers/talktoai-qwen4-paired-evaluation-1.0.md)

2. [Yao et al. ReAct. Synergizing Reasoning and Acting in Language Models.](https://arxiv.org/abs/2210.03629)

3. [Hussain, S. B. Original paired evaluation archive and scoring code.](https://github.com/ResearchForumOnline/research/tree/8408b42c7b0d193b75b11fbc187ec6053bca1851/artifacts/talktoai-qwen4-paired-evaluation-1.0)

---

Working paper. Shafaet Brady Hussain develops the systems studied. AI assisted source recovery, derivations, programming, analysis and drafting. No independent validation is claimed.
