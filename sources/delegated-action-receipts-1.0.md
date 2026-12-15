# Evidence ledger for delegated action receipts

Shafaet Brady Hussain · 15 December 2026 · Working paper v1.0

[Paper](../papers/delegated-action-receipts-1.0.md) · [Reproduction files](../artifacts/delegated-action-receipts-1.0/)

## Sources and their limits

| Source | Use | Evidential limit |
| --- | --- | --- |
| S1. [Hussain, When an approval and an outcome belong together](https://github.com/ResearchForumOnline/research/blob/e8a9686c101d73a9c3afda9adf357ed296c6c930/papers/evidence-and-computation-2026/papers/10-receipt-lineage.md), §§3–6, 13 December 2026 | Prior finite join model and open question about repeated or missing outcomes | Same author. Its 16 contexts are a different fixture. |
| S2. [Hussain, Zero Boundary Algebra 1.1](https://github.com/ResearchForumOnline/research/blob/e8a9686c101d73a9c3afda9adf357ed296c6c930/papers/zero-boundary-algebra-formal-specification-1.1.md), 18 August 2026 | Motivation for retaining history and representing uncertainty explicitly | This study tests one engineering interpretation. It cannot validate the calculus as a whole. |
| S3. [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), §2.1, 30 April 2013 | Vocabulary for distinguishing an activity from the records it uses or produces | No claim of PROV conformance. |
| S4. [RFC 9110 §15.3.3](https://www.rfc-editor.org/rfc/rfc9110.html#name-202-accepted), June 2022 | Example of the difference between acceptance and completion | No live HTTP service was tested. |
| S5. [RagLeap Core base](https://github.com/ragleap/ragleap-core/tree/a96473a3dd315b954dec6cbcdd3182449f407ff8) | Existing approval, signed child start, taint, audit and claim semantics | Identifies the comparison revision. No production measurements. |
| S6. [Contributor revision](https://github.com/ResearchForumOnline/ragleap-core/tree/0e5b41dadc0c33917dcacf2021d87758ff6a6d48) · [diff](https://github.com/ResearchForumOnline/ragleap-core/commit/0e5b41dadc0c33917dcacf2021d87758ff6a6d48) | Exact intervention. See `core/autonomy.py`, `core/agent_loop.py`, `tests/test_subagents.py` and `docs/sub-agents.md`. | A public contribution. Upstream adoption is a separate decision. |
| S7. [Local test summary](../artifacts/delegated-action-receipts-1.0/cases.json) | Case identifiers, results and tested Git blob IDs extracted from the local run | Self-reported local evidence with simulated services. No raw logs or machine identifiers. |
| S8. [Enumeration](../artifacts/delegated-action-receipts-1.0/check.py) · [results](../artifacts/delegated-action-receipts-1.0/results.json) | Exact finite counts for two labelled attempts and six input patterns | Synthetic input. These counts do not estimate service failure rates. |

## Claim map

- C1. The gate can check the identity of a waiting child at claim time. S5 → S6 → S7. A child that is still saving the wait is a retryable case.
- C2. A reply and an external effect are distinct propositions. S3 + S4 motivate the distinction. S6 + S7 test only the local observation.
- C3. A unique attempt ID still permits contradictory observations for the same attempt. S1 + S2 motivate the extension. S8 compares three reconstruction rules against preassigned labels.
- C4. No finite reconstruction rule can decide between a lost response after an effect and silence before the effect when the available records coincide. This is an indistinguishability argument under the observation model in the paper.

The manuscript and ledger are CC BY 4.0. Original reproduction code uses the repository's MIT licence. Referenced projects retain their own terms. AI assisted the implementation, test design, enumeration, analysis and writing.
