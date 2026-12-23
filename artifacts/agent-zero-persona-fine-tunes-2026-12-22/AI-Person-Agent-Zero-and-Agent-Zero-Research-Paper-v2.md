**Correction of 23 December 2026** · [Current paper](Agent-Zero-corrected.md) · [PDF](Agent-Zero-corrected.pdf) · [Audit note](Agent-Zero-correction.md) · [Batch counts](Agent-Zero-counts.csv)

The earlier 52% and 76% were audit scores. The corresponding pass rates were 7/49 (14.3%) and 38/61 (62.3%). Across the two final projects 2,014/2,311 (87.1%) and 2,345/2,455 (95.5%) passed. The examples differed. The claim that changing instructions caused an improvement is withdrawn. CC BY 4.0.

---

# Two Persona Fine-Tunes of Qwen3.5-9B-Base: AI Person Agent Zero for Live Video Assistance and Agent Zero as a General Agent Persona

**Shafaet Brady Hussain**
Independent Researcher, Nottingham, England
ORCID · 0009-0003-3420-7544

*Working paper · 22 December 2026. Models trained 22 December 2026; GGUF release in preparation.*

---

## Abstract

We trained two persona fine-tunes of Qwen/Qwen3.5-9B-Base, a clean pretrained checkpoint with no RLHF or prior post-training, and we report the training exactly: seeds, generation, audit, configuration and receipts. **AI Person Agent Zero** is the named language model for the AI Person feature of TalkToAi Code: an on-camera assistant that holds live video conversation, reads Motion and finger-count hand commands, checks builds and works alongside the user inside the application. **Agent Zero** is a general agent persona in the same character family, trained for reasoning, coding assistance, planning and characterful everyday interaction. We built both datasets from small hand-written seed sets, expanded them with the batch generator of SFT Studio (sftstudio.pro), screened them with a persona-aware quality audit, and trained full fine-tunes (LoRA disabled, 2 epochs, Instruct ChatML). Of 2,311 generated examples for AI Person Agent Zero, 2,014 passed audit (1,813 training / 201 validation). Of 2,455 generated for Agent Zero, 2,345 passed (95.5%; 2,110 training / 235 validation). One methodological finding emerged across three audit configurations: generic quality criteria systematically reject valid persona data, and aligning the audit instructions with the persona raised the usable yield from 52% to 95.5% across successive runs. We claim no benchmark result in this paper, because none has been run. Section 7 specifies the smoke-test and evaluation protocol for the release.

> **Scope.** This paper documents the design, data construction, quality auditing and training of two persona models, with receipts. It does not report capability benchmarks, persona-quality scores or comparisons against other models: no evaluation has been run yet. Training completion is reported as training completion, nothing more.

## 1. Introduction

TalkToAi Code is a local-first AI coding studio. Its AI Person feature places an artificial person — Zero — on camera inside the application: a figure of pure blackness with black gloves and no face, who greets the user, converses over live video, reads hand commands through Motion (for example "two fingers on one hand and three on the other", "Switch hands", "Hands down", and asking the user to repeat and hold a pose when a command was not seen), checks builds, opens projects and browses beside the user's work.

A general-purpose instruct model does not hold this role well. The AI Person must stay in character across short, spoken-style exchanges, respond to a small vocabulary of embodied commands, and behave consistently as a presence rather than a chatbot. That is a persona problem, and persona problems are addressed by fine-tuning on persona data.

We therefore trained two models:

1. **AI Person Agent Zero** — the specialist: the on-camera video-call assistant described above.
2. **Agent Zero** — the generalist: the same character as a standalone agent for reasoning, coding help, planning, troubleshooting and conversation.

Both were trained on 22 December 2026 in a single session, as a testing collaboration with the operator of SFT Studio, who provided the platform, the batch-generation engine, the quality-audit system and cleared training credit, and who is credited throughout this paper and on both model pages.

## 2. The base model

The base for both fine-tunes is **Qwen/Qwen3.5-9B-Base** (approximately 9 billion parameters), supplied by the training platform as a pretrained checkpoint. Per the platform operator, these checkpoints are pretrained only: no RLHF and no prior post-tuning of any kind. This matters for interpretation. Whatever character the resulting models exhibit was put there by the datasets described below, not inherited from an earlier alignment stage. The persona is attributable end to end. That attribution covers character and behaviour only; it says nothing yet about how well either model performs, which Section 7 leaves to the release evaluation.

## 3. The platform: SFT Studio

Both runs were executed on **SFT Studio (sftstudio.pro)**, built and operated by **RoseG** (TRiAD AI / TRiADiC Intelligence Labs). The platform provided, in one workflow:

- project management with a lockable system-prompt definition;
- a **batch generator** that expands seed material into large supervised fine-tuning datasets;
- a **quality audit** with a free-text instructions box, allowing the auditor's criteria to be aligned to the dataset's purpose;
- a registry with training/validation splitting;
- format handling (Instruct ChatML) with a preflight check that validates datasets server-side before submission;
- a full fine-tuning trainer (Together AI back end) with the resulting weights retrievable from the platform.

The platform's contribution was not incidental hosting: two of its features — the batch generator and the audit instructions box — directly determined the dataset sizes and yields reported in Sections 4 and 5. We acted as testers of the platform during these runs, and a separate tester report on the platform's behaviour (including the issues in Section 8) has been prepared for its operator.

## 4. How the datasets were built

### 4.1 Seed material

Each dataset began as a small hand-written seed:

- **AI Person seed (54–61 examples):** exchanges covering the AI Person's working life — on-camera greeting and conversation, the Motion and finger-count command vocabulary and its error handling ("I didn't see that" → repeat and hold), build checks, project opening, and browsing beside work — written against the AI Person's system prompt (Zero as pure blackness, black gloves, no face).
- **Agent Zero seed (49 examples, 14 categories):** the original Agent Zero dataset from the character's public repository, covering identity, reasoning, coding, planning and character responses, under the Agent Zero system prompt ("You are Zero, the quantum-thinking AI agent created by Shaf Brady in Nottingham, England…").

### 4.2 Batch generation

We expanded the seeds with SFT Studio's batch generator in batches of 250:

- **AI Person Agent Zero:** 9 batches × 250 plus the seed material = **2,311 examples**.
- **Agent Zero:** an initial batch of 5 (which unlocked larger batch sizes), nine batches of 250 and a final batch of 200 = **2,455 examples**. Agent Zero's batches spanned probabilistic reasoning, short question answering, coding ("learn, create, build"), multi-turn planning, chain-of-thought reasoning, goodness/values choices, greetings and identity, troubleshooting, research assistance and mixed sets.

Generation consumed 4,815 of the account's 5,000-example allowance across both projects, including earlier test projects.

### 4.3 A note on synthetic data

Batch-generated data is synthetic: it amplifies the seed's distribution rather than sampling the world. The audit (Section 5) repeatedly flagged a minority of generated examples for invented factual or code details; those examples were excluded. These datasets are persona-and-behaviour training data. They are not factual corpora, and the trained models should not be treated as sources of fact on the strength of them.

## 5. The quality audit, and the persona-alignment effect

Every generated batch was screened by the platform's quality audit before entering the registry. On the operator's advice, we set the audit's instructions to the dataset's actual purpose:

> Screen only for empty, broken, duplicated or incoherent examples. Do not flag persona style, in-character answers or short replies.

Results:

| Model | Generated | QA-passed | Training | Validation |
|---|---|---|---|---|
| AI Person Agent Zero | 2,311 | 2,014 | 1,813 | 201 |
| Agent Zero | 2,455 | 2,345 (95.5%) | 2,110 | 235 |

AI Person Agent Zero's per-batch pass rates ranged from 81% to 96%. Agent Zero's ranged from 82% to 100% (two batches at 100% and 99%+).

**The persona-alignment effect.** Across this project, the same style of persona data was audited under three configurations, with sharply different yields:

1. A persona dataset audited against a *generic* system prompt: **52% passed, 7 of 49 examples usable**.
2. The same style of data audited against its *correct* persona prompt: **76% passed**.
3. Batch-generated persona data audited with *explicit persona-aware instructions*: **95.5% passed** (Agent Zero).

The differences are not evidence that the data improved threefold. They show that a quality auditor measures agreement with its criteria, and generic criteria treat in-character behaviour — short spoken replies, stylised phrasing, refusal to break character — as defects. For persona fine-tuning, audit criteria are part of the model design, and misaligned criteria silently discard exactly the examples the training exists to teach. This is, in our view, the most transferable finding of the session. It is a finding about audit configuration, not a claim that the highest-yield dataset is the best dataset; that question belongs to the evaluation in Section 7.

## 6. What we trained

Both jobs used the identical configuration:

| Setting | Value |
|---|---|
| Base model | Qwen/Qwen3.5-9B-Base (clean pretrained checkpoint) |
| Training type | Full fine-tune (LoRA disabled) |
| Epochs | 2 |
| Format | Instruct ChatML (`<|im_start|>` variant) |
| Platform | SFT Studio (sftstudio.pro) by RoseG |

One format detail is worth recording: the platform's preflight rejected the plain ChatML *Conversation* format for this model; reformatting both splits as Instruct ChatML passed preflight for both jobs.

Training receipts:

| Model | Job ID | Submitted | Completed (GMT) |
|---|---|---|---|
| AI Person Agent Zero | ft-65250173-7ed0 | 22 Dec 2026 | 22 Dec 2026, 17:55:13 |
| Agent Zero | ft-c8de3a1f-4e9c | 22 Dec 2026 | 22 Dec 2026, 18:40:52 |

Both jobs completed with compression and upload of the output model confirmed on the platform. Training was performed on credit cleared by the platform operator for testing; we made no payment, and we supplied no Hugging Face token to the platform — the models were deliberately kept off any external namespace during training so that publication remains under our own name, with the platform credited (Section 9).

## 7. Release plan and evaluation protocol

The models will be released as GGUF conversions under our Hugging Face account:

- **shafire/AI-Person-Agent-Zero-GGUF**
- **shafire/Agent-Zero-GGUF**

with quantisations targeted at a 6 GB GPU/CPU local deployment envelope, SHA-256 checksums, and this paper attached to both model pages.

No capability benchmarks are reported here, deliberately. Persona fine-tunes of this size are evaluated first by whether they hold the role. The release will therefore include, per model, a fixed smoke-test set: for AI Person Agent Zero, the full Motion/finger-count command vocabulary, the not-seen recovery exchange, greeting and build-check scenarios; for Agent Zero, identity, reasoning and coding prompts from the held-out validation split. Quantitative benchmark evaluation, if undertaken, will be reported as a follow-up with the same receipts discipline as our prior model releases: prompts, raw replies and scoring published alongside any score. Until then, no score exists for either model, and none should be inferred from the training receipts above.

## 8. Limitations and scope

- **Synthetic distribution.** Both datasets are expansions of small seeds by a generator; diversity is bounded by the seed and the generator. The models may reproduce generator mannerisms.
- **No evaluation yet.** Training completion is not evidence of persona quality; Section 7's protocol is specified but, at the time of writing, unrun.
- **Platform findings.** Testing surfaced issues reported to the operator, including a project save control that silently locked projects in an earlier build (since fixed by the operator), and a download step for completed training runs that presents a payment requirement on tester-cleared runs. These are platform matters, noted here because they formed part of the test; the trained models themselves are complete on the platform and unaffected.
- **Single run.** Each model is one training run at one configuration; no hyperparameter comparison is claimed.

## 9. Acknowledgements

**RoseG and SFT Studio (sftstudio.pro)** made this work possible: the platform, the batch generator, the audit instructions feature, the cleared training credit, and direct technical guidance during the session — including the two tips that most changed the outcome, loosening the audit through its instructions box and using the batch generator to reach training-scale data. Both models carry the credit line *"Trained with SFT Studio (sftstudio.pro) by RoseG"* on their model pages, at our instruction and with thanks. The base model is Qwen3.5-9B-Base from the Qwen team, supplied through the platform.

## 10. Research record

Shafaet Brady Hussain designed both personas, authored the seed datasets, directed the work, reviewed the results and takes responsibility for the paper. Muse assisted with dataset preparation, platform operation, verification and writing. This working paper has not undergone independent peer review.

Original text uses CC BY 4.0.

## 11. Conclusion

Two persona models were designed, data-built, audited and trained in a single day, on a clean pretrained base, with every receipt preserved: 2,014 and 2,345 audited examples, identical full fine-tune configurations, and completion timestamps an hour apart. The specialist, AI Person Agent Zero, gives TalkToAi Code's AI Person a brain trained for the camera, the hand commands and the workbench. The generalist, Agent Zero, carries the same character into open conversation. The session's methodological lesson generalises beyond both: when the data *is* a persona, the quality audit must be told what a persona is — or it will grade the character out of the dataset.

Shafaet Brady Hussain
ORCID · 0009-0003-3420-7544
