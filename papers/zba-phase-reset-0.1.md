---
title: "When a Second Reset Changes the Verdict"
author: "Shafaet Brady Hussain"
date: "2026-12-12"
license: "CC BY 4.0"
status: "AI-assisted working draft 0.1 for author review"
---

# When a Second Reset Changes the Verdict

## Phase rotation, mirror symmetry and two-anchor resets in Zero Boundary Algebra

Shafaet Brady Hussain · Working draft 0.1 · 12 December 2026

[Run the calculation](../artifacts/zba-phase-reset-0.1/README.md) · [Inspect the witness tables](../artifacts/zba-phase-reset-0.1/results.json)

### Abstract

A reset can be idempotent and commute with a polarity mirror, yet lose the distinction between a checked and a rejected state after one phase step. We describe exactly when this occurs in a finite extension of Zero Boundary Algebra (ZBA). A table of six Boolean values decides whether every later reset preserves the first verdict. It also decides whether any sequence of operations maps all inputs to one state. A separate symmetry count gives the exact size of the generated transformation monoid, from 9 to 48 with ten attainable sizes. Direct enumeration agrees with the formula for all 65,536 anchored validators on an 18-state model. On 36 states we derive counts symbolically and run selected checks, including the published ZBA 1.1 reset.

## 1. A failure that an immediate retest misses

Suppose a record has just been reset to the boundary. A rejected record is labelled 0 and a checked record is labelled 1. A second reset now returns exactly the same label. But what happens if a phase changes before that second reset?

Consider a synthetic rule that accepts every checked state and also accepts rejected states in the emerging phase. Let a reset send the state to neutral polarity at the boundary and write the resulting label. The rule ignores polarity, so mirroring the input cannot affect its decision. Repeating the reset immediately leaves its output fixed. Yet the following three operations send **every** input to the checked boundary state.

| Operation in execution order | First verdict 0 | First verdict 1 |
| --- | --- | --- |
| Reset | Rejected at boundary | Checked at boundary |
| Rotate phase once | Rejected at emerging | Checked at emerging |
| Reset again | Checked at boundary | Checked at boundary |

This example motivates a test of the algebraic model. The phase step here is a **total permutation** that preserves evidence. Actual ZBA release guards can prohibit that step, particularly for rejected records. No such policy failure is alleged in the reference implementation.

## 2. Model and scope

Fix the asset, recursion depth, policy and other retained coordinates. Work with the structural state space

$$
X = \{-1,0,1\} \times \mathbb Z/3\mathbb Z \times E,
\qquad |E|=n\ge 2.
$$

The coordinates are polarity, phase and evidence. Phase 0 is boundary, 1 emerging and 2 entering. Let $e_0$ be rejected and $e_1$ checked. The full example also includes claimed and sealed. We write $a_b^j=(0,j,e_b)$ for the two neutral destinations at phase $j$. Compose functions right to left.

$$
M(p,j,e)=(-p,j,e),\qquad P(p,j,e)=(p,j+1,e),\qquad R(x)=a_{v(x)}^0.
$$

The Boolean validator $v$ is **anchored** by $v(a_0^0)=0$ and $v(a_1^0)=1$. This ensures $R^2=R$ and both outputs occur. The structural mirror and reset follow [ZBA 1.1, sections 4.1 and 4.3](zero-boundary-algebra-formal-specification-1.1.md). The additional generator $P$ deliberately forgets the guards discussed in [Boundary Completion and Cycle Memory](zba-boundary-completion-cycle-memory-0.1.md). It models phase relabelling for a sensitivity test. Append-only audit histories, recovery authority and operation-specific preconditions lie outside this model.

An **endpoint transformation** is the function produced by a finite word in these generators, including the empty word. The collection of distinct functions under composition is the transformation monoid. A word is **synchronizing** if its output is a single state regardless of input, in the sense of [Araújo, Cameron and Steinberg (2017)](https://ems.press/journals/emss/articles/15095). Here synchronization signals a loss of distinctions. It does not by itself identify an erroneous policy.

## 3. Six entries decide the repeated-reset question

Define $h_j(b)=v(a_b^j)$. Each row is one of the four maps on a bit.

| Row | Ordered pair of outputs | Effect on a previous verdict |
| --- | --- | --- |
| $I$ | 01 | Preserve |
| $S$ | 10 | Exchange |
| $C_0$ | 00 | Always reject |
| $C_1$ | 11 | Always check |

Anchoring fixes $h_0=I$. Only four more bits have to be inspected once anchoring is established.

**Proposition 1.** Every word containing a reset preserves the verdict produced by its first executed reset exactly when both $h_1$ and $h_2$ are $I$. A synchronizing word exists exactly when one of these two rows is constant. Its shortest length is 3 if $h_1$ is constant, and 4 if only $h_2$ is constant. Length counts occurrences of $M,P,R$, each with cost one.

**Proof.** A reset makes polarity neutral. Every intervening mirror then fixes the state. If there are $j$ rotations modulo three before the next reset, that reset applies $h_j$ to the preceding bit. Both starting bits can occur, so any nonidentity row changes a possible verdict in $RP^jR$. Conversely, a product of identity rows preserves both bits.

Before the first reset the operations permute the whole space. Immediately afterwards both destinations still occur. A sequence of exchanges and identities keeps the two outputs distinct, while a constant row merges them. To encounter a constant row requires at least two resets and at least the smallest positive number of rotations reaching such a row between consecutive resets. The word $RP^jR$ attains this bound. $\square$

The two conclusions differ. A row 10 exchanges the verdicts without merging them. An implementation that checks only for a constant word would miss this change.

## 4. Counting the distinct endpoints

Let $G=\langle M,P\rangle$ and $H=\langle h_1,h_2\rangle$ include their respective identities. The commuting permutations in $G$ give six possibilities. Let

$$
r=|\{v\circ g:g\in G\}|,\qquad
s=\mathbf{1}_{S\in H},\qquad c=|H\cap\{C_0,C_1\}|.
$$

**Theorem 2.** The exact number of distinct endpoint transformations is

$$
\boxed{|\langle M,P,R\rangle|=6+3\big((1+s)r+c\big).}
$$

**Proof.** The words without a reset give exactly $G$. Every other word has the form

$$
x\longmapsto a_{h(v(gx))}^{k},\quad g\in G,\quad h\in H,\quad k\in\{0,1,2\}.
$$

Here $g$ acts before the first reset, $h$ records successive changes of verdict from Proposition 1, and $k$ is the total phase shift after the last reset. Conversely, start with $g$ followed by a reset, implement each factor $h_j$ by $j$ rotations followed by a reset, and finish with $k$ rotations. All these maps have image size at most two, so none equals a permutation of $X$.

For a fixed final phase, the identity row produces $r$ distinct bit functions. If the exchange is available their complements give another $r$. These families are disjoint. An overlap would imply $v\circ g=1-v$ for some $g\in G$ by composing with a group inverse. Iterating three times gives $v\circ g^3=1-v$. But $g^3$ is either the identity or the mirror, and both fix every neutral state. At such a state a bit would equal its complement. Anchoring also excludes a constant from either family. The constant rows therefore contribute exactly $c$ further functions. Different final phases have disjoint destination sets. Multiplying by three and adding the six permutations proves the result. $\square$

For example the evidence-only reference rule accepts every state except those marked rejected. All three rows equal $I$ and $r=1$. It generates nine endpoints with phase rotation. Removing rotation returns the three endpoints of its [reset–mirror fragment](zba-reset-compatibility-0.1.md). The example in section 1 has rows $I,C_1,I$ and $r=3$, giving 18 endpoints.

## 5. A census without visiting every validator

There are $2^{9n-2}$ labelled anchored validators. Split them by the ordered pair $(h_1,h_2)$. The table lists the possibilities for each pair type. Here $b$ ranges over the two possible bits.

| Allowed rows in the pair | Ordered pairs | $s$ | $c$ |
| --- | ---: | ---: | ---: |
| Both $I$ | 1 | 0 | 0 |
| Only $I,S$, at least one $S$ | 3 | 1 | 0 |
| Only $I,C_b$, at least one $C_b$ | 6 | 0 | 1 |
| One each of $C_0,C_1$ | 2 | 0 | 2 |
| One $S$ and one constant | 4 | 1 | 2 |

The last line follows because applying the exchange after a constant produces the other constant. For a fixed pair there are $T=2^{9n-6}$ free assignments, of which $A=2^{6n-6}$ respect the mirror. Indeed the mirror has two polarity orbits per phase and evidence label, and the six prescribed neutral positions are singleton orbits.

Phase invariance requires the first line of the table. Within that line $B=2^{3n-2}$ assignments respect phase rotation, and $D=2^{2n-2}$ respect both generators. Rotation identifies all three phases of each polarity and evidence pair. Imposing mirror symmetry as well merges positive and negative. In either count two orbits already have prescribed labels.

Invariance under $MP$ or $MP^2$ forces invariance under both generators by taking powers. If exactly $d$ of the six input permutations preserve the validator, each orbit member is attained by $d$ permutations, so $r=6/d$. The orbit sizes $r=1,2,3,6$ on the first line thus have counts $D,B-D,A-D,T-A-B+D$ respectively. Each remaining ordered pair has $A$ assignments with $r=3$ and $T-A$ with $r=6$. Substitution in Theorem 2 gives the following census. Where two constructions give the same size their counts are added.

| Distinct endpoints | 18 states, direct enumeration | 36 states, formula |
| ---: | ---: | ---: |
| 9 | 4 | 64 |
| 12 | 12 | 960 |
| 15 | 60 | 262,080 |
| 18 | 384 | 1,572,864 |
| 21 | 128 | 524,288 |
| 24 | 4,212 | 1,074,265,152 |
| 27 | 24,192 | 6,440,878,080 |
| 30 | 8,320 | 2,148,007,936 |
| 42 | 12,096 | 3,220,439,040 |
| 48 | 16,128 | 4,293,918,720 |
| **Total** | **65,536** | **17,179,869,184** |

Of the 16 row pairs, eight have constant $h_1$, four have only $h_2$ constant, and four have neither constant. Thus three quarters of all labelled anchored validators admit a synchronizing word. Only one sixteenth preserve the first verdict in every word. These fractions weight all tables equally. Deployed policy frequencies cannot be inferred from this count.

## 6. Reproduction and limits

The [Python verifier](../artifacts/zba-phase-reset-0.1/verify.py) constructs the predicted functions and independently closes the three generator tables by breadth-first search. It compares the **sets of functions**, their sizes, their constant members and the shortest constant-word length. The two methods share the state encoding. For the reduced fibre the 32,768 length-three, 16,384 length-four and 16,384 unsynchronizable cases exhaust all inputs. For the full fibre 34 direct fixtures collectively attain every listed size. An additional check compares the mirror and reset against the actual [ZBA reference](../artifacts/zba-1.1/zba_reference.py) at all 36 states. The [recorded output](../artifacts/zba-phase-reset-0.1/results.json) separates these checks from the 36-state formula.

The practical test is small. Fix the two boundary verdicts and record both answers after each phase shift. If an answer changes, retain the relevant word and check which steps the real policy allows. A future guarded analysis should compare only histories executable from their particular inputs. For instance, forbidding rotation after rejection removes one of the two paths in section 1. Treating an undefined operation as a successful transition would give a misleading alarm.

### Sources and status

- Shafaet Brady Hussain, [Zero Boundary Algebra 1.1](zero-boundary-algebra-formal-specification-1.1.md), 18 August 2026. The state labels and reset destinations come from the structural profile.
- Shafaet Brady Hussain, [Reset Compatibility in Zero Boundary Algebra](zba-reset-compatibility-0.1.md) and [Boundary Completion and Cycle Memory](zba-boundary-completion-cycle-memory-0.1.md), 27 September 2026. The former treats the mirror and reset. The latter explains the difference between guarded transitions and total phase updates.
- João Araújo, Peter J. Cameron and Benjamin Steinberg, [Between primitive and 2-transitive: Synchronization and its friends](https://ems.press/journals/emss/articles/15095), *EMS Surveys in Mathematical Sciences* 4 (2017), DOI 10.4171/EMSS/4-2-1. Background on synchronization of transformation monoids.

**Disclosure.** AI assistance was used to develop the calculation, draft the proofs, write the verifier and run synthetic checks. This working draft awaits author review and independent verification. No historical priority, deployment result or external peer review is claimed.
