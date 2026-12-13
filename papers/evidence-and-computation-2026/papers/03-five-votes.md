# How much can five agents agree on?

*Sharp majority bounds from two moments of correctness*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 03 · v1.0 · CC BY 4.0

[PDF](../pdf/03-five-votes.pdf) · [Reproduction](../checks.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

Five proposed answers are often treated as five independent chances to get a question right. With individual correctness 0.70, independence gives a majority success probability of 0.83692. How much does the estimate change if only individual accuracy and pairwise correlation are known? For exchangeable binary correctness indicators, a six-variable linear programme gives sharp bounds. At zero correlation the full range is 0.70 to 0.98. At correlation one quarter it widens to 0.525 to 0.91. Explicit distributions attain both ends. An evaluation that retains counts per question can resolve an ambiguity that a pairwise diversity score cannot.

## 1. The design question

The ZeroThink architecture describes five reasoning paths and a final synthesiser [1]. Some implementations may use critiques, evidence or a separate adjudicator. This paper studies a simpler decision rule that can serve as a control. For a question with a binary answer, take the majority of five binary responses. Then majority correctness is equivalent to at least three correct responses.

This simplification matters. With free text, wrong responses can split among several alternatives. Sampling paths from the same model can also leave them dependent. Existing work on classifier fusion [2] and reasoning-path aggregation [3] motivates measuring that dependence explicitly.

## 2. What the first two moments constrain

Let X_i indicate correctness. Assume exchangeability, common mean p strictly between zero and one, and common off-diagonal correlation r. Let K be the sum of the five indicators and w_k the probability of K = k. Summing the five marginal means and the twenty ordered products gives

> `Σ w_k = 1     Σ k w_k = 5p`

> `Σ k(k−1) w_k = 20 [p² + r p(1−p)].`

For any nonnegative weights satisfying these equations, sample K and then choose a uniform K-subset of the five positions to be correct. This realises exactly the stated moments. Thus the optimisation below has no relaxation gap.

## 3. Obtaining sharp endpoints

The target is w_3 + w_4 + w_5. The feasible weights form a compact convex polytope when feasible. A vertex can have at most three positive entries. Otherwise the corresponding columns of the three-row constraint matrix are linearly dependent. A sufficiently small displacement in either direction along the dependence leaves all masses nonnegative and preserves the moments, contradicting extremality.

Hence twenty triples suffice. Write m for E[K] and s for E[K²]. For a candidate support {i,j,k}, take the expectation of (K−j)(K−k). Only the mass at i contributes. Therefore

> `w_i = [s − (j+k)m + jk] / [(i−j)(i−k)].`

Compute the other entries cyclically. Reject negative masses. Zero masses allow smaller supports to appear. The smallest and largest surviving objectives are achievable, and mixtures interpolate continuously between them. The accompanying program uses rational arithmetic throughout.

## 4. Bounds at 70% individual correctness

| Pair correlation | Lowest majority | Highest majority | Width |
| --- | --- | --- | --- |
| 0 | 70.0% | 98.0% | 28.0 points |
| 0.25 | 52.5% | 91.0% | 38.5 points |
| 0.50 | 56.0% | 84.0% | 28.0 points |
| 1 | 70.0% | 70.0% | 0 points |

For the zero-correlation lower endpoint put masses 0.30, 0.60 and 0.10 at K equal to 2, 4 and 5. For the upper endpoint put 0.02, 0.70 and 0.28 at 0, 3 and 5. Each has mean 3.5 and second factorial moment 9.8. Any two correctness indicators are independent in both examples. The full five-way laws differ.

## 5. Why an independent baseline can mislead

Independence imposes the entire binomial distribution. It yields

> `10p³(1−p)² + 5p⁴(1−p) + p⁵.`

At p = 0.70 the result is 0.83692. In the lower zero-correlation construction every failure has exactly two correct votes. In the upper construction almost every winning question has either three or five correct votes. The same first two moments allow fundamentally different amounts of mass on either side of the threshold.

At r = 0.25 a lower-end witness assigns mass 19/40 to two correct votes, 3/40 to four and 9/20 to five. It makes the majority worse than a single agent. An upper-end witness places 9/100 at zero, 21/40 at three and 77/200 at five. Under that law the majority improves accuracy by 21 percentage points.

## 6. An experiment that would distinguish the laws

Freeze a binary question bank and record all five responses before exposing any path to another. Keep the full histogram of K, the identity of each path, the final synthesiser decision and a separate abstention flag. Compare single-path, majority and synthesiser performance on the same questions. Estimate uncertainty by resampling questions or task families, never treating the five answers as five independent questions.

The vertex bounds are exact for the assumed moment model. They do not measure the performance of a deployed ZeroThink service. Unequal path abilities call for checking role-specific rates. With known averages the histogram still determines the majority, but a common pairwise correlation no longer describes all role effects.

## Reproduction

Run checks.py, section 03. The output includes extremal supports and all nonzero masses as fractions.

## References

1. [Hussain, S. B. ZeroThink Architecture. Five-path design.](https://zenodo.org/records/18305187)

2. [Kuncheva, Whitaker and Shipp. Limits on the Majority Vote Accuracy in Classifier Fusion.](https://lucykuncheva.co.uk/papers/lkpaa.pdf)

3. [Wang et al. Self-Consistency Improves Chain of Thought Reasoning in Language Models.](https://arxiv.org/abs/2203.11171)

---

Working paper. Shafaet Brady Hussain develops the systems studied. AI assisted source recovery, derivations, programming, analysis and drafting. No independent validation is claimed.
