# Reproducing the Muse Q comparison

Shafaet Brady Hussain · SpectraMind Q - Muse Glimmer 1.5 30B · Version 1.0

Open `comparison.html` in a browser. It works offline. Select the Q4 control to inspect how answers change when training and project notes vary. The question set and recorded Qwen4 answers are from the author's [earlier study](https://github.com/ResearchForumOnline/research/tree/main/artifacts/spectramind-q-stock-2026-12-16).

## Check the arithmetic

Run `python verify-scores.py` with Python 3.11 or later. No external packages or weights are required. The checker reads the saved answers, recalculates the three scoring rules and verifies all ten main pairs and the five Q4 control contrasts. It checks whether the inputs match where the same reply was reused. It does not verify the truth of the answer key.

## Replay a released build

Place one GGUF in this directory or in its GGUF subfolder. Use a trusted llama-server with Glimmer 1.5 support. We used Windows Vulkan b12969. Run `python replay.py Q4 "/path/to/llama-server" "new-results"` with a new empty output folder. Substitute Q5 or Q3 as needed. The program verifies the whole GGUF first and then uses a temporary local server. Different engines or devices can give different replies.

The report gives the original parent revision and quantization method. To reconstruct the Q4 control from the verified BF16 parent with llama-quantize b13335, apply the following tensor overrides to Q4_K_M. Keep attention query, key, value and output projections in FP16 for layers 40–51. Use Q8_0 for attention keys and values below layer 40, Q5_K for token embeddings and Q6_K for the output. The parent conversion and both template hashes are in `q4-control.json`.

## Reading the records

* `scores.json` has exact, relaxed and value counts. Within a pair labelled A-to-B, wins are new passes by B, and losses are passes unique to A.
* `glimmer-answers.json` has the main replies and timing measurements. `paired-results.csv` aligns them with the archived Qwen4 replies. QQ is SpectraMind Q on Qwen4. SS is stock Qwen4.
* `q4-control.json` identifies the four conditions described in `CONTROL.md`. A copied reply carries a reused_from label and the corresponding original input hash.
* `builds.json` gives file SHA-256 hashes and local configuration. `training-result.json` gives aggregate training measurements. The raw curriculum and notebook are withheld.
* `research-prompts.json` contains four additional benign questions and the actual replies. This small sample cannot demonstrate unrestricted compliance.
* Original research text and measurements are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code and model use are subject to the included Apache 2.0 licence and applicable upstream terms. See NOTICE.txt and GSM8K-LICENSE.txt for third-party credits.
