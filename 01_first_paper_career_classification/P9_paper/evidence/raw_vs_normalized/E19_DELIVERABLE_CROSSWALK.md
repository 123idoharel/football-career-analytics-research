# E19 deliverable-name crosswalk

**Documentation only.** This file renames nothing, copies nothing and computes nothing. It
reconciles the deliverable names anticipated by `EXECUTION_FROM_POOLS.md` E19 items 12-13 with
the actual final E19 outputs, so that compliance against the execution protocol can be checked
without opening every file.

The planned names were written into the execution document before any result existed. The
delivered package uses the `TABLE_J*` naming required by PLAN §20 (Table J is the single
registered H3 output) inside the directory `research/academic_research/E19_RAW_VS_NORMALIZED/`.
No scientific file was renamed or duplicated to imitate a planned filename: the planned name is
satisfied by the file that actually carries the planned content.

Status vocabulary:

| Status | Meaning |
|:---|:---|
| `EXACT` | the delivered file has the planned name and the planned content |
| `RENAMED_EQUIVALENT` | same content and same granularity, different filename |
| `SUPERSET` | every planned column/quantity is present, and the delivered file(s) carry more |

---

## 1. Container

| Planned | Actual | Status | Explanation | Verdict |
|:---|:---|:---|:---|:---|
| `H3_OUTPUT/` | `research/academic_research/E19_RAW_VS_NORMALIZED/` | `RENAMED_EQUIVALENT` | One canonical output directory, outside both representation freezes, as required by E19 item 12. It additionally holds `E19_ARTICLE_MASTER.md`, a `figures/` set, an `audit/` gate set, a `provenance/` seal and a `supplementary/` H2B directory, none of which the planned layout named. | **PASS** |

---

## 2. The thirteen named deliverables

| # | Planned name | Actual file(s) | Actual path | Status | Explanation | Verdict |
|:--|:---|:---|:---|:---|:---|:---|
| 1 | `H3_INPUT_VERIFICATION.json` — the six gates, each with its verdict and observed values | `PRE_E19_GATES.csv` · `PRE_E19_GATE_REPORT.md` | `audit/PRE_E19_GATES.csv`, `PRE_E19_GATE_REPORT.md` | `SUPERSET` | The planned six pre-read gates are all present and are gates G01-G04 (frozen-set integrity), G05-G08 (schema and keys), G09-G18 (paired design) and G26-G30 (harmonization). The delivered gate set runs to **38 PASS / 0 FAIL / 2 NOTE** over 32 numbered gates, each with its verdict and its observed values, in CSV plus a narrative report. CSV rather than JSON, because the gate set is tabular. | **PASS** |
| 2 | `matched_cells.csv` — `dataset_id, algorithm, metric, route, value_raw, value_normalized, delta, sign` | `TABLE_J1_coprimary_matched_cells.csv` (128 rows = 64 cells × 2 co-primary metrics) | `tables/TABLE_J1_coprimary_matched_cells.csv` | `SUPERSET` | Carries every planned column under the project's canonical names (`metric_route`, `raw`, `normalized`, `delta`, `sign`) and adds `display_name`, `position`, `horizon`, `scope`, `class`, `direction_definition`, `raw_source`, `normalized_source`, `crosswalk_mapping`. | **PASS** |
| 3 | `overall_horizon_comparison.csv` — `horizon, algorithm, metric, route, value_raw, value_normalized, baseline_raw, baseline_normalized, delta, sign` | `TABLE_J2_coprimary_overall_horizon.csv` (64 rows) · `TABLE_J2b_ap_baseline_and_lift.csv` | `tables/TABLE_J2_coprimary_overall_horizon.csv`, `tables/TABLE_J2b_ap_baseline_and_lift.csv` | `SUPERSET` | J2 carries horizon, algorithm, metric, `metric_route`, `raw`, `normalized`, `delta`, `sign` for all four routes including both AP baselines, which appear in J2 as their own canonical metric rows and in J2b with the per-cell baseline, the AP-above-baseline lift and the exact RAW-vs-NORMALIZED baseline difference (max 3.6e-13, identical in 16/16). Splitting the baseline into J2b keeps one metric per row, as the canonical long schema requires. | **PASS** |
| 4 | `coprimary_disagreement.csv` — `level, key, dir_roc_auc, dir_ap, disagree` | `TABLE_J4_coprimary_agreement_cells.csv` (64 rows) · `TABLE_J4b_coprimary_agreement_overall.csv` (16 rows) | `tables/TABLE_J4_coprimary_agreement_cells.csv`, `tables/TABLE_J4b_coprimary_agreement_overall.csv` | `SUPERSET` | The planned single file is split by `level` into the two registered levels, which is what `level` encoded. `key` is `dataset_id` plus `position`/`horizon`/`algorithm`; `dir_roc_auc`/`dir_ap` are `sign_roc_auc`/`sign_average_precision`; `disagree` is the `agreement` column, which names the outcome (`both favour NORMALIZED` / `both favour RAW` / `metrics disagree`) rather than only flagging it. Both files also publish the signed deltas themselves. | **PASS** |
| 5 | `position_comparison.csv` — `position, horizon, algorithm, metric, delta, sign` | `TABLE_J1_coprimary_matched_cells.csv` (row level) · `TABLE_J3_delta_summaries.csv` (the `position` and `position_horizon` groupings) | `tables/TABLE_J1_coprimary_matched_cells.csv`, `tables/TABLE_J3_delta_summaries.csv` | `SUPERSET` | J1 already carries exactly the planned six columns for every position × horizon × algorithm × metric row, so no separate per-position extract was needed; J3 adds the aggregated per-position and per-position×horizon summaries for both co-primary metrics. | **PASS** |
| 6 | `cv_comparison.csv` — `dataset_id, algorithm, metric, class, mean_raw, sd_raw, mean_normalized, sd_normalized, delta, sign` | `TABLE_J6_cv_comparison.csv` (192 rows) · `TABLE_J6b_cv_delta_summaries.csv` · `TABLE_J7_cv_vs_test_agreement.csv` | `tables/TABLE_J6_cv_comparison.csv`, `tables/TABLE_J6b_cv_delta_summaries.csv`, `tables/TABLE_J7_cv_vs_test_agreement.csv` | `SUPERSET` | J6 carries every planned column as `raw_cv_mean`, `raw_cv_sd`, `normalized_cv_mean`, `normalized_cv_sd`, `delta_cv_mean`, `sign`, and adds `delta_cv_sd`. J7 adds the CV-versus-TEST sign-agreement comparison, which the two estimators are never combined in. | **PASS** |
| 7 | `feature_set_overlap.csv` — `dataset_id, n_raw, n_normalized, n_intersection, jaccard, unique_to_raw, unique_to_normalized, family_composition_raw, family_composition_normalized` | `TABLE_J11_feature_set_overlap.csv` (16 rows) · `TABLE_J11b_feature_unique_lists.csv` · `TABLE_J11c_feature_overlap_by_group.csv` · `TABLE_J11d_family_composition_of_final_sets.csv` · `TABLE_J11e_family_composition_totals.csv` | `tables/TABLE_J11*.csv` | `SUPERSET` | J11 carries the planned counts, `jaccard`, and the unique-feature lists in `raw_only_features` / `normalized_only_features`. The two planned `family_composition_*` columns are published as their own normalised tables (J11d per dataset, J11e as totals) instead of as packed strings inside one cell, so the family composition is machine-readable. J11b gives the exact one-arm-only selections and J11c the summaries by position, horizon and family. | **PASS** |
| 8 | `configuration_agreement.csv` — `dataset_id, config_raw, config_normalized, hyperparams_agree, imbalance_arm_agree` | `TABLE_J14_configuration_comparison.csv` (64 rows) | `tables/TABLE_J14_configuration_comparison.csv` | `SUPERSET` | Carries `config_id_raw`/`config_id_nrm`, `same_hyperparameters`, `same_imbalance_arm` and `same_config_id`, and adds the grid position, the imbalance arm, the full hyperparameter strings, the inner score and its delta, the tie counts, the tie-break flag, the selected-feature counts and `feature_set_sha_identical` for both arms. | **PASS** |
| 9 | `shap_rank_correlation.csv` — `position, horizon, algorithm, n_common_eligible, spearman_rho, p_value, top3_overlap, top5_overlap` | `TABLE_J15_shap_cell_agreement.csv` (48 rows) | `tables/TABLE_J15_shap_cell_agreement.csv` | `SUPERSET` | Carries every planned column as `n_shared_eligible`, `spearman_rho_of_rank_percentiles`, `spearman_p_descriptive`, `top3_overlap`, `top5_overlap`, and adds the Jaccard forms, both arms' Top-3 lists, both rank-1 features, `rank1_identical` and `comparison_basis`. The `p_value` column is named `spearman_p_descriptive` to make explicit that it is descriptive and is not an inferential representation test. | **PASS** |
| 10 | `error_pattern_comparison.csv` — `dataset_id, algorithm, shape, n_raw, n_normalized, n_both, only_raw, only_normalized` | `TABLE_J29_extreme_error_shapes.csv` (192 rows) · `TABLE_J29b_extreme_error_shapes_by_group.csv` · `TABLE_J30_error_transitions_by_cell.csv` · `TABLE_J31_player_level_error_transitions.csv` · `TABLE_J31b_error_transitions_by_group.csv` · `TABLE_J32_recurring_hard_cases.csv` · `TABLE_J32b_players_whose_error_status_changes.csv` | `tables/TABLE_J29*.csv`, `tables/TABLE_J30*.csv`, `tables/TABLE_J31*.csv`, `tables/TABLE_J32*.csv` | `SUPERSET` | J29 carries `dataset_id`, `algorithm`, `shape`, `n_cases_raw`, `n_cases_nrm` plus the realized test size and percentage in each arm and `n_test_identical`. The planned `n_both` / `only_raw` / `only_normalized` decomposition is delivered at the level where it is actually identifiable — the player — because the frozen E16 artefacts are a case table rather than a joinable per-case key set: J30 gives `correct_in_both`, `raw_wrong_normalized_correct`, `raw_correct_normalized_wrong`, `wrong_in_both_same_predicted_class` and `wrong_in_both_different_predicted_class` per cell, and J31 gives the 2,048 individual transitions. This is a stronger decomposition than the planned one, derived from the two arms' frozen sealed-TEST prediction files with `y_true` asserted identical. | **PASS** |
| 11 | `h3_descriptive_summary.csv` — `metric, set (64_cells \| 16_overall), mean_delta, median_delta, n_positive, prop_positive, direction_consistent_across_algorithms` | `TABLE_J3_delta_summaries.csv` (85 rows) · `TABLE_J5_direction_consistency.csv` (16 rows) · `E19_H3_VERDICT.json` | `tables/TABLE_J3_delta_summaries.csv`, `tables/TABLE_J5_direction_consistency.csv`, `audit/E19_H3_VERDICT.json` | `SUPERSET` | J3 carries `comparison_set` (the planned `set`), `metric`, `mean_delta`, `median_delta`, `n_positive`, `proportion_positive`, and adds `grouping`, `group_value`, `sd_delta`, `min_delta`, `max_delta`, `n_zero` and `n_negative` for all 85 pre-registered summary levels. The planned `direction_consistent_across_algorithms` column is J5's `all_four_agree`, which it publishes together with the per-algorithm sign string for each of the 8 horizon × metric combinations. The verdict JSON records the label and the operationalisation. | **PASS** |
| 12 | `tables/TABLE_J_representation_comparison.csv` | `TABLE_J_representation_comparison.csv` (61 levels) | `tables/TABLE_J_representation_comparison.csv` | `EXACT` | Same path and same filename. Covers every level of PLAN §19.3 with the §19.4 descriptive summaries for both co-primary metrics, each row carrying tier, metric identity, route, source stage, n, mean/median/min/max delta, counts, proportion positive, direction definition and the detail table it resolves to. | **PASS** |
| 13 | `H3_FINDINGS.md` | `E19_FINDINGS.md` · `E19_ARTICLE_MASTER.md` | `E19_FINDINGS.md`, `E19_ARTICLE_MASTER.md` | `RENAMED_EQUIVALENT` | `E19_FINDINGS.md` is the findings document the planned name refers to, renamed only for prefix consistency with the rest of the stage's outputs. `E19_ARTICLE_MASTER.md` is the self-contained manuscript-ready master that additionally carries the methods, the full numerical appendices, the limitations and the provenance map. | **PASS** |

---

## 3. Deliverables not named in the planned layout

Present in the delivered package and additional to the planned list, so they create no gap:

| Item | Path | Why it exists |
|:---|:---|:---|
| Article master | `E19_ARTICLE_MASTER.md` | the self-contained joint master, so the paper can be written without reopening the analysis |
| Methods | `E19_METHODS.md` | the read-only comparison methodology, separated for the manuscript's Methods section |
| Validation report | `E19_VALIDATION_REPORT.md` · `audit/E19_VALIDATION.csv` · `audit/E19_VALIDATION.json` | the 20 post-execution PASS/FAIL gates (20 PASS / 0 FAIL) |
| Long table | `data/E19_COMPARISON_LONG.csv` (1,152 paired rows) · `data/E19_player_level_transitions_all.csv` | every paired delta in one machine-readable place |
| Figures | `figures/J1`-`J10` `.png` · `provenance/FIGURE_PROVENANCE.csv` | each figure traced to the machine-readable table it is drawn from |
| Seal | `provenance/E19_ARTEFACT_MANIFEST.csv` · `provenance/E19_FROZEN.txt` · `provenance/E19_PROVENANCE_SEALED.json` | the authoritative H3 result set sealed under the project's integrity convention |
| H2B supplementary | `supplementary/H2B_S1`-`S3` `.csv` · `supplementary/H2B_SUPPLEMENTARY_SUMMARY.json` | the paired H2B comparison the frozen spec places **after** E19, labelled on every row as outside the pre-registered H3 decision rule |
| Scripts | `scripts/` (16 files) | the exact read-only scripts that produced the package |

---

## 4. Verdict

**All 13 named planned deliverables plus the planned container are represented in the actual
final E19 package: 1 `EXACT`, 2 `RENAMED_EQUIVALENT`, 11 `SUPERSET`, 0 missing, 0 FAIL.**

Every planned column or quantity is present somewhere in the delivered package, under the
project's canonical column names. No planned deliverable is absent, and no scientific file was
renamed or duplicated in order to match a planned filename.
