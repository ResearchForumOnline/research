# Check a Zero Boundary Algebra reset rule

Companion to [When a Second Reset Changes the Verdict](../../papers/zba-phase-reset-0.1.md). Python 3.10 or later and its standard library are sufficient. Work from the repository root. No model, network access or API key is needed.

## Try the counterexample

```console
python artifacts/zba-phase-reset-0.1/verify.py --validator 010010010111111111000000000000000000
```

The rows are `01`, `11` and `01`. A reset at the boundary preserves both verdicts. The row `11` means that after one rotation a second reset yields checked even for a previously rejected record. The shortest sequence that maps every input to one destination is **reset, rotate, reset**, of length three. This is a synthetic example. The 1.1 reference reset behaves differently.

## Enter your own validator

Each bit is the result of the rule on one state. Use 1 for acceptance and 0 for rejection. Read the bits left to right in the following nested order, with phase varying fastest.

| Coordinate | Order |
| --- | --- |
| Evidence | rejected, checked, claimed, sealed |
| Polarity | negative, neutral, positive |
| Phase | boundary, emerging, entering |

The fourth bit must be 0 and the thirteenth bit must be 1, counting from one. Those bits anchor the two boundary destinations. The reference validator is `000000000111111111111111111111111111`.

The output lists the anchor rows, the number of distinct validators under input permutations, the number of endpoint functions, the count of constant functions and the length of a shortest constant word. A length of `null` means no word merges all inputs. Check `rechecks_preserve_both_labels` separately. A swap can change the verdict while preserving two distinct outputs.

## Reproduce the paper

```console
python -m unittest discover -s artifacts/zba-phase-reset-0.1 -p test_verify.py
python artifacts/zba-phase-reset-0.1/verify.py --check
```

The first command tests the examples, malformed inputs and the manuscript table. The second rebuilds and compares [results.json](results.json). Use `--full` instead to print the report. Without flags, the verifier runs the smaller set of 36-state checks.

- **18 states.** The direct search closes all finite words by extending only functions it has not seen before. It checks every one of the 65,536 anchored validators, compares each closure to a separately constructed set of normal forms and measures shortest word lengths. Both methods share the state ordering and generator definitions.
- **36 states.** The census uses the counting proof. There are 34 deterministic witness fixtures covering every size, plus the [1.1 reference](../zba-1.1/zba_reference.py). We check the reference mirror and reset state by state. Phase rotation belongs to the extension. The verifier never calls the reference chain or commitment routines.

## Provenance

The starting points are the [specification](../../papers/zero-boundary-algebra-formal-specification-1.1.md), [reset compatibility paper](../../papers/zba-reset-compatibility-0.1.md) and [cycle memory paper](../../papers/zba-boundary-completion-cycle-memory-0.1.md) as archived in [revision 4de128d](https://github.com/ResearchForumOnline/research/tree/4de128d72a7b23cc0800da664b6441fb45668ed2). The extension treats rotation as a total permutation. Check the actual workflow guards before interpreting any witness as an executable path.

AI assistance was used for the manuscript, calculation and code. Working draft 0.1, 12 December 2026. See [licensing and attribution](../../LICENSE.md) for the paper and original verification code.
