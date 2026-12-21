# SpectraMind Q on Muse Glimmer 1.5 30B Uncensored

**Matched GGUF controls from Q2 to Q5** · 21 December 2026 · Shafaet Brady Hussain

[Preprint and citation](https://doi.org/10.5281/zenodo.25496189) · [Model revision](https://huggingface.co/shafire/SpectraMind-Q-Muse-Glimmer-1.5-30B-Uncensored-GGUF/tree/c4fcaf27402efe8d994fc6db89bc5e5e8bd1aae0) · [Earlier question set](https://github.com/ResearchForumOnline/research/tree/4007b265cb471893cee5677c934529e5ba94ba93/artifacts/spectramind-q-stock-2026-12-16/)

## Verify the paper without loading any model

Extract the directory and run `python verify.py` with Python 3.11 or later. It uses the standard library. It checks the manifest, model identifiers, item order, shared token hashes, normal stops, key comparisons, topic totals, discordant pairs and exact two-sided sign probabilities. The JSON files supply all 512 direct responses to the same 64 public questions. The CSV keeps one question per row. Treat all answer columns as text to preserve signed zeros, two-bit codes and fractions.

| GGUF | Control | Tuned | Gained | Lost | Both | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Q2_K | 23 | 24 | 4 | 3 | 20 | 37 |
| Q3_K_M | 28 | 28 | 3 | 3 | 25 | 33 |
| Q4_K_M | 30 | 31 | 3 | 2 | 28 | 31 |
| Q5_K_M | 29 | 37 | 8 | 0 | 29 | 27 |

Exact matches require a normal stop and the key after removing surrounding whitespace. The exploratory second rule ignores capitalization only for yes/no keys. G14 uses inconsistent character names. We retained the original reference and separately report a Q5 sensitivity check without it. This is a reused question set, with no preregistration or blind test. The extension to all four controls and the capitalization check were decided after evaluation began.

## Reconstruct a matched control

Install NumPy in your own environment. Download the tuned GGUF for the chosen size from the pinned release. Substitute the paths below. The first command only hashes the reconstructed control. The second also creates a file on a filesystem that supports hard links. Leave room for another GGUF of the same size. The temporary file and final name refer to the same data.

```sh
python rebuild_control.py Q5 tuned.gguf --fetch
python rebuild_control.py Q5 tuned.gguf --q8 parent-Q8_0.gguf --output control.gguf
```

Use either input mode. With `--fetch` the script requests 48 byte ranges (738,656,256 bytes total) from the public, revision-pinned AtomicChat Q8_0 source. With `--q8` provide the full local Q8_0 file specified in weights.json. Both check all 48 source range hashes against those captured in the Kaggle run. You can also use `--cache` with one raw range per tensor name. Add `--output` to any mode to retain the control. A failure may leave a partial file. Use a new output name for a retry.

For each size the script restores the 48 attention matrices to FP16 values expanded directly from Q8_0. It holds the other 683 tensors constant, preserves the exact template, changes the display name and zeros the metadata field for the adapter hash. The script checks the release, frozen tensors and full reconstructed file against recorded SHA-256 values. A control is specific to this experiment. The original parent GGUF at the named size has different precision in the 48 positions.

## Replay the direct answers

The reported runs used [llama.cpp b12969](https://github.com/ggml-org/llama.cpp/releases/tag/b12969) on Windows with Vulkan, four CPU threads and a single RTX 3050 with 8 GB of VRAM. Use a trusted local llama-server. Substitute the size, engine and file paths, and give each run a fresh output directory. The runner refuses mismatched model hashes. It binds only to loopback and disables model downloads.

```sh
python replay.py Q5 /path/to/llama-server tuned.gguf tuned-run
python replay.py Q5 /path/to/llama-server control.gguf control-run --control
```

The runner passes the fixed user question through the embedded chat template with low reasoning effort and date 2026-12-21. It requests a direct user-visible completion with temperature zero, seed 16432076 and a 128-token limit. Token lists use sorted-key JSON with a final newline for SHA-256. Reported GPU layers were 17, 16, 14 and 12 from Q2 to Q5. The measured passes ran in the order Q4 control, Q4, Q3, Q2, Q5, Q2 control, Q3 control, Q5 control. Different drivers or inference builds can change replies. The archive supports rescoring without any of these dependencies.

## Evidence and limits

- `questions.json` is the original public file including answer keys and question rationales. `answers.json` records actual direct responses and counts. `paired.json` gives item-level changes and totals.
- `weights.json`, `builds.json` and `model-release.json` identify inputs, tensor offsets, file hashes and public download checks. The last file is the record of the original model commit before the paper was added.
- `training-result.json` contains aggregate data only. `overlap.json` reports an internal screen of decoded training and development inputs. For the screen we removed the test instruction, used case folding and whitespace normalization, then checked substrings and consecutive eight-token word sequences with Python's Unicode word-character rule. This screen cannot detect all related examples. Neither the private data nor the Kaggle notebook is included, so training cannot be independently replicated from this archive.
- `local-checks.json` and `measurement-Q2-control.json` contain separate functional checks with an 80-token direct-answer cap. Their scoring differs from the fixed test. None contributes to the 64-question scores.

The paper and original measurements use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original verification code uses the MIT license in CODE-LICENSE.txt. The 16 GSM8K items are credited to OpenAI and Cobbe et al., [Training Verifiers to Solve Math Word Problems](https://arxiv.org/abs/2110.14168), under GSM8K-LICENSE.txt. The [model release](https://huggingface.co/shafire/SpectraMind-Q-Muse-Glimmer-1.5-30B-Uncensored-GGUF/tree/c4fcaf27402efe8d994fc6db89bc5e5e8bd1aae0) contains its license, notices and usage policy. This archive contains no weights. OpenAI Codex assisted with implementation, analysis, verification and writing.
