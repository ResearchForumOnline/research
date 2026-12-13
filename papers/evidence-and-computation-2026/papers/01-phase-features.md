# When does a phase feature help?

*Classical ridge classifiers on Iris and Wine*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 01 · v1.0 · CC BY 4.0

[PDF](../pdf/01-phase-features.pdf) · [Reproduction](../phase.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

A complex phase can be evaluated on an ordinary processor as two real coordinates. Does that representation improve supervised prediction? This study extracts phase and Gaussian attenuation from the early Agent Zero equations [1] and compares eight classifiers under identical outer partitions. On Iris the damped pair reaches 95.53% accuracy, 11.93 percentage points above linear ridge and 0.40 below a Gaussian kernel. On Wine the undamped pair reaches 98.88%, while damping loses 3.15 points relative to that pair. These are exploratory comparisons on two small tasks. The geometry gives a reason to expect different behaviour across datasets.

## 1. A testable part of an older expression

The 2024 Agent Zero text combined a complex phase, a Gaussian term, a logarithm and boundary symbols. A later version preserved the phase and envelope. To make a falsifiable comparison, take a real standardised measurement z and retain just the following map, with nonnegative damping a and frequency w.

> `f(z) = exp(−a z²) [cos(wz), sin(wz)]`

Concatenate these pairs across the d measurements and divide by the square root of d. In this study a is zero or one quarter. This is a new reduction of the source idea. No performance claim about the full historical expression follows from testing a component.

## 2. Geometry

The dot product for a single pair is

> `K(u,v) = exp(−a(u²+v²)) cos(w(u−v)).`

The cosine subtraction identity proves the equation. Any Gram matrix is positive semidefinite because it is a real feature matrix times its transpose. For a single coordinate the rank is at most two. For d coordinates the additive map has rank at most 2d. Equal joint shifts leave the undamped kernel unchanged. With damping, two measurements far from the training centre have little influence even if they agree.

## 3. Protocol

Use the 150 Iris observations and 178 Wine observations distributed with scikit-learn 1.6.1 [2,3]. The two tasks have three classes and respectively four and thirteen input columns. All methods minimise the sum of squared residuals on centred one-hot labels plus a ridge penalty. The largest predicted component determines the class. The kernel fit centres train and test kernels using training statistics.

For each seed from 3000 through 3009, shuffle indices within classes and partition each class into five arrays with NumPy array_split. Each observation is tested once per repetition. On each outer training set, the first block of a second stratified four-way split selects hyperparameters. The fit and refit each estimate their own means and standard deviations. The outer labels play no role in tuning.

The scale grid is 0.25, 0.5, 1 and 2. Penalties are 0.001, 0.1 and 1. Maximise validation correct count, breaking ties by first grid entry. Linear ridge varies only its penalty. Quadratic features concatenate z with w z². Amplitude uses exp(−w z²). The Gaussian kernel uses exp of negative w times mean squared separation. All explicit maps use the same square-root scaling.

## 4. Out-of-fold results

| Feature family | Iris / 1,500 | Wine / 1,780 |
| --- | --- | --- |
| Linear | 1,254 · 83.60% | 1,754 · 98.54% |
| Quadratic | 1,421 · 94.73% | 1,756 · 98.65% |
| Amplitude alone | 1,103 · 73.53% | 1,429 · 80.28% |
| Cosine alone | 1,136 · 75.73% | 1,425 · 80.06% |
| Sine alone | 1,251 · 83.40% | 1,749 · 98.26% |
| Phase pair | 1,417 · 94.47% | 1,760 · 98.88% |
| Damped pair | 1,433 · 95.53% | 1,704 · 95.73% |
| Gaussian kernel | 1,439 · 95.93% | 1,745 · 98.03% |

## 5. What the comparison isolates

On Iris the undamped pair outscored linear ridge in all ten repetitions. It beat the Gaussian kernel once and tied it twice. On Wine the pair beat the kernel five times, tied four and lost once. The Wine margin over quadratic features is only four correct decisions across the repeated predictions.

Why does cosine alone fare poorly? It gives z and −z the same representation. No downstream classifier can recover a distinction already discarded. The sine coordinate restores sensitivity to direction, subject to periodic aliasing. For small arguments the leading sine term is linear and the centred cosine supplies an approximate quadratic. The matched quadratic comparator is therefore a particularly informative control.

The damped version moves every distant point towards the origin. This can soften the influence of a noisy measurement, or discard informative extremes. The Wine result shows the cost of imposing that preference uniformly across features. A new test would select damping independently within each outer training split on unseen datasets.

## 6. Scope and reproducibility

The sample sizes are 150 and 178. Repeated predictions share observations and training sets. Treating all predictions as independent trials would exaggerate precision. The comparison evolved during exploration, including the addition of sine and quadratic controls and centring of the kernel. Only the final protocol is tabulated.

The contribution is a low-dimensional classical implementation and an auditable comparison. Quantum feature-space research [4] motivates the question, and classical benchmarking [5] informs the controls. This experiment measures neither a quantum runtime nor an advantage over the best available classifier.

Run phase.py with NumPy 2.3.5 to regenerate 800 fold-level rows. Source file digests and exact split construction are in the script. The archive includes the resulting counts and selected parameters.

## References

1. [Hussain, S. B. Agent Zero, original mathematical text (2024).](https://github.com/ResearchForumOnline/agentzero-the-real-q-strawberry/blob/39c30bfbca9a7237e4751f46753c6c72e0a95f59/AgentZero)

2. [UCI Machine Learning Repository. Iris. See script for the corrected CSV edition.](https://archive.ics.uci.edu/dataset/53/iris)

3. [UCI Machine Learning Repository. Wine.](https://archive.ics.uci.edu/dataset/109/wine)

4. [Schuld and Killoran. Quantum machine learning in feature Hilbert spaces.](https://arxiv.org/abs/1803.07128)

5. [Bowles, Ahmed and Schuld. Better than classical? (2024).](https://arxiv.org/abs/2403.07059)

---

Working paper. Shafaet Brady Hussain develops the systems studied. AI assisted source recovery, derivations, programming, analysis and drafting. No independent validation is claimed.
