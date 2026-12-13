# Two encryption keys, one recovery authority

*Optimal allocation of devices under two-group custody*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 07 · v1.0 · CC BY 4.0

[PDF](../pdf/07-device-custody.pdf) · [Reproduction](../checks.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

Two encryption layers can share a recovery authority. What changes if a system requires independent approval from two groups? This study models the question using Boolean functions of synthetic device availability. With equal device reliability and a fixed budget, availability under split control is greatest when the sizes of the two groups differ by at most one. A shared prerequisite and an overlap in human ownership have different effects. The former changes availability. The latter can defeat the intended separation of duties even when every device behaves as designed.

## 1. From keys to decisions

Work on dual-key encryption raises a design question that applies to any two required secrets. Does a single person have authority over both? This paper studies two hypothetical policies. One permits any trustee to recover both inputs. The other places each input under a separate group. No existing product, personal device or communication is evaluated.

An access structure records which sets of participants can perform a task [1]. Here the task is authorised recovery of an archive. We suppose the archive is intact, every required secret is correct when released, and no fallback method exists. A set is minimal if recovery succeeds with that set and fails with every proper subset. This definition requires no assumption about how keys are encoded.

## 2. A capability model

Write D_i for availability of the i-th trustee device. In the first arrangement, any one trustee can approve both inputs. Its Boolean rule is

> `Bundled = D_1 OR D_2 OR ... OR D_n.`

The minimal sets are the n singletons. The empty set provides no approval. If a third encryption layer is added under the same trustees, the minimal sets remain unchanged. A test of separation of duties [2] must therefore identify the people behind the device labels.

## 3. A comparison architecture

Now let one group release the first input and another release the second. For equal sizes the access rule is

> `Split = (A_1 OR ... OR A_n) AND (B_1 OR ... OR B_n).`

The minimal sets contain one capability from each group. There are n² such pairs when the groups are disjoint. If one person controls a device on each side, the minimum number of humans can still be one. The same issue arises when both groups delegate to the same backup administrator.

Let each device be available independently with probability p. For a group, failure requires all n devices to be unavailable. Write u = 1−(1−p)^n. Bundled availability is u and split availability is u². The table enumerates the underlying bit patterns directly.

| Devices per group | p | Bundled | Split |
| --- | --- | --- | --- |
| 1 | 0.90 | 0.900000 | 0.810000 |
| 2 | 0.90 | 0.990000 | 0.980100 |
| 3 | 0.90 | 0.999000 | 0.998001 |
| 1 | 0.01 | 0.010000 | 0.000100 |
| 2 | 0.01 | 0.019900 | 0.000396 |
| 3 | 0.01 | 0.029701 | 0.000882 |

These settings are synthetic. The split column uses twice as many devices at each n. For a fixed budget of four devices and p = 0.9, four bundled devices yield 0.9999 and two per split group yield 0.9801.

## 4. Shared dependence

For a common prerequisite available with probability s independent of the groups, split recovery is s u². Counting the prerequisite twice would incorrectly give s² u². Without independence between groups of equal marginal availability u, joint availability can lie anywhere from max(0,2u−1) to u. Shared infrastructure changes probabilities even with distinct human trustees.

## 5. Where should an extra device go?

Let the total device budget be m ≥ 2, let 0 < p < 1 and put q = 1−p. If the two independent groups have sizes a and b with a+b=m, the probability of recovery is

> `R(a,b) = 1 − q^a − q^b + q^m.`

Assume b ≥ a+2. Moving one device from the larger group to the smaller changes the probability by

> `R(a+1,b−1) − R(a,b) = (1−q)(q^a − q^(b−1)) > 0.`

Repeated moves must stop at sizes differing by at most one. Each move strictly increases availability. Exchanging labels leaves availability unchanged. This proves optimality and uniqueness up to that exchange. For m=4 and p=0.9, the 1+3 arrangement gives 0.8991. Balancing raises this to 0.9801, a gain of 8.10 percentage points with no new device.

This proof requires equal p. Suppose one group already has a device with availability 0.9999. If the other has one with availability 0.5, placing an extra independent device with availability 0.5 in the second group changes the joint probability by 0.249975. Placing it in the first changes the probability by 0.000025. Counting devices alone misses that difference.

## 6. Reproduction and limits

Section 07 of checks.py enumerates each capability assignment for the table. To verify the allocation example, evaluate R at the three positive integer splits of four. The calculation assumes that authorised trustees provide the only recovery path. It excludes endpoint compromise, timing and errors in identifying principals.

A useful review of a dual-key design can start by writing down the smallest groups of people able to restore the archive. Reliability planning then asks how often at least one such group can act. The two questions use the same sets but require different evidence.

## References

1. [Shamir, A. How to share a secret. Communications of the ACM, 1979.](https://doi.org/10.1145/359168.359176)

2. [NIST SP 800-53 Rev. 5. AC-5, Separation of Duties.](https://doi.org/10.6028/NIST.SP.800-53r5)

---

Working paper. Shafaet Brady Hussain develops the systems studied. AI assisted source recovery, derivations, programming, analysis and drafting. No independent validation is claimed.
