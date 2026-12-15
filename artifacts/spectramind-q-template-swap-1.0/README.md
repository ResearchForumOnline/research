# Checking the arithmetic in the SpectraMind Q study

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · 15 December 2026 · [Preprint](https://doi.org/10.5281/zenodo.25257241) · [Model](https://huggingface.co/shafire/SpectraMind-Q)

Run the checker from the extracted folder with Python 3.12. It needs only the standard library. Leave assertions enabled.

~~~shell
python check_totals.py
~~~

The program uses the 16 rows of counts in Table 4 and compares the recovered pass totals against Table 1. In each four-bit pattern, a one indicates a pass. The four positions are in the following order.

| Position | Weights | Chat template |
| --- | --- | --- |
| A | v2 | v2 |
| B | v2 | Q |
| C | Q | v2 |
| D | Q | Q |

The checker recovers each score, counts gains and losses, and computes the interaction both by subtracting the marginal differences and by summing each pattern's contribution. For the notebook retest it checks the pass totals against the gains and losses reported in the paper. No network use or model download is needed. These are summary counts printed in the paper. The checker cannot rerun inference, establish whether the original grader was correct or infer user prompts from the totals.

## Research access

The training and development collections, new prompts and individual Q responses are held separately. To request an evaluation or discuss collaboration, [contact Shafaet through the model page](https://huggingface.co/shafire/SpectraMind-Q/discussions/new). Keep private material out of public discussions.

The Python checker uses the MIT licence. The original preprint and prose use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). OpenAI Codex assisted with execution, analysis, software and writing.
