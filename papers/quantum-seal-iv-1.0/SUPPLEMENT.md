# Secondary test design · 20 December 2026

Added while the jobs were queued or running. Main scoring and positive verdict remain exactly as in PLAN.md. No extra device shots. Only public data and throwaway test keys are in scope.

## Operational question

Can the precise physical record enter a key operation without a separate pass flag? Use the ordered Q1 and Q4 outcomes from every shot in one block as public context in standard HKDF-SHA-256. Include an independent random salt and purpose label. The input key material for the second wrapping key is a fresh secret root B. Protect a new random file key by AES Key Wrap under independent A and the derived B key in succession. Encrypt only local dummy bytes under AES-256-GCM with a fresh nonce. The ordinary control has the same two roots and does not depend on records.

Test equal copies, missing data and other records, omissions of either custodian, normal two-key recovery, and a record created by local classical software. Run on all six paired and six no-CZ blocks. Compare the two complete readbacks from the provider for the input material. Check whether a copy suffices offline. One host models both approvals. We test data flow, not key strength, hardware identification, certification, production key management or device-independent secrecy. Keys stay in volatile process memory during normal execution. Never write them to the archive.

## Conditional value at separated stations

Design calculation for a future independently isolated service, not a p-value for these measurements and not part of the main decision. Consider 1,200,000 fresh independent groups with a mean score requirement of at least 83.05%. Use one unit per group with score from 0 to 1. Assume a hard four-bit limit, unpredictable uniform inputs unknown to the wrong endpoint, no side channels, preassigned trials and no discarded failures. Evaluate the conditional-mean upper-tail bound for the best classical strategy and report a design calculation for the lower tail at the forecast rate. Keep actual file permissions independent of any score in this study.
