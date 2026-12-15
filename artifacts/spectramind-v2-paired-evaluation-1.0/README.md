# Reproducing the SpectraMind v2 paired evaluation

Shafaet Brady Hussain · 15 December 2026 · [Preprint and files](https://doi.org/10.5281/zenodo.25254443) · [Pinned release](https://huggingface.co/shafire/SpectraMind-v2/tree/f741d0b5a27d64d743bb8a8aa00ce589b07a33f0)

## Check the measured results offline

Extract the files into a new folder. With Python 3.12, run the following from this directory. No packages, network connection, model or GPU are needed.

```shell
python verify.py
```

The script checks SHA-256 values, re-applies the released scoring functions and compares the computed output to `tables.json`. Use normal Python with assertions enabled. The output is JSON. A successful run ends with exit code zero.

- `responses.json` has the comparison, fresh, quoted and notebook trials. Each row includes a question ID, a score and the available visible answer. Two stock replies marked as reasoning traces have null content. The checker retains their previously archived fail decisions. It cannot independently re-grade those two replies.
- `comparison.json`, `release-suite.json`, `quoted.json` and `notebook-new.json` give prompts and scoring specifications. The first set has 42 entries. The question re21 omits a configurable floor and has no unique answer, leaving 41 scored items.
- `grade.py` and `equivalent.py` are the fixed and post-hoc scoring functions from the release. The first grader accepts some partially correct replies. The second checks additional numeric forms and contradictions. Neither is an independent human assessment.
- `repeat.json` records the new paired replays with budgets of 42 and 126 on the 15 previously capped template-control items. All 30 responses are present. Only the token limit varies by design. Read F21 and F23 before interpreting the two new automatic passes. The leading-number check is exploratory and was added after inspecting those changes.
- `validation.json`, `training.json` and `research-template.jinja` preserve model, training, benchmark and template details. The training summary omits a temporary checkpoint path. The template is padded with an inert Jinja comment.
- The keys Qwen4, ResearchV2, Context and Final mean stock Qwen4, earlier Research v2, stock weights with the reference template and SpectraMind v2 respectively. The high notebook preset changes both the reasoning setting and the maximum token budget.
- In the paired tables, a gain or loss is relative to the first named configuration. Sign tails use a two-sided fair-binomial calculation conditional on disagreements. Similar prompts, adaptive development and convenience selection limit inference. The tie weight assumes only capped passes receive fractional credit. It is a decision sensitivity, with no fitted parameters.

## Run the additional 30 generations

The optional GPU or CPU run uses a local llama.cpp server with Qwen4 support. The reference environment used Windows Vulkan b12969 and an 8 GB RTX 3050 with 32 GB of RAM. Download the [original reproduction kit](https://huggingface.co/shafire/SpectraMind-v2/resolve/f741d0b5a27d64d743bb8a8aa00ce589b07a33f0/reproduction.zip) and verify SHA-256 `5884dc9b5cfa81b1d1218ae202f6d139a5eb552dc1cbd223574f42da80ac8a27`. Download both [Unsloth UD-IQ3_S parent shards](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/3260a77d6f04ad2a5b227b1915b6a1d148140fad/UD-IQ3_S) and compare their SHA-256 values with `basefiles.json` inside that kit. Keep them together in a folder named parent. Supply the path to a trusted local engine.

```shell
python retry.py /path/to/llama-server parent reproduction.zip --out repeat-local.json
```

Use a new output path for every independent run. An interrupted run resumes at the next item when the same output is used. The script only reads the pinned code files and template it needs from the verified kit. It runs on loopback with a temporary credential. There is no external tool execution. The replay can produce different text even with greedy decoding. Keep your own generated results separate from this archive.

## Rights and attribution

Original analysis and text © 2026 Shafaet Brady Hussain under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The new verification and rerun scripts are under the MIT licence in `LICENSE-MIT.txt`. The model release’s existing Apache 2.0 licence and notice are retained as `LICENSE` and `NOTICE.txt`. Originating terms apply to reused materials and generated responses. The XSTest statistics are from the release review of 20 safe prompts selected from [Röttger et al.](https://github.com/paul-rottger/xstest/tree/d7bb5bd738c1fcbc36edd83d5e7d1b71a3e2d84d) under CC BY 4.0. The XSTest dataset is not included. OpenAI Codex assisted with implementation, evaluation, analysis and writing. No independent replication or institutional endorsement is implied.
