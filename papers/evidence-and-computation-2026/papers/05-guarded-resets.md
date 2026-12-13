# Which reset failures are reachable?

*Counting guarded paths and constructing minimal corrections*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 05 · v1.0 · CC BY 4.0

[PDF](../pdf/05-guarded-resets.pdf) · [Reproduction](../checks.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

An unconditional phase rotation can make an unsafe transition look executable even when a guard prevents it. A model with independent, verdict-specific guards permits an exact count. For two labels and three phases, 121 of 256 combined guard and reset tables preserve every reachable verdict. Just 16 preserve every verdict if the guards are removed. A complete state search verifies the count up to five phases. A cost formula then selects between editing reset results and disabling a transition, with an explicit charge for lost functionality.

## 1. Which paths count?

A record starts at phase zero after a first reset. Its anchor b is one of d labels. Phases are numbered 0 through L. At phase j below L a guard g(b,j) either permits advancement to j+1 with the same label, or blocks that action. A reset at j always returns to phase zero with label h_j(b). The boundary reset h_0 is the identity. At phase L only reset is needed. Allowing an extra label-preserving wrap to zero would give the same preservation question.

This is a model of individually executable histories. Careful synchronisation of partial automata [3] asks about a common word defined on an entire input set. Here a single enabled path from any starting label can establish a failure. A blocked transition creates no new state.

## 2. Reachable prefix criterion

Let t_b be the length of the initial run of enabled advance edges for b. Then all feasible histories preserve their starting verdict exactly when

> `h_j(b) = b     for every b and 1 ≤ j ≤ t_b.`

Necessity follows by advancing j times and resetting. For sufficiency suppose a first change occurs. All previous resets returned the starting verdict to phase zero. Each following block can only advance along its enabled prefix. The alleged first change must therefore violate an inspected entry. This argument avoids a circular assumption that labels stay fixed after arbitrary resets.

## 3. Exact count

Fix one starting label. For a prefix length t smaller than L, the first t guard bits are one and the next is zero. The remaining L−t−1 bits are free. The first t reset entries are prescribed. The other L−t entries can take d values independently. A fully open prefix contributes just one admissible assignment.

> `A(d,L) = 1 + Σ_{t=0}^{L−1} 2^(L−t−1) d^(L−t)`

The d starting labels have disjoint guard and reset entries. Their preservation constraints factor by the prefix criterion. Therefore exactly A(d,L)^d tables preserve reachable verdicts out of (2d)^(dL). For d = 2, A = (2 × 4^L + 1)/3. The fraction tends to 4/9 as L grows. Open paths get rarer as their required length increases.

## 4. Cross-check by graph search

The program constructs every binary table for each listed phase count. A second calculation follows transitions on triples containing current verdict, phase and original verdict. It explores the reachable triples until no new ones remain. A change is recorded whenever current and original verdict disagree. Both tests agree on every enumerated assignment.

| Phases | Stable even if open | Stable only with guards | Reachable change |
| --- | --- | --- | --- |
| 2 | 4 | 5 | 7 |
| 3 | 16 | 105 | 135 |
| 4 | 64 | 1,785 | 2,247 |
| 5 | 256 | 28,985 | 36,295 |

The middle column is a regression risk. A later edit to the guard can expose a previously dormant mapping without touching the reset code. At three phases, 105 of the 121 passing assignments depend on guards. This is a combinatorial proportion under uniform table counting.

## 5. Repair at an explicit price

Suppose a policy owner allows only two edits. An incorrect entry at depth j may be replaced by the starting label at cost c_j. Alternatively a currently enabled edge after depth k may be closed at cost e_k. Losing access to a formerly reachable depth j costs u_j. All costs are nonnegative and additive. Minimise the following expression separately for each starting label, over retained prefix lengths k from zero through t_b.

> `Cost(k) = Σ_{bad j ≤ k} c_j + Σ_{k < j ≤ t_b} u_j + edge(k)`

Here edge(k) is e_k for k smaller than t_b and zero for a fully retained prefix. A first new closure determines the entire reachable part. Further closures cannot improve protection within it. Every wrong retained entry must be fixed and editing a hidden one brings no benefit under this objective. These observations prove optimality and give a linear-time scan using cumulative sums.

Take three reachable depths, with wrong entries at depths two and three costing four each to correct. Let each lost depth cost one and each closure cost two. Retaining zero, one, two or three depths costs five, four, seven or eight. Retaining just the first is optimal. If access to the final depth is mandatory, only the eight-unit repair remains admissible.

## 6. Limits and use

Real policies often share guards between labels or condition transitions on history. The factorisation and independent repair rule then require a new analysis. A short prefix may also indicate a loss of service. An implementation should publish both the preserved labels and the reachable operations so that blocking everything cannot be mistaken for satisfactory operation.

Section 05 in checks.py reproduces the census. The repair example follows by direct substitution.

## References

1. [Hussain, S. B. Zero Boundary Algebra 1.1. Formal specification.](https://zenodo.org/records/21987913)

2. [Hussain, S. B. When a Second Reset Changes the Verdict (2026).](https://github.com/ResearchForumOnline/research/blob/8408b42c7b0d193b75b11fbc187ec6053bca1851/papers/zba-phase-reset-0.1.md)

3. [Shabana and Volkov. Careful synchronization of partial deterministic finite automata.](https://arxiv.org/abs/2002.01045)

---

Working paper. Shafaet Brady Hussain develops the systems studied. AI assisted source recovery, derivations, programming, analysis and drafting. No independent validation is claimed.
