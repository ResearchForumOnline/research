---
title: "Two wrapping keys, one media hop"
author: "Shafaet Brady Hussain"
date: 2026-12-15
version: "1.0"
status: "Independent technical note"
license: "CC BY 4.0"
---

# Two wrapping keys, one media hop

*An offline test of key custody and encrypted audio in RagLeap’s phone library*

**Shafaet Brady Hussain** · TalkToAI · Nottingham, UK · [ORCID 0009-0003-3420-7544](https://orcid.org/0009-0003-3420-7544)

15 December 2026 · Technical note 1.0 · CC BY 4.0 · [DOI 10.5281/zenodo.25241986](https://doi.org/10.5281/zenodo.25241986)

[PDF](two-wrapping-keys-and-srtp-1.0.pdf) · [Experiment](https://github.com/ResearchForumOnline/ragleap-core/blob/f4965e44872a5b316d38266af03bc6abf319f6f9/benchmarks/phone/srtp_custody.py) · [Evidence and reproduction](../sources/two-wrapping-keys-and-srtp-1.0.md) · [Test notes](https://github.com/ResearchForumOnline/ragleap-core/blob/f4965e44872a5b316d38266af03bc6abf319f6f9/benchmarks/phone/srtp-custody.md)

## Abstract

Can a two-key storage experiment protect access to traffic secrets while a standard protocol handles the media? A synthetic test joins two existing RagLeap audio paths through an in-memory Secure Real-time Transport Protocol (SRTP) session. Two nested key wraps add 16 bytes to each stored bundle. The chosen SRTP profile adds 16 bytes to each audio packet. All 200 recovered RTP packets matched the original encoded bytes. The measurements apply to this fixture. They establish neither live call privacy nor independent human control of the keys.

## 1. Two decisions about keys

The [ZMath vault](https://github.com/ResearchForumOnline/ZMath/blob/c0282a73df572314a1a4738511a2d8bccef65492/dual-key/README.md) uses a passphrase and a visual sequence to protect stored material. The [CallChat description](https://github.com/ResearchForumOnline/CallChat/blob/451a874c1f0bc48f738ca0121c98d7d4fa79fd27/README.md) concerns a different system for protecting media frames. This study takes one question from that work. Can access to the traffic material require two inputs while the media still uses a standard packet format?

The experiment generates two independent random 256-bit wrapping keys. One protects a bundle and the other protects the wrapped result. The bundle holds a fresh 16-byte session identifier plus 28 bytes for each direction of travel. The test checks the identifier after recovery. The two direction keys allow the media library to distinguish transmissions from opposite ends.

| Layer | Input | Output | When the cost occurs |
| --- | --- | --- | --- |
| Inner AES Key Wrap | 72 bytes | 80 bytes | Once per bundle |
| Outer AES Key Wrap | 80 bytes | 88 bytes | Once per bundle |
| SRTP, AES-128-GCM | 172 bytes | 188 bytes | Once per packet |

[AES Key Wrap](https://www.rfc-editor.org/rfc/rfc3394.html#section-2.2.1) adds one eight-byte block per wrapping step here. The selected [SRTP profile](https://www.rfc-editor.org/rfc/rfc7714.html) includes a 16-byte authentication tag. The audio does not pass through the wrapping layers.

> Two keys can belong to one operator. In this experiment the same process can recover both. The test demonstrates a two-input condition within the fixture. Independent custody would require separate control over release.

<!-- page -->

## 2. What crossed the simulated hop?

The [contributor revision](https://github.com/ResearchForumOnline/ragleap-core/tree/f4965e44872a5b316d38266af03bc6abf319f6f9/benchmarks/phone) leaves the regular RTP endpoint unchanged. For each of the G.711 μ-law and A-law codecs, two RagLeap call objects exchange one second of synthetic tone in each direction. The outbound path supplies a 12-byte RTP header and 160 bytes of encoded audio. The test uses libSRTP to protect each packet, verifies and recovers it at the other end, then passes the recovered bytes to the receiving call.

| Audio path | Packets | RTP bytes | SRTP bytes |
| --- | --- | --- | --- |
| μ-law, both directions | 100 | 17,200 | 18,800 |
| A-law, both directions | 100 | 17,200 | 18,800 |
| Total | 200 | 34,400 | 37,600 |

The extra 3,200 bytes equal 9.30% of the original RTP byte count. That calculation excludes all network headers and session setup. Packet equality was checked after removing SRTP protection and before decoding. The decoded frames contained nonzero samples at 16 kHz. The experiment makes no claim about perceptual audio quality.

### Which cases were refused?

Eight tests passed on Windows with Python 3.12.16, cryptography 51.0.1 and pylibsrtp 1.1.0. Four checked bundle handling, two checked packet protection and two exercised both directions of the audio path. The bundle tests covered missing, reused, incorrect and reversed keys, an altered envelope and a mismatched session identifier.

The packet tests rejected a different session’s key, the opposite direction’s key, plaintext, a changed tag and a repeated packet. A subsequent valid packet was accepted. The fixture feeds only successfully recovered packets into the audio path.

### What would justify a stronger claim?

The same library ran at both ends. There was no signalling, authenticated key exchange, network or provider. A real deployment would need a compatible peer, authenticated session establishment, operational key handling and testing across the actual call path. [DTLS-SRTP](https://www.rfc-editor.org/rfc/rfc5764.html#section-4.2) is one option for peers that support it.

The [earlier custody study](https://github.com/ResearchForumOnline/research/blob/e8a9686c101d73a9c3afda9adf357ed296c6c930/papers/evidence-and-computation-2026/papers/07-device-custody.md) suggests a separate test. Put the two authorities under independent administration and observe which combinations can release traffic material, including through recovery procedures. First determine whether any storage of traffic secrets is justified at all.

**Disclosure.** This independent, AI-assisted study used synthetic inputs only. Codex assisted with programming, execution, analysis and drafting. The experiment is confined to a contributor branch and carries no upstream endorsement.
