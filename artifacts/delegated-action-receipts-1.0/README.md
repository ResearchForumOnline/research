# When the right attempt gets two answers

[Manuscript](../../papers/delegated-action-receipts-1.0.md) · [PDF](../../papers/delegated-action-receipts-1.0.pdf) · [Evidence ledger](../../sources/delegated-action-receipts-1.0.md) · [RagLeap PR #2003](https://github.com/ragleap/ragleap-core/pull/2003)

## Reproduce the finite experiment

From the research repository root, run the following with Python 3.10 or later. The script needs only the standard library and runs offline.

```sh
python artifacts/delegated-action-receipts-1.0/check.py
```

The command enumerates the delivery orders, checks the counts by length and the number of input pairs each rule misclassifies, then compares the entire result with [results.json](results.json) and all 139 rows with [histories.csv](histories.csv). It exits with a nonzero status on disagreement. No sampling or random seed is involved.

Each row describes two known attempts A and B. A two-letter delivery token identifies the attempt and its observation. R means the adapter returned a nonempty reply with no recognised failure marker, F means a recognised failure and U means an explicit unknown. The input patterns are silent (no event), reply (R), error (F), uncertain (U), repeat (RR) and disagree (RF). For example, `AR BF AF` assigns conflicting evidence to A and one failure report to B. The expected labels are fixed before delivery order is varied. The final six columns show the two labels assigned by each rule in the paper.

A false return means a rule assigns `returned` to a label whose target is missing, unknown, failure or conflict. It counts a labelling error. The experiment contains no observations of actual remote completion. It does not simulate network latency, a retry schedule or the probability of any input.

## Check the software cases separately

The synthetic checker above does not execute RagLeap. [cases.json](cases.json) records the selected case names, tested file IDs, environment and regression modules. It contains neither raw logs nor private requests. Its 14 focused cases also appear in the broader 366-test run.

Use a separate checkout of [the contributor revision](https://github.com/ResearchForumOnline/ragleap-core/tree/0e5b41dadc0c33917dcacf2021d87758ff6a6d48) for the software tests. Follow the [project CI setup](https://github.com/ResearchForumOnline/ragleap-core/blob/0e5b41dadc0c33917dcacf2021d87758ff6a6d48/.github/workflows/ci.yml) using an **empty, disposable PostgreSQL test database** with pgvector and a name ending in `_test`. Set `DATABASE_URL` for that database and apply `db/schema.sql`. These tests write rows and change settings. Use an isolated Python environment with the project requirements. From that checkout, run the following.

```sh
git rev-parse HEAD
python -m pytest -q tests/test_subagents.py -k "delegated_approval_receipts or child_approval_requires or tool_output_has_no_authority or child_receipt or early_child or child_adapter"
python scripts/ragleap_boundary_scan.py
```

The expected revision is `0e5b41dadc0c33917dcacf2021d87758ff6a6d48`. To repeat the wider selection, run the following in the same test environment.

```sh
python -m pytest -q tests/test_approval_binding.py tests/test_verify_before_delete.py \
   tests/test_agent_loop.py tests/test_subagents.py \
   tests/test_start_record.py tests/test_approval_atomic_claim.py \
   tests/test_result_outcome.py tests/test_approval_expiry.py \
   tests/test_approval_forced_by_channel.py tests/test_approval_message.py \
   tests/test_approval_private_chat.py tests/test_approval_sender.py \
   tests/test_taint_retrieved.py tests/test_connector_policy.py
```

The reported Windows run used Python 3.12.16, PostgreSQL 16.16, an explicitly loaded pytest-asyncio plugin and function-scoped event loops. Its temporary database omitted the vector extension, replaced the two unused vector columns with real arrays and omitted the corresponding indexes. The upstream schema file was left intact. The standard pgvector setup above is preferable for an independent run. The local run used simulated adapters, a scripted planner and captured audit calls. Live delivery, Docker, durable audit ingestion and the entire upstream suite remain outside its scope.

Original checker code is MIT licensed under the [archive terms](../../LICENSE.md). The paper and accompanying explanatory text are CC BY 4.0. RagLeap code retains its own licence.
