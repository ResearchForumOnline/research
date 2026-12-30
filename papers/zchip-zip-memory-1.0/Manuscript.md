# Memory reuse and scheduling in ZChip Auto

*Verified ZIP creation under competing work on a four-core Windows PC*

[Shafaet Brady Hussain](https://orcid.org/0009-0003-3420-7544) · Independent researcher, Nottingham, United Kingdom · 30 December 2026 · Preprint 1.0

## Abstract

How much memory does an archive program need to produce and verify a ZIP while other tasks run? I studied two changes to ZChip Auto on a four-core Windows computer. The first selects a read-back method from the entry lengths. The second writes stored DEFLATE headers backwards into space reserved inside a working buffer after computing the checksum.

For six newly generated inputs I compared three executables in twelve balanced rounds per input. On the two files chosen in advance to test the writer, median paired peak working set fell by 34.07% and 35.48% relative to the earlier writer. All 24 pairs favoured reuse. All 234 archives in this series passed independent extraction and byte comparison. Time savings were smaller and varied by file.

I also measured a fixed application sequence and the throughput of independent compression tasks. An apparent scheduling advantage at three competitors failed to replicate. In a later comparison, reducing only the archive process priority shortened the application sequence by 16.93% to 20.00% and lengthened the save by 7.47% to 27.70%. A V14 rule for pacing new work improved competing tasks but exceeded the specified limit on archive delay.

These findings support a bounded change in memory use and an optional priority setting. They give no basis for a general claim about computer speed.

**Study materials**

The numerical supplement includes the paired observations, decision rules, analysis scripts and instructions for independent checks. The Value section on page 14 discusses day-to-day use and limitations.

*Keywords    lossless compression  ·  DEFLATE  ·  memory reuse  ·  CRC-32  ·  foreground latency  ·  ZMath Code  ·  ZChip Auto  ·  worker scheduling*

*Independent preprint    /    Version 1.0    /    CC BY-NC 4.0    /    Not peer reviewed*

## Three costs of saving one file

A person saving a large file may also be compiling code, searching a table or waiting for a reply. Which of those waits does the archive program shorten, and which does it extend?

My earlier worker study found encouraging paired results on one computer [1]. It also identified two difficulties. A faster verification reader could be mistaken for a better scheduler, and the sixth worker might consume capacity without returning enough completed work. I therefore kept the reader, writer and scheduling questions separate.

### A practical distinction

I use the term foreground for a fixed sequence of commands whose completion time a user might notice. The sequence runs at normal Windows priority. A second measurement counts independent documents compressed per second. A third measures elapsed time from starting ZChip to its exit after verification. A reduction in any one of these quantities says little about the other two without their values.

**Table 1. Executables and the comparisons they support**

| Label | Windows x64 executable | Purpose |
| --- | --- | --- |
| P | 0.3.7, public release | Reference for the first comparison |
| A | 0.3.8, first candidate | Reader selection and short jobs |
| B | 0.3.8, final build | A plus stored-block buffer reuse |
| E | Development builds | Controlled changes to one decision |

*The online supplement identifies each binary by its hash. A and B share a version label. The writer test distinguishes them explicitly. The first comparison uses P and A throughout.*

### Where the proposed mechanism can act

A ZIP entry that barely compresses still needs a valid compressed stream. Holding the input, a second copy of its stored blocks and two complete verification buffers can consume memory without improving the file. I asked first whether the reader could avoid its two large buffers and then whether the writer could reuse one buffer it already owned.

**Scope of the term ZChip**

ZChip Auto is software. Its workers run on an ordinary CPU. The experiments used no quantum hardware, extra physical cores, voltage changes or system-wide scheduling modifications.

## A bound for reusing a block

The writer can compute exactly how much more space it needs before changing a single byte in memory.

A DEFLATE stored block holds at most 65,535 bytes [4]. In this writer each part starts at a byte boundary. Five bytes cover the final flag and type with padding, the little-endian length, and its 16-bit complement. For n positive input bytes, the required space is

~~~text
m = ⌈n / 65,535⌉              R(n) = n + 5m
~~~

For a full 1 MiB block, m is 17, including a final part of 16 bytes. The writer reserves 85 extra bytes. The ZMath Code function literal_room calculates the reservation for eligible payloads of at least 128 KiB. The host separately checks that the reported capacity is within the permitted range.

*Figure 1. Each new header shifts its own part five bytes further to the right. The drawing shows three unequal parts at a schematic scale. The last part is copied first.* H1, part 1, H2, part 2, H3, part 3. Each H occupies five bytes.

### Why the overlap is safe

Number the parts from zero. Part j begins at byte 65,535j in the original buffer. Its header begins at 65,535j + 5j in the destination and its data begin five bytes later. An overlap-safe copy moves the data before the header is written. Processing parts from the highest j down leaves every unprocessed byte below 65,535j undisturbed. Induction gives the same ordered stream as writing into a second buffer.

Only the last part of the last block receives the final flag. The writer first updates the entry CRC from the unmodified bytes. It reuses only its own scratch storage, after the producing worker has released it. The file on disk is read-only. Ordinary compressed blocks use the original encoder.

*A wrong decision about compressibility can cost space. It cannot authorise the omission of an input byte. The reference encoder, the decoder and the regression tests check these obligations independently.*

## How the archive tests were run

I held the ZIP format and the verification requirement fixed, then measured the effect of changing the implementation.

### Verification reader

Let D be the entry length after decoding and C the encoded length, both in bytes. P allowed the native whole-entry reader for eligible DEFLATE entries with D at least 1 MiB, C positive, each length at most 32 MiB and D + C at most 48 MiB. A and B retain those bounds and stream the read-back whenever the additional condition below is met.

~~~text
D + C > 8 MiB     and     (100C ≤ D   or   100C ≥ 85D)
~~~

The alternative reader decompresses the entry incrementally and checks the length and CRC. Size is already in the entry metadata. Selecting a reader requires no measurement pass over the input. Files outside the eligible range keep their existing fallback.

### Inputs, timing and verification

All tests ran on one four-core Intel Core i5-6400 workstation under Windows 11 Pro, build 26300. The driver used Python 3.12.16 and zlib 1.4. Inputs included seeded byte streams, generated records, mixed regions and public release files. I did not use private documents. One MiB denotes 1,048,576 bytes.

Elapsed process time includes startup, encoding, writing and ZChip’s own read-back. I then opened every completed archive in Python, checked the entry name and length, read through the end of the stream and compared each chunk with the original. This independent check occurred outside the timed interval. Where identical ZIPs were expected, I also compared archive digests.

### What the memory counters mean

The primary memory outcome was the peak working set of the child process as reported by Windows [5]. It describes the largest resident working set recorded for that process. An isolated reader test also counted bytes allocated over a call. An allocation counter can count recycled memory several times and cannot be treated as a measurement of peak working set.

**Unit of comparison**

Pair observations by input and repetition. Compute 100 × (candidate / reference − 1) for each pair, then take the median. A difference between the two marginal medians can give a different answer.

## The memory cost of verification

On all nine inputs, the median paired change in peak working set favoured A. Elapsed time moved in both directions.

Streaming in isolation cut cumulative allocation by 97.47% to 98.84% across six prepared cases, each with sixteen measured pairs. Speed depended on the input. Reader time fell by 40.48% on random blocks but rose by 97.21% on a ledger and 100.87% on an executable. These differences motivated a selective rule.

**Table 2. Complete ZIP saves with A compared with P**

| Input | MiB | Stream | P, MiB | A, MiB | Peak % | Time % |
| --- | --- | --- | --- | --- | --- | --- |
| Repeating runs | 10.0 | Yes | 31.61 | 16.34 | −48.15 | +10.86 |
| Random bytes | 10.0 | Yes | 42.95 | 23.33 | −45.88 | −3.36 |
| 92.2% random | 12.0 | Yes | 55.29 | 25.50 | −53.58 | +4.18 |
| 50.0% random | 12.0 | No | 54.55 | 42.89 | −21.01 | −2.85 |
| 84.5% random | 14.0 | No | 63.98 | 51.30 | −20.36 | −0.48 |
| 0.78% random | 14.0 | No | 37.07 | 31.38 | −15.21 | +10.70 |
| Compiler EXE | 9.8 | No | 45.62 | 34.21 | −25.32 | +23.34 |
| Compiler ZIP | 4.6 | Yes | 34.03 | 24.96 | −26.26 | −2.10 |
| Setup EXE | 9.3 | Yes | 58.78 | 27.96 | −53.04 | +3.85 |

*P and A columns give median peak working sets. Stream indicates a change from full-entry verification in P to streaming in A. Each row includes twelve measured pairs after a warm-up pair. Percentages use paired changes. The random fractions refer to generated input bytes, before encoding.*

### What these nine comparisons can establish

The largest paired reduction was 53.58% on the 12 MiB file with short repeating regions. The compiler executable showed the largest time penalty at 23.34%. It kept the same reader. This distinction matters because A also changed the initial team decision for short jobs with no usable CPU history.

I used these nine inputs in an earlier development comparison. The repeated pairs in Table 2 therefore describe performance on known inputs. The separate writer validation on newly generated files appears on the next page.

**Integrity result**

All 234 saves in this comparison, including warm-ups, passed extraction and byte equality. For each input the recorded ZIP digest and compressed length agreed across methods and repetitions.

## Reusing the writer’s own memory

A comparison on six new files separated the writer change from the earlier change to verification. The two designated low-compressibility inputs met both of the criteria set before this run.

I generated the files from fixed seeds. The first was an already compressed stream of random data. The second contained random bytes and a partial final block. Three files mixed random and repeated bytes at different scales. The sixth contained 22 MiB of zeros.

Each input had one warm-up triplet, then twelve matched triplets in four independently ordered Latin squares. Each executable occupied each position four times. I required at least a 15% reduction in median paired peak working set and a reduction in at least ten of twelve pairs on each designated input.

**Table 3. Peak working set in MiB and median paired changes for B**

| File | A | B | Peak vs A | Lower | Time vs A | Peak vs P |
| --- | --- | --- | --- | --- | --- | --- |
| Packed bytes | 23.96 | 15.69 | −34.07% | 12/12 | −0.23% | −53.47% |
| Random bytes | 23.54 | 15.14 | −35.48% | 12/12 | −4.87% | −80.97% |
| Tiles | 67.63 | 59.83 | −11.60% | 12/12 | −1.99% | −19.97% |
| Bursts | 66.75 | 57.76 | −15.73% | 12/12 | +0.32% | +2.23% |
| Records | 69.21 | 65.66 | −4.13% | 9/12 | −0.77% | −12.25% |
| All zeros | 16.00 | 16.10 | +0.47% | 4/12 | +0.07% | −62.66% |

*Lower counts pairs with a smaller peak in B than in A. The last column compares B with public version P and therefore includes changes to the reader and other code. All 234 archives passed. All three executables produced the same recorded length and digest for each input.*

### Where the mechanism stopped helping

The designated files used the stored-block route throughout the full blocks. Peak memory fell in all 24 pairs. The mixed files contained 19 and 18 stored blocks respectively. The structured records and all-zero input contained none. On the latter two files the proposed mechanism cannot explain a change in time or memory.

The paired elapsed-time change against A ranged from −4.87% to +0.32%. B took 18.17% longer than P on the structured file. The two comparisons answer different questions. A lower peak does not establish a shorter wait.

**Boundary checks**

A further 432 ZIPs covered 48 inputs at three worker settings across three application payloads. Checks included the empty file, adjacent lengths around block boundaries, a byte comparison, the extracted contents and a second check of the source file.

## What else ran during a save

I used a 202,110,699-byte generated record file for each ZIP. Other processes ran the same application sequence and the same competing jobs even in the control without an archive.

The foreground sequence began 80 ms after a common scheduled start. It checked a ZMath source file, indexed 52,000 JSON records and computed a file digest. The order varied between rounds and was shared by all methods within a round. Each command had to produce the expected result. A fourth process queried a table independently.

One, two or three competitors repeatedly compressed 24 different 256 KiB buffers at zlib level 1 during a two-second window. Each output had to equal a precomputed reference. I summed the achieved rates. A separate Windows message queue measured delivery delay from posting to receipt, with a nominal 60 Hz sender.

**Table 4. First series, medians of the absolute measurements**

| Clients | Job | Apps, ms | Docs/s | ZIP, ms | p95, µs |
| --- | --- | --- | --- | --- | --- |
| 1 | No ZIP | 553 | 302.0 | — | 112.2 |
| 1 | P, normal | 573 | 297.2 | 1824 | 105.3 |
| 1 | A, normal | 579 | 297.4 | 1839 | 105.2 |
| 1 | A, quiet | 512 | 321.2 | 2191 | 85.7 |
| 2 | No ZIP | 642 | 547.8 | — | 117.5 |
| 2 | P, normal | 784 | 487.6 | 2371 | 100.0 |
| 2 | A, normal | 769 | 472.3 | 2470 | 99.3 |
| 2 | A, quiet | 610 | 565.2 | 3900 | 106.7 |
| 3 | No ZIP | 625 | 831.9 | — | 103.7 |
| 3 | P, normal | 1085 | 561.0 | 3102 | 112.0 |
| 3 | A, normal | 751 | 702.8 | 2575 | 92.2 |
| 3 | A, quiet | 613 | 880.8 | 3506 | 90.5 |

*Each cell summarises twelve measured rounds. The last column is the median of per-run 95th percentiles for queue delivery, distinct from the time between the intended wake-up and receipt. No user messages were monitored. Lower times and higher document rates are preferable.*

Quiet runs changed only the ZIP process to the Windows below-normal priority class [6]. No competing command, browser, system service, hardware clock or power plan was modified.

## The main comparison missed its target

I designated the two-competitor condition as primary before the first confirmation runs. The three-competitor result was a secondary finding and warranted another test.

### Decision rule recorded before those runs

The upper end of the application interval had to be below zero. The lower end of the throughput interval had to exceed −2%, and the upper end of the ZIP interval had to be below +5%. These margins express my practical tolerance for this study. They are neither hardware limits nor a statement of statistical equivalence.

**Table 5. A relative to P, paired median changes in per cent**

| Clients | Apps | Documents/s | ZIP time | Joint |
| --- | --- | --- | --- | --- |
| 1 | +1.78 [+0.30, +2.87] | −0.10 [−2.98, +2.75] | +2.35 [−1.13, +6.63] | 1/12 |
| 2 | +0.36 [−9.68, +1.56] | −1.93 [−3.91, −0.39] | +2.97 [+0.40, +8.14] | 2/12 |
| 3 | −14.07 [−24.15, −0.04] | +10.53 [−1.86, +26.58] | −9.53 [−17.81, +1.98] | 8/12 |

*Brackets give descriptive block-resampling intervals. Joint counts individual pairs satisfying all three corresponding point criteria. The interval rule uses the complete series and is distinct from this count.*

At two competitors the application change was +0.36%. Neither that interval nor either of the other two met its limit. At three competitors all three intervals narrowly met their respective limits. This result is particularly vulnerable to changes in the competing load.

### Sensitivity to run order

Removing each adjacent pair of rounds in turn gave application estimates from −3.89% to +0.69% at two competitors and −21.05% to −11.55% at three. Within the latter series, the estimate was −39.87% when A ran earlier than P and −6.16% when it ran later. That order dependence is too large to ignore.

A and P used two workers throughout the measured adaptive runs. The input exceeded both versions’ one-shot reader limit and their short-job range. These observations give me no grounds to attribute the three-competitor improvement to a change in worker count, the reader threshold or a six-worker decision.

*The comparison order was shuffled and reversed in adjacent rounds. I resampled the six two-round blocks 4,096 times with seed 6611103. The central 95% ranges describe local repetition on one PC. Repeated runs do not increase the number of machines tested.*

## Who gains when the ZIP waits?

The clearest way to shorten other tasks during a save was to give Windows permission to defer archive work. The saver pays for that choice in elapsed time.

**Table 6. A at below-normal priority relative to A at normal priority (%)**

| Clients | Application time | Documents/s | ZIP time |
| --- | --- | --- | --- |
| 1 | −11.24 [−12.24, −10.68] | +7.51 [+0.82, +12.48] | +18.18 [+13.28, +32.64] |
| 2 | −19.40 [−29.14, −14.17] | +18.02 [+10.56, +37.97] | +52.31 [+8.09, +103.82] |
| 3 | −16.05 [−21.43, −9.33] | +25.11 [+18.80, +28.02] | +32.30 [+30.52, +45.72] |

*Each cell gives the paired median and central 95% resampling interval. The priority class was the only deliberate change between these runs. See Table 4 for the unpaired medians.*

With two competitors, for example, the application sequence ended sooner in eleven of twelve pairs. The archive took longer in ten. Against the separate control with no archive, the median application change was −1.26% [−5.62, +3.60] and the throughput change was −0.02% [−7.04, +10.62]. These intervals include no effect.

### A longer job with no scheduled competitors

A separate experiment used a 404,221,398-byte file and four development builds or settings. Each pass included all four conditions. The adaptive policy could start with two workers, increase to four and run a limited comparison at six. The six-worker decision applied only to the encoder.

**Table 7. Elapsed time on the longer input, eight measured rounds**

| Worker setting | Median, s | Auto vs row, % | Auto faster |
| --- | --- | --- | --- |
| Two | 2.617 | −22.31 | 7 of 8 |
| Four | 1.944 | +3.49 | 1 of 8 |
| Adaptive, six disabled | 2.025 | +0.17 | 4 of 8 |
| Adaptive, six available | 2.022 | — | — |

Seven of the eight adaptive runs tried six and returned to four. The other stayed at two. The fixed four-worker setting had the shortest median. The difference between allowing and disabling the six-worker comparison was small relative to changes of order between runs.

**Decision for the application**

Keep the adaptive policy and offer Quiet ZIPs as a separate Windows action. A person who needs the file immediately and a person in a call have different reasons to wait. The available evidence does not justify forcing either preference.

## From a spiral to a file offset

I treated the spiral as a proposal for where to look in a block. The relevant test was whether those locations made the decision to compress any better.

The reference visits twenty radii with four probes each. The ratio of the inner to outer radius, 52/101, approximates my drawing. For block i, k = i mod 20. Each arm starts at (1, 0, 0, 0). Three rotations and a conditional swap produce squared amplitudes p, q, r and s [8].

~~~text
R = 1 − 49k / 1,919           x = p − q + (r − s) / 2
~~~

Here R is the fractional radius and x the signed projection. R scales x about the midpoint of a 16-bit range. Each worker checks the simulated coordinate against a stored value. ZMath Code [7] then bounds the probe within its quarter of the block. The simulation uses ordinary CPU time.

*Figure 2. The square and two circles define the reference geometry. The labels give the first four visits for one arm. The bars show the sequence of radial indices.* The traversal begins 0, 19, 1, 18 and ends 8, 11, 9, 10.

### Changing the order of inspection

For the paired route, even steps 2j use radius index j and odd steps 2j + 1 use 19 − j, for j from 0 through 9. The arms rotate by three places per pair, with a further half-turn on odd steps. The pinwheel route instead advances seven positions modulo twenty.

**Table 8. Five changes to the reference, six inputs with four pairs each**

| Variant | Faster inputs | Lowest time % | Highest time % |
| --- | --- | --- | --- |
| Stored coordinates | 2 of 6 | −1.65 | +4.11 |
| Pinwheel | 1 of 6 | −1.04 | +4.16 |
| Paired radii | 1 of 6 | −0.81 | +4.30 |
| History-dependent arms | 1 of 6 | −1.04 | +6.05 |
| Expanded policy | 1 of 6 | −1.46 | +4.08 |

*Ranges span the six paired medians. Expanded policy adds the experimental decision functions. The archive digest stayed constant within each input. No variant improved a majority of the inputs.*

## How much of the past to retain

The Moving Funnel [2] suggested a different use of the same mathematics. I asked whether a small amount of past information could guide the next decision without retaining any previous document.

For each completed block, I quantised the ratio of compressed to original bytes to the nearest integer from 0 to 31. The state and the latest observation use V14 codewords. If a is the decoded state and b is the observation, the update is

~~~text
a′ = a + sign(b − a) × ⌈|b − a| / 4⌉
~~~

The first observation initialises the state. At least two completed observations are required. Both decoded values must lie between 3 and 11 inclusive and differ by at most two. Within that band the program may change compression effort. Otherwise it uses level 6. Each new file resets the history.

**Table 9. A generated ledger, four paired rounds relative to level 6**

| Effort rule | Elapsed time, % | ZIP bytes, % |
| --- | --- | --- |
| Conditional level 4 | −7.95 | +10.33 |
| Always level 4 | −10.77 | +15.32 |
| Conditional level 5 | −2.88 | +1.78 |
| Always level 5 | −2.99 | +2.60 |

Conditional level 4 reduced elapsed time by 7.95% but made the file 10.33% larger. Its advantage was a smaller space penalty than using level 4 throughout. I kept the existing compression level for this release.

### Pacing new work while other processes are busy

An alternative used V14 readings of available CPU capacity to limit the queue to one newly admitted block at a time. The worker pool remained intact. I compared two early budgets and two patterns of intermittent limits based on the spiral.

**Table 10. Queue changes relative to the development reference, two clients (%)**

| Admission rule | Apps | Documents/s | ZIP time |
| --- | --- | --- | --- |
| First 24 blocks | +0.19 | +0.38 | +1.50 |
| First 48 blocks | −9.95 | +0.88 | +4.71 |
| Ring positions 0–3 | −1.43 | +0.41 | +1.97 |
| Pressure-dependent rings | −1.51 | −0.03 | +5.68 |

*Ten paired rounds per setting. Conditions also required current and smoothed capacity readings at most 21 and 22 on the 0–31 scale. The 48-block interval for ZIP time reached +7.00%, beyond the +5% limit. This result prompted the separate tests on the next page.*

## Testing one budget on a new file

Could a small restriction early in the job preserve responsiveness without moving too much delay to the end? I set the selection rule and generated the validation file before timing any of the five budgets.

This variant requires at least 128 blocks, a two-worker team, measured pressure and an index inside the first quarter of the file. It stops limiting new work at the selected block count even if the quarter has yet to end. No worker sleeps to create this effect.

**Table 11a. Selection on the original record file, ten pairs per budget (%)**

| Stop at block | Apps | Documents/s | ZIP time |
| --- | --- | --- | --- |
| 32 | −7.10 | +2.50 | +1.72 |
| 36 | −7.75 | +2.62 | +1.89 |
| 40 | −8.31 | +2.88 | +1.67 |
| 44 | −8.96 | +3.03 | +1.68 |
| 48 | −9.33 | +3.52 | +2.65 |

I required shorter application time, no loss in the median document rate and median archive overhead below 5%. All five qualified. The lowest application estimate selected 48. The percentages here describe selection on the tuning workload.

### Validation on 168 MiB of independently generated events

**Table 11b. Budget 48 against the two controls, twelve pairs per load (%)**

| Jobs | Control | Apps | Documents/s | ZIP time |
| --- | --- | --- | --- | --- |
| 2 | Standard | −7.93 [−8.10, −7.35] | +2.73 [+1.54, +2.79] | +3.04 [+2.29, +3.63] |
| 2 | Zero budget | −7.54 [−7.89, −6.62] | +2.88 [+1.81, +2.96] | +3.50 [+3.20, +5.40] |
| 3 | Standard | −5.55 [−6.38, −5.06] | +2.31 [+1.28, +2.57] | +5.21 [+4.82, +5.38] |
| 3 | Zero budget | −5.50 [−6.67, −4.63] | +1.91 [+1.69, +2.42] | +4.43 [+3.51, +6.93] |

*Standard is the unmodified development reference. Zero budget has the experimental code but never limits admission. Both controls were specified in advance. Jobs counts competing processes.*

The two-competitor test required all three intervals to pass against both controls. The ZIP interval reached +5.40% against zero budget. With three competitors, both ZIP intervals crossed +5%. Application time was still 10.47% and 18.24% longer than without a ZIP at the two respective loads. I retained the policy as an experiment.

*All 104 validation archives passed. At two competitors, 41 of the 48 timed ZIPs covered less than 95% of the fixed two-second window. All covered at least 95% of the application sequence. The estimates measure work completed over the fixed window, including any time after the ZIP finished.*

## Repeating the comparison under two labels

The first result at three competitors was encouraging enough to retest. I ran the same executable twice in every round under the labels A and A′. Differences between these two labels must come from the experiment or the machine.

The additional comparisons were specified locally after the first results. I required both A and A′ to pass all three interval tests against P. For the control comparison A′ against A, all three intervals had to include zero. Each load had twelve paired rounds and one warm-up.

**Table 12. Later series, paired change with 95% resampling interval (%)**

| Jobs | Contrast | Apps | Documents/s | ZIP time |
| --- | --- | --- | --- | --- |
| 2 | A / P | +0.52 [−1.48, +19.33] | −0.44 [−13.52, +2.00] | +1.25 [−2.67, +14.45] |
| 2 | A′ / P | −0.68 [−2.89, −0.39] | +0.24 [−0.80, +2.18] | −1.02 [−2.32, −0.75] |
| 2 | A′ / A | −3.68 [−16.57, −1.66] | +1.08 [+0.34, +9.95] | −0.94 [−13.11, +1.35] |
| 2 | Quiet / A | −19.58 [−31.02, −17.17] | +10.31 [+8.22, +24.75] | +7.47 [+3.77, +9.70] |
| 2 | Quiet / A′ | −16.93 [−17.72, −16.59] | +8.19 [+8.02, +8.38] | +9.52 [+8.98, +10.54] |
| 3 | A / P | −0.92 [−3.18, +1.45] | +0.30 [−0.19, +1.07] | −0.69 [−0.93, −0.18] |
| 3 | A′ / P | −0.29 [−1.58, +0.03] | +0.26 [−0.39, +0.75] | +0.37 [−0.49, +0.37] |
| 3 | A′ / A | +0.59 [−0.79, +1.70] | −0.22 [−0.39, −0.07] | +0.35 [+0.04, +1.19] |
| 3 | Quiet / A | −18.55 [−20.19, −17.30] | +20.31 [+20.06, +20.96] | +26.70 [+26.20, +27.45] |
| 3 | Quiet / A′ | −20.00 [−21.64, −18.71] | +20.61 [+20.17, +21.30] | +27.70 [+26.34, +28.73] |

*Jobs denotes the number of independent compression processes. A′ launches exactly the same program from the same file as A. Quiet uses A at below-normal priority. Each comparison uses the second label as its denominator.*

### The apparent gain did not replicate

At three competitors the application estimate for A against P was −0.92%, compared with −14.07% earlier. At two, only A′ passed the joint rule. A′ ran 3.68% faster than A on the application sequence even though the same code ran from the same path. Both loads failed the control test.

The priority result was more stable. At both loads and against both normal-priority labels, application intervals stayed below zero and document-rate intervals stayed above the −2% threshold. Archive time increased.

*All 104 ZIPs in this series passed. At two competitors, 33 of the 48 measured saves overlapped less than 95% of the two-second window. All covered at least 95% of the application sequence. No observations were discarded.*

## Value

The most useful result is a reduction in the memory required to finish a verified save. A second, distinct benefit is the option to let an urgent task finish sooner while accepting a later archive.

### For someone using a four-core PC

On the packed file, the median resident peak fell from 23.96 to 15.69 MiB when I changed only the writer. On the other designated file it fell from 23.54 to 15.14 MiB. Neither change required a new file format, a different extractor or a weaker integrity check. The saving belongs to the archiving process. I did not measure battery life or a reduction in paging.

If another task has a tighter deadline, the portable Windows kit supplies Quiet ZIPs. In the later experiment, the normal-priority application sequence finished 16.93% to 20.00% sooner relative to the two normal-priority archive runs. The ZIP took 7.47% to 27.70% longer. The regular action remains available for a person waiting on the archive itself.

### For a developer testing a scheduling claim

A repeated label is an inexpensive control. With two competitors the second label of the identical executable appeared to improve application time by 3.68%. A comparison confined to that label would have passed the decision rule. I would include this control at the outset of a future experiment.

The 48-block rule offers a separate lead. Its application and throughput results moved in the intended directions on unseen input, but its archive overhead ruled it out under the stated criterion. A useful follow-up would hold the first seconds of demand fixed and vary file length independently of the number of outstanding blocks.

### What this study leaves open

This was one active machine with one processor, build of Windows, memory configuration and file system. I did not blind process identity or control cache warmth, temperature or the operating system’s scheduling history. Adjacent rounds can be correlated beyond the resampled pairs. The application sequence is a proxy for responsiveness. I did not time a person editing a document or playing a game.

**Conclusion**

The writer reduced the memory used for two difficult-to-compress inputs. Optional lower priority redistributed waiting time. I found no repeatable evidence that running ZChip makes an otherwise unmodified computer faster than doing the same work without an archive.

## References and availability

References [1] to [3] describe my earlier experiments. They informed the questions and the sensitivity analysis. All performance results in this paper come from the measurements reported here.

1. S. B. Hussain (2026). Adaptive worker selection in ZChip Auto. Verified compression and competing work on a four-core PC. Zenodo, preprint 1.0. [10.5281/zenodo.25767296](https://doi.org/10.5281/zenodo.25767296)

2. S. B. Hussain (2026). The Moving Funnel. V14, reversible prediction and the cost of starting a program. Working paper, 21 December. [Academia.edu 184540008](https://www.academia.edu/184540008/The_Moving_Funnel_V14_reversible_prediction_and_the_cost_of_starting_a_program)

3. S. B. Hussain (2026). Four-arm readout on a five-degree rotation grid. Preprint 1.0, 29 December. [Academia.edu 185092754](https://www.academia.edu/185092754/Four_arm_readout_on_a_five_degree_rotation_grid)

4. P. Deutsch (1996). DEFLATE compressed data format specification version 1.3. RFC 1951, sections 3.2.3 and 3.2.4. [RFC 1951](https://www.rfc-editor.org/rfc/rfc1951)

5. Microsoft. Process memory counters, extended structure. Win32 API reference, PeakWorkingSetSize. Accessed 30 December 2026. [Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters_ex)

6. Microsoft. Scheduling priorities. Win32 processes and threads. Accessed 30 December 2026. [Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/procthread/scheduling-priorities)

7. S. B. Hussain (2026). ZMath Code. From six symbols to five file-processing tasks. Working paper. [Academia.edu 184475357](https://www.academia.edu/184475357/ZMath_Code_From_six_symbols_to_five_file_processing_tasks)

8. S. B. Hussain (2026). ZChip Auto 0.3.8. Windows archive controller, writer and tests. Source snapshot 8987de277. [GitHub source](https://github.com/ResearchForumOnline/ZChip/tree/8987de277/zchip-auto/internal/archive)

### Data, software and permissions

[Replication package and paper on GitHub](https://github.com/ResearchForumOnline/research/tree/main/papers/zchip-zip-memory-1.0) · [Licence for the paper and original data](https://creativecommons.org/licenses/by-nc/4.0/)

### Author statement

I develop ZChip Auto and ZMath Code and have an interest in their adoption. This is an independent preprint. OpenAI Codex assisted with implementation, test execution, analysis, writing and typesetting. The human author is responsible for the research claims and decisions to distribute the work.

The paper and original study data are licensed under Creative Commons Attribution–NonCommercial 4.0 International. Software and third-party works retain their separate licences.
