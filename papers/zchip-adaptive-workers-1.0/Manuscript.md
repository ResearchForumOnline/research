# Adaptive worker selection in ZChip Auto

Verified compression and competing work on a four-core PC

Shafaet Brady Hussain · Independent researcher · Nottingham, United Kingdom  
ORCID 0009-0003-3420-7544 · 29 December 2026 · Preprint 1.0 · CC BY-NC 4.0

[doi.org/10.5281/zenodo.25767296](https://doi.org/10.5281/zenodo.25767296)

### Abstract

Which worker count should an archive program choose when the person using the computer has other work to do? I studied this question in ZChip Auto on a four-core Windows PC. I separately timed production of a verified ZIP, a sequence of independent applications and a competing compression task. I then tested whether a sixth software worker earned its cost during a live job.

In five paired saves of a 170.66 MB file, median completion time fell from 3.933 to 3.406 seconds. Median application time fell from 1.524 to 1.309 seconds. Both times improved without a reduction in competing work in four pairs. Yet the median of the within-run 95th percentiles for Windows message delay rose from 162 to 209 microseconds. On a different input under steady load, the paired median saving was 13.1% for the applications and only 1.6% for the archive.

The explanation depends on how the work is divided. In ten mixed-load comparisons, faster verification offset the cost of encoding in seven. Under light load it did so in four. On this machine, adding two workers beyond four reversed the ordering between repeated tests. A live four-six-four comparison did not justify retaining six. These results support measuring the cost imposed on neighbouring work. They establish neither universal acceleration nor a quantum advantage.

Figure 1. Each segment joins two runs on the same input. Pair 4 slowed under Auto. The plotted comparison uses the earlier two/four-worker build. The later six-worker experiment is reported separately on page 8.

### Keywords

ZChip Auto, V14 Binary, ZMath Code, adaptive parallelism, DEFLATE, resource contention, queue admission, latency, software simulation.

## What a faster archive is worth

If I shorten a ZIP operation by occupying every core, have I saved the user any time? The answer depends on what happened to the other work.

I began with a practical constraint. The machine making the archive was also the machine on which other programs had to run. A stopwatch attached to the archive alone cannot tell me whether the computer became more useful. I therefore treated progress in the neighbouring process as an outcome in its own right.

### The value of the change

The median time to save a verified archive fell by 527 ms. The application sequence finished 215 ms sooner by the same comparison. These activities overlapped, so adding the two savings would count some of the same time twice. For the owner of a busy desktop, the useful result is the joint outcome within a pair.

| Outcome | Previous | Auto | Reading |
| --- | --- | --- | --- |
| ZIP to disk | 3.933 s | 3.406 s | Less waiting for a checked file |
| Nine application tasks | 1.524 s | 1.309 s | Earlier completion of other work |
| Independent jobs | 21 | 24 | More completed in 730 ms |
| Message p95 | 162 µs | 209 µs | A worse latency tail |

Table 1. Raw medians of the five matched pairs in Figure 1. The final column gives a workload-specific interpretation. Message dispatch and task completion measure different effects.

### What still costs time

In a separate control with no ZIP process, the mixed workload completed 36.5 independent jobs at the median. With Auto it completed 31.5, and with the earlier rule it completed 26. The respective medians of the paired fractions retained were 87.2% and 74.2%. That difference of 13.0 percentage points is a reduction in interference. It still leaves a measurable cost relative to doing no archive work.

### A decision a user can make

When the file is the only priority, four workers are a useful starting point on this host. When a second job is sensitive to delay, two often leave more capacity. Automatic selection has a role when the workload changes before the archive is complete. A fixed choice remains valuable because a short job may finish before a controller has time to learn anything.

For a software designer the immediate opportunity is to shorten the compulsory check of the saved bytes. That work occurs after encoding. Its cost can be reduced without first persuading the operating system to give the application more cores.

Scope. The application sequence is an instrumented proxy for desktop work. No human response ratings, energy readings, financial returns or service-level guarantees were collected.

## From the four arms to a block decision

I used two features of my original drawing as design constraints. The ratio of the measured inner and outer radii was approximately 260/505, and the inscribed square supplied four quarter turns. I selected 20 radial positions and four samples per block. The picture does not determine a unique equation. These choices give a reproducible construction whose usefulness can be tested against simpler locations.

Figure 2. The drawing at left illustrates the radial set and winding. At right, marks show the projected location in each quarter, enlarged for legibility. The spiral sketch is schematic. The circuit below defines the numerical addresses.

### Address generation in ZMath Code

For block number b, let k = b mod 20 and let j run from 0 to 3. Set a = (19 - k + 8j) mod 32 and d = [k + 8(j + 1)] mod 32. Encode the two indices in V14, then decode them as integers. The four-amplitude simulation begins in |00>. It applies Y rotations of (2a - 31)π/32 and (2d - 31)π/32 to qubits 0 and 1, a controlled X from 0 to 1, then a Y rotation of π/4 to qubit 0.

    r(k) = 1 - 49k/(101 × 19)        u = (3 E[Z0] + E[Z0 Z1])/4

    m = round(32768 + 32767 r(k) u)        0 <= m <= 65535

Each quarter supplies a 4,096-byte probe. For a quarter of length Q, the offset within it is the nearest integer to (Q - 4096)m/65535. Every runtime projection must agree with a precomputed ZMath reference. The method uses a classical two-qubit simulation. It requires neither a physical quantum processor nor a measurement service.

### A testable consequence

Byte counts, runs and repeated four-byte patterns determine whether to try literal DEFLATE blocks [1]. A wider check for repeated patterns guards that decision. Misclassification can waste time or space, so I measured both. Because the samples address actual bytes, alternative geometries can change the decision without changing the recovered source.

## How much work should enter the queue?

A worker is a software execution unit with its own compressor, match table and simulated state. Six such units on a four-core CPU still share four cores.

### Capacity and admission

I used successive Windows system, idle and process-time counters [2, 3]. For positive total CPU time S, idle time I and this process’s time P in one interval, the outside demand is O = max(0, S - I - min(P, S)). On the four-core host I express O/S in parts per thousand as p. The integer implementation rounds conservatively. It also maintains a trend using one part of the previous estimate and two parts of the new one.

    q = floor(((1000 - p) × 31 + 500)/1000)        W = V14(q)

V14 Binary maps the 32 labels to selected 14-bit words [4]. The controller validates the word before using the decoded ordinal. The balanced policy can rise to four at an instantaneous capacity label of at least 27 and a trend of at least 26, with a calm sample, at least five pending blocks and adequate memory. It falls to two at labels of 23 or less or a trend of 22 or less. A drop starts a 155 ms recovery interval.

The worker limit n and the permitted queue depth are separate decisions. The phase signal contains 20 validated V14 words. For decoded strength h, the admission rule is

    D(n,h) = n + floor((2nh + 15)/31)        n <= D <= 3n

Thus a high signal allows additional outstanding blocks. It does not change voltage, frequency or process priority. Workers finish blocks already in flight. A single writer commits them in input order. CRC and length checks apply to the entire resulting stream. For the saved-file tests the writer flushes and synchronises the staged ZIP before reading it back and committing a new name.

### The short-file failure changed the rule

The first controller needed time to discover spare capacity. In nine matched short queues the median was 772.5 ms compared with 612.8 ms for the previous rule. The typical file was nearly complete and the opportunity to promote had already passed. I therefore made files of at most 32 blocks and 32 MiB eligible for one decision at entry. Four can be chosen from 6,000,000 bytes, subject to memory and measured pressure.

In twelve fresh pairs the revised queue took 559.3 versus 593.3 ms. Its paired median saving was 2.4%, with an interval from -21.6% to +10.7%. The data allow both a slowdown and a gain. A direct comparison of the failed and revised runs would confound the rule change with changes in machine load.

The control policy was expressed in ZMath Code and compiled into a Go host. Go handled Windows integration, buffers and concurrency. Native C libraries accelerated verification. The results concern this combined implementation.

## Matched work and independent checks

The host was an Intel Core i5-6400 with four cores and four logical processors running 64-bit Windows. I used normal scheduling, warm file caches and the same USB-connected SSD for the saved trials. Other desktop activity was not stopped. The order of the methods was seeded and rotated within blocks. I kept slow observations. I did not control temperature, clock speed or unrelated activity.

### Two input sets and a sensitivity test

The main input was 170,658,970 bytes assembled from five permutations of two application binaries and a ZIP. Every block was encoded again. The second input combined different tool binaries, each once, totalling 101,358,056 bytes. It tested transfer to different bytes on the same computer. The geometry test used 72 one-MiB blocks with skewed, uniform and locally structured regions generated with seed 473267.

The principal RAM comparison held the encoder, 1 MiB blocks, level 6, geometry and verification target constant. The earlier rule used four workers at this size and the earlier reader. A separate four-worker arm used the updated reader. An additional Auto arm retained the earlier reader. The previous executable and the revised executable were used directly in the saved-file comparisons.

### What the clock includes

| Measurement | Boundary or unit |
| --- | --- |
| RAM archive | Controller setup through the full stream and CRC check |
| Saved archive | Process start through flush, verification, rename and exit |
| Other applications | Elapsed time for the same ordered sequence of subprocesses |
| Independent jobs | Verified 320 KiB compression and restoration cycles in a fixed window |
| Message p95 | 46th smallest of 48 post-to-receipt delays per trial |

The application sequence used the Go formatter, a Python ZIP check of a VSIX extension and a CSV aggregation. I checked the outputs against reference digests. The three-file queue used two repetitions and the larger jobs used three. A message-only Windows window received private timestamped posts. It did not measure the delay from a physical mouse click to a displayed frame.

In the mixed condition the independent task ran from 0.19 to 0.92 seconds after launch. The steady condition allowed 1.50 seconds. Two intermittent intervals ran from 0.14 to 0.58 and 0.91 to 1.47 seconds. The burst condition ran the application sequence alone alongside the archive. Light load retained the message observer.

### Counting evidence

I report 694 ZIP observations across ten series. I count the 64 sharing controls and the live six-worker extension separately. Python independently restored 154 archives in the final saved and queue series. Corresponding outputs matched byte for byte.

## How often did both jobs finish sooner?

I calculated each change against the previous rule in the same block, then took the median. Positive changes mean less time elapsed or more work completed.

    Time gain = 100 (1 - Auto / previous)     Job gain = 100 (Auto / previous - 1)

| Series | n | ZIP % | Interval | Apps % | Interval | Jobs % | Interval |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Saved | 5 | +16.3 | — | +12.7 | — | +24.0 | — |
| Queue | 12 | +2.4 | -21.6 to +10.7 | +0.9 | -3.4 to +8.0 | — | — |
| Mixed | 10 | +6.4 | -4.7 to +25.8 | +19.8 | -1.6 to +27.6 | +27.5 | -5.3 to +45.0 |
| Burst | 10 | +10.3 | -12.4 to +21.8 | +19.5 | +0.0 to +32.7 | — | — |
| Light | 10 | -10.7 | -28.6 to +16.6 | — | — | — | — |
| Steady | 12 | +1.6 | -2.1 to +7.3 | +13.1 | +7.1 to +19.0 | +23.6 | +12.1 to +42.9 |
| Pulses | 12 | +1.3 | -23.2 to +11.2 | +6.8 | -8.8 to +18.8 | +10.8 | -17.5 to +43.8 |

Table 2. Median change per pair. The last two rows used the second input. The dashes indicate an absent measure or too few pairs for a finite interval. Queue time covers three small archives.

For nominal 95% binomial intervals I used ordered changes 2 to 9 at n = 10 and 3 to 10 at n = 12. Even the full range covers only 93.75% at n = 5 under independent continuous sampling. The intervals are descriptive. Runs may share drift, and I made no adjustment for multiple comparisons.

### The break-even point for verification

For pair i, I decomposed the RAM time difference into savings on verification V and additional time spent encoding E.

    D(i) = [V(previous) - V(Auto)] - [E(Auto) - E(previous)]

| Series | Reader saving, ms | Extra encoding, ms | Net D, ms | D > 0 |
| --- | --- | --- | --- | --- |
| Mixed | +537.5 | +311.3 | +192.6 | 7/10 |
| Burst | +583.0 | +288.6 | +315.4 | 6/10 |
| Light | +557.1 | +722.9 | -261.4 | 4/10 |
| Steady | +340.5 | +306.9 | +33.4 | 8/12 |
| Pulses | +405.4 | +344.8 | +23.9 | 8/12 |

Table 3. Each column is a separate median. Compute D within the pair before aggregating it. The two component medians need not subtract to the stated net value.

A quicker reader can pay for a more considerate encoding schedule. Under light load, that bargain failed in six of ten pairs. In the steady second-input series it succeeded in eight pairs, but the typical margin was just 33 ms. The better-supported benefit in that series was the time saved by the other applications.

## One, two, four or six workers?

The shortest archive time and the shortest wait for other work occurred at different worker counts.

Figure 3. Mixed load in the second fixed-count series. Rows give the number of workers. Bars start at zero. Shorter bars are better for elapsed time. A longer bar is better for completed jobs.

| Series | Workers | Light ZIP, ms | Mixed ZIP, ms | Apps, ms | Jobs | Peak MiB |
| --- | --- | --- | --- | --- | --- | --- |
| I | 2 | 2,714.3 | 2,844.6 | 1,210.4 | 27.0 | 195.7 |
| I | 4 | 1,838.1 | 2,387.1 | 1,375.8 | 23.0 | 210.0 |
| I | 6 | 1,854.5 | 2,426.7 | 1,407.1 | 22.0 | 226.2 |
| II | 1 | 4,131.1 | 4,324.4 | 1,091.5 | 32.0 | 184.7 |
| II | 2 | 2,550.5 | 2,862.2 | 1,193.0 | 29.0 | 195.8 |
| II | 4 | 1,887.1 | 2,549.7 | 1,476.2 | 20.0 | 210.0 |
| II | 6 | 1,919.9 | 2,452.0 | 1,444.0 | 21.0 | 226.3 |

Table 4. Five runs per cell. The final four numeric columns describe mixed load. Peak working set includes the in-memory output. All 70 runs returned the same 99,017,148-byte archive.

### A result that changed direction

In series I, the median mixed archive time was 39.6 ms shorter at four than at six. In series II, six finished about 98 ms sooner. Six won two of the first five matched comparisons and four of the next five. Its peak memory cost rose by roughly 16 MiB. The six workers had overlapping assignments, but the machine still had four logical processors.

With light load, four gave the shortest median time in both series. Under mixed load in series II, moving from one to two cut ZIP time by 1.46 seconds and cost the applications about 0.10 seconds. Going from two to six saved another 0.41 seconds but cost the applications another 0.25 seconds. The competing task completed 21 jobs at six and 29 at two.

### What this comparison identifies

I held the geometry, V14 signal, DEFLATE level and reader constant. Any relationship between the number six and the mathematics would require varying those factors independently. The change in ranking motivated an admission test on real work before retaining six.

## What happened when six was permitted?

I tested an extension to the two/four policy. A large single input begins conservatively. Six becomes a candidate only for at least 128 blocks with 96 or more still to process, at least 1,536 MiB of available memory and sustained spare CPU capacity. Sampling uses system and process CPU times [2, 3].

### A local comparison on useful work

On the four-core host the trial required two qualifying 110 ms observations with at most 20% outside utilisation. The path for six or more physical cores used three 55 ms observations in controlled tests. I drained the current queue, timed 24 full blocks with four workers, 24 with six and 24 with four again. Every block contributed to the final ZIP.

A window must take at least 40 ms. For comparison, compressed lengths may differ by at most 6% of the smaller length plus 64 KiB, and literal counts by at most one. For each reference r, let T be throughput, C process CPU time and G the longest gap between completions.

    T(6) >= 1.10 T(r)      C(6) <= 1.08 C(r)      G(6) <= 1.25 G(r) + 3 ms

Six must pass against both neighbours. A change in pressure can interrupt the test. Consecutive blocks are different bytes. The length and literal checks can reject obvious mismatches but cannot make the three windows exchangeable.

### Four independently restored saved archives

| Run | Observed limits | At six | Outcome |
| --- | --- | --- | --- |
| 1 | 2 → 4 → 6 → 2 → 4 | 12 | Pressure rose during the trial |
| 2 | 2 → 4 → 6 → 4 → 2 → 4 | 24 | Four retained after comparison |
| 3 | 2 → 4 → 2 → 4 → 2 | 0 | No eligible trial |
| 4 | 2 → 4 → 6 → 4 → 2 → 4 → 2 | 24 | Reduced after load changed |

Table 5. The third column counts blocks started while the limit was six. The limit is distinct from the number of cores active at one instant. Each run used real CPU readings and wrote a verified archive.

In run 2 the four, six and four windows lasted 132.2, 155.9 and 150.0 ms. Six was slower than either reference. Output size also differed in the first window. The machine showed that it could exercise the candidate and reject it. No saved run justified keeping it.

### The distinction between a trial and a benefit

In eleven further RAM runs, six trials reached the candidate, three completed the comparison and none retained six workers. Earlier 55 ms trials informed the 110 ms choice. Only injected measurements demonstrated the positive acceptance branch. These calibration runs cannot establish a benefit for the new default over the earlier two/four controller.

## Does the spiral earn its place?

A sampling policy can change the cost of deciding how to encode a block. It can also change the number of blocks sent through the slower match search. I looked for both effects on the same 72 MiB synthetic input, using seven repetitions per geometry.

| Probe positions | ZIP, ms | Literal blocks | Simulated blocks | Output bytes |
| --- | --- | --- | --- | --- |
| Centred | 70.5 | 25 | 0 | 75,493,004 |
| Orbit | 71.9 | 25 | 72 | 75,493,004 |
| Mirror | 70.7 | 29 | 72 | 75,492,984 |
| Twist | 71.9 | 26 | 72 | 75,492,999 |
| Paired | 71.4 | 26 | 72 | 75,492,999 |
| Pinwheel | 72.7 | 28 | 72 | 75,492,989 |
| Orbit lookup | 72.4 | 25 | 0 | 75,493,004 |

Table 6. The orbit and its lookup perform the same positioning calculation by different routes. Simulated blocks count calls on a block basis. The centred and lookup paths require no live circuit simulation.

The choice of position changed the literal decision for some blocks. The smallest archive was only 20 bytes shorter than the largest. The centred control recorded the lowest median time. The drawing led to a working, testable rule, but the observations do not establish an advantage for the spiral over simpler probes.

### Does a sustained increase in admission help?

| Signal | ZIP, ms | Apps, ms | Jobs | Message p95, µs | Cycles, bn |
| --- | --- | --- | --- | --- | --- |
| Normal | 2,522.0 | 1,487.4 | 21.0 | 113.0 | 12.7 |
| Constant high | 2,709.6 | 1,614.2 | 19.0 | 122.0 | 12.8 |
| Constant low | 2,737.4 | 1,671.7 | 21.0 | 97.0 | 12.7 |
| Short pulses | 2,576.7 | 1,490.5 | 22.0 | 122.0 | 12.7 |
| Coil | 2,440.1 | 1,405.3 | 21.0 | 208.0 | 12.6 |
| Ramp | 2,449.7 | 1,428.8 | 23.0 | 131.0 | 12.7 |
| Square | 2,500.2 | 1,444.8 | 23.0 | 122.0 | 12.7 |

Table 7. Seven matched blocks at fixed four workers per signal. The term surge refers to changing the number of outstanding blocks. All signals run with the same processor settings.

Holding the queue high was slower than the normal setting. The coil reduced the median time for both the ZIP and the applications, yet its message-delay statistic rose from 113 to 208 µs. The ramp and square profiles completed more competing jobs at the median. Each comparison is exploratory. The table gives no compelling case for continuous maximum admission.

A deeper queue can hide a delay in one stage, but the consumer must still process every queued block. Once the consumer is busy, additional outstanding work may simply increase the time that a block waits.

## Where did the time go?

The earlier rule and the new controller differed in two important ways. They allocated work differently and used different readers to verify it. I therefore repeated the mixed test with each component held fixed in turn.

| Policy | Encode | Check | Total | Apps | Jobs | Cycles, bn |
| --- | --- | --- | --- | --- | --- | --- |
| Four, earlier reader | 1,690.0 | 1,470.5 | 3,142.2 | 1,533.4 | 20.0 | 14.1 |
| Four, revised reader | 1,910.9 | 960.4 | 2,880.2 | 1,700.3 | 18.5 | 12.8 |
| Two, revised reader | 2,222.9 | 875.3 | 3,152.4 | 1,282.2 | 23.5 | 12.5 |
| Auto, earlier reader | 2,344.5 | 1,536.9 | 3,970.0 | 1,409.3 | 22.5 | 14.3 |
| Auto, revised reader | 2,150.3 | 945.0 | 3,101.5 | 1,318.8 | 24.0 | 12.7 |
| Auto, centred + normal | 2,151.8 | 956.5 | 3,108.3 | 1,394.0 | 25.0 | 12.6 |

Table 8. Time in ms. Medians of ten observations per row. Component medians are taken independently. The last control changes both geometry and queue signal.

Holding the Auto policy fixed, the revised reader cut overall elapsed time in all ten paired comparisons. The median reduction was 19.0% with a nominal interval of 12.4% to 35.5%. With the revised reader in both arms, Auto took 7.9% longer than fixed four in the mixed comparison. The applications finished 23.3% sooner, and competing completions rose by 34.3%.

For every large RAM scenario the revised fixed-four implementation had a shorter paired archive time than Auto. The penalty for choosing Auto ranged from 7.9% to 31.4%. Comparing Auto only to the old executable would hide that trade-off.

### What if the archive is never started?

| Load | ZIP policy | Apps, ms | Jobs | Extra app time | Jobs retained |
| --- | --- | --- | --- | --- | --- |
| Mixed | No ZIP | 1,016.7 | 36.5 | 0.0% | 100.0% |
| Mixed | Earlier rule | 1,763.4 | 26.0 | 75.6% | 74.2% |
| Mixed | Auto | 1,248.5 | 31.5 | 22.4% | 87.2% |
| Mixed | Fixed two | 1,281.0 | 29.5 | 27.3% | 83.8% |
| Steady | No ZIP | 1,000.2 | 77.0 | 0.0% | 100.0% |
| Steady | Earlier rule | 1,987.7 | 58.0 | 101.1% | 77.7% |
| Steady | Auto | 1,394.4 | 65.5 | 38.2% | 84.6% |
| Steady | Fixed two | 1,358.8 | 64.5 | 33.6% | 81.1% |

Table 9. Eight blocks per condition and policy, 64 trials. Ratios use the no-ZIP observation from each block. Extra app time above zero and jobs retained below 100% both indicate interference.

The smaller cost of sharing a busy machine is an observable benefit relative to the earlier version. Even with Auto, concurrent applications needed 22.4% more time in mixed load and 38.2% more in steady load than when the archive was absent.

## Frame compression and rendering

I asked the same question about two different workloads. A frame archive must restore the original pixels. A renderer must produce the correct pixels before a deadline. Each has a different useful unit of work, so I kept their observations out of the ZIP analysis.

### Rapid compression and decompression

One job packed and recovered 16 RGB frames, each 640 × 360 pixels, for a total of 11,059,200 bytes. I checked all restored bytes. Fresh sessions include pool creation, closing and comparison. The stream tests reuse workers. There were 416 fresh jobs, 4,670 clean stream jobs, 5,255 mixed jobs and 2,863 jobs across transitions, or 13,204 timed round trips.

| Frame policy | Pack, ms | Restore, ms | Verified, ms | Bytes |
| --- | --- | --- | --- | --- |
| Previous, two | 9.57 | 9.74 | 20.94 | 779,463 |
| Previous, four | 8.78 | 8.52 | 18.79 | 779,463 |
| Plain, two | 5.84 | 6.85 | 14.70 | 779,463 |
| Plain, four | 4.40 | 5.50 | 11.37 | 779,463 |
| Arc, Auto | 5.50 | 6.59 | 14.07 | 781,503 |
| Arc, four | 4.53 | 5.84 | 12.26 | 781,503 |

Table 10. Medians for 16 fresh in-memory sessions per method. Verified time includes the full byte comparison. Separate component medians need not sum to verified time.

Across eight 0.65 s mixed windows per method, Arc Auto achieved 86.70 frame jobs/s versus 62.07 for the earlier four-worker method. The companion completed 48.18 jobs/s with Arc Auto, 36.44 with the earlier method and 52.98 alone. The large improvement of the plain paths shows why I cannot credit the sampling geometry with the full gain.

### Rendering a replay at 60 Hz

| Renderer | Render, ms | CPU, ms | p95, ms | Late frames | Other task |
| --- | --- | --- | --- | --- | --- |
| Previous two | 1,521.07 | 2,609.38 | 4.051 | 0 | 96.3% |
| Previous four | 1,151.37 | 3,109.38 | 2.565 | 2 | 94.4% |
| Revised two | 1,120.35 | 2,125.00 | 3.099 | 0 | 97.8% |
| Revised four | 1,058.65 | 2,390.62 | 2.826 | 0 | 93.7% |
| Adaptive pulse | 1,134.37 | 2,546.88 | 2.945 | 0 | 94.8% |
| Adaptive curve | 1,086.30 | 2,265.62 | 2.675 | 0 | 95.9% |

Table 11. Switching workload. Totals for 864 frames per row. CPU includes verification and initialisation. Render time excludes display and byte checking. The other task is measured against a nearby 90 ms reference.

All 17,248 timed frames across the three workloads matched the direct reference. In the switching test the revised two-worker path saved 26.3% of rendering time and 18.6% of CPU time over the previous two-worker path. Four finished sooner, but two met every deadline and preserved more of the other task. That is why I kept two for this replay.

## When is adaptation worth the cost?

The strongest result in these experiments concerns the cost of a compulsory operation. The weakest concerns the choice of a particular sampling shape.

A computer can finish a ZIP more quickly by reading it back more efficiently. It can also finish more quickly by giving the compressor more of a shared processor. The first change can release capacity for other applications. The second may take capacity from them. Treating these mechanisms as a single speed ratio loses the result that matters to a person using the machine.

### Context and limitations

Lo and colleagues studied the allocation of shared resources to protect latency-sensitive work in a datacentre [5]. My controller has a narrower field of action. It can govern its own admissions on a desktop, but receives no deadline or throughput target from the other applications. The outside activity estimate cannot distinguish a user waiting for an answer from a background scan.

The experiment used one four-core computer, two principal byte mixtures, short trials and one storage path. One mixture repeated binaries. Other activity and storage variability could affect each pair. File contents, memory pressure and thermal state could reverse a ranking. The five saved pairs were too few to estimate a stable tail or a narrow interval. Several policies were selected after inspecting the screening runs.

The second input checks a different byte mixture, while the same host and instrumented task suite remain. Neither the renderer nor the RGB experiment supplies another PC. The study measures no model inference, physical quantum execution, voltage change or hardware acceleration. The live six-worker trials used a development build with that path enabled.

### A falsifiable next experiment

I would compare the released two/four/six controller against a two/four build of the same revision with the same reader. I would randomise their order within input and machine, stratify by physical core count and record CPU time, energy, independent throughput and end-to-end input latency. I would choose the minimum worthwhile gain and permissible loss in background work before collecting those observations.

The primary result should count every eligible file, including the cost of failed trials. Reporting only those files on which six stayed active would select on the outcome. Enough matched files must reach each path for the result to say anything useful about that path.

### Conclusion

For this PC, fixed four was a strong choice for fast compression with the revised reader. Two often protected other work. The adaptive policy made the trade-off observable and reversible. The value of the sixth worker remains an open empirical question.

## The screening runs and the final controls

These tables preserve the policy comparisons that preceded the live extension. A dash marks a measurement absent by design. Elapsed times are in milliseconds. Each cell is an unpaired column median. The file names in the data archive follow the series names below.

| Screen policy | Mixed ZIP | Mixed apps | Jobs | Burst ZIP | Burst apps |
| --- | --- | --- | --- | --- | --- |
| prior | 3,138.6 | 1,533.4 | 22.5 | 2,850.3 | 1,403.5 |
| two | 2,755.6 | 1,105.4 | 30.5 | 2,737.4 | 1,107.4 |
| four | 2,415.1 | 1,429.2 | 24.0 | 2,675.1 | 1,656.4 |
| auto-plain | 2,679.2 | 1,200.3 | 30.0 | 2,752.2 | 1,207.6 |
| auto-fixed | 2,761.2 | 1,199.4 | 30.0 | 2,767.7 | 1,185.5 |
| auto | 2,679.5 | 1,193.4 | 27.5 | 2,799.1 | 1,228.3 |
| guarded | 2,690.7 | 1,107.0 | 31.0 | 2,748.9 | 1,107.7 |
| eager | 2,558.6 | 1,192.3 | 30.0 | 2,627.0 | 1,122.1 |
| coil | 3,027.5 | 1,238.4 | 29.0 | 2,543.0 | 1,092.0 |
| paired | 2,593.2 | 1,125.8 | 30.5 | 2,579.0 | 1,181.3 |
| pinwheel | 2,704.6 | 1,187.2 | 30.0 | 2,837.7 | 1,196.8 |

Table A1. Six blocks in each of two conditions, eleven policies per block. The seeded screening phase informed the selected policy. It supplies no independent confirmation of the final choice.

| Series | ZIP prior | Auto | Two | Four | Apps prior | Auto | Two | Four |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Saved | 3,933.3 | 3,406.2 | — | — | 1,524.4 | 1,309.5 | — | — |
| Queue | 593.3 | 559.3 | 644.6 | 550.4 | 804.0 | 786.8 | 718.5 | 788.2 |
| Mixed | 3,142.2 | 3,101.5 | 3,152.4 | 2,880.2 | 1,533.4 | 1,318.8 | 1,282.2 | 1,700.3 |
| Burst | 3,444.1 | 3,079.2 | 3,033.5 | 2,839.3 | 1,573.0 | 1,246.5 | 1,303.3 | 1,666.4 |
| Light | 2,586.7 | 2,692.3 | 2,724.2 | 2,102.2 | — | — | — | — |
| Steady | 2,123.9 | 2,090.2 | 1,944.4 | 1,883.9 | 1,537.5 | 1,341.1 | 1,309.3 | 1,574.4 |
| Pulses | 1,962.7 | 1,968.8 | 1,949.5 | 1,646.7 | 1,394.6 | 1,302.5 | 1,307.5 | 1,407.6 |

Table A2. Timings for the earlier rule, the adaptive two/four build and the revised fixed counts. Mixed, burst and light are the final RAM series. Steady and pulses are the second-input series.

### What was actually concurrent?

The three-file queue used files of 5,279,058, 10,285,568 and 18,567,168 bytes. The earlier automatic rule chose two for the smallest and four for the other two. In all 48 revised queue trials the application sequence outlasted the archive. The measurements therefore include a period when the applications ran alone. No independent compression pulse was scheduled in this test.

Among the 54 Auto runs in the final and second-input RAM series, 25 changed the worker limit within a file. These observations concern the two/four implementation. The system did not need to change limits on every run to perform the verification step.

## Research record and replication

The accompanying archive contains the cleaned observations, experiment definitions, input and build fingerprints, a Python reader, comparison tables and a numerical reference. Run the reader from the extracted folder with normal Python 3.10 or later. It uses the standard library and does not install anything.

    python -I -B replay.py

The reader checks matched block membership, output agreement where required, the reported median changes and the four saved decision traces. It reproduces numerical summaries from existing observations. The original application binaries, test payloads and private machine paths are excluded. Repeating the timing experiment requires equivalent inputs and instrumentation.

### Accounting for trials

| ZIP experiment | Observations | ZIP experiment | Observations |
| --- | --- | --- | --- |
| Screen | 132 | Earlier short queue | 36 |
| Sample geometry | 49 | Signal shape | 49 |
| Revised short queue | 48 | First fixed counts | 30 |
| Final RAM | 180 | Second input | 120 |
| Saved pairs | 10 | Second fixed counts | 40 |

Table B1. These ten groups sum to 694 observations. Separate series contain 64 sharing controls, 39 RAM calibration attempts plus four stock references, and four live saves. The first three calibration sets (6, 10 and 12 attempts) admitted no blocks at six. Frame counts are reported on page 11.

### Authorship, interests and reuse

I developed the ZChip, V14 Binary and ZMath projects discussed here and have a direct interest in their adoption. OpenAI Codex assisted substantially with implementation, experimental design, execution, numerical analysis, figures and drafting. This is a preprint. Independent replication and peer review remain outstanding.

Copyright © 2026 Shafaet Brady Hussain. The paper and original study data are available under Creative Commons Attribution-NonCommercial 4.0 International. Software retains its separate terms.

### References

1. [P. Deutsch (1996). DEFLATE Compressed Data Format Specification version 1.3. RFC 1951.](https://www.rfc-editor.org/info/rfc1951/)
2. [Microsoft. GetSystemTimes function (processthreadsapi.h). Windows API.](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getsystemtimes)
3. [Microsoft. GetProcessTimes function (processthreadsapi.h). Windows API.](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes)
4. [S. B. Hussain (2026). Quantum Seal V. Zenodo. doi.org/10.5281/zenodo.25464668.](https://doi.org/10.5281/zenodo.25464668)
5. [D. Lo, L. Cheng, R. Govindaraju, P. Ranganathan and C. Kozyrakis (2015). Heracles. Improving Resource Efficiency at Scale. Proceedings of the 42nd International Symposium on Computer Architecture.](https://research.google/pubs/heracles-improving-resource-efficiency-at-scale/)

[Study files](https://github.com/ResearchForumOnline/research/tree/main/papers/zchip-adaptive-workers-1.0) · [Licence](https://creativecommons.org/licenses/by-nc/4.0/) · [Preprint](https://doi.org/10.5281/zenodo.25767296)
