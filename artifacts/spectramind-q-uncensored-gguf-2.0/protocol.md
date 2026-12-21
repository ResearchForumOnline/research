# SpectraMind Q, expanded evaluation, revision 2.0

Local plan recorded before inference. This is an internal benchmark, not an independent preregistration.

- Compare U5 with AtomicChat A5 on all 200 items. Include U2, U3 and U4 from the same release, previous SpectraMind Muse M3, M4 and M5, the Qwen-based QW and older Z8 and ZF. Use the pinned files and their native templates. Run one arm at a time. The user turn, item order and answer budget stay fixed.
- Use 40 items in each group. R covers research methods, Q quantum exercises and L logic and data. G and A sample GSM8K main test and ARC-Challenge test by deterministic hashes. Exclude earlier prompts. See make_test.py. Use no few-shot examples, tools, extra trials, answer constraints or generated explanations.
- Use the Windows Vulkan llama.cpp b12969 server with four CPU threads, one slot, a 2,048-token context and per-file GPU layer counts in models.json. Greedy direct completion, seed 16432076, 24 new tokens, one warm-up prompt outside the test. Retain shared prompt prefix caching. Use Muse low reasoning with the visible assistant-to-user prefix, Qwen thinking disabled and native assistant generation for the older Llama models. No template replacement.
- Primary score equals the number correct under score.py after conservative normalization. Secondary score is stripped, case-sensitive exact match. Length stops, withheld hidden traces and empty replies receive no credit. Preserve every completed trial. Resume on interruptions without selecting responses.
- Choose the local build among U2 through U5 by highest primary total, then highest strict total, then smallest file in bytes. Compare other releases for context. Report topic totals and paired differences. Timing is descriptive only.
- The suite evaluates short final answers. Do not infer free-form reasoning ability, safety, long-context performance or the isolated effect of a training update from these cross-model comparisons.
