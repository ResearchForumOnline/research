# Can an AI Agent Deliver the Work? Qwen3.5 and Gemma 4 on Physical-Engineering’s Last Exam

**Shafaet Brady Hussain** · TalkToAi · 1 January 2027 · Independent research preprint · [ORCID](https://orcid.org/0009-0003-3420-7544)

[Read the paper](Recheck-PLE.pdf) · [Zenodo record](https://doi.org/10.5281/zenodo.25855316) · [Download the numerical supplement](Recheck-Replication.zip) · [Citation](cite.bib) · [Competition controller](https://github.com/ResearchForumOnline/recheck-ple/tree/481f73951cc6ba7acbe96051625fa6440c97d135)

What reaches a grader when an engineering agent has minutes to deliver a file? This study separates a completed measurement, an output that a grader can accept and credit for the work inside. It examines all 29 public development tasks of Physical-Engineering’s Last Exam (PLE) using a text-only, four-core CPU setup.

## Results at a glance

| Series | Measured | Usable captures | Positive credit | Mean |
|---|---:|---:|---:|---:|
| Qwen3.5-4B · main | 26 | 5 | 1 | 0.0167 |
| Qwen · matched | 3 | 0 | 0 | 0.0000 |
| Gemma 4 E2B · matched | 3 | 0 | 0 | 0.0000 |

The first two controller versions used in the main series received six and fourteen minutes respectively. The tasks differed too. These observations cannot estimate the causal effect of additional time. The matched cases compare model families while holding the six-minute budget fixed. Gemma generated 5,053 recorded output tokens versus Qwen’s 670. Neither produced a usable capture in the matched cases. The counts use different tokenisers.

An unedited plain-text report with a Word extension received 0.483871 from a local evaluator. Another file was a 19-byte invalid ZIP. The verifier in this supplement checks container structure without changing files or grades. Neither a score nor a file inspection certifies an engineering design.

The first row is a lower bound. Grading did not finish on **3** tasks. These entries have blank scores. The lower bound counts them as zero only for the aggregate. All scores are self-hosted development observations. The organisers independently grade selected submissions. The research ledger includes observations omitted from the competition bundle, including a multi-file application snapshot. No hidden score or real sponsored-model performance is claimed.

## Reproduce the analysis

Extract the ZIP. Open **Recheck-Reader.html** locally to filter attempts and compare the three paired tasks. It contains the numerical ledger and runs entirely in the browser. The PDF and archive are distributed separately. The reader needs no sign-in, package installation or network.

Run the following from the extracted directory with Python 3.10 or later. Only the standard library is needed.

```sh
python -IB study.py
python -IB controls.py
python -IB delivery_check.py --self-test
```

The first command reproduces **summary.json**. The second checks the synthetic clearance example, the score decomposition and 54,120 small cases of the repair bound by exhaustive comparison. The last command exercises the file checker on synthetic examples. **SHA256SUMS** covers the extracted files other than the checksum list itself.

## Read the ledger

* **observations.csv** contains 42 attempt records, ordered by trial start. The first measured Qwen attempt on each task enters the primary series. A recorded zero stays in that series. A task without a score is represented by its latest attempt with no imputed grade. A grading replay on an existing trial updates its measurement status once. It does not count as a new generation.
* **public-tasks.csv** records the task identifiers and groupings from the [public kit](https://github.com/google-research/ple/blob/40357c967e22240509792623c54ffd4a61e044d3/eval/dev_set.yaml). It does not contain the problems. **comparison-plan.md** is a dated internal selection note.
* **series** distinguishes early pilots, the Qwen series, the Gemma comparison and any separate follow-up. **controller_seconds** is the intended controller allowance. Two early pilots did not enforce it correctly. **agent_seconds** is the evaluator’s reported time excluding setup and grading.
* **measured** indicates a score. **kind** is the kit’s outcome category. **run_artifact** refers to that run’s capture. The value **ok** indicates that the kit found usable output. An empty score indicates an unmeasured attempt. Missing counts are blank or −1. A blank cache count with known input means no reported cache hits.
* **input** includes **cache**. **output** counts recorded generation. Tool counts come from log prefixes and describe requests, including failed requests. **provisional** marks the controller’s explicit incomplete-summary phrase. File counts and sizes refer to exported files. Automatic application state can affect both.
* **versions.csv** records SHA-256 hashes of development and release source files. The publication separates the experiment from the sponsored configuration. Reproducing the agent runs requires the official [kit](https://github.com/google-research/ple/tree/40357c967e22240509792623c54ffd4a61e044d3), independently authorised [dataset access](https://huggingface.co/datasets/google/physical-engineerings-last-exam), a container environment and model services. Sampling and service timing may change the results.

## Attribution and scope

The author directed the project. OpenAI Codex contributed substantially to implementation, execution, analysis and drafting. This is an independent, unreviewed preprint. The original report and tables are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Supplement software is under the MIT licence in **LICENSE.txt**. The competition submission and upstream components retain their own terms. No task inputs, model weights, application databases, personal correspondence or private training data are included in this supplement.
