---
title: "Information Gravity Revisited: A Controlled Test of Training-Data Diversity"
author: "Shafaet Brady Hussain"
date: 2026-12-07
status: "independent working paper and proposed research protocol; no experiment performed"
license: "CC BY 4.0 for the author's original manuscript"
---

# Information Gravity Revisited: A Controlled Test of Training-Data Diversity

Shafaet Brady Hussain | Independent researcher, ResearchForumOnline | 7 December 2026

## Abstract

Can a deliberately diverse training-data mixture improve a language model at a fixed training budget? This working paper converts one part of a historical ResearchForumOnline concept called “Information Gravity” into an experimentally testable data-selection question. We propose matched, seed-replicated comparisons between ordinary and diversity-selected data, controlling token count, source domains, model, optimizer and training schedule. The proposed outcomes are held-out task performance, language-model loss and retention on ordinary-domain tasks, accompanied by contamination checks and compute reporting. The historical gravitational language is a metaphor, not an established physical mechanism. No experiment, training run or new performance measurement is reported here. Earlier research has already examined data quality, composition and deduplication; novelty and improvement are not established by this proposal.

## 1. Background and scope

A forum post recorded on 29 November 2025 attributed an “Information Gravity” concept to Shaf. A recovered backup contains that post, whose author identity and original publication status cannot be independently verified from the backup alone. The original describes experimental and security claims but provides no underlying experimental methods, datasets or results. This paper does not reproduce the source text or present those claims as findings. It develops one narrower question: **what happens when training data is selected for a declared diversity measure, under a matched token and compute budget?**

“Diversity” can mean different things: variety of documents, subject coverage, lexical patterns, or conceptual relationships. These quantities are not interchangeable. The study must define a particular measurable intervention; neither an uncommon sequence nor high language-model perplexity necessarily indicates high-quality or useful information. A metaphoric “gravity well” does not imply a physical force, establish an effect on a global model, or provide a cryptographic guarantee.

## 2. Relation to prior work

Longpre et al. studied pretraining-data age, domain, filtering and toxicity using controlled model comparisons [1]. DataComp-LM provides infrastructure for controlled training-data curation and evaluation [2]. Lee et al. showed why duplication and train–test overlap matter when evaluating language models [3]. These works establish that dataset choices can matter under investigated conditions; they do not validate the hypothesis proposed here. Any future claim of a distinct contribution requires a fresh literature review and a precise comparison of the actual intervention, baselines and results.

## 3. Hypothesis and study population

**Question.** Among models continued from the same openly available base checkpoint, does a training set selected for a prespecified diversity statistic improve a fixed held-out benchmark aggregate relative to a matched conventional selection?

**Primary hypothesis.** The candidate mixture has a higher mean aggregate benchmark score across matched seeds than the control, without exceeding a separately specified ordinary-domain retention loss. This is a joint success criterion; either failure prevents a success claim. The study must publish its benchmark aggregation, uncertainty procedure, effect-size threshold and retention margin before looking at its test results. Until these details and datasets are frozen, this document is a research proposal, not a preregistration.

The estimand is the average difference in the aggregate score between candidate and control runs under the chosen model, corpus, selection process and finite compute budget. It does not generalize automatically to other models, mixtures or tasks.

## 4. Proposed comparison

1. **Data and rights.** Select documented, redistributable datasets with explicit licences and record immutable versions, source domains, processing and exclusions. Exclude private forum records, personal data and credentials. Keep the original held-out test set isolated from data selection and model tuning.
2. **Matched conditions.** Construct a conventional-selection control and a candidate selected by a declared diversity statistic. Match total training tokens, source-domain proportions, document-length distribution where practical, and near-duplicate filtering. Preserve an audit of residual differences: matching is imperfect, and a difference in quality or topic could still explain results.
3. **Definition.** Before training, specify tokenization, the selection algorithm, diversity statistic and target mixture fraction. For example, use held-out-normalized distinct n-gram coverage with fixed n and a fixed tokenizer. This is one proxy for lexical diversity, not a measure of semantic diversity, truth or value. Check the distribution and cost of this proxy across both conditions.
4. **Training.** Use the same base weights, tokenizer, token count, optimizer, schedule, hardware class and evaluation harness. Run at least three paired random seeds if resources permit, and record all departures. Equal tokens do not guarantee equal wall-clock cost; report device type, elapsed time and compute estimates separately.
5. **Evaluation.** Freeze the primary task aggregate and per-task metrics before training. Include an ordinary-domain retention suite and a held-out language-model loss, plus relevant reasoning and source-near tasks as secondary outcomes. Use document-level and approximate near-duplicate overlap checks against evaluation items, disclose their thresholds and limitations, and exclude or separately mark contaminated items.
6. **Analysis.** For each seed report the candidate-minus-control difference. Report the mean paired difference, individual seed results and uncertainty intervals suited to the actual number of independent runs; do not treat many items evaluated by the same model as independent training runs. With three seeds, estimates are exploratory and uncertainty can be very large. Report task-level harm and failures, not just the aggregate.

## 5. Interpretation and limits

The null is no beneficial improvement under the stated intervention and outcome definitions. A negative result, retention degradation, contamination or inconclusive uncertainty must be reported. Failure to find a statistically distinguishable difference is not, on its own, proof of equivalence. The candidate may benefit narrow tasks while degrading others; the prespecified aggregate can conceal this and therefore cannot replace per-task reporting.

Selection and domain matching do not isolate every confounder, including data quality, residual duplication and sequence ordering. Continued pretraining measures adaptation of one checkpoint, not training from scratch. A future study should compare more selection methods, training budgets, architectures and evaluation domains. Ethical and privacy review is necessary for any real corpus. Report training data rights and any model-card restrictions separately.

No result here supports claims of superior general intelligence, manipulation of outside models, cryptographic resistance, biological compression, physical field effects or scientific priority. Any security claim requires an explicit threat model and independent analysis.

## 6. Reproducibility and release record

Before any experiment, publish a versioned protocol specifying datasets, selection rules, metrics, success margins and stopping conditions. Afterwards publish the actual scripts, configuration, source and dataset references, seed-level outputs, compute costs, deviations and negative results when redistribution is permitted. Distinguish executable verification from evidence of scientific truth. No model training, external hardware job or benchmark was performed for this paper.

## References

1. Shayne Longpre et al. “A Pretrainer’s Guide to Training Data: Measuring the Effects of Data Age, Domain Coverage, Quality, & Toxicity.” NAACL 2024. https://aclanthology.org/2024.naacl-long.179/
2. Jeffrey Li et al. “DataComp-LM: In Search of the Next Generation of Training Sets for Language Models.” NeurIPS 2024, Datasets and Benchmarks Track. https://papers.nips.cc/paper_files/paper/2024/hash/19e4ea30dded58259665db375885e412-Abstract-Datasets_and_Benchmarks_Track.html
3. Katherine Lee et al. “Deduplicating Training Data Makes Language Models Better.” ACL 2022. https://aclanthology.org/2022.acl-long.577/

## Disclosures

The author is associated with ResearchForumOnline and the historical concept. AI assistance was used to develop and edit this paper. The source backup includes other people’s material and private forum data; it is not included in this release. This working paper has not been peer reviewed and makes no claim that the proposed test has been run.
