# Verifying V14 burst detection and the six-label minimum

**Shafaet Brady Hussain** · 30 December 2026 · Preprint 1.0 · [DOI 10.5281/zenodo.25809432](https://doi.org/10.5281/zenodo.25809432)

[Paper](V14-verification.pdf) · [Interactive demonstration](https://talktoai.org/research/v14-verification/) · [Replication ZIP](V14-replication.zip) · [BibTeX](cite.bib) · [Reuse](REUSE.md)

[Burst proof](replication/Burst/REVIEW.md) · [Six-label proof](replication/Directions/README.md) · [Joint count](replication/joint.py) · [Earlier work](replication/Literature/Precedence.md) · [Search record](replication/Literature/Search-record.md)

Can the first four bits of a valid 14-bit word give you the minimum message for exact scoring while the full layout still detects every burst spanning up to nine slots? **Yes. Exactly 2,304 of the 92,160 eligible orders for the specified V14 table do this.**

| Question | Finding |
|---|---|
| Which selections work? | The same 45 selections out of 1,471,442,973 per specified parent. |
| What happens in ordinary order? | For the labelled table, 136 of the 57,312 directed substitutions spanning up to nine slots escape detection. A successful layout misses zero. |
| How many messages? | Six. The difference on its own scores at most 728 of 1,024 uniformly weighted ordered writes. With a six-way message all 1,024 are correct. |
| Is there another optimum grouping? | Exactly one partition, up to names. Two four-bit sets determine it. |
| Can the necessary bits sit together? | 9,216 layouts have a four-slot block. 2,304 put it first, allowing either set in any known order. |

## Try it

In order of arrival, read original coordinates `0,10,11,12,5,3,4,6,8,1,2,7,9,13`, with coordinate zero the least significant bit. The first four bits are a,b,c,d. The label is `(b XOR c, a + (c XOR d))` with ordinary integer addition. Read the label from a valid old word. The decoder must also know the entire XOR difference between old and new words. A strict receiver still checks the complete received word.

The result concerns one aligned, non-wrapping 14-bit word. It counts layouts and messages. It shows no general speedup or quantum advantage. The minimum of six messages and an eight-message alternative both use three fixed binary digits.

## Origins and evidence

The [20 December vocabulary](https://doi.org/10.5281/zenodo.25464668) fixes the words and labels. The [burst](https://doi.org/10.5281/zenodo.25561897) and [score](https://doi.org/10.5281/zenodo.25567741) preprints of 23 December gave the original finite results. The new calculations establish the unique grouping, identify precisely which two of seven candidate projections attain six and count the joint layouts. The supplement includes a dated literature appendix and explains which parts follow from earlier methods. Worldwide priority remains open.

Hussain formulated the original problems and commissioned the follow-up. OpenAI Codex produced the additional computations, proofs, literature screening and manuscript. Separate AI sessions used the same project and source definitions. This is internal computational replication without external peer review.


## Reproduce the study

Browse the [32 archived files](replication/) or extract the ZIP. Inside the replication directory run `python -IB run.py` with Python 3.10 or newer and Node.js installed. The five verifiers require no network access. The [checksums](replication/SHA256SUMS) cover every other file in that directory. A Git checkout should preserve the original line endings. For an independent test, Table 1 in the paper contains the full labelled instance.
