# Which message did the receiver accept? A finite analysis of ZeroSeal receipts

**Shafaet Brady Hussain** · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544)

Independent working paper · 15 December 2026 · Version 1.0 · [DOI 10.5281/zenodo.25245638](https://doi.org/10.5281/zenodo.25245638)

[Read the PDF](zeroseal-receipt-ambiguity-1.0.pdf) · [Download the paper and replication package](https://zenodo.org/records/25245638) · [Code and tables](../../artifacts/zeroseal-receipt-ambiguity-1.0/)

### Abstract

A receiver signs an acknowledgement for a message that says “OK”. A sender sent “OK” twice. Which copy arrived? Even an ideal signature can leave that question open. This paper counts exactly how many distinct acceptance histories an observer can recover from an unordered collection of receipts.

On a roster of six offers, a digest alone produces 15 distinct logs for 64 possible histories. There are 178 pairs of histories an observer cannot tell apart. Session and sequence number together separate all 64. Reusing one number within a session removes that guarantee. If receipts can disappear, even a fully specified receipt cannot settle what happened to a missing one.

### A minimal witness

Within session A, offer 1 and offer 2 carry the same bytes. In one history the receiver accepts only offer 1. In another it accepts only offer 2. Both histories produce one receipt for the same digest. A session label adds nothing to this example because both offers belong to A. A sequence number separates them.

![Signed field combinations distinguish between seven and 64 logs](figure-1.svg)

*Figure 1. Number of distinct logs under each signed field selection for the six offers in Table 1. Higher values distinguish more histories. S denotes session, N sequence number and D payload digest. The maximum is 64. [Underlying counts](../../artifacts/zeroseal-receipt-ambiguity-1.0/complete-and-loss.csv).*

## 1. What an acknowledgement means

### Observation model

ZeroSeal is a design proposal. This analysis concerns an ideal receipt emitted after a receiving endpoint accepts a message. Assume a known, honest receiver, a fixed event type and one authenticated receipt per acceptance. The observer knows the roster of offers, each accepted at most once. Receipts cannot be fabricated or duplicated. In the complete model every receipt arrives.

The observer sees an unordered multiset of signed field values. Multiplicity is visible. Timing, arrival order, signature randomness and unsigned metadata supply no matching information. A history is the subset accepted. Every subset is allowed, including gaps. If an application enforces a contiguous prefix, this model overstates its possible histories.

| Session | Offer 1 | Offer 2 | Offer 3 |
| --- | --- | --- | --- |
| A | p | p | q |
| B | p | q | p |

*Table 1. Each cell is one offer. Equal labels mean identical payload bytes. The two different payloads have different digest labels. No hash collision is assumed. [Machine-readable roster](../../artifacts/zeroseal-receipt-ambiguity-1.0/roster.csv).*

### Proposition 1. Counting indistinguishable histories

Group offers with equal signed fields into buckets of sizes m₁ through mₖ. Let n be the total size. For bucket j of size m, a receipt count t can take m + 1 values. Exactly C(m,t) accepted subsets yield that count, where C is the binomial coefficient. Buckets vary independently. Consequently

> distinct logs = ∏ⱼ (mⱼ + 1)<br>
> indistinguishable unordered pairs = [∏ⱼ C(2mⱼ, mⱼ) − 2ⁿ] / 2.

For the second formula, count ordered pairs giving the same log. In one bucket sum C(m,t)² over t. Choosing m items from two groups of m according to how many come from the first gives C(2m,m). Multiply across buckets, remove the 2ⁿ pairs of identical histories, then divide by two.

All histories are distinguishable exactly when every bucket is a singleton. A repeated key always supplies two different one-offer histories with the same observation. The logic concerns the signed fields. It holds even if the signature primitive is perfect.

## 2. Which fields carry the information?

### Eight choices on a fixed roster

For a chosen offer, ask whether every history consistent with the observed log agrees on its acceptance. Count one query per offer per history. There are 6 × 64 = 384 queries. In a bucket of size m, a given offer is resolved only at receipt count zero or m. Those extremes give 2 × 2ⁿ⁻ᵐ histories per offer in that bucket.

| Signed fields | Bucket sizes | Logs | Pairs | Largest class | Resolved / 384 |
| --- | --- | ---: | ---: | ---: | ---: |
| Constant | 6 | 7 | 430 | 20 | 12 |
| S | 3, 3 | 16 | 168 | 9 | 96 |
| N | 2, 2, 2 | 27 | 76 | 8 | 192 |
| D | 4, 2 | 15 | 178 | 12 | 96 |
| S and N | Six singles | 64 | 0 | 1 | 384 |
| S and D | 2, 2, 1, 1 | 36 | 40 | 4 | 256 |
| N and D | 2, 1, 1, 1, 1 | 48 | 16 | 2 | 320 |
| S, N and D | Six singles | 64 | 0 | 1 | 384 |

*Table 2. Complete receipts. Constant means the observer learns only the number accepted. Pairs are counted out of C(64,2) = 2,016. The largest class is the greatest number of histories yielding any one log.*

### A calculation by hand

Four p offers and two q offers give 5 × 3 = 15 possible digest logs. A log with two p receipts and one q receipt admits C(4,2) × C(2,1) = 12 histories. Across all logs the pair count is (70 × 6 − 64)/2 = 178. These are alternative histories of the same observation. They are not failed signature checks.

### How much extra information would suffice?

If the largest bucket has size M, a fixed-width tag needs at least the ceiling of log₂ M additional bits to separate its members. Fewer tags force a repeat. Conversely, numbering the members locally from 0 to M − 1 achieves the bound when the roster is shared. D alone needs two extra bits on this roster. This counts only the distinguishing label and excludes authentication and framing costs.

### Changing every payload

Across [all 64 ways to assign p or q](../../artifacts/zeroseal-receipt-ambiguity-1.0/schedule-sweep.csv) to the same six slots, N and D distinguish every history on just eight rosters. For each of three numbers the two sessions must carry opposite labels, giving 2³ choices. S and D never suffice because three slots in a session share only two labels. S and N work on every roster because the pair is unique by construction. These counts describe an exhaustive design, with no claim about how often real people repeat a message.

## 3. Two ways the guarantee can fail

### Reusing a sequence number

Add a seventh offer (A, 1, q) alongside (A, 1, p). Allow both offers to be accepted independently. S and N now create one bucket of two and five singletons. There are 3 × 2⁵ = 96 logs for 128 histories, leaving 32 indistinguishable pairs. Adding D restores all 128 logs on this [extended roster](../../artifacts/zeroseal-receipt-ambiguity-1.0/reused-number.csv). Two offers identical in all three fields would remain indistinguishable.

The six-offer result therefore cannot justify omitting payload authentication. It answers a matching question with a trusted external roster. A receipt covering only S and N cannot independently attest the bytes assigned to that slot.

### Losing receipts

Return to the six offers. Each offer can be absent, accepted with a visible receipt or accepted with a lost receipt. There are 3⁶ = 729 labelled histories and 4,374 offer queries. No probabilities are assigned. A bucket of size m resolves any chosen offer only if all m receipts are visible. Otherwise that offer can be absent in one consistent history and accepted with a lost receipt in another.

Each offer is therefore resolved in 3ⁿ⁻ᵐ histories, one for every assignment outside its bucket. Summing over offers gives the following comparison.

| Signed fields | Complete / 384 | Loss allowed / 4,374 |
| --- | ---: | ---: |
| D | 96 | 198 |
| S and D | 256 | 810 |
| N and D | 320 | 1,134 |
| S, N and D | 384 | 1,458 |

*Table 3. Decidable queries across two different state spaces. The one-third share in the last cell follows from equal counting of three states. It is not an estimate of network reliability.*

### A conservative rule for the proposed system

The [Zero Boundary Algebra 1.1 specification](https://github.com/ResearchForumOnline/research/blob/fb5588c941a94f9311088059af9de73adfb3c836/papers/zero-boundary-algebra-formal-specification-1.1.md) allows a policy to gate emergence. Here a possible policy admits a claim of acceptance only when every consistent history contains that offer. A claim of absence requires the reverse. Keep mixed cases unresolved and flag impossible logs separately. This is a proposed use of the phase labels. No transition proves a receiver honest or an identity binding correct.

## 4. Evidence register for the motivating cases

### Eleven prompts for checking a claim

The case notes suggested a common question. What does an observed record actually establish? I consolidated overlapping accounts under the original eleven case numbers and checked each narrow statement against the linked source. These are purposively selected examples. None enters the counting experiment. Cases 008 and 010 overlap, and the three catalogue dates refer to batches.

| Case | Evidence available at the 15 December 2026 cutoff | Inference still requiring evidence |
| --- | --- | --- |
| 001 | [Reporting on Alibaba Cloud](https://thehackernews.com/2026/12/alibaba-cloud-got-caught-prompt.html) describes instructions returned in command-line errors. | User consent or execution by an agent. |
| 002 | [A joint statement](https://www.anthropic.com/news/joint-statement-cryptography) reports findings from two organisations about cryptography. | Independent replication of a specific result. |
| 003 | [HashiCorp’s 15 December update](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems/78844) reports a CI incident and no evidence of signing-key compromise or exfiltration. | Whether anyone actually took the keys. |
| 004 | [Nature, 5 December](https://www.nature.com/articles/d41586-026-03994-0) reports a proposed disproof of the smooth four-dimensional Poincaré conjecture. | A verdict on the proof from the news item alone. |
| 005 | [Anthropic’s policy notice](https://claude.com/changelog/cyber-safeguards-cryptanalysis) describes restrictions on particular cryptanalysis uses. | How any particular request was handled. |
| 006 | [CISA catalogue](https://github.com/cisagov/kev-data/tree/1f882a9b12d36d6d3d0d29e6b0a02ddba7b501cb) records six additions dated 9 December. | Exposure of any named installation. |
| 007 | The same catalogue records four additions dated 10 December. | Whether remediation succeeded. |
| 008 | The catalogue records one addition dated 11 December. A [Vite advisory](https://github.com/vitejs/vite/security/advisories/GHSA-p4f5-76q4-ffq7) describes affected software. | Impact on a particular project. |
| 009 | [Ledger’s technical report](https://www.ledger.com/blog-os-randomness-signatures-technical-report) describes a signing implementation issue and a fix. | The state of a particular device. |
| 010 | [Follow-up coverage of Vite](https://thehackernews.com/2026/12/attackers-exploit-critical-vite-bug-to.html) reports downstream activity. | Attribution of every local event to that activity. |
| 011 | [Guardio’s SoftSeal report](https://guard.io/labs/softseal---microsoft-365-flaw-let-attackers-forge-emails-from-major-brands) describes misleading authenticated mail. | The purported sender’s intent. |

*The [source manifest](../../artifacts/zeroseal-receipt-ambiguity-1.0/README.md) pins the catalogue revision and specifies how to reproduce the date counts. Vendor findings and secondary accounts remain attributed to their sources.*

## 5. Where the evidence stops

### A receiver is a specific witness

A sender can record a send while a network drops the message. The sender's record is then identical to what it would have been after delivery. A receiver can accept a message on an unattended device. Its acknowledgement is identical whether a person later reads it or walks away. Both examples give two histories with the same evidence and different answers to a stronger question.

This distinction has precedents. [RFC 8098, section 3.2.6.2](https://www.rfc-editor.org/rfc/rfc8098.html#section-3.2.6.2) distinguishes display from reading or understanding. [RFC 9421, section 7.4.2](https://www.rfc-editor.org/rfc/rfc9421.html#section-7.4.2) discusses matching signed components with the target message. [Lowe’s hierarchy of authentication specifications](https://conferences.computer.org/sp/pdfs/csf/1997/1997-lowe-hierarchy.pdf) distinguishes properties of agreement between participants. Here the narrower result is an exact count of ambiguity conditional on the roster and observation model.

### Limits and a test for implementation

The earlier [delegated-action study](https://doi.org/10.5281/zenodo.25241972) asks how conflicting outcomes affect an approved attempt. This study asks whether a receipt even identifies a particular offer. It assumes correct authentication and models neither key management nor encryption. It measures no deployed system, quantum hardware, incident prevention rate or real user behaviour.

To test a future implementation, freeze the roster, send identical payloads in distinct slots, withhold one receipt, and inspect the exported evidence. If the export identifies a slot using the digest alone, look for extra ordering or timing data outside the model. If a missing receipt is reported as rejection, require independent evidence that the log is complete. An application with retries, enforced ordering or multiple receiving devices needs its own history space.

### Reproduction and declarations

Run **python check.py** in the [replication directory](https://github.com/ResearchForumOnline/research/tree/main/artifacts/zeroseal-receipt-ambiguity-1.0) with Python 3.10 or later. It builds multisets for every history, groups them by equality and compares the enumerations with the formulas and four archived CSV files. The optional **--kev FILE** check verifies the exact catalogue bytes and the three date counts. All experiments run offline using the standard library.

*The author proposed ZeroSeal and Zero Boundary Algebra. AI-assisted drafts supplied the cases and design question. OpenAI Codex developed the analysis, software and manuscript with the author's direction. This working paper has not undergone independent peer review. Original text and figures are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is MIT licensed.*
