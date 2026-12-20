# Quantum Seal V · compress, protect and recover

The local tool stores a public byte stream in independently compressed blocks. Its file extension is `.zv14`. This is a research format. The DEFLATE payload uses [RFC 1951](https://www.rfc-editor.org/rfc/rfc1951). All surrounding framing and bit order are specific to this experiment. The program uses only the Python standard library.

## Try the supplied example

In the output folder, run the following commands with Python 3.12. In the full replay archive the example is under `examples/`.

```text
python seal_archive.py unpack pairs.zv14 measured.bin
python seal_archive.py pack measured.bin repacked.zv14
python seal_archive.py unpack repacked.zv14 recovered.bin
python -c "from pathlib import Path as P; assert P('recovered.bin').read_bytes()==P('measured.bin').read_bytes()"
```

The decompressed sample is 600,000 bytes. It contains exactly the two selected binary outcomes per shot in the new experiment, concatenated in ascending job-label order, then in returned order within each job, Alice followed by Bob, most significant bit first. It includes the control. It omits seven readout bits per shot and all metadata. The archive includes a separate stream of all nine outcomes, individual provider records, metadata and circuits.

For maximum compression on these readouts, use the supplied pairs-level9.zv14 and nine-level9.zv14 or pack with `--level 9`. In the nine file, the nine recorded positions run from Q8 down to Q0 in the provider's word order. Packing is continuous, most significant bit first. Level 9 produced 1,422,120 bytes for the pair stream and 2,455,740 for the nine-bit stream. On this dataset the nine-bit stream at level 9 uses 9.05% less space than even the original 2,700,000 bytes. It still uses more space than plain DEFLATE without protection.

Choose new output filenames. The program declines an existing destination. Keep the original until you verify the restored bytes. Default decompression stops at 1 GiB of output. The `--limit` option sets another byte limit. If the process is interrupted, discard any partial output. The code targets local regular files under the user's control.

## How the encoder chooses

1. Read at most 65,520 bytes. Default blocks align both two-byte and nine-byte groups. The last block can be shorter. An empty file has one final zero-length record.
2. Compare the original bytes with three raw DEFLATE streams at level 6. One uses the bytes as supplied. One splits pairs into separate A and A XOR B bit planes. The third transposes consecutive nine-bit words into nine planes. The pair transform can put a common outcome in one place. Nine planes can bring repeated readouts on unused qubits together. Neither transform removes data.
3. For a width of 2 or 9, transpose complete groups of eight width-bit samples into plane bytes, plane zero first. Keep any incomplete group unchanged at the end. During decoding, inflate first, reverse the XOR if present and restore the interleaved order.
4. Choose the smallest **protected** size, allowing for padding. Break equal-size ties in order raw, plain DEFLATE, pair, nine. Add the independent header to each block. Thus each stored block takes at most its protected raw cost including the same header. Small inputs can cost much more than their unprotected source.
5. Protect the entire header and chosen body separately. On decode check code membership and padding before using either. Bound decompression to the declared output, require a complete stream and check the restored byte count, CRC, sequence and final flag. Fail closed on a bad record. There is no automatic error correction.

For reproducible comparisons, `--layout raw` skips compression. `--layout deflate` tries ordinary DEFLATE with raw fallback. The `pairs` and `nine` arguments also allow the matching transform. Default `auto` permits all four modes. `--level 1`, `6` and `9` correspond to the three benchmark levels. Exact compressor output may vary by zlib version. A level change cannot affect the decoded bytes of a valid file. The benchmark uses zlib 1.3.2.

## Record layout

Each block starts with a protected, fixed-width 20-byte header. All integers use big-endian byte order. No file prefix is required. The ASCII identifier selects this version.

| Offset | Bytes | Meaning |
|---|---:|---|
| 0 | 4 | ASCII ZV14 |
| 4 | 4 | Sequence number starting at zero |
| 8 | 4 | Uncompressed byte count, at most 65,520 |
| 12 | 4 | Highest bit signals last block, next three give mode, remaining 28 give body length before padding |
| 16 | 4 | CRC-32 from zlib over bytes 0 through 15 followed by the original uncompressed block |

The mode values are 0 for uncompressed, 1 for plain DEFLATE, 2 for pair planes and 3 for nine planes. Modes 1 through 3 use one independent raw stream without a gzip or zlib wrapper and without a shared dictionary. A compressed stream must be shorter than the input. The CRC is stored separately from DEFLATE. The decoder checks for extra blocks after the final flag. The archive is read sequentially. It has no index and does not resynchronise after a lost header.

## Bit wiring and costs

Pad each header or body with zero bytes up to a multiple of five. Read five bytes most significant bit first as eight consecutive five-bit indices. Use the V14 column of `vocabulary.csv`, in decimal index order. Take four consecutive indices per frame. Send one bit of each word in lane order 0, 1, 2, 3 before advancing to the next bit. Use these source bit positions in order, with bit 0 at the right of each printed word.

```text
1 10 13 11 12 3 4 6 8 0 2 5 7 9
```

A frame stores 20 data bits in 56 bits. Every five input bytes require 14 output bytes. The fixed protected header costs 56 bytes. A body of m bytes costs 14 × ceil(m / 5). The input length and selected body length are independent. This framing does not compress every source. A short 100-byte body costs 336 bytes with metadata and no compression. 

In strict mode any nonempty set of bit substitutions confined to one span of at most 36 consecutive stored bits must be detected. Word membership is sufficient, including at frame boundaries. This guarantee covers the encoded header as well as the body. It applies to the on-disk stream **after** protection. Recompressing the whole protected stream changes the channel on which errors occur and removes that direct guarantee. A 37-bit span can change a valid V14 frame to another. The CRC may still detect that change. Membership or a checksum alone cannot prove who made a record.

## Evidence and limits

- `deflate.csv` compares protected and unprotected storage. Compare `automatic` with `framed_raw` to isolate compression. Compare with `unframed_v14` to include the extra headers. The `ordinary`, `pairs_transform` and `nine_transform` columns compare each individual method with raw fallback. Mode counts and per-block byte counts are in `deflate-blocks.csv` for level 6. 
- `deflate_stream` and `deflate_after_v14` are whole-stream measurements with no extra headers. The second compresses routed V14 bytes. Those two comparison columns lack an outer V14 layer. `plain_chunk_sum` measures ordinary independent DEFLATE payloads before any framing or fallback.
- `archive_tests.py` compares the standard library implementation with the NumPy bit layout. It exercises empty, short, block-boundary and multi-block inputs, the three compressed transforms, wrong sizes, missing and reordered blocks, trailing bytes, CRC mismatches and damaged records. Altered inputs are disposable test data. The 59,850 bit and burst cases on a 210-byte record test each starting point and length through 36 with one reproducible interior pattern per window. The full span guarantee comes from the separate projection check.
- `archive_inflate.cjs` independently reads four level-6 and two level-9 examples, reconstructs the bit order and compares all bytes by SHA-256. Both language runtimes use standard DEFLATE libraries. This is a second implementation of the surrounding protocol.
- `cost.py` reports local wall time for the first 65,520 bytes of each binary stream, with five timed repetitions and one warm-up per implementation. An integer transpose processes many byte positions together. The reference uses a loop per bit. Both produced identical files on all four inputs. On the first nine-bit block at level 6, median encode time was 42.73 ms versus 289.38 ms for the loop. Ordinary DEFLATE with V14 took 26.86 ms and stored 84,196 bytes versus 71,106. These timings are specific to one desktop, Python 3.12.14 and one block of data. They omit file access. See timing-local.csv. The archive makes no portable speed claim.
- Keep secret material out of this research codec. It provides neither secrecy nor authentication. No production, throughput or reliability guarantee is implied. The measured files are for non-commercial scientific use. Do not use them as keys.
