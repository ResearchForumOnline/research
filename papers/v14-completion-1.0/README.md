# Sharp completion thresholds for V14 codes

Shafaet Brady Hussain · TalkToAi · Preprint 1.0 · 1 January 2027

[Paper](V14-Completion-v1.0.pdf) · [Programs, editable manuscript and run logs](V14-Completion-checks-v1.0.zip) · [Zenodo](https://doi.org/10.5281/zenodo.25858759) · [ORCID](https://orcid.org/0009-0003-3420-7544)

For binary length-14 codes with two prescribed tags, two XOR symmetries and minimum distance six, we count maximum extensions that keep every starting word at its original coordinates. Every balanced 28-word start has exactly two 44-word extensions. Their intersection is its unique balanced 40-word completion. At 24 words every start still determines that balanced completion, but exactly 43,200 of 302,400 starts have four maximum extensions. A same-half coordinate-pair test identifies these cases and connects the one-in-seven fraction to a 1995 projection count of Draper and Lin. Among all 2,949,120 maximum codes, exactly 2,880 contain a balanced 28-word start, a fraction of 1/1,024. We derive the full distribution of balanced groups and check the counts by two finite enumerations.

## Value for codebook design

A test of at most 30 coordinate pairs detects when committing to the balanced 40 would discard two of four maximum extensions. At 28 balanced words both maximum choices always survive.

## Prior work and reproducibility

[Earlier 32-word theorem](https://doi.org/10.5281/zenodo.25858095). Draper and Lin (1995), Table 2, give the underlying 30 versus 180 split for projected designs. See page 5 for its V14 interpretation.

Run `python bottom_up.py` and `python top_down.py` inside the unpacked archive using Python 3.10 or later without -O. The checks use only the standard library.

Shafaet Brady Hussain developed V14 and directed this investigation. OpenAI ChatGPT and Codex derived the proposed strengthening and counts, researched precedents, drafted the proofs and manuscript, and wrote and ran the checks. AI-assisted preprint without external peer review. No claim of historical priority is made.

Article and original tables under CC BY-NC 4.0. Software under Apache-2.0.
