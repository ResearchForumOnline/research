# Reproduce the TalkToAi Qwen4 paired evaluation

Read the [working paper](../../papers/talktoai-qwen4-paired-evaluation-1.0.md) or [PDF](../../papers/talktoai-qwen4-paired-evaluation-1.0.pdf) and [source ledger](../../sources/talktoai-qwen4-evaluation-ledger.md).

## Recalculate results offline

With Python 3.10 or later, open a terminal in this directory and run

```sh
python audit.py
```

No packages, models, internet access or desktop privileges are needed. The script checks the published SHA-256 values, all 36 cases in each of six runs, the step and case verdicts, subgroup totals, changes across hosts and a supplementary formatting check. Each count comes from the visible answer or function arguments. Any disagreement with a saved verdict stops the audit.

The expected strict totals in Runtime / Research v1 / Research v2 order are **16 / 19 / 28 on Windows** and **19 / 18 / 27 on Kaggle**. The corresponding counts of cases passed on both systems are **16 / 16 / 26**.

The independent checker handles the native function-call records that occurred in these six runs. The original scorer also accepts a validated XML fallback. To test that exact implementation, obtain [agent_workflow.py](https://raw.githubusercontent.com/ResearchForumOnline/TalkToAi-Code/c01666b391d124500ec152b85b6cb6c93519c766/agent_workflow.py) and [tool_protocol.py](https://raw.githubusercontent.com/ResearchForumOnline/TalkToAi-Code/c01666b391d124500ec152b85b6cb6c93519c766/tool_protocol.py) from the pinned TalkToAi Code revision and place them, unmodified, in a new folder named `validators`. Run

```sh
python repeat.py validators
```

The script checks both file hashes against `evaluation-inputs.json` before importing either file. This command scores saved responses without executing any proposed function.

## Optional fresh inference

Use a [supported single-file GGUF](../../sources/talktoai-qwen4-evaluation-ledger.md), a local copy of [llama-server b12969](https://github.com/ggml-org/llama.cpp/releases/tag/b12969) and a new output directory. Replace the example paths with local paths.

```sh
python repeat.py validators --engine /path/to/llama-server --weights /path/to/Qwen4-TALKTOAICODE-Research-v2.gguf --out rerun-v2
```

The script reads the complete GGUF to confirm its digest, launches one loopback server, runs the 36 cases and closes the server. The optional inference command requires enough memory for the selected 31 GB model. The harness compares proposed calls and supplies fixed receipts. It does not execute actions requested by a model. This release replays the recorded measurements. Fresh inference can vary by backend and hardware.

## Data notes

- `fresh-evaluation.json` contains the original 36 prompts, schemas, expected outputs, scoring rule and settings. It is now public, so reserve it for regression checks.
- The six host/model JSON files contain generated answers, function calls and recorded scores. Labels `base`, `research` and `candidate` refer to the Runtime Edition, first Research model and Research v2. Random call IDs were removed. The archived model responses exclude hidden reasoning. No private chat transcripts are included.
- `question-hashes.json` records SHA-256 fingerprints of normalized final user questions in training and development. Each fingerprint uses UTF-8 after case folding and collapsing whitespace. The audit cross-checks these fingerprints against the test questions. It cannot detect semantic overlap.
- `windows-read-receipt.json` covers the separate one-file dispatch check. `training-summary.json` records the training configuration and selected checkpoint. `model-hashes.json` identifies all three GGUFs.
- `evaluation-inputs.json` is the original input manifest. The two complete training files remain outside this package. `SHA256SUMS.txt` covers distributed code and data. Preserve file bytes when checking hashes.

Original reproducibility code follows the repository's [MIT terms](../../LICENSE.md). The original manuscript is CC BY 4.0. Underlying models and third-party components retain their own terms.
