# Research pipeline

Every substantive stage of both studies: what data enters, what processing is performed,
what data emerges, and where the supporting evidence sits.

Within each stage directory the convention is:

| subdirectory | meaning |
|---|---|
| `implementation/` | the approved code that performs the stage |
| `outputs/` | the datasets the stage produces |
| `evidence/` | measurements, validation, sensitivity analyses, approved decisions |
| `documentation/` | the approved methodology and reports for that stage |

A stage without one of these simply did not produce that kind of artefact.

---

## Shared input — `00_source_data/`

Both studies ingest the same two external datasets. **Neither is stored in this repository.**
Obtain them from the source links in [`00_source_data/README.md`](00_source_data/README.md).

| | stored here? | |
|---|---|---|
| Professional match-performance data (`Combined Data_2026-09-01`, 2,044 league-season CSVs) | no — external | the performance records |
| Market value, transfer history and injury history (`transfers.csv`, `injuries.csv`) | no — external | valuations over time, transfer records with fees, injury spells |
| `reference/` | **yes** | league tiers, youth tiers, season-window mapping, population-scope gate — constructed by us |

Each study ingests the source data exactly once, at the stage marked below, and every later
stage reads the constructed panels instead.

Six of those ingest panels are not published, because they mostly reproduce the source
performance records rather than measure anything of ours; the published stage code
rebuilds them from the two external sources. Every later stage is represented here, with its inputs and outputs shown as a
real sample of about 2% of players. The pipeline is therefore readable end to end from what is
here, while re-running it from stage 1 requires obtaining the two external datasets first — see
[`00_source_data/README.md`](00_source_data/README.md) and [`DATA_SAMPLING.md`](DATA_SAMPLING.md).

---

## Study 1 — first paper: career classification

```
source season files + tiers + population scope
        |
   [P1] build_pre_agg.py                    -> pre-aggregation position panels
        |
   [P2] build_pre_model_raw_datasets.py     -> pre-model raw modelling datasets
        |
   [P3] E00-E07                             -> modelling data, split, outer folds
        |
   [P4] E08-E09                             -> outer-CV fold metrics, winners, predictions
        |
   [P5] E10                                 -> 64 fitted final models
        |
   [P6] E11-E17                             -> horizon, algorithm, H1, SHAP, H2,
        |                                       misclassification, statistics
   [P7] E18                                 -> frozen deliverable
        |
   [P8] partner-normalised replication      -> parallel arm, E10-E18 + H2B
        |
   [P9] manuscript
```

| stage | enters | processing | emerges |
|---|---|---|---|
| **P1** pool construction | source season files, league tiers, Q1 population scope | aggregation to player × research-season at four history depths | position panels (RS1, RS1_2, RS1_3, RS1_5 × 4 positions) |
| **P2** pre-model datasets | position panels | assembly into modelling datasets per position × depth | pre-model raw datasets |
| **P3** split, folds, machinery | pre-model datasets | population audit, fingerprinting, split assignment, fold construction, machinery validation, E07 feature selection | modelling data, split assignment, outer folds |
| **P4** outer CV | outer folds | nested cross-validation across algorithms | per-fold metrics, fold winners, out-of-fold predictions, confusion matrices |
| **P5** final models | selected configurations | final fitting with tuning grids | 64 fitted `.joblib` models |
| **P6** hypothesis tests | fitted models, CV outputs | horizon analysis, algorithm comparison, H1, SHAP attribution, H2, misclassification analysis, statistical testing | per-experiment result tables |
| **P7** freeze | all results | serialisation and audit of the frozen deliverable | frozen results + audit |
| **P8** normalised replication | partner-normalised pool | the same E10–E18 chain plus H2B market valuation | parallel results + validation |
| **P9** paper | all of the above | manuscript assembly | chapters, appendix, back matter |

**Excluded from P4:** the outer-CV stdout logs (4.55 GB across 29 files, two exceeding
2 GiB). The CV *results* are complete; only the console transcript is absent.

---

## Study 2 — full research: feature engineering and selection

```
source season files + transfers/injuries + reference
        |
   [F1] s01-s11                     -> 13 core panels (spells, player-seasons,
        |                               valuations, class labels, split)
   [F2] enriched layer v3           -> 32 enriched datasets (4 objectives x 4 positions
        |                               x 2 settings) + club tier resource
        |
        +---------------------------+---------------------------------+
        |                                                             |
   [F3] classical feature engineering                         [F5] MALMAS generation
        -> 3,568 candidate features                                -> 1,893 generated
        |                                                              features + 751
   [F4] classical statistical selection                               definitions
        -> 2,039 selected variables                                      |
                                                              [F6] candidate pools
                                                                   -> 3,857 shared
                                                                      candidates
                                                                         |
                                                        +----------------+----------------+
                                                        |                                 |
                                                  [F7] LLM SELECT              [F8] hybrid selection
                                                   -> 2,246 selected            -> 2,093 selected
                                                        |                                 |
                                                        +----------------+----------------+
                                                                         |
                                                  [F9] final vectors + comparative analysis
```

| stage | enters | processing | emerges |
|---|---|---|---|
| **F1** population + targets | source season files, transfers, valuations, reference tables | identity resolution, spell construction, player-season aggregation, valuation alignment, Classification A/B label construction, club history, destination linkage, development/test split | 13 core panels incl. `s11_split.parquet` |
| **F2** enrichment | core panels | the shared enriched layer — the single authoritative entry point for all feature engineering; club tier added | 32 enriched datasets, one per objective × position × setting |
| **F3** classical FE | enriched layer | position-specific professional metrics, engineered single-season constructions, historical operators over variable-length histories | candidate matrices — 3,568 candidates |
| **F4** classical selection | candidate matrices | relevance screening (Spearman, corrected correlation ratio, Cliff's δ) then redundancy screening at \|r\| ≥ 0.90 with approved tie-breaking | selected matrices + feature lists — 2,039 variables |
| **F5** MALMAS generation | enriched layer, Configuration B baseline (static columns + slot 1) | multi-agent LLM feature generation over rounds, with gain-based acceptance and verified-equivalence duplicate removal | 32 materialised feature matrices — 1,893 features, 751 distinct definitions |
| **F6** candidate pools | original predictors + MALMAS features | pool assembly and duplicate/affine-equivalence removal | the shared candidate pool — 3,857 features × 32 cells |
| **F7** LLM SELECT | the shared pool | LLM-Score and LLM-Rank over five repetitions, aggregation, ranking-completeness repair | selected vectors + aligned targets — 2,246 variables |
| **F8** hybrid selection | the shared pool | the approved classical procedure applied to the generated-feature pool | selected vectors + aligned targets — 2,093 variables |
| **F9** final vectors + comparison | all selected sets | audit, taxonomy, comparative analysis, verification | 12 comparative tables, 3 appendices, the research document (sections A–H) |

### Two facts about F7 and F8 that matter for interpretation

**They receive identical pools.** The pool entering LLM SELECT and the pool entering hybrid
selection are set-identical, name for name, in 32 of 32 units. One copy is therefore stored,
in `F6_candidate_pools/outputs/`, and both selection stages read it.

**Their outputs are Development-only.** The F7 and F8 matrices contain development rows only
and carry no `split` column. The split is recoverable by joining
`F1_population_and_targets/outputs/s11_split.parquet` on `pid`. The classical F4 outputs do
carry a `split` column with both partitions.

### What was excluded from study 2, and where its evidence survives

| excluded | evidence retained in |
|---|---|
| MALMAS pilot run trees and agent memory | `F5_malmas_generation/documentation/POST_PILOT_FINDINGS.md`, `METHODOLOGY_RECORD.md`, `implementation/reports/` |
| LLM SELECT offline mock runs | `F7_llm_select/documentation/LLM_SELECT_METHODOLOGY.md` §9 |
| pre-correction Stage 1 panels | `F1_population_and_targets/evidence/STAGE_01_APPROVED_CORRECTIONS.md` |
| frozen pre-enrichment objective datasets | superseded by F2 — verified a strict column superset at identical row counts |
| Stage 1 investigation intermediates | `F1_population_and_targets/evidence/investigation/` (scripts + reports) |
