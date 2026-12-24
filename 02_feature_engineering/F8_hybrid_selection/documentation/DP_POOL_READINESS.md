# Destination performance - candidate pool readiness

Verified 2026-12-24. **No selection has been run, and none may be: the classical statistical selection methodology for destination performance has not been approved.** Nothing in this document proposes one, and no representation decision has been taken for any categorical or datetime candidate - those inventories are *recorded* below so that an approved methodology has them to hand, not resolved.

This is a statement about the eight candidate vectors **as they entered LLM SELECT**: the approved original predictors combined with the materialised MALMAS-generated features, after duplicate removal, before any selection. LLM SELECT's own scores, rankings and chosen vectors are recorded here only to show that these pools are its *input*.

Pools located at `stage_03_advanced/outputs/selection/llm_select/data/dp/<unit>/` (read-only). Everything written for this verification is under `hybrid/out/dp/`.

---

## 1. Composition

| unit | rows | players | rows_per_player | orig | gen | candidates | duplicates_removed | llm_select_chose |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GK_s | 1150 | 1127 | 1.02 | 35 | 45 | 80 | 18 | 63 |
| GK_m | 3461 | 2082 | 1.662 | 41 | 18 | 59 | 5 | 43 |
| DEF_s | 5807 | 5749 | 1.01 | 86 | 29 | 115 | 7 | 65 |
| DEF_m | 21763 | 12365 | 1.76 | 92 | 86 | 178 | 33 | 108 |
| MID_s | 4546 | 4503 | 1.01 | 86 | 17 | 103 | 10 | 75 |
| MID_m | 17006 | 10467 | 1.625 | 92 | 74 | 166 | 32 | 109 |
| FWD_s | 4507 | 4453 | 1.012 | 83 | 35 | 118 | 17 | 70 |
| FWD_m | 15842 | 9345 | 1.695 | 89 | 59 | 148 | 19 | 94 |

**Totals: 967 candidates = 604 original (Configuration B) + 363 generated**, after removing 141 duplicates.

`llm_select_chose` is shown only to confirm these are pre-selection pools: every unit's pool is strictly larger than what LLM SELECT retained from it.

## 2. Reconciliation against MALMAS

| unit | gen | duplicates_removed | registry_generated | malmas_parquet_generated | provenance_rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| GK_s | 45 | 18 | 63 | 63 | 63 |
| GK_m | 18 | 5 | 23 | 23 | 23 |
| DEF_s | 29 | 7 | 36 | 36 | 36 |
| DEF_m | 86 | 33 | 119 | 119 | 119 |
| MID_s | 17 | 10 | 27 | 27 | 27 |
| MID_m | 74 | 32 | 106 | 106 | 106 |
| FWD_s | 35 | 17 | 52 | 52 | 52 |
| FWD_m | 59 | 19 | 78 | 78 | 78 |

Two identities hold exactly in all eight units:

* The registry's generated count equals the count recounted from `features.parquet` and the provenance row count - **504** in total, verified from the parquet files rather than taken from the registry.
* `gen` + `duplicates_removed` = `registry_generated` in every unit. Every duplicate removed was therefore a **generated** column, and no original was dropped during duplicate removal: all 604 Configuration B originals survive into the pools.

## 3. Definitions

Every one of the 967 candidates carries a definition, and **none** falls back to a generic description.

| unit | candidates | described | undescribed | generic_descriptions |
| --- | ---: | ---: | ---: | ---: |
| GK_s | 80 | 80 | 0 | 0 |
| GK_m | 59 | 59 | 0 | 0 |
| DEF_s | 115 | 115 | 0 | 0 |
| DEF_m | 178 | 178 | 0 | 0 |
| MID_s | 103 | 103 | 0 | 0 |
| MID_m | 166 | 166 | 0 | 0 |
| FWD_s | 118 | 118 | 0 | 0 |
| FWD_m | 148 | 148 | 0 | 0 |

The full text is preserved in `hybrid/out/dp/DP_DEFINITIONS.csv`, with the source of each (run provenance, metric dictionary, or authored context).

## 4. Computed values

| unit | numeric | datetime | non_numeric | all_nan | constant | below_50pct_coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GK_s | 70 | 0 | 10 | 0 | 0 | 1 |
| GK_m | 56 | 2 | 1 | 0 | 0 | 3 |
| DEF_s | 113 | 0 | 2 | 0 | 0 | 0 |
| DEF_m | 174 | 2 | 2 | 0 | 0 | 2 |
| MID_s | 98 | 0 | 5 | 0 | 0 | 0 |
| MID_m | 162 | 2 | 2 | 0 | 0 | 3 |
| FWD_s | 116 | 0 | 2 | 0 | 0 | 1 |
| FWD_m | 143 | 2 | 3 | 0 | 0 | 4 |

No candidate is all-NaN and none is constant, in any unit. 14 candidate columns fall below 50% coverage; they are listed with their coverage in `DP_LOW_COVERAGE.csv` and are structural "not applicable" cases - no prior paid transfer, no penalties taken, no injuries recorded - rather than data faults.

## 5. Target alignment

| unit | identity | key_unique | targets | target_min_completeness | targets_aligned | leakage_candidates |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| GK_s | obs_id;pid | True | 6 | 1.0 | True | 0 |
| GK_m | obs_id;pid | True | 6 | 0.997977 | True | 0 |
| DEF_s | obs_id;pid | True | 10 | 0.999828 | True | 0 |
| DEF_m | obs_id;pid | True | 10 | 1.0 | True | 0 |
| MID_s | obs_id;pid | True | 10 | 1.0 | True | 0 |
| MID_m | obs_id;pid | True | 10 | 0.999941 | True | 0 |
| FWD_s | obs_id;pid | True | 10 | 0.999334 | True | 0 |
| FWD_m | obs_id;pid | True | 10 | 0.999684 | True | 0 |

All eight units are keyed by `obs_id` (with `pid` carried alongside), and the key is unique in every unit - unlike the classification objectives, where classification B is keyed by `pid`+`depth` and classification A / DEF / single by `pid` alone. Candidate rows and target rows align positionally in all eight. Goalkeeper units carry **6** targets and outfield units **10**. Targets are essentially complete: the worst completeness in any unit is 0.9980. No candidate is a target column or a prohibited destination-outcome column.

## 6. Development and Test

| unit | source_rows | development | test | materialised | pool_equals_development |
| --- | ---: | ---: | ---: | ---: | ---: |
| GK_s | 1416 | 1150 | 266 | 1150 | True |
| GK_m | 4364 | 3461 | 903 | 3461 | True |
| DEF_s | 7274 | 5807 | 1467 | 5807 | True |
| DEF_m | 27337 | 21763 | 5574 | 21763 | True |
| MID_s | 5730 | 4546 | 1184 | 4546 | True |
| MID_m | 21312 | 17006 | 4306 | 17006 | True |
| FWD_s | 5671 | 4507 | 1164 | 4507 | True |
| FWD_m | 19798 | 15842 | 3956 | 15842 | True |

The pools are **exactly** the Development rows in all eight units. **18,820 Test rows carry no generated value**, the same position as the other three objectives. Whatever methodology is approved, selection must use Development only, and Test must afterwards be materialised by running the frozen feature definitions with development-fitted transformations.

## 7. Representation inventory - recorded, not decided

16 distinct non-numeric candidates and 2 distinct datetime candidates appear across the eight units. **No treatment is proposed here.** The approved treatments used for the other three objectives are not carried over, because the destination-performance methodology has not been approved and may differ.

| kind | feature | units | max_distinct | min_coverage |
| --- | --- | ---: | ---: | ---: |
| datetime | tm_prior_last_paid_date_s1 | 4 | 1222 | 0.2023 |
| datetime | tm_prior_max_fee_date_s1 | 4 | 1200 | 0.2023 |
| non-numeric | age_career_stage | 1 | 4 | 1.0 |
| non-numeric | age_career_stage_band | 1 | 3 | 0.9974 |
| non-numeric | age_development_stage_band | 1 | 3 | 0.9974 |
| non-numeric | foot | 8 | 4 | 0.9087 |
| non-numeric | injury_burden_band | 1 | 3 | 1.0 |
| non-numeric | keeper_height_band | 1 | 3 | 0.9235 |
| non-numeric | long_pass_length_band | 1 | 3 | 0.9957 |
| non-numeric | passing_directness_band | 1 | 3 | 0.9888 |
| non-numeric | passing_security_band | 1 | 4 | 0.9888 |
| non-numeric | playing_time_reliability_band | 1 | 3 | 1.0 |
| non-numeric | pos_primary | 3 | 16 | 1.0 |
| non-numeric | pos_primary_s1 | 3 | 23 | 0.9996 |
| non-numeric | position_by_destination_tier | 1 | 77 | 0.9997 |
| non-numeric | shot_stopping_over_expectation_band | 1 | 3 | 0.9957 |
| non-numeric | shots_against_workload_band | 1 | 3 | 0.9957 |
| non-numeric | sweeping_activity_band | 1 | 3 | 0.9957 |

Two cautions for whoever specifies the treatment. `foot` appears in all eight units and `pos_primary` / `pos_primary_s1` in three each; the remaining non-numeric candidates are band constructions local to a single unit, so a band name observed in one unit says nothing about its vocabulary in another - in the classification and market-value work a single name, `height_band`, turned out to cover two unrelated features with different level sets. Per-unit level inventories are in `DP_NON_NUMERIC.csv`.

## 8. Structural facts a methodology will have to confront

Recorded as observations, not as recommendations.

1. **A row is a transfer, not a player-season.** The unit of observation differs from every other objective in the study.
2. **The objective is multi-output** - 6 targets for goalkeepers, 10 for outfield - whereas classification has a single ordinal target and market value one continuous target at three horizons. A relevance rule stated for one target does not transfer unexamined.
3. **Repetition is low.** Single-history units average 1.01 rows per player and multi units 1.69, against the far heavier repetition in the market-value panel. Player-level grouping still applies, but the clustering is much weaker.
4. **Targets are essentially complete**, so there is no right-censoring problem of the kind the market-value forward horizons carry.
5. **The pools are data-rich.** DEF/multi is 21,763 rows against 178 candidates, 122 observations per candidate before any selection; the classification units are far thinner.
6. **`club_tier_d` carries the Club Tier retrospective limitation in its sharpest form** - the tier window contains the predicted season. It is present in the pools and is not repaired.

## 9. Verdict

| check | result |
| --- | --- |
| all pools present | PASS |
| candidates match csv | PASS |
| generated reconciles | PASS |
| originals complete | PASS |
| registry equals parquet | PASS |
| keys unique | PASS |
| every candidate described | PASS |
| no generic descriptions | PASS |
| no all nan | PASS |
| no constant | PASS |
| targets aligned | PASS |
| no leakage | PASS |

**All checks pass. The eight destination-performance candidate vectors are located, verified and ready.** No selection has been run and no methodology has been assumed. The stage awaits the approved destination-performance statistical selection methodology.

Artefacts, all under `hybrid/out/dp/`: `DP_POOL_INVENTORY.csv`, `DP_DEFINITIONS.csv`, `DP_NON_NUMERIC.csv`, `DP_LOW_COVERAGE.csv`, `DP_DEV_TEST.csv`, `DP_READINESS.json`.
