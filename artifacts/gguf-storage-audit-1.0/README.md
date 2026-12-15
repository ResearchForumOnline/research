# What does a quantization label predict? A storage audit of 21 GGUF files

Shafaet Brady Hussain · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544) · 15 December 2026

[Paper](../../papers/gguf-storage-audit-1.0/README.md) · [Archived version 1.0](https://doi.org/10.5281/zenodo.25247752) · [Citation](CITATION.cff) · [Licenses](LICENSE.txt)

## Reproduce the directory and size audit

Use CPython 3.12 with assertions enabled. Run in this directory. [inputs.csv](inputs.csv) gives all 21 source files, immutable revisions, declared full lengths and SHA-256 identifiers, sample lengths and locally verified digests.

```sh
python inspect_gguf.py ranges --fetch
python decompose.py
```

Both commands use only the standard library. Allow 734,215,680 bytes for the saved inputs. The first command stores the beginning of each file under its group and variant. Nineteen are partial reads. Only the two AgentZero entries require entire files. The byte counts refer to stored samples. Servers may transfer more if a range request is ignored. To rerun offline retain those inputs and omit `--fetch`. No model weights are included or executed.

## Cross-check using a second reader

```sh
python -m pip install gguf==0.19.0
python crosscheck.py ranges
```

Run after the first step. This slower check uses the reference package’s directory parser and quantization size table. The subclass intercepts tensor construction before accessing the missing array data. It compares data starts and 7,475 tensor entries in sequence to the custom reader. The version is pinned because the hook is internal. Allow several minutes and memory for expanded tokenizer metadata.

## Read the results

- [files.csv](files.csv) gives byte budgets and shape-list hashes for 21 files. Figure 1 takes bits_per_element for the three Q4 and Q8 comparisons.
- [storage.csv](storage.csv) totals the encoded tensors by type. [largest.csv](largest.csv) records the largest tensor by bytes and selected metadata.
- [pairs.csv](pairs.csv) compares each variant to its F16-labelled sibling. The naive estimate rounds up to whole bytes. Declared sizes are from repository metadata for 19 prefix-only files.
- [q4_gap.csv](q4_gap.csv) attributes the exact difference from four bits per element in bits. Sum only additive rows within a family. The largest tensor is a subset. Run `python decompose.py` directly to check this table offline without any downloads.

Both main programs compare saved results by default. Use `--write` on a working copy to replace the four directory tables or the gap table respectively. The reader supports the observed little-endian GGUF v3 encodings and takes verified files only. The audit makes no claim about unexamined weight values or model quality.
