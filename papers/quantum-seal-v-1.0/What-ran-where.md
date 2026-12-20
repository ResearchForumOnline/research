# What ran on the quantum computer?

**The language model ran on a conventional computer.** Tuna-9 ran short quantum circuits. Software used the measured bits to score a tightly defined question. The experiments below count different things.

| Experiment | What ran locally | What Tuna-9 did |
|---|---|---|
| Muse Q Boundary Lab | Two GGUF builds of SpectraMind Q Muse Glimmer 1.5 30B generated short answers through llama.cpp. Local code handled permissions and test records. | The quantum hardware did not generate text. |
| [Quantum AI Testing](https://doi.org/10.5281/zenodo.25435881) | Existing answers from Q4, Q5 and Q3 were compared for agreement. Of 64 questions, 58 were eligible and six were held. | Measured circuits representing the four agreement patterns. Many shots tested each pattern. No questions or text answers were sent. |
| Quantum Seal V | Generated binary requests, encoded a four-bit message, scored all guesses, compared layouts and compressed the results. No new LLM answers were needed. | Executed 96 fixed circuits on one chip. Each returned 25,000 nine-bit outcomes. Two selected bits per shot fed the scoring software. |

## Why scoring was fast

In Quantum Seal V a question is a choice of a bit. For example, if a source pair is 10, a selector asks for either the first bit (1) or the second (0). A group has four pairs and four selectors. The receiver guesses all four answers after one four-bit message. A public rotation chooses which pair may use assistance. 

There were 600,000 distinct *positions in a matched request list*, reused across four conditions. Many positions share the same small binary input. There were 2,400,000 physical shots and 9,600,000 scored bit guesses for each fixed decoder. Replaying another decoder adds no new observations. A shot is one repetition of a circuit. It is not an independent natural-language answer, a token or a model inference.

## How long the earlier language model took

These times sum the per-answer seconds in the saved local pilot logs. They exclude model loading and unrelated work. The two rows use the same 64 prompts. Each build generated short responses, averaging about 2.5 output tokens per prompt.

| Local build | Answers | Output tokens | Sum of logged time | Average per answer |
|---|---:|---:|---:|---:|
| Q4_K_M | 64 | 162 | 471.7108 s | 7.37 s |
| Q3_K_M | 64 | 164 | 394.3586 s | 6.16 s |

The Q numbers in those names refer to quantized builds. In the circuit diagrams Q1 and Q4 identify physical qubits. Earlier [Muse Q responses](https://doi.org/10.5281/zenodo.25402902) and the local pilot are separate evidence sets. The pilot timings describe those two local builds only.

The source log digests below identify the files inside the earlier Muse-Q-Boundary-Lab.zip. This note contains no prompt text or model files.

| Path | SHA-256 |
|---|---|
| Q4run/answers.jsonl | 6df27f2bd9ee81ad2fb6cba47bcfcb0585c9823efd6b530b531ad02606c2abc5 |
| Q3run/answers.jsonl | 08649493ab1d43f3b08813d789f59bf2c28b13027ab2c77f81697c2eae53603c |

QuTech (2025), [Quantum Inspire Home](https://www.quantum-inspire.com/). Non-commercial research. No claim of a quantum speedup for generating text.
