# E18 — Freeze the RAW result set

**Status:** ACCEPTED AND FROZEN for downstream use · **Audit:** PASS (27 assertions, 0 failed) · **Outputs:** 256 files

Assembly-only stage: artefacts are collected, verified and hashed; nothing is computed from data.

## 1. Purpose

Assemble, verify and freeze the complete RAW result set. After FROZEN.txt exists, RAW is immutable.

## 2. Exact inputs

- Every output of E01-E17, plus the E00 run identity and environment lock.

## 3. Procedure actually executed

**(a) Assembly.** `results/` built from scratch: tables, figures, predictions, shap, feature_sets, configurations, audit, findings. 10 of the 11 PLAN 20 tables - all except **Table J**, verified ABSENT. Figures: E2 x3, E3 x2, F x12, H2, I.

**(b) `results_long.csv`.** The 16-column canonical schema in fixed order, 17864 rows. Every `step`, `scope`, `class` and `metric_route` value asserted against the frozen vocabularies; every row carries `representation_id = RAW` and `schema_version = 1.0`; E17 rows carry `CV_AGGREGATE` / `macro` / `13.1`; every E10 FINAL row carries its `config_id` and `feature_set_sha`.

**(c) Two non-circular hashes.** The manifest binds each file content; `root_sha256` binds set membership, over `path NUL size NUL sha256 LF` in manifest row order. `FROZEN.txt` is written last and contributes to neither.

**(d) E19 self-sufficiency.** Every input E19 reads asserted present inside `results/`.

**Staleness, properly posed.** Every collected copy byte-identical to its source (247 of 247 by digest), and every stage audit postdating the artefacts that stage consumed.

## 4. Audit and gate results

| # | Assertion | Verdict | Detail |
|---:|---|---|---|
| 1 | representation identity is RAW, read from RUN_IDENTITY.json | **PASS** | RAW (unadjusted representation) |
| 2 | every PLAN 20 table is present except Table J (which is E19) | **PASS** | 10 tables: ['TABLE_A', 'TABLE_B2_selection_stability', 'TABLE_B_final_feature_sets', 'TABLE_C_cv_performance', 'TABLE_D2_overall_horizon_per |
| 3 | Table J is ABSENT, as it must be before E19 | **PASS** | no Table J in the RAW freeze |
| 4 | every PLAN 20 figure group is present: E2 (x3), E3, F, H2, I | **PASS** | {"E2": 3, "E3": 2, "F": 12, "H2": 1, "I": 1} |
| 5 | the 64 per-cell test predictions and the 16 pooled horizon predictions are present | **PASS** | 64 per-cell + 16 pooled |
| 6 | SHAP importances, registry, audits, the rank perspectives, the five family summaries and all 48 raw value arrays are present | **PASS** | 13 shap files + 48 raw arrays |
| 7 | feature-selection artefacts present: final sets, provenance, correlation decisions, checksums, ANOVA, stability | **PASS** | 10 files |
| 8 | configurations present: final configs, fold winners, cv_plan, SMOTE plan, both fold layers, both inner split sets, split manifest | **PASS** | 10 files |
| 9 | audit artefacts present: ASSERT 10-A..D, the cross-position guard log, AUDIT 09-A, the write-once log, both SHAP audits, the macro cross-check, all four undefined registers, the E06 machinery tests, the E05 hashes, the E03 fingerprints and every stage audit | **PASS** | 51 audit files |
| 10 | results_long.csv written with the 16-column canonical schema in fixed order | **PASS** | 17864 rows, 16 columns |
| 11 | every step value is drawn from the frozen vocabulary | **PASS** | ['E09', 'E10', 'E11', 'E12', 'E13', 'E17'] |
| 12 | every scope value is drawn from the frozen vocabulary | **PASS** | ['CV_AGGREGATE', 'FINAL', 'OVERALL', 'fold_01', 'fold_02', 'fold_03'] |
| 13 | every class value is drawn from the frozen vocabulary | **PASS** | ['Elite', 'Regular', 'Superstar', 'macro'] |
| 14 | every metric_route value is drawn from the frozen vocabulary | **PASS** | ['13.1', '13.2.1', '13.2.2', '13.2.3'] |
| 15 | every row carries representation_id = RAW and schema_version = 1.0 | **PASS** | all 17864 rows |
| 16 | E17 rows carry scope CV_AGGREGATE, class macro and route 13.1 | **PASS** | 96 E17 rows |
| 17 | all 16 datasets appear in every per-dataset record type | **PASS** | E09/E10/E12 each cover 16 datasets |
| 18 | traceability: every E10 FINAL row carries its config_id and feature_set_sha | **PASS** | 1344 E10 rows |
| 19 | findings/EXPERIMENT_SUMMARY.md written BEFORE the manifest, so it is itself hashed | **PASS** | present |
| 20 | the manifest holds one row per file, sorted byte-wise on path, excluding FROZEN.txt and itself | **PASS** | 249 artefacts |
| 21 | every artefact has a recorded producing step | **PASS** | 18 distinct steps |
| 22 | root_sha256 binds the SET MEMBERSHIP; the manifest binds each file CONTENT - two distinct, non-circular quantities | **PASS** | 6e6dd9e29b346260eedfed20... |
| 23 | every input E19 reads exists INSIDE results/ - no file from elsewhere in the workspace is needed | **PASS** | 13 required inputs all present |
| 24 | results_long.csv is the join key for E19 and carries both representations schema | **PASS** | representation_id + step + dataset_id + algorithm + scope + metric + class |
| 25 | every collected artefact is byte-identical to its source - no stale, truncated or partial copy | **PASS** | 247 of 247 copies verified by digest |
| 26 | every stage audit postdates the artefacts that stage consumed - the real dependency ordering holds | **PASS** | E11..E17 all ordered after their inputs |
| 27 | every PASS condition held before FROZEN.txt was written | **PASS** | FROZEN.txt is written LAST and only on a clean run |

## 5. Output inventory

256 files, each with its SHA-256 recorded in `audit/E18_OUTPUT_INVENTORY.csv`.

| Path | Bytes |
|---|---:|
| `audit/E18_AUDIT.csv` | 3669 |
| `audit/E18_AUDIT.json` | 6199 |
| `audit/E18_OUTPUT_INVENTORY.csv` | 28677 |
| `audit/PAPER_COMPLETENESS_AUDIT.csv` | 4414 |
| `audit/PAPER_COMPLETENESS_AUDIT.json` | 10331 |
| `results/ARTEFACT_MANIFEST.csv` | 27346 |
| `results/FROZEN.txt` | 497 |
| `results/RUN_IDENTITY.json` | 431 |
| `results/audit/DOC_RECONCILIATION_E00_E09.json` | 10226 |
| `results/audit/E08_AUDIT.json` | 6243 |
| `results/audit/E09_RECONCILIATION.json` | 2227 |
| `results/audit/E10_DOC_RECONCILIATION.json` | 9051 |
| `results/audit/E10_GATE_PROVENANCE.json` | 6443 |
| `results/audit/E10_INFRASTRUCTURE.json` | 7201 |
| `results/audit/E10_POSTTEST_VERIFICATION.json` | 29409 |
| `results/audit/E10_PRETEST_GATE.json` | 4576 |
| `results/audit/FINAL_CONSISTENCY_SWEEP.json` | 7780 |
| `results/audit/INCIDENTS.json` | 38019 |
| `results/audit/INFRASTRUCTURE_EVENTS.json` | 19760 |
| `results/audit/MACHINERY_PROVENANCE.json` | 2434 |
| `results/audit/assert_10A_10D.csv` | 6310 |
| `results/audit/assignment_hashes.txt` | 400 |
| `results/audit/audit_09A.csv` | 10658 |
| `results/audit/cohort_change_by_dataset.csv` | 324 |
| `results/audit/cohort_target_fingerprints.csv` | 1289 |
| `results/audit/cross_position_guard_test.log` | 443 |
| `results/audit/family_map_validation.log` | 449 |
| `results/audit/fingerprint_exchange.md` | 2990 |
| `results/audit/hash_exchange.md` | 1549 |
| `results/audit/leakage_mutation_test.log` | 632 |
| `results/audit/macro_crosscheck.csv` | 22482 |
| `results/audit/mlp_determinism_check.json` | 312 |
| `results/audit/package_fingerprint.txt` | 78 |
| `results/audit/pipelines_built.json` | 611 |
| `results/audit/probability_integrity_e08.csv` | 55264 |
| `results/audit/selector_unit_tests.log` | 544 |
| `results/audit/shap_additivity_audit.csv` | 3140 |
| `results/audit/shap_feature_name_audit.csv` | 1807 |
| `results/audit/stage_audits/E11_AUDIT.csv` | 1299 |
| `results/audit/stage_audits/E11_AUDIT.json` | 2579 |
| `results/audit/stage_audits/E12_AUDIT.csv` | 1536 |
| `results/audit/stage_audits/E12_AUDIT.json` | 2991 |
| `results/audit/stage_audits/E13_AUDIT.csv` | 2004 |
| `results/audit/stage_audits/E13_AUDIT.json` | 3640 |
| `results/audit/stage_audits/E14_AUDIT.csv` | 1963 |
| `results/audit/stage_audits/E14_AUDIT.json` | 3621 |
| `results/audit/stage_audits/E15_AUDIT.csv` | 2761 |
| `results/audit/stage_audits/E15_AUDIT.json` | 4846 |
| `results/audit/stage_audits/E16_AUDIT.csv` | 1585 |
| `results/audit/stage_audits/E16_AUDIT.json` | 3046 |
| `results/audit/stage_audits/E17_AUDIT.csv` | 1554 |
| `results/audit/stage_audits/E17_AUDIT.json` | 2959 |
| `results/audit/test_evaluation_log.csv` | 7361 |
| `results/audit/transform_invariance.log` | 666 |
| `results/audit/undefined_metric_folds_e08.csv` | 52 |
| `results/audit/undefined_metric_folds_e09.csv` | 66 |
| `results/audit/undefined_metric_folds_e10.csv` | 41 |
| `results/audit/undefined_metric_overall_e11.csv` | 47 |
| `results/audit/weight_routing_tests.log` | 1676 |
| `results/configurations/INNER_SPLITS_CV.csv` | 2252423 |
| `results/configurations/INNER_SPLIT_FINAL.csv` | 186605 |
| `results/configurations/OUTER_FOLDS.csv` | 2519409 |
| `results/configurations/SPLIT_MANIFEST.csv` | 328880 |
| `results/configurations/cell_provenance.csv` | 88135 |
| `results/configurations/cv_plan.csv` | 764 |
| `results/configurations/final_configurations.csv` | 15286 |
| `results/configurations/fold_support.csv` | 22086 |
| `results/configurations/fold_winners.csv` | 181044 |
| `results/configurations/smote_neighborhood.csv` | 901 |
| `results/environment_lock.json` | 1071 |
| `results/feature_sets/anova_scores.csv` | 36691 |
| `results/feature_sets/anova_selectivity_summary.csv` | 1443 |
| `results/feature_sets/correlation_decisions.csv` | 2400 |
| `results/feature_sets/feature_selection_provenance.csv` | 33321 |
| `results/feature_sets/feature_selection_stability.csv` | 40672 |
| `results/feature_sets/feature_selection_stability_by_algorithm.csv` | 101686 |
| `results/feature_sets/feature_set_checksums.txt` | 1549 |
| `results/feature_sets/final_feature_sets.csv` | 16507 |
| `results/feature_sets/final_feature_sets.json` | 14180 |
| `results/feature_sets/unscoreable_features.csv` | 26 |
| … 176 more | |

## 6. Numerical findings

**RAW is frozen.** `FROZEN.txt`:

```
utc                 2026-10-10T23:50:31Z
representation_id   RAW
representation_label unadjusted representation
researcher          Ido Harel
n_artefacts         249
root_sha256         6e6dd9e29b346260eedfed201fcebce6795afaa3a13835d36f0fe66bee41a485
schema_version      1.0
results_long_rows   17864

This result set is IMMUTABLE. Table J and every joint-representation
result remain unavailable until the NORMALIZED representation
independently reaches E18 and is frozen; only then may E19 run.
```

**249 artefacts** hashed in `ARTEFACT_MANIFEST.csv`, by producing step:

| Step | artefacts |
|---|---:|
| E00 | 2 |
| E00-E18 | 5 |
| E03 | 3 |
| E04 | 2 |
| E05 | 8 |
| E06 | 6 |
| E07 | 10 |
| E08 | 5 |
| E09 | 7 |
| E10 | 74 |
| E11 | 22 |
| E12 | 5 |
| E13 | 8 |
| E14 | 68 |
| E15 | 14 |
| E16 | 4 |
| E17 | 4 |
| E18 | 2 |

**`results_long.csv`: 17864 rows**, by step:

| Step | rows | scope values |
|---|---:|---|
| E09 | 15456 | CV_AGGREGATE, fold_01, fold_02, fold_03 and more |
| E10 | 1344 | FINAL |
| E11 | 320 | OVERALL |
| E12 | 480 | FINAL, OVERALL |
| E13 | 168 | FINAL, OVERALL |
| E17 | 96 | CV_AGGREGATE |

**Paper completeness: 52 requirements verified, 0 missing.** Each was checked by opening the artefact and inspecting its shape.

**Independently re-verified** by `scripts/verify_freeze.py`, which recomputes every digest and the root hash from the manifest alone without trusting any value E18 reported: 249 artefacts, 0 content mismatches, 0 size mismatches, root hash match, membership set exactly equal, Table J and `H3_FINDINGS.md` correctly absent.

## 7. Anomalies and undefined cases

- None.

## 8. Deviations from the frozen plan

- **Two corrections to my own verification code, both recorded.** (1) The first staleness check compared collected mtimes against the newest stage audit - incoherent, since `shutil.copy2` preserves source mtimes and an E07 artefact is not stale because E16 ran later; it failed 245 of 249. Replaced by digest-faithfulness plus dependency ordering. (2) The assembly was **re-run once** after the freeze, because the first pass had collected `E10_DOC_RECONCILIATION.json` before I corrected a check inside it, leaving a superseded audit copy inside the frozen set. Re-assembling is collection-only - no result was recomputed - and the alternative was freezing a stale audit artefact. The root hash changed accordingly and the set was re-verified. Both **A**.

## 9. Acceptance

**E18 is ACCEPTED and frozen for downstream use.** **Nothing.** RAW is immutable. E19 is blocked until NORMALIZED independently reaches E18 and is frozen.

