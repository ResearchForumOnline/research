# When an approval and an outcome belong together

*A finite model of evidence joins for delegated actions*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 10 · v1.0 · CC BY 4.0

[PDF](../pdf/10-receipt-lineage.pdf) · [Reproduction](../checks.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

An approval describes what may happen. An outcome describes what was observed. A trustworthy workflow needs evidence that the two describe the same action. This study defines a two-stage receipt relation, quantifies false matches caused by dropping identifying fields and shows how uniqueness constraints alter the count. In a balanced fixture with sixteen contexts, matching only the action label admits 112 incorrect cross-context pairs. Matching three of four independent coordinates admits sixteen. A separate state machine prevents queued work from being recorded as completed.

## 1. A temporal problem

A workflow planner may know an approved intent, a delegated run and an expected destination before dispatch. The external result normally exists only afterwards. Demanding that result as a precondition makes successful execution circular. Treating the approval alone as proof of completion erases an essential distinction.

The proposal builds on the evidence status and retained history of Zero Boundary Algebra [1] and the separation of entities, activities and agents in PROV-DM [2]. It is a standalone synthetic design. It contains no data or implementation details from an external deployment.

## 2. Records and states

Let a context x contain the approved action, run within the action, object version and destination. Let the intent bind x and a policy version before dispatch. A dispatch event references the exact intent and carries an attempt identifier. An outcome references that dispatch and includes the observed result, source and an evidence commitment. A verifier evaluates the relationship between the records under a specified trust policy.

A minimal history passes from proposed to authorised to dispatched. After dispatch, the status remains unobserved until evidence establishes an outcome. A failed result is an observed outcome. An absent result is unknown. Cancellation after a dispatch does not demonstrate that an external effect never occurred. A retry receives its own attempt identifier.

## 3. An exact false-match count

Fix policy and attempt for this experiment. Give each of the four context coordinates two values. Create exactly one intent and one outcome per context. The true relation is equality of all four coordinates. Compare every intent with every outcome. A test retaining k coordinates accepts 2^(4−k) outcomes per intent. One is correct.

> `False matches = 16 [2^(4−k) − 1].`

| Retained fields | Accepted pairs | Correct | Incorrect |
| --- | --- | --- | --- |
| 0 | 256 | 16 | 240 |
| 1 | 128 | 16 | 112 |
| 2 | 64 | 16 | 48 |
| 3 | 32 | 16 | 16 |
| 4 | 16 | 16 | 0 |

Section 10 of checks.py checks all sixteen field subsets. Any subset of the same size has the same result in this balanced construction. The table counts admissible pairs. It supplies no estimate of how frequently an actual workflow would choose one.

## 4. General form and the role of identifiers

A projection partitions N records into groups of sizes n_i. Under one outcome per intent, a projected equality join produces Σ_i n_i² pairs. Only N pairs represent the true mapping. Thus the number of false matches is

> `Σ_i n_i(n_i − 1).`

The proof counts ordered pairs within each group and removes its diagonal. With a fixed number of groups, imbalance increases this collision count. Moving one record from a larger group of size a to a smaller group of size b reduces the count by 2(a−b−1) when a exceeds b+1.

A globally unique, authenticated dispatch identifier can act as a sufficient join key if its referenced record immutably binds the entire context. In that case every group is a singleton. The claim is about retained information, not a demand to repeat every field on the wire.

## 5. A reconciliation rule

First check that the authorisation covered the exact intended context at the relevant time. At dispatch verify its scope, bind the attempt to the immutable record and retain an event even when the transport returns no result. Later, verify the source of the outcome and resolve its reference back to the attempt and authorised context. An unresolved, contradicted or unauthenticated result must remain separately classified.

A repeated delivery of an identical receipt can be recorded as a duplicate. Two incompatible outcomes for one attempt require reconciliation. An authenticated acknowledgement of acceptance establishes acceptance only. Completion requires evidence with the relevant semantics. The receiver may have carried out an action even when the acknowledgement was lost.

If records use JSON, both parties must agree which fields are committed and how those bytes are serialised. A canonicalisation scheme such as RFC 8785 [3] addresses byte consistency within its domain. It cannot make an untrusted statement true. Similarly, evidence recorded from an external system supplies observations and has no authority to expand the original permission.

## 6. Limits and validation plan

The example assumes a complete set of unique outcomes. With missing or repeated outcomes, group sizes for the two tables differ and correct pairs must be labelled independently. Real systems may use many-to-one operations, changes of policy or partial effects. Those cases require an explicit outcome relation.

A prospective study should use a synthetic adapter that records the true dispatch mapping independently, vary outcome delay and duplication, and report false completion, unresolved actions and recovery time separately. The present result establishes a precise baseline for identity loss. It offers no delivery guarantee.

## References

1. [Hussain, S. B. Zero Boundary Algebra 1.1. Formal specification.](https://zenodo.org/records/21987913)

2. [W3C. PROV-DM, The PROV Data Model.](https://www.w3.org/TR/prov-dm/)

3. [RFC 8785. JSON Canonicalization Scheme.](https://www.rfc-editor.org/rfc/rfc8785)

---

Working paper. Shafaet Brady Hussain develops the systems studied. AI assisted source recovery, derivations, programming, analysis and drafting. No independent validation is claimed.
