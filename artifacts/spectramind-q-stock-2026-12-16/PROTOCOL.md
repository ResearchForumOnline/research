# SpectraMind Q and stock Qwen4 · paired local test

Frozen on 16 December 2026 before model calls. This is an author-side benchmark prepared with OpenAI Codex. It is separate from the earlier development tests. No outside laboratory or independent third-party review is claimed.

## Main question

Which downloadable system gives a finished, exact answer more often on the same short tasks? The primary endpoint is the paired difference in the number of exact passes out of 64 between stock with its own instructions (SS) and SpectraMind Q with its own instructions (QQ). The templates are part of those products. Measure weight differences under identical instructions separately, and report them even if they disagree.

| Run | Weights | Template |
| --- | --- | --- |
| SS | stock | stock |
| QS | Q | stock |
| SQ | stock | Q |
| QQ | Q | Q |

Use SS versus QS and SQ versus QQ as template-matched comparisons. A weight change here includes fine-tuning and differences in precision for edited tensors. The Q template contains guidance and conditional subject notes. SS versus SQ and QS versus QQ measure template changes within each set of weights.

## Sampling and controls

- R covers 16 new research-method and project-mathematics questions. Q covers 16 new quantum questions. L covers 16 new logic, code and extraction questions. The new questions use self-contained definitions where project names occur.
- G covers 16 externally authored [GSM8K test problems](https://github.com/openai/grade-school-math/tree/3101c7d5072418e28b9008a6636bde82a006892c) by OpenAI, MIT licence. Exclude the 24 indices from the earlier Q experiment. Rank remaining zero-based indices by the fixed hash rule in items.py. This is a short-answer slice, not a full GSM8K score.
- All groups have equal size. Use all 64 in a fixed mixed order, one conversation per question. Before testing, checked the normalized opening question text against 193 earlier prompt records and 969 available training and development user turns from the two SpectraMind releases. No verbatim match under this check. Related concepts recur. Upstream pretraining exposure is unknown.
- Pin the [stock UD-IQ3_S shards](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad/UD-IQ3_S) and the [Q GGUF](https://huggingface.co/shafire/SpectraMind-Q/tree/2cd9c09eac2c94ac4a01dff1ec5d0b33a9049141). Extract each embedded template. Verify SHA-256 for both templates and all three files. No test-time fine-tuning, network retrieval, calculators or tools.
- Windows Vulkan llama.cpp b12969, i5-6400, 32 GB RAM and RTX 3050 8 GB. Use run.py for exact flags. Direct greedy decoding, seed 16432076, 128 generated tokens, 2048 context, one slot, no prompt reuse. Use the same warm-up before each block. Run QQ, QS, SS and SQ once. Complete any interrupted block from the first unfinished case. Never select a reply by score. Disclose any deviations.
- Compare against the key after trimming outer whitespace. Require a normal stop. Case, signs, required leading zeros and formatting matter. For the secondary count allow outer Markdown emphasis, one terminal full stop, case, Unicode minus and equivalent plain decimal forms. Preserve bit strings and signed zero. Answers with explanations still fail. Report cutoffs, token counts, median response latency and paired gains and losses. Reasoning traces are excluded from public text and trace-only replies fail. See audit.py.
- Report the exact two-sided sign tail for discordant cases on the primary comparison. Other contrasts and topic splits are exploratory. Related items, reuse of subject matter, one machine and a fixed run order limit inference. Latency includes request overhead and is sensitive to caching and system load. No claim about overall intelligence or full-precision models follows from this test.

## Reproduction

Use Python 3.11 or newer with assertions enabled. Download the pinned GSM8K test.jsonl linked in items.py and check the source hash. Supply a trusted llama-server binary and the two model releases locally. Choose an empty output directory. The runner starts a temporary authenticated loopback server.

```text
python items.py /path/to/test.jsonl
python run.py /path/to/llama-server /path/to/stock-folder /path/to/SpectraMind-Q-UD-IQ3_S.gguf /path/to/test.jsonl /path/to/new-run
python audit.py /path/to/test.jsonl /path/to/new-run
```

ResearchForumOnline · Shafaet Brady Hussain · [TalkToAI research](https://talktoai.org/research/)
