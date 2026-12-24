# First paper — career classification

The completed first study: predicting professional career class from early-career
performance, across four positions and four history depths.

**Status: complete.** Modelled, evaluated, tested and written up, with a parallel
partner-normalised replication arm.

> This study's datasets and implementation are **separate** from the full research in
> [`../02_feature_engineering/`](../02_feature_engineering/). Its populations,
> representations, targets and splits are different constructions. Do not substitute one
> for the other. The only thing they share is the raw source data in
> [`../00_source_data/`](../00_source_data/).

## Stages

| stage | what it does |
|---|---|
| [`P1_pool_construction/`](P1_pool_construction/) | aggregates source season files into position panels at four history depths |
| [`P2_pre_model_datasets/`](P2_pre_model_datasets/) | assembles the pre-model raw modelling datasets |
| [`P3_split_folds_machinery/`](P3_split_folds_machinery/) | population audit, fingerprinting, split assignment, outer folds, machinery validation, feature selection |
| [`P4_outer_cv/`](P4_outer_cv/) | nested cross-validation across algorithms |
| [`P5_final_models/`](P5_final_models/) | final fitting; 64 `.joblib` models |
| [`P6_hypothesis_tests/`](P6_hypothesis_tests/) | horizon, algorithm comparison, H1, SHAP, H2, misclassification, statistics |
| [`P7_freeze/`](P7_freeze/) | the frozen deliverable and its audit |
| [`P8_normalised_replication/`](P8_normalised_replication/) | the partner-normalised arm: the same E10–E18 chain plus H2B market valuation |
| [`P9_paper/`](P9_paper/) | manuscript, appendix, back matter, protocol, research design, scope evidence |

Each stage separates `implementation/`, `outputs/` and `evidence/`. See
[`../PIPELINE.md`](../PIPELINE.md) for the full input → processing → output table.

## Reading the results correctly

The study reports three different things that must not be conflated:

| | what it measures |
|---|---|
| **classification accuracy** | whether the predicted class label is correct |
| **discrimination** | whether the model separates classes, irrespective of the threshold |
| **ranking quality** | whether players are ordered correctly by predicted standing |

A model can discriminate strongly and still fail to identify a class at all. The sharpest
case in this study is a ROC AUC of 0.967 alongside a Recall of 0.000 for Superstar
defenders — excellent separation, no categorical identification whatever, driven by class
scarcity rather than by a failure to learn. Any summary that reports only one of the three
will misrepresent the study.

A substantive narrative account of the findings, with the reported metrics preserved
exactly, is in
[`../04_supplementary/PRELIMINARY_CLASSIFICATION_FINDINGS.md`](../04_supplementary/PRELIMINARY_CLASSIFICATION_FINDINGS.md).

## A known confound, recorded by the study itself

Market value and transfers was the most important feature family in every model — while
market value also enters the *definition* of the career classes. Its prominence therefore
cannot be read as an independent contribution. This confound is the starting point for the
professional-level index work in
[`../03_professional_level_index/`](../03_professional_level_index/).

## What is not here

The outer cross-validation stdout logs — 4.55 GB across 29 files, two of them over 2 GiB —
were excluded as execution transcripts. Every cross-validation *result* is present:
per-fold metrics, fold winners, out-of-fold predictions, confusion matrices, probability
integrity checks and cell provenance, in
[`P4_outer_cv/outputs/`](P4_outer_cv/outputs/).
