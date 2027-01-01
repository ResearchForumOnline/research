# Prefix Recovery in V14 under Erasures and Burst Constraints

**Shafaet Brady Hussain** · TalkToAi · 1 January 2027 · Version 1.0 · [ORCID](https://orcid.org/0009-0003-3420-7544)

[Read the paper](V14-Prefix-Recovery.pdf) · [Zenodo DOI](https://doi.org/10.5281/zenodo.25859343) · [Offline reader and verification files](V14-Replication.zip) · [Citation](cite.bib)

How soon can a receiver identify a six-way label when some readings are missing? This study fixes the 32 V14 words and the order in which their bits arrive. Erasures have known positions. A separate full-word check detects changes confined to a single non-wrapping interval.

| Guaranteed recovery | 0 erased | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Label at burst width 9 | 4 | 8 | 10 | 11 | 13 | 14 |
| Whole word at width 9 | 5 | 8 | 10 | 12 | 13 | 14 |
| Label at width 8, profile A | 4 | 7 | 10 | 11 | 13 | 14 |
| Label at width 8, profile B | 5 | 8 | 9 | 12 | 13 | 14 |

Exactly 192 of the 92,160 width-nine layouts minimise every label stopping time. Exactly 96 simultaneously minimise the whole-word times. One is **12, 10, 0, 11, 5, 3, 4, 6, 8, 9, 2, 1, 7, 13**. Coordinates start at the least significant bit, numbered zero. The two optimal label profiles without a burst constraint remain attainable at width eight.

## Try it offline

Extract the [ZIP](V14-Replication.zip) and open **V14-Reader.html** in a browser. It requires no account, network or installation. With the default example, rows 2 and 6 are indistinguishable after slot seven. Read one more slot. Try three losses to see a label recovered while the word is ambiguous. Pick a different order to compare worst-case guarantees.

## Verify the finite proof

With Python 3.10 or later run `python -IB verify.py` from this folder. This checks the 32 words, compares two methods on all 16,384 subsets for both targets, proves the profile counts by finite enumeration and tests the classification. The optional `python -IB verify.py --widths` also groups orders across the three unrestricted profiles by maximum burst width. The longer run visits 29,140,992 order and objective combinations. It reports success after all assertions pass. No third-party packages are required.

The [list of 192 layouts](layouts.csv) uses one row per order. The final column flags the 96 joint optima. The archive includes file checksums for the reader, verifier, CSV, citation and notices. The PDF is distributed separately.

## Scope and earlier work

The [earlier verification paper](https://doi.org/10.5281/zenodo.25809432) characterised four-bit recovery in the absence of erasures. [Two probes after the difference is known](../v14-two-probes-1.1/) lets the reader use the change mask. This experiment fixes a prefix order before a mask is known. The results describe one table. Device performance, combined errors and erasures and worldwide priority remain open.

Hussain developed V14 and requested this extension. OpenAI Codex assisted substantially with the proofs, literature review, software, calculations and writing. Independent peer review is pending.

Original paper, figures and result tables © 2027 Shafaet Brady Hussain under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The source V14 words are from Hussain’s [Quantum Seal V](https://doi.org/10.5281/zenodo.25464668), CC BY 4.0, extracted as decimal integers. New software uses the [MIT licence](LICENSE.txt). Earlier grants and third-party terms remain intact.
