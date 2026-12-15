# Ranking mate in one across 3,960 ZeroChess positions

**Shafaet Brady Hussain** · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544)

Independent working paper · 15 December 2026 · Version 1.0 · [DOI 10.5281/zenodo.25247750](https://doi.org/10.5281/zenodo.25247750)

[Read the PDF](zerochess-mate-ranking-1.0.pdf) · [Download the paper and replication package](https://zenodo.org/records/25247750) · [Code and tables](../../artifacts/zerochess-mate-ranking-1.0/)

### Abstract

A chess coach that offers three candidate moves can miss an immediate win even when its move generator includes that win. This study tests the pinned ZeroChess coaching heuristic in every statically valid three-piece placement with White to move, a lone black king, and mate in one by a side with king and rook or king and queen.

The first three candidates include a mate in **1,512 of 1,512 rook positions** and **1,607 of 2,448 queen positions**. Of 841 queen misses, favorable ordering of equal scores can recover 297. In the other 544, at least three nonmating moves strictly outscore every mate. Moving checks to the front leaves the hit counts unchanged.

![First and top-three mate hit rates by material](figure-1.svg)

*Figure 1. Percentage of the specified positions containing a mate within the first one or three recommendations. A position counts once even if several moves mate.*

### A test of the recommendation list

The [coaching code](https://github.com/ResearchForumOnline/ZeroChess/blob/91281a5577be9fab3350ece883d3c04b07565f23/backend/app/services/analysis.py#L286-L295) displays up to three options from a sorted move list. A mate ranked fourth is therefore a miss for this test. The outcome measures one concrete property of the heuristic. It says nothing about match results, external engine strength or how often a player would see these positions.

## 1. Defining the complete test set

### Positions and reference outcome

KRK denotes a white king and rook against a black king. KQK substitutes a queen for the rook. Each root has three occupied squares, White to move, no castling or en passant rights, halfmove clock zero and fullmove number 30. There is no move history. The roots must pass the static validity checks of [chess 1.11.2](https://python-chess.readthedocs.io/en/latest/core.html) and admit at least one legal checkmate. Historical reachability from the initial array is outside the definition.

Checkmate ends the game under [FIDE Article 5.1.1](https://handbook.fide.com/chapter/E012023). Each legal white move is played on the board and tested for checkmate. A separate geometric implementation enumerates the king’s safe destinations and the rook or queen’s sliding rays. It compares the legal move sets and checks each result by testing check and all black king escapes, including capture of an undefended checking piece.

### Enumeration from both ends

Following the general idea of [retrograde endgame analysis](https://pdos.csail.mit.edu/~rsc/thompson86endgame.pdf), one pass starts at checkmated black kings and reverses every possible last quiet white move. No capture by White is possible against a lone king. Only legal forward moves from valid roots survive. A second pass starts at valid white-to-move placements and searches legal checks for mate.

Both passes use ten black king square representatives under the eight rotations and reflections of the board. With these pieces and rights, symmetry preserves legality and mate. The expanded sets agree exactly. Each orientation is scored separately because the ordering of moves can depend on orientation.

| Material | Distinct roots | Symmetry classes | Legal moves | Mating moves |
|---|---:|---:|---:|---:|
| KRK | 1,512 | 189 | 27,824 | 1,512 |
| KQK | 2,448 | 306 | 66,032 | 3,936 |
| Combined | 3,960 | 495 | 93,856 | 5,448 |

These are finite counts. The 3,960 placements are neither independent games nor a sample from a player population.

## 2. Separating scores from order

### The score under test

The [pinned functions](https://github.com/ResearchForumOnline/ZeroChess/blob/91281a5577be9fab3350ece883d3c04b07565f23/backend/app/services/analysis.py#L150-L217) simulate each legal move. In these positions, material is constant within a root. Net control of a central square contributes 0.18 and a central destination adds 0.35. A check receives 0.55 in the board evaluation and another 0.40 in candidate scoring. A pressured major piece can incur a 0.42 penalty. The early queen penalty is inactive at move 30. There is no separate reward for ending the game.

Python’s stable descending sort preserves move generation order on equal scores. Let h be the number of moves strictly above the best mating score. Let t moves share that score, with m mates among them. The earliest possible first mate follows the h better moves. The latest follows all t − m nonmates in that block as well.

> earliest rank = h + 1                latest rank = h + t − m + 1

For a list of length k, let s be k − h clipped to the interval from 0 to t. Under a uniformly permuted tie block, missing every mate means selecting s moves from the t − m nonmates. Using C for a binomial coefficient, with zero for an impossible selection,

> P(hit at k) = 1 − C(t − m, s) / C(t, s).

### How much freedom do ties allow?

The lower bound counts positions whose latest rank fits. The upper bound counts those whose earliest rank fits. The uniform column sums exact probabilities and can be fractional. The source column uses the unmodified order.

| Material and cutoff | Lower | Source | Uniform | Upper |
|---|---:|---:|---:|---:|
| KRK, first | 1,160 | 1,304 | 1,304.0 | 1,448 |
| KRK, first three | 1,512 | 1,512 | 1,512.0 | 1,512 |
| KQK, first | 104 | 327 | 298.8 | 560 |
| KQK, first three | 1,240 | 1,607 | 1,614.8 | 1,904 |

These are per-position extremes. Achieving the upper bound across the entire set may require knowing the mating moves in advance.

## 3. Mirror pairs and a ninth-place mate

### Same geometry, different shortlist

Reflect each file across the board’s vertical axis so that a becomes h, b becomes g and so on. Every pair has the same best and worst possible first-mate ranks and the same tie-block counts. In KQK, 31 of 1,224 pairs nevertheless disagree on a top-three hit and 25 disagree on a first-choice hit. The corresponding counts are zero in 756 KRK pairs.

| White pieces | Black king | First choice | Mating move | Rank |
|---|---|---|---|---:|
| King c1, queen e1 | a1 | e1–e5 | e1–a5 | 2 |
| King f1, queen d1 | h1 | d1–d5 | d1–h5 | 4 |
| King c3, queen f5 | d1 | f5–d5 | f5–f1 | 9 |

![Three positions with the mating moves marked](figure-2.svg)

*Figure 2. White to move in the order shown in the table. Gold marks the queen’s start and finish. The cross marks its mating destination.*

For the first two rows, four moves tie for ranks two through five. Exactly one mates. A change in their order can move the solution across the display boundary. The third position shows a different failure. The sole mate trails the leader by 0.71 scoring units. Eight moves strictly outrank it, so shuffling ties cannot help. Nine queen positions put the first mate ninth, the worst rank observed.

### Accounting for every missed queen position

The [rank histogram](../../artifacts/zerochess-mate-ranking-1.0/ranks.csv) gives 327 first, 644 second and 636 third places. That leaves 841 misses. At most 1,904 positions admit a mate in the first three under the original numerical scores. Of the misses, 1,904 − 1,607 = 297 could move inside the cutoff through tie order alone. The remaining 2,448 − 1,904 = 544 are beyond that remedy.

That last group is 22.22% of the entire queen set. The mirror experiment illustrates an ordering effect, while the bound quantifies what ordering cannot fix. The two counts answer different questions and should not be added.

## 4. Controls and practical implications

### Does promoting checks solve the problem?

A stable partition moves every check ahead of every noncheck while preserving order inside both groups. A second control moves every checkmate ahead of every other move. Both controls use the same complete move lists.

| Material and cutoff | As ranked | Checks first | Mates first |
|---|---:|---:|---:|
| KRK, first | 1,304 | 1,304 | 1,512 |
| KRK, first three | 1,512 | 1,512 | 1,512 |
| KQK, first | 327 | 327 | 2,448 |
| KQK, first three | 1,607 | 1,607 | 2,448 |

Promoting checks cannot worsen a mate’s rank, since every mate is a check. Its unchanged totals therefore mean that no miss crosses either cutoff. A check can still lose to other checks. The mate-first control succeeds by construction. It shows that the candidate lists already contain the solution.

### A regression test for coaching software

A narrow implementation change could mark terminal wins on the simulated boards already used for scoring and give them first priority. The [six example positions](../../artifacts/zerochess-mate-ranking-1.0/examples.csv) offer compact regression cases. Before adoption, test positions without an immediate win, verify stalemate handling and measure latency. This study changes no upstream code and estimates no playing-strength gain.

### Reproduction and scope

The [test harness](../../artifacts/zerochess-mate-ranking-1.0/) checks the source digest before loading four scoring functions and their constants with a local color enumeration. It tests the scoring path in isolation. It does not run the application, a neural network or an external engine. The guide describes the optional forward pass and the full position export. All reported counts use the specified version and generator order. The tie bounds remain interpretable if a subsequent library changes the order of legal moves while leaving scores and legality intact.

*The author maintains ZeroChess. At the author’s request, OpenAI Codex designed and ran the analysis, checked the outputs and drafted the manuscript. This independent working paper has not undergone peer review. Original text, tables and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is MIT licensed.*
