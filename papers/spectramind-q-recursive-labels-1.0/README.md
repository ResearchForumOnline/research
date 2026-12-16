# Six rounds of recursive fine-tuning with SpectraMind Q

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · Working paper 1.0 · 16 December 2026

[Full paper](spectramind-q-recursive-labels-1.0.pdf) · [Zenodo DOI](https://doi.org/10.5281/zenodo.25304887) · [Interactive replay](https://talktoai.org/research/spectramind-q-recursive-labels/#replay) · [Replication instructions](../../artifacts/spectramind-q-recursive-labels-1.0/) · [BibTeX](cite.bib)

## Abstract

What happens when a model learns from a single answer to a question that has several valid explanations? We fine-tuned eight rows of the SpectraMind Q output layer for six rounds. Every checkpoint was tested against the same 512 original labels. When entire product pairs were held out, keeping the originals recovered 421 labels. Giving the originals half the weight recovered 420. Replacing them with the model’s own choices recovered 416. The larger difference was in the probability assigned to the original answers. A control that reused a fixed set of model labels also recovered 416, suggesting that losing alternative labels explains much of the effect.

## When training order matters

An exploratory test covers all twenty orders of three original rounds and three model-labelled rounds. Ending with three rounds of originals recovers 421 rows. Starting with the originals recovers 415 when followed by three replacement rounds. The [schedule table](../../artifacts/spectramind-q-recursive-labels-1.0/results/schedules.csv) gives every checkpoint. Other settings could give different results.

## Reproducibility

The [pre-fit plan](https://github.com/ResearchForumOnline/research/blob/45a49fa06a347e96ca04359d8f6e7f8618a40db1/artifacts/spectramind-q-recursive-labels-1.0/PROTOCOL.md) fixes the primary test. Two training implementations and a runtime adapter comparison check the results. The [source](spectramind-q-recursive-labels-1.0.tex) builds with Tectonic. The public replay uses only the previously published mathematical grid and derived model outputs. Earlier private model training and development examples remain private. Their scores are reported in aggregate.

Shafaet Brady Hussain developed SpectraMind Q from the Qwen model family, originated the Quantum Key Equation research and directed this experiment, including the requirement to evaluate the original data at every round. OpenAI Codex designed the comparison, wrote the code, ran the experiments, analysed the outputs, searched the literature and drafted the paper. Independent replication and peer review remain open.
