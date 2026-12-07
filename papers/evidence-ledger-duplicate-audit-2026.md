---
title: "When a Citation Row Is Counted Twice"
author: "Shafaet Brady Hussain"
date: "2026-12-07"
status: "Working note and synthetic reproduction"
---

# When a Citation Row Is Counted Twice

A literature review can count more records and notes after importing a duplicate even when its set of identified sources has stayed the same. This working note shows how that happens in a small synthetic evidence ledger. The accompanying [Python example](../artifacts/evidence-ledger-audit-2026/README.md) runs offline and prints the counts behind the table.

## Method

The baseline has three invented bibliographic records. Each has a distinct DOI-shaped identifier and three notes with section or table locators. Four comparisons each change a single property of that baseline.

1. Append the first record again, with its DOI written as an uppercase resolver URL padded with whitespace.
2. Remove one note locator from the first record.
3. Remove the DOI field from the third record while keeping its note locators.
4. Give the second record the same title as the first while retaining their distinct DOI identifiers.

The script counts the incoming records, the distinct non-blank DOI identities, duplicate DOI rows beyond the first, and records with no DOI. For the supported subset of input formats, it trims whitespace, removes the HTTPS DOI resolver prefix and matches ASCII letters case-insensitively. Each note contributes to the locator count when it contains a non-blank label. The denominator for locator coverage is the number of note rows in each case.

## Results

| Case | Records | Distinct DOIs | Duplicate DOI rows | Records without DOI | Notes with a locator |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 3 | 3 | 0 | 0 | 9/9 |
| Duplicate DOI | 4 | 3 | 1 | 0 | 12/12 |
| Missing locator | 3 | 3 | 0 | 0 | 8/9 |
| Missing DOI | 3 | 2 | 0 | 1 | 9/9 |
| Same title, distinct DOIs | 3 | 3 | 0 | 0 | 9/9 |

The duplicate raises both the record and note totals by one third while keeping locator coverage at 100%. A review dashboard that displays only row totals and locator coverage would miss that the extra three notes repeat an existing record. Removing a note locator affects the locator measure while leaving the DOI counts intact. Removing a DOI affects the identity measure while leaving the note locators intact.

## How to interpret the counts

Report the record count, the duplicate count, the unresolved identity count and the locator numerator and denominator together. This follows the spirit of the [PRISMA 2020 flow diagrams](https://www.prisma-statement.org/prisma-2020-flow-diagram), which track the flow of records and reports through a systematic review. The [W3C PROV Data Model](https://www.w3.org/TR/prov-dm/) provides broader vocabulary for recording the entities, activities and agents involved in producing a result.

The input accepts a small subset of DOI spellings. [Crossref's display guidelines](https://www.crossref.org/display-guidelines/) recommend a full HTTPS resolver URL, and the [DOI Handbook, section 4.3.4](https://www.doi.org/doi-handbook/DOIHandbook_2025.pdf#page=38) describes case comparison for DOI names. Matching a DOI name groups records that present the same identifier. Multiple DOI names can still describe versions or related reports of one study, and an identical title can be ambiguous. A reviewer still needs to check the registry and source text, resolve uncertain identities and see whether each locator supports its note.

The reported numbers describe five invented cases. They do not estimate how often duplicates occur in real reviews or evaluate a search system, language model or published research tool. AI assisted in drafting the note and example. The counts were reproduced from the accompanying script.
