# Can a public quantum measurement add secrecy?

*Separating observation, side information and key derivation*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 08 · v1.0 · CC BY 4.0

[PDF](../pdf/08-measurement-secrecy.pdf) · [Reproduction](../checks.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

A balanced measurement histogram is compatible with both a perfectly predictable bit and a fully secret one. An explicit two-state calculation shows how conditional min-entropy varies continuously between these extremes. Publishing the complete result removes any remaining secrecy of that result. A second argument shows that a deterministic key derived from a local secret and a public transcript cannot be harder to guess than the local secret given that transcript. A public measurement can still provide context binding. These are mathematical statements about a model. All numerical results use constructed state vectors.

## 1. A precise question about quantum encryption

The historical QuantumZero research explored how a measurement record might accompany independently generated local material. Three uses deserve separate names. A record can identify an experiment. It can contribute context to a key derivation. Or a protected physical source may supply fresh private randomness. Each use requires different evidence.

Consider an observer with a quantum memory E. A system A is measured in the computational basis. Use the pure state

> `|ψ⟩ = ( |0⟩|e0⟩ + |1⟩|e1⟩ ) / √2,`

where the two memory states are normalised and c is the absolute value of their inner product. The bit X obtained by measuring A is uniform for every c. The memory available to the observer depends on c. This provides a controlled example where marginal balance is fixed throughout.

## 2. Guessing probability

For an equiprobable pair of conditional states let Δ be half the difference between their density matrices. A two-outcome measurement uses an operator M between zero and the identity for the decision zero. Success is 1/2 + Tr(MΔ). Diagonalising Δ shows that projecting onto the positive eigenspace maximises this expression. This gives the binary minimum-error discrimination rule directly.

## 3. The entire range behind a balanced histogram

Choose a basis with e0 = (1,0) and e1 = (c,√(1−c²)), absorbing an irrelevant phase. The difference operator has trace zero and determinant −(1−c²)/4. Its positive eigenvalue is √(1−c²)/2. Thus

> `P_guess(X | E) = [1 + √(1−c²)] / 2`

> `H_min(X | E) = −log2 P_guess(X | E).`

The second equation uses the operational meaning of conditional min-entropy [1]. Section 08 of checks.py constructs the two-by-two matrix and compares its eigenvalue calculation with the closed form.

| Overlap c | Pr(X = 0) | Optimal guessing | Private bits |
| --- | --- | --- | --- |
| 0 | 0.5 | 1.000000 | 0.0000 |
| 0.50 | 0.5 | 0.933013 | 0.1000 |
| 0.80 | 0.5 | 0.800000 | 0.3219 |
| 0.95 | 0.5 | 0.656125 | 0.6080 |
| 1 | 0.5 | 0.500000 | 1.0000 |

At zero overlap, the memory states are perfectly distinguishable. At unit overlap they are the same physical state. A frequency test on X alone cannot tell those experiments apart, even with unlimited samples of the marginal law. Certification protocols require additional structure and assumptions [2,3].

## 4. Disclosure changes the conditioning

If a public transcript T contains X in full, the observer can read X with certainty. Conditional min-entropy of X given T and E is then zero. A digest of an undisclosed record is a different channel and needs its own leakage analysis. A digest of data that are already public is itself reproducible from those data. No amount of hashing makes that information private.

## 5. A bound for a hybrid input

Let S be a local secret and T the entire public transcript. Let K = f(S,T) be a deterministic output. An observer can apply any guessing procedure for S and then evaluate f using the observed transcript. Every successful guess of S is also a successful guess of K. Collisions might add further successes. Maximising over procedures gives

> `P_guess(K | E,T) ≥ P_guess(S | E,T).`

Consequently the conditional min-entropy of K cannot exceed that of S under the same side information. No independence assumption was needed. A longer output string does not change this bound.

In an HKDF design [4] public application context can differentiate derivations. A design might bind the format version, purpose and a digest of an authenticated record. That supports separation of uses. Authentication of the source, resistance to transcript changes and preservation of the local secret remain independent requirements. The inequality gives an upper bound and supplies no lower bound on actual key strength.

## 6. What to measure next

A physical randomness claim would require a stated trust model, a description of side information, a finite-sample lower bound and an extraction argument. A provenance claim instead calls for canonical record encoding, authenticated origin and a test that distinct contexts remain distinct. A post-quantum key-establishment claim would need a specified key-establishment mechanism and a protocol analysis.

The worked example uses no device, provider result, customer information or private key. It examines one measurement and a deterministic processing rule. Multiplying the one-bit entropy by a number of trials would require additional conditions on memory and dependence.

## References

1. [König, Renner and Schaffner. The operational meaning of min- and max-entropy.](https://arxiv.org/abs/0807.1338)

2. [Pironio et al. Random Numbers Certified by Bell’s Theorem.](https://arxiv.org/abs/0911.3427)

3. [NIST SP 800-90B. Entropy sources for random bit generation.](https://csrc.nist.gov/pubs/sp/800/90/b/final)

4. [Krawczyk and Eronen. RFC 5869, HKDF.](https://www.rfc-editor.org/rfc/rfc5869)

---

Working paper. Shafaet Brady Hussain develops the systems studied. AI assisted source recovery, derivations, programming, analysis and drafting. No independent validation is claimed.
