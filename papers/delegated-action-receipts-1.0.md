---
title: "When the right attempt gets two answers"
author: "Shafaet Brady Hussain"
date: 2026-12-15
version: "1.0"
status: "Working paper, independent software study"
license: "CC BY 4.0"
---

# When the right attempt gets two answers

*Approval and outcome evidence for delegated actions*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544)

15 December 2026 · Working paper 1.0 · CC BY 4.0 · [DOI 10.5281/zenodo.25241972](https://doi.org/10.5281/zenodo.25241972)

[PDF](delegated-action-receipts-1.0.pdf) · [Data and code](../artifacts/delegated-action-receipts-1.0/) · [Evidence ledger](../sources/delegated-action-receipts-1.0.md) · [RagLeap PR #2003](https://github.com/ragleap/ragleap-core/pull/2003)

## Abstract

An owner approves a delegated action. Later, two reports name the same attempt. One reports a failure and the other records a reply. Which should the record retain? I compare three ways of reconstructing evidence across 139 synthetic delivery histories. Keeping the last report per attempt mislabels 112 of 278 attempt records. Retaining the distinct report types reproduces all preassigned labels in this model. Separately, 14 new tests exercise a proposed RagLeap Core change that links approval to a waiting child and distinguishes dispatch intent from an adapter’s response. Neither experiment establishes a remote effect.

## 1. A receipt answers a specific question

Consider a child agent authorised to send one update. Its adapter gives a nonempty reply, then a separate observer reports failure for the same attempt. Suppose a second attempt has an intent but no report. The earlier study [1] asked which records belong together. Here every report has a correct identity. Even so, discarding a report changes what an operator sees.

| Evidence in arrival order | Last report for the action | Last report per attempt | Retain distinct reports |
| --- | --- | --- | --- |
| A replies, A reports failure | Failure for both | A failure, B missing | A conflict, B missing |
| A reports failure, A replies | Reply for both | A reply, B missing | A conflict, B missing |

Both rows contain the same evidence. Arrival order changes two summaries. The third preserves the disagreement so a reviewer can ask whether the reports describe different stages or one supersedes the other.

The information loss is irreversible. A lone failure report and a reply followed by a failure have the same final observation. Any rule given only that observation must treat the two alike. A correct attempt ID cannot restore discarded history.

> A missing report leaves a gap in the record. An explicit unknown records that an observer could not decide. A conflict records disagreement. Each calls for a different follow-up.

<!-- page -->

## 2. How much information does an overwrite lose?

Hold the child, action and policy fixed. Two intent records identify attempts A and B. Each receives one of six input patterns. A reply R means a nonempty return without a recognised failure marker. F denotes a reported failure. U records explicit uncertainty. The target label is assigned to the input before its events are ordered.

| Input | Events | Target | Input | Events | Target |
| --- | --- | --- | --- | --- | --- |
| Silence | None | Missing | Uncertain | U | Unknown |
| Reply | R | Returned | Repeat | R, R | Returned |
| Error | F | Failure | Disagree | R, F | Conflict |

The checker forms all 36 ordered pairs of patterns and generates every distinct ordering of their attempt-labelled events. It counts identical copies only once per ordering. Thus an R for A followed by an R for B differs from the reverse, while two identical reports for A can be exchanged freely. The empty history counts once.

### Three reconstruction rules

The first copies the action’s latest observation to both attempts. The second keeps each attempt’s latest observation. The third collects the distinct observation types per attempt. It assigns missing to an empty set, the observed type to a singleton and conflict to a larger set. Full records remain available for review. The third rule directly implements the target convention, so zero mismatches check internal consistency.

| Rule | Wrong histories / 139 | Wrong labels / 278 | False returns | Order-sensitive pairs / 36 |
| --- | --- | --- | --- | --- |
| Last for action | 120 | 170 | 86 | 21 |
| Last for attempt | 88 | 112 | 56 | 11 |
| Set for attempt | 0 | 0 | 0 | 0 |

A wrong history has at least one wrong label. A false return assigns “returned” where the target differs. A pair is order-sensitive if at least two permutations give different output pairs. Longer inputs admit more orders. These totals describe the enumerated histories and carry no estimate of field prevalence.

### Independent count

For a history of length n, divide n! by the product of the factorials of identical event counts. Grouping the histories by lengths zero through four gives 1, 6, 24, 54 and 54. Fix a conflict at A. Across the six choices for B there are 2 + 3 × 6 + 12 + 24 = 56 histories. The last report for A always hides its conflict. By symmetry B adds 56 wrong labels. Both attempts conflict in 24 histories, leaving 112 − 24 = 88 distinct histories with errors. Swapping the two reports of a conflict shows why exactly 56 wrong labels are false returns.

<!-- page -->

## 3. What the proposed RagLeap change tests

RagLeap already signs child starts and checks pending approvals [5]. The proposed change [6] connects these two checks when an owner approves a delegated tool action. It uses the existing database and audit path. The offline reconstruction experiment is separate. The contribution does not add retries or a reconciliation service.

### From approval to observation

**At proposal.** The loop supplies the child’s run ID. A domain-separated message authentication code binds that ID alongside the action and policy commitments. The short owner reference stays the same. Previously queued approvals retain their earlier semantics.

**At claim.** The gate locks the waiting child in the pending action’s transaction. It checks the role, cancellation flag, waiting action ID, signed start and available tools. A reply that arrives before the wait is saved remains retryable. A successful claim commits before adapter I/O.

**At dispatch.** The intent and outcome events share a child ID, action ID, fresh attempt ID and hashes of the action and policy. The gate emits `child_dispatch_intent` before the call. It uses `child_adapter_outcome` to report a return, recognised failure or uncertainty. A nonempty reply contributes a SHA-256 digest. The paired events omit the raw request and reply.

The distinction also matters for authority. The owner may approve a fetch because a page contains useful information. The page then asks the child to collect a local file. The receipt can help link that reply to the fetch. The tainted child still needs fresh approval for the file read.

### What the tests actually exercised

| Test group | Cases | Observed behaviour in the scripted run |
| --- | --- | --- |
| Adapter response | 3 | A reply, failure marker and empty response produced distinct labels. Repeated approval made no second call. |
| Exception and early reply | 2 | A timeout produced unknown. A premature answer left the action available for a later approval. |
| Identity and state | 5 | Signature edits, a changed task, cancellation and a detached wait stopped dispatch. |
| Untrusted output | 4 | A page requested a file read or webhook. Both required new approval after either an automatic or an approved fetch. |

The 14 cases passed. They are included in 366 passing tests across 14 selected modules [7]. The run used Python 3.12.16, PostgreSQL 16.16, a scripted planner, simulated adapters and captured audit calls. The temporary database used arrays for two unused vector columns and omitted their indexes. Docker, live providers and the full upstream suite were outside the run.

<!-- page -->

## 4. What can a reviewer conclude?

### A limit on any local reconstruction rule

Suppose the only surviving evidence is an intent and a timeout. In world one, a remote service applied the update and the response was lost. In world two, the request never reached the service. The two local records are identical. Every deterministic function of those records must give the same answer in both worlds. Any definite answer about completion is therefore wrong in at least one world.

A new observation can break the tie. A reviewer could look up an independently recorded destination transaction tied to this attempt. A local digest permits comparison with a candidate reply, but says nothing by itself about who sent the reply. Even an HTTP 202 response can precede completion [4].

### Scope and next experiment

The model uses the evidence-history idea in Zero Boundary Algebra [2] and the distinction between an activity and its records in PROV-DM [3]. The set rule is appropriate for reports about the same stage when no trusted precedence exists. A later, authoritative correction needs a different rule. The checker groups reports by type and cannot distinguish different payloads with the same type.

The proposed events use best-effort logging. A crash can leave an intent without an outcome. Automatic actions are outside the new approval pair. The tests cover the local call boundary and cannot determine whether an external service produced an effect.

A follow-up study could use a controlled destination with its own append-only log. Assign attempt IDs before transmission, vary response delay and loss, and keep the destination log hidden from the reconstruction rules. Compare their decisions with that log after the run. Report unresolved cases, false completion claims and repeated effects separately.

## Sources and reproduction

[1] S. B. Hussain. [When an approval and an outcome belong together](https://github.com/ResearchForumOnline/research/blob/e8a9686c101d73a9c3afda9adf357ed296c6c930/papers/evidence-and-computation-2026/papers/10-receipt-lineage.md). Working paper 10, 13 December 2026, §§3–6.

[2] S. B. Hussain. [Zero Boundary Algebra 1.1](https://github.com/ResearchForumOnline/research/blob/e8a9686c101d73a9c3afda9adf357ed296c6c930/papers/zero-boundary-algebra-formal-specification-1.1.md). Formal specification, 18 August 2026.

[3] W3C. [PROV-DM, The PROV Data Model](https://www.w3.org/TR/prov-dm/), §2.1, 2013.

[4] R. Fielding, M. Nottingham and J. Reschke. [HTTP Semantics, RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#name-202-accepted), §15.3.3, 2022.

[5] RagLeap Core. [Base revision a96473a](https://github.com/ragleap/ragleap-core/tree/a96473a3dd315b954dec6cbcdd3182449f407ff8). Approval, audit and delegation code.

[6] ResearchForumOnline. [Contributor revision 0e5b41d](https://github.com/ResearchForumOnline/ragleap-core/tree/0e5b41dadc0c33917dcacf2021d87758ff6a6d48) and [upstream review #2003](https://github.com/ragleap/ragleap-core/pull/2003). Independent proposal.

[7] S. B. Hussain. [Code, case summary and 139 histories](https://github.com/ResearchForumOnline/research/tree/main/artifacts/delegated-action-receipts-1.0) · [Evidence ledger](../sources/delegated-action-receipts-1.0.md). Run `python check.py` inside the artifact directory.

**Disclosure.** The author proposed this contribution. OpenAI Codex assisted with implementation, test design, execution, analysis and drafting. This working paper has not been independently validated and implies no upstream endorsement.
