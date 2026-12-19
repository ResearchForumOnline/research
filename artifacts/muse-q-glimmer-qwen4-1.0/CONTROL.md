# Glimmer Q4 control experiment

This supplement was specified on 19 December 2026 before any Glimmer evaluation answers were collected. The main plan and its primary comparisons remain unchanged. Its SHA-256 is `92464d2ca9c95c0aa0b92ed684a591cc3deca0543947b2476acba621b2b7b878`.

Compare the same mixed Q4_K_M conversion of Muse Glimmer 1.5 with and without the learned attention updates, crossed with the original and the SpectraMind Q chat templates. The experiment is descriptive. It estimates the effect of changing the trained matrices and short reference notes on these specific prompts.

| Cell | Weights | Chat template |
| --- | --- | --- |
| B0 | Before adaptation | Native Glimmer |
| B1 | Before adaptation | SpectraMind Q |
| T0 | Adapted | Native Glimmer |
| T1 | Adapted | SpectraMind Q, as in the main Q4 evaluation |

Run the 64 questions on B0 after the three main builds. Compute the exact token sequence for each prompt with both templates. Hash each ID list encoded as a sorted-key JSON array with default separators and one trailing newline in UTF-8. For the two crossed conditions, reuse the recorded reply for the same weights where the token sequence did not change. Generate the remaining replies in original order. This avoids treating duplicated prompts as independent measurements. Verify all four sets of token hashes. Fix the Glimmer template date to 19 December 2026 and use the direct-answer settings in the main plan.

Report raw scores and the paired changes B0 to T0, B1 to T1, B0 to B1, T0 to T1, and B0 to T1. Report the exact-pass interaction as (T1 − T0) − (B1 − B0). Report which inputs actually changed. Expect seven from the template conditions. Show all outcomes regardless of direction. No control answer may be used for training or changing the main scores. Small samples, similar tasks, possible numerical variation and prompt caching limit generalisation.
