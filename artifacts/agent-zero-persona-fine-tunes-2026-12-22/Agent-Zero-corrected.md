# Two Persona Fine-Tunes of Qwen3.5-9B-Base: AI Person Agent Zero for Live Video Assistance and Agent Zero as a General Agent Persona

**Shafaet Brady Hussain**
Independent Researcher, Nottingham, England
ORCID · 0009-0003-3420-7544

*Corrected working paper · 23 December 2026 · [Original version of 22 December](https://doi.org/10.5281/zenodo.25542661)*

**Correction.** The earlier comparison of 52% with 95.5% mixed two measures on different examples. This revision withdraws the claimed effect of the audit instructions. Sections 4 and 5 give the corrected denominators, batch ranges and limits of inference. The training split counts are unchanged.

## Abstract

This report documents two full fine-tunes of Qwen3.5-9B-Base for a video assistant and a general conversational agent. It examines how to report quality checks during the construction of persona datasets. A review of saved SFT Studio records distinguished the displayed audit score from the proportion of examples that passed. A separate pilot received a score of 52% while 7 of 49 examples passed (14.3%). The video assistant's imported seed batch received a score of 76% while 38 of 61 passed (62.3%). Across the ten batches for the video assistant, 2,014 of 2,311 examples passed (87.1%). Across the eleven batches for the general agent, 2,345 of 2,455 passed (95.5%). The pass counts match the combined training and validation counts for each project. The example sets, generation procedures and screening instructions differed. These observations cannot isolate the effect of changing instructions. The report describes a paired evaluation that could test that question. It makes no claim about model performance.

## 1. Introduction

The AI Person feature of TalkToAi Code uses a character called Zero for conversations on camera. Its intended tasks include responding to hand commands, asking the user to repeat an unseen gesture, checking builds and opening projects. The application supplies the interface. The experiment concerns the language model used within it. A second model uses the character for general reasoning, coding, planning and conversation. Both roles involve short exchanges that can be hard to assess with a single quality score.

## 2. Base model

The platform operator identified Qwen/Qwen3.5-9B-Base as the pretrained checkpoint for both runs and described it as having no previous post-training. This report uses that description. Without a comparison to the base checkpoint, the contribution of fine-tuning to a particular behaviour remains unknown.

## 3. Training platform

RoseG of TRiAD AI / TRiADiC Intelligence Labs operates [SFT Studio](https://sftstudio.pro). The platform provides project prompts, batch generation, screening with free-text instructions, a registry, split creation, format checks and full fine-tuning through a Together AI back end. The author tested the service during these runs and supplied a tester report to its operator.

## 4. Dataset construction

The original Agent Zero pilot consisted of 49 examples covering 14 categories. It was audited separately. The final general agent project lists an initial five-example batch, nine batches of 250 and a batch of 200. These sum to 2,455. The pilot is excluded from this denominator. The material covered identity, reasoning, coding, planning, troubleshooting and conversation.

The video assistant project included 61 imported ChatML seed examples covering greetings, commands, recovery from missed gestures, build checks and browsing. Nine generated batches of 250 brought this total to 2,311. Generation can amplify patterns in seed material, including factual errors. Screening by itself cannot establish factual accuracy.

## 5. Audit results

The author recorded the following instructions for persona-aware screening.

> Screen only for empty, broken, duplicated or incoherent examples. Do not flag persona style, in-character answers or short replies.

The saved summaries show a score alongside counts of passed and flagged examples. The score's weighting is unknown. One batch scored 100% while 248 of 250 examples passed. A separate five-example batch scored 100% with all five passing. For each row, the pass rate equals the number passed divided by the sum passed and flagged. Project rates use pooled counts.

| Saved group | Displayed score | Passed | Flagged | Pass rate |
|---|---:|---:|---:|---:|
| Separate Agent Zero pilot | 52% | 7 of 49 | 42 | 14.3% |
| AI Person imported seed | 76% | 38 of 61 | 23 | 62.3% |
| AI Person nine generated batches | 81–96% | 1,976 of 2,250 | 274 | 87.8% |
| **AI Person total including seed** | **76–96%** | **2,014 of 2,311** | **297** | **87.1%** |
| **Agent Zero final project** | **82–100%** | **2,345 of 2,455** | **110** | **95.5%** |

The nine generated video-assistant batches had pass rates from 68.8% to 94.8%. Including the seed lowers the minimum to 62.3%. The general agent's ten large batches had rates from 90.8% to 99.2%, with 2,340 of 2,450 passing. The five-example batch brings the upper end to 100%. The platform listed all entries in both projects as approved in the registry. That administrative label differs from the outcome of screening.

| Project | Passed | Training | Validation | Flagged |
|---|---:|---:|---:|---:|
| AI Person Agent Zero | 2,014 | 1,813 | 201 | 297 |
| Agent Zero | 2,345 | 2,110 | 235 | 110 |

The training and validation totals reconcile exactly with the numbers passing. Only aggregate counts were checked. The pilot, the imported seed and the final generated batches differ in content, size and origin. An experiment on the effect of instructions would need the same examples under each setting.

## 6. What we trained

Both jobs used the identical configuration:

| Setting | Value |
|---|---|
| Base model | Qwen/Qwen3.5-9B-Base |
| Training type | Full fine-tune (LoRA disabled) |
| Epochs | 2 |
| Format | Instruct ChatML (&lt;&#124;im_start&#124;&gt; variant) |
| Platform | SFT Studio (sftstudio.pro) by RoseG |

One format detail is worth recording: the platform's preflight rejected the plain ChatML *Conversation* format for this model; reformatting both splits as Instruct ChatML passed preflight for both jobs.

Training receipts:

| Model | Job ID | Submitted | Completed (GMT) |
|---|---|---|---|
| AI Person Agent Zero | ft-65250173-7ed0 | 22 Dec 2026 | 22 Dec 2026, 17:55:13 |
| Agent Zero | ft-c8de3a1f-4e9c | 22 Dec 2026 | 22 Dec 2026, 18:40:52 |

The platform recorded completion, compression and upload for both jobs on 22 December 2026.

## 7. Evaluation plan

The original release plan targeted local deployment on a computer with a 6 GB GPU and CPU. The model pages are [AI Person Agent Zero](https://huggingface.co/shafire/AI-Person-Agent-Zero-GGUF) and [Agent Zero](https://huggingface.co/shafire/Agent-Zero-GGUF). Proposed checks for the specialist cover commands, recovery exchanges, greetings and build scenarios. Checks for the generalist would cover identity, reasoning and coding with held-out prompts. A capability study would need published prompts, replies and scoring rules.

To evaluate the audit itself, freeze a sample before changing settings. Run each set of instructions on every example with the same auditor version and sampling settings. Have independent assessors judge the examples without seeing the audit decisions. Report how often a decision changes in each direction and how often the auditor rejects an example the assessors consider acceptable. The present study has no such paired comparison.

## 8. Limitations

There is one training run for each role. The platform summaries cannot establish prompt assignment for each item, unique example counts across projects, reproducibility of scores, detailed split membership or model quality. The underlying training data remain private.

## 9. Support and interests

RoseG provided SFT Studio access, technical advice and training credit in kind for platform testing. The author paid no training charge for these runs. The author created the personas and develops software including TalkToAi Code and ZMath Code. He has an interest in their use and distribution.

## 10. Research record

Shafaet Brady Hussain designed the personas, authored the seed material and directed the work. Muse assisted with dataset preparation, platform operation, verification and writing. OpenAI Codex assisted with checking the saved audit records, recomputing the rates and preparing this correction. The author is responsible for the manuscript. This working paper has yet to undergo independent peer review.

The [aggregate batch counts](Agent-Zero-counts.csv) and [correction note](Agent-Zero-correction.md) accompany this version. The original text is licensed under CC BY 4.0. Third-party assets retain their own terms.

## 11. Conclusion

The two training projects recorded 4,359 passes and 407 flags across 4,766 entries. Reporting the counts separately from the platform's score makes the denominators clear. Whether persona-aware screening improves the selection of valid examples remains an open question.
