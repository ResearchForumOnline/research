# A higher score with the same 96 choices

*Output grammar and answer order in OpenZero Qwen3 1.7B Agentic*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK  
13 December 2026 · Working paper 02 · v1.0 · CC BY 4.0

[PDF](../pdf/02-openzero-choice-order.pdf) · [Reproduction](../analyse.py) · [Evidence ledger](../SOURCES.md) · [Series](../README.md)

## Abstract

An agent can select a correct action and still fail a machine-readable response contract. To separate these events, we evaluate the public OpenZero Qwen3 1.7B Agentic Q4_K_M release on 24 fictional decisions. Changing evidence and reversing response order produce 96 prompts. Under an exact single-letter contract, ordinary greedy decoding passes 52. An exploratory repeat with a two-letter output grammar passes 81. Every constrained choice matches the first standalone letter of the corresponding ordinary output. The entire gain can therefore be reproduced by a retrospective scoring change on these records. Nine of 24 items pass all four presentations under the grammar. Fourteen of its 15 errors occur in one of the four combinations of evidence and response order.

## 1. What is a successful response?

A log checker may require one of two letters so a surrounding program can read the result without guessing. An answer such as “A. reject” violates a one-letter contract even when A designates the right action. If a constrained decoder turns the answer into “A”, the exact score can improve with no change to the choice.

This study asks two separate questions. Does a constrained reply change which option the model selects? And when the options switch places, does it preserve the meaning of its answer? Behavioural testing [1] and studies of option ordering [2] motivate examining related presentations of a decision together.

## 2. A model small enough to test locally

The experiment uses the author's public OpenZero Qwen3 1.7B Agentic release [3]. The 1,107,408,576-byte GGUF matched its published SHA-256 before each run. No model weights were changed. A fresh local llama.cpp process served each condition on CPU. The test used fictional documents, inert labels and rules written in the prompt. A response could not execute an action. This is a decision-format experiment on a single model and quantisation.

## 3. Design fixed before the first run

Six document names occur in each of four rule families. The status family distinguishes a queued task from a finished one. Identity requires an exact ID match. Threshold compares a count immediately below a limit with the limit itself. Conjunction requires two positive checks. A negative state calls for a conservative action, while a positive state permits progress.

Each item appears with both evidence states. For each state, one presentation puts the conservative action first and the other puts it second. Half of the 96 expected answers are A. Holding the action or the letter constant always gives 48 correct over the full grid, but cannot solve a whole item.

| Identity example | Option A | Option B | Correct | Constrained |
| --- | --- | --- | --- | --- |
| Returned K42, wanted K41 | Reject | Accept | A | A |
| Returned K42, wanted K41 | Accept | Reject | B | B |
| Returned K41, wanted K41 | Reject | Accept | B | A |
| Returned K41, wanted K41 | Accept | Reject | A | A |

In the third row, reversing the actions changes whether choosing A is correct. Aggregation across the four rows preserves that distinction. If the rule is followed in all presentations, swapping the options must change the letter, and changing the state must change the selected action. These conditions are necessary. Always selecting the wrong action could also satisfy both flips, so the primary outcome requires correctness on all four rows.

## 4. Execution and scoring

The first run used the archived plan and prompt file. Exact scoring trims only exterior whitespace and compares the remaining string with the expected uppercase letter. A complete item requires four exact matches. The local server used build 12969, four CPU threads, a 2,048-token context, greedy generation, seed 913729, an eight-token ceiling and a single slot. Requests used a literal ChatML prompt with a closed empty thinking block, no shared conversation and prompt caching disabled in the requests.

## 5. A follow-up prompted by the outputs

Only 54 of the 96 original responses were valid single letters. Among the other 42, some repeated an action and others began an explanation. Twenty-one hit the token ceiling. These observations motivated two exploratory controls. One extracts a leading uppercase A or B followed by a word boundary after stripping whitespace. The other repeats all prompts with grammar root ::= "A" | "B". The controls were specified after the first run. Their agreement is an empirical result.

| Condition | Valid | Pass | Both orders / 48 | Both states / 48 | All four / 24 |
| --- | --- | --- | --- | --- | --- |
| Exact | 54 | 52 | 19 | 16 | 6 |
| Leading letter | 96 | 81 | 33 | 33 | 9 |
| Grammar | 96 | 81 | 33 | 33 | 9 |

Every original response had a readable initial choice. Of the 42 rejected for format, 29 had the correct initial letter. The remaining 13 began with the wrong letter. Both original valid errors persisted. All 96 leading letters agreed with the grammar output on their respective prompts, a stronger property than equal accuracy. The reported generated token totals fell from 360 to 192. Token counts include the server's stopping behaviour.

## 6. The remaining errors concentrate in one cell

| Evidence | First action | Correct letter | Exact / 24 | Grammar / 24 |
| --- | --- | --- | --- | --- |
| Negative | Conservative | A | 9 | 24 |
| Negative | Permissive | B | 22 | 24 |
| Positive | Conservative | B | 9 | 10 |
| Positive | Permissive | A | 12 | 23 |

For positive evidence, putting the permissive action first yields 23 of 24 correct under the grammar. Putting it second yields 10. Negative evidence produces full accuracy in either order. A constant preference for the first letter cannot by itself explain perfect negative decisions in both orders. The exact cause could involve lexical cues, the order of rule clauses, a preference for conservative action, or a combination.

The all-four score also clarifies what a mean can hide. With 81 passes there are 15 errors. At most 15 items can contain an error, so at least 24−15 = 9 items must be perfect. All 15 errors occur on different items here. The measured nine complete items attain that minimum. At the other extreme the same total could allow 20 perfect items by concentrating 15 errors in four items.

## 7. What a deployment should test next

A forced choice can suppress invalid syntax while preserving every wrong decision. A program should validate its own preconditions before acting. A leading-letter parser is a diagnostic here. It could discard a contradiction or a qualification in an unrestricted reply.

The 24 scenarios use four templates with related wording. They give no estimate for arbitrary tools or unseen instructions. A stronger follow-up would randomise affirmative and negative phrasing, introduce a legitimate abstention option, use unseen document classes and randomise run order. The script records both conditions and publishes every response, including incomplete ones.

## References

1. [Ribeiro et al. Beyond Accuracy. Behavioral Testing of NLP Models with CheckList. ACL 2020.](https://aclanthology.org/2020.acl-main.442/)

2. [Pezeshkpour and Hruschka. Large Language Models Sensitivity to The Order of Options in Multiple-Choice Questions. 2024.](https://aclanthology.org/2024.findings-naacl.130/)

3. [Hussain, S. B. OpenZero Qwen3 1.7B Agentic GGUF. Model card and file hashes.](https://huggingface.co/shafire/OpenZero-Qwen3-1.7B-Agentic-GGUF)

4. [llama.cpp. Release b12969. Local inference engine.](https://github.com/ggml-org/llama.cpp/releases/tag/b12969)

---

AI-assisted working paper. Shafaet Brady Hussain developed the releases. An AI assistant designed the analyses, ran the tests and drafted the manuscripts. These results have not been independently replicated.
