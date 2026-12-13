# How much uncertainty can a second factor add?

*Length, dependence and recovery in the ZMath dual-key vault*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 06 · v1.0 · CC BY 4.0

[PDF](../pdf/06-vault-factors.pdf) · [Reproduction](../checks.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

The public ZMath Shield vault encrypts a payload under a passphrase-derived key and encrypts the resulting object under a second key derived from a visual sequence. An exact count gives 967,680 admissible patterns. Their maximum possible min-entropy is 19.884 bits, falling to 17.884 under uniform length selection and 16.399 under an illustrative short-length preference. A conditional model shows how shared generation habits can remove the increment entirely. The analysis also gives dependency-free recovery bounds and quantifies the cost of constraining the distribution of lengths.

## 1. The unit of analysis

The subject is version 1 of the local dual-key note and attachment vault [1]. Two distinct questions matter to a user who archives encrypted material. How unpredictable is the second input given the first? How likely is the owner to retain both inputs? Counting cipher layers answers neither question.

The pattern is an ordered sequence of six to nine distinct points from a nine-point grid. The exact input rules matter. An alternative interface that automatically inserts intermediate points would have a different input distribution.

This study analyses only the published input rule. The mathematical model makes no assumption that the two factors are independent, or that every user samples the space uniformly. The operating conditions of authenticated encryption and password-based derivation [2,3] need a separate analysis.

## 2. Counting the space

At length k there are nine choices followed by eight and so on, yielding N_k = 9!/(9−k)!. The total is the sum over the four accepted lengths. A permutation iterator independently checks each count. The result counts legal inputs without making assumptions about how people choose them.

## 3. Three different sampling laws

For random pattern P, min-entropy is the negative base-two logarithm of the greatest individual pattern probability. With length probabilities q_k and uniform selection within each length, the greatest probability is the largest q_k / N_k.

| Length | Sequences | Share if all sequences equiprobable |
| --- | --- | --- |
| 6 | 60,480 | 6.25% |
| 7 | 181,440 | 18.75% |
| 8 | 362,880 | 37.50% |
| 9 | 362,880 | 37.50% |

If every sequence is equally probable, the entropy is log2(967680) = 19.884 bits. If each length is equally probable, any particular six-point sequence has probability 1/241920, giving 17.884 bits. Selecting lengths with probabilities 0.7, 0.1, 0.1 and 0.1 yields 16.399 bits. All three laws are artificial. Human input behaviour was never sampled.

A revealing property of this grid is that the final point is forced once eight distinct points have been chosen. Increasing the prescribed length from eight to nine therefore adds exactly zero possibilities. Extra interaction does not necessarily buy extra uncertainty.

## 4. Dependence between inputs

Let W denote the passphrase. For an observer given W, average optimal prediction probability for P is

> `G(P|W) = Σ_w Pr(W=w) max_p Pr(P=p | W=w).`

Its negative log gives conditional min-entropy in the classical guessing model [4]. If P is independent of W, this equals the unconditional value. If both inputs come from the same deterministic mnemonic and W determines P, the conditional value is zero even when marginal counts look good.

For an illustrative mixture suppose a deterministic pattern is used with probability t, and an independent uniform pattern otherwise. Given W, the maximum probability is t + (1−t)/967680. Even t = 0.01 reduces the conditional value to about 6.64 bits. This is a sensitivity calculation, not an estimate of user habits.

## 5. A separate recovery calculation

Let p and q denote the probabilities of retaining the two inputs until a future restore. With no dependence information, the probability of retaining both lies between max(0,p+q−1) and min(p,q), by the union bound and inclusion. For p = 0.98 and q = 0.90 the interval is 0.88 to 0.90. Independence gives 0.882.

The usefulness of a second factor depends on how separately it is managed and whether an authorised owner can reproduce it precisely. Recovery testing with disposable sample content can identify input-encoding mistakes without moving private records into a study.

## 6. Reproduction and interpretation

Which distribution of lengths maximises uncertainty? Set M = max_k q_k/N_k. Then 1 = Σ_k q_k ≤ M Σ_k N_k. Equality requires every length to satisfy q_k = M N_k. Thus the unique optimal length law under uniform sampling within lengths is the share column in section 3. Choosing a length uniformly costs exactly two bits in this example.

Counting possible choices cannot quantify an individual’s selection habits or certify a device. In particular, conditional min-entropy of a user choice is a different quantity from the cost of evaluating a cryptographic construction.

Section 06 of checks.py reproduces the combinatorics. A future usability experiment should specify a retention interval, collect only anonymised lengths and recovery outcomes with consent, and keep all real secret values outside the dataset.

## References

1. [Hussain, S. B. Public ZMath Shield dual-key input rules.](https://github.com/ResearchForumOnline/ZMath/tree/c0282a73df572314a1a4738511a2d8bccef65492/dual-key)

2. [NIST SP 800-38D. Galois/Counter Mode.](https://csrc.nist.gov/pubs/sp/800/38/d/final)

3. [RFC 8018. Password-Based Cryptography Specification.](https://www.rfc-editor.org/rfc/rfc8018)

4. [König, Renner and Schaffner. The operational meaning of min- and max-entropy.](https://arxiv.org/abs/0807.1338)

---

Working paper. Shafaet Brady Hussain develops the systems studied. AI assisted source recovery, derivations, programming, analysis and drafting. No independent validation is claimed.
