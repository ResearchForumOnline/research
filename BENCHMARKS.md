# Benchmark Results

This page indexes public benchmark snapshots for Shafire, TalkToAI, Spectra, and OpenZero model work.

## SpectraMind Q

### Stock Qwen4 comparison · 16 December 2026

SpectraMind Q passed 32 of 64 questions and stock Qwen4 passed 18 under the exact-answer rule. On the same items, Q gained 15 passes and lost 1 relative to stock. The difference was +21.9 percentage points. An exploratory check added after seeing the replies counted clear values in calculations and equivalent fractions. It found 35 matches for Q and 32 for stock. Answer format matters here.

| Configuration | Exact | Relaxed | Cut off | Median time |
| --- | ---: | ---: | ---: | ---: |
| Stock | 18/64 | 22/64 | 0 | 5.33 s |
| Q weights with stock template | 28/64 | 31/64 | 0 | 4.98 s |
| Stock weights with Q template | 24/64 | 27/64 | 0 | 9.54 s |
| Q | 32/64 | 33/64 | 0 | 10.29 s |

The [public protocol](artifacts/spectramind-q-stock-2026-12-16/PROTOCOL.md) fixed 48 new questions and 16 externally authored GSM8K test problems before inference. Both weight sets ran under both templates on the same PC. The stricter check requires a completed answer in the requested form. This is an author-run comparison of two quantized builds under a 128-token limit. General performance and other hardware remain open questions.

[Try the interactive demo](https://talktoai.org/spectramind-q/#comparison) · [3-page benchmark report](artifacts/spectramind-q-stock-2026-12-16/spectramind-q-stock-benchmark.pdf) · [Data and code](artifacts/spectramind-q-stock-2026-12-16/)

### Earlier comparisons with Research v2 and SpectraMind v2

**15 December 2026** · [Flagship model](https://huggingface.co/shafire/SpectraMind-Q) · [Single GGUF download · 30.13 GB](https://huggingface.co/shafire/SpectraMind-Q/resolve/main/SpectraMind-Q-UD-IQ3_S.gguf?download=true) · [Preprint](https://doi.org/10.5281/zenodo.25257241)

I rescored saved replies from three releases with the [same grading code](artifacts/spectramind-v2-paired-evaluation-1.0/grade.py). I checked that the initial and transfer tests used identical question files across runs. TalkToAi Code Research v2 and SpectraMind v2 are separate models.

| Local test | TalkToAi Code Research v2 | SpectraMind v2 | SpectraMind Q |
| --- | ---: | ---: | ---: |
| Initial retest | 33/41 | 40/41 | **40/41** |
| Transfer retest | 32/39 | 30/39 | **33/39** |
| New research questions | Untested | 23/48 | **29/48** |

On the initial retest, Q passed all 33 items that Research v2 passed and seven more. On the transfer retest, Q gained six passes and lost five relative to Research v2. The one-point lead masks how often the two models got different questions right.

The 48 new questions compare Q with its immediate parent, SpectraMind v2. Changing only the parent’s chat template raised its score from 23 to 28. Changing only the weights raised it to 26. Q used both changes and reached 29. The [four-way comparison](papers/spectramind-q-template-swap-1.0/) examines where the two changes helped and where they interfered.

The initial and transfer questions informed development. One underspecified initial question was excluded for every model. The 48 new questions use related task families. These are small local tests of the model and its embedded instructions. No calculator contributed to the scores. The results do not establish a general ranking or compare tool use in the desktop app.

[Earlier scores and methods](artifacts/spectramind-v2-paired-evaluation-1.0/tables.json) · [Q score summary](https://huggingface.co/shafire/SpectraMind-Q/blob/3cd9a1ac25f6b090fba6a609f16503a8c545cc2a/scores.json) · [Check the four-way totals](artifacts/spectramind-q-template-swap-1.0/)

## 2026-07-09: ZeroThink Authenticated Intelligence Benchmark

Latest authenticated ZeroThink intelligence benchmark:

- [ZeroThink Authenticated Intelligence Benchmark](papers/zerothink-authenticated-intelligence-benchmark-2026-07-09.md)
- [Scored CSV](data/benchmarks/zerothink-authenticated-intelligence-benchmark-2026-07-09.csv)
- [Summary JSON](data/benchmarks/zerothink-authenticated-intelligence-benchmark-summary-2026-07-09.json)

Headline result on the 10-item exact-answer suite:

| Lane | Model | Correct | Accuracy |
| --- | --- | ---: | ---: |
| Groq via ZeroThink account key | `openai/gpt-oss-120b` | 10/10 | 100% |
| OpenAI via ZeroThink account key | `gpt-5.4` | 10/10 | 100% |
| Gemini via ZeroThink account key | `gemini-3.5-flash` | 10/10 | 100% |
| NVIDIA via ZeroThink account key | `meta/llama-3.3-70b-instruct` | 7/10 | 70% |
| ZeroThink/OpenZero GLM4 chat lane | `glm4:9b-q5` | 3/10 | 30% |
| ZeroThink/OpenZero Spectra8 chat lane | `spectra8-q8` | 3/10 | 30% |

Important limitation: this benchmark shows authenticated ZeroThink routing behavior, not ZeroThink beating frontier vendors on raw model intelligence. It also exposed a real tuning gap: direct OpenZero `spectra8-q8:latest` scored 9/10 in the earlier model benchmark, while the current ZeroThink/OpenZero Spectra8 route scored 3/10 with timeouts/context contamination.

## 2026-07-09: ZeroThink Public System Benchmark

Latest ZeroThink system benchmark:

- [ZeroThink Public System Benchmark](papers/zerothink-system-benchmark-2026-07-09.md)
- [Scored CSV](data/benchmarks/zerothink-system-benchmark-2026-07-09.csv)
- [Summary JSON](data/benchmarks/zerothink-system-benchmark-summary-2026-07-09.json)

Headline result on the public unauthenticated system/API suite:

| Area | Passed | Notes |
| --- | ---: | --- |
| Public pages | 6/6 | Live web routes returned expected pages and markers |
| CLI API | 6/6 | Device login, pending poll, input guards, and auth guards behaved correctly |
| Agent API | 4/4 | Unauthenticated generation was blocked; safe direct local identity/capability branches worked |
| Static integration markers | 7/7 | OpenZero routing, Paper Creator workflow, validators, and CLI protocol markers were present |
| Secret-leak scan | 0 hits | No token-shaped key/secret patterns appeared in benchmark responses |

Important limitation: this is a ZeroThink system-surface benchmark, not a full authenticated generation-quality leaderboard. The benchmark intentionally avoided account cookies, real provider keys, and private server credentials.

## 2026-07-08: Spectra8, TalkToAiQ, SpectraMind, and OpenZero

Latest benchmark page:

- [Spectra8, TalkToAiQ, and SpectraMind OpenZero Benchmark](papers/spectra-talktoaiq-openzero-benchmark-2026-07-08.md)
- [Scored CSV](data/benchmarks/openzero-spectra-talktoaiq-benchmark-2026-07-08.csv)
- [Summary JSON](data/benchmarks/openzero-spectra-talktoaiq-benchmark-summary-2026-07-08.json)
- [Hugging Face artifact snapshot](data/benchmarks/shafire-spectra-talktoaiq-artifacts-2026-07-08.json)

Headline result on the 10-question exact-answer CPU/API suite:

| Model | Correct | Accuracy | Avg latency seconds |
| --- | ---: | ---: | ---: |
| `spectra8-q8:latest` | 9/10 | 90% | 15.035 |
| `gemma3:12b` | 8/10 | 80% | 5.748 |
| `hermes3:8b-llama3.1-q5_K_M` | 8/10 | 80% | 7.505 |
| `talktoaizero-q6:latest` | 7/10 | 70% | 4.096 |
| `qwen2.5:1.5b` | 7/10 | 70% | 1.236 |
| `qwen2.5:3b` | 7/10 | 70% | 1.617 |
| `glm4:9b-q5` | 6/10 | 60% | 9.966 |
| `spectramind3-q8:latest` | 1/10 | 10% | 4.945 |
| `microspectramind-q8:latest` | 0/10 | 0% | 4.993 |
| `spectramindz-q8:latest` | 0/10 | 0% | 24.830 |
| `talktoaiq-f16:latest` | 0/10 | 0% | 43.258 |

Important limitation: several SpectraMind/TalkToAiQ variants loaded but mostly echoed the OpenZero API system prompt instead of answering. Those are reported as served-model/template failures on this route, not proof that the underlying training data has no value. The failed routes should be retested with direct Ollama calls and model-specific templates.

## 2026-07-08: TalkToAI ZERO Initial Snapshot

- [Shafire and OpenZero Local Benchmark Snapshot](papers/shafire-openzero-local-benchmark-2026-07-08.md)
- [Scored CSV](data/benchmarks/openzero-api-exact-answer-2026-07-08.csv)
- [Summary JSON](data/benchmarks/openzero-api-exact-answer-summary-2026-07-08.json)
- [Shafire Hugging Face model snapshot](data/benchmarks/shafire-huggingface-models-2026-07-08.json)
