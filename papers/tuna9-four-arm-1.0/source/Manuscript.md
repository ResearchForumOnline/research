# Four-arm readout on a five-degree rotation grid

An equal-shot comparison of two direction estimators on Tuna-9

**Shafaet Brady Hussain** · Independent research · 29 December 2026

Preprint 1.0 · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) · Not peer reviewed. The PDF contains the vector figures.

### Abstract

On a discrete rotation grid, interpolation can remove angular bias at the cost of increased sampling variance. We compared nearest-angle rounding with sine-weighted interpolation on Quantum Inspire’s Tuna-9. Forty jobs yielded 4,000,000 physical shots, with 200,000 per estimator at each of ten settings. Across 80 components, root mean squared error (RMSE) was 0.333097 for rounding and 0.312485 for interpolation.

A single component accounted for 97.96% of the net reduction in summed squared error. Its wire returned only ones in the first 15 jobs, then changed within the fourth block collected (setting 5). Omitting that block reduced the RMSE difference from 0.020612 to 0.000431. The design cannot isolate the effect of interpolation from the readout change.

After inspecting the first block, we specified an exploratory reconstruction using four known quarter turns and a unit-length constraint. On the nine subsequent settings, the normalized median gave RMSEs of 0.021489 for rounding and 0.008291 for interpolation. This inference is confined to the prepared family of directions.

**FIGURE 1 / CHANGE IN RAW COMPONENT ERROR**

Nearest RMSE minus weighted RMSE

All ten settings  0.020612

Without setting 5  0.000431

_Both bars start at zero and share the same scale. The first row is the planned comparison. The second is an outcome-dependent sensitivity check. Setting IDs start at zero._

> The hardware analysis excludes all simulated outcomes. Three classical simulations used four million draws each. The experiment assessed estimation error. It did not test computational speed or quantum advantage.

## Practical value for readout experiments

A laboratory can use the rotation grid to predict when interpolation should reduce mean squared error under ideal sampling. The measured improvement poses a separate question. How much of it survives a change in the observed readout on a single wire?

### Shot allocation and readout stability

For offsets of 0.625° and 1.875° from the nearest grid point, the ideal crossover occurs at 2,368 and 31 shots per job, respectively (page 8). Both are well below the 100,000 shots used here. Yet the observed raw RMSE reduction fell from 6.19% to 0.14% on omission of setting 5. Additional shots cannot resolve this confounding.

### Sensitivity to the allocation of repeated circuits

At each setting, three jobs used an identical circuit. We assigned one of these jobs to interpolation and the other two to rounding, keeping the opposite endpoint fixed. Reassigning entire jobs preserves the joint nine-bit outcomes and gives 3¹⁰ = 59,049 equal-budget comparisons. The original allocation defines the primary estimate.

**RETROSPECTIVE CHECK / NEAREST RMSE MINUS WEIGHTED RMSE**

| Comparison | Choices | Original gap | Range across choices |
| --- | --- | --- | --- |
| Raw, all settings | 59,049 | 0.020612 | 0.020353 to 0.020691 |
| Raw, omit setting 5 | 19,683 | 0.000431 | 0.000172 to 0.000521 |
| Normalized median, later nine | 19,683 | 0.013197 | 0.011942 to 0.014621 |
| Same median, also omit setting 5 | 6,561 | 0.011804 | 0.010337 to 0.013137 |

_Positive values favor weighting. These ranges cover all listed assignments of the same observations. They are neither confidence intervals nor independent replications. The change at the fixed endpoint in setting 5 cannot be removed by swapping repeats._

### What the symmetry constraint contributes

Excluding the first block and the readout transition left eight settings. With identical median reconstruction, the RMSE was 0.020157 for rounding and 0.008353 for interpolation. The ordering persisted across all 6,561 assignments. An independent session would test whether it persists under new readout conditions.

> Projection onto the unit circle discards amplitude information. A common angular offset preserves the relative orientation of all four arms. Detecting such an offset requires an external reference.

## Geometric construction of the four arms

The 1,200 × 1,200 pixel source image contains two luminous rings, a square and a spiral texture. We estimated the radial and angular structure separately. These measurements motivated the following parameterization. Other circuit families could be consistent with the same image.

**MEASURED GEOMETRY**

The outer circle had radius 502.76 pixels and center (599.53, 599.63). The inner circle had radius 260.05 pixels and center (600.06, 600.02).

The horizontal and vertical spans of the square were 705.12 and 707.79 pixels. For a square inscribed in the outer circle, the predicted side is √2 times the radius, or 711.01 pixels.

_Figure 2. An analytic schematic. The circle ratio follows the measured radii. Dots mark the four-arm phases at ten display radii. The drawing extends the rule beyond the fitted texture region._

### Estimating a radial twist

Using luminance weights (0.2126, 0.7152, 0.0722), we bilinearly sampled 1,440 azimuths per ring with positive y upward. Three small-offset least-squares updates fitted each circle. We averaged profiles across the square edges and localized each peak by a three-pixel weighted mean.

For integer radii 17 through 215 pixels, let zₘ(r) be the angular Fourier coefficient of order m. For each order from 1 to 6, we maximized the coherence below over 2,401 rates from -30 to 30, using either normalized inner radius u or its logarithm.

~~~text
C(k) = |Σ zₘ(r) exp(i k u)| / Σ |zₘ(r)|       slope = k / m       phase = -arg[Σ zₘ(r) exp(i k u)] / m
~~~

The linear fourth harmonic gave C = 0.9247, slope -3.89375 and phase 0.6890 rad. The fourth logarithmic fit gave 0.8923. A onefold logarithmic fit scored 0.9819. We chose fourfold symmetry for the square and its redundancy, although it did not maximize coherence overall.

> We set the starting phase to the square diagonal π/4 and the slope to -5π/4 (about -3.927). The dimensionless design radius ρ runs from 0 to 1. The phase offset and slope are deliberate approximations.

## Forty jobs at equal shot budgets

### The rotation rule

Let i run from 0 to 9 and j from 0 to 3. The radius offset places every target on an odd multiple of π/32. Substituting the selected radius into the linear four-arm rule gives

~~~text
ρ = (2i + 0.5) / 20        θ(i,j) = π/4 - (5π/4)ρ + jπ/2 = (7 - 4i + 16j)π/32.
~~~

Increasing i by four and j by one leaves θ unchanged. The ten settings therefore sample four orientations modulo arm labels. V14 can index each logical direction using the rank (19 - 2i + 8j) mod 32 and the angle (2 rank - 31)π/32, modulo 2π. This index encodes a classical target.

### Two measurements per arm

For each arm, two distinct qubits start in the zero state. We apply a Y rotation of t = θ for the Z component and t = θ - π/2 for the X component. With output bit b, the signed readout is 1 - 2b. Its ideal expectation cos(t) gives cos(θ) and sin(θ), respectively [4-6]. The circuit contains no entangling gate. Wire 7 is idle. All nine bits were recorded, with wire 0 on the right.

Assign logical component h = 2j + a, with a = 0 for Z and 1 for X, to element (i + h) mod 8 of the zero-indexed list (0, 1, 2, 3, 4, 5, 6, 8). This rotates the role of a physical wire across settings.

### Rounding and interpolation

The rotation grid spacing is d = π/36 [4]. Let l = d floor(t/d), u = l + d and g be the nearest tick. Two jobs N0 and N1 used g. Two others L and U used l and u. Write Y for the mean signed bit in a 100,000-shot job. Both estimators use two full jobs per setting.

~~~text
N = (Y(N0) + Y(N1)) / 2                       B = α Y(L) + β Y(U)
α = sin(u - t) / sin(d)                              β = sin(t - l) / sin(d)
~~~

To derive the coefficients, express the unit vector v(t) = (cos t, sin t) in the basis v(l), v(u). The determinant is sin(d). Taking determinants against v(u) and v(l) gives α and β. Hence interpolation is exact for ideal expectations. The weights do not have to sum to one, so the raw estimate may slightly exceed the physical range. We did not clip it.

> The target angle is known at design time. Computing its cosine directly is possible. This experiment measures how the executed preparations reproduce that target under a coarse grid.

## The raw hardware comparison

The primary endpoint is the square root of the mean squared difference from the known target over ten settings, four arms and two components. Every observed shot contributes. We kept every active wire, including those that produced a constant output.

~~~text
RMSE(M) = √{ Σᵢ Σₕ [ M(i,h) - cos t(i,h) ]² / 80 }               M = N or B
~~~

**TABLE 1 / ALL 4,000,000 PHYSICAL SHOTS**

| Method | RMSE | Mean abs. error | Largest abs. error | Signed mean |
| --- | --- | --- | --- | --- |
| Nearest | 0.333097 | 0.096826 | 1.956940 | -0.054453 |
| Weighted | 0.312485 | 0.085565 | 1.957833 | -0.048038 |

Weighting lowered RMSE by 0.020612 (6.19%). It gave a smaller absolute error in 47 of 80 components and lower RMSE in six of ten settings. The largest absolute error increased slightly. The two nearest-angle repeats differed by 0.006414 RMS across components.

**TABLE 2 / PHYSICAL RESULTS IN COLLECTION ORDER**

| ID | Radius | Arm 0 | q0 all ones | Nearest | Weighted | N minus B |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | 0.425 | -50.625° | 4 of 4 | 0.131314 | 0.130793 | +0.000521 |
| 0 | 0.025 | 39.375° | 4 of 4 | 0.627510 | 0.627549 | -0.000039 |
| 9 | 0.925 | -163.125° | 4 of 4 | 0.692663 | 0.692703 | -0.000041 |
| 5 | 0.525 | -73.125° | 3 of 4 | 0.458026 | 0.281379 | +0.176648 |
| 8 | 0.825 | -140.625° | 0 of 4 | 0.033130 | 0.033835 | -0.000706 |
| 1 | 0.125 | 16.875° | 0 of 4 | 0.043319 | 0.034636 | +0.008683 |
| 6 | 0.625 | -95.625° | 0 of 4 | 0.047376 | 0.040494 | +0.006881 |
| 2 | 0.225 | -5.625° | 0 of 4 | 0.032979 | 0.033294 | -0.000315 |
| 7 | 0.725 | -118.125° | 0 of 4 | 0.035888 | 0.027518 | +0.008370 |
| 3 | 0.325 | -28.125° | 0 of 4 | 0.036917 | 0.026183 | +0.010734 |

_Positive differences favor weighting. Radius denotes the dimensionless design coordinate. The q0 column counts jobs in which all 100,000 outcomes on wire 0 were ones. Highlighting the mixed setting is retrospective._

> The planned comparison includes setting 5. The lower weighted RMSE is an observation about this run. Its interpretation depends on what happened during the four jobs at that setting.

## Sensitivity to a single readout transition

Wire 0 produced 100,000 ones in each of the first 15 jobs. In job 16 it produced 33,071. The transition occurred in setting 5, in which the same wire measured the X component of arm 1. No other active wire was constant in any job.

**FIGURE 3 / OBSERVED FRACTION OF ONES ON WIRE 0**

_Four dots per setting in receipt order. Shading marks the only setting containing both constant and variable outputs on wire 0. These are different rotations and wire assignments, so this is not a fixed-input drift trace._

### Contribution to the squared-error contrast

In setting 5 the target was cos(-13π/32) = 0.290285. The lower job and both nearest repeats yielded signed means of -1. The upper job yielded +0.33858. The two estimates were consequently -1.000000 and -0.498378. The weighted value remained far from the intended direction.

For this component alone, the difference in squared errors was 1.042846. Summing the same signed difference over all 80 components gives 1.064536. Their ratio, 97.96%, describes a contribution to the net squared-error difference. It is not a decomposition of RMSE.

**TABLE 3 / POST HOC GROUPS DEFINED BY WIRE 0**

| Group | Setting IDs | Nearest | Weighted |
| --- | --- | --- | --- |
| Always constant | 0, 4, 9 | 0.544914 | 0.544904 |
| Mixed | 5 | 0.458026 | 0.281379 |
| Never constant | 1, 2, 3, 6, 7, 8 | 0.038637 | 0.033004 |
| All except mixed | 0, 1, 2, 3, 4, 6, 7, 8, 9 | 0.316184 | 0.315753 |

_The last row overlaps the first and third groups. Without setting 5, nine settings give a difference of 0.000431. Selection, target angle, hardware state and time are confounded._

A calibration interval was observed around the transition. Receipt times are not precise gate times. These records cannot establish a cause for the change.

## Errors by wire and measurement axis

Each active wire supplied ten target components. Wire 0 accounted for 98.97% of the summed squared error for N and 99.11% for B. Its readout dominated the pooled result even though it accounted for only one eighth of the coordinates. All components remain in the calculation.

**TABLE 4 / ERROR ON EACH ACTIVE WIRE**

| Group | n | N RMSE | B RMSE | N MAE | B MAE | Repeat |
| --- | --- | --- | --- | --- | --- | --- |
| Wire 0 | 10 | 0.937254 | 0.879917 | 0.564090 | 0.509240 | 0.015131 |
| Wire 1 | 10 | 0.027999 | 0.026017 | 0.022997 | 0.021346 | 0.002947 |
| Wire 2 | 10 | 0.033118 | 0.027765 | 0.030034 | 0.024443 | 0.005192 |
| Wire 3 | 10 | 0.028729 | 0.020895 | 0.027042 | 0.016711 | 0.002345 |
| Wire 4 | 10 | 0.031088 | 0.025683 | 0.025048 | 0.021695 | 0.003283 |
| Wire 5 | 10 | 0.037104 | 0.035086 | 0.029889 | 0.027721 | 0.002687 |
| Wire 6 | 10 | 0.044690 | 0.039482 | 0.038496 | 0.030374 | 0.003854 |
| Wire 8 | 10 | 0.046253 | 0.039865 | 0.037010 | 0.032990 | 0.005112 |

_N denotes the nearest tick and B the weighted bracket. MAE is mean absolute error. Repeat is the root mean squared discrepancy between N0 and N1. Wire 7 was idle by design. Each row contains ten coordinates._

**TABLE 5 / THE SAME DATA GROUPED BY LOGICAL AXIS OR ARM**

| Group | n | N RMSE | B RMSE | N MAE | B MAE | Repeat |
| --- | --- | --- | --- | --- | --- | --- |
| Axis Z | 40 | 0.288694 | 0.288128 | 0.083791 | 0.078838 | 0.007968 |
| Axis X | 40 | 0.372241 | 0.335077 | 0.109860 | 0.092292 | 0.004335 |
| Arm 0 | 20 | 0.398159 | 0.398067 | 0.118548 | 0.116480 | 0.005868 |
| Arm 1 | 20 | 0.289808 | 0.177308 | 0.086175 | 0.053676 | 0.007451 |
| Arm 2 | 20 | 0.090600 | 0.088708 | 0.049966 | 0.044706 | 0.003106 |
| Arm 3 | 20 | 0.439418 | 0.439118 | 0.132614 | 0.127398 | 0.008059 |

_The two axis rows partition the same 80 components as the four arm rows. The counts refer to components, not independent samples. Setting 5 assigned wire 0 to the X component of arm 1._

### Repeatability under saturation

Two identical, constant readouts can agree perfectly and both be wrong. The small discrepancy between the nearest repeats cannot establish accurate preparation or stable readout across all four jobs.

## Exact expectations and finite samples

The ideal circuit is separable. At angle t the probabilities of a zero and a one are cos²(t/2) and sin²(t/2). Their difference is cos(t). This yields an analytic reference without random draws. Using floating-point arithmetic, the weighted identity missed its target by at most 4.0 × 10⁻¹⁵.

### Bias and variance under independent sampling

For m independent shots, the variance of a signed mean at t is sin²(t)/m. With n = 100,000 per job, independent ideal samples give the following mean squared errors for a single component.

~~~text
MSE(N) = [cos(g) - cos(t)]² + sin²(g)/(2n)
MSE(B) = [α² sin²(l) + β² sin²(u)]/n.
~~~

Let ε be the absolute distance from t to the nearest grid angle, in radians. Averaging over a pair of orthogonal components gives mean squared bias 1 − cos ε for N and zero for B. Each pair has the same grid offset because 90° is an integer multiple of the grid spacing.

**TABLE 6 / NUMERICAL CONTROLS FOR THE 80 COMPONENTS**

| Reference or sampler | Classical draws | Nearest | Weighted |
| --- | --- | --- | --- |
| Exact grid expectations | 0 | 0.017247 | 0 by identity |
| Root of expected MSE | Analytic | 0.017319 | 0.001812 |
| Local CPU | 4,000,000 | 0.017111 | 0.001866 |
| Local RTX 3050 | 4,000,000 | 0.017494 | 0.001974 |
| Private Kaggle Tesla T4 | 4,000,000 | 0.016965 | 0.002126 |

_The analytic row gives the square root of expected MSE. The sampled rows use separate classical histograms. The GPU runs share an algorithm and seed. No physical outcomes enter these controls._

### Minimum shots per job under the ideal model

Write S = α² + β². The orthogonal pair averages sin² to 1/2. Thus the risks per component are 1 − cos ε + 1/(4n) for N and S/(2n) for B. For ε > 0, interpolation has lower risk precisely when

~~~text
n > (2S − 1) / [4(1 − cos ε)].
~~~

The smallest qualifying integer is 2,368 at ε = 0.625° and 31 at ε = 1.875°. Each estimator uses two jobs of n shots. These thresholds describe the ideal model. They make no allowance for readout errors, temporal dependence or imperfect state preparation.

## Reconstruction by rotational symmetry

Setting 4 was the first block observed. Wire 0 returned only ones in its four jobs. At 10:38 UTC, before the other nine settings arrived, we recorded a secondary protocol for a robust estimate of direction. We report the motivating observation separately.

### Alignment and unit projection

Represent the two estimated components on arm j by a complex number. Let ι denote the imaginary unit. Align each pair back to arm 0, take the midpoint median separately on each axis and project the resulting center to the unit circle.

~~~text
z(j) = [Z(j) + ι X(j)] (−ι)ʲ             c = median Re z(j) + ι median Im z(j)
v = c / |c|   when |c| > 10⁻¹², otherwise 0.      Reconstructed arm j = v ιʲ.
~~~

For four values, the midpoint median averages the second and third after sorting. We applied the same rule to N and B. The reconstruction uses the arm index and known unit length. The prior interpolation step uses the target angle. A normalized vector can conceal loss of amplitude.

**TABLE 7 / MATCHED CONTROLS ON THE NINE LATER SETTINGS**

| Estimator | Nearest | Weighted | Weighted shot range |
| --- | --- | --- | --- |
| Raw | 0.348376 | 0.326491 | 0.326413 to 0.326580 |
| Each arm normalized | 0.322933 | 0.310325 | 0.310144 to 0.310508 |
| Aligned mean | 0.185955 | 0.172681 | 0.172380 to 0.172988 |
| Normalized mean | 0.143874 | 0.127659 | 0.127006 to 0.128308 |
| Aligned median | 0.035618 | 0.028872 | 0.028415 to 0.029335 |
| Normalized median | 0.021489 | 0.008291 | 0.007498 to 0.009074 |

_Each row uses the same observations. The range covers the middle 95% of whole-histogram resamples. Pooling and unit projection are separate operations. Angle and timing caveats are discussed on page 10._

Setting 4 alone gave raw RMSEs 0.131314 and 0.130793, then 0.010041 and 0.000420 after normalized medians, in nearest and weighted order. Its favorable result is excluded from Table 7. The first setting did not supply a numerical correction for later blocks.

> Interpolation lowered normalized-median RMSE in eight of the nine subsequent settings. In setting 2, RMSE increased from 0.001388 to 0.010775. For this prepared family the aggregate reduction was 61.4%.

## Shot noise and setting sensitivity

### Conditional resampling of joint outcomes

For each job, we drew 100,000 nine-bit outcomes with replacement from its empirical histogram. Resampling whole bit strings retains the observed dependence among wires. We recomputed both estimators and their paired RMSE difference in 2,500 bootstrap replicates (seed 2912033) [7].

**TABLE 8 / CONDITIONAL 95% PERCENTILE RANGES**

| Set and reconstruction | Quantity | Observed | Shot range |
| --- | --- | --- | --- |
| All ten, raw | Nearest | 0.333097 | 0.333063 to 0.333138 |
|  | Weighted | 0.312485 | 0.312412 to 0.312572 |
|  | Difference | 0.020612 | 0.020524 to 0.020696 |
| Later nine, normalized median | Nearest | 0.021489 | 0.020841 to 0.022175 |
|  | Weighted | 0.008291 | 0.007498 to 0.009074 |
|  | Difference | 0.013197 | 0.012222 to 0.014278 |

These ranges condition on the observed histograms and assume independent shots within each job. Every resample preserves a constant wire. The ranges therefore exclude uncertainty about unseen outcomes, changes in hardware state and the choice of settings.

### Sensitivity to the choice of settings

Omitting one complete setting in turn gave raw RMSE ranges of 0.264524 to 0.350943 for N and 0.234907 to 0.329273 for B. For normalized medians on the nine later settings, the corresponding ranges were 0.020157 to 0.022787 and 0.006943 to 0.008793. These are sensitivity ranges, with no probability interpretation.

Removing each of the four orientation classes in turn from the nine later settings also preserved the direction of the normalized-median difference. N ranged from 0.019778 to 0.022869 and B from 0.006205 to 0.009562. We grouped IDs by remainder on division by four. This additional check was retrospective.

### Angular error

For the nine later settings, mean absolute wrapped angle error after normalized median recovery was 1.574° for N and 0.512° for B. The respective maxima were 2.438° and 1.237°. We measured the absolute principal argument of the estimate times the conjugate of the target, assigning 180° to a zero vector.

## Limits of symmetry-based reconstruction

### A bounded guarantee for one corrupted coordinate

After alignment, each coordinate has four copies. If one is arbitrary and the other three lie in an interval, the two middle readings must lie inside that interval. Their midpoint also lies inside it. With three perfect copies this recovers the ideal coordinate exactly. Two corruptions can defeat that argument.

**TABLE 9 / EXACT SYNTHETIC SATURATIONS**

| Stuck axes | Cases | Exact recovery | Worst RMSE |
| --- | --- | --- | --- |
| 0 | 32 | 32 | 0.000000 |
| 1 | 512 | 512 | 0.000000 |
| 2 | 3,584 | 2,816 | 0.962523 |
| 3 | 14,336 | 6,144 | 1.407436 |

_Each of 32 phases was tested at every choice of affected axes and every replacement by +1 or -1. The recovery threshold was RMSE below 10⁻¹². The table tests normalized medians without sampling noise._

The count at k stuck axes is 32 times the number of k-element subsets of eight axes times 2 to the power k. For two axes, 768 of 3,584 cases failed exact recovery. These counts describe constructed inputs and do not estimate physical fault rates.

### A shared phase error is invisible

If all four arms rotate by an extra angle δ, undoing the quarter turns aligns all of them to the same wrong vector. Unit projection cannot detect the common rotation. The coordinate RMSE is √2 |sin(δ/2)|. A 7° common shift predicts about 0.08634. With independent binomial noise, the weighted normalized median gave 0.086335 across 256 synthetic repetitions at each phase.

### Design of a prospective replication

Proctor et al. [10] study temporal instability using repeated circuits. Here the input angle and wire assignment vary with collection order. A replication should interleave fixed reference circuits, randomize job order, vary wire assignments independently of angle and repeat across sessions. The estimator and treatment of constant wires should be specified in advance.

> These results concern classical reconstruction of prepared directions. They establish neither quantum error correction nor a speed record or computational advantage.

## How to reproduce the comparison

All 40 planned hardware jobs returned 100,000 shots each. Receipt records span 10:33 to 12:03 UTC on 29 December 2026. The study files [9] contain the submitted design, histograms, allocation checks and analysis code. Reanalysis requires no device access.

Jobs at even setting IDs ran in order N0, L, U, N1 and odd IDs in order L, N0, N1, U. Within any setting, N0 and N1 match U at even IDs and L at odd IDs. Because all eight rotations differ by multiples of 90°, their grid offsets agree. The 40 submissions have 20 distinct circuit digests. Histograms were collected separately for every job.

**OFFLINE CHECKS / RUN FROM THE SOURCE DIRECTORY**

~~~text
python -I -B data/reconstruct.py               python -I -B analysis.py
~~~

_The first command rebuilds circuit digests and the main physical scores with Python 3.10 or later. The second replays the sampled results and bootstrap percentiles with NumPy 2.5.5. The separate ZMath arithmetic agreed within 1.3 × 10⁻¹⁵ in the per-setting normalized median RMSEs. The source guide lists versions and hashes._

### Prior work and primary sources

Hussain previously studied two-angle readout on a five-degree grid [1], wire-level variation in direction comparisons [2] and the separation of physical sampling from classical decoding [3]. The present study adds a measured geometry, four redundant directions and a matched analysis of readout changes. The interpolation itself is prior work.

[1] [S. B. Hussain (2026). ZChip and One Trillion Simulated Shots. Working paper.](https://www.academia.edu/184886102/ZChip_and_One_Trillion_Simulated_Shots)

[2] [S. B. Hussain (2026). Six labels suffice for exact direction scores from V14 differences. Preprint.](https://www.academia.edu/184746683/Six_labels_suffice_for_exact_direction_scores_from_V14_differences)

[3] [S. B. Hussain (2026). All 32 ranks. V14 on Tuna-9 and the cost of decoding. Working paper.](https://www.academia.edu/184560770/All_32_ranks_V14_on_Tuna_9_and_the_cost_of_decoding)

[4] [Quantum Inspire. Tuna backends: Operational specifics. Rotation grid and device conventions.](https://www.quantum-inspire.com/kbase/tuna-operational-specifics/)

[5] [Quantum Inspire. Bit register. Measurement order and rightmost bit convention.](https://www.quantum-inspire.com/kbase/binary-register/)

[6] [Quantum Inspire. Ry Gate. Rotation about the Y axis.](https://www.quantum-inspire.com/kbase/ry-gate/)

[7] [B. Efron (1979). Bootstrap Methods: Another Look at the Jackknife. Annals of Statistics 7, 1-26.](https://doi.org/10.1214/aos/1176344552)

[8] [QuTech (2025). Quantum Inspire Home. Retrieved from Quantum Inspire.](https://www.quantum-inspire.com/)

[9] [S. B. Hussain (2026). Four-arm readout. Study files, histograms and offline checks. GitHub.](https://github.com/ResearchForumOnline/research/tree/main/papers/tuna9-four-arm-1.0)

[10] [T. Proctor et al. (2020). Detecting and tracking drift in quantum information processors. Nat. Commun.](https://doi.org/10.1038/s41467-020-19074-4)

### Acknowledgment and disclosure

Shafaet Brady Hussain supplied the image and research direction. OpenAI Codex assisted with mathematical modeling, implementation, verification, analysis, figures and drafting. We acknowledge Quantum Inspire [8], developed by QuTech (TU Delft) and TNO, for access to Tuna-9. The conclusions are independent. This preprint has not been peer reviewed.

**CC BY-NC 4.0 / PAPER AND ORIGINAL STUDY DATA / NO PROVIDER ENDORSEMENT**
