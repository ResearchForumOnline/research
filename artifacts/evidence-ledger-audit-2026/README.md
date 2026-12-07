# Evidence ledger duplicate audit

Run this teaching example with Python 3.10 or later. From the research repository root:

```console
python artifacts/evidence-ledger-audit-2026/audit.py
```

The command prints a JSON report for five sets of invented bibliographic records. It uses the Python standard library and runs offline. For example, compare the `baseline` and `duplicate_doi` entries. The number of records rises from three to four and the note rows rise from nine to twelve, while the number of distinct DOI identities stays at three.

The DOI strings are fictional fixture values. The program counts non-empty note locators and groups records with the same normalized DOI. DOI registration, locator accuracy and source independence require separate evidence. See the [working note](../../papers/evidence-ledger-duplicate-audit-2026.md) for the full methods and limitations.

The original reference code is available under MIT and the working note under CC BY 4.0. See the [repository licence](../../LICENSE.md).
