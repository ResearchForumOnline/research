"""Count records, DOI identities and note locators for synthetic examples."""

from collections import Counter
from dataclasses import dataclass, replace
import json
import re


@dataclass(frozen=True)
class Record:
    title: str
    doi: str | None
    locators: tuple[str | None, ...]


def canonical_doi(raw: str | None) -> str | None:
    """Normalize the explicitly supported subset of DOI representations."""
    value = (raw or "").strip()
    if not value:
        return None
    doi = value.lower().removeprefix("https://doi.org/")
    if not value.isascii() or not re.fullmatch(r"10\.[0-9]+/[a-z0-9._;()/:-]+", doi):
        raise ValueError(f"DOI representation outside the supported subset: {raw!r}")
    return doi


def audit(records: tuple[Record, ...]) -> dict[str, int]:
    doi_counts = Counter()
    unidentified_records = 0
    note_rows = 0
    located_notes = 0

    for record in records:
        doi = canonical_doi(record.doi)
        if doi is None:
            unidentified_records += 1
        else:
            doi_counts[doi] += 1
        note_rows += len(record.locators)
        located_notes += sum(bool((locator or "").strip()) for locator in record.locators)

    return {
        "records": len(records),
        "unique_dois": len(doi_counts),
        "duplicate_doi_rows": sum(count - 1 for count in doi_counts.values()),
        "records_without_doi": unidentified_records,
        "note_rows": note_rows,
        "notes_with_locator": located_notes,
    }


def scenarios() -> dict[str, tuple[Record, ...]]:
    locators = ("section 1", "section 2", "table 1")
    first = Record("Synthetic methods A", "10.99999/synthetic-a", locators)
    second = Record("Synthetic methods B", "10.99999/synthetic-b", locators)
    third = Record("Synthetic methods C", "10.99999/synthetic-c", locators)
    baseline = (first, second, third)

    return {
        "baseline": baseline,
        "duplicate_doi": baseline + (
            replace(first, doi=" HTTPS://DOI.ORG/10.99999/SYNTHETIC-A "),
        ),
        "missing_locator": (
            replace(first, locators=(None, *first.locators[1:])), second, third,
        ),
        "missing_doi": (first, second, replace(third, doi=None)),
        "same_title_distinct_doi": (first, replace(second, title=first.title), third),
    }


def main() -> None:
    results = {name: audit(records) for name, records in scenarios().items()}
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
