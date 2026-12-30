# Six labels for V14 direction scores

**Result.** The minimum is six messages. Without a message, a decoder given the complete XOR mask can score at most 728 of 1,024 uniformly weighted ordered writes correctly. The original opposite pairing uniquely minimizes the alphabet among the 15 common pairings. All numerical entries in Tables 3 and 4 of Hussain's v1.0 preprint agree with the reconstruction.

**Additional results.** The six classes are unique up to renaming. Two choices of four stored bits suffice to calculate the optimal label. One formula uses two XOR operations and a small integer sum. Even adaptive access to the old word requires four bit queries in the worst case.

This is an AI-assisted mathematical check within the same project. It carries no external peer-review status. The author’s verification programs were neither consulted nor run. The new arguments below concern the finite model. They make no claim about priority, hardware, device measurements, speed, file compression or physical significance.

## 1. Model and input

Each payload $i\in\{0,\ldots,31\}$ has a stored word $W_i$ and ordered symbol pair $P_i=(a_i,b_i)$, given in [v14.csv](v14.csv). Symbol indices 0 through 5 mean $+X,-X,+Y,-Y,+Z,-Z$ in order. Write $g(x,y)$ for the dot product, which is 1 for equal indices, −1 for opposites and 0 otherwise. The desired answer and known mask are

$$
K(i,j)=g(a_i,a_j)+g(b_i,b_j),\qquad D(i,j)=W_i\oplus W_j.
$$

The sender sees only the old payload, or equivalently its unique old word, before choosing the message. The decoder sees that message and $D$. The requirement is exact recovery for all 1,024 ordered writes, including unchanged words. Cost counts distinct messages. Sending the mask is outside this cost.

The 32 distinct words have length 14, weight seven and minimum distance six. The only omitted ordered symbol pairs are $(x,x)$ for $x=0,1,2,3$. Concatenating the two signed vectors gives a six-column matrix $F$. Its column Gram matrix has two blocks with diagonal 10 and off-diagonal −2, plus $12I_2$, after grouping by axis. Thus $K=FF^T$ has nonzero eigenvalues 8 twice and 12 four times. Its five scores from −2 through +2 occur 32, 224, 512, 224 and 32 times. The rank calculation alone gives no communication lower bound.

## 2. A lower bound in three rows

Two old payloads conflict if they permit writes with equal masks and unequal scores. They must send different messages. For $i=0,4,7$, write $i'=i+8$. Each pair $(i,i')$ has mask `1717` in hexadecimal. In each line of the table, the two straight writes share one mask, and the two crossed writes share another.

| $i,j$ | Straight mask | $K(i,j),K(i',j')$ | Crossed mask | $K(i,j'),K(i',j)$ |
|---|---|---|---|---|
| 0, 4 | 0cf0 | 1, 0 | 1be7 | 0, −1 |
| 0, 7 | 18cc | 0, −1 | 0fdb | 0, 1 |
| 4, 7 | 143c | 0, 1 | 032b | 1, −1 |

Either endpoint can be the old payload because both the mask and the score are symmetric. The straight writes therefore separate every vertex in $\{i,j\}$ from every vertex in $\{i',j'\}$. The crossed writes separate $\{i,j'\}$ from $\{i',j\}$. Together these cover all six pairs on four vertices. The three lines cover every pair in $\{0,4,7,8,12,15\}$. This proves the six-message lower bound.

## 3. A four-bit formula attaining six

Let $b_k$ be bit $k$ of the old word, numbering from zero at the least significant bit. Send

$$
\boxed{t=(r,s)=\big(b_{10}\oplus b_{11},\; b_0+(b_{11}\oplus b_{12})\big).}
$$

The plus is ordinary integer addition. The second component can be 0, 1 or 2. All six pairs occur. The integer $3r+s$ reproduces the preprint's tag after relabeling 0 through 5 by $(4,1,0,5,3,2)$. Direct grouping gives 408 occupied mask–label keys and zero disagreements.

### Why the formula works

Two translations on payloads simplify the check. Let $A(i)=i\oplus 8$ and $B(i)=31-i$. They change the stored word by the constant masks `1717` and `3ffc`, respectively. The first sends $(r,s)$ to $(1-r,2-s)$, which has no fixed label. The second preserves the label and negates both direction vectors. Applying $B$ to both ends preserves $K$, while applying it to just one end negates $K$.

Let $H=\{\mathtt{0000},\mathtt{1717},\mathtt{28eb},\mathtt{3ffc}\}$. The stored words form eight translates of $H$, represented by payloads 0 through 7. The 28 unordered pairs of distinct translates have 28 distinct nonzero sums modulo $H$. This small table fact is checked by taking the least of the four numbers $D(i,j)\oplus h$ for $h\in H$, for each $0\le i<j<8$.

Within a translate, the four masks listed in $H$ give fixed scores 2, 0, 0 and −2, respectively. Between two different translates, it suffices to compare $(i,j)$ with $(Ai,Aj)$, then $(i,Aj)$ with $(Ai,j)$. Reversals and simultaneous application of $B$ supply all writes at either mask. Applying $B$ at one end supplies the other two masks with all scores negated and labels unchanged. Distinct translate sums exclude any additional writes.

Of these 56 comparisons, only eight have an endpoint label shared between the two writes. Their common scores are shown below. The other 48 comparisons use disjoint label sets. This proves the upper bound.

| Writes compared | Score | Writes compared | Score |
|---|---:|---|---:|
| 0→11 and 8→3 | 1 | 2→4 and 10→12 | 1 |
| 1→2 and 9→10 | 0 | 2→13 and 10→5 | 1 |
| 1→12 and 9→4 | 1 | 4→5 and 12→13 | 0 |
| 1→5 and 9→13 | 0 | 6→15 and 14→7 | 0 |

### The mask-only optimum

The four masks in $H$ each occur 32 times. Every other attainable mask occurs eight times. Of the 56 comparisons above, 37 have different scores, each yielding two mixed masks after including the one-end reversal. Thus 74 masks split four writes against four and 38 more have a single score. A mode in each group is optimal under uniform weighting, giving

$$
4\cdot32+38\cdot8+74\cdot4=728,\qquad 728/1024=71.09375\%.
$$

Ties allow several equally good decoders. Randomization cannot increase a group's maximum. A change of weights can change this optimum. The six-label zero-error bound survives any change of weights retaining full support.

## 4. Uniqueness of the six classes

Construct the graph of all conflicts from Section 2. Its 328 edges were recovered by comparing starts within each mask. A proper coloring is sufficient because a start and mask determine the end uniquely. A color class is an independent set.

The two members of each mirror pair have identical neighborhoods and are nonadjacent. This follows by applying $B$ simultaneously to both ends of any write. Every maximal independent set therefore contains both members or neither. Testing all $2^{16}$ subsets of mirror pairs gives 26 maximal independent sets, with 22 of size four, two of size six and two of size eight.

Fix the six clique vertices of Section 2 as anchors. Each color must contain exactly one anchor. Extend each color class to a maximal independent set. Each anchor belongs to precisely three such sets, listed in [anchor_sets.csv](anchor_sets.csv). Of the $3^6=729$ choices, just one covers all 32 vertices. Its sets are disjoint, so no class could have been enlarged. This proves uniqueness up to renaming. The argument imposes no mirror constraint on the coloring.

## 5. Reading and transmitting bits

A fixed projection can work exactly when its mask intersects the stored-word difference of every conflicting pair. All 470 masks of sizes zero through three fail. Of the 1,001 four-position masks, seven work. For each, make a graph on the 16 projected patterns by joining patterns whenever any of their rows conflict. Cliques and explicit labels give the following exact costs after arbitrary processing of the four bits.

| Source masks in hexadecimal | Minimum messages |
|---|---:|
| 01b0, 0225, 0226, 0e01, 0e02 | 8 |
| 1c01, 1c02 | 6 |

In the first row, identifying patterns paired by mirror reversal gives eight labels. In the second row, the formula in Section 3 works for `1c01`. Since $b_1=1-b_0$ throughout the table, it also works for `1c02` after substitution. These are the only minimum-size fixed supports for an optimal six-label encoder.

**Adaptive reads.** Suppose a deterministic sender can inspect individual old-word bits, choosing each position from prior answers, with no other access to the payload. A leaf must contain only mutually nonconflicting starts. Among all nonempty cells defined by at most three fixed positions and their values, the only independent cells are 64 cells of size two and eight of size three, all at depth three. Each leaf of an adaptive tree is one such cell if the depth is at most three. At most eight leaves could then cover at most 24 rows. Four reads are necessary and the displayed formula attains four.

**Transmission.** Three fixed binary digits suffice to send any of six labels, and two cannot suffice. The preprint's separate parity encoder on positions 0, 2, 5 and 9 uses eight messages and 448 unambiguous keys. Reading, copying and transmitting are distinct costs.

## 6. Alternative pairings and repeated writes

[matchings.csv](matchings.csv) gives a clique, coloring, smallest copied width and an example mask for every common pairing. Independent lower and upper bounds coincide in all 15 cases.

| Minimum labels | 6 | 8 | 10 | 19 | 21 | 24 |
|---|---:|---:|---:|---:|---:|---:|
| Number of common pairings | 1 | 2 | 4 | 4 | 2 | 2 |

Only the standard pairing attains six. Three pairings fit in three binary digits. The best mask-only count is 780 for opposites 0–1, 2–5 and 3–4. The standard rule has a different advantage, the smallest exact alphabet.

**Different pairings per slot.** The additional 210 ordered choices with unequal slot pairings all admit eight-vertex cliques, listed in [different_slots.csv](different_slots.csv). The standard rule thus remains the unique minimum among all 225 choices. The extra certificates are lower bounds only.

**Blocks.** For $n$ unrestricted ordered writes, suppose the sender knows the vector of old payloads and the decoder knows all masks. Exactly $6^n$ messages are needed even if the decoder only wants the sum of the scores. Take any two different old vectors in the Cartesian power of the six-clique. In one differing coordinate use a witnessing pair of writes. In every other coordinate keep each word unchanged, giving both vectors mask zero and score two there. The mask vectors agree and the sums differ. All $6^n$ old vectors must receive different messages. Sending the individual labels attains the bound and recovers every score. The argument requires that all these combinations of writes be allowed.

## 7. Reproduction and attribution

Run `python verify.py` in this directory with Python 3.10 or later. No packages or network are needed. The script regenerates six result CSVs. [features.csv](features.csv) reproduces Table 3, [four_bits.csv](four_bits.csv) lists the seven projections and [overlaps.csv](overlaps.csv) records the eight comparisons. The remaining three files are linked above. The program searches for cliques and matching colorings, then checks the witnesses directly against the original writes. Its checks remain active with Python optimization enabled.

The optional command `python verify.py --sources` downloads five pinned public data files into memory and verifies their SHA-256 digests. The two vocabulary files matched byte for byte. All 1,024 published kernel rows, 15 edge witnesses and 15 assignment certificates passed comparison. No error was found in the finite scoring claims checked here. The preprint claims uniqueness of the best pairing. Its text does not state uniqueness of the optimal partition or identify the two four-bit supports for six labels.

- Shafaet Brady Hussain, [*Six labels suffice for exact direction scores from V14 differences*](https://doi.org/10.5281/zenodo.25567741), v1.0, 23 December 2026, Sections 1–5 and Appendix A. [Pinned manuscript and study data](https://github.com/ResearchForumOnline/research/tree/5805a98281fc492232395ab63c72a6cff6e299db/papers/zmath-directions-1.0), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The calculations, proof presentation and code here were rebuilt for this check.
- Shafaet Brady Hussain, [*Quantum Seal V*](https://doi.org/10.5281/zenodo.25464668), [source vocabulary](https://github.com/ResearchForumOnline/research/blob/5805a98281fc492232395ab63c72a6cff6e299db/papers/quantum-seal-v-1.0/vocabulary.csv), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The local input retains the payload, two symbols recoded by Table 1 and the original V14 string. Other columns were omitted.

For precision, both four-bit sets are among the seven candidates already listed in the published certificate. The new conclusion is that exactly those two support the unique optimum six-way grouping.
