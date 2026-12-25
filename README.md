# Football career analytics research

Public research repository. Two related but **separate** studies on professional football
player careers, plus a professional level index built two independent ways and compared.

> **All reported experiments and results were obtained using the complete research datasets.**
> The results, statistical analyses, sensitivity analyses, feature-selection inventories,
> fitted models, papers and code in this repository are the full, unreduced research output.
>
> **The underlying datasets are not republished.** The per-player input matrices are included
> as a real sample of about 2% of players — actual observations, unmodified, so that inputs,
> engineered features and outputs reconcile and the process can be followed end to end. Six
> ingest panels that mostly reproduce the source performance data are withheld. External
> identifiers from both sources are removed and replaced with an internal `research_id`.
>
> Read [`DATA_SAMPLING.md`](DATA_SAMPLING.md) before using any dataset here, and
> [`00_source_data/README.md`](00_source_data/README.md) for the original sources and how to
> rebuild the full datasets from them.
>
> Player names are retained; this repository is not de-identified.

## Main research documents

One document per component. Each is the full record for its component, not a summary of it.

| | document | status |
|---|---|---|
| **First paper** | [Full manuscript](01_first_paper_career_classification/P9_paper/manuscript/workspace/FULL_MANUSCRIPT.md) — abstract, methods, results, discussion and conclusions | complete |
| **Feature engineering and selection** | [Full research report](02_feature_engineering/F9_final_vectors_and_comparison/documentation/FEATURE_ENGINEERING_RESEARCH.md) — sections A–H, with [tables and appendices](02_feature_engineering/F9_final_vectors_and_comparison/documentation/TABLES_AND_APPENDICES.md) | feature definition and selection complete; no model trained |
| **Professional level index** | [Research and evaluation summary](03_professional_level_index/sagi_research/1_CLASSICAL_PLI/shared_basis/PLI_METHODOLOGY_AND_EXPERIMENT_HISTORY.md) — the classical index, the LLM index and their comparison in one document | classical and first LLM index complete and frozen; a second LLM version in progress |

Shorter versions written for presentations and paper drafting are in
[`04_supplementary/`](04_supplementary/).

## What is here

| directory | contents |
|---|---|
| [`00_source_data/`](00_source_data/) | the original data sources with direct links, how they relate to the research datasets, rebuild instructions, and the reference tables this project constructed. **The source datasets themselves are not stored here** |
| [`01_first_paper_career_classification/`](01_first_paper_career_classification/) | **first paper** — career classification: datasets, implementation, results, manuscript |
| [`02_feature_engineering/`](02_feature_engineering/) | **full research** — feature engineering and selection across three approaches |
| [`03_professional_level_index/`](03_professional_level_index/) | professional-level index: Sagi's research — a classical statistical index and an LLM-scored index, built independently and compared — plus the shared reference materials |
| [`04_supplementary/`](04_supplementary/) | standalone summary documents for presentations and paper drafting |

Supporting documents at the root:

- [`DATA_SAMPLING.md`](DATA_SAMPLING.md) — **what is published complete, what is a sample, what is withheld**

- [`PIPELINE.md`](PIPELINE.md) — every stage of both studies: what enters, what runs, what emerges
- [`DATASETS.md`](DATASETS.md) — the dataset inventory, generated from the staged files
- [`PATHS.md`](PATHS.md) — path configuration; **required reading before running any script**

## The two studies are separate

They share the same two external data sources and nothing else. Every population,
representation, target, split, implementation and result is distinct:

| | first paper | full research |
|---|---|---|
| **population** | position panels at four history depths | player-season and transfer panels, four objectives |
| **representations** | RS1, RS1_2, RS1_3, RS1_5 | single-season / multi-season |
| **targets** | career class at horizons H ≤ 5 | Classification A, Classification B, market value, destination performance |
| **split** | E04 split + E05 outer folds | `s11_split.parquet`, development / test |
| **status** | complete — modelled, evaluated, written up | feature definition and selection complete; **no model trained** |

Do not substitute one study's datasets for the other's. The first paper's datasets are
*not* an earlier version of the full research's, and the full research's enriched layer is
*not* a superset of the first paper's panels — they are different constructions of
different populations.

## Research status, stated plainly

**First paper — complete.** Outer cross-validation, final models, hypothesis tests,
statistics and a frozen deliverable, plus a parallel partner-normalised replication arm.

**Full research — feature engineering and selection complete; no downstream modelling.**
Across 32 experimental units (4 objectives × 4 positions × 2 history settings), all three
approaches have final selected feature vectors with aligned targets:

| approach | candidates | selected variables |
|---|---:|---:|
| classical | 3,568 | 2,039 |
| innovative (MALMAS → LLM SELECT) | 3,857 | 2,246 |
| hybrid (MALMAS → classical selection) | 3,857 | 2,093 |

Two limitations carry into any downstream work, and are documented in full in
[`02_feature_engineering/F9_final_vectors_and_comparison/documentation/`](02_feature_engineering/F9_final_vectors_and_comparison/documentation/):

1. **No predictive model has been trained in this stage.** Feature retention, statistical
   relevance and LLM-assessed usefulness are **not** evidence of predictive superiority.
2. **The innovative and hybrid arms are Development-only.** Their matrices contain
   development rows and carry no `split` column; the classical arm carries both splits.
   Test materialisation remains outstanding.

## Git LFS

Large binary research data is tracked with Git LFS (`*.parquet`, `*.joblib`, `*.npz`,
`*.zip`, and the two large source CSVs). `.gitattributes` must be present before any such
file is added. To clone without pulling ~1.5 GB of data:

```
GIT_LFS_SKIP_SMUDGE=1 git clone <url>
git lfs pull --include="02_feature_engineering/F9_final_vectors_and_comparison/**"
```

LFS bandwidth on the account's plan is finite; prefer one clone followed by incremental
pulls over repeated full clones.
