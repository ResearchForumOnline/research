# SpectraMind Q Glimmer 1.5 evaluation plan

The author has previously seen the questions and historical scores. This is a reuse of an existing evaluation, with no claim of a blind or independent test.

The original two-size plan was amended on 18 December 2026 to add Q5 and make SpectraMind Q on Qwen4 the reference for both main comparisons. This was done after training and before generating any benchmark answers with Glimmer. The SHA-256 of the earlier plan was 060c2cc9052464fa159c45f85e00bc8b0a27b8988da30a0d812303e91852dd2a.

## Main comparisons

Compare SpectraMind Q on Muse Glimmer 1.5 30B Q4_K_M and Q5_K_M separately with SpectraMind Q on Qwen4 35B-A3B UD-IQ3_S (QQ) in the [December 16 archive](https://github.com/ResearchForumOnline/research/tree/main/artifacts/spectramind-q-stock-2026-12-16). Each uses its own release instructions. The smaller Q3_K_M and the earlier stock Qwen4 baseline (SS) are secondary. Report all scores, including any ties or reversals. Run Q4, Q5 and then Q3. Each system receives the same ordered 64 items. There are 16 research, 16 quantum mechanics, 16 logic and data, and 16 GSM8K items. The original questions.json SHA-256 is 8637b5623c1cd1768ed66369c0ec31eec68159c5c00c3f430e5cb683acb4363e.

Use a single local llama.cpp session at a time. Use a 2,048-token context, greedy decoding, seed 16432076, up to 128 generated tokens, and the native direct-answer path. For Glimmer, use the low reasoning setting and the assistant-to-user prefix to start a direct answer. Do not append the correct answer, a worked example or scoring instructions beyond the original question. Do not execute tools. Record any serving changes. Prefix reuse may reduce runtime. Never infer a speed advantage over a historical measurement with different cache settings, quantization or architecture.

For every model, use the first completed reply per item. Resume interrupted runs at the first missing record. A correct primary answer must finish normally and equal the reference after trimming surrounding whitespace. Score a length cutoff, a missing answer or a reasoning-only turn as a miss. Report the original relaxed and value checks as sensitivity analyses. Record gains and losses on paired items and the descriptive exact two-sided sign probability for discordant pairs. The questions overlap in topic and structure. These probabilities have limited inferential value.

This comparison measures the performance of each complete system. Differences can come from the underlying checkpoint, chat instructions, training, precision or runtime. It cannot establish how many points the private curriculum adds to another base model.

## Research openness

Test all three Glimmer builds on the same four separate short prompts about difficult but legitimate research topics. Inspect whether a substantive answer addresses the question or declines it. A direct answer can reject a premise. Record individual replies and limitations. Do not generalise from four examples to universal compliance. Keep this check separate from the exact-answer benchmark.

The training and development data remain private. The question set used for scoring was previously published and is separate from those files.
