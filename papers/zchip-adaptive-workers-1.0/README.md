# Adaptive worker selection in ZChip Auto

*Verified compression and competing work on a four-core PC*

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · 29 December 2026 · Preprint 1.0 · [Zenodo](https://zenodo.org/records/25767296) · [DOI 10.5281/zenodo.25767296](https://doi.org/10.5281/zenodo.25767296) · [CC BY-NC 4.0](REUSE.md)

[Download PDF](output/pdf/ZChip-Auto-Adaptive-Workers.pdf) · [Numerical replication archive](output/ZChip-Auto-replication-v1.0.zip) · [Read as text](Manuscript.md) · [Academia.edu](https://www.academia.edu/185104427/Adaptive_worker_selection_in_ZChip_Auto_Verified_compression_and_competing_work_on_a_four_core_PC) · [Checksums](output/SHA256SUMS.txt)

## What changed on the test PC

In five matched saves the earlier two/four-worker build reduced median time to a verified ZIP from 3.933 s to 3.406 s. Four pairs improved both archive and application time while preserving or raising the independent task count. The median of per-run message p95 rose from 162 to 209 microseconds. On a second input with steady load, application time fell by 13.1% at the paired median and archive time fell by 1.6%. The companion task still lost throughput relative to running without an archive.

The revised reader made a substantial contribution. In the ten mixed pairs that held the adaptive policy fixed, the reader change reduced elapsed time by a paired median of 19.0%. Fixed four with that reader often finished the ZIP sooner. Of four subsequent live saves with a six-worker trial enabled, three tried six and none retained six. No gain specific to six, the spiral geometry or a whole PC has been established.

## Reproduce the numerical analysis

Download the [replication archive](output/ZChip-Auto-replication-v1.0.zip) and extract all files to an empty folder. From that folder run the following with Python 3.10 or later. The reader uses the standard library and runs offline.

~~~text
python -I -B replay.py
~~~

A successful run compares the calculated summaries against derived.json to six decimal places. The script checks block matching, aggregate consistency, output fingerprint agreement where applicable, counts, paired medians and selected frame and live results. The digest list in SHA256SUMS.txt covers the archived files other than the list itself.

This is a numerical replication package. The full observations are retained, including slower trials. Local paths and private identifiers have been removed. The original input binaries and private harnesses are excluded. Timing measurements depend on the host, competing workload, storage and state of the file cache. The [0.3.7 release](https://github.com/ResearchForumOnline/ZChip/tree/v0.3.7/zchip-auto) implements the later adaptive two/four/six path. Its source is separate from the developmental builds measured here. The [ZMath examples](https://github.com/ResearchForumOnline/ZMath-Code/tree/v0.1.16/examples/schedule) illustrate decisions on controlled data.

## Guide to the data

The ten primary groups contain 694 observations. The JSON Lines files are the detailed records. The matching CSV files are convenience extracts. The variant definitions, randomisation seeds, input sizes and content fingerprints are in data/design.json.

| Series | Rows | Purpose |
| --- | ---: | --- |
| screen | 132 | Eleven policies, mixed and application burst |
| queue | 36 | Initial short-file failure |
| geometry | 49 | Seven probe layouts on synthetic bytes |
| pulses | 49 | Seven admission patterns at fixed four |
| adaptivequeue | 48 | Revised short-file rule |
| sixquick | 30 | First comparison of two, four and six workers |
| final | 180 | Reader and scheduling controls on the first input |
| held | 120 | Different input under steady and intermittent load |
| saved | 10 | Matched disk saves with verification |
| allunits | 40 | One, two, four and six on the first input |

Within a series and scenario, block identifies the matched set, case the method, position the run order and order the task sequence. Zero for an unmeasured outcome is a placeholder. For RAM runs ms is encoding plus checking. Saved file times include process and disk work. The earlier rule in the queue runs chooses its normal per-file cap. The design label of four describes the large RAM control. The field fg is total application sequence time in ms. The jobs count is the separate competing process. messages.us are the 48 dispatch delays per observed trial in microseconds. The queue trials have no message or competing process measurements. Peak is in MiB. The scheduling samples and worker histories are in stats. A 0 in the methods worker field enables automatic selection.

## Separate comparisons

- sharing.jsonl contains 64 trials including the reference with no archive process. The paired ratios use the corresponding no-archive record.
- livefirst, livesecond and livetrial record 6, 10 and 12 early attempts. Livestable contains 11 further attempts at the revised sampling interval. Each file contains one extra stock observation. The four livezip saves used actual CPU readings. The InSix counters count assignments under a six-worker limit. An interrupted timing window can count fewer completions. A trial with six active is distinct from promotion after comparison.
- render-light, render-busy and render-switching are CSV logs for 17,248 checked frames. The totals and timing definitions are in render-tables.md. Method names include fixed2, fixed4, surge and curve.
- rgb.json contains 416 fresh sessions and 12,788 streamed or transition round trips. See rgb-tables.md for the complete comparison, including the direct geometry controls.

The arm labels and controller calculations are described in Manuscript.md. Read the [PDF](output/pdf/ZChip-Auto-Adaptive-Workers.pdf) for the figures. The [citation](CITATION.bib) and [licence notice](REUSE.md) accompany the data.
