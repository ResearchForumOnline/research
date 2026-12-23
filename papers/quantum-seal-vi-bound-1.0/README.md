# Four answers from four bits with one noisy entangled pair

**Shafaet Brady Hussain** · [ORCID](https://orcid.org/0009-0003-3420-7544) · 23 December 2026 · Preprint 1.0

[Read the paper](Seal-VI-bound.pdf) · [LaTeX source](Seal-VI-bound.tex) · [Verification output](verification.txt) · [Previous study](https://doi.org/10.5281/zenodo.25465593)

We prove the restricted Quantum Seal VI formula for mean retrieval accuracy with eight independent source bits, four uniformly selected requests and a four-bit classical message. For direct predictions and templates using at most one isotropic shared pair, the optimum is (95 + 14p)/128 over 11/14 ≤ p ≤ 413/500. The proof combines a counting bound, an explicit witness, a finite enumeration and a piecewise linear bound on tied assignments. This is a mathematical follow-up to the original working paper. No new physical observations enter the calculation.

## Reproduction

Python 3.10 or later with NumPy. Tested with CPython 3.12.16 and NumPy 2.3.5. The verifier computes the endpoint first, then compares the full result to expected.json. Run the following in this directory with assertions enabled.

~~~sh
python verify.py
~~~

Build the manuscript with `tectonic Seal-VI-bound.tex`. The first build can require a TeX package download. The verification runs offline and submits no jobs.

## Invitation to independent reviewers

Check nearest-template reduction, the overlap budgets, the anchored enumeration and rounding in the cone bound. A new implementation of any step or an example outside the claimed interval would help delimit the result. Please [open a public issue](https://github.com/ResearchForumOnline/research/issues/new) identifying the paper, version, evidence, and any conflicts of interest. Critical comments and counterexamples are welcome.

## Status and credits

The manuscript is an AI-assisted preprint awaiting external peer review. OpenAI Codex assisted with mathematical analysis, implementation, testing, literature review and drafting. The bundled checks are internal verification. See [rights and attribution](LICENSE.md) and [checksums](SHA256SUMS.txt).
