# Optimal nine-bit burst detection in two 42-word constant-weight codes

**Shafaet Brady Hussain** · [ORCID](https://orcid.org/0009-0003-3420-7544) · 23 December 2026 · Preprint 1.0

[Read the paper](V14.pdf) · [LaTeX source](V14.tex) · [Verification output](verification.txt) · [Previous study](https://doi.org/10.5281/zenodo.25464668)

We classify the 32-word subsets of two specified binary constant-weight codes of length 14 and size 42 which detect every single substitution burst of span at most nine after coordinate permutation. Exactly 45 of 1,471,442,973 choices qualify per parent. The two lists coincide. All winners form a single orbit under a 360-element subgroup and admit exactly 92,160 labelled orders each. A finite proof by forced projections and an alternative transversal enumeration are supplied. This extends the layout example in Quantum Seal V.

## Reproduction

Python 3.10 or later, standard library only. The expected maps use one-based group indices matching Table 1. Coordinate numbering starts at bit zero on the right. Run the following in this directory with assertions enabled.

~~~sh
python verify.py
~~~

Build the manuscript with `tectonic V14.tex`. The first build can require a TeX package download. The verification runs offline and submits no jobs.

## Invitation to independent reviewers

Check whether the disjoint end projections really force the 45 candidates. Test the transversal argument and the count of labelled layouts. Verify the orbit maps directly, and flag any earlier equivalent classification. Please [open a public issue](https://github.com/ResearchForumOnline/research/issues/new) identifying the paper, version, evidence, and any conflicts of interest. Critical comments and counterexamples are welcome.

## Status and credits

The manuscript is an AI-assisted preprint awaiting external peer review. OpenAI Codex assisted with mathematical analysis, implementation, testing, literature review and drafting. The bundled checks are internal verification. See [rights and attribution](LICENSE.md) and [checksums](SHA256SUMS.txt).
