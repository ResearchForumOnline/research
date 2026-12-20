# Additional shots requested after submission began

20 December 2026 UTC. The initial design is preserved as PLAN.md. The larger experiment follows the author's scale request while the first batch series was queued. No outcome from that series entered the extension design. The same non-commercial research scope applies. Keep all declared observations, including the first 65,536, and no replacements for completed jobs.

1. Quantum Seal delivery identity. Keep 16 original jobs on Q1 and Q4. Add five blocks of the same four settings. Each setting gets four jobs of 116,724 and one of 116,720, for 600,000 including the initial jobs. Total 2,400,000 new shots.
2. Dual-key release and recovery. Five separate blocks of 120,000 per setting, 2,400,000 different shots. Same pair circuit, physical qubits and readout marker. Change the reference preparation to |++>, expecting X agreement to pass and Z to fail the same 85% rule.
3. Interleave the two extended series in submission order, with rotating setting order. Completion order can vary. The public replay is an additional 1,200,000 historical records. Never count it as fresh hardware.

Both application tests run on every job so each test also has a cross-check on the other cohort. Report primary cohort results separately. Two logical offers carrying identical bytes per job plus a retry of each. Each offer uses an independent data key. Store the accepted receipt under a unique session and sequence with a commitment to the source and delivery. A retry must return the same signed receipt without a second database insertion. A different manifest must not inherit an existing receipt. Contrast with grouping solely by payload identity.

Use separate worker processes holding ephemeral key-wrapping and approval keys. Bind the two approvals to the same offer and validity interval with distinct identities and roles. Enumerate negative and positive controls, a restart after commit and a rollback before commit. Receipt signing and release run on a single host. This does not establish independent administrators, irreversible external delivery or resistance to a compromised machine. Publish no secret keys. No key material is derived from a quantum result. No additional physical operations are performed for logical tests.

This extension supersedes the total logical-delivery count in PLAN.md. Retain the initial cohort as a named stratum, report the pre-existing data separately and freeze the new program manifest before launch.
