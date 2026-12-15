# What changed with SpectraMind v2? A paired evaluation of Qwen4 reference notes, fine-tuning and reasoning effort

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · Independent research · Preprint 1.0 · 15 December 2026

[Read the eight-page paper](spectramind-v2-paired-evaluation.pdf) · [Zenodo and replication ZIP](https://doi.org/10.5281/zenodo.25254443) · [Reproduce the tables](../../artifacts/spectramind-v2-paired-evaluation-1.0/) · [Model and Research Lab](https://huggingface.co/shafire/SpectraMind-v2)

**Rerun update** · For the optional 30 generations, use the [current GitHub instructions](../../artifacts/spectramind-v2-paired-evaluation-1.0/#run-the-additional-30-generations). The earlier model kit was retired. The Zenodo table checker works offline as published. The [follow-up study](../spectramind-q-template-swap-1.0/) tests how the result changes when the two models exchange templates.

## What changed?

Does adapting a local language model improve answers beyond the effect of a better prompt? I compared stock Qwen4 35B-A3B, its original weights with the SpectraMind reference template, and the trained SpectraMind v2 release. The release passed 40 of 41 initial questions, five more than the template control. On 39 fresh questions the control passed 34 and the release passed 30. Fifteen control replies reached the generation limit, including thirteen passes. Requiring a finished answer reversed the order, giving the control 21 passes and the release 30. On those 15 clipped items, tripling the budget raised completions from 3 to 11 in a paired rerun. Both new automatic passes still led with a wrong number. In a separate 16-question notebook study, high reasoning effort raised exact passes from 9 to 14 and increased median response time from 8.10 to 15.26 seconds. These results support reporting answer quality and completion together on small local evaluations.

![SpectraMind v2 scores 40 of 41 initially, 30 of 39 on fresh questions and 24 of 24 in paired extraction. Qwen4 with the reference template leads on the fresh set.](spectramind-v2-qwen4-benchmarks.png)

## What counts as an answer?

Let w be the credit you give a pass that runs into the token limit. On the fresh questions, the template control scores 21 + 13w and the trained release scores 30. They tie at 9/13. This comparison depends on how you plan to use the answer. It is separate from the comparison with the earlier Research v2 release, which scored 32.

In the 30 new calls, two longer responses contained the expected number after an incorrect leading answer. Check F21 and F23 in [the paired reruns](../../artifacts/spectramind-v2-paired-evaluation-1.0/repeat.json). The paper preserves the automatic decisions so the error is visible. The study uses small, author-selected sets. It does not establish an industry ranking or a security guarantee.

## Cite this preprint

~~~bibtex
@misc{Hussain2026SpectraMindPaired,
  author       = {Hussain, Shafaet Brady},
  title        = {{What changed with SpectraMind v2? A paired evaluation of Qwen4 reference notes, fine-tuning and reasoning effort}},
  year         = {2026},
  date         = {2026-12-15},
  publisher    = {Zenodo},
  howpublished = {Zenodo},
  note         = {Preprint and replication package},
  version      = {1.0},
  doi          = {10.5281/zenodo.25254443},
  url          = {https://doi.org/10.5281/zenodo.25254443}
}
~~~

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for original text and figures. The reproduction folder has separate notices for code and reused material. OpenAI Codex assisted with engineering, experiments, analysis and writing. The study has not undergone peer review.
