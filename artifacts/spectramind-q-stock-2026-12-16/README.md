# SpectraMind Q vs stock Qwen4

**A paired local benchmark of 64 short-answer questions**

Shafaet Brady Hussain · TalkToAI Research · 16 December 2026

**[Try the recorded demo](https://talktoai.org/spectramind-q/#comparison)** · [Judge the replies blind](https://talktoai.org/spectramind-q/blind/) · [Study PDF](spectramind-q-stock-benchmark.pdf) · [Citation and abstract](https://talktoai.org/research/spectramind-q-stock/) · [Protocol frozen before inference](https://github.com/ResearchForumOnline/research/tree/963e004c15119fe0656480f104c2d2857f5fa579/artifacts/spectramind-q-stock-2026-12-16) · [All 64 cases](questions.json) · [Scores CSV](scores.csv)

SpectraMind Q passed 32 of 64 questions and stock Qwen4 passed 18 under the exact-answer rule. On the same items, Q gained 15 passes and lost 1 relative to stock. The difference was +21.9 percentage points. **An exploratory check added after seeing the replies counted clear values in calculations and equivalent fractions. It found 35 matches for Q and 32 for stock. Answer format matters here.**

Both passed 17 and both missed 31. The exact two-sided sign test on 16 disagreements gave p = 0.000519. Interpret that result cautiously because these small, related tasks were selected for this study.

## Comparing each release with its own instructions

| Group | Stock | Q | Q only | Stock only | Both passed | Both missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Research methods | 3/16 | 8/16 | 5 | 0 | 3 | 8 |
| Quantum mechanics | 5/16 | 7/16 | 3 | 1 | 4 | 8 |
| Logic and data | 7/16 | 10/16 | 3 | 0 | 7 | 6 |
| GSM8K sample | 3/16 | 7/16 | 4 | 0 | 3 | 9 |
| All questions | 18/64 | 32/64 | 15 | 1 | 17 | 31 |

## Changing one factor at a time

With the same stock instructions, Q passed 28 and stock passed 18. With Q’s instructions, Q passed 32 and stock passed 24. The stock baseline is [Unsloth’s Qwen4 35B-A3B UD-IQ3_S quantization](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad/UD-IQ3_S). The Q template supplies conditional reference notes. The weights differ in both training and the precision of some edited tensors. The direction and size of the difference can depend on the template.

| Weights | Instructions | Exact | Relaxed | Cut off | Input tokens | Output tokens | Median time |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock | Stock | 18/64 | 22/64 | 0 | 5,314 | 611 | 5.33 s |
| Q | Stock | 28/64 | 31/64 | 0 | 5,314 | 296 | 4.98 s |
| Stock | Q | 24/64 | 27/64 | 0 | 17,879 | 360 | 9.54 s |
| Q | Q | 32/64 | 33/64 | 0 | 17,879 | 235 | 10.29 s |

The main score requires a normal stop and a verbatim answer after trimming outer whitespace. The relaxed score permits certain decimal, case and punctuation variations. A valid calculation with extra commentary can fail both rules. Both releases finished all 64 replies within the limit with their own instructions. Input and output counts cover 64 replies per configuration. Median wall time includes prompt processing. Hardware, caching and the order of the four blocks can affect latency.

### How much did format matter?

The last comparison below is a post hoc sensitivity check. The original exact and relaxed scores are unchanged. The [extra script](value_check.py) accepts the relaxed check, then tests a final number or the right-hand side of the last equation as an exact rational value. For a text key, the first or last non-empty line may match after removing case and minor formatting. Bit strings and signed zero retain their form. It can miss valid prose or credit a right answer after bad reasoning. The [item lists](value-review.json) make each additional match visible.

| Model / instructions | Exact | Relaxed | Value match, exploratory |
| --- | ---: | ---: | ---: |
| stock / stock | 18 | 22 | 32 |
| Q / stock | 28 | 31 | 36 |
| stock / Q | 24 | 27 | 30 |
| Q / Q | 32 | 33 | 35 |

With each model's own instructions, Q gained 9 value matches and lost 6. Within the 16 GSM8K items, the direction reversed. Q had 7 exact passes to stock's 3, but 7 value matches to stock's 9. These are small exploratory subsets.

Among the 15 exact passes unique to Q, stock gave the expected value in a different form on six items (R02, R10, G04, G09, L09, L10). On [Q03](https://talktoai.org/spectramind-q/?case=Q03#comparison), Q correctly returned `-1/4` where stock returned `1/4`. On [Q13](https://talktoai.org/spectramind-q/?case=Q13#comparison), stock correctly gave `384` where Q gave `1536`.

### Why a wrong score can have two meanings

On [Q14](https://talktoai.org/spectramind-q/?case=Q14#comparison), the released Q returned `C(5,2)/32=5/16`. Its calculation is right. The requested response was the bare fraction `5/16`. On [Q02](https://talktoai.org/spectramind-q/?case=Q02#comparison), its `5/15` gives the wrong probability. The squared magnitudes are 5 and 10, so the second outcome has probability 10/15, or 2/3. Both fail the frozen rule for different reasons. No cases were regraded.

## Try to reproduce these findings

Every row is a single recorded response. The first letter names the weights and the second letter names the chat template. S means stock Qwen4 and Q means SpectraMind Q. The same question order, temperature zero, 128-token output limit, 2,048-token context, reasoning off, one slot and 12 GPU layers applied throughout. No tools were exposed to the models. The public [protocol](PROTOCOL.md) specifies the engine, model hashes, hardware and pre-run checks.

- [SS](results/SS.jsonl), [QS](results/QS.jsonl), [SQ](results/SQ.jsonl) and [QQ](results/QQ.jsonl) contain the visible responses, timing and stop conditions. [Settings](results/settings.json) pins the files, flags and prompt order. [Detailed comparisons](summary.json) lists the wins and losses for every contrast.
- [Blind review](SpectraMind-Q-blind-review.html) is a standalone page. Download it and open it in a browser. It randomly assigns each model to side A 32 times, shuffles all 64 pairs and reveals the names after your choice. Export preferences locally to CSV at any point. This is a review aid. No visitor choices contribute to the study.
- [Save a single-file replay](https://talktoai.org/spectramind-q/SpectraMind-Q-replay.html) or download the copy in this directory. The calculator on the website is a separate example.
- The first two commands check the 48 original answer keys and the primary scores offline. These cross-checks were added after the protocol was frozen and leave its scoring unchanged. The third verifies the Python totals with the pinned [GSM8K input file](https://raw.githubusercontent.com/openai/grade-school-math/3101c7d5072418e28b9008a6636bde82a006892c/grade_school_math/data/test.jsonl). For fresh inference follow [the replay instructions](PROTOCOL.md#reproduction).

~~~text
python check_keys.py
node check.mjs
python audit.py /path/to/test.jsonl results summary.json
python value_check.py
~~~

## Scope and attribution

This is an author-run technical report with OpenAI Codex assistance in preparing, running and analysing the experiment and writing the report. No external replication or peer review is claimed. It is separate from the [earlier v2 comparison](https://doi.org/10.5281/zenodo.25254443) and [Q template study](https://doi.org/10.5281/zenodo.25257241).

The 48 original questions were prepared for this test. A further 16 are [OpenAI GSM8K](https://github.com/openai/grade-school-math/tree/3101c7d5072418e28b9008a6636bde82a006892c) test items, selected by the published hash rule with the previous 24 indices removed. They retain the [MIT notice](GSM8K-LICENSE). Earlier pretraining exposure is unknown. Results concern these questions on these quantized files. The sample cannot support a broad intelligence ranking, a full GSM8K score or a claim of quantum computing advantage.

Original text is CC BY 4.0 and original code follows the repository's MIT terms. The public package contains evaluation material only. Training and development files remain private.
