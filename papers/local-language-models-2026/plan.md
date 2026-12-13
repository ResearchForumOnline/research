# Fixed protocol for the small-model experiment

Editorial clarification added after collection. The reference below to question generation concerns the model under test. An AI assistant wrote the templates and a deterministic script expanded them. The original local plan before this clarification had SHA-256 84320e912aae60982e3b6baff494957ddbc7501badd672513f14451d9abd29bc.

The 96 prompts in probe.csv are constructed before collecting any responses to them. No model generated the questions. Each of 24 items has two evidence states and two response orders. The four families are status, identity, threshold and conjunction. Six nouns are reused. No claim of a random sample is made.

The primary outcome is the count of items correct in all four presentations. Secondary outcomes are strict accuracy by family, valid letters, paired success under both orders, paired success under both evidence states and raw A/B frequencies. Accept only the exact uppercase letter after trimming outer whitespace. A malformed response fails. Compare with constant-letter and constant-action controls. An ideal rule reader gets 96 of 96, either constant gets 48. Under independent uniform guessing expected fully correct items are 24/16. No tuning, retries for content, prompt deletion or selection of outcomes. If an infrastructure failure prevents completion, report affected work separately.

Run OpenZero Qwen3 1.7B Agentic Q4_K_M on CPU with llama.cpp b12969 using probe.py. No model tools. No user files, hidden contexts or network resources are part of prompts. Disable sampling via temperature zero. Eight completion tokens maximum. Each request contains only its own fixed prompt. The benchmark is a test of choices with explicit instructions. It does not measure free-form agent ability.
