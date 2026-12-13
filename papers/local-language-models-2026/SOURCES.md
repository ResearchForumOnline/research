# Source ledger and reproduction guide

## 01 · TalkToAi Qwen4

[Study inputs at revision da7434c6](https://github.com/ResearchForumOnline/research/tree/da7434c641da16f7f4307cca5a0308a05d2829c1/artifacts/talktoai-qwen4-paired-evaluation-1.0) include the baseline, first Research release and continuation for Windows and Kaggle. Their SHA-256 values are stored in the upstream model-hashes.json. The six run files refer to the same protocol digest. All 16 hashes in that directory's SHA256SUMS.txt were checked for this study and upstream audit.py re-scored the 216 archived cases. No new Qwen4 inference was performed. These are the same records used in the 12 December report and [Evidence and Computation, study 09](https://doi.org/10.5281/zenodo.25147338).

- [Runtime release](https://huggingface.co/shafire/Qwen4-35B-A3B-Uncensored-TALKTOAICODE) is labelled base upstream.
- [Research v1](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-GGUF) is labelled research upstream.
- [Research v2](https://huggingface.co/shafire/Qwen4-35B-A3B-TALKTOAICODE-Research-v2-GGUF) is labelled candidate upstream. training-summary.json in the archive records a continuation of the first Research model. Its 353 training and 35 development rows refer to that stage only.

Rows of qwen4.csv identify the host, release, one-based position, task, category and original strict correctness. Requests counts the saved turns. Prompt and completion are the sums of the corresponding token counts. Milliseconds sums the per-turn seconds as exact decimals after logging to milliseconds. At_limit flags any length finish. Real tool duration is outside this protocol. Missing retries and server loading are excluded.

## 02 · OpenZero Qwen3 1.7B Agentic

The [model card](https://huggingface.co/shafire/OpenZero-Qwen3-1.7B-Agentic-GGUF) specifies the 1,107,408,576-byte Q4_K_M file with SHA-256 1d43348dc10a4b97ec733cc435e398393cd235f7f6088b0cced2382ed8c9b1b7. Both live runs checked this digest and used the same local model on CPU under Windows. The llama.cpp executable reported build 12969, commit 74e7f4465. Its loader warned about an override for a control-like token. Both conditions used the same loader. No pre-existing conversations or external API calls entered the test.

[First protocol](plan.md) and [follow-up](followup.md) describe the order of analysis. The first protocol and CSV were fixed locally before answers were collected. No external preregistration is claimed. The grammar control was chosen after inspecting the original outputs. The task file digest printed at the start of each run was afebe769a6bff9cec201e738ab9fc90e0b0aa40a0ebe06d5e9e1fd8a3512641c. The initial one-number connectivity check of another runtime did not reach generation and supplied no responses to this experiment.

One row of probe.csv corresponds to a unique prompt. State 0 means the condition is unmet and 1 means it is met. Order 0 places the conservative action first and 1 places the permissive action first. The expected answer is A when state and order agree, B otherwise. Each run contains 96 cases, including all nonconforming outputs. Read CSV using a parser that preserves embedded line breaks. responses.csv is the initial run and limited.csv is the A/B grammar run. The limit flag reports truncation. The four cells in results.json are ordered (state, order) = 00, 01, 10, 11. The choices.csv file joins the two runs with the inputs by those keys and item.

To regenerate the prompts without a model, run python probe.py --write-suite new.csv. The scripts below are optional. Install the specified llama.cpp server and obtain the named GGUF separately. Use a different output path for each replication. A new process binds to a random loopback port, uses no external services and terminates at the end. Runs may vary with the build and CPU.

    python probe.py --engine PATH_TO_LLAMA_SERVER --weights PATH_TO_GGUF --out repeat-free.csv
    python constrained.py --engine PATH_TO_LLAMA_SERVER --weights PATH_TO_GGUF --out repeat-grammar.csv

## 03 · July model archive

The [three benchmark sources](https://github.com/ResearchForumOnline/research/tree/da7434c641da16f7f4307cca5a0308a05d2829c1/data/benchmarks) are listed with checksums in rebuild.py. The 8 July first snapshot contributes 80 rows and the extension 110, with 60 identical records in common. Comparing all source fields including multiline response text produces 130 distinct direct observations. No hashed personal identifiers or original response text from that archive are redistributed here. The ten later routed records share no task IDs with the first panel. The registry name alone does not prove byte identity between two routes.

spectra.csv reports two panels. OpenZero-08 gives original HTTP status and the source membership first, extended or both. ZeroThink-09 reports the application status and source followup. All ten routed HTTP statuses were 200 and all six application errors report timeouts. Microseconds are the elapsed seconds expressed as integers to preserve recorded decimal precision. Calculations keep failures in the denominator.

## Rebuilding and checking

Run python verify.py from this directory to verify all file digests, prompt keys, table joins, the two scoring methods and the archived numerical report. Python 3.12 and the standard library suffice. No server, GPU or model is required. Run python analyse.py to print the full result.

For the additional historical source comparison, use a checkout of ResearchForumOnline/research at da7434c641da16f7f4307cca5a0308a05d2829c1 with the original bytes and LF line endings. Run python rebuild.py PATH_TO_CHECKOUT. It reads only the stated benchmark and artifact files. It reconstructs both historical tables in memory and checks their bytes against this release.

## Attribution

Shafaet Brady Hussain developed the model releases and requested this study. An AI assistant designed the new probe and analyses, operated the local inference runs, implemented checks and drafted the papers. The original archives, new outputs and post hoc analyses are labelled separately. This is a set of working papers. It makes no claim of independent validation.
