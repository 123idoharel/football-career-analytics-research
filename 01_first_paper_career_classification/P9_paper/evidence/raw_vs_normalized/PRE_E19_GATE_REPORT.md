# PRE-E19 GATE REPORT

**Date:** 2026-10-20 · **Stage:** E19 (RAW vs NORMALIZED / H3) · **Mode:** read-only

> **Rule applied:** if a mandatory gate fails, H3 is not partially executed. Execution proceeds
> only on a clean gate report.

## Verdict

| | |
|:---|:---|
| Gates evaluated | **40** |
| PASS | **38** |
| FAIL | **0** |
| NOTE (non-blocking, documented) | **2** |
| **Overall** | **PASS** |

RAW freeze root `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` — matches the expected current root.
NORMALIZED freeze root `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` — matches the expected current root.

## What the gates cover

1. **G01-G04 — frozen-set integrity.** Both freeze roots recomputed from the artefact manifests
   and compared with the expected values; every artefact digest re-verified
   (RAW 249/249, NORMALIZED 168/168, 0 mismatches).
2. **G05-G08 — schema and keys.** Identical 16-column canonical schema on both sides; a single
   `representation_id` per arm; zero duplicate scientific keys; `FROZEN.txt` row counts agree
   with what is actually on disk.
3. **G09-G18 — the paired design.** E03 fingerprints, the feature-package hash, the five E05
   structural hashes, the split manifest, the label assignment, the class counts, cohort and
   TEST membership, the outer folds, both inner split sets, the K plan and the SMOTE
   k-neighbours plan — every one identical across the two arms on every scientific field.
4. **G19-G25 — E19 completeness.** All 64 matched co-primary cells on both sides; all 16
   overall-horizon quantities for each of the four E11 mappings with zero fan-out; the complete
   secondary and per-class grids; the complete CV grid; identical E09 and E10 key sets.
5. **G26-G30 — harmonization.** Crosswalk shape, equivalence classes, zero ambiguous and zero
   unmatched mappings, the four pre-registered mappings, and a fresh read-only re-run of the
   harmonization validator.
6. **G31-G32 — containment.** No E19 or Table J artefact exists inside either freeze, and the
   E19 output directory lies outside both.

## Full gate table

| Gate | What it checks | Verdict | Evidence |
|:---|:---|:---:|:---|
| G01 | RAW frozen root matches the expected current root | PASS | recomputed=01075d5141587b27... | FROZEN.txt=01075d5141587b27... | expected=01075d5141587b27... |
| G02 | NORMALIZED frozen root matches the expected current root | PASS | recomputed=5b236cb66fb2f9d1... | FROZEN.txt=5b236cb66fb2f9d1... | expected=5b236cb66fb2f9d1... |
| G03 | RAW manifest integrity (every artefact digest and size) | PASS | 249 artefacts, 0 mismatches, FROZEN.txt n_artefacts=249 |
| G04 | NORMALIZED manifest integrity (every artefact digest and size) | PASS | 168 artefacts, 0 mismatches, FROZEN.txt n_artefacts=168 |
| G05 | canonical results_long schema identical and in fixed order on both sides | PASS | 16 columns, identical order; RAW rows=17800 NORMALIZED rows=19612 (FROZEN.txt 17800 / 19612) |
| G06 | representation_id correct and single-valued on each side | PASS | RAW=['RAW'] NORMALIZED=['NORMALIZED'] |
| G07 | no duplicate scientific keys in either current results_long.csv | PASS | duplicate key rows: RAW=0 NORMALIZED=0 on key step+dataset_id+position+horizon+algorithm+scope+class+metric_route+metric |
| G08 | row counts recorded in FROZEN.txt match the files on disk | PASS | RAW 17800==17800 | NORMALIZED 19612==19612 |
| G09 | E03 cohort/target fingerprints identical for all 16 datasets | PASS | 16/16 fingerprints identical, 16/16 row counts identical |
| G10 | E03 package fingerprint (FP_PACKAGE) identical | PASS | FP_PACKAGE = 610441e2d01b0558e177efc989f63721e788318cd27f90fbfe3d8c2b52009940 |
| G11 | E05 assignment hashes identical (split, outer folds, both inner sets, K plan) | PASS | 5/5 identical: H_SPLIT, H_OUTER, H_INNERCV, H_INNERFINAL, H_PLAN |
| G12 | SPLIT_MANIFEST identical: same players, cohorts, labels and TRAIN/TEST assignment | PASS | 8404 rows identical on wyscout_id+horizon+dataset_id+pos_horizon+final_class+split; players=2101; TRAIN/TEST per horizon={'TRAIN': np.int64(1680), 'TEST': np.int64(421)} |
| G13 | identical eligible player universe and single label per player | PASS | 2,101 eligible players, one final_class each; class counts (RS1 view) = {'Regular': np.int64(1653), 'Elite': np.int64(374), 'Superstar': np.int64(74)} |
| G14 | identical class counts | PASS | {'Regular': np.int64(1653), 'Elite': np.int64(374), 'Superstar': np.int64(74)} |
| G15 | identical position x horizon cohort membership (dataset_id per player per horizon) | PASS | all 8,404 player-horizon rows map to the same dataset_id in both arms |
| G16 | identical TEST membership | PASS | 1684 TEST player-horizon rows, identical sets; 421 distinct TEST players |
| G17 | identical outer-fold assignments | PASS | 66336 outer-fold rows identical |
| G18.INNER_SPLITS_CV | identical inner CV splits (every scientific field) | PASS | 59616 rows compared on ['dataset_id', 'fold_index', 'fold_label', 'wyscout_id', 'role'] |
| G18.INNER_SPLIT_FINAL | identical final inner split (every scientific field) | PASS | 6720 rows compared on ['dataset_id', 'wyscout_id', 'role'] |
| G18.cv_plan | identical K plan (every scientific field) | PASS | 16 rows compared on ['dataset_id', 'n_train', 'min_class_count', 'K']; free-text `reason` excluded per PLAN 7.3 and compared in G18.prose |
| G18.prose.cv_plan | NOTE - free-text `reason` wording in cv_plan.csv | NOTE | 4 of 16 rows word the same decision differently (e.g. RAW 'default 5 is valid' vs NORMALIZED 'default 5'). No scientific field differs; H_PLAN is identical on both sides (G11). Not a gate failure (PLAN 7.3). |
| G18.smote_neighborhood | identical SMOTE k plan (every scientific field) | PASS | 16 rows compared on ['dataset_id', 'min_inner_train_minority', 'k_neighbors']; free-text `reason` excluded per PLAN 7.3 and compared in G18.prose |
| G18.prose.smote_neighborhood | NOTE - free-text `reason` wording in smote_neighborhood.csv | NOTE | 16 of 16 rows word the same decision differently (e.g. RAW 'default 5 is valid' vs NORMALIZED 'default 5'). No scientific field differs; H_PLAN is identical on both sides (G11). Not a gate failure (PLAN 7.3). |
| G19 | CO-PRIMARY matched cells: 64 cells x 2 metrics present on both sides (no crosswalk needed) | PASS | RAW {'average_precision': 64, 'roc_auc': 64} | NORMALIZED {'average_precision': 64, 'roc_auc': 64} |
| G20.E11-05 | overall-horizon pair E11-05 (roc_auc_macro_stratified -> macro_roc_auc_strat, route 13.2.2): 16/16 and 1:1 | PASS | RAW rows=16 NORMALIZED rows=16 matched keys=16 fan-out=0 |
| G20.E11-06 | overall-horizon pair E11-06 (average_precision_macro_stratified -> macro_average_precision_strat, route 13.2.3): 16/16 and 1:1 | PASS | RAW rows=16 NORMALIZED rows=16 matched keys=16 fan-out=0 |
| G20.E11-07 | overall-horizon pair E11-07 (average_precision_macro_baseline -> macro_average_precision_baseline_strat, route 13.2.3): 16/16 and 1:1 | PASS | RAW rows=16 NORMALIZED rows=16 matched keys=16 fan-out=0 |
| G20.E11-03 | overall-horizon pair E11-03 (f1 -> pooled_f1, route 13.2.1): 16/16 and 1:1 | PASS | RAW rows=16 NORMALIZED rows=16 matched keys=16 fan-out=0 |
| G21 | SECONDARY matched cells: Precision/Recall/F1 x {Regular,Elite,Superstar,macro} complete 64/64 both sides | PASS | 12 metric x class combinations, each 64 cells, identical on both sides |
| G22 | PER-CLASS matched cells: ROC AUC and AP per class complete on both sides | PASS | RAW=384 NORMALIZED=384 rows (2 metrics x 3 classes x 64 cells) |
| G23 | CV comparison domain: macro mean and SD for both co-primary metrics, 64 cells, both sides | PASS | RAW=256 NORMALIZED=256 rows (4 quantities x 64 cells) |
| G24 | E09 key sets byte-identical across representations | PASS | 15456 keys on each side, symmetric difference 0 |
| G25 | E10 key sets byte-identical across representations | PASS | 1344 keys on each side, symmetric difference 0 |
| G26 | harmonization crosswalk shape: 33 mappings, E11 7 / E12 12 / E13 8 / E17 6 | PASS | 33 mappings; by stage {'E12': 12, 'E13': 8, 'E11': 7, 'E17': 6} |
| G27 | harmonization equivalence classes: 25 exact, 8 after explicit coordinate transformation (all E13) | PASS | {'EXACT_SEMANTIC_EQUIVALENCE': 25, 'EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION': 8}; transformation stage set = ['E13'] |
| G28 | 0 ambiguous mappings and 0 unmatched governed RAW rows | PASS | ambiguous=0; mappings whose matched count differs from raw_rows=0; governed RAW rows=1000 |
| G29 | the four pre-registered E19 mappings are exactly E11-03/05/06/07 | PASS | ['E11-03', 'E11-05', 'E11-06', 'E11-07'] |
| G30 | harmonization validator output: 40 PASS / 0 FAIL | PASS | validator reports 40 PASS / 0 FAIL; verdict line present=True |
| G31 | no E19 / Table J artefact exists inside either freeze | PASS | 0 matches for *E19* or *TABLE_J* under either e18_freeze/results/ |
| G32 | E19 output directory is outside both freezes | PASS | research\academic_research\E19_RAW_VS_NORMALIZED |

## The two NOTE rows, in full

`cv_plan.csv` and `smote_neighborhood.csv` are **not byte-identical** between the two arms. The
difference is confined to the free-text `reason` column:

| file | RAW `reason` | NORMALIZED `reason` | rows affected |
|:---|:---|:---|---:|
| `cv_plan.csv` | "default 5 is valid" | "default 5" | 4 of 16 |
| `smote_neighborhood.csv` | "reduced to the maximum valid K: smallest TRAIN class count = 8" | "reduced to the maximum valid K" | 16 of 16 |

Every **scientific** field in both files — `dataset_id`, `n_train`, `min_class_count`, `K`,
`min_inner_train_minority`, `k_neighbors` — is identical, and the structural hash `H_PLAN`
(`476eeb46...`) matches on both sides. PLAN 7.3 explicitly exempts free-text, audit and
provenance columns from byte-equality. The gate therefore compares the scientific fields only
and records the prose difference as a documented NOTE rather than a failure.

## Consequence

All mandatory gates passed. E19 was executed in full.
