# V14 independent computational check

**Result** — The stated classification and labelled order count hold for both specified parents. Each has exactly **45** eligible 32-word subsets. The lists are identical. Every eligible subset has exactly **92,160** successful coordinate orders. The designated V14 table detects every burst through span **5** in ordinary order and through span **9** with either published permutation.

This is an internal AI-assisted reproduction. I read the preprint, including its proof, and used its definitions and the earlier numerical tables. I wrote a separate JavaScript implementation without reading or executing the author's validation programs or earlier review programs. The analysis does not establish historical priority, external peer review or any claim about other parent codes.

## Reproduce the calculation

Use Node.js, tested with v24.24.0. Run the following command in this directory. All inputs are embedded. The computation uses built-in modules and no network access.

```powershell
node .\verify.cjs
```

A successful run prints PASS and rewrites [results.json](results.json) and [solutions.json](solutions.json). A failed assertion stops the script with a nonzero exit code. Check the exit status before relying on any earlier output. [verify.cjs](verify.cjs) is the entire verification program.

Each solution record gives the two omitted groups, five coordinate pairs, unused middle coordinates, a successful order, counts and a symmetry map. Indices in `omit` start at 1. Physical slots and bit indices start at 0. For `witness`, output slot j reads source coordinate witness[j]. For `oldToNew`, original coordinate j moves to position oldToNew[j].

## Model and immediate limits

Take one aligned, noncyclic binary word of length 14. The receiver accepts precisely the selected 32 words. A burst is a nonempty set of flipped bits. Its span is the inclusive distance from the first changed slot to the last. Gaps are allowed. These conclusions require the chosen alignment and strict membership check. They do not cover insertion, deletion, resynchronization, correction, unrestricted multiple bursts or authentication.

A missed error is exactly a transition between two distinct selected words. A window can contain such a transition if and only if two words agree on all coordinates outside the window. For width 10 there are just 16 possible outside patterns, fewer than 32 messages, so some error of span at most 10 is missed in every order. At width 9 each of the six windows must leave 32 different five-bit patterns. This also covers every shorter burst by containment.

## Construction and parent checks

The input follows Table 1 of the [versioned preprint](https://doi.org/10.5281/zenodo.25561897). Bit 0 is the rightmost bit of each printed word. The pivot is 010111000101. For row r, group B consists of r with tag 01, r XOR pivot with tag 10 and the corresponding two mirrors. A mirror flips only the twelve row bits. The ten groups form H. Each parent adds the pivot and its mirror with one fixed tag. The first eight groups reproduce the earlier [V14 data column](https://github.com/ResearchForumOnline/research/blob/f31add462105bb637ec2f8f814cff6d6df6f0e67/papers/quantum-seal-v-1.0/vocabulary.csv) as a set. The mirror sends each earlier label i to 31 − i.

All parent words have weight 7. Distances 6, 8, 10 and 12 occur on respectively 580, 80, 180 and 21 unordered pairs in each parent. Scanning all 3,432 weight-seven words finds 36 outside V at distance at least 6 from every word in V. Six mirror orbits lie entirely within that pool. Trying every choice of five such orbits, with pairwise distance checked on the added words, gives exactly the two stated parents. This extension statement requires mirror closure.

## Independent classification by perfect matchings

A retained five-set distinguishes all selected words precisely when every possible five-bit pattern occurs once among them. The first and last windows leave disjoint five-sets. Both therefore have to realize all 32 patterns already on the full parent. Among the 2,002 five-sets per parent, 360 qualify. Each has 22 patterns used once and 10 used twice.

For each unordered disjoint pair of qualifying sets, put the 32 patterns of the first set on the left of a bipartite graph and those of the second on the right. Each parent word contributes one labelled edge between its two patterns. Selecting 32 words that distinguish both ends is equivalent to choosing edges covering every vertex exactly once, a perfect matching. No restriction on groups or mirrors enters this search.

Every vertex has degree 1 or 2. Thus components are paths or cycles. A path with odd vertex count makes a perfect matching impossible. In an even path, starting at an endpoint forces alternating edges uniquely. A cycle has two alternating choices. The program walks each component and combines all its choices.

The following census holds separately for each parent. P and C indicate paths and cycles. The following number counts vertices.

| Components | End pairs | Matchings per graph |
|---|---:|---:|
| 14 P2, 4 P3, 4 P5, 1 C4 | 1,440 | 0 |
| 6 P2, 16 P3, 1 C4 | 180 | 0 |
| 14 P2, 6 P3, 2 P5, 2 C4 | 1,440 | 0 |
| 14 P2, 2 P3, 6 P5 | 1,440 | 0 |
| 12 P2, 10 P4 | 720 | 1 |

The 720 matchings reduce to 45 distinct sets of actual words. Each occurs for 16 end pairs. Direct set comparison identifies these as precisely the unions obtained by omitting any two of the ten groups. Consequently all have mirror closure. Both parents yield exactly the same sets. The denominator is 1,471,442,973 choices per parent, or 20,349 if mirror closure is imposed. The 45 solutions are shared.

For comparison, counting edges incident to a degree-one vertex gives the preprint's three compulsory-union sizes. Size 30 occurs 4,320 times with collisions, size 32 occurs 720 times without collisions and size 38 occurs 180 times with collisions. This diagnostic is calculated after graph matching.

A further count chooses one omission per double occurrence for each surjective projection. It records omitted word indices as a 42-bit integer, using exact integer arithmetic. The 368,640 incidences yield 176,445 distinct subsets. Of these, 169,200 have two information sets, 7,200 have four and 45 have 32. The last class equals the matching output. The six windows require six distinct retained sets.

## All windows and exact order counts

For each matching output, the program finds every five-set intersecting the support of every pairwise word difference. These are precisely its information sets. The program tests every ordering of both disjoint ends against all intervening windows. There are 32 oriented end choices and 120 orders at each end. Of 460,800 ordered ends per selection, 3,840 pass. All four middle slots lie in every nine-window and can be arranged freely. The total is 3,840 × 24 = **92,160** per selection, counting reversals separately. The full scan covers 20,736,000 ordered ends across the 45 distinct selections.

The program then recovers the five pairs as non-co-occurring coordinates among the ten used coordinates. It compares all 32 choices of one member from each pair to the actual information sets. For V the pairs are (0,1), (2,10), (5,13), (7,11) and (9,12). The two disjoint ends must use opposite members. Each slide must exchange members of the same pair to retain one of each. Thus the closed count is also 2⁵ × 5! × 4! = 92,160.

## Physical orders and concrete failures

Each order below lists original coordinates in physical sequence, with bit 0 least significant. The two published permutations differ.

| Layout | Original coordinates read from first to last | Guaranteed span | First miss |
|---|---|---:|---:|
| Ordinary | 0 through 13, or reversed | 5 | 6 |
| Preprint | 0 2 5 7 9 3 4 6 8 1 10 13 11 12 | 9 | 10 |
| Earlier wiring | 1 10 13 11 12 3 4 6 8 0 2 5 7 9 | 9 | 10 |

All 496 unordered V word pairs were compared in each layout. Separately, applying every nonzero 14-bit substitution to each of the 32 labels gives 524,256 directed trials per layout. Among the 57,312 trials of span at most nine, ordinary order misses 136 and each published permutation misses zero. These are exact counts over a finite test set. No channel probabilities were assumed.

- Ordinary labels 6 and 9 differ exactly on coordinates 0 through 5. Their words are 00101101110001 and 00101101001110.
- In the preprint order, labels 0 and 3 differ at physical slots 4, 7, 8, 10, 12 and 13. This gives span 10 with just six changes.
- In the earlier order, labels 0 and 1 differ at slots 4, 6, 7, 10, 11 and 13. Four-lane round-robin interleaving changes the corresponding lane-zero slots to 16, 24, 28, 40, 44 and 52, a span of 37.
- Treating bit 0 as the leftmost printed bit when reading the preprint permutation reduces its guarantee to 6. Interpreting the list as destination indices also reduces it to 6. Reversing the entire physical stream preserves spans.
- Across all 45 selections in ordinary order, 28 guarantee span 5 and 17 guarantee span 6. None reaches 9 without reordering.

In a four-lane frame a single-lane difference of span d occupies physical span 4(d − 1) + 1. Adding other lanes cannot reduce this span. Consequently ordinary and successful V layouts guarantee 20 and 36 respectively in that frame. A 37-slot window leaves 19 bits for 20 message bits, which proves the upper bound for the stated 56-bit frame. The original [wiring table](https://github.com/ResearchForumOnline/research/blob/f31add462105bb637ec2f8f814cff6d6df6f0e67/papers/quantum-seal-v-1.0/wiring.csv) agrees.

## Symmetry

The verifier tries every permutation of the six pivot-one coordinates and independently every permutation of the six pivot-zero coordinates, fixing the two tags pointwise. Of 720² = 518,400 maps, 360 preserve H. These form a subgroup because they stabilize the specified sets. All 360 also preserve both parents, checked by direct word comparison. Their images of V are exactly the 45 solutions, each obtained eight times. This proves equivalence within the stated subgroup. No count of the full automorphism group is inferred.

## Source identification

The [Zenodo archive](https://zenodo.org/records/25561897) entry V14.tex was byte-identical to the [pinned GitHub version](https://github.com/ResearchForumOnline/research/blob/ab9a0ba9fd98b771c3ced4abbe80e15529eca296/papers/v14-burst-classification-1.0/V14.tex) by SHA-256 comparison. The earlier permutation comes from Quantum-Seal-V/wiring.json within the [earlier replay archive](https://github.com/ResearchForumOnline/research/blob/f31add462105bb637ec2f8f814cff6d6df6f0e67/papers/quantum-seal-v-1.0/Quantum-Seal-V-replay.zip). Only the TeX document and wiring data were read from those two archives.

| Input | Fingerprint |
|---|---|
| V14.tex SHA-256 | `811d399b3e5cdabb5b5fa41f468c5b703812edb42ff800eb61ac0358ecdfd613` |
| Earlier replay archive SHA-256 | `2ae227de3bceab8d8045e45055e5271cb4d3666999d92464b12160e2003724b7` |
| vocabulary.csv Git blob | `5c7fa6be9cbf65d55ec085614bc5390a7cca7104` |
| wiring.csv Git blob | `b1a1ae6f91a48a946095e295808997bce22b6a9c` |
