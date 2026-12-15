# Which gains survive a template swap? A four-way evaluation of SpectraMind Q

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · Independent research · Preprint 1.0 · 15 December 2026

[Read the PDF](spectramind-q-template-swap.pdf) · [Zenodo](https://doi.org/10.5281/zenodo.25257241) · [Check the arithmetic](../../artifacts/spectramind-q-template-swap-1.0/) · [SpectraMind Q](https://huggingface.co/shafire/SpectraMind-Q)

SpectraMind Q changes both the trained weights and the instructions supplied to a local language model. I crossed both sets of weights with both chat templates to measure their separate and combined contributions. Across 48 new questions, SpectraMind v2 passed 23, a template swap raised that count to 28, and a weight swap raised it to 26. Changing both produced 29 passes. On 39 earlier questions the corresponding counts were 30, 34, 33 and 33. In each set there was a question that either change fixed alone but both changes together missed. Across these two sets, the only pass unique to the combined configuration followed a change in number formatting. A separate notebook retest gave 16 of 16 passes in deep mode, up from 14 for v2. The comparison covers one trained pair and related tasks. It illustrates how apparent gains depend on the instructions used at inference.

## Four ways to answer the same question

| Question set | v2 | v2 weights, Q template | Q weights, v2 template | Q |
| --- | ---: | ---: | ---: | ---: |
| New questions | 23/48 | 28/48 | 26/48 | 29/48 |
| Transfer retest | 30/39 | 34/39 | 33/39 | 33/39 |
| Exact extraction | 24/24 | 24/24 | 24/24 | 24/24 |
| GSM8K integer sample | 8/24 | 8/24 | 8/24 | 10/24 |
| Initial retest | 40/41 | 38/41 | 38/41 | 40/41 |

The weight update added three passes on the earlier 39 questions under the old template and lost one under the new template. The direction of the measured change depended on the client instructions. The new questions cover related task families. The small integer-only GSM8K sample uses a custom protocol.

## The Windows notebook retest

![Repeated notebook questions with direct and deep modes for v2 and Q](spectramind-q-research-lab-retest.png)

A different chat instruction and response budget were used in this retest. No calculator contributed to the model scores. The earlier questions informed development. These results do not establish a broad speed or accuracy advantage.

## Access and citation

The accompanying code checks the arithmetic from the paper's aggregate table. It cannot independently regrade replies. The training and development files and individual Q replies are held separately. [Request a research evaluation](https://huggingface.co/shafire/SpectraMind-Q/discussions/new) or read the [earlier v2 analysis](https://doi.org/10.5281/zenodo.25254443).

~~~bibtex
@misc{Hussain2026SpectraMindTemplateSwap,
  author       = {Hussain, Shafaet Brady},
  title        = {{Which gains survive a template swap? A four-way evaluation of SpectraMind Q}},
  year         = {2026},
  date         = {2026-12-15},
  publisher    = {Zenodo},
  note         = {Preprint and aggregate arithmetic checker},
  version      = {1.0},
  doi          = {10.5281/zenodo.25257241},
  url          = {https://doi.org/10.5281/zenodo.25257241}
}
~~~

The original text and figure use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The checker uses MIT. OpenAI Codex assisted with software, experiments, analysis and writing. This preprint has not been peer reviewed.
