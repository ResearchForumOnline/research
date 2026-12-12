---
title: "Evidence ledger for the TalkToAi Qwen4 paired evaluation"
author: "Shafaet Brady Hussain"
date: "2026-12-12"
---

# Evidence ledger for the TalkToAi Qwen4 paired evaluation

The [paper](../papers/talktoai-qwen4-paired-evaluation-1.0.md) reports a reanalysis of archived runs. The [audit package](../artifacts/talktoai-qwen4-paired-evaluation-1.0/) contains the scores, settings and visible responses. Public Hugging Face file hashes were compared with the model identities in the run records on 12 December 2026.

## Exact model files

**Runtime Edition, labelled base.** [Single GGUF at revision 21bbb10a](https://huggingface.co/shafire/Qwen4-35B-A3B-Uncensored-TALKTOAICODE/tree/21bbb10a344c1c28c8a154759034372a4b7f543e). File `Qwen4-35B-A3B-Uncensored-TALKTOAICODE-IQ3_S-1File-Runtime.gguf`, 31,088,351,168 bytes. SHA-256 `14cbfbc84adc7171541088dde86b54db70b4c4669c38760b4cdd1d054c922097`. This comparator uses [AtomicChat weights](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF/tree/95e7771c7eddf10c46201b6f425bf03d353b175c) with the TalkToAi template. It does not evaluate the untouched upstream chat configuration.

**Original Research, labelled research.** [Training parent revision 374d26cc](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-GGUF/tree/374d26cc83f651f17c18aa4c6778040977c46bb6). File `Qwen4-TALKTOAICODE-Research-Merged.gguf`, 31,343,941,472 bytes. SHA-256 `28ec679e8a52612112a8858b7447ac4919870c41f30ac325ba51aa6118a208b6`. The [original card](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-GGUF/blob/db115a1928fa59a8baf88af36972a47853a802ff/README.md) describes the rank-4 training and earlier validation. Those earlier validation metrics are outside the paired comparison.

**Research v2, labelled candidate.** [Single GGUF at revision 94b8ee2b](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-v2-GGUF/tree/94b8ee2bc7899a7ee3018912f6f18d50e93ac065). File `Qwen4-TALKTOAICODE-Research-v2.gguf`, 31,343,941,472 bytes. SHA-256 `e741064c73367d850b02d30e7d757fc642990d54cd85d930865238308621ee31`. The [training summary](../artifacts/talktoai-qwen4-paired-evaluation-1.0/training-summary.json) reports the selected continuation checkpoint. No re-training was performed for this paper.

## Claim and evidence map

| Claim | Evidence | Scope |
|---|---|---|
| Case and subgroup scores | Six host/model JSON files plus [independent replay](../artifacts/talktoai-qwen4-paired-evaluation-1.0/audit.py) | Same 36 deliberately chosen cases on each system |
| Function and argument correctness | [Original scorer](../artifacts/talktoai-qwen4-paired-evaluation-1.0/score_cases.py), [protocol](../artifacts/talktoai-qwen4-paired-evaluation-1.0/fresh-evaluation.json) and [pinned TalkToAi Code revision](https://github.com/ResearchForumOnline/TalkToAi-Code/tree/c01666b391d124500ec152b85b6cb6c93519c766) | Proposed calls and simulated receipts |
| Matched engine settings | [Server wrapper](../artifacts/talktoai-qwen4-paired-evaluation-1.0/paired_runtime.py) and [llama.cpp b12969](https://github.com/ggml-org/llama.cpp/releases/tag/b12969) | Build and settings match. Backends differ |
| Real local read | [One Windows receipt](../artifacts/talktoai-qwen4-paired-evaluation-1.0/windows-read-receipt.json) | Read-only retrieval demonstration outside the comparison |
| Test separation | [Original input hashes](../artifacts/talktoai-qwen4-paired-evaluation-1.0/evaluation-inputs.json) and [final user question hashes](../artifacts/talktoai-qwen4-paired-evaluation-1.0/question-hashes.json) | Exact normalized overlap against continuation train/dev only |

The continuation included 32 selected records from the [OpenZero Original Research Curriculum v1](https://github.com/ResearchForumOnline/research-datasets/blob/main/cards/openzero-original-research-v1.md). Credit to ResearchForumOnline / OpenZero original dataset contributors, 2026, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The package includes fingerprints of the questions, with no redistribution of the full training records.
