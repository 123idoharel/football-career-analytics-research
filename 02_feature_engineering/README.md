# Full research — feature engineering and selection

Three approaches to building and selecting feature vectors for four prediction objectives,
across 32 experimental units (4 objectives × 4 positions × 2 history settings).

**Status: feature definition and selection complete. No predictive model has been trained.**

> This study's datasets and implementation are **separate** from the first paper in
> [`../01_first_paper_career_classification/`](../01_first_paper_career_classification/).
> Different populations, representations, targets and splits. The only shared material is
> the raw source data in [`../00_source_data/`](../00_source_data/).

## Stages

```
F1 population + targets  ->  F2 enrichment
                                  |
            +---------------------+---------------------+
            |                                           |
   F3 classical FE                              F5 MALMAS generation
   F4 classical selection                       F6 candidate pools
                                                      |
                                        +-------------+-------------+
                                        |                           |
                                  F7 LLM SELECT             F8 hybrid selection
                                        +-------------+-------------+
                                                      |
                                    F9 final vectors + comparative analysis
```

| stage | produces |
|---|---|
| [`F1_population_and_targets/`](F1_population_and_targets/) | 13 core panels — spells, player-seasons, valuations, class labels, development/test split |
| [`F2_enrichment/`](F2_enrichment/) | the enriched layer v3 — **the single authoritative input to all feature engineering** — plus the club tier resource |
| [`F3_classical_fe/`](F3_classical_fe/) | classical candidate matrices — 3,568 candidates |
| [`F4_classical_selection/`](F4_classical_selection/) | classical selected vectors — 2,039 variables |
| [`F5_malmas_generation/`](F5_malmas_generation/) | MALMAS-generated features — 1,893 features from 751 definitions |
| [`F6_candidate_pools/`](F6_candidate_pools/) | the shared candidate pools — 3,857 candidate features in total across the 32 units |
| [`F7_llm_select/`](F7_llm_select/) | LLM SELECT vectors — 2,246 variables |
| [`F8_hybrid_selection/`](F8_hybrid_selection/) | hybrid vectors — 2,093 variables |
| [`F9_final_vectors_and_comparison/`](F9_final_vectors_and_comparison/) | 12 comparative tables, 3 appendices, the research document (sections A–H) |
| [`F0_cross_cutting/`](F0_cross_cutting/) | reviews, shared-infrastructure specifications, depth-separation analysis |

Every feature count above is a **total across all 32 experimental units**, not a per-unit
figure — the totals are the sum over the units, and a single unit's pool holds roughly 40 to 180
features. The per-unit breakdown is in
[`F9_final_vectors_and_comparison/outputs/tables/`](F9_final_vectors_and_comparison/outputs/tables/).

Start with
[`F9_final_vectors_and_comparison/documentation/FEATURE_ENGINEERING_RESEARCH.md`](F9_final_vectors_and_comparison/documentation/FEATURE_ENGINEERING_RESEARCH.md)
— the complete methodological and empirical record. Its quantities are generated from the
artefacts here, not transcribed, and `F9.../implementation/a08_verify.py` re-checks 67 of
them against the tables and the tables against each other.

## Three things to know before using these datasets

**1. F7 and F8 received identical pools.** The pool entering LLM SELECT and the pool
entering hybrid selection are set-identical, name for name, in 32 of 32 units. One copy is
stored, in `F6_candidate_pools/outputs/`. Any comparison of the two selectors is therefore a
comparison of *selection behaviour on the same input*, which is what makes it interpretable.

**2. The F7 and F8 matrices are Development-only.** They contain development rows and carry
**no `split` column**. The classical F4 matrices carry both partitions and a `split` column.
Recover the split for F7/F8 by joining
`F1_population_and_targets/outputs/s11_split.parquet` on `research_id`. Test materialisation for
these two arms remains outstanding; do not treat them as complete Test-ready datasets.

**3. Retention is not performance.** No model has been trained in this stage. Feature
retention, statistical relevance and LLM-assessed usefulness are **not** evidence that one
approach predicts better than another. The comparative findings in F9 are about selection
behaviour, and are written to be read that way.

## Counting units differ between arms

| arm | selected variables | encoded columns |
|---|---:|---:|
| classical | 2,039 | 2,165 |
| LLM SELECT | 2,246 | 2,246 (24 categoricals left unencoded) |
| hybrid | 2,093 | 2,294 |

Classical and hybrid one-hot encode after selection; LLM SELECT does not. **Selected
variables is the only unit comparable across all three arms.** Comparing column counts will
mislead.
