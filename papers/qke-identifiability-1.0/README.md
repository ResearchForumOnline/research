# Can a response curve identify Q in the Quantum Key Equation?

**Shafaet Brady Hussain** · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544)

Independent working paper · 15 December 2026 · Version 1.0 · [DOI 10.5281/zenodo.25245604](https://doi.org/10.5281/zenodo.25245604)

[Read the PDF](qke-identifiability-1.0.pdf) · [Download the paper and replication package](https://zenodo.org/records/25245604) · [Code and tables](../../artifacts/qke-identifiability-1.0/)

### Abstract

How much can a perfect measurement tell us about a model? In the 2024 Quantum Key Equation, three positive parameters enter through just two products. I prove that an entire family of parameter triples produces one response curve. For a normalized version, two Taylor coefficients recover both products exactly. This also proves there are no other ambiguities among the three parameters in that version.

On a grid of 512 triples I find 422 distinct curves and 112 pairs of settings that no observation of the curve can distinguish. Doubling the unknown parameter leaves all 112 pairs intact. A known additive shift separates them, but a 2% shift can fail completely with just 1% error in each slope measurement.

### One curve, two explanations

Set the parameters (Q, η, θ) to (1, 4, 6). Now double Q and halve the other two. The output stays the same at every input. Double Q alone and the curve changes. The distinction matters when a fitted value of Q is being interpreted as a property of the underlying system.

> F(x) = log(1 + ηQx) · [x + exp(−θQx²)]

![Two parameter triples share a response curve and a third separates](figure-1.svg)

*Figure 1. The normalized response for (1, 4, 6) and (2, 2, 3) coincides. The control (2, 4, 6) separates. Points are synthetic, with 65 equally spaced inputs from 0 to 2. The [curve data](../../artifacts/qke-identifiability-1.0/curves.csv) preserve both coincident series.*

## 1. What the curve determines

### The source equation

The [19 November 2024 Agent Zero manuscript, line 169](https://github.com/ResearchForumOnline/agentzero-the-real-q-strawberry/blob/1e786f0f21bfb8727da7e7d25d7483bbf8dc1962/research-paper-talktoai#L169) calls this the Quantum Key Equation (QKE). Write the two weighted delta terms as a fixed function h(x). Interpret log as the natural logarithm. The scalar response is

> F(x) = b₂ log(b₁ + ηQx) exp(λx) [x + h(x) + γ exp(−θQx²)].

Treat Q, η and θ as unknown positive constants across observations. All other terms are fixed and independent of those three constants. Work where the expression is defined. If Q is supplied as a known input, the estimation problem changes. The paper studies the case in which Q must be inferred.

### Proposition 1. An exact symmetry

Let a = ηQ and b = θQ. For any c > 0, replace (Q, η, θ) by (cQ, η/c, θ/c). Substitution leaves a and b invariant, so it leaves every term of F invariant. This supplies a continuum of indistinguishable triples, even with noiseless observations at every x. Taking c arbitrarily close to one also rules out local uniqueness.

The same substitution applies to the displayed decision equation Z at line 147 when its other terms stay fixed. It does not extend by inspection to the expression C at line 179, which contains a separate Q² term. For example, take x = y = Z = 0, b₁ = 1, α = 1 and omit the last delta term. Then C = Q². A rescaling changes this observable.

### Proposition 2. The ambiguity is exact in the normalized model

Set b₁ = b₂ = γ = 1, λ = 0 and h = 0. Assume the curve is known on a right neighbourhood of zero. If fₖ denotes the coefficient of x to power k, multiplication of the series gives

> log(1 + ax) = ax − a²x²/2 + a³x³/3 + O(x⁴)<br>
> x + exp(−bx²) = 1 + x − bx² + O(x⁴)<br>
> f₁ = a,     f₂ = a − a²/2,     f₃ = a³/3 − a²/2 − ab.

Thus a = f₁ and b = a²/3 − a/2 − f₃/a. Equality of curves implies equality of the two products. Conversely, equal products give identical curves by substitution. Any two such triples differ by the scale factor c equal to the ratio of their Q values. This proves necessity as well as sufficiency for the normalized family. The inverse requires a nonzero slope.

## 2. A finite test of experimental design

### Counting curves without rounding

Let Q, η and θ independently take the integers 1 through 8. Group the 512 triples by the exact pair (a, b). Proposition 2 makes this a count of whole response curves. As an independent check on each group, its possible values of Q are exactly the common divisors of a and b between 1 and 8 for which both quotients are at most 8.

For example, a = b = 6 permits Q = 1, 2, 3 or 6. These four triples alone account for six unordered indistinguishable pairs. A singleton on this grid can still lie on an infinite continuum if the integer constraint is removed.

| Available observations | Classes | Unique triples | Ambiguous | Pairs |
| --- | ---: | ---: | ---: | ---: |
| Original curve | 422 | 350 | 162 | 112 |
| Also slope after doubling Q | 422 | 350 | 162 | 112 |
| Also slope after adding 1 to Q | 512 | 512 | 0 | 0 |
| Curve and known η | 512 | 512 | 0 | 0 |
| Curve and known θ | 512 | 512 | 0 | 0 |

*Table 1. Each row starts with the same 512 triples. A pair is an unordered pair of distinct triples with identical observations. The intervention can move Q beyond the starting grid. [Design results](../../artifacts/qke-identifiability-1.0/designs.csv) and [all classes](../../artifacts/qke-identifiability-1.0/classes.csv) are included.*

### What a second experiment has to change

Repeating a measurement at a known multiple kQ gives the products ka and kb. The first curve already determines them. Even observing the entire second curve for every positive k cannot select a member of the original family.

Suppose instead that one can add a known d > 0 to Q, leaving η and θ fixed. Denote the second slope at zero by a′. Then a′ − a = ηd and

> Q = da/(a′ − a),     η = (a′ − a)/d,     θ = b/Q.

Only the two slopes are needed for Q and η. Recovering θ also requires information about b. In practice a calibrated shift might be unavailable. If η or θ is independently measured, the corresponding product already gives Q. If neither route is possible, report a and b. Choosing Q = 1 for convenience fixes a coordinate, with no evidence that the latent value equals one.

## 3. How much error can the shift tolerate?

### A sharp bound

Write r = d/Q. Suppose the slopes a and a′ = a(1 + r) have relative errors u and v, each bounded in magnitude by ε, with 0 < ε < 1. Treat d as exact. Let R be the reconstructed Q divided by the true Q. Then

> R = r(1 + u) / [r + (1 + r)v − u].

The smallest possible denominator is r − (2 + r)ε. If r ≤ 2ε/(1 − ε), the permitted measurements can coincide. The ratio then has no finite worst-case error bound. Above this threshold the ratio increases with u and decreases with v. The maximum absolute relative error is attained at u = ε and v = −ε, since the opposite corner has a larger denominator.

> max |R − 1| = 2ε(1 + r) / [r − (2 + r)ε].

| Shift relative to Q | Least denominator | Worst relative error |
| --- | ---: | ---: |
| 2% | −0.0002 | Unbounded |
| 2.5% | 0.00475 | 431.58% |
| 5% | 0.0295 | 71.19% |
| 10% | 0.079 | 27.85% |
| 25% | 0.2275 | 10.99% |
| 100% | 0.97 | 4.12% |

*Table 2. Each slope can differ from its true value by 1%. These are adversarial error bounds for the inversion formula. No noise distribution is assumed. [Exact fractions and all eight shifts](../../artifacts/qke-identifiability-1.0/conditioning.csv).*

### A design rule and a control

At 1% slope error, requiring a worst-case error of at most 10% in Q gives 0.02(1 + r) ≤ 0.1(0.99r − 0.02), or r ≥ 22/79, about 27.85%. If only an upper bound U on Q is known, d ≥ 22U/79 suffices under these assumptions.

Common calibration error behaves differently. When u = v, the same factor multiplies both slopes and cancels from the ratio. Uncertainty about the difference between the two errors matters more here than their individual sizes. The bound applies to errors in supplied slopes. It gives no guarantee for slopes estimated from noisy samples of F.

## 4. Interpretation and reproducibility

### What could change the conclusion?

The original equation supplies a mathematical expression. The interventions in this paper are hypothetical. No physical implementation, training run or mechanism for adding d is assumed. The name of the equation carries no evidence of a quantum process or performance advantage.

The normalized model imposes a checkable constraint even before a second experiment. Its quadratic coefficient must equal the linear coefficient minus half its square. A measured curve with f₁ = 2 and f₂ = 1 violates this condition because the model requires f₂ = 0. A failed check would challenge the normalization or measurement model. A successful check would leave Q unresolved.

The distinction between finding a symmetry and proving identifiability is central to the [scaling method of Castro and de Boer](https://doi.org/10.1371/journal.pcbi.1008248) and the [limitations discussed by Villaverde and Massonis](https://doi.org/10.1371/journal.pcbi.1009032). Here the positive result follows from an explicit inverse. It is restricted to the normalized response. With γ = 0, for example, b disappears altogether.

### Reproduction

Run **python check.py** inside the [replication directory](https://github.com/ResearchForumOnline/research/tree/main/artifacts/qke-identifiability-1.0) using Python 3.10 or later. No external packages or network access are required. The script regenerates the tables in memory and compares them with all four archived CSV files. The grid, coefficient inversion and error bounds use rational arithmetic. Only the plotted response uses floating-point arithmetic.

The script can independently check the bytes of the historical manuscript with **python check.py --source FILE**. The [source manifest](../../artifacts/qke-identifiability-1.0/README.md) records the commit and checksum. The source contains no observations used as measurements in this study.

### References and declarations

[1. Hussain, S. B. (2024). Agent Zero, research-paper-talktoai, lines 145–179.](https://github.com/ResearchForumOnline/agentzero-the-real-q-strawberry/blob/1e786f0f21bfb8727da7e7d25d7483bbf8dc1962/research-paper-talktoai#L145-L179)

[2. Castro, M. and de Boer, R. J. (2020). Testing structural identifiability by a simple scaling method. PLOS Computational Biology 16, e1008248.](https://doi.org/10.1371/journal.pcbi.1008248)

[3. Villaverde, A. F. and Massonis, G. (2021). On testing structural identifiability by a simple scaling method. PLOS Computational Biology 17, e1009032.](https://doi.org/10.1371/journal.pcbi.1009032)

*The author proposed the source equation. AI-assisted drafts prompted this investigation. OpenAI Codex developed the analysis, software and manuscript with the author's direction. This working paper has not undergone independent peer review. Original text and figures are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is MIT licensed.*
