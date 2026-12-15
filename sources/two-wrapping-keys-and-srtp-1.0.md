# Evidence ledger for the SRTP technical note

[Manuscript](../papers/two-wrapping-keys-and-srtp-1.0.md) · [PDF](../papers/two-wrapping-keys-and-srtp-1.0.pdf) · 15 December 2026

## Sources

| Reference | Use and limits |
| --- | --- |
| [ZMath vault format](https://github.com/ResearchForumOnline/ZMath/blob/c0282a73df572314a1a4738511a2d8bccef65492/dual-key/README.md) and [CallChat README](https://github.com/ResearchForumOnline/CallChat/blob/451a874c1f0bc48f738ca0121c98d7d4fa79fd27/README.md) | Prior work by the author. The vault uses two derived inputs. The CallChat README describes a separate hosted profile. Neither product was run or assessed here. |
| [Two encryption keys, one recovery authority](https://github.com/ResearchForumOnline/research/blob/e8a9686c101d73a9c3afda9adf357ed296c6c930/papers/evidence-and-computation-2026/papers/07-device-custody.md) | Motivation for separating key count from independent decisions. |
| [RagLeap phone package at baseline](https://github.com/ragleap/ragleap-core/tree/a96473a3dd315b954dec6cbcdd3182449f407ff8/packages/ragleap-phone) | Audio and RTP implementation used for both sides. The experiment does not add SRTP to the installed endpoint. |
| [Script](https://github.com/ResearchForumOnline/ragleap-core/blob/f4965e44872a5b316d38266af03bc6abf319f6f9/benchmarks/phone/srtp_custody.py) and [execution notes](https://github.com/ResearchForumOnline/ragleap-core/blob/f4965e44872a5b316d38266af03bc6abf319f6f9/benchmarks/phone/srtp-custody.md) at contributor revision `f4965e44872a5b316d38266af03bc6abf319f6f9` | Eight synthetic tests. No third-party deployment, transcript, audio recording, private credentials or external endpoint. |
| [RFC 3394 §2.2.1](https://www.rfc-editor.org/rfc/rfc3394.html#section-2.2.1) and [cryptography AES key wrapping](https://cryptography.io/en/latest/hazmat/primitives/keywrap/) | The extra 64-bit block per AES-KW layer and the API used by the fixture. The two-layer composition is an experiment. |
| [RFC 7714](https://www.rfc-editor.org/rfc/rfc7714.html) and [pylibsrtp API](https://pylibsrtp.readthedocs.io/en/latest/api.html) | Profile, authentication tag and library interface. |
| [RFC 5764 §4.2](https://www.rfc-editor.org/rfc/rfc5764.html#section-4.2) | Directional SRTP material in a negotiated design. This experiment has no handshake. |

## Reproduction

Use an isolated Python 3.12 environment. Check out the [contributor branch](https://github.com/ResearchForumOnline/ragleap-core/tree/research/phone-srtp-key-custody) at the exact commit above and review its [script](https://github.com/ResearchForumOnline/ragleap-core/blob/f4965e44872a5b316d38266af03bc6abf319f6f9/benchmarks/phone/srtp_custody.py). From the repository root, follow the [installation and test commands](https://github.com/ResearchForumOnline/ragleap-core/blob/f4965e44872a5b316d38266af03bc6abf319f6f9/benchmarks/phone/srtp-custody.md). The run uses fresh random keys, so byte values change and the measured lengths stay constant.

For an additional size check run the following in the same environment from the checkout root. Only lengths are displayed.

```python
import secrets
import sys
sys.path[:0] = ["packages/ragleap-phone/src", "benchmarks/phone"]
import srtp_custody as lab
from cryptography.hazmat.primitives.keywrap import aes_key_unwrap

a, b = secrets.token_bytes(32), secrets.token_bytes(32)
context, outer = lab.new_fixture(a, b)
inner = aes_key_unwrap(b, outer)
bundle = aes_key_unwrap(a, inner)
print(len(bundle), len(inner), len(outer))
print([len(item) for item in lab.recover(context, outer, a, b)])
```

Observed sizes were 72, 80 and 88 bytes, then 28 bytes per direction. In the audio tests two codecs × two directions × 50 packets give 200 comparisons. For every packet, the script checks lengths of 172 and 188 and exact recovery of the original RTP bytes. The packet totals follow by multiplication. No timing or network traffic measurements were made.

The refusal tests are bounded examples. The test process itself holds both wrapping keys and plaintext traffic material. Distinct values cannot demonstrate distinct human or hardware custody. No authentication of remote identity, key exchange, forward secrecy or independent validation is claimed.
