---
title: "Flower Patterns Revisited: A Reproducible Study of Synthetic Spiral Spacing"
author: "Shafaet Brady Hussain"
date: 2026-12-07
status: "independent working paper; synthetic computation"
license: "CC BY 4.0 for the author's original manuscript; MIT for reference code"
---

# Flower Patterns Revisited: A Reproducible Study of Synthetic Spiral Spacing

Shafaet Brady Hussain | Independent researcher, ResearchForumOnline | 7 December 2026

## Abstract

This working paper revisits a historical ResearchForumOnline post about mathematical patterns in flowers. We calculate nearest-neighbour distances for three idealized radial point patterns. With 200 points and the specific radius rule and angles described below, the golden-angle pattern has greater minimum and mean nearest-neighbour distances than the 90-degree and 140-degree patterns tested. These are deterministic synthetic calculations, not measurements of real flowers, proof of a biological mechanism, or a search for a globally optimal arrangement. We provide standard-library Python code and tests. Published studies describe mathematical models and substantial variation in real sunflower patterns; neither source implies that all flowers obey the same rule.

## 1. Motivation and prior work

A recovered forum post, recorded under the support account, discussed spirals and flower geometry. Authorship and original visibility cannot be independently established from the backup alone. This paper develops a new, narrower example rather than reproducing the post or endorsing all of its explanations.

Vogel presented a mathematical construction of a sunflower head [1]. Swinton, Ochu and collaborators documented both Fibonacci and non-Fibonacci arrangements in a citizen-science sample of sunflowers [2]. Mathematical resemblance by itself cannot establish why a plant developed a particular form; the authors of [2] discuss competing models and observed variability. The present example is not new plant evidence and makes no scientific-priority claim.

## 2. Model and method

For point index `i = 0, ..., 199`, define `r_i = sqrt(i + 0.5)` and `theta_i = i * alpha`. Coordinates are `(r_i cos(theta_i), r_i sin(theta_i))`; the scale is arbitrary. We use `alpha` equal to 90 degrees, 140 degrees, and `360 * (1 - (sqrt(5)-1)/2)`, approximately 137.507764 degrees. The last is commonly called the golden angle. The 0.5 radial offset is an explicit modelling choice and not a measured biological value.

For each point, the code calculates the Euclidean distance to the nearest other point. The minimum of those 200 values identifies the closest pair distance; their mean describes average local separation. The calculation is deterministic, checks every pair and uses no plant images or datasets. The three angles and N were chosen for illustration; this is not an exhaustive angle search or preregistered hypothesis test.

## 3. Results

Running the included reference script on the stated model gives distances in arbitrary coordinate units:

| Angle | Minimum nearest-neighbour distance | Mean nearest-neighbour distance |
| --- | ---: | ---: |
| 90 degrees | 0.142315 | 0.257362 |
| 140 degrees | 0.652253 | 0.959648 |
| Golden angle, approximately 137.507764 degrees | 1.546034 | 1.687776 |

These comparisons are exact only as an output of the stated finite calculation, up to rounding and floating-point variation. Changing the number of points, radial rule, scale, metric or comparison angles can change the result. Greater separation on this metric does not establish an optimal physical packing, seed production or fitness. The chosen comparisons are illustrative, not statistical evidence about a population of plants.

## 4. Reproducibility and limitations

The [reference code and instructions](../artifacts/phyllotaxis-spacing-2026/README.md) require only Python's standard library. Four software checks cover radial distances, two-point nearest neighbours, invariance to a full-turn change in angle, and rejection of too-small input. These check implementation properties; they do not validate biology or establish numerical accuracy on every platform.

A biological investigation would need a sampling plan, measurable predictions, images or positional coordinates from real plants, a documented measurement protocol and uncertainty. It should examine irregular as well as regular heads and compare alternative developmental explanations. This illustration does not test pollinator preference, evolution, cosmic causation, health effects or optimality across natural species.

## References

1. Helmut Vogel. “A better way to construct the sunflower head.” *Mathematical Biosciences* 44, 179–189 (1979). https://doi.org/10.1016/0025-5564(79)90080-4
2. Jonathan Swinton, Erinma Ochu and the MSI Turing's Sunflower Consortium. “Novel Fibonacci and non-Fibonacci structure in the sunflower: results of a citizen science experiment.” *Royal Society Open Science* 3, 160091 (2016). https://doi.org/10.1098/rsos.160091

## Disclosures

The author is associated with ResearchForumOnline. AI assistance was used in developing, coding and editing this paper. The recovered forum database and other people's posts are not included. This working paper is not peer reviewed. The numerical results above were produced using the included synthetic code; no plants were observed in this study.
