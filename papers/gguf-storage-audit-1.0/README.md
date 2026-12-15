# What does a quantization label predict? A storage audit of 21 GGUF files

**Shafaet Brady Hussain** · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544)

Independent working paper · 15 December 2026 · Version 1.0 · [DOI 10.5281/zenodo.25247752](https://doi.org/10.5281/zenodo.25247752)

[Read the PDF](gguf-storage-audit-1.0.pdf) · [Download the paper and replication package](https://zenodo.org/records/25247752) · [Code and tables](../../artifacts/gguf-storage-audit-1.0/)

### Abstract

A file named Q4_K_M can contain several tensor encodings. How far would a four-bit storage estimate fall short, and which parts of the file explain the difference? This audit pairs 21 GGUF files from nine release families using exact tensor names and shapes. Two readers agree on all 7,475 directory entries. The eight full-model Q8 files occupy 8.502 to 8.552 file bits per stored element. The three Q4_K_M files span **4.967 to 5.904 bits**.

In the largest proportional Q4 shortfall, one Q6_K embedding tensor accounts for 68.28% of the gap. Header and padding together explain only 1.44%. A separate pair of AgentZero downloads bearing different precision labels are byte-identical LoRA adapters with F32 storage. The audit measures file layout. It makes no inference about generation quality or memory required to run the models.

![Measured bits per element for three matched Q4 and Q8 releases](figure-1.svg)

*Figure 1. Whole-file bits divided by stored tensor elements. Each pair has the same named shapes. Bars start at zero. Q4 denotes Q4_K_M and Q8 denotes the Q8 sibling.*

### A practical question

A download budget can be read directly from a repository’s file lengths. A reusable estimate for an unpublished conversion needs more information. The directory lets us separate block overhead, the choice of encoding for large tensors and container overhead.

## 1. Inputs and verification

### Pairing by structure

The [input manifest](../../artifacts/gguf-storage-audit-1.0/inputs.csv) fixes repository, revision, path, reported byte length, large-file SHA-256 identifier and the digest of the bytes examined. Families were selected from [shafire’s public releases](https://huggingface.co/shafire) with a single-file F16-labelled artifact and a Q8 sibling. Three also provided a Q4_K_M sibling. Split and unpaired files are outside the comparison. This is a purposive sample from one publisher.

For each of 12 comparisons, the sorted list of tensor names and ordered dimensions agrees exactly with its F16-labelled sibling. This guards against comparing different tensor inventories. It cannot establish common training history, weight equality or a particular conversion path. The one adapter pair is reported separately.

### Reading directories without loading models

The run read 734,215,680 bytes. Sixteen files contributed 12 MiB prefixes and three Gemma4 files contributed 32 MiB prefixes. Both AgentZero files were downloaded in full. A custom reader parsed the little-endian version 3 [GGUF format](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md), including metadata, directory entries and aligned tensor-data starts. It verified unique names, divisibility of the first dimension by block size and every successive aligned offset.

A second pass used the [gguf 0.19.0 reader](https://pypi.org/project/gguf/0.19.0/) with array loading disabled. The two implementations agreed on each data start and each tensor’s offset, name, dimensions, encoding, element count and byte count.

| Evidence | Files | What was checked |
|---|---:|---|
| Prefix and published length | 19 | Complete directory and size consistency |
| All bytes | 2 | Directory, file digest and direct equality |
| Combined | 21 | 7,475 tensor directory entries |

For the 19 prefixes, the stored sample digest authenticates the analysis input. The full payload hashes for those files are repository metadata. Corruption or replacement outside the inspected range cannot be excluded by directory checks alone.

## 2. Reconstructing the byte budget

### Why an eight-bit block costs more than eight bits

Let N be the sum of dimension products over all stored tensors, B the published file length in bytes, H the aligned start of tensor data and P the bytes between tensors plus final padding. For tensor j with n elements, block length q and block size w bytes, its payload is (n / q) × w. The reader checks that no partial blocks are required.

> B = H + P + sum of tensor payloads               file bits per element = 8B / N

The [encoding definitions](https://github.com/ggml-org/llama.cpp/wiki/Tensor-Encoding-Schemes) account for values stored with each block. For example, 32 Q8_0 elements take 34 bytes. Even a file consisting entirely of such blocks would need 8.5 bits per element before the container is added.

| Encoding | Elements per block | Bytes per block | Bits per element |
|---|---:|---:|---:|
| F32 | 1 | 4 | 32 |
| F16 | 1 | 2 | 16 |
| Q8_0 | 32 | 34 | 8.5 |
| Q4_K | 256 | 144 | 4.5 |
| Q6_K | 256 | 210 | 6.5625 |

Each computed tensor end determines the next aligned start. The last end must lie within one alignment interval of the published length. Any permitted trailing bytes count toward P. The result is a consistency check against the stated length, with terminal padding determined from that length.

### Two denominators

For a nominal b-bit budget, round bN / 8 up to a whole byte to obtain E. The shortfall is 100 × (B − E) / B, as a share of the actual bytes needed. File reduction is 100 × (1 − B / F), where F is the paired F16-labelled length. A large reduction and a large shortfall can coexist. N counts stored scalar slots, which may differ from advertised parameter counts.

## 3. Matched releases and the four-bit gap

### Eight model families

The Q8 variants reduce file length by 46.65% to 46.87% against their siblings. Budgeting one byte per stored element misses 5.90% to 6.45% of actual Q8 file length. The [pair table](../../artifacts/gguf-storage-audit-1.0/pairs.csv) gives exact byte counts. Dashes indicate no Q4 comparison in this sample.

| Family | Q8 bits | Q8 reduction | Q4 bits | Q4 shortfall |
|---|---:|---:|---:|---:|
| Spectra8 | 8.509 | 46.85% | — | — |
| SpectraMindQ | 8.502 | 46.87% | — | — |
| MicroSpectraMind | 8.552 | 46.72% | — | — |
| SpectraMind3 | 8.521 | 46.81% | — | — |
| SpectraMindz | 8.509 | 46.85% | — | — |
| Fusion-4B | 8.513 | 46.84% | 4.967 | 19.46% |
| Qwen3-1.7B | 8.529 | 46.79% | 5.149 | 22.32% |
| Gemma4-E2B | 8.551 | 46.65% | 5.904 | 32.25% |

### What drives the variation?

For attribution, compute the gap exactly in bits, 8B − 4N. Each encoding contributes its payload bits less four times its element count. Header and padding contribute all their bits. The sum is checked for each file, avoiding even a half-byte of rounding ambiguity.

| Family | Elements in Q6_K | Gap from Q6_K | Gap from header and padding |
|---|---:|---:|---:|
| Fusion-4B | 21.99% | 58.28% | 1.23% |
| Qwen3-1.7B | 30.03% | 66.97% | 2.41% |
| Gemma4-E2B | 65.03% | 87.50% | 1.44% |

In each case, Q6_K contributes more than half the gap, even in the two files where it stores a minority of elements. The decomposition is an accounting identity. Three examples cannot establish typical proportions for other model families.

## 4. Two checks a release maintainer can run

### Inspect the largest tensors

In the [Gemma4-E2B release](https://huggingface.co/shafire/OpenZero-Gemma4-E2B-Agentic-GGUF), the Q4_K_M variant has 541 tensors. The simple budget predicts 2,314,284,818 bytes. The file needs 3,416,119,872 bytes. Just 26 Q6_K tensors occupy 72.27% of that file.

| Storage | Tensors | Stored elements | Bytes |
|---|---:|---:|---:|
| Q4_K | 251 | 1,604,714,496 | 902,651,904 |
| Q6_K | 26 | 3,009,806,336 | 2,468,981,760 |
| F16 | 1 | 13,762,560 | 27,525,120 |
| F32 | 263 | 286,243 | 1,144,972 |
| Header and padding | — | — | 15,816,116 |

The Q6_K tensor per_layer_token_embd.weight stores 2,348,810,240 elements in 1,926,758,400 bytes. That is 56.40% of the file. Its 752,353,280 bytes beyond a four-bit budget account for 68.28% of the full gap. This contribution sits inside the Q6_K row and must be counted only once.

### Compare payload identity before comparing labels

The pinned [AgentZero F16](https://huggingface.co/shafire/AgentZero-F16-GGUF/tree/51bc1d87383ad5fa21e77e0a878140d2f34c10be) and [AgentZero Q8](https://huggingface.co/shafire/AgentZero-Q8_0-GGUF/tree/41fa7e88f27670f7e9bbd0d83b1b0cac996fd085) files each contain 216,112,896 bytes. Their full SHA-256 digests match, and a direct binary comparison passes. Both declare a Gemma2 LoRA adapter and store all 588 tensors in F32. They represent one unique payload at these revisions. The files do not reveal why the labels differ.

### Replication and limits

The [replication guide](../../artifacts/gguf-storage-audit-1.0/) regenerates the tables and describes the second reader. No weights are redistributed. File size alone cannot predict runtime memory, throughput or accuracy. A release checklist should record file length, digest, model or adapter type, and bytes by actual tensor encoding.

*The author publishes the files examined here. At the author’s request, OpenAI Codex designed and ran the analysis, checked the outputs and drafted the manuscript. This independent working paper has not undergone peer review. Original text, tables and figure are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is MIT licensed.*
