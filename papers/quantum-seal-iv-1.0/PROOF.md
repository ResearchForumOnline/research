# Quantum Seal IV | What can be optimal in this comparison?

A calculation made during collection, outside the frozen win rule. This note concerns communication accuracy. It neither assumes a device-independent Bell test nor makes a claim about key strength. The benchmark follows [Quantum Seal III](https://doi.org/10.5281/zenodo.25457796). The one-pair operation is an application of [entanglement-assisted random access coding](https://doi.org/10.1103/PhysRevA.81.042326).

## 1. The classical ceiling

A source word contains four pairs of independent uniform bits. The four selectors are also independent and uniform. For a fixed message, the best guess for a requested bit is a majority bit in its conditional distribution. The other selectors supply no information about that bit. Fix shared randomness and take one 8-bit prediction word per message. Sending the nearest of 16 words minimises the expected number of errors.

A distance d in eight bits causes d/2 errors in expectation, hence accuracy 1 - d/8. At most 16 sources are at distance zero and at most 144 are within one bit of a prediction. Summing tail counts gives at least (256 - 16) + (256 - 144) = 352 units of total Hamming loss. The 16 affine truth tables on three binary arguments attain this. Thus accuracy is at most 1 - 352/2048 = 53/64. Randomising the tables cannot improve this upper bound. This argument requires the stated information constraints.

## 2. A restricted larger family

Consider a public schedule and a four-bit message. A direct label represents a fixed prediction for all eight bits. An assisted label uses two possible messages. It names a designated pair and six fixed predictions, plus one bit for the assisted request. There are k assisted templates and 16 - 2k direct ones. For the extended calculation, each template can have its own designated pair. The decision which template to use depends on the source, with no knowledge of the selectors or measurement outcomes. Only the low assisted bit depends on Alice's outcome. No postselection. The receiver knows which pair to use from the message. Assume each assisted request succeeds with the same probability p averaged over its selector, independent of the other selectors and the source. Scores below are population means. At the hardware stage the primary routing depends only on the six static bits, so its integrated formula needs the average over the four balanced settings. The general upper-bound calculation uses the stronger symmetric model.

A direct template costs its Hamming distance d. An assisted template costs d on the six static coordinates plus e = 2(1 - p). Minimise each source's expected cost. If the sum of these costs is D, the accuracy is 1 - D/2048. This family excludes arbitrary quantum encodings, simultaneous multi-pair measurements, arbitrary correlations between assistance and other answers, and extra side channels.

## 3. The mixed construction

In the local ordering the public pair occupies bits 0 and 1. Set the assisted templates to 0, 140, 212 and 88 with the low pair free. Set the direct templates to 232, 227, 111, 100, 54, 61, 177 and 186. The sender sends two assisted index bits and one measurement-dependent bit after a leading zero. A leading one carries the three-bit direct index. The first case applies when the upper six bits are at distance 0 or 1 from an assisted template. Ties go to the first occurrence.

| Mode | Static distance 0 | Distance 1 | Distance 2 | Sources |
|---|---:|---:|---:|---:|
| Assisted | 16 | 96 | 0 | 112 |
| Direct | 8 | 64 | 72 | 144 |

The static loss is 96 + 64 + 144 = 304. Thus A4(p) = 1 - (304 + 112e)/2048 = (95 + 14p)/128. The previous code has A3(p) = (2.5 + p)/4. They coincide at p = 5/6. The ordinary 16-word table and A4 coincide at p = 11/14. The exact historical study III score requires p > 0.806607619047619. A strictly higher A4 than the concurrent A3 additionally needs p < 5/6.

## 4. Upper bound by counting and enumeration

For 1/2 ≤ p ≤ 1, the best accuracy in this family is the greater of 53/64, A4(p) and A3(p). We bound savings against a reference cost of 2 on each word. Offering a direct template saves at most 2 + 8 = 10 in total. Offering an assisted template saves at most 4(2 - e) + 24(1 - e) = 32 - 28e. These gains overcount when templates overlap, so they give an upper bound. This yields savings at most 160 + (12 - 28e)k.

* At and below p = 11/14, the extra coefficient is nonpositive. Use the ordinary table.
* At p = 1 it is 12 and k ≤ 8. The eight assisted templates of III reach the bound.
* At p = 5/6 multiply costs by three. Each direct template can save at most 30 from the clipped cost 6 per source. Each assisted template can save at most 68. Total savings are at most 480 + 8k. To beat 5/6 accuracy, loss must be strictly less than 1,024 in these units, requiring savings strictly over 512. This rules out k ≤ 4. At k = 8 all 256 sources incur the unit assisted surcharge. At most 32 sources have static distance zero and at most 224 have static distance at most one. The static distance sum is at least 224 + 32 = 256, giving scaled loss at least 3 × 256 + 256 = 1,024.
* For k = 5, 6, 7 the supplied finite checks below rule out strict improvement at 5/6. This is the computer-assisted step.

Each fixed assignment's expected score is affine in p. The best score is the maximum of these affine functions, so it is convex and is bounded above by the chord between two known endpoints. The three explicit constructions attain the optimal chords. The result applies to interpolation within these assumptions. It does not show that the mixed rule is universally optimal.

## 5. Finite certificate at p = 5/6

The radius-one region of each assisted template has 4 full sources at static distance 0 and 24 at distance 1. Their clipped savings are 5 and 2. At each source only the largest saving counts. When adding an assisted template, a repeated point loses at least 2 units. A repeated centre loses 3 further units. If an overlap has already cost at least 8(k - 4), this set cannot beat the target even with perfect remaining coverage. Extra templates cannot undo the deficit.

For the fixed public pair, a repeated radius-one point in six bits repeats all four low variants. Translate the first six-bit centre to 0. Duplicate templates can always be replaced by unused ones without making the best score worse. The Python program packing.py reduces the possibilities using permutations of the six higher positions. A separate Node.js program bound.cjs does not use that symmetry or Python's output. It checks 3,150, 1,260 and 4,620 anchored assisted sets respectively before the direct-word search.

For varying pair positions, mobile.py uses 256 possible marked templates. Translate and permute one template to the first pair and six zeros. Symmetries fixing that template include all three other pair permutations, four independent pair swaps and translation on the low two bits. These give 384 permutations. Every surviving set is extended by all possible templates, retaining representatives and dropping only those with excessive overlap. At each k take the tighter final overlap limit. The numbers of candidate classes are 123, 224 and 248. This includes 36, 182 and 125 classes respectively with more than one assisted position.

For each surviving set, compute the current clipped savings at every source. The loss from adding a candidate direct word is the overlap of its clipped savings with that vector. With b choices left, even the best completion cannot lose less than the sum of the b smallest current overlaps, since overlaps can only increase. Search candidates in increasing order of that cost, passing the remaining suffix down the branch. Prune when the saving upper bound is at most 512. Where it is higher at a full leaf, evaluate the true, unclipped loss on all 256 sources. No leaf improves on 1,024. The JSON files report the enumeration sizes. Only the fixed-pair proof also has the independent JavaScript enumeration.

## 6. Why splitting opposites can help

Label each of the six static error positions by the three ZBA phases and two polarities. See SYMBOLS.md. A single wrong prediction misses the selected bit half of the time. If two errors fall in one pair, one answer is certain to be wrong. If they fall in two pairs, there is a one-in-four chance that neither error is requested. Both placements lose one answer in expectation.

In IV's original assignment four direct inputs, 40, 113, 164 and 253 in local order, have two errors on one request. Exchanging upper coordinate indices 3 and 4 (zero-based) removes all such cases across the source population. The affected sources can change under the permutation. The improvement comes from placement, not the written symbols. The selected assignment also works with the ordinary first-nearest tie policy. The exact all-four score changes from (57 + 64p)/256 to (58 + 64p)/256. The uniform difference is 1/256 or 0.390625 percentage points. Its mean remains A4. Individual finite results fluctuate because of the challenge roster and device samples.

An additional conditional result holds in the open interval 11/14 < p < 5/6. To equal the optimal chord at an interior point, a fixed assignment must meet it at both endpoints. At the lower endpoint all counted savings must be realised with no overlap or loss beyond the cap. It must use the assisted response on all 28k assisted source words and nowhere else. The slope of A4 therefore forces k = 4. This fixes the distance counts in section 3. The highest all-four probability among these mean-optimal assignments is (16p + 96p/2 + 8 + 64/2 + 72/4)/256. This uses independence of the other selectors from the assisted answer. The split achieves that value. The argument concerns one restricted family and does not maximise the joint objective at the expense of average accuracy.
