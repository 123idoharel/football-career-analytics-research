# RAW Research Execution Checkpoint - E00 to E07

```
Status:                 COMPLETE through E07. E08 NOT started.
Representation:         RAW  (unadjusted)
Started:                2026-10-07T00:16:29Z
Completed:              2026-10-07T00:42:39Z
Frozen plan:            ../COMPLETE_RESEARCH_PLAN.md
Execution authority:    ../EXECUTION_FROM_POOLS.md
POOL source:            ../data/pre_model_raw/<POSITION>_<HORIZON>_RAW.csv
                        copied read-only, staged as data/pool/<DATASET_ID>.csv
Highest completed step:  E07
Ready for E08:          PENDING PARTNER HASH CHECK
                        (locally ready; see "Readiness for E08")
```

## Stage verdicts at a glance

| step | name | verdict | PASS | STOP | PEND |
|---|---|---|---:|---:|---:|
| **E00** | declare representation, record environment | PASS | 8 | 0 | 0 |
| **E01** | POOL audit | PASS | 171 | 0 | 0 |
| **E02** | canonical ordering, X / y / keys | PASS | 149 | 0 | 0 |
| **E03** | invariant fingerprints | PASS - PARTNER CROSS-CHECK PENDING | 22 | 0 | 1 |
| **E04** | player-level train/test split | PASS | 134 | 0 | 0 |
| **E05** | K, outer folds, inner splits, SMOTE plan | PASS - PARTNER CROSS-CHECK PENDING | 570 | 0 | 1 |
| **E06** | pipelines and machinery validation | PASS | 37 | 0 | 0 |
| **E07** | reported feature sets | PASS | 120 | 0 | 0 |
| | **total** | | **1211** | **0** | **2** |

`PEND` rows are the cross-researcher hash comparisons only. No PASS was fabricated for them.

## Two items that need your decision

Both were found by this checkpoint, which is what it exists for. **Neither was acted on**: no threshold was changed and neither frozen document was modified.

**1. The E10 probability-sum tolerance is unattainable for 2 of the 4 algorithms.** `EXECUTION_FROM_POOLS.md` E10 requires "every probability row sums to 1 within 1e-9". Measured on real data:

| algorithm | proba dtype | max \|sum - 1\| | within 1e-9 |
|---|---|---:|:-:|
| LogReg | float64 | 2.220e-16 | yes |
| RF | float64 | 1.332e-15 | yes |
| XGBoost | float32 | 1.192e-07 | **no** |
| MLP | float32 | 1.192e-07 | **no** |

`1.192e-07` is exactly `2^-23`, float32 machine epsilon. XGBoost and Keras return float32 probabilities, so this is a hard floor of the output dtype - not an accumulation error and not an implementation defect. As written the gate would STOP the study at E10 for a purely numeric reason. It is recorded in full in the E06 section.

**2. The E14 SHAP transform call is invalid for two pipeline SHAPES — `RF|smote` and `XGB|smote`.** `EXECUTION_FROM_POOLS.md` E14 gives `Z = final_pipe[:-1].transform(X_cand)`. A slice is itself a Pipeline whose LAST step decides whether `transform` is exposed; where that last step is the sampler the attribute is absent and the call raises `AttributeError`. That is true for `RF|smote` and `XGB|smote` (`impute -> select -> smote`). It is NOT true of the SMOTE arms as a group: `LOGREG|smote` and `MLP|smote` slice legally, because a `scale` step follows the sampler. The measured result was `AttributeError = ['RF|smote', 'XGB|smote']`, six arms legal. This was resolved **for this checkpoint** in favour of the plan, as the execution document's own authority rule directs: `COMPLETE_RESEARCH_PLAN.md` 17.1 specifies applying the fitted deterministic steps in pipeline order while skipping the resampler, which is what was implemented. It affects E14, not E00-E07.

## Headline realized results

```
population                      2,101 players, 1,653 / 374 / 74
horizons                        all four identical in membership and class mix
cohort switchers                288 players occupy >1 cohort across horizons
negative wyscout_id values      64  -> the integer sort rule is load-bearing
constant features               0
near-constant features          0

TRAIN / TEST                    1,680 / 421   realized fraction 0.200381
TEST set identical at all 4 horizons   yes

K = 10                          12 datasets
K reduced                       GK_RS1 K=8, GK_RS1_2 K=8, GK_RS1_3 K=8, GK_RS1_5 K=8
SMOTE k = 5                     12 datasets
SMOTE k reduced                 GK_RS1 k=4, GK_RS1_2 k=4, GK_RS1_3 k=4, GK_RS1_5 k=4

WR-1 .. WR-6                    all pass, on captured weights
leakage mutation test           no fitted statistic changed, all 8 pipelines
MLP determinism                 max|proba delta| = 0.000e+00 (bit-exact here)

ANOVA retention                 71.9% - 97.5% of candidates passed F > 0.4
correlation removals            13 across the 16 datasets
selected features               17 - 39 per dataset
```

---
# E00 - Declare the representation and record the environment

## 1. Purpose

Establish an unambiguous run identity and a recorded, reproducible environment before any data is read, and stage the 16 RAW POOLs under the neutral filenames so that no later step can infer the representation from a path.

## 2. Inputs actually used

No research data is read at E00. The only filesystem inputs are the 16 frozen source POOLs, copied (never modified) from:

```
research/academic_research/data/pre_model_raw/<POSITION>_<HORIZON>_RAW.csv
```

## 3. Operations performed

```
PYTHONHASHSEED      = 42     set BEFORE importing TensorFlow
CUDA_VISIBLE_DEVICES= -1     CPU-only: no GPU made visible
random.seed(42)   numpy.random.seed(42)
tf.keras.utils.set_random_seed(42)
tf.config.experimental.enable_op_determinism()  -> success

TensorFlow threads: NO explicit value set and none required (PLAN 21.2).
  tf_num_intraop_threads = not set (TensorFlow default); resolved=0
  tf_num_interop_threads = not set (TensorFlow default); resolved=0
  These values are recorded and are held unchanged for the whole run.
```

Then `RUN_IDENTITY.json` and `environment_lock.json` were written, and the 16 source POOLs were copied with `shutil.copy2` into `data/pool/` under the neutral names `<POSITION>_<HORIZON>.csv` (the `_RAW` suffix dropped at staging, EXEC E01 step 3). The source directory was opened read-only and is unchanged.

Script: `scripts/e00_setup.py`.

## 4. Commands executed

```
python -m pip install imbalanced-learn shap scikit-posthocs
python -m pip install tensorflow-cpu scikeras
python scripts/e00_setup.py
```

The two installs were required because six libraries named in the execution document were absent; E00 cannot pass with a missing library. Installing a declared dependency is not a methodology change.

## 5. Outputs produced

```
RUN_IDENTITY.json
environment_lock.json
RUN_LOG.csv
data/pool/<DATASET_ID>.csv        x16
```

## 6. Realized results

```
representation_id        RAW
python                   3.11.9
numpy                    2.4.2
pandas                   2.3.3
sklearn                  1.8.0
scipy                    1.17.1
imblearn                 0.14.2
xgboost                  3.2.0
tensorflow               2.21.0
keras                    3.15.1
scikeras                 0.13.0
shap                     0.51.0
scikit_posthocs          0.17.0
os                       Windows-10-10.0.26200-SP0
cpu_count                12
visible GPUs             0
enable_op_determinism    success
```

Staged POOLs, with the SHA-256 of each source file (identical to the staged copy):

| dataset_id | source sha256 | staged copy identical |
|---|---|:-:|
| `GK_RS1` | `c6ae7f7df4ccc94ff24564c78451a16b314c43a8d34d12c8e91dd7c6ce5b990d` | yes |
| `GK_RS1_2` | `19ea546af38a18c7c6d638518f6fdd0a33c6d7d011ec98c03b77fe67fafc734c` | yes |
| `GK_RS1_3` | `e6c6b4f56cb495262fe44c0ecf7f929fa481e3e75794caa36b6e74efb570c63c` | yes |
| `GK_RS1_5` | `c5a2f556c4c1d2ad9fe88d34b3f6f201338347c0180774a10c4218094745802b` | yes |
| `DEF_RS1` | `05394ccfe855c1964d7c88ce867e572da4d19d83eac4a680b19628d3d8db320d` | yes |
| `DEF_RS1_2` | `d2f09ec9d651cbd033f6f0c7fb8037946654b9b600e32d97259789732cc62a15` | yes |
| `DEF_RS1_3` | `6e777589d6fd0a08f9dd1e0ca87e82687a86d6c42983ee212fa76bfed3d66e34` | yes |
| `DEF_RS1_5` | `712e17f904cb41c6422dbe54732bd46406e44a335abaa22377db801ac5323b55` | yes |
| `MID_RS1` | `a1a3b13b222be893d13bef9bb8791a4b0ab78ec7bed0cce8b4f456ee914a0c2f` | yes |
| `MID_RS1_2` | `9c66d99fbf57506e0ac44a3a5f4dc351ff8c3f9f1d024307d680877f4a2e58b1` | yes |
| `MID_RS1_3` | `4f4183aca69dff091536efbd0e955e6acf50526c1ac4a0da492273ceb3e19624` | yes |
| `MID_RS1_5` | `472fe5ea3f7a21c2ac28c34fd4fe333bb93370f010073249d79deb7bf7d5a25d` | yes |
| `FWD_RS1` | `c426d0f67379b90e5aaeacd7da1a5d9eddc8ef9393425f35de4d0d201e63a217` | yes |
| `FWD_RS1_2` | `920ec1da5a65a992c34281e7394bb77ba826f81ae122fca1dfb72ea382c8e879` | yes |
| `FWD_RS1_3` | `66c88f1ad586ef2aca63179f7eb8e0762851815f47c202388a3a9585761b430e` | yes |
| `FWD_RS1_5` | `e2908c3dc49c8c72ee9c4bc962cd9edca70015d3ba6dee6803c6145e3d53fdda` | yes |

## 7. PASS / STOP checks

```
PASS - every library in the environment list imports        failed: none
PASS - every library version recorded                       11 of 11 recorded
PASS - representation_id is a legal value                   RAW
PASS - execution is CPU-only (no GPU visible)               visible GPUs = 0
PASS - thread values recorded, never blank                  not set (TensorFlow default); resolved=0 / not set (TensorFlow default); resolved=0
PASS - 16 POOLs staged                                      16 staged
PASS - staged copy is byte-identical to the source          sha256 compared per file
PASS - no _RAW suffix survives in the run workspace         offenders: none
```

## 8. Warnings / anomalies

- Six libraries (`imbalanced-learn`, `tensorflow`, `keras`, `scikeras`, `shap`, `scikit-posthocs`) were not installed when the run started and were installed before E00 could pass. `tensorflow-cpu` was chosen rather than `tensorflow` because the frozen plan requires CPU-only execution.
- TensorFlow emits `absl::InitializeLog` warnings on import. Cosmetic.
- No explicit TensorFlow thread count was applied. Recorded explicitly as `not set (TensorFlow default)` together with the values TensorFlow resolved, exactly as EXEC E00 requires.

## 9. Deviations

```
NONE
```

## 10. Stage verdict

```
PASS
```


---

# E01 - POOL audit

## 1. Purpose

Quality-control the 16 local RAW POOLs and record their realized descriptive state. **No feature is removed at this step.**

## 2. Inputs actually used

```
data/pool/<DATASET_ID>.csv        x16, read-only
cross-check only:
  ../data/pre_model_raw/FEATURE_MANIFEST.csv
```

## 3. Operations performed

Every file was read with `csv.reader` through `common.read_pool` (encoding `utf-8-sig`, so a BOM is tolerated). **A real CSV parser is mandatory here**: candidate names such as `Accurate passes, %` and `Average long pass length, m` contain commas, and a manual split on `,` would shatter them and silently change the candidate count.

Column classification is derived from the frozen audit-block list in PLAN 6 - `audit = AUDIT_BASE + AUDIT_EXTRA[horizon]`, `target = final_class`, `candidates = everything else` - and then independently cross-checked against `FEATURE_MANIFEST.csv` (`model_feature == True` per position and horizon).

Per-feature statistics use only observed values; the excluded count is printed. SD uses the sample convention `ddof=1`. Near-constant is defined as EXEC E01 defines it: a modal share `>= 0.99` of the non-missing rows.

Script: `scripts/e01_pool_audit.py`.

## 4. Commands executed

```
python scripts/e01_pool_audit.py
```

## 5. Outputs produced

```
e01_pool_audit/pool_inventory.csv
e01_pool_audit/feature_descriptives.csv
e01_pool_audit/missingness.csv
e01_pool_audit/constant_features.csv
e01_pool_audit/near_constant_features.csv
e01_pool_audit/class_distribution.csv
e01_pool_audit/cohort_switchers.csv
e01_pool_audit/cohort_change_counts.csv
e01_pool_audit/pool_checksums.txt
e01_pool_audit/TABLE_A_partial.csv
```

## 6. Realized results

### Inventory - all 16 datasets

| dataset_id | N | Regular | Elite | Superstar | % Reg | % Eli | % Sup | candidates | audit width | total cols |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `GK_RS1` | 135 | 88 | 37 | 10 | 65.1852 | 27.4074 | 7.4074 | 21 | 7 | 29 |
| `GK_RS1_2` | 135 | 88 | 37 | 10 | 65.1852 | 27.4074 | 7.4074 | 29 | 8 | 38 |
| `GK_RS1_3` | 135 | 88 | 37 | 10 | 65.1852 | 27.4074 | 7.4074 | 30 | 9 | 40 |
| `GK_RS1_5` | 135 | 88 | 37 | 10 | 65.1852 | 27.4074 | 7.4074 | 30 | 11 | 42 |
| `DEF_RS1` | 795 | 656 | 116 | 23 | 82.5157 | 14.5912 | 2.8931 | 30 | 7 | 38 |
| `DEF_RS1_2` | 804 | 672 | 111 | 21 | 83.5821 | 13.8060 | 2.6119 | 39 | 8 | 48 |
| `DEF_RS1_3` | 801 | 670 | 109 | 22 | 83.6454 | 13.6080 | 2.7466 | 40 | 9 | 50 |
| `DEF_RS1_5` | 812 | 680 | 110 | 22 | 83.7438 | 13.5468 | 2.7094 | 40 | 11 | 52 |
| `MID_RS1` | 681 | 540 | 116 | 25 | 79.2952 | 17.0338 | 3.6711 | 32 | 7 | 40 |
| `MID_RS1_2` | 664 | 526 | 113 | 25 | 79.2169 | 17.0181 | 3.7651 | 40 | 8 | 49 |
| `MID_RS1_3` | 658 | 519 | 115 | 24 | 78.8754 | 17.4772 | 3.6474 | 41 | 9 | 51 |
| `MID_RS1_5` | 655 | 515 | 117 | 23 | 78.6260 | 17.8626 | 3.5115 | 41 | 11 | 53 |
| `FWD_RS1` | 490 | 369 | 105 | 16 | 75.3061 | 21.4286 | 3.2653 | 30 | 7 | 38 |
| `FWD_RS1_2` | 498 | 367 | 113 | 18 | 73.6948 | 22.6908 | 3.6145 | 38 | 8 | 47 |
| `FWD_RS1_3` | 507 | 376 | 113 | 18 | 74.1617 | 22.2880 | 3.5503 | 39 | 9 | 49 |
| `FWD_RS1_5` | 499 | 370 | 110 | 19 | 74.1483 | 22.0441 | 3.8076 | 39 | 11 | 51 |

### Population, per horizon

```
horizon         N  Regular    Elite  Superst   partition of the 2,101
RS1          2101     1653      374       74   exact
RS1_2        2101     1653      374       74   exact
RS1_3        2101     1653      374       74   exact
RS1_5        2101     1653      374       74   exact

RS1 union = 2101 players; every horizon union is identical to it.
```

### Candidate counts - per dataset and per position

```
dataset_id   candidates   position pool
GK_RS1               21   30
GK_RS1_2             29   30
GK_RS1_3             30   30
GK_RS1_5             30   30
DEF_RS1              30   40
DEF_RS1_2            39   40
DEF_RS1_3            40   40
DEF_RS1_5            40   40
MID_RS1              32   41
MID_RS1_2            40   41
MID_RS1_3            41   41
MID_RS1_5            41   41
FWD_RS1              30   39
FWD_RS1_2            38   39
FWD_RS1_3            39   39
FWD_RS1_5            39   39

GK   union over horizons = 30   plan 6 figure = 30   match=True
DEF  union over horizons = 40   plan 6 figure = 40   match=True
MID  union over horizons = 41   plan 6 figure = 41   match=True
FWD  union over horizons = 39   plan 6 figure = 39   match=True
```

**Clarification recorded, not a methodology change.** The plan 6 figure `GK 30 / DEF 40 / MID 41 / FWD 39` is the **per-position candidate pool** - it equals the union across that position's four horizons, and equals the widest horizon `RS1_5`, in all four positions. Per-**dataset** candidate counts are horizon-dependent **by construction**: trend features, multi-season features and market-value change features cannot exist at RS1, because a single season has no trend to measure. This matches the plan's own `DEVELOPMENT_TREND (13)` family, described there as "Form-A change features". The realized sets are monotonically nested across horizons in all four positions and agree exactly with `FEATURE_MANIFEST.csv` per `(position, horizon)`.

Features present at `DEF_RS1_5` but absent at `DEF_RS1` - the 10 that make the difference:

```
  minutes_share_trend_horizon
  mv_recent_change_horizon
  mv_vs_prior_peak_horizon
  tier_direction_horizon
  trend_aerial_won_pct
  trend_defensive_duels_won_pct
  trend_padj_interceptions
  trend_progressive_passes
  trend_xa
  weakest_season_minutes_share_horizon
```

### Missingness

Total feature-dataset cells examined: 559.

Cells with any missing value: **33** of 559 (5.9%).

Highest missing rates observed:

| dataset_id | feature | missing rate |
|---|---|---:|
| `DEF_RS1` | `Accurate crosses, %` | 0.0893 |
| `DEF_RS1_2` | `Accurate crosses, %` | 0.0261 |
| `FWD_RS1_2` | `mv_recent_change_horizon` | 0.0201 |
| `DEF_RS1` | `mv_log_last_horizon` | 0.0176 |
| `DEF_RS1_2` | `mv_recent_change_horizon` | 0.0174 |
| `FWD_RS1` | `mv_log_last_horizon` | 0.0163 |
| `MID_RS1_2` | `mv_recent_change_horizon` | 0.0151 |
| `GK_RS1` | `Aerial duels won, %` | 0.0148 |
| `MID_RS1` | `mv_log_last_horizon` | 0.0147 |
| `FWD_RS1_2` | `mv_log_last_horizon` | 0.0080 |
| `FWD_RS1_3` | `mv_recent_change_horizon` | 0.0079 |
| `MID_RS1_3` | `mv_recent_change_horizon` | 0.0076 |

### Constant and near-constant features

```
constant (zero variance among observed values) : 0
near-constant (modal share >= 0.99)            : 0
```

### Cohort switching

```
players whose cohort is not identical at all four horizons : 288 of 2101

horizon  players whose cohort differs from their RS1 cohort
RS1      0
RS1_2    158
RS1_3    175
RS1_5    224
```

### Checksums of the staged POOLs

| dataset_id | sha256 |
|---|---|
| `GK_RS1` | `c6ae7f7df4ccc94ff24564c78451a16b314c43a8d34d12c8e91dd7c6ce5b990d` |
| `GK_RS1_2` | `19ea546af38a18c7c6d638518f6fdd0a33c6d7d011ec98c03b77fe67fafc734c` |
| `GK_RS1_3` | `e6c6b4f56cb495262fe44c0ecf7f929fa481e3e75794caa36b6e74efb570c63c` |
| `GK_RS1_5` | `c5a2f556c4c1d2ad9fe88d34b3f6f201338347c0180774a10c4218094745802b` |
| `DEF_RS1` | `05394ccfe855c1964d7c88ce867e572da4d19d83eac4a680b19628d3d8db320d` |
| `DEF_RS1_2` | `d2f09ec9d651cbd033f6f0c7fb8037946654b9b600e32d97259789732cc62a15` |
| `DEF_RS1_3` | `6e777589d6fd0a08f9dd1e0ca87e82687a86d6c42983ee212fa76bfed3d66e34` |
| `DEF_RS1_5` | `712e17f904cb41c6422dbe54732bd46406e44a335abaa22377db801ac5323b55` |
| `MID_RS1` | `a1a3b13b222be893d13bef9bb8791a4b0ab78ec7bed0cce8b4f456ee914a0c2f` |
| `MID_RS1_2` | `9c66d99fbf57506e0ac44a3a5f4dc351ff8c3f9f1d024307d680877f4a2e58b1` |
| `MID_RS1_3` | `4f4183aca69dff091536efbd0e955e6acf50526c1ac4a0da492273ceb3e19624` |
| `MID_RS1_5` | `472fe5ea3f7a21c2ac28c34fd4fe333bb93370f010073249d79deb7bf7d5a25d` |
| `FWD_RS1` | `c426d0f67379b90e5aaeacd7da1a5d9eddc8ef9393425f35de4d0d201e63a217` |
| `FWD_RS1_2` | `920ec1da5a65a992c34281e7394bb77ba826f81ae122fca1dfb72ea382c8e879` |
| `FWD_RS1_3` | `66c88f1ad586ef2aca63179f7eb8e0762851815f47c202388a3a9585761b430e` |
| `FWD_RS1_5` | `e2908c3dc49c8c72ee9c4bc962cd9edca70015d3ba6dee6803c6145e3d53fdda` |

## 7. PASS / STOP checks

Every mandatory gate of EXEC E01, listed individually - 171 assertions.

```
PASS - GK_RS1: readable, 135 rows                                     135 rows
PASS - GK_RS1: wyscout_id unique                                      135 unique of 135
PASS - GK_RS1: every wyscout_id parses as a signed integer            offenders: none
PASS - GK_RS1: audit-block width == 7                                 width 7, missing none
PASS - GK_RS1: the 3 invariants present by exact name                 []
PASS - GK_RS1: final_class present and never null                     distinct values: ['Elite', 'Regular', 'Superstar']
PASS - GK_RS1: candidate count <= the GK pool of 30                   21 candidates
PASS - GK_RS1: no column unaccounted for                              7 + 21 + 1 = 29 vs header 29
PASS - GK_RS1: no feature 100% missing                                offenders: none
PASS - GK_RS1_2: readable, 135 rows                                   135 rows
PASS - GK_RS1_2: wyscout_id unique                                    135 unique of 135
PASS - GK_RS1_2: every wyscout_id parses as a signed integer          offenders: none
PASS - GK_RS1_2: audit-block width == 8                               width 8, missing none
PASS - GK_RS1_2: the 3 invariants present by exact name               []
PASS - GK_RS1_2: final_class present and never null                   distinct values: ['Elite', 'Regular', 'Superstar']
PASS - GK_RS1_2: candidate count <= the GK pool of 30                 29 candidates
PASS - GK_RS1_2: no column unaccounted for                            8 + 29 + 1 = 38 vs header 38
PASS - GK_RS1_2: no feature 100% missing                              offenders: none
PASS - GK_RS1_3: readable, 135 rows                                   135 rows
PASS - GK_RS1_3: wyscout_id unique                                    135 unique of 135
PASS - GK_RS1_3: every wyscout_id parses as a signed integer          offenders: none
PASS - GK_RS1_3: audit-block width == 9                               width 9, missing none
PASS - GK_RS1_3: the 3 invariants present by exact name               []
PASS - GK_RS1_3: final_class present and never null                   distinct values: ['Elite', 'Regular', 'Superstar']
PASS - GK_RS1_3: candidate count <= the GK pool of 30                 30 candidates
PASS - GK_RS1_3: no column unaccounted for                            9 + 30 + 1 = 40 vs header 40
PASS - GK_RS1_3: no feature 100% missing                              offenders: none
PASS - GK_RS1_5: readable, 135 rows                                   135 rows
PASS - GK_RS1_5: wyscout_id unique                                    135 unique of 135
PASS - GK_RS1_5: every wyscout_id parses as a signed integer          offenders: none
PASS - GK_RS1_5: audit-block width == 11                              width 11, missing none
PASS - GK_RS1_5: the 3 invariants present by exact name               []
PASS - GK_RS1_5: final_class present and never null                   distinct values: ['Elite', 'Regular', 'Superstar']
PASS - GK_RS1_5: candidate count <= the GK pool of 30                 30 candidates
PASS - GK_RS1_5: no column unaccounted for                            11 + 30 + 1 = 42 vs header 42
PASS - GK_RS1_5: no feature 100% missing                              offenders: none
PASS - DEF_RS1: readable, 795 rows                                    795 rows
PASS - DEF_RS1: wyscout_id unique                                     795 unique of 795
PASS - DEF_RS1: every wyscout_id parses as a signed integer           offenders: none
PASS - DEF_RS1: audit-block width == 7                                width 7, missing none
PASS - DEF_RS1: the 3 invariants present by exact name                []
PASS - DEF_RS1: final_class present and never null                    distinct values: ['Elite', 'Regular', 'Superstar']
PASS - DEF_RS1: candidate count <= the DEF pool of 40                 30 candidates
PASS - DEF_RS1: no column unaccounted for                             7 + 30 + 1 = 38 vs header 38
PASS - DEF_RS1: no feature 100% missing                               offenders: none
PASS - DEF_RS1_2: readable, 804 rows                                  804 rows
PASS - DEF_RS1_2: wyscout_id unique                                   804 unique of 804
PASS - DEF_RS1_2: every wyscout_id parses as a signed integer         offenders: none
PASS - DEF_RS1_2: audit-block width == 8                              width 8, missing none
PASS - DEF_RS1_2: the 3 invariants present by exact name              []
PASS - DEF_RS1_2: final_class present and never null                  distinct values: ['Elite', 'Regular', 'Superstar']
PASS - DEF_RS1_2: candidate count <= the DEF pool of 40               39 candidates
PASS - DEF_RS1_2: no column unaccounted for                           8 + 39 + 1 = 48 vs header 48
PASS - DEF_RS1_2: no feature 100% missing                             offenders: none
PASS - DEF_RS1_3: readable, 801 rows                                  801 rows
PASS - DEF_RS1_3: wyscout_id unique                                   801 unique of 801
PASS - DEF_RS1_3: every wyscout_id parses as a signed integer         offenders: none
PASS - DEF_RS1_3: audit-block width == 9                              width 9, missing none
PASS - DEF_RS1_3: the 3 invariants present by exact name              []
PASS - DEF_RS1_3: final_class present and never null                  distinct values: ['Elite', 'Regular', 'Superstar']
PASS - DEF_RS1_3: candidate count <= the DEF pool of 40               40 candidates
PASS - DEF_RS1_3: no column unaccounted for                           9 + 40 + 1 = 50 vs header 50
PASS - DEF_RS1_3: no feature 100% missing                             offenders: none
PASS - DEF_RS1_5: readable, 812 rows                                  812 rows
PASS - DEF_RS1_5: wyscout_id unique                                   812 unique of 812
PASS - DEF_RS1_5: every wyscout_id parses as a signed integer         offenders: none
PASS - DEF_RS1_5: audit-block width == 11                             width 11, missing none
PASS - DEF_RS1_5: the 3 invariants present by exact name              []
PASS - DEF_RS1_5: final_class present and never null                  distinct values: ['Elite', 'Regular', 'Superstar']
PASS - DEF_RS1_5: candidate count <= the DEF pool of 40               40 candidates
PASS - DEF_RS1_5: no column unaccounted for                           11 + 40 + 1 = 52 vs header 52
PASS - DEF_RS1_5: no feature 100% missing                             offenders: none
PASS - MID_RS1: readable, 681 rows                                    681 rows
PASS - MID_RS1: wyscout_id unique                                     681 unique of 681
PASS - MID_RS1: every wyscout_id parses as a signed integer           offenders: none
PASS - MID_RS1: audit-block width == 7                                width 7, missing none
PASS - MID_RS1: the 3 invariants present by exact name                []
PASS - MID_RS1: final_class present and never null                    distinct values: ['Elite', 'Regular', 'Superstar']
PASS - MID_RS1: candidate count <= the MID pool of 41                 32 candidates
PASS - MID_RS1: no column unaccounted for                             7 + 32 + 1 = 40 vs header 40
PASS - MID_RS1: no feature 100% missing                               offenders: none
PASS - MID_RS1_2: readable, 664 rows                                  664 rows
PASS - MID_RS1_2: wyscout_id unique                                   664 unique of 664
PASS - MID_RS1_2: every wyscout_id parses as a signed integer         offenders: none
PASS - MID_RS1_2: audit-block width == 8                              width 8, missing none
PASS - MID_RS1_2: the 3 invariants present by exact name              []
PASS - MID_RS1_2: final_class present and never null                  distinct values: ['Elite', 'Regular', 'Superstar']
PASS - MID_RS1_2: candidate count <= the MID pool of 41               40 candidates
PASS - MID_RS1_2: no column unaccounted for                           8 + 40 + 1 = 49 vs header 49
PASS - MID_RS1_2: no feature 100% missing                             offenders: none
PASS - MID_RS1_3: readable, 658 rows                                  658 rows
PASS - MID_RS1_3: wyscout_id unique                                   658 unique of 658
PASS - MID_RS1_3: every wyscout_id parses as a signed integer         offenders: none
PASS - MID_RS1_3: audit-block width == 9                              width 9, missing none
PASS - MID_RS1_3: the 3 invariants present by exact name              []
PASS - MID_RS1_3: final_class present and never null                  distinct values: ['Elite', 'Regular', 'Superstar']
PASS - MID_RS1_3: candidate count <= the MID pool of 41               41 candidates
PASS - MID_RS1_3: no column unaccounted for                           9 + 41 + 1 = 51 vs header 51
PASS - MID_RS1_3: no feature 100% missing                             offenders: none
PASS - MID_RS1_5: readable, 655 rows                                  655 rows
PASS - MID_RS1_5: wyscout_id unique                                   655 unique of 655
PASS - MID_RS1_5: every wyscout_id parses as a signed integer         offenders: none
PASS - MID_RS1_5: audit-block width == 11                             width 11, missing none
PASS - MID_RS1_5: the 3 invariants present by exact name              []
PASS - MID_RS1_5: final_class present and never null                  distinct values: ['Elite', 'Regular', 'Superstar']
PASS - MID_RS1_5: candidate count <= the MID pool of 41               41 candidates
PASS - MID_RS1_5: no column unaccounted for                           11 + 41 + 1 = 53 vs header 53
PASS - MID_RS1_5: no feature 100% missing                             offenders: none
PASS - FWD_RS1: readable, 490 rows                                    490 rows
PASS - FWD_RS1: wyscout_id unique                                     490 unique of 490
PASS - FWD_RS1: every wyscout_id parses as a signed integer           offenders: none
PASS - FWD_RS1: audit-block width == 7                                width 7, missing none
PASS - FWD_RS1: the 3 invariants present by exact name                []
PASS - FWD_RS1: final_class present and never null                    distinct values: ['Elite', 'Regular', 'Superstar']
PASS - FWD_RS1: candidate count <= the FWD pool of 39                 30 candidates
PASS - FWD_RS1: no column unaccounted for                             7 + 30 + 1 = 38 vs header 38
PASS - FWD_RS1: no feature 100% missing                               offenders: none
PASS - FWD_RS1_2: readable, 498 rows                                  498 rows
PASS - FWD_RS1_2: wyscout_id unique                                   498 unique of 498
PASS - FWD_RS1_2: every wyscout_id parses as a signed integer         offenders: none
PASS - FWD_RS1_2: audit-block width == 8                              width 8, missing none
PASS - FWD_RS1_2: the 3 invariants present by exact name              []
PASS - FWD_RS1_2: final_class present and never null                  distinct values: ['Elite', 'Regular', 'Superstar']
PASS - FWD_RS1_2: candidate count <= the FWD pool of 39               38 candidates
PASS - FWD_RS1_2: no column unaccounted for                           8 + 38 + 1 = 47 vs header 47
PASS - FWD_RS1_2: no feature 100% missing                             offenders: none
PASS - FWD_RS1_3: readable, 507 rows                                  507 rows
PASS - FWD_RS1_3: wyscout_id unique                                   507 unique of 507
PASS - FWD_RS1_3: every wyscout_id parses as a signed integer         offenders: none
PASS - FWD_RS1_3: audit-block width == 9                              width 9, missing none
PASS - FWD_RS1_3: the 3 invariants present by exact name              []
PASS - FWD_RS1_3: final_class present and never null                  distinct values: ['Elite', 'Regular', 'Superstar']
PASS - FWD_RS1_3: candidate count <= the FWD pool of 39               39 candidates
PASS - FWD_RS1_3: no column unaccounted for                           9 + 39 + 1 = 49 vs header 49
PASS - FWD_RS1_3: no feature 100% missing                             offenders: none
PASS - FWD_RS1_5: readable, 499 rows                                  499 rows
PASS - FWD_RS1_5: wyscout_id unique                                   499 unique of 499
PASS - FWD_RS1_5: every wyscout_id parses as a signed integer         offenders: none
PASS - FWD_RS1_5: audit-block width == 11                             width 11, missing none
PASS - FWD_RS1_5: the 3 invariants present by exact name              []
PASS - FWD_RS1_5: final_class present and never null                  distinct values: ['Elite', 'Regular', 'Superstar']
PASS - FWD_RS1_5: candidate count <= the FWD pool of 39               39 candidates
PASS - FWD_RS1_5: no column unaccounted for                           11 + 39 + 1 = 51 vs header 51
PASS - FWD_RS1_5: no feature 100% missing                             offenders: none
PASS - RS1 id union is exactly 2101 players                           2101
PASS - RS1: id union == 2101 and equals the RS1 union                 n=2101, equal_to_RS1=True
PASS - RS1: class totals are 1653 / 374 / 74                          Regular=1653 Elite=374 Superstar=74
PASS - RS1: the 4 position files are disjoint and partition the population sum of sizes == union size: True
PASS - RS1_2: id union == 2101 and equals the RS1 union               n=2101, equal_to_RS1=True
PASS - RS1_2: class totals are 1653 / 374 / 74                        Regular=1653 Elite=374 Superstar=74
PASS - RS1_2: the 4 position files are disjoint and partition the population sum of sizes == union size: True
PASS - RS1_3: id union == 2101 and equals the RS1 union               n=2101, equal_to_RS1=True
PASS - RS1_3: class totals are 1653 / 374 / 74                        Regular=1653 Elite=374 Superstar=74
PASS - RS1_3: the 4 position files are disjoint and partition the population sum of sizes == union size: True
PASS - RS1_5: id union == 2101 and equals the RS1 union               n=2101, equal_to_RS1=True
PASS - RS1_5: class totals are 1653 / 374 / 74                        Regular=1653 Elite=374 Superstar=74
PASS - RS1_5: the 4 position files are disjoint and partition the population sum of sizes == union size: True
PASS - GK: per-position candidate pool (union over horizons) == 30    30 in the union
PASS - GK: the widest horizon RS1_5 carries the whole pool            30 at RS1_5 vs 30 in the union
PASS - GK: candidate sets are monotonically nested across horizons    nested=True
PASS - DEF: per-position candidate pool (union over horizons) == 40   40 in the union
PASS - DEF: the widest horizon RS1_5 carries the whole pool           40 at RS1_5 vs 40 in the union
PASS - DEF: candidate sets are monotonically nested across horizons   nested=True
PASS - MID: per-position candidate pool (union over horizons) == 41   41 in the union
PASS - MID: the widest horizon RS1_5 carries the whole pool           41 at RS1_5 vs 41 in the union
PASS - MID: candidate sets are monotonically nested across horizons   nested=True
PASS - FWD: per-position candidate pool (union over horizons) == 39   39 in the union
PASS - FWD: the widest horizon RS1_5 carries the whole pool           39 at RS1_5 vs 39 in the union
PASS - FWD: candidate sets are monotonically nested across horizons   nested=True
PASS - every player has exactly ONE final_class across all 16 files   offenders: 0
PASS - candidate sets agree with the upstream FEATURE_MANIFEST (cross-check) all 16 datasets agree with the manifest
```

## 8. Warnings / anomalies

- `0` constant and `0` near-constant feature-dataset cells were found. EXEC E01 records these and does **not** stop: no feature is removed at E01. They are carried into E07, where the frozen selector excludes a constant column with reason `unscoreable_constant`.
- Missingness is recorded, never imputed at this step. Imputation happens only inside a fit scope, from E06 onward.
- Descriptives differing from the NORMALIZED run is expected by design (PLAN 7.1) and is not an anomaly.

## 9. Deviations

```
NONE
```

## 10. Stage verdict

```
PASS
```


---

# E02 - Canonical ordering and the X / y / keys partition

## 1. Purpose

Impose the canonical row order that makes every later seeded operation reproducible, and separate predictors from target from provenance so that no later step can use an audit column as a feature.

## 2. Inputs actually used

```
data/pool/<DATASET_ID>.csv              x16
e01_pool_audit/pool_inventory.csv       (row counts, to compare against)
```

## 3. Operations performed

**The canonical row order**, applied unconditionally to all 16 datasets:

```
sorted(rows, key=lambda r: int(r["wyscout_id"]))      # stable, signed integer
```

`wyscout_id` **may be negative**, so a text sort would give a different order. The delivered files already satisfy the rule, but they are re-sorted anyway, because re-sorting is what makes the order verifiable rather than assumed (EXEC E02a). The written order is then **re-verified by reading every file back** and asserting strict ascent.

**The canonical player order** is the union of the four RS1 id sets, ascending by signed integer (EXEC E02b).

**The column partition** per dataset:

```
y     = final_class, encoded Regular->0 Elite->1 Superstar->2  (frozen dict,
        never re-derived from the data order)
X     = the candidate MODEL_FEATURE columns ONLY, in ORIGINAL POOL order
keys  = the full audit block for that horizon (7 / 8 / 9 / 11 columns)
```

`wyscout_id` is written as the first column of the `X` and `y` files as a **join key only**; it is an audit-block column, never a feature. `n_X` below counts candidate feature columns and excludes it, which is why the partition identity `n_X + n_keys + 1 == n_POOL` holds exactly.

Script: `scripts/e02_modeling.py`.

## 4. Commands executed

```
python scripts/e02_modeling.py
```

## 5. Outputs produced

```
e02_modeling_data/modeling/<DATASET_ID>_X.csv       x16
e02_modeling_data/modeling/<DATASET_ID>_y.csv       x16
e02_modeling_data/modeling/<DATASET_ID>_keys.csv    x16
e02_modeling_data/player_order.csv
e02_modeling_data/label_encoding.json
e02_modeling_data/column_partition_audit.csv
e02_modeling_data/row_order_checksums.txt
```

## 6. Realized results

### Column partition, all 16 datasets

| dataset_id | n_X | n_keys | +target | = n_POOL | reconciles |
|---|---:|---:|---:|---:|:-:|
| `GK_RS1` | 21 | 7 | 1 | 29 | yes |
| `GK_RS1_2` | 29 | 8 | 1 | 38 | yes |
| `GK_RS1_3` | 30 | 9 | 1 | 40 | yes |
| `GK_RS1_5` | 30 | 11 | 1 | 42 | yes |
| `DEF_RS1` | 30 | 7 | 1 | 38 | yes |
| `DEF_RS1_2` | 39 | 8 | 1 | 48 | yes |
| `DEF_RS1_3` | 40 | 9 | 1 | 50 | yes |
| `DEF_RS1_5` | 40 | 11 | 1 | 52 | yes |
| `MID_RS1` | 32 | 7 | 1 | 40 | yes |
| `MID_RS1_2` | 40 | 8 | 1 | 49 | yes |
| `MID_RS1_3` | 41 | 9 | 1 | 51 | yes |
| `MID_RS1_5` | 41 | 11 | 1 | 53 | yes |
| `FWD_RS1` | 30 | 7 | 1 | 38 | yes |
| `FWD_RS1_2` | 38 | 8 | 1 | 47 | yes |
| `FWD_RS1_3` | 39 | 9 | 1 | 49 | yes |
| `FWD_RS1_5` | 39 | 11 | 1 | 51 | yes |

### Canonical ordering evidence

```
players in the canonical order          2101
strictly increasing signed integer      True
negative wyscout_id values present      64 of 2101
integer order == text order             False   <- they DIFFER, so the integer
                                             rule is load-bearing
first 6 ids in canonical order          -195712, -161508, -146601, -145466, -142208, -132799
last 3 ids in canonical order           520774, 523653, 523935
```

### Row-order checksums

SHA-256 of the newline-joined ordered `wyscout_id` sequence, per dataset:

| dataset_id | row-order sha256 |
|---|---|
| `GK_RS1` | `e6915636c360d7f74dd2c332bcd46f8f1778bcf17f342e61165947fd4a4385bf` |
| `GK_RS1_2` | `e6915636c360d7f74dd2c332bcd46f8f1778bcf17f342e61165947fd4a4385bf` |
| `GK_RS1_3` | `e6915636c360d7f74dd2c332bcd46f8f1778bcf17f342e61165947fd4a4385bf` |
| `GK_RS1_5` | `e6915636c360d7f74dd2c332bcd46f8f1778bcf17f342e61165947fd4a4385bf` |
| `DEF_RS1` | `5992e1fcc425e097e6e7d41c005327ea534b57931b8a2086a8b212fd012a224e` |
| `DEF_RS1_2` | `085745876da2222a1e663f1917d39177013c013b4008924570847626ea536bff` |
| `DEF_RS1_3` | `408c76f8c2427987c32971d49d886adc9655fd7b431ba7d0c24b2284119e10ea` |
| `DEF_RS1_5` | `bf67bccd9646004aa4e26b0e634ec743a161abd672ece407f741ddb233fee740` |
| `MID_RS1` | `0e677de128e96bba581543f83f3ef3a4fae81bf816c39709f17e6998e88f29a4` |
| `MID_RS1_2` | `ecb2ee8c6e6eee9ff48b13ba5305f855d3fc494488e5053844224210211072d1` |
| `MID_RS1_3` | `09832062765f34cbb4a81e0e54f80c001756d75722de098e65f228de4e7663c9` |
| `MID_RS1_5` | `83d0449183a245c9ade54876914d37e6820b683a3216ba06f62ee83cfad70983` |
| `FWD_RS1` | `f2c87968f65c32dc797d77fd12b119977f2cc67f5331b4d01d8030e6fd04a735` |
| `FWD_RS1_2` | `1cc19eb3c0b38b4c5e59b637542bbe535dbccde39d6add2d25d91844196b788b` |
| `FWD_RS1_3` | `c1e5e80fafa75a7061409901f2b717a49d9c73a6ee8e44b94358b0e80cb19c1e` |
| `FWD_RS1_5` | `8666882c4882d35e3c5a2f535d6cac6e8a65399a25c60be1a4defb7bb5a4a9a8` |

### Label encoding

```
{"Regular": 0, "Elite": 1, "Superstar": 2}
one frozen dict, applied identically to all 16 datasets
```

## 7. PASS / STOP checks

149 assertions, listed individually.

```
PASS - GK_RS1: n_X + n_keys + 1 == n_POOL                               21 + 7 + 1 = 29 vs 29
PASS - GK_RS1: the candidate set and the audit block share no column    overlap: none
PASS - GK_RS1: final_class is in neither X nor keys                     in_X=False in_keys=False
PASS - GK_RS1: row count preserved from E01 (135)                       135 rows
PASS - GK_RS1: id set unchanged by sorting                              identical: True
PASS - GK_RS1: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - GK_RS1: X / y / keys are row-aligned on wyscout_id               aligned=True
PASS - GK_RS1: the 3 invariants are present in keys by exact name       wyscout_id/pos_horizon in keys; final_class is the y column
PASS - GK_RS1: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - GK_RS1_2: n_X + n_keys + 1 == n_POOL                             29 + 8 + 1 = 38 vs 38
PASS - GK_RS1_2: the candidate set and the audit block share no column  overlap: none
PASS - GK_RS1_2: final_class is in neither X nor keys                   in_X=False in_keys=False
PASS - GK_RS1_2: row count preserved from E01 (135)                     135 rows
PASS - GK_RS1_2: id set unchanged by sorting                            identical: True
PASS - GK_RS1_2: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - GK_RS1_2: X / y / keys are row-aligned on wyscout_id             aligned=True
PASS - GK_RS1_2: the 3 invariants are present in keys by exact name     wyscout_id/pos_horizon in keys; final_class is the y column
PASS - GK_RS1_2: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - GK_RS1_3: n_X + n_keys + 1 == n_POOL                             30 + 9 + 1 = 40 vs 40
PASS - GK_RS1_3: the candidate set and the audit block share no column  overlap: none
PASS - GK_RS1_3: final_class is in neither X nor keys                   in_X=False in_keys=False
PASS - GK_RS1_3: row count preserved from E01 (135)                     135 rows
PASS - GK_RS1_3: id set unchanged by sorting                            identical: True
PASS - GK_RS1_3: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - GK_RS1_3: X / y / keys are row-aligned on wyscout_id             aligned=True
PASS - GK_RS1_3: the 3 invariants are present in keys by exact name     wyscout_id/pos_horizon in keys; final_class is the y column
PASS - GK_RS1_3: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - GK_RS1_5: n_X + n_keys + 1 == n_POOL                             30 + 11 + 1 = 42 vs 42
PASS - GK_RS1_5: the candidate set and the audit block share no column  overlap: none
PASS - GK_RS1_5: final_class is in neither X nor keys                   in_X=False in_keys=False
PASS - GK_RS1_5: row count preserved from E01 (135)                     135 rows
PASS - GK_RS1_5: id set unchanged by sorting                            identical: True
PASS - GK_RS1_5: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - GK_RS1_5: X / y / keys are row-aligned on wyscout_id             aligned=True
PASS - GK_RS1_5: the 3 invariants are present in keys by exact name     wyscout_id/pos_horizon in keys; final_class is the y column
PASS - GK_RS1_5: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - DEF_RS1: n_X + n_keys + 1 == n_POOL                              30 + 7 + 1 = 38 vs 38
PASS - DEF_RS1: the candidate set and the audit block share no column   overlap: none
PASS - DEF_RS1: final_class is in neither X nor keys                    in_X=False in_keys=False
PASS - DEF_RS1: row count preserved from E01 (795)                      795 rows
PASS - DEF_RS1: id set unchanged by sorting                             identical: True
PASS - DEF_RS1: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - DEF_RS1: X / y / keys are row-aligned on wyscout_id              aligned=True
PASS - DEF_RS1: the 3 invariants are present in keys by exact name      wyscout_id/pos_horizon in keys; final_class is the y column
PASS - DEF_RS1: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - DEF_RS1_2: n_X + n_keys + 1 == n_POOL                            39 + 8 + 1 = 48 vs 48
PASS - DEF_RS1_2: the candidate set and the audit block share no column overlap: none
PASS - DEF_RS1_2: final_class is in neither X nor keys                  in_X=False in_keys=False
PASS - DEF_RS1_2: row count preserved from E01 (804)                    804 rows
PASS - DEF_RS1_2: id set unchanged by sorting                           identical: True
PASS - DEF_RS1_2: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - DEF_RS1_2: X / y / keys are row-aligned on wyscout_id            aligned=True
PASS - DEF_RS1_2: the 3 invariants are present in keys by exact name    wyscout_id/pos_horizon in keys; final_class is the y column
PASS - DEF_RS1_2: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - DEF_RS1_3: n_X + n_keys + 1 == n_POOL                            40 + 9 + 1 = 50 vs 50
PASS - DEF_RS1_3: the candidate set and the audit block share no column overlap: none
PASS - DEF_RS1_3: final_class is in neither X nor keys                  in_X=False in_keys=False
PASS - DEF_RS1_3: row count preserved from E01 (801)                    801 rows
PASS - DEF_RS1_3: id set unchanged by sorting                           identical: True
PASS - DEF_RS1_3: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - DEF_RS1_3: X / y / keys are row-aligned on wyscout_id            aligned=True
PASS - DEF_RS1_3: the 3 invariants are present in keys by exact name    wyscout_id/pos_horizon in keys; final_class is the y column
PASS - DEF_RS1_3: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - DEF_RS1_5: n_X + n_keys + 1 == n_POOL                            40 + 11 + 1 = 52 vs 52
PASS - DEF_RS1_5: the candidate set and the audit block share no column overlap: none
PASS - DEF_RS1_5: final_class is in neither X nor keys                  in_X=False in_keys=False
PASS - DEF_RS1_5: row count preserved from E01 (812)                    812 rows
PASS - DEF_RS1_5: id set unchanged by sorting                           identical: True
PASS - DEF_RS1_5: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - DEF_RS1_5: X / y / keys are row-aligned on wyscout_id            aligned=True
PASS - DEF_RS1_5: the 3 invariants are present in keys by exact name    wyscout_id/pos_horizon in keys; final_class is the y column
PASS - DEF_RS1_5: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - MID_RS1: n_X + n_keys + 1 == n_POOL                              32 + 7 + 1 = 40 vs 40
PASS - MID_RS1: the candidate set and the audit block share no column   overlap: none
PASS - MID_RS1: final_class is in neither X nor keys                    in_X=False in_keys=False
PASS - MID_RS1: row count preserved from E01 (681)                      681 rows
PASS - MID_RS1: id set unchanged by sorting                             identical: True
PASS - MID_RS1: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - MID_RS1: X / y / keys are row-aligned on wyscout_id              aligned=True
PASS - MID_RS1: the 3 invariants are present in keys by exact name      wyscout_id/pos_horizon in keys; final_class is the y column
PASS - MID_RS1: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - MID_RS1_2: n_X + n_keys + 1 == n_POOL                            40 + 8 + 1 = 49 vs 49
PASS - MID_RS1_2: the candidate set and the audit block share no column overlap: none
PASS - MID_RS1_2: final_class is in neither X nor keys                  in_X=False in_keys=False
PASS - MID_RS1_2: row count preserved from E01 (664)                    664 rows
PASS - MID_RS1_2: id set unchanged by sorting                           identical: True
PASS - MID_RS1_2: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - MID_RS1_2: X / y / keys are row-aligned on wyscout_id            aligned=True
PASS - MID_RS1_2: the 3 invariants are present in keys by exact name    wyscout_id/pos_horizon in keys; final_class is the y column
PASS - MID_RS1_2: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - MID_RS1_3: n_X + n_keys + 1 == n_POOL                            41 + 9 + 1 = 51 vs 51
PASS - MID_RS1_3: the candidate set and the audit block share no column overlap: none
PASS - MID_RS1_3: final_class is in neither X nor keys                  in_X=False in_keys=False
PASS - MID_RS1_3: row count preserved from E01 (658)                    658 rows
PASS - MID_RS1_3: id set unchanged by sorting                           identical: True
PASS - MID_RS1_3: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - MID_RS1_3: X / y / keys are row-aligned on wyscout_id            aligned=True
PASS - MID_RS1_3: the 3 invariants are present in keys by exact name    wyscout_id/pos_horizon in keys; final_class is the y column
PASS - MID_RS1_3: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - MID_RS1_5: n_X + n_keys + 1 == n_POOL                            41 + 11 + 1 = 53 vs 53
PASS - MID_RS1_5: the candidate set and the audit block share no column overlap: none
PASS - MID_RS1_5: final_class is in neither X nor keys                  in_X=False in_keys=False
PASS - MID_RS1_5: row count preserved from E01 (655)                    655 rows
PASS - MID_RS1_5: id set unchanged by sorting                           identical: True
PASS - MID_RS1_5: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - MID_RS1_5: X / y / keys are row-aligned on wyscout_id            aligned=True
PASS - MID_RS1_5: the 3 invariants are present in keys by exact name    wyscout_id/pos_horizon in keys; final_class is the y column
PASS - MID_RS1_5: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - FWD_RS1: n_X + n_keys + 1 == n_POOL                              30 + 7 + 1 = 38 vs 38
PASS - FWD_RS1: the candidate set and the audit block share no column   overlap: none
PASS - FWD_RS1: final_class is in neither X nor keys                    in_X=False in_keys=False
PASS - FWD_RS1: row count preserved from E01 (490)                      490 rows
PASS - FWD_RS1: id set unchanged by sorting                             identical: True
PASS - FWD_RS1: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - FWD_RS1: X / y / keys are row-aligned on wyscout_id              aligned=True
PASS - FWD_RS1: the 3 invariants are present in keys by exact name      wyscout_id/pos_horizon in keys; final_class is the y column
PASS - FWD_RS1: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - FWD_RS1_2: n_X + n_keys + 1 == n_POOL                            38 + 8 + 1 = 47 vs 47
PASS - FWD_RS1_2: the candidate set and the audit block share no column overlap: none
PASS - FWD_RS1_2: final_class is in neither X nor keys                  in_X=False in_keys=False
PASS - FWD_RS1_2: row count preserved from E01 (498)                    498 rows
PASS - FWD_RS1_2: id set unchanged by sorting                           identical: True
PASS - FWD_RS1_2: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - FWD_RS1_2: X / y / keys are row-aligned on wyscout_id            aligned=True
PASS - FWD_RS1_2: the 3 invariants are present in keys by exact name    wyscout_id/pos_horizon in keys; final_class is the y column
PASS - FWD_RS1_2: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - FWD_RS1_3: n_X + n_keys + 1 == n_POOL                            39 + 9 + 1 = 49 vs 49
PASS - FWD_RS1_3: the candidate set and the audit block share no column overlap: none
PASS - FWD_RS1_3: final_class is in neither X nor keys                  in_X=False in_keys=False
PASS - FWD_RS1_3: row count preserved from E01 (507)                    507 rows
PASS - FWD_RS1_3: id set unchanged by sorting                           identical: True
PASS - FWD_RS1_3: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - FWD_RS1_3: X / y / keys are row-aligned on wyscout_id            aligned=True
PASS - FWD_RS1_3: the 3 invariants are present in keys by exact name    wyscout_id/pos_horizon in keys; final_class is the y column
PASS - FWD_RS1_3: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - FWD_RS1_5: n_X + n_keys + 1 == n_POOL                            39 + 11 + 1 = 51 vs 51
PASS - FWD_RS1_5: the candidate set and the audit block share no column overlap: none
PASS - FWD_RS1_5: final_class is in neither X nor keys                  in_X=False in_keys=False
PASS - FWD_RS1_5: row count preserved from E01 (499)                    499 rows
PASS - FWD_RS1_5: id set unchanged by sorting                           identical: True
PASS - FWD_RS1_5: written row order is strictly ascending signed-int wyscout_id verified by reading the file back
PASS - FWD_RS1_5: X / y / keys are row-aligned on wyscout_id            aligned=True
PASS - FWD_RS1_5: the 3 invariants are present in keys by exact name    wyscout_id/pos_horizon in keys; final_class is the y column
PASS - FWD_RS1_5: label encoding is the frozen Regular=0/Elite=1/Superstar=2 [('Elite', 1), ('Regular', 0), ('Superstar', 2)]
PASS - player_order.csv has exactly 2101 rows                           2101 rows
PASS - player_order.csv is strictly increasing signed-int wyscout_id    strictly_increasing=True
PASS - the label encoding is identical across all 16 datasets           one frozen dict, applied uniformly: {'Regular': 0, 'Elite': 1, 'Superstar': 2}
PASS - negative wyscout_id values exist, so the integer sort is load-bearing 64 of 2101 ids are negative
PASS - integer order differs from text order (the trap EXEC E02a warns about) differs=True
```

## 8. Warnings / anomalies

- `64` of the 2101 `wyscout_id` values are **negative**, and the integer order genuinely differs from the text order. Had the sort been done as text, every downstream seeded split would have been different but equally "valid-looking". This is the single most dangerous silent failure in the whole procedure, and it is now closed by an explicit assertion.
- `X` values differing from the NORMALIZED run is the intended difference (PLAN 7.1). `y`, and the three invariant columns of `keys`, must not differ; that is checked at E03.

## 9. Deviations

```
NONE
```

## 10. Stage verdict

```
PASS
```


---

# E03 - Invariant fingerprints and the cross-check

## 1. Purpose

Prove, before any random structure is generated, that both researchers hold the same population with the same cohorts and the same labels - so that the independently generated split and folds are guaranteed to be the same assignments.

## 2. Inputs actually used

```
e02_modeling_data/modeling/<DATASET_ID>_keys.csv    x16
e02_modeling_data/modeling/<DATASET_ID>_y.csv       x16
```

**Exactly three fields are read**: `wyscout_id`, `pos_horizon`, `final_class`. No feature value is read, and no representation-dependent column is touched.

## 3. Operations performed

```
per dataset, in canonical row order:
    line    = "{wyscout_id}|{pos_horizon}|{final_class}"
              wyscout_id as a decimal signed-integer string, no padding,
                         no plus sign   -> int() then %d
              final_class as the LABEL STRING, not the 0/1/2 code
    payload = "\n".join(lines)          NO trailing newline
    FP      = sha256(payload.encode("utf-8")).hexdigest()

package, over the 16 datasets in the frozen order:
    line    = "{dataset_id}:{FP}"
    payload = "\n".join(the 16 lines)   NO trailing newline
    FP_PACKAGE = sha256(payload).hexdigest()
```

The canonical order was re-asserted on read rather than trusted. Two additional checks were run: the whole computation was repeated and compared for determinism, and `GK_RS1` was re-hashed with its rows reversed to demonstrate that the serialization really is order-sensitive.

Script: `scripts/e03_fingerprints.py`.

## 4. Commands executed

```
python scripts/e03_fingerprints.py
```

## 5. Outputs produced

```
e03_fingerprints/cohort_target_fingerprints.csv
e03_fingerprints/package_fingerprint.txt
e03_fingerprints/fingerprint_exchange.md
```

## 6. Realized results

### The 16 per-dataset fingerprints

| dataset_id | rows | fingerprint (sha256) |
|---|---:|---|
| `GK_RS1` | 135 | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` |
| `GK_RS1_2` | 135 | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` |
| `GK_RS1_3` | 135 | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` |
| `GK_RS1_5` | 135 | `d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc` |
| `DEF_RS1` | 795 | `6a8304d3ebf5997215719ea5821c9aed220c4bf3366d3dec07419bfab50f91ed` |
| `DEF_RS1_2` | 804 | `8931b18f9ee8a02cfba54d382d0ca6e81fd4a13b8f1882f42b9d08e2c2611280` |
| `DEF_RS1_3` | 801 | `fb5c6a99825e33e70572fa4c11aad147b9ac839159f37bc9d15f5375c08377ec` |
| `DEF_RS1_5` | 812 | `cd5dec8ec5ebd284b5a2be27851a537f86d74451d5702ee1c8d9cbb8f1cf0373` |
| `MID_RS1` | 681 | `c7638c3bd46216543f1eab35a73a4559a9a64855c093a6d1e913f5b46b8b7c81` |
| `MID_RS1_2` | 664 | `ee480d735ebeae142667cd179e1355a7a116d3e371e2985338d343c5caed6b03` |
| `MID_RS1_3` | 658 | `88be802b781cb0129068768a1da90ed25954ff50b6a70cec1e4f018239d625d5` |
| `MID_RS1_5` | 655 | `79f7e5a3961383cf8029f4225176fc34511dc08d0f7a5eb147f1889293910121` |
| `FWD_RS1` | 490 | `d12e48a3dc3b0aa5831ca1d13453e9dcdfa25991c2aaec7bdf9d9abdd5aa1e03` |
| `FWD_RS1_2` | 498 | `b4386568067e6fbe5e84bdfcf84957577ecf953e62d6c317193021d7567ac7be` |
| `FWD_RS1_3` | 507 | `d569fb87f320794036eed1255aa399d5fc0a13850791061442df9ac4aab7a6c9` |
| `FWD_RS1_5` | 499 | `c39b065c80d23648dd210393afca2aad321366f27897931b288781c6cdc01dd8` |

### The package fingerprint

```
FP_PACKAGE = 610441e2d01b0558e177efc989f63721e788318cd27f90fbfe3d8c2b52009940
```

### Verification evidence

```
recomputation reproduces all 16 digests        True
reversing GK_RS1 rows changes its digest       True
    canonical  d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc
    reversed   c89e9acb6adc4b519711ae7561466fc59b8d8dfdf692f9e00c728e80604b63f7
```

Note that the four GK datasets do **not** share a digest even though every horizon holds the same players: `pos_horizon` is per-horizon, so a player who switched cohort changes the line content. That is the intended sensitivity.

## 7. PASS / STOP checks

```
PASS - GK_RS1: fingerprint computed over exactly 3 invariant fields   135 rows, sha256 d90fc808a45a1e83...
PASS - GK_RS1_2: fingerprint computed over exactly 3 invariant fields 135 rows, sha256 d90fc808a45a1e83...
PASS - GK_RS1_3: fingerprint computed over exactly 3 invariant fields 135 rows, sha256 d90fc808a45a1e83...
PASS - GK_RS1_5: fingerprint computed over exactly 3 invariant fields 135 rows, sha256 d90fc808a45a1e83...
PASS - DEF_RS1: fingerprint computed over exactly 3 invariant fields  795 rows, sha256 6a8304d3ebf59972...
PASS - DEF_RS1_2: fingerprint computed over exactly 3 invariant fields 804 rows, sha256 8931b18f9ee8a02c...
PASS - DEF_RS1_3: fingerprint computed over exactly 3 invariant fields 801 rows, sha256 fb5c6a99825e33e7...
PASS - DEF_RS1_5: fingerprint computed over exactly 3 invariant fields 812 rows, sha256 cd5dec8ec5ebd284...
PASS - MID_RS1: fingerprint computed over exactly 3 invariant fields  681 rows, sha256 c7638c3bd4621654...
PASS - MID_RS1_2: fingerprint computed over exactly 3 invariant fields 664 rows, sha256 ee480d735ebeae14...
PASS - MID_RS1_3: fingerprint computed over exactly 3 invariant fields 658 rows, sha256 88be802b781cb012...
PASS - MID_RS1_5: fingerprint computed over exactly 3 invariant fields 655 rows, sha256 79f7e5a3961383cf...
PASS - FWD_RS1: fingerprint computed over exactly 3 invariant fields  490 rows, sha256 d12e48a3dc3b0aa5...
PASS - FWD_RS1_2: fingerprint computed over exactly 3 invariant fields 498 rows, sha256 b4386568067e6fbe...
PASS - FWD_RS1_3: fingerprint computed over exactly 3 invariant fields 507 rows, sha256 d569fb87f3207940...
PASS - FWD_RS1_5: fingerprint computed over exactly 3 invariant fields 499 rows, sha256 c39b065c80d23648...
PASS - all 16 per-dataset fingerprints computed                       16 of 16
PASS - package fingerprint computed over the 16 in frozen dataset order 610441e2d01b0558e177efc9...
PASS - fingerprints reproduce on recomputation                        identical=True
PASS - the serialization is order-sensitive, as specified             reversed rows give a different digest: True
PASS - no feature value was read at this step                         only wyscout_id, pos_horizon, final_class
PEND - partner NORMALIZED fingerprints available for comparison       PENDING
```

## 8. Warnings / anomalies

- The NORMALIZED researcher's fingerprints are not available. A search under `research/academic_research/` for any partner-hash file found nothing outside this run. **No PASS is fabricated for the cross-researcher comparison.**
- Equality is explicitly **not** inferred from matching counts. Identical N and identical class totals are necessary but not sufficient - they do not prove that the same individuals carry the same cohorts and the same labels.

## 9. Deviations

```
NONE
```

## 10. Stage verdict

```
PASS - PARTNER CROSS-CHECK PENDING
```

Every local assertion passed. EXEC E03 permits continuing to E04 on the local evidence; the partner comparison is a separate gate recorded as `PARTNER COMPARISON = PENDING` in `e03_fingerprints/fingerprint_exchange.md`.


---

# E04 - The player-level train/test split

## 1. Purpose

Create the single canonical held-out split, once, at player level, and measure it. **From the moment this step completes the TEST players are sealed until E10.**

## 2. Inputs actually used

```
e02_modeling_data/player_order.csv                 the canonical player order
e02_modeling_data/modeling/<DATASET_ID>_keys.csv    pos_horizon per dataset
e02_modeling_data/modeling/<DATASET_ID>_y.csv       final_class
```

Three fields only: `wyscout_id`, `pos_horizon`, `final_class`. **No feature value is read at this step.**

## 3. Operations performed

```python
players  = player_order.csv            # 2,101, ascending signed-int id
stratum  = [cohort_rs1[p] + "|" + cls[p] for p in players]

train_ids, test_ids = train_test_split(
        players,
        test_size   = 0.20,     # FLOAT, never an integer
        random_state= 42,
        stratify    = stratum)  # element-wise aligned with `players`
```

`train_test_split` returns `(train, test)`; the **second** return value is TEST. The ordering of `players` and the element-wise alignment of `stratum` are asserted before the call - this is the most order-sensitive operation in the study. The split was then regenerated and compared, to prove reproducibility rather than assume it.

Script: `scripts/e04_split.py`.

## 4. Commands executed

```
python scripts/e04_split.py
```

## 5. Outputs produced

```
e04_split/SPLIT_MANIFEST.csv
e04_split/split_player_level.csv
e04_split/realized_split_composition.csv
e04_split/cohort_change_by_dataset.csv
e04_split/stratum_composition.csv
e04_split/SPLIT_README.md
e04_split/H_SPLIT.txt
```

## 6. Realized results

```
realized population      2101
realized TRAIN           1680
realized TEST            421
realized TEST fraction   0.200381
```

Nothing above was asserted in advance; every figure is read from the generated assignment, exactly as PLAN 8.1 requires.

### The 12 strata

| stratum | total | train | test |
|---|---:|---:|---:|
| `GK|Regular` | 88 | 70 | 18 |
| `GK|Elite` | 37 | 30 | 7 |
| `GK|Superstar` | 10 | 8 | 2 |
| `DEF|Regular` | 656 | 524 | 132 |
| `DEF|Elite` | 116 | 93 | 23 |
| `DEF|Superstar` | 23 | 18 | 5 |
| `MID|Regular` | 540 | 432 | 108 |
| `MID|Elite` | 116 | 93 | 23 |
| `MID|Superstar` | 25 | 20 | 5 |
| `FWD|Regular` | 369 | 295 | 74 |
| `FWD|Elite` | 105 | 84 | 21 |
| `FWD|Superstar` | 16 | 13 | 3 |

### Train / test composition, all 16 datasets

| dataset_id | N | train | test | tr Reg | tr Eli | tr Sup | te Reg | te Eli | te Sup |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `GK_RS1` | 135 | 108 | 27 | 70 | 30 | 8 | 18 | 7 | 2 |
| `GK_RS1_2` | 135 | 108 | 27 | 70 | 30 | 8 | 18 | 7 | 2 |
| `GK_RS1_3` | 135 | 108 | 27 | 70 | 30 | 8 | 18 | 7 | 2 |
| `GK_RS1_5` | 135 | 108 | 27 | 70 | 30 | 8 | 18 | 7 | 2 |
| `DEF_RS1` | 795 | 635 | 160 | 524 | 93 | 18 | 132 | 23 | 5 |
| `DEF_RS1_2` | 804 | 642 | 162 | 537 | 88 | 17 | 135 | 23 | 4 |
| `DEF_RS1_3` | 801 | 640 | 161 | 534 | 88 | 18 | 136 | 21 | 4 |
| `DEF_RS1_5` | 812 | 649 | 163 | 542 | 89 | 18 | 138 | 21 | 4 |
| `MID_RS1` | 681 | 545 | 136 | 432 | 93 | 20 | 108 | 23 | 5 |
| `MID_RS1_2` | 664 | 532 | 132 | 424 | 88 | 20 | 102 | 25 | 5 |
| `MID_RS1_3` | 658 | 528 | 130 | 420 | 88 | 20 | 99 | 27 | 4 |
| `MID_RS1_5` | 655 | 525 | 130 | 416 | 90 | 19 | 99 | 27 | 4 |
| `FWD_RS1` | 490 | 392 | 98 | 295 | 84 | 13 | 74 | 21 | 3 |
| `FWD_RS1_2` | 498 | 398 | 100 | 290 | 94 | 14 | 77 | 19 | 4 |
| `FWD_RS1_3` | 507 | 404 | 103 | 297 | 94 | 13 | 79 | 19 | 5 |
| `FWD_RS1_5` | 499 | 398 | 101 | 293 | 91 | 14 | 77 | 19 | 5 |

### Test class proportion, deviation from the full dataset

| dataset_id | Regular | Elite | Superstar |
|---|---:|---:|---:|
| `GK_RS1` | +1.4815 | -1.4815 | +0.0000 |
| `GK_RS1_2` | +1.4815 | -1.4815 | +0.0000 |
| `GK_RS1_3` | +1.4815 | -1.4815 | +0.0000 |
| `GK_RS1_5` | +1.4815 | -1.4815 | +0.0000 |
| `DEF_RS1` | -0.0157 | -0.2162 | +0.2319 |
| `DEF_RS1_2` | -0.2488 | +0.3916 | -0.1428 |
| `DEF_RS1_3` | +0.8266 | -0.5645 | -0.2621 |
| `DEF_RS1_5` | +0.9187 | -0.6634 | -0.2554 |
| `MID_RS1` | +0.1166 | -0.1220 | +0.0054 |
| `MID_RS1_2` | -1.9441 | +1.9213 | +0.0228 |
| `MID_RS1_3` | -2.7215 | +3.2920 | -0.5705 |
| `MID_RS1_5` | -2.4721 | +2.9066 | -0.4345 |
| `FWD_RS1` | +0.2041 | +0.0000 | -0.2041 |
| `FWD_RS1_2` | +3.3052 | -3.6908 | +0.3855 |
| `FWD_RS1_3` | +2.5373 | -3.8414 | +1.3041 |
| `FWD_RS1_5` | +2.0893 | -3.2322 | +1.1429 |

### Position counts in TRAIN and TEST (by RS1 cohort)

```
cohort    total    train     test
GK          135      108       27
DEF         795      635      160
MID         681      545      136
FWD         490      392       98
```

### Cohort change relative to RS1, per dataset

```
dataset_id   players whose cohort differs from their RS1 cohort
GK_RS1       0
GK_RS1_2     0
GK_RS1_3     0
GK_RS1_5     0
DEF_RS1      0
DEF_RS1_2    32
DEF_RS1_3    31
DEF_RS1_5    47
MID_RS1      0
MID_RS1_2    63
MID_RS1_3    67
MID_RS1_5    85
FWD_RS1      0
FWD_RS1_2    63
FWD_RS1_3    77
FWD_RS1_5    92
```

### H_SPLIT (for the E05 exchange)

```
H_SPLIT = f4bde01741e1cdc545be1bee3b085cd07ba23212ec9481f33756bf25ede1d2e3
```

## 7. PASS / STOP checks

134 assertions, listed individually.

```
PASS - GK_RS1: class Regular has >=1 TEST member                n_test_Regular = 18
PASS - GK_RS1: class Regular has >=1 TRAIN member               n_train_Regular = 70
PASS - GK_RS1: class Elite has >=1 TEST member                  n_test_Elite = 7
PASS - GK_RS1: class Elite has >=1 TRAIN member                 n_train_Elite = 30
PASS - GK_RS1: class Superstar has >=1 TEST member              n_test_Superstar = 2
PASS - GK_RS1: class Superstar has >=1 TRAIN member             n_train_Superstar = 8
PASS - GK_RS1: no player on both sides                          overlap=0
PASS - GK_RS1: TRAIN + TEST == the dataset                      108 + 27 = 135
PASS - GK_RS1_2: class Regular has >=1 TEST member              n_test_Regular = 18
PASS - GK_RS1_2: class Regular has >=1 TRAIN member             n_train_Regular = 70
PASS - GK_RS1_2: class Elite has >=1 TEST member                n_test_Elite = 7
PASS - GK_RS1_2: class Elite has >=1 TRAIN member               n_train_Elite = 30
PASS - GK_RS1_2: class Superstar has >=1 TEST member            n_test_Superstar = 2
PASS - GK_RS1_2: class Superstar has >=1 TRAIN member           n_train_Superstar = 8
PASS - GK_RS1_2: no player on both sides                        overlap=0
PASS - GK_RS1_2: TRAIN + TEST == the dataset                    108 + 27 = 135
PASS - GK_RS1_3: class Regular has >=1 TEST member              n_test_Regular = 18
PASS - GK_RS1_3: class Regular has >=1 TRAIN member             n_train_Regular = 70
PASS - GK_RS1_3: class Elite has >=1 TEST member                n_test_Elite = 7
PASS - GK_RS1_3: class Elite has >=1 TRAIN member               n_train_Elite = 30
PASS - GK_RS1_3: class Superstar has >=1 TEST member            n_test_Superstar = 2
PASS - GK_RS1_3: class Superstar has >=1 TRAIN member           n_train_Superstar = 8
PASS - GK_RS1_3: no player on both sides                        overlap=0
PASS - GK_RS1_3: TRAIN + TEST == the dataset                    108 + 27 = 135
PASS - GK_RS1_5: class Regular has >=1 TEST member              n_test_Regular = 18
PASS - GK_RS1_5: class Regular has >=1 TRAIN member             n_train_Regular = 70
PASS - GK_RS1_5: class Elite has >=1 TEST member                n_test_Elite = 7
PASS - GK_RS1_5: class Elite has >=1 TRAIN member               n_train_Elite = 30
PASS - GK_RS1_5: class Superstar has >=1 TEST member            n_test_Superstar = 2
PASS - GK_RS1_5: class Superstar has >=1 TRAIN member           n_train_Superstar = 8
PASS - GK_RS1_5: no player on both sides                        overlap=0
PASS - GK_RS1_5: TRAIN + TEST == the dataset                    108 + 27 = 135
PASS - DEF_RS1: class Regular has >=1 TEST member               n_test_Regular = 132
PASS - DEF_RS1: class Regular has >=1 TRAIN member              n_train_Regular = 524
PASS - DEF_RS1: class Elite has >=1 TEST member                 n_test_Elite = 23
PASS - DEF_RS1: class Elite has >=1 TRAIN member                n_train_Elite = 93
PASS - DEF_RS1: class Superstar has >=1 TEST member             n_test_Superstar = 5
PASS - DEF_RS1: class Superstar has >=1 TRAIN member            n_train_Superstar = 18
PASS - DEF_RS1: no player on both sides                         overlap=0
PASS - DEF_RS1: TRAIN + TEST == the dataset                     635 + 160 = 795
PASS - DEF_RS1_2: class Regular has >=1 TEST member             n_test_Regular = 135
PASS - DEF_RS1_2: class Regular has >=1 TRAIN member            n_train_Regular = 537
PASS - DEF_RS1_2: class Elite has >=1 TEST member               n_test_Elite = 23
PASS - DEF_RS1_2: class Elite has >=1 TRAIN member              n_train_Elite = 88
PASS - DEF_RS1_2: class Superstar has >=1 TEST member           n_test_Superstar = 4
PASS - DEF_RS1_2: class Superstar has >=1 TRAIN member          n_train_Superstar = 17
PASS - DEF_RS1_2: no player on both sides                       overlap=0
PASS - DEF_RS1_2: TRAIN + TEST == the dataset                   642 + 162 = 804
PASS - DEF_RS1_3: class Regular has >=1 TEST member             n_test_Regular = 136
PASS - DEF_RS1_3: class Regular has >=1 TRAIN member            n_train_Regular = 534
PASS - DEF_RS1_3: class Elite has >=1 TEST member               n_test_Elite = 21
PASS - DEF_RS1_3: class Elite has >=1 TRAIN member              n_train_Elite = 88
PASS - DEF_RS1_3: class Superstar has >=1 TEST member           n_test_Superstar = 4
PASS - DEF_RS1_3: class Superstar has >=1 TRAIN member          n_train_Superstar = 18
PASS - DEF_RS1_3: no player on both sides                       overlap=0
PASS - DEF_RS1_3: TRAIN + TEST == the dataset                   640 + 161 = 801
PASS - DEF_RS1_5: class Regular has >=1 TEST member             n_test_Regular = 138
PASS - DEF_RS1_5: class Regular has >=1 TRAIN member            n_train_Regular = 542
PASS - DEF_RS1_5: class Elite has >=1 TEST member               n_test_Elite = 21
PASS - DEF_RS1_5: class Elite has >=1 TRAIN member              n_train_Elite = 89
PASS - DEF_RS1_5: class Superstar has >=1 TEST member           n_test_Superstar = 4
PASS - DEF_RS1_5: class Superstar has >=1 TRAIN member          n_train_Superstar = 18
PASS - DEF_RS1_5: no player on both sides                       overlap=0
PASS - DEF_RS1_5: TRAIN + TEST == the dataset                   649 + 163 = 812
PASS - MID_RS1: class Regular has >=1 TEST member               n_test_Regular = 108
PASS - MID_RS1: class Regular has >=1 TRAIN member              n_train_Regular = 432
PASS - MID_RS1: class Elite has >=1 TEST member                 n_test_Elite = 23
PASS - MID_RS1: class Elite has >=1 TRAIN member                n_train_Elite = 93
PASS - MID_RS1: class Superstar has >=1 TEST member             n_test_Superstar = 5
PASS - MID_RS1: class Superstar has >=1 TRAIN member            n_train_Superstar = 20
PASS - MID_RS1: no player on both sides                         overlap=0
PASS - MID_RS1: TRAIN + TEST == the dataset                     545 + 136 = 681
PASS - MID_RS1_2: class Regular has >=1 TEST member             n_test_Regular = 102
PASS - MID_RS1_2: class Regular has >=1 TRAIN member            n_train_Regular = 424
PASS - MID_RS1_2: class Elite has >=1 TEST member               n_test_Elite = 25
PASS - MID_RS1_2: class Elite has >=1 TRAIN member              n_train_Elite = 88
PASS - MID_RS1_2: class Superstar has >=1 TEST member           n_test_Superstar = 5
PASS - MID_RS1_2: class Superstar has >=1 TRAIN member          n_train_Superstar = 20
PASS - MID_RS1_2: no player on both sides                       overlap=0
PASS - MID_RS1_2: TRAIN + TEST == the dataset                   532 + 132 = 664
PASS - MID_RS1_3: class Regular has >=1 TEST member             n_test_Regular = 99
PASS - MID_RS1_3: class Regular has >=1 TRAIN member            n_train_Regular = 420
PASS - MID_RS1_3: class Elite has >=1 TEST member               n_test_Elite = 27
PASS - MID_RS1_3: class Elite has >=1 TRAIN member              n_train_Elite = 88
PASS - MID_RS1_3: class Superstar has >=1 TEST member           n_test_Superstar = 4
PASS - MID_RS1_3: class Superstar has >=1 TRAIN member          n_train_Superstar = 20
PASS - MID_RS1_3: no player on both sides                       overlap=0
PASS - MID_RS1_3: TRAIN + TEST == the dataset                   528 + 130 = 658
PASS - MID_RS1_5: class Regular has >=1 TEST member             n_test_Regular = 99
PASS - MID_RS1_5: class Regular has >=1 TRAIN member            n_train_Regular = 416
PASS - MID_RS1_5: class Elite has >=1 TEST member               n_test_Elite = 27
PASS - MID_RS1_5: class Elite has >=1 TRAIN member              n_train_Elite = 90
PASS - MID_RS1_5: class Superstar has >=1 TEST member           n_test_Superstar = 4
PASS - MID_RS1_5: class Superstar has >=1 TRAIN member          n_train_Superstar = 19
PASS - MID_RS1_5: no player on both sides                       overlap=0
PASS - MID_RS1_5: TRAIN + TEST == the dataset                   525 + 130 = 655
PASS - FWD_RS1: class Regular has >=1 TEST member               n_test_Regular = 74
PASS - FWD_RS1: class Regular has >=1 TRAIN member              n_train_Regular = 295
PASS - FWD_RS1: class Elite has >=1 TEST member                 n_test_Elite = 21
PASS - FWD_RS1: class Elite has >=1 TRAIN member                n_train_Elite = 84
PASS - FWD_RS1: class Superstar has >=1 TEST member             n_test_Superstar = 3
PASS - FWD_RS1: class Superstar has >=1 TRAIN member            n_train_Superstar = 13
PASS - FWD_RS1: no player on both sides                         overlap=0
PASS - FWD_RS1: TRAIN + TEST == the dataset                     392 + 98 = 490
PASS - FWD_RS1_2: class Regular has >=1 TEST member             n_test_Regular = 77
PASS - FWD_RS1_2: class Regular has >=1 TRAIN member            n_train_Regular = 290
PASS - FWD_RS1_2: class Elite has >=1 TEST member               n_test_Elite = 19
PASS - FWD_RS1_2: class Elite has >=1 TRAIN member              n_train_Elite = 94
PASS - FWD_RS1_2: class Superstar has >=1 TEST member           n_test_Superstar = 4
PASS - FWD_RS1_2: class Superstar has >=1 TRAIN member          n_train_Superstar = 14
PASS - FWD_RS1_2: no player on both sides                       overlap=0
PASS - FWD_RS1_2: TRAIN + TEST == the dataset                   398 + 100 = 498
PASS - FWD_RS1_3: class Regular has >=1 TEST member             n_test_Regular = 79
PASS - FWD_RS1_3: class Regular has >=1 TRAIN member            n_train_Regular = 297
PASS - FWD_RS1_3: class Elite has >=1 TEST member               n_test_Elite = 19
PASS - FWD_RS1_3: class Elite has >=1 TRAIN member              n_train_Elite = 94
PASS - FWD_RS1_3: class Superstar has >=1 TEST member           n_test_Superstar = 5
PASS - FWD_RS1_3: class Superstar has >=1 TRAIN member          n_train_Superstar = 13
PASS - FWD_RS1_3: no player on both sides                       overlap=0
PASS - FWD_RS1_3: TRAIN + TEST == the dataset                   404 + 103 = 507
PASS - FWD_RS1_5: class Regular has >=1 TEST member             n_test_Regular = 77
PASS - FWD_RS1_5: class Regular has >=1 TRAIN member            n_train_Regular = 293
PASS - FWD_RS1_5: class Elite has >=1 TEST member               n_test_Elite = 19
PASS - FWD_RS1_5: class Elite has >=1 TRAIN member              n_train_Elite = 91
PASS - FWD_RS1_5: class Superstar has >=1 TEST member           n_test_Superstar = 5
PASS - FWD_RS1_5: class Superstar has >=1 TRAIN member          n_train_Superstar = 14
PASS - FWD_RS1_5: no player on both sides                       overlap=0
PASS - FWD_RS1_5: TRAIN + TEST == the dataset                   398 + 101 = 499
PASS - manifest coverage: every player at every horizon exactly once 8404 rows, expected 8404; max multiplicity 1
PASS - the TEST player set is identical across all four horizons sizes: {'RS1': 421, 'RS1_2': 421, 'RS1_3': 421, 'RS1_5': 421}
PASS - TRAIN union TEST == the 2101 population                  train=1680 test=421 overlap=0
PASS - the split used test_size=0.20 as a FLOAT and random_state=42 test_size=0.2 random_state=42
PASS - the stratification variable has exactly 12 strata        12 strata
PASS - the split reproduces exactly on regeneration             identical=True
```

## 8. Warnings / anomalies

- The smallest realized TEST Superstar supports are: `GK_RS1` = 2, `GK_RS1_2` = 2, `GK_RS1_3` = 2, `GK_RS1_5` = 2. These are **small but non-zero**, so no stop condition fires. EXEC E04 is explicit: small-but-non-zero minority support is **reported, not fixed** - never resampled, never regenerated, and no second split is created for a weaker horizon.
- The realized TEST size is 421, i.e. a realized fraction of 0.2004 rather than exactly 0.20. With a float `test_size` scikit-learn allocates `ceil(0.20 x n)` and then distributes it across the 12 strata, so neither the total nor the composition follows from simple rounding. This is expected and is why PLAN 8.1 forbids asserting an expected N.

## 9. Deviations

```
NONE
```

## 10. Stage verdict

```
PASS
```

**TEST IS NOW SEALED.** Only the structural measurements above were taken - identifiers, cohorts, class counts and proportions. No TEST feature value was read, and no model exists.


---

# E05 - K, outer folds, both inner split sets and the SMOTE plan

## 1. Purpose

Generate the complete shared random structure, persisted by `wyscout_id`, so that all four algorithms and both representations are genuinely paired.

## 2. Inputs actually used

```
e04_split/SPLIT_MANIFEST.csv      the TRAIN/TEST assignment
e04_split/H_SPLIT.txt             carried into the five-hash bundle
```

Fields read: `wyscout_id`, `final_class`, `split`, `dataset_id`. **No feature value is read; nothing is fitted or resampled.**

## 3. Operations performed

```python
# (a) K per dataset
m_D = smallest class count among the dataset's TRAIN players
K   = min(10, m_D)                       # "10 where valid, else max valid"

# (b) outer folds - fold_index is 0-BASED
ids = TRAIN players, ascending signed-integer wyscout_id
y   = final_class_encoded, element-wise aligned
StratifiedKFold(n_splits=K, shuffle=True, random_state=42)

# (c) inner CV split, per (dataset, fold)
train_test_split(otr_sorted, test_size=0.20,
                 random_state=42 + fold_index,   # 0-based -> 42..51
                 stratify=y_o)

# (d) the final inner split, per dataset
train_test_split(ids, test_size=0.20, random_state=42, stratify=y)

# (e) the SMOTE plan
m_inner = smallest class count across ALL inner-training sets of that dataset
          (the K CV inner-training sets AND the final one)
k_D     = min(5, m_inner - 1)            # one value per dataset, never per fold
```

Every id array handed to a seeded function was re-sorted ascending by signed integer with `y` aligned element-wise. The entire structure was then **regenerated from scratch and the five hashes compared**, to prove determinism rather than assume it.

Script: `scripts/e05_folds.py`.

## 4. Commands executed

```
python scripts/e05_folds.py
```

## 5. Outputs produced

```
e05_folds/cv_plan.csv
e05_folds/OUTER_FOLDS.csv
e05_folds/INNER_SPLITS_CV.csv
e05_folds/INNER_SPLIT_FINAL.csv
e05_folds/smote_neighborhood.csv
e05_folds/fold_support.csv
e05_folds/assignment_hashes.txt
e05_folds/hash_exchange.md
```

## 6. Realized results

### K and the SMOTE plan, per dataset

| dataset_id | n_train | min TRAIN class | K | K reason | min inner-train minority | SMOTE k |
|---|---:|---:|---:|---|---:|---:|
| `GK_RS1` | 108 | 8 | 8 | reduced to max valid | 5 | 4 |
| `GK_RS1_2` | 108 | 8 | 8 | reduced to max valid | 5 | 4 |
| `GK_RS1_3` | 108 | 8 | 8 | reduced to max valid | 5 | 4 |
| `GK_RS1_5` | 108 | 8 | 8 | reduced to max valid | 5 | 4 |
| `DEF_RS1` | 635 | 18 | 10 | paper default | 13 | 5 |
| `DEF_RS1_2` | 642 | 17 | 10 | paper default | 12 | 5 |
| `DEF_RS1_3` | 640 | 18 | 10 | paper default | 13 | 5 |
| `DEF_RS1_5` | 649 | 18 | 10 | paper default | 13 | 5 |
| `MID_RS1` | 545 | 20 | 10 | paper default | 14 | 5 |
| `MID_RS1_2` | 532 | 20 | 10 | paper default | 14 | 5 |
| `MID_RS1_3` | 528 | 20 | 10 | paper default | 14 | 5 |
| `MID_RS1_5` | 525 | 19 | 10 | paper default | 13 | 5 |
| `FWD_RS1` | 392 | 13 | 10 | paper default | 9 | 5 |
| `FWD_RS1_2` | 398 | 14 | 10 | paper default | 10 | 5 |
| `FWD_RS1_3` | 404 | 13 | 10 | paper default | 9 | 5 |
| `FWD_RS1_5` | 398 | 14 | 10 | paper default | 10 | 5 |

### Support per scope - the final inner split of every dataset

| dataset_id | scope | n | Regular | Elite | Superstar |
|---|---|---:|---:|---:|---:|
| `GK_RS1` | INNER_TRAIN | 86 | 56 | 24 | 6 |
| `GK_RS1` | INNER_VAL | 22 | 14 | 6 | 2 |
| `GK_RS1_2` | INNER_TRAIN | 86 | 56 | 24 | 6 |
| `GK_RS1_2` | INNER_VAL | 22 | 14 | 6 | 2 |
| `GK_RS1_3` | INNER_TRAIN | 86 | 56 | 24 | 6 |
| `GK_RS1_3` | INNER_VAL | 22 | 14 | 6 | 2 |
| `GK_RS1_5` | INNER_TRAIN | 86 | 56 | 24 | 6 |
| `GK_RS1_5` | INNER_VAL | 22 | 14 | 6 | 2 |
| `DEF_RS1` | INNER_TRAIN | 508 | 419 | 75 | 14 |
| `DEF_RS1` | INNER_VAL | 127 | 105 | 18 | 4 |
| `DEF_RS1_2` | INNER_TRAIN | 513 | 429 | 70 | 14 |
| `DEF_RS1_2` | INNER_VAL | 129 | 108 | 18 | 3 |
| `DEF_RS1_3` | INNER_TRAIN | 512 | 427 | 71 | 14 |
| `DEF_RS1_3` | INNER_VAL | 128 | 107 | 17 | 4 |
| `DEF_RS1_5` | INNER_TRAIN | 519 | 434 | 71 | 14 |
| `DEF_RS1_5` | INNER_VAL | 130 | 108 | 18 | 4 |
| `MID_RS1` | INNER_TRAIN | 436 | 346 | 74 | 16 |
| `MID_RS1` | INNER_VAL | 109 | 86 | 19 | 4 |
| `MID_RS1_2` | INNER_TRAIN | 425 | 339 | 70 | 16 |
| `MID_RS1_2` | INNER_VAL | 107 | 85 | 18 | 4 |
| `MID_RS1_3` | INNER_TRAIN | 422 | 336 | 70 | 16 |
| `MID_RS1_3` | INNER_VAL | 106 | 84 | 18 | 4 |
| `MID_RS1_5` | INNER_TRAIN | 420 | 333 | 72 | 15 |
| `MID_RS1_5` | INNER_VAL | 105 | 83 | 18 | 4 |
| `FWD_RS1` | INNER_TRAIN | 313 | 236 | 67 | 10 |
| `FWD_RS1` | INNER_VAL | 79 | 59 | 17 | 3 |
| `FWD_RS1_2` | INNER_TRAIN | 318 | 232 | 75 | 11 |
| `FWD_RS1_2` | INNER_VAL | 80 | 58 | 19 | 3 |
| `FWD_RS1_3` | INNER_TRAIN | 323 | 238 | 75 | 10 |
| `FWD_RS1_3` | INNER_VAL | 81 | 59 | 19 | 3 |
| `FWD_RS1_5` | INNER_TRAIN | 318 | 234 | 73 | 11 |
| `FWD_RS1_5` | INNER_VAL | 80 | 59 | 18 | 3 |

### Outer-fold support - the range observed across folds

| dataset_id | scope | n range | Superstar range |
|---|---|---|---|
| `GK_RS1` | OUTER_TRAIN | 94 - 95 | 7 - 7 |
| `GK_RS1` | OUTER_VAL | 13 - 14 | 1 - 1 |
| `GK_RS1` | INNER_TRAIN | 75 - 76 | 5 - 5 |
| `GK_RS1` | INNER_VAL | 19 - 19 | 2 - 2 |
| `GK_RS1_2` | OUTER_TRAIN | 94 - 95 | 7 - 7 |
| `GK_RS1_2` | OUTER_VAL | 13 - 14 | 1 - 1 |
| `GK_RS1_2` | INNER_TRAIN | 75 - 76 | 5 - 5 |
| `GK_RS1_2` | INNER_VAL | 19 - 19 | 2 - 2 |
| `GK_RS1_3` | OUTER_TRAIN | 94 - 95 | 7 - 7 |
| `GK_RS1_3` | OUTER_VAL | 13 - 14 | 1 - 1 |
| `GK_RS1_3` | INNER_TRAIN | 75 - 76 | 5 - 5 |
| `GK_RS1_3` | INNER_VAL | 19 - 19 | 2 - 2 |
| `GK_RS1_5` | OUTER_TRAIN | 94 - 95 | 7 - 7 |
| `GK_RS1_5` | OUTER_VAL | 13 - 14 | 1 - 1 |
| `GK_RS1_5` | INNER_TRAIN | 75 - 76 | 5 - 5 |
| `GK_RS1_5` | INNER_VAL | 19 - 19 | 2 - 2 |
| `DEF_RS1` | OUTER_TRAIN | 571 - 572 | 16 - 17 |
| `DEF_RS1` | OUTER_VAL | 63 - 64 | 1 - 2 |
| `DEF_RS1` | INNER_TRAIN | 456 - 457 | 13 - 14 |
| `DEF_RS1` | INNER_VAL | 115 - 115 | 3 - 3 |
| `DEF_RS1_2` | OUTER_TRAIN | 577 - 578 | 15 - 16 |
| `DEF_RS1_2` | OUTER_VAL | 64 - 65 | 1 - 2 |
| `DEF_RS1_2` | INNER_TRAIN | 461 - 462 | 12 - 13 |
| `DEF_RS1_2` | INNER_VAL | 116 - 116 | 3 - 3 |
| `DEF_RS1_3` | OUTER_TRAIN | 576 - 576 | 16 - 17 |
| `DEF_RS1_3` | OUTER_VAL | 64 - 64 | 1 - 2 |
| `DEF_RS1_3` | INNER_TRAIN | 460 - 460 | 13 - 14 |
| `DEF_RS1_3` | INNER_VAL | 116 - 116 | 3 - 3 |
| `DEF_RS1_5` | OUTER_TRAIN | 584 - 585 | 16 - 17 |
| `DEF_RS1_5` | OUTER_VAL | 64 - 65 | 1 - 2 |
| `DEF_RS1_5` | INNER_TRAIN | 467 - 468 | 13 - 14 |
| `DEF_RS1_5` | INNER_VAL | 117 - 117 | 3 - 4 |
| `MID_RS1` | OUTER_TRAIN | 490 - 491 | 18 - 18 |
| `MID_RS1` | OUTER_VAL | 54 - 55 | 2 - 2 |
| `MID_RS1` | INNER_TRAIN | 392 - 392 | 14 - 15 |
| `MID_RS1` | INNER_VAL | 98 - 99 | 3 - 4 |
| `MID_RS1_2` | OUTER_TRAIN | 478 - 479 | 18 - 18 |
| `MID_RS1_2` | OUTER_VAL | 53 - 54 | 2 - 2 |
| `MID_RS1_2` | INNER_TRAIN | 382 - 383 | 14 - 14 |
| `MID_RS1_2` | INNER_VAL | 96 - 96 | 4 - 4 |
| `MID_RS1_3` | OUTER_TRAIN | 475 - 476 | 18 - 18 |
| `MID_RS1_3` | OUTER_VAL | 52 - 53 | 2 - 2 |
| `MID_RS1_3` | INNER_TRAIN | 380 - 380 | 14 - 15 |
| `MID_RS1_3` | INNER_VAL | 95 - 96 | 3 - 4 |
| `MID_RS1_5` | OUTER_TRAIN | 472 - 473 | 17 - 18 |
| `MID_RS1_5` | OUTER_VAL | 52 - 53 | 1 - 2 |
| `MID_RS1_5` | INNER_TRAIN | 377 - 378 | 13 - 14 |
| `MID_RS1_5` | INNER_VAL | 95 - 95 | 4 - 4 |
| `FWD_RS1` | OUTER_TRAIN | 352 - 353 | 11 - 12 |
| `FWD_RS1` | OUTER_VAL | 39 - 40 | 1 - 2 |
| `FWD_RS1` | INNER_TRAIN | 281 - 282 | 9 - 10 |
| `FWD_RS1` | INNER_VAL | 71 - 71 | 2 - 3 |
| `FWD_RS1_2` | OUTER_TRAIN | 358 - 359 | 12 - 13 |
| `FWD_RS1_2` | OUTER_VAL | 39 - 40 | 1 - 2 |
| `FWD_RS1_2` | INNER_TRAIN | 286 - 287 | 10 - 10 |
| `FWD_RS1_2` | INNER_VAL | 72 - 72 | 2 - 3 |
| `FWD_RS1_3` | OUTER_TRAIN | 363 - 364 | 11 - 12 |
| `FWD_RS1_3` | OUTER_VAL | 40 - 41 | 1 - 2 |
| `FWD_RS1_3` | INNER_TRAIN | 290 - 291 | 9 - 10 |
| `FWD_RS1_3` | INNER_VAL | 73 - 73 | 2 - 2 |
| `FWD_RS1_5` | OUTER_TRAIN | 358 - 359 | 12 - 13 |
| `FWD_RS1_5` | OUTER_VAL | 39 - 40 | 1 - 2 |
| `FWD_RS1_5` | INNER_TRAIN | 286 - 287 | 10 - 10 |
| `FWD_RS1_5` | INNER_VAL | 72 - 72 | 2 - 3 |

### The five assignment hashes

```
H_SPLIT      = f4bde01741e1cdc545be1bee3b085cd07ba23212ec9481f33756bf25ede1d2e3
H_OUTER      = 3e201d012a12bc11ebffe2c0577164c28d63f353e27c78ced2c62a47b672ac30
H_INNERCV    = 64284fdaf09ffbb1f0075ec9149269b0cbff5add8f22cbd020ec4bea2469e1d3
H_INNERFINAL = 7ae98adc7a931cd4a007b437f01526389d6f5e740a30f5cbce8b14bc74fd6e32
H_PLAN       = 476eeb4693eb989535fb0aad434b82740ffcc9751fc9e63dc10b4679e8425317
```

```
regeneration reproduces all five        True
```

## 7. PASS / STOP checks

570 assertions, listed individually.

```
PASS - GK_RS1: K (8) <= smallest TRAIN class count (8)                        K=8 m=8
PASS - GK_RS1 fold 0: every class present in OUTER_TRAIN and OUTER_VAL        train {0: 61, 1: 26, 2: 7} / val {0: 9, 1: 4, 2: 1}
PASS - GK_RS1 fold 0: every class present in INNER_TRAIN and INNER_VAL        itrain {0: 49, 1: 21, 2: 5} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                  75 + 19 = 94
PASS - GK_RS1 fold 1: every class present in OUTER_TRAIN and OUTER_VAL        train {0: 61, 1: 26, 2: 7} / val {1: 4, 0: 9, 2: 1}
PASS - GK_RS1 fold 1: every class present in INNER_TRAIN and INNER_VAL        itrain {0: 49, 1: 21, 2: 5} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                  75 + 19 = 94
PASS - GK_RS1 fold 2: every class present in OUTER_TRAIN and OUTER_VAL        train {0: 61, 1: 26, 2: 7} / val {0: 9, 1: 4, 2: 1}
PASS - GK_RS1 fold 2: every class present in INNER_TRAIN and INNER_VAL        itrain {1: 21, 0: 49, 2: 5} / ival {0: 12, 2: 2, 1: 5}
PASS - GK_RS1 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                  75 + 19 = 94
PASS - GK_RS1 fold 3: every class present in OUTER_TRAIN and OUTER_VAL        train {0: 61, 1: 26, 2: 7} / val {2: 1, 0: 9, 1: 4}
PASS - GK_RS1 fold 3: every class present in INNER_TRAIN and INNER_VAL        itrain {0: 49, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                  75 + 19 = 94
PASS - GK_RS1 fold 4: every class present in OUTER_TRAIN and OUTER_VAL        train {0: 61, 1: 27, 2: 7} / val {0: 9, 1: 3, 2: 1}
PASS - GK_RS1 fold 4: every class present in INNER_TRAIN and INNER_VAL        itrain {0: 49, 2: 5, 1: 22} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                  76 + 19 = 95
PASS - GK_RS1 fold 5: every class present in OUTER_TRAIN and OUTER_VAL        train {0: 61, 1: 27, 2: 7} / val {0: 9, 2: 1, 1: 3}
PASS - GK_RS1 fold 5: every class present in INNER_TRAIN and INNER_VAL        itrain {1: 22, 0: 49, 2: 5} / ival {1: 5, 2: 2, 0: 12}
PASS - GK_RS1 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                  76 + 19 = 95
PASS - GK_RS1 fold 6: every class present in OUTER_TRAIN and OUTER_VAL        train {0: 62, 1: 26, 2: 7} / val {0: 8, 1: 4, 2: 1}
PASS - GK_RS1 fold 6: every class present in INNER_TRAIN and INNER_VAL        itrain {0: 50, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                  76 + 19 = 95
PASS - GK_RS1 fold 7: every class present in OUTER_TRAIN and OUTER_VAL        train {0: 62, 1: 26, 2: 7} / val {0: 8, 1: 4, 2: 1}
PASS - GK_RS1 fold 7: every class present in INNER_TRAIN and INNER_VAL        itrain {0: 50, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                  76 + 19 = 95
PASS - GK_RS1: the 8 OUTER_VAL sets partition TRAIN exactly                   108 val rows vs 108 train players
PASS - GK_RS1: final inner split has every class on both sides                itrain {2: 6, 1: 24, 0: 56} / ival {0: 14, 1: 6, 2: 2}
PASS - GK_RS1: final INNER_TRAIN + INNER_VAL == TRAIN                         86 + 22 = 108
PASS - GK_RS1: SMOTE k_neighbors >= 1                                         k=4
PASS - GK_RS1: k_neighbors (4) < minority count of EVERY inner-training set (5) k=4 < min minority 5
PASS - GK_RS1: no TEST player appears in any E05 artefact                     leaked=0
PASS - GK_RS1_2: K (8) <= smallest TRAIN class count (8)                      K=8 m=8
PASS - GK_RS1_2 fold 0: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {0: 9, 1: 4, 2: 1}
PASS - GK_RS1_2 fold 0: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 1: 21, 2: 5} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1_2 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_2 fold 1: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {1: 4, 0: 9, 2: 1}
PASS - GK_RS1_2 fold 1: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 1: 21, 2: 5} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1_2 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_2 fold 2: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {0: 9, 1: 4, 2: 1}
PASS - GK_RS1_2 fold 2: every class present in INNER_TRAIN and INNER_VAL      itrain {1: 21, 0: 49, 2: 5} / ival {0: 12, 2: 2, 1: 5}
PASS - GK_RS1_2 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_2 fold 3: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {2: 1, 0: 9, 1: 4}
PASS - GK_RS1_2 fold 3: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1_2 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_2 fold 4: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 27, 2: 7} / val {0: 9, 1: 3, 2: 1}
PASS - GK_RS1_2 fold 4: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 2: 5, 1: 22} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1_2 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_2 fold 5: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 27, 2: 7} / val {0: 9, 2: 1, 1: 3}
PASS - GK_RS1_2 fold 5: every class present in INNER_TRAIN and INNER_VAL      itrain {1: 22, 0: 49, 2: 5} / ival {1: 5, 2: 2, 0: 12}
PASS - GK_RS1_2 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_2 fold 6: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 62, 1: 26, 2: 7} / val {0: 8, 1: 4, 2: 1}
PASS - GK_RS1_2 fold 6: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 50, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1_2 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_2 fold 7: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 62, 1: 26, 2: 7} / val {0: 8, 1: 4, 2: 1}
PASS - GK_RS1_2 fold 7: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 50, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1_2 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_2: the 8 OUTER_VAL sets partition TRAIN exactly                 108 val rows vs 108 train players
PASS - GK_RS1_2: final inner split has every class on both sides              itrain {2: 6, 1: 24, 0: 56} / ival {0: 14, 1: 6, 2: 2}
PASS - GK_RS1_2: final INNER_TRAIN + INNER_VAL == TRAIN                       86 + 22 = 108
PASS - GK_RS1_2: SMOTE k_neighbors >= 1                                       k=4
PASS - GK_RS1_2: k_neighbors (4) < minority count of EVERY inner-training set (5) k=4 < min minority 5
PASS - GK_RS1_2: no TEST player appears in any E05 artefact                   leaked=0
PASS - GK_RS1_3: K (8) <= smallest TRAIN class count (8)                      K=8 m=8
PASS - GK_RS1_3 fold 0: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {0: 9, 1: 4, 2: 1}
PASS - GK_RS1_3 fold 0: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 1: 21, 2: 5} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1_3 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_3 fold 1: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {1: 4, 0: 9, 2: 1}
PASS - GK_RS1_3 fold 1: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 1: 21, 2: 5} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1_3 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_3 fold 2: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {0: 9, 1: 4, 2: 1}
PASS - GK_RS1_3 fold 2: every class present in INNER_TRAIN and INNER_VAL      itrain {1: 21, 0: 49, 2: 5} / ival {0: 12, 2: 2, 1: 5}
PASS - GK_RS1_3 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_3 fold 3: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {2: 1, 0: 9, 1: 4}
PASS - GK_RS1_3 fold 3: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1_3 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_3 fold 4: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 27, 2: 7} / val {0: 9, 1: 3, 2: 1}
PASS - GK_RS1_3 fold 4: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 2: 5, 1: 22} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1_3 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_3 fold 5: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 27, 2: 7} / val {0: 9, 2: 1, 1: 3}
PASS - GK_RS1_3 fold 5: every class present in INNER_TRAIN and INNER_VAL      itrain {1: 22, 0: 49, 2: 5} / ival {1: 5, 2: 2, 0: 12}
PASS - GK_RS1_3 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_3 fold 6: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 62, 1: 26, 2: 7} / val {0: 8, 1: 4, 2: 1}
PASS - GK_RS1_3 fold 6: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 50, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1_3 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_3 fold 7: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 62, 1: 26, 2: 7} / val {0: 8, 1: 4, 2: 1}
PASS - GK_RS1_3 fold 7: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 50, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1_3 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_3: the 8 OUTER_VAL sets partition TRAIN exactly                 108 val rows vs 108 train players
PASS - GK_RS1_3: final inner split has every class on both sides              itrain {2: 6, 1: 24, 0: 56} / ival {0: 14, 1: 6, 2: 2}
PASS - GK_RS1_3: final INNER_TRAIN + INNER_VAL == TRAIN                       86 + 22 = 108
PASS - GK_RS1_3: SMOTE k_neighbors >= 1                                       k=4
PASS - GK_RS1_3: k_neighbors (4) < minority count of EVERY inner-training set (5) k=4 < min minority 5
PASS - GK_RS1_3: no TEST player appears in any E05 artefact                   leaked=0
PASS - GK_RS1_5: K (8) <= smallest TRAIN class count (8)                      K=8 m=8
PASS - GK_RS1_5 fold 0: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {0: 9, 1: 4, 2: 1}
PASS - GK_RS1_5 fold 0: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 1: 21, 2: 5} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1_5 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_5 fold 1: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {1: 4, 0: 9, 2: 1}
PASS - GK_RS1_5 fold 1: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 1: 21, 2: 5} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1_5 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_5 fold 2: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {0: 9, 1: 4, 2: 1}
PASS - GK_RS1_5 fold 2: every class present in INNER_TRAIN and INNER_VAL      itrain {1: 21, 0: 49, 2: 5} / ival {0: 12, 2: 2, 1: 5}
PASS - GK_RS1_5 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_5 fold 3: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 26, 2: 7} / val {2: 1, 0: 9, 1: 4}
PASS - GK_RS1_5 fold 3: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1_5 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                75 + 19 = 94
PASS - GK_RS1_5 fold 4: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 27, 2: 7} / val {0: 9, 1: 3, 2: 1}
PASS - GK_RS1_5 fold 4: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 49, 2: 5, 1: 22} / ival {1: 5, 0: 12, 2: 2}
PASS - GK_RS1_5 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_5 fold 5: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 61, 1: 27, 2: 7} / val {0: 9, 2: 1, 1: 3}
PASS - GK_RS1_5 fold 5: every class present in INNER_TRAIN and INNER_VAL      itrain {1: 22, 0: 49, 2: 5} / ival {1: 5, 2: 2, 0: 12}
PASS - GK_RS1_5 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_5 fold 6: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 62, 1: 26, 2: 7} / val {0: 8, 1: 4, 2: 1}
PASS - GK_RS1_5 fold 6: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 50, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1_5 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_5 fold 7: every class present in OUTER_TRAIN and OUTER_VAL      train {0: 62, 1: 26, 2: 7} / val {0: 8, 1: 4, 2: 1}
PASS - GK_RS1_5 fold 7: every class present in INNER_TRAIN and INNER_VAL      itrain {0: 50, 1: 21, 2: 5} / ival {0: 12, 1: 5, 2: 2}
PASS - GK_RS1_5 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                76 + 19 = 95
PASS - GK_RS1_5: the 8 OUTER_VAL sets partition TRAIN exactly                 108 val rows vs 108 train players
PASS - GK_RS1_5: final inner split has every class on both sides              itrain {2: 6, 1: 24, 0: 56} / ival {0: 14, 1: 6, 2: 2}
PASS - GK_RS1_5: final INNER_TRAIN + INNER_VAL == TRAIN                       86 + 22 = 108
PASS - GK_RS1_5: SMOTE k_neighbors >= 1                                       k=4
PASS - GK_RS1_5: k_neighbors (4) < minority count of EVERY inner-training set (5) k=4 < min minority 5
PASS - GK_RS1_5: no TEST player appears in any E05 artefact                   leaked=0
PASS - DEF_RS1: K (10) <= smallest TRAIN class count (18)                     K=10 m=18
PASS - DEF_RS1 fold 0: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 83, 0: 472, 2: 16} / val {0: 52, 1: 10, 2: 2}
PASS - DEF_RS1 fold 0: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 377, 2: 13, 1: 66} / ival {0: 95, 1: 17, 2: 3}
PASS - DEF_RS1 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 456 + 115 = 571
PASS - DEF_RS1 fold 1: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 83, 0: 472, 2: 16} / val {0: 52, 1: 10, 2: 2}
PASS - DEF_RS1 fold 1: every class present in INNER_TRAIN and INNER_VAL       itrain {2: 13, 0: 377, 1: 66} / ival {0: 95, 1: 17, 2: 3}
PASS - DEF_RS1 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 456 + 115 = 571
PASS - DEF_RS1 fold 2: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 83, 0: 472, 2: 16} / val {2: 2, 1: 10, 0: 52}
PASS - DEF_RS1 fold 2: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 377, 1: 66, 2: 13} / ival {0: 95, 1: 17, 2: 3}
PASS - DEF_RS1 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 456 + 115 = 571
PASS - DEF_RS1 fold 3: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 84, 0: 471, 2: 16} / val {0: 53, 1: 9, 2: 2}
PASS - DEF_RS1 fold 3: every class present in INNER_TRAIN and INNER_VAL       itrain {2: 13, 1: 67, 0: 376} / ival {0: 95, 1: 17, 2: 3}
PASS - DEF_RS1 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 456 + 115 = 571
PASS - DEF_RS1 fold 4: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 471, 2: 16, 1: 84} / val {1: 9, 0: 53, 2: 2}
PASS - DEF_RS1 fold 4: every class present in INNER_TRAIN and INNER_VAL       itrain {1: 67, 0: 376, 2: 13} / ival {0: 95, 2: 3, 1: 17}
PASS - DEF_RS1 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 456 + 115 = 571
PASS - DEF_RS1 fold 5: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 84, 0: 471, 2: 17} / val {0: 53, 1: 9, 2: 1}
PASS - DEF_RS1 fold 5: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 376, 2: 14, 1: 67} / ival {0: 95, 1: 17, 2: 3}
PASS - DEF_RS1 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 457 + 115 = 572
PASS - DEF_RS1 fold 6: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 84, 0: 471, 2: 17} / val {0: 53, 1: 9, 2: 1}
PASS - DEF_RS1 fold 6: every class present in INNER_TRAIN and INNER_VAL       itrain {1: 67, 0: 376, 2: 14} / ival {0: 95, 1: 17, 2: 3}
PASS - DEF_RS1 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 457 + 115 = 572
PASS - DEF_RS1 fold 7: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 84, 0: 472, 2: 16} / val {0: 52, 1: 9, 2: 2}
PASS - DEF_RS1 fold 7: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 377, 1: 67, 2: 13} / ival {0: 95, 1: 17, 2: 3}
PASS - DEF_RS1 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 457 + 115 = 572
PASS - DEF_RS1 fold 8: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 84, 0: 472, 2: 16} / val {0: 52, 1: 9, 2: 2}
PASS - DEF_RS1 fold 8: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 377, 1: 67, 2: 13} / ival {0: 95, 1: 17, 2: 3}
PASS - DEF_RS1 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 457 + 115 = 572
PASS - DEF_RS1 fold 9: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 84, 0: 472, 2: 16} / val {0: 52, 1: 9, 2: 2}
PASS - DEF_RS1 fold 9: every class present in INNER_TRAIN and INNER_VAL       itrain {1: 67, 0: 377, 2: 13} / ival {0: 95, 1: 17, 2: 3}
PASS - DEF_RS1 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 457 + 115 = 572
PASS - DEF_RS1: the 10 OUTER_VAL sets partition TRAIN exactly                 635 val rows vs 635 train players
PASS - DEF_RS1: final inner split has every class on both sides               itrain {0: 419, 1: 75, 2: 14} / ival {0: 105, 1: 18, 2: 4}
PASS - DEF_RS1: final INNER_TRAIN + INNER_VAL == TRAIN                        508 + 127 = 635
PASS - DEF_RS1: SMOTE k_neighbors >= 1                                        k=5
PASS - DEF_RS1: k_neighbors (5) < minority count of EVERY inner-training set (13) k=5 < min minority 13
PASS - DEF_RS1: no TEST player appears in any E05 artefact                    leaked=0
PASS - DEF_RS1_2: K (10) <= smallest TRAIN class count (17)                   K=10 m=17
PASS - DEF_RS1_2 fold 0: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 483, 2: 15} / val {1: 9, 0: 54, 2: 2}
PASS - DEF_RS1_2 fold 0: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 386, 2: 12, 1: 63} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_2 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               461 + 116 = 577
PASS - DEF_RS1_2 fold 1: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 483, 2: 15} / val {0: 54, 1: 9, 2: 2}
PASS - DEF_RS1_2 fold 1: every class present in INNER_TRAIN and INNER_VAL     itrain {2: 12, 0: 386, 1: 63} / ival {0: 97, 2: 3, 1: 16}
PASS - DEF_RS1_2 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               461 + 116 = 577
PASS - DEF_RS1_2 fold 2: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 483, 2: 16} / val {0: 54, 1: 9, 2: 1}
PASS - DEF_RS1_2 fold 2: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 386, 2: 13, 1: 63} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_2 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               462 + 116 = 578
PASS - DEF_RS1_2 fold 3: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 483, 2: 16} / val {0: 54, 1: 9, 2: 1}
PASS - DEF_RS1_2 fold 3: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 386, 1: 63, 2: 13} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_2 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               462 + 116 = 578
PASS - DEF_RS1_2 fold 4: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 483, 2: 16} / val {0: 54, 1: 9, 2: 1}
PASS - DEF_RS1_2 fold 4: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 386, 1: 63, 2: 13} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_2 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               462 + 116 = 578
PASS - DEF_RS1_2 fold 5: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 484, 2: 15} / val {2: 2, 0: 53, 1: 9}
PASS - DEF_RS1_2 fold 5: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 387, 2: 12, 1: 63} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_2 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               462 + 116 = 578
PASS - DEF_RS1_2 fold 6: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 484, 2: 15} / val {0: 53, 1: 9, 2: 2}
PASS - DEF_RS1_2 fold 6: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 387, 1: 63, 2: 12} / ival {1: 16, 0: 97, 2: 3}
PASS - DEF_RS1_2 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               462 + 116 = 578
PASS - DEF_RS1_2 fold 7: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 484, 2: 15} / val {0: 53, 1: 9, 2: 2}
PASS - DEF_RS1_2 fold 7: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 387, 1: 63, 2: 12} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_2 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               462 + 116 = 578
PASS - DEF_RS1_2 fold 8: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 483, 2: 15, 1: 80} / val {1: 8, 0: 54, 2: 2}
PASS - DEF_RS1_2 fold 8: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 386, 1: 64, 2: 12} / ival {1: 16, 0: 97, 2: 3}
PASS - DEF_RS1_2 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               462 + 116 = 578
PASS - DEF_RS1_2 fold 9: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 483, 2: 15} / val {0: 54, 1: 8, 2: 2}
PASS - DEF_RS1_2 fold 9: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 386, 1: 64, 2: 12} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_2 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               462 + 116 = 578
PASS - DEF_RS1_2: the 10 OUTER_VAL sets partition TRAIN exactly               642 val rows vs 642 train players
PASS - DEF_RS1_2: final inner split has every class on both sides             itrain {0: 429, 1: 70, 2: 14} / ival {1: 18, 0: 108, 2: 3}
PASS - DEF_RS1_2: final INNER_TRAIN + INNER_VAL == TRAIN                      513 + 129 = 642
PASS - DEF_RS1_2: SMOTE k_neighbors >= 1                                      k=5
PASS - DEF_RS1_2: k_neighbors (5) < minority count of EVERY inner-training set (12) k=5 < min minority 12
PASS - DEF_RS1_2: no TEST player appears in any E05 artefact                  leaked=0
PASS - DEF_RS1_3: K (10) <= smallest TRAIN class count (18)                   K=10 m=18
PASS - DEF_RS1_3 fold 0: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 480, 2: 17} / val {1: 9, 0: 54, 2: 1}
PASS - DEF_RS1_3 fold 0: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 383, 2: 14, 1: 63} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_3 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3 fold 1: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 480, 2: 17} / val {0: 54, 1: 9, 2: 1}
PASS - DEF_RS1_3 fold 1: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 383, 1: 63, 2: 14} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_3 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3 fold 2: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 481, 2: 16} / val {0: 53, 1: 9, 2: 2}
PASS - DEF_RS1_3 fold 2: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 384, 1: 63, 2: 13} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_3 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3 fold 3: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 481, 2: 16} / val {0: 53, 2: 2, 1: 9}
PASS - DEF_RS1_3 fold 3: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 384, 1: 63, 2: 13} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_3 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3 fold 4: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 481, 2: 16} / val {0: 53, 1: 9, 2: 2}
PASS - DEF_RS1_3 fold 4: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 384, 1: 63, 2: 13} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_3 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3 fold 5: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 481, 2: 16} / val {0: 53, 1: 9, 2: 2}
PASS - DEF_RS1_3 fold 5: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 384, 1: 63, 2: 13} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_3 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3 fold 6: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 481, 2: 16} / val {0: 53, 2: 2, 1: 9}
PASS - DEF_RS1_3 fold 6: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 384, 1: 63, 2: 13} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_3 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3 fold 7: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 79, 0: 481, 2: 16} / val {0: 53, 1: 9, 2: 2}
PASS - DEF_RS1_3 fold 7: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 384, 1: 63, 2: 13} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_3 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3 fold 8: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 480, 2: 16, 1: 80} / val {1: 8, 0: 54, 2: 2}
PASS - DEF_RS1_3 fold 8: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 383, 1: 64, 2: 13} / ival {1: 16, 0: 97, 2: 3}
PASS - DEF_RS1_3 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3 fold 9: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 480, 2: 16} / val {0: 54, 1: 8, 2: 2}
PASS - DEF_RS1_3 fold 9: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 383, 1: 64, 2: 13} / ival {0: 97, 1: 16, 2: 3}
PASS - DEF_RS1_3 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               460 + 116 = 576
PASS - DEF_RS1_3: the 10 OUTER_VAL sets partition TRAIN exactly               640 val rows vs 640 train players
PASS - DEF_RS1_3: final inner split has every class on both sides             itrain {0: 427, 1: 71, 2: 14} / ival {1: 17, 0: 107, 2: 4}
PASS - DEF_RS1_3: final INNER_TRAIN + INNER_VAL == TRAIN                      512 + 128 = 640
PASS - DEF_RS1_3: SMOTE k_neighbors >= 1                                      k=5
PASS - DEF_RS1_3: k_neighbors (5) < minority count of EVERY inner-training set (13) k=5 < min minority 13
PASS - DEF_RS1_3: no TEST player appears in any E05 artefact                  leaked=0
PASS - DEF_RS1_5: K (10) <= smallest TRAIN class count (18)                   K=10 m=18
PASS - DEF_RS1_5 fold 0: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 487, 2: 17} / val {0: 55, 1: 9, 2: 1}
PASS - DEF_RS1_5 fold 0: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 389, 1: 64, 2: 14} / ival {0: 98, 1: 16, 2: 3}
PASS - DEF_RS1_5 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               467 + 117 = 584
PASS - DEF_RS1_5 fold 1: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 488, 2: 16} / val {0: 54, 1: 9, 2: 2}
PASS - DEF_RS1_5 fold 1: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 390, 1: 64, 2: 13} / ival {0: 98, 1: 16, 2: 3}
PASS - DEF_RS1_5 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               467 + 117 = 584
PASS - DEF_RS1_5 fold 2: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 488, 2: 16} / val {0: 54, 1: 9, 2: 2}
PASS - DEF_RS1_5 fold 2: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 390, 1: 64, 2: 13} / ival {0: 98, 1: 16, 2: 3}
PASS - DEF_RS1_5 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               467 + 117 = 584
PASS - DEF_RS1_5 fold 3: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 488, 2: 16} / val {0: 54, 1: 9, 2: 2}
PASS - DEF_RS1_5 fold 3: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 64, 0: 390, 2: 13} / ival {0: 98, 1: 16, 2: 3}
PASS - DEF_RS1_5 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               467 + 117 = 584
PASS - DEF_RS1_5 fold 4: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 488, 2: 16, 1: 80} / val {1: 9, 0: 54, 2: 2}
PASS - DEF_RS1_5 fold 4: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 390, 1: 64, 2: 13} / ival {0: 98, 1: 16, 2: 3}
PASS - DEF_RS1_5 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               467 + 117 = 584
PASS - DEF_RS1_5 fold 5: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 488, 2: 16} / val {0: 54, 1: 9, 2: 2}
PASS - DEF_RS1_5 fold 5: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 390, 1: 64, 2: 13} / ival {0: 98, 1: 16, 2: 3}
PASS - DEF_RS1_5 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               467 + 117 = 584
PASS - DEF_RS1_5 fold 6: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 488, 2: 16} / val {0: 54, 2: 2, 1: 9}
PASS - DEF_RS1_5 fold 6: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 390, 1: 64, 2: 13} / ival {0: 98, 1: 16, 2: 3}
PASS - DEF_RS1_5 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               467 + 117 = 584
PASS - DEF_RS1_5 fold 7: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 488, 2: 16} / val {0: 54, 1: 9, 2: 2}
PASS - DEF_RS1_5 fold 7: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 390, 2: 13, 1: 64} / ival {0: 98, 1: 16, 2: 3}
PASS - DEF_RS1_5 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               467 + 117 = 584
PASS - DEF_RS1_5 fold 8: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 80, 0: 488, 2: 16} / val {0: 54, 1: 9, 2: 2}
PASS - DEF_RS1_5 fold 8: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 390, 1: 64, 2: 13} / ival {0: 98, 1: 16, 2: 3}
PASS - DEF_RS1_5 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               467 + 117 = 584
PASS - DEF_RS1_5 fold 9: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 81, 0: 487, 2: 17} / val {2: 1, 0: 55, 1: 8}
PASS - DEF_RS1_5 fold 9: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 390, 2: 13, 1: 65} / ival {1: 16, 0: 97, 2: 4}
PASS - DEF_RS1_5 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               468 + 117 = 585
PASS - DEF_RS1_5: the 10 OUTER_VAL sets partition TRAIN exactly               649 val rows vs 649 train players
PASS - DEF_RS1_5: final inner split has every class on both sides             itrain {0: 434, 1: 71, 2: 14} / ival {0: 108, 1: 18, 2: 4}
PASS - DEF_RS1_5: final INNER_TRAIN + INNER_VAL == TRAIN                      519 + 130 = 649
PASS - DEF_RS1_5: SMOTE k_neighbors >= 1                                      k=5
PASS - DEF_RS1_5: k_neighbors (5) < minority count of EVERY inner-training set (13) k=5 < min minority 13
PASS - DEF_RS1_5: no TEST player appears in any E05 artefact                  leaked=0
PASS - MID_RS1: K (10) <= smallest TRAIN class count (20)                     K=10 m=20
PASS - MID_RS1 fold 0: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 388, 2: 18, 1: 84} / val {2: 2, 0: 44, 1: 9}
PASS - MID_RS1 fold 0: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 310, 1: 67, 2: 15} / ival {1: 17, 0: 78, 2: 3}
PASS - MID_RS1 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 98 = 490
PASS - MID_RS1 fold 1: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 388, 2: 18, 1: 84} / val {0: 44, 1: 9, 2: 2}
PASS - MID_RS1 fold 1: every class present in INNER_TRAIN and INNER_VAL       itrain {1: 67, 0: 310, 2: 15} / ival {1: 17, 0: 78, 2: 3}
PASS - MID_RS1 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 98 = 490
PASS - MID_RS1 fold 2: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 389, 2: 18, 1: 83} / val {0: 43, 1: 10, 2: 2}
PASS - MID_RS1 fold 2: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 311, 1: 67, 2: 14} / ival {2: 4, 0: 78, 1: 16}
PASS - MID_RS1 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 98 = 490
PASS - MID_RS1 fold 3: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 389, 2: 18, 1: 83} / val {2: 2, 0: 43, 1: 10}
PASS - MID_RS1 fold 3: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 311, 1: 67, 2: 14} / ival {0: 78, 1: 16, 2: 4}
PASS - MID_RS1 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 98 = 490
PASS - MID_RS1 fold 4: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 389, 2: 18, 1: 83} / val {0: 43, 1: 10, 2: 2}
PASS - MID_RS1 fold 4: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 311, 1: 67, 2: 14} / ival {0: 78, 1: 16, 2: 4}
PASS - MID_RS1 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 98 = 490
PASS - MID_RS1 fold 5: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 389, 2: 18, 1: 84} / val {2: 2, 0: 43, 1: 9}
PASS - MID_RS1 fold 5: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 311, 1: 67, 2: 14} / ival {1: 17, 0: 78, 2: 4}
PASS - MID_RS1 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 99 = 491
PASS - MID_RS1 fold 6: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 389, 2: 18, 1: 84} / val {0: 43, 1: 9, 2: 2}
PASS - MID_RS1 fold 6: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 311, 1: 67, 2: 14} / ival {0: 78, 1: 17, 2: 4}
PASS - MID_RS1 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 99 = 491
PASS - MID_RS1 fold 7: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 389, 2: 18, 1: 84} / val {1: 9, 0: 43, 2: 2}
PASS - MID_RS1 fold 7: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 311, 1: 67, 2: 14} / ival {0: 78, 1: 17, 2: 4}
PASS - MID_RS1 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 99 = 491
PASS - MID_RS1 fold 8: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 389, 2: 18, 1: 84} / val {1: 9, 0: 43, 2: 2}
PASS - MID_RS1 fold 8: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 311, 1: 67, 2: 14} / ival {0: 78, 1: 17, 2: 4}
PASS - MID_RS1 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 99 = 491
PASS - MID_RS1 fold 9: every class present in OUTER_TRAIN and OUTER_VAL       train {2: 18, 1: 84, 0: 389} / val {0: 43, 2: 2, 1: 9}
PASS - MID_RS1 fold 9: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 311, 1: 67, 2: 14} / ival {0: 78, 2: 4, 1: 17}
PASS - MID_RS1 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 392 + 99 = 491
PASS - MID_RS1: the 10 OUTER_VAL sets partition TRAIN exactly                 545 val rows vs 545 train players
PASS - MID_RS1: final inner split has every class on both sides               itrain {0: 346, 1: 74, 2: 16} / ival {1: 19, 0: 86, 2: 4}
PASS - MID_RS1: final INNER_TRAIN + INNER_VAL == TRAIN                        436 + 109 = 545
PASS - MID_RS1: SMOTE k_neighbors >= 1                                        k=5
PASS - MID_RS1: k_neighbors (5) < minority count of EVERY inner-training set (14) k=5 < min minority 14
PASS - MID_RS1: no TEST player appears in any E05 artefact                    leaked=0
PASS - MID_RS1_2: K (10) <= smallest TRAIN class count (20)                   K=10 m=20
PASS - MID_RS1_2 fold 0: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 381, 2: 18, 1: 79} / val {0: 43, 1: 9, 2: 2}
PASS - MID_RS1_2 fold 0: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 305, 1: 63, 2: 14} / ival {2: 4, 0: 76, 1: 16}
PASS - MID_RS1_2 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               382 + 96 = 478
PASS - MID_RS1_2 fold 1: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 381, 2: 18, 1: 79} / val {0: 43, 1: 9, 2: 2}
PASS - MID_RS1_2 fold 1: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 305, 1: 63, 2: 14} / ival {0: 76, 1: 16, 2: 4}
PASS - MID_RS1_2 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               382 + 96 = 478
PASS - MID_RS1_2 fold 2: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 381, 2: 18, 1: 80} / val {0: 43, 1: 8, 2: 2}
PASS - MID_RS1_2 fold 2: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 305, 1: 64, 2: 14} / ival {1: 16, 0: 76, 2: 4}
PASS - MID_RS1_2 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               383 + 96 = 479
PASS - MID_RS1_2 fold 3: every class present in OUTER_TRAIN and OUTER_VAL     train {2: 18, 1: 80, 0: 381} / val {0: 43, 2: 2, 1: 8}
PASS - MID_RS1_2 fold 3: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 305, 2: 14, 1: 64} / ival {0: 76, 1: 16, 2: 4}
PASS - MID_RS1_2 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               383 + 96 = 479
PASS - MID_RS1_2 fold 4: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 382, 2: 18, 1: 79} / val {0: 42, 2: 2, 1: 9}
PASS - MID_RS1_2 fold 4: every class present in INNER_TRAIN and INNER_VAL     itrain {2: 14, 0: 306, 1: 63} / ival {0: 76, 1: 16, 2: 4}
PASS - MID_RS1_2 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               383 + 96 = 479
PASS - MID_RS1_2 fold 5: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 382, 2: 18, 1: 79} / val {2: 2, 0: 42, 1: 9}
PASS - MID_RS1_2 fold 5: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 306, 1: 63, 2: 14} / ival {0: 76, 1: 16, 2: 4}
PASS - MID_RS1_2 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               383 + 96 = 479
PASS - MID_RS1_2 fold 6: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 382, 2: 18, 1: 79} / val {1: 9, 0: 42, 2: 2}
PASS - MID_RS1_2 fold 6: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 306, 1: 63, 2: 14} / ival {0: 76, 1: 16, 2: 4}
PASS - MID_RS1_2 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               383 + 96 = 479
PASS - MID_RS1_2 fold 7: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 382, 2: 18, 1: 79} / val {1: 9, 0: 42, 2: 2}
PASS - MID_RS1_2 fold 7: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 306, 2: 14, 1: 63} / ival {0: 76, 1: 16, 2: 4}
PASS - MID_RS1_2 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               383 + 96 = 479
PASS - MID_RS1_2 fold 8: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 382, 2: 18, 1: 79} / val {0: 42, 2: 2, 1: 9}
PASS - MID_RS1_2 fold 8: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 306, 1: 63, 2: 14} / ival {0: 76, 2: 4, 1: 16}
PASS - MID_RS1_2 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               383 + 96 = 479
PASS - MID_RS1_2 fold 9: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 382, 2: 18, 1: 79} / val {2: 2, 1: 9, 0: 42}
PASS - MID_RS1_2 fold 9: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 63, 0: 306, 2: 14} / ival {1: 16, 0: 76, 2: 4}
PASS - MID_RS1_2 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               383 + 96 = 479
PASS - MID_RS1_2: the 10 OUTER_VAL sets partition TRAIN exactly               532 val rows vs 532 train players
PASS - MID_RS1_2: final inner split has every class on both sides             itrain {0: 339, 1: 70, 2: 16} / ival {0: 85, 1: 18, 2: 4}
PASS - MID_RS1_2: final INNER_TRAIN + INNER_VAL == TRAIN                      425 + 107 = 532
PASS - MID_RS1_2: SMOTE k_neighbors >= 1                                      k=5
PASS - MID_RS1_2: k_neighbors (5) < minority count of EVERY inner-training set (14) k=5 < min minority 14
PASS - MID_RS1_2: no TEST player appears in any E05 artefact                  leaked=0
PASS - MID_RS1_3: K (10) <= smallest TRAIN class count (20)                   K=10 m=20
PASS - MID_RS1_3 fold 0: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 378, 2: 18, 1: 79} / val {0: 42, 1: 9, 2: 2}
PASS - MID_RS1_3 fold 0: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 302, 1: 63, 2: 15} / ival {0: 76, 2: 3, 1: 16}
PASS - MID_RS1_3 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 95 = 475
PASS - MID_RS1_3 fold 1: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 378, 2: 18, 1: 79} / val {0: 42, 1: 9, 2: 2}
PASS - MID_RS1_3 fold 1: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 302, 1: 63, 2: 15} / ival {0: 76, 1: 16, 2: 3}
PASS - MID_RS1_3 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 95 = 475
PASS - MID_RS1_3 fold 2: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 378, 2: 18, 1: 79} / val {0: 42, 1: 9, 2: 2}
PASS - MID_RS1_3 fold 2: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 302, 1: 63, 2: 15} / ival {0: 76, 1: 16, 2: 3}
PASS - MID_RS1_3 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 95 = 475
PASS - MID_RS1_3 fold 3: every class present in OUTER_TRAIN and OUTER_VAL     train {2: 18, 1: 79, 0: 378} / val {0: 42, 1: 9, 2: 2}
PASS - MID_RS1_3 fold 3: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 302, 1: 63, 2: 15} / ival {1: 16, 0: 76, 2: 3}
PASS - MID_RS1_3 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 95 = 475
PASS - MID_RS1_3 fold 4: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 378, 2: 18, 1: 79} / val {0: 42, 1: 9, 2: 2}
PASS - MID_RS1_3 fold 4: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 302, 2: 15, 1: 63} / ival {0: 76, 1: 16, 2: 3}
PASS - MID_RS1_3 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 95 = 475
PASS - MID_RS1_3 fold 5: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 378, 2: 18, 1: 79} / val {2: 2, 0: 42, 1: 9}
PASS - MID_RS1_3 fold 5: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 302, 1: 63, 2: 15} / ival {0: 76, 1: 16, 2: 3}
PASS - MID_RS1_3 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 95 = 475
PASS - MID_RS1_3 fold 6: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 378, 2: 18, 1: 79} / val {1: 9, 0: 42, 2: 2}
PASS - MID_RS1_3 fold 6: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 63, 0: 302, 2: 15} / ival {0: 76, 1: 16, 2: 3}
PASS - MID_RS1_3 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 95 = 475
PASS - MID_RS1_3 fold 7: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 378, 2: 18, 1: 79} / val {0: 42, 1: 9, 2: 2}
PASS - MID_RS1_3 fold 7: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 302, 2: 15, 1: 63} / ival {0: 76, 1: 16, 2: 3}
PASS - MID_RS1_3 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 95 = 475
PASS - MID_RS1_3 fold 8: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 378, 2: 18, 1: 80} / val {0: 42, 2: 2, 1: 8}
PASS - MID_RS1_3 fold 8: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 302, 2: 14, 1: 64} / ival {1: 16, 0: 76, 2: 4}
PASS - MID_RS1_3 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 96 = 476
PASS - MID_RS1_3 fold 9: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 378, 2: 18, 1: 80} / val {2: 2, 1: 8, 0: 42}
PASS - MID_RS1_3 fold 9: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 302, 1: 64, 2: 14} / ival {0: 76, 1: 16, 2: 4}
PASS - MID_RS1_3 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               380 + 96 = 476
PASS - MID_RS1_3: the 10 OUTER_VAL sets partition TRAIN exactly               528 val rows vs 528 train players
PASS - MID_RS1_3: final inner split has every class on both sides             itrain {0: 336, 1: 70, 2: 16} / ival {1: 18, 0: 84, 2: 4}
PASS - MID_RS1_3: final INNER_TRAIN + INNER_VAL == TRAIN                      422 + 106 = 528
PASS - MID_RS1_3: SMOTE k_neighbors >= 1                                      k=5
PASS - MID_RS1_3: k_neighbors (5) < minority count of EVERY inner-training set (14) k=5 < min minority 14
PASS - MID_RS1_3: no TEST player appears in any E05 artefact                  leaked=0
PASS - MID_RS1_5: K (10) <= smallest TRAIN class count (19)                   K=10 m=19
PASS - MID_RS1_5 fold 0: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 374, 2: 17, 1: 81} / val {1: 9, 0: 42, 2: 2}
PASS - MID_RS1_5 fold 0: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 299, 1: 65, 2: 13} / ival {0: 75, 1: 16, 2: 4}
PASS - MID_RS1_5 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               377 + 95 = 472
PASS - MID_RS1_5 fold 1: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 374, 2: 17, 1: 81} / val {2: 2, 0: 42, 1: 9}
PASS - MID_RS1_5 fold 1: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 299, 1: 65, 2: 13} / ival {0: 75, 1: 16, 2: 4}
PASS - MID_RS1_5 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               377 + 95 = 472
PASS - MID_RS1_5 fold 2: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 374, 2: 17, 1: 81} / val {0: 42, 1: 9, 2: 2}
PASS - MID_RS1_5 fold 2: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 299, 1: 65, 2: 13} / ival {0: 75, 1: 16, 2: 4}
PASS - MID_RS1_5 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               377 + 95 = 472
PASS - MID_RS1_5 fold 3: every class present in OUTER_TRAIN and OUTER_VAL     train {2: 17, 1: 81, 0: 374} / val {0: 42, 2: 2, 1: 9}
PASS - MID_RS1_5 fold 3: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 65, 0: 299, 2: 13} / ival {0: 75, 1: 16, 2: 4}
PASS - MID_RS1_5 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               377 + 95 = 472
PASS - MID_RS1_5 fold 4: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 374, 2: 17, 1: 81} / val {0: 42, 1: 9, 2: 2}
PASS - MID_RS1_5 fold 4: every class present in INNER_TRAIN and INNER_VAL     itrain {2: 13, 0: 299, 1: 65} / ival {0: 75, 1: 16, 2: 4}
PASS - MID_RS1_5 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               377 + 95 = 472
PASS - MID_RS1_5 fold 5: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 374, 2: 18, 1: 81} / val {0: 42, 1: 9, 2: 1}
PASS - MID_RS1_5 fold 5: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 299, 1: 65, 2: 14} / ival {0: 75, 2: 4, 1: 16}
PASS - MID_RS1_5 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               378 + 95 = 473
PASS - MID_RS1_5 fold 6: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 375, 2: 17, 1: 81} / val {0: 41, 1: 9, 2: 2}
PASS - MID_RS1_5 fold 6: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 300, 1: 65, 2: 13} / ival {0: 75, 1: 16, 2: 4}
PASS - MID_RS1_5 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               378 + 95 = 473
PASS - MID_RS1_5 fold 7: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 375, 2: 17, 1: 81} / val {0: 41, 1: 9, 2: 2}
PASS - MID_RS1_5 fold 7: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 300, 2: 13, 1: 65} / ival {0: 75, 1: 16, 2: 4}
PASS - MID_RS1_5 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               378 + 95 = 473
PASS - MID_RS1_5 fold 8: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 375, 2: 17, 1: 81} / val {2: 2, 0: 41, 1: 9}
PASS - MID_RS1_5 fold 8: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 300, 1: 65, 2: 13} / ival {1: 16, 0: 75, 2: 4}
PASS - MID_RS1_5 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               378 + 95 = 473
PASS - MID_RS1_5 fold 9: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 375, 2: 17, 1: 81} / val {1: 9, 0: 41, 2: 2}
PASS - MID_RS1_5 fold 9: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 300, 2: 13, 1: 65} / ival {2: 4, 1: 16, 0: 75}
PASS - MID_RS1_5 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               378 + 95 = 473
PASS - MID_RS1_5: the 10 OUTER_VAL sets partition TRAIN exactly               525 val rows vs 525 train players
PASS - MID_RS1_5: final inner split has every class on both sides             itrain {1: 72, 0: 333, 2: 15} / ival {0: 83, 1: 18, 2: 4}
PASS - MID_RS1_5: final INNER_TRAIN + INNER_VAL == TRAIN                      420 + 105 = 525
PASS - MID_RS1_5: SMOTE k_neighbors >= 1                                      k=5
PASS - MID_RS1_5: k_neighbors (5) < minority count of EVERY inner-training set (13) k=5 < min minority 13
PASS - MID_RS1_5: no TEST player appears in any E05 artefact                  leaked=0
PASS - FWD_RS1: K (10) <= smallest TRAIN class count (13)                     K=10 m=13
PASS - FWD_RS1 fold 0: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 265, 1: 76, 2: 11} / val {0: 30, 1: 8, 2: 2}
PASS - FWD_RS1 fold 0: every class present in INNER_TRAIN and INNER_VAL       itrain {1: 61, 0: 211, 2: 9} / ival {1: 15, 0: 54, 2: 2}
PASS - FWD_RS1 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 281 + 71 = 352
PASS - FWD_RS1 fold 1: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 265, 1: 76, 2: 11} / val {1: 8, 0: 30, 2: 2}
PASS - FWD_RS1 fold 1: every class present in INNER_TRAIN and INNER_VAL       itrain {1: 61, 0: 211, 2: 9} / ival {0: 54, 1: 15, 2: 2}
PASS - FWD_RS1 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 281 + 71 = 352
PASS - FWD_RS1 fold 2: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 265, 1: 76, 2: 12} / val {0: 30, 1: 8, 2: 1}
PASS - FWD_RS1 fold 2: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 212, 2: 9, 1: 61} / ival {0: 53, 1: 15, 2: 3}
PASS - FWD_RS1 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 282 + 71 = 353
PASS - FWD_RS1 fold 3: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 265, 1: 76, 2: 12} / val {0: 30, 2: 1, 1: 8}
PASS - FWD_RS1 fold 3: every class present in INNER_TRAIN and INNER_VAL       itrain {1: 61, 0: 212, 2: 9} / ival {0: 53, 2: 3, 1: 15}
PASS - FWD_RS1 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 282 + 71 = 353
PASS - FWD_RS1 fold 4: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 265, 1: 76, 2: 12} / val {1: 8, 0: 30, 2: 1}
PASS - FWD_RS1 fold 4: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 212, 1: 61, 2: 9} / ival {1: 15, 0: 53, 2: 3}
PASS - FWD_RS1 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 282 + 71 = 353
PASS - FWD_RS1 fold 5: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 266, 1: 75, 2: 12} / val {0: 29, 2: 1, 1: 9}
PASS - FWD_RS1 fold 5: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 212, 1: 60, 2: 10} / ival {0: 54, 1: 15, 2: 2}
PASS - FWD_RS1 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 282 + 71 = 353
PASS - FWD_RS1 fold 6: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 266, 1: 75, 2: 12} / val {1: 9, 0: 29, 2: 1}
PASS - FWD_RS1 fold 6: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 212, 1: 60, 2: 10} / ival {1: 15, 0: 54, 2: 2}
PASS - FWD_RS1 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 282 + 71 = 353
PASS - FWD_RS1 fold 7: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 266, 1: 75, 2: 12} / val {1: 9, 2: 1, 0: 29}
PASS - FWD_RS1 fold 7: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 212, 1: 60, 2: 10} / ival {0: 54, 1: 15, 2: 2}
PASS - FWD_RS1 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 282 + 71 = 353
PASS - FWD_RS1 fold 8: every class present in OUTER_TRAIN and OUTER_VAL       train {0: 266, 1: 75, 2: 12} / val {0: 29, 1: 9, 2: 1}
PASS - FWD_RS1 fold 8: every class present in INNER_TRAIN and INNER_VAL       itrain {1: 60, 0: 212, 2: 10} / ival {0: 54, 2: 2, 1: 15}
PASS - FWD_RS1 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 282 + 71 = 353
PASS - FWD_RS1 fold 9: every class present in OUTER_TRAIN and OUTER_VAL       train {1: 76, 0: 266, 2: 11} / val {0: 29, 1: 8, 2: 2}
PASS - FWD_RS1 fold 9: every class present in INNER_TRAIN and INNER_VAL       itrain {0: 212, 1: 61, 2: 9} / ival {1: 15, 0: 54, 2: 2}
PASS - FWD_RS1 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN                 282 + 71 = 353
PASS - FWD_RS1: the 10 OUTER_VAL sets partition TRAIN exactly                 392 val rows vs 392 train players
PASS - FWD_RS1: final inner split has every class on both sides               itrain {0: 236, 1: 67, 2: 10} / ival {0: 59, 2: 3, 1: 17}
PASS - FWD_RS1: final INNER_TRAIN + INNER_VAL == TRAIN                        313 + 79 = 392
PASS - FWD_RS1: SMOTE k_neighbors >= 1                                        k=5
PASS - FWD_RS1: k_neighbors (5) < minority count of EVERY inner-training set (9) k=5 < min minority 9
PASS - FWD_RS1: no TEST player appears in any E05 artefact                    leaked=0
PASS - FWD_RS1_2: K (10) <= smallest TRAIN class count (14)                   K=10 m=14
PASS - FWD_RS1_2 fold 0: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 261, 1: 84, 2: 13} / val {1: 10, 0: 29, 2: 1}
PASS - FWD_RS1_2 fold 0: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 67, 0: 209, 2: 10} / ival {2: 3, 1: 17, 0: 52}
PASS - FWD_RS1_2 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_2 fold 1: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 261, 1: 84, 2: 13} / val {1: 10, 0: 29, 2: 1}
PASS - FWD_RS1_2 fold 1: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 209, 1: 67, 2: 10} / ival {1: 17, 0: 52, 2: 3}
PASS - FWD_RS1_2 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_2 fold 2: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 84, 0: 261, 2: 13} / val {0: 29, 1: 10, 2: 1}
PASS - FWD_RS1_2 fold 2: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 209, 1: 67, 2: 10} / ival {1: 17, 0: 52, 2: 3}
PASS - FWD_RS1_2 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_2 fold 3: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 261, 1: 84, 2: 13} / val {0: 29, 1: 10, 2: 1}
PASS - FWD_RS1_2 fold 3: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 67, 0: 209, 2: 10} / ival {0: 52, 1: 17, 2: 3}
PASS - FWD_RS1_2 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_2 fold 4: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 261, 1: 85, 2: 12} / val {0: 29, 2: 2, 1: 9}
PASS - FWD_RS1_2 fold 4: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 208, 1: 68, 2: 10} / ival {1: 17, 0: 53, 2: 2}
PASS - FWD_RS1_2 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_2 fold 5: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 261, 1: 85, 2: 12} / val {0: 29, 2: 2, 1: 9}
PASS - FWD_RS1_2 fold 5: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 68, 0: 208, 2: 10} / ival {0: 53, 1: 17, 2: 2}
PASS - FWD_RS1_2 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_2 fold 6: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 261, 1: 85, 2: 12} / val {1: 9, 0: 29, 2: 2}
PASS - FWD_RS1_2 fold 6: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 208, 1: 68, 2: 10} / ival {0: 53, 1: 17, 2: 2}
PASS - FWD_RS1_2 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_2 fold 7: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 261, 1: 85, 2: 12} / val {0: 29, 1: 9, 2: 2}
PASS - FWD_RS1_2 fold 7: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 68, 0: 208, 2: 10} / ival {0: 53, 1: 17, 2: 2}
PASS - FWD_RS1_2 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_2 fold 8: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 261, 1: 85, 2: 13} / val {0: 29, 1: 9, 2: 1}
PASS - FWD_RS1_2 fold 8: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 209, 1: 68, 2: 10} / ival {0: 52, 1: 17, 2: 3}
PASS - FWD_RS1_2 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               287 + 72 = 359
PASS - FWD_RS1_2 fold 9: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 261, 1: 85, 2: 13} / val {0: 29, 1: 9, 2: 1}
PASS - FWD_RS1_2 fold 9: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 68, 0: 209, 2: 10} / ival {0: 52, 1: 17, 2: 3}
PASS - FWD_RS1_2 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               287 + 72 = 359
PASS - FWD_RS1_2: the 10 OUTER_VAL sets partition TRAIN exactly               398 val rows vs 398 train players
PASS - FWD_RS1_2: final inner split has every class on both sides             itrain {1: 75, 0: 232, 2: 11} / ival {1: 19, 0: 58, 2: 3}
PASS - FWD_RS1_2: final INNER_TRAIN + INNER_VAL == TRAIN                      318 + 80 = 398
PASS - FWD_RS1_2: SMOTE k_neighbors >= 1                                      k=5
PASS - FWD_RS1_2: k_neighbors (5) < minority count of EVERY inner-training set (10) k=5 < min minority 10
PASS - FWD_RS1_2: no TEST player appears in any E05 artefact                  leaked=0
PASS - FWD_RS1_3: K (10) <= smallest TRAIN class count (13)                   K=10 m=13
PASS - FWD_RS1_3 fold 0: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 267, 1: 84, 2: 12} / val {0: 30, 1: 10, 2: 1}
PASS - FWD_RS1_3 fold 0: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 213, 1: 67, 2: 10} / ival {0: 54, 1: 17, 2: 2}
PASS - FWD_RS1_3 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               290 + 73 = 363
PASS - FWD_RS1_3 fold 1: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 267, 1: 85, 2: 11} / val {2: 2, 0: 30, 1: 9}
PASS - FWD_RS1_3 fold 1: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 68, 0: 213, 2: 9} / ival {0: 54, 1: 17, 2: 2}
PASS - FWD_RS1_3 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               290 + 73 = 363
PASS - FWD_RS1_3 fold 2: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 267, 1: 85, 2: 11} / val {0: 30, 1: 9, 2: 2}
PASS - FWD_RS1_3 fold 2: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 213, 1: 68, 2: 9} / ival {0: 54, 1: 17, 2: 2}
PASS - FWD_RS1_3 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               290 + 73 = 363
PASS - FWD_RS1_3 fold 3: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 267, 1: 85, 2: 11} / val {0: 30, 2: 2, 1: 9}
PASS - FWD_RS1_3 fold 3: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 213, 2: 9, 1: 68} / ival {0: 54, 1: 17, 2: 2}
PASS - FWD_RS1_3 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               290 + 73 = 363
PASS - FWD_RS1_3 fold 4: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 267, 1: 85, 2: 12} / val {0: 30, 1: 9, 2: 1}
PASS - FWD_RS1_3 fold 4: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 213, 2: 10, 1: 68} / ival {0: 54, 1: 17, 2: 2}
PASS - FWD_RS1_3 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               291 + 73 = 364
PASS - FWD_RS1_3 fold 5: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 85, 0: 267, 2: 12} / val {0: 30, 1: 9, 2: 1}
PASS - FWD_RS1_3 fold 5: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 213, 1: 68, 2: 10} / ival {0: 54, 1: 17, 2: 2}
PASS - FWD_RS1_3 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               291 + 73 = 364
PASS - FWD_RS1_3 fold 6: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 267, 1: 85, 2: 12} / val {0: 30, 1: 9, 2: 1}
PASS - FWD_RS1_3 fold 6: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 213, 1: 68, 2: 10} / ival {1: 17, 0: 54, 2: 2}
PASS - FWD_RS1_3 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               291 + 73 = 364
PASS - FWD_RS1_3 fold 7: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 268, 1: 84, 2: 12} / val {0: 29, 1: 10, 2: 1}
PASS - FWD_RS1_3 fold 7: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 214, 1: 67, 2: 10} / ival {0: 54, 1: 17, 2: 2}
PASS - FWD_RS1_3 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               291 + 73 = 364
PASS - FWD_RS1_3 fold 8: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 268, 1: 84, 2: 12} / val {1: 10, 0: 29, 2: 1}
PASS - FWD_RS1_3 fold 8: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 214, 2: 10, 1: 67} / ival {0: 54, 1: 17, 2: 2}
PASS - FWD_RS1_3 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               291 + 73 = 364
PASS - FWD_RS1_3 fold 9: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 268, 1: 84, 2: 12} / val {1: 10, 2: 1, 0: 29}
PASS - FWD_RS1_3 fold 9: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 67, 0: 214, 2: 10} / ival {0: 54, 1: 17, 2: 2}
PASS - FWD_RS1_3 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               291 + 73 = 364
PASS - FWD_RS1_3: the 10 OUTER_VAL sets partition TRAIN exactly               404 val rows vs 404 train players
PASS - FWD_RS1_3: final inner split has every class on both sides             itrain {0: 238, 1: 75, 2: 10} / ival {0: 59, 1: 19, 2: 3}
PASS - FWD_RS1_3: final INNER_TRAIN + INNER_VAL == TRAIN                      323 + 81 = 404
PASS - FWD_RS1_3: SMOTE k_neighbors >= 1                                      k=5
PASS - FWD_RS1_3: k_neighbors (5) < minority count of EVERY inner-training set (9) k=5 < min minority 9
PASS - FWD_RS1_3: no TEST player appears in any E05 artefact                  leaked=0
PASS - FWD_RS1_5: K (10) <= smallest TRAIN class count (14)                   K=10 m=14
PASS - FWD_RS1_5 fold 0: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 263, 1: 82, 2: 13} / val {0: 30, 1: 9, 2: 1}
PASS - FWD_RS1_5 fold 0: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 210, 1: 66, 2: 10} / ival {2: 3, 1: 16, 0: 53}
PASS - FWD_RS1_5 fold 0: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_5 fold 1: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 263, 1: 82, 2: 13} / val {0: 30, 1: 9, 2: 1}
PASS - FWD_RS1_5 fold 1: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 210, 1: 66, 2: 10} / ival {0: 53, 1: 16, 2: 3}
PASS - FWD_RS1_5 fold 1: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_5 fold 2: every class present in OUTER_TRAIN and OUTER_VAL     train {1: 82, 0: 263, 2: 13} / val {0: 30, 1: 9, 2: 1}
PASS - FWD_RS1_5 fold 2: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 210, 1: 66, 2: 10} / ival {1: 16, 0: 53, 2: 3}
PASS - FWD_RS1_5 fold 2: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_5 fold 3: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 264, 1: 81, 2: 13} / val {0: 29, 2: 1, 1: 10}
PASS - FWD_RS1_5 fold 3: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 65, 0: 211, 2: 10} / ival {0: 53, 1: 16, 2: 3}
PASS - FWD_RS1_5 fold 3: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_5 fold 4: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 264, 1: 82, 2: 12} / val {1: 9, 0: 29, 2: 2}
PASS - FWD_RS1_5 fold 4: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 211, 1: 65, 2: 10} / ival {1: 17, 0: 53, 2: 2}
PASS - FWD_RS1_5 fold 4: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_5 fold 5: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 264, 1: 82, 2: 12} / val {0: 29, 1: 9, 2: 2}
PASS - FWD_RS1_5 fold 5: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 211, 2: 10, 1: 65} / ival {0: 53, 1: 17, 2: 2}
PASS - FWD_RS1_5 fold 5: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_5 fold 6: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 264, 1: 82, 2: 12} / val {1: 9, 0: 29, 2: 2}
PASS - FWD_RS1_5 fold 6: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 211, 1: 65, 2: 10} / ival {0: 53, 1: 17, 2: 2}
PASS - FWD_RS1_5 fold 6: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_5 fold 7: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 264, 1: 82, 2: 12} / val {0: 29, 1: 9, 2: 2}
PASS - FWD_RS1_5 fold 7: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 65, 0: 211, 2: 10} / ival {0: 53, 1: 17, 2: 2}
PASS - FWD_RS1_5 fold 7: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               286 + 72 = 358
PASS - FWD_RS1_5 fold 8: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 264, 1: 82, 2: 13} / val {0: 29, 1: 9, 2: 1}
PASS - FWD_RS1_5 fold 8: every class present in INNER_TRAIN and INNER_VAL     itrain {0: 211, 1: 66, 2: 10} / ival {0: 53, 1: 16, 2: 3}
PASS - FWD_RS1_5 fold 8: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               287 + 72 = 359
PASS - FWD_RS1_5 fold 9: every class present in OUTER_TRAIN and OUTER_VAL     train {0: 264, 1: 82, 2: 13} / val {1: 9, 0: 29, 2: 1}
PASS - FWD_RS1_5 fold 9: every class present in INNER_TRAIN and INNER_VAL     itrain {1: 66, 0: 211, 2: 10} / ival {0: 53, 2: 3, 1: 16}
PASS - FWD_RS1_5 fold 9: INNER_TRAIN + INNER_VAL == OUTER_TRAIN               287 + 72 = 359
PASS - FWD_RS1_5: the 10 OUTER_VAL sets partition TRAIN exactly               398 val rows vs 398 train players
PASS - FWD_RS1_5: final inner split has every class on both sides             itrain {0: 234, 1: 73, 2: 11} / ival {0: 59, 2: 3, 1: 18}
PASS - FWD_RS1_5: final INNER_TRAIN + INNER_VAL == TRAIN                      318 + 80 = 398
PASS - FWD_RS1_5: SMOTE k_neighbors >= 1                                      k=5
PASS - FWD_RS1_5: k_neighbors (5) < minority count of EVERY inner-training set (10) k=5 < min minority 10
PASS - FWD_RS1_5: no TEST player appears in any E05 artefact                  leaked=0
PASS - regenerating E05 reproduces all five hashes                            identical=True
PEND - partner NORMALIZED assignment hashes available for comparison          PENDING
```

## 8. Warnings / anomalies

- **K was reduced below 10 for 4 datasets:** `GK_RS1` K=8 (smallest TRAIN class = 8), `GK_RS1_2` K=8 (smallest TRAIN class = 8), `GK_RS1_3` K=8 (smallest TRAIN class = 8), `GK_RS1_5` K=8 (smallest TRAIN class = 8). This is the anticipated football-specific necessity of PLAN 8.2, recorded with its reason. It is **not** a stop condition, and no observation was duplicated to force K = 10.
- **SMOTE `k_neighbors` was reduced below 5 for 4 datasets:** `GK_RS1` k=4 (min inner-train minority = 5), `GK_RS1_2` k=4 (min inner-train minority = 5), `GK_RS1_3` k=4 (min inner-train minority = 5), `GK_RS1_5` k=4 (min inner-train minority = 5). Recorded per dataset with its reason, as PLAN 11.1 requires. Not a stop condition, and no observation was duplicated.
- The partner comparison for all five hashes is **PENDING**. No PASS is fabricated. This is the step at which a library difference between the two runs would reveal itself, which is precisely why the hashes are compared here instead of versions being matched in advance.

## 9. Deviations

```
NONE
```

## 10. Stage verdict

```
PASS - PARTNER CROSS-CHECK PENDING
```


---

# E06 - Build the eight pipelines and validate the machinery

## 1. Purpose

Prove that the pipelines, the weight routing and the leakage barrier behave as specified **on the actually installed libraries**, before any research model is fitted. **No feature is selected for research use and no research result is produced at E06.**

## 2. Inputs actually used

```
a synthetic three-class imbalanced fixture built in-script
    122 rows (90 Regular / 24 Elite / 8 Superstar), 6 features,
    one injected NaN to exercise the imputer

plus a REAL-data smoke fit:
  e02_modeling_data/modeling/DEF_RS1_X.csv   INNER_TRAIN rows of fold 0 only
  e02_modeling_data/modeling/DEF_RS1_y.csv
  e05_folds/INNER_SPLITS_CV.csv              to select those rows
  e05_folds/smote_neighborhood.csv           k_neighbors for that dataset
```

## 3. Operations performed

The eight pipelines were built as `imblearn.pipeline.Pipeline` objects with the frozen step names `impute / select / smote / scale / model`. The name `model` is load-bearing: the XGB routing key `model__sample_weight` depends on it.

```
LOGREG|smote   impute -> select -> smote -> scale -> model
LOGREG|weight  impute -> select -> scale -> model
RF|smote       impute -> select -> smote -> model
RF|weight      impute -> select -> model
XGB|smote      impute -> select -> smote -> model
XGB|weight     impute -> select -> model
MLP|smote      impute -> select -> smote -> scale -> model
MLP|weight     impute -> select -> scale -> model
```

`impute` is `SimpleImputer(strategy="median", keep_empty_features=True)`. `select` is the frozen `AnovaCorrSelector` (strict `F > 0.4`, strict `|r| > 0.90`, empty concept table). `smote` is `SMOTE(random_state=42, k_neighbors=k_D)`. Every fit went through the single `fit_pipeline` entry point; `pipe.fit` is never called anywhere else.

One cheap-but-faithful configuration per algorithm was used for mechanical testing only - the MLP used its real architecture and the full `epochs=100`, on the small fixture. **No grid was searched.**

Scripts: `scripts/selector.py`, `scripts/pipelines.py`, `scripts/e06_machinery.py`.

## 4. Commands executed

```
python scripts/e06_machinery.py
```

## 5. Outputs produced

```
e06_machinery_validation/pipelines_built.json
e06_machinery_validation/leakage_mutation_test.log
e06_machinery_validation/weight_routing_tests.log
e06_machinery_validation/transform_invariance.log
e06_machinery_validation/selector_unit_tests.log
e06_machinery_validation/mlp_determinism_check.json
```

## 6. Realized results

### Evidence, not merely "passed"

```
LEAKAGE MUTATION TEST
  fit rows      indices 0..99
  perturbed     indices 100..121, every feature x 1e6, labels rotated
  compared      imputer medians, selector medians, selector F scores,
                selected feature set, scaler mean_ and scale_
  result        all eight pipelines bit-identical before vs after

WR-1  XGB weighting arm, weights captured from the estimator itself
        length          122   (== len(y_fit))
        distinct values 3
        first six       [0.451852, 0.451852, 0.451852, 0.451852, 0.451852, 0.451852]
        expected        [0.451852, 0.451852, 0.451852, 0.451852, 0.451852, 0.451852]
WR-1b XGB SMOTE arm captured sample_weight = None

WR-2  MLP weighting arm, sample_weight captured inside keras.Model.fit
        constructor class_weight     'balanced'
        class_weight in _fit_kwargs  False   (removed by KerasClassifier)
        captured length              122
        max|captured - compute_sample_weight("balanced", y)|  1.59e-07
WR-2b MLP SMOTE arm: constructor class_weight=None, captured weight=None

WR-3  weights recomputed when y_fit changes
        full fixture distinct weights  [np.float64(0.4519), np.float64(1.6944), np.float64(5.0833)]
        subset       distinct weights  [np.float64(0.5667), np.float64(1.1333), np.float64(2.8333)]
WR-4  held-out labels perturbed -> realized weight vector unchanged: True
WR-5  no pipeline contains a resampler AND a weighting mechanism
WR-6  the arm is identical at the outer-refit and final-refit scopes,
        for all eight arms

TRANSFORM-TIME RESAMPLER INERTNESS
  call              transform_preprocessing(pipe, X)   - PLAN 17.1
  slice cross-check pipe[:-1].transform is legal for 6 arms and gives
                    bit-identical output; it raises AttributeError for the
                    2 arms whose slice contains the resampler:
                    RF|smote, XGB|smote
  row count         unchanged for all eight (122 in -> 122 out)
  determinism       repeated calls bit-identical for all eight

MLP DETERMINISM (measured once, reported either way)
  max|proba delta| over two identical fits   0.000e+00
  bitwise identical                          True

REAL-DATA SMOKE FIT  (DEF_RS1, INNER_TRAIN rows of fold 0)
  rows 456, candidate features 30, SMOTE k_neighbors 5
  algo   arm    n_selected max|sum p -1|
  LOGREG smote          23     2.22e-16
  LOGREG weight         23     2.22e-16
  MLP    smote          23     1.19e-07
  MLP    weight         23     1.19e-07
  RF     smote          23     6.66e-16
  RF     weight         23     1.33e-15
  XGB    smote          23     1.19e-07
  XGB    weight         23     1.19e-07
```

### Selector unit tests

```
PASS  medians computed only from the rows passed to fit
PASS  a perfectly collinear duplicate is pruned (|r| = 1.0 > 0.90)
PASS  a constant column is excluded and logged unscoreable_constant
PASS  an all-missing column keeps the matrix width (keep_empty_features=True) and is excluded
PASS  transform applies the STORED medians, never recomputed ones
PASS  selected_ is returned in ORIGINAL column order
PASS  no surviving pair exceeds |r| = 0.90
```

### Diagnostic measured early - an E10 gate, NOT an E06 gate

```
FAIL - EXEC E10 gate measured early: probability rows sum to 1 within 1e-9
       max deviation 1.192e-07; within tolerance: ['LOGREG|smote', 'LOGREG|weight', 'RF|smote', 'RF|weight']; NOT within: ['MLP|smote', 'MLP|weight', 'XGB|smote', 'XGB|weight']

algo|arm       proba dtype  max|sum-1|     within 1e-9
LOGREG|smote   float64      2.220e-16      True
LOGREG|weight  float64      2.220e-16      True
MLP|smote      float32      1.192e-07      False
MLP|weight     float32      1.192e-07      False
RF|smote       float64      6.661e-16      True
RF|weight      float64      1.332e-15      True
XGB|smote      float32      1.192e-07      False
XGB|weight     float32      1.192e-07      False
```

## 7. PASS / STOP checks

37 assertions, listed individually.

```
PASS - pipeline LOGREG|smote has the frozen step list                           ['impute', 'select', 'smote', 'scale', 'model']
PASS - pipeline LOGREG|weight has the frozen step list                          ['impute', 'select', 'scale', 'model']
PASS - pipeline RF|smote has the frozen step list                               ['impute', 'select', 'smote', 'model']
PASS - pipeline RF|weight has the frozen step list                              ['impute', 'select', 'model']
PASS - pipeline XGB|smote has the frozen step list                              ['impute', 'select', 'smote', 'model']
PASS - pipeline XGB|weight has the frozen step list                             ['impute', 'select', 'model']
PASS - pipeline MLP|smote has the frozen step list                              ['impute', 'select', 'smote', 'scale', 'model']
PASS - pipeline MLP|weight has the frozen step list                             ['impute', 'select', 'scale', 'model']
PASS - all eight pipelines built                                                8 built
PASS - trees are NOT scaled                                                     no scale step in any RF or XGB arm
PASS - SMOTE precedes scale where both exist (PLAN 10)                          smote -> scale in both LOGREG and MLP SMOTE arms
PASS - metadata routing is DISABLED, so model__sample_weight routes legacy-style enable_metadata_routing=False
PASS - all eight pipelines fit through fit_pipeline                             8 fitted
PASS - the resampler is inert at transform time: row count unchanged            all eight: transform rows == input rows
PASS - transform is deterministic across repeated calls                         all eight identical
PASS - pipe[:-1].transform agrees with transform_preprocessing wherever legal   6 arms legal and identical; 2 arms raise AttributeError because the slice contains a resampler
PASS - leakage mutation test: perturbing held-out rows changes NO fitted statistic imputer medians, selector medians, F scores, selected set and scaler statistics all bit-identical across all eight pipelines
PASS - WR-1: the XGB weighting arm receives NON-UNIFORM sample weights          len=122 distinct=3 values=[np.float64(0.451852), np.float64(1.694444), np.float64(5.083333)]
PASS - WR-1b: the XGB SMOTE arm receives NO sample weights                      captured=None
PASS - WR-2: the MLP weighting arm receives compute_sample_weight("balanced")   ctor class_weight='balanced'; class_weight removed from _fit_kwargs=True; max|captured-expected|=1.5894571969710114e-07
PASS - WR-2b: the MLP SMOTE arm carries no class_weight and no sample_weight    ctor=None captured=None
PASS - WR-3: weights are RECOMPUTED when y_fit changes                          full-fixture distinct=[np.float64(0.4519), np.float64(1.6944), np.float64(5.0833)] vs subset distinct=[np.float64(0.5667), np.float64(1.1333), np.float64(2.8333)]
PASS - WR-4: perturbing HELD-OUT labels leaves every realized weight unchanged  identical=True
PASS - WR-5: SMOTE and weighting are MUTUALLY EXCLUSIVE in all eight pipelines  violations: none
PASS - WR-5b: no SMOTE-arm fit passed any sample_weight or class_weight         verified for XGB and MLP SMOTE arms by capture
PASS - WR-6: the tuned imbalance ARM is preserved at both refit scopes          all eight arms identical at the outer-refit and final-refit scopes
PASS - selector unit test: medians computed only from the rows passed to fit    ok
PASS - selector unit test: a perfectly collinear duplicate is pruned (|r| = 1.0 > 0.90) ok
PASS - selector unit test: a constant column is excluded and logged unscoreable_constant ok
PASS - selector unit test: an all-missing column keeps the matrix width (keep_empty_features=True) and is excluded ok
PASS - selector unit test: transform applies the STORED medians, never recomputed ones ok
PASS - selector unit test: selected_ is returned in ORIGINAL column order       ok
PASS - selector unit test: no surviving pair exceeds |r| = 0.90                 ok
PASS - MLP determinism measured and recorded (not a gate on its value)          max_abs_proba_delta = 0.000e+00
PASS - all eight pipelines run on a REAL inner-training matrix (DEF_RS1 fold 0) 8 of 8
PASS - no TEST identifier entered the E06 smoke fit                             INNER_TRAIN rows of fold 0 only, read from INNER_SPLITS_CV.csv
PASS - every real-data probability row is a valid distribution (non-negative, sums to 1 within float32 epsilon) max deviation 1.192e-07 (float32 eps = 1.192e-07)
```

## 8. Warnings / anomalies

- **A documented source detail was re-verified and holds on the installed build.** `scikeras 0.13.0` `KerasClassifier` overrides `_fit_kwargs` to *remove* `class_weight` - the source comment reads "remove class_weight since KerasClassifier re-processes it into sample_weight" - and `fit` then performs `sample_weight *= compute_sample_weight(class_weight=self.class_weight, y=y)`. This is exactly the mechanism PLAN 11.3 documents. The base-class `BaseWrapper._fit_kwargs` does list `class_weight`, which is misleading in isolation; the subclass override is what applies. WR-2 asserts the realized weights, so the conclusion rests on measurement, not on reading.
- **WR-2 captured weights differ from `compute_sample_weight` by `1.59e-07`, not exactly zero.** Keras casts `sample_weight` to float32 before the fit, so the captured vector is the float32 image of the float64 weights. This is within `np.allclose` and is a storage precision artefact, not a weighting error: the weighting mechanism, the recomputation per fit scope and the exclusion of held-out labels are all asserted separately by WR-2, WR-3 and WR-4.
- MLP determinism delta is `0.000e+00`. Bit-exact on this build. This is measured and reported, never a stop condition (PLAN 22.3).

### FORWARD RISK FOR E10 - requires a decision before E10 is run

```
EXEC E10 PASS condition:  "every probability row sums to 1 within 1e-9"

MEASURED on real data (DEF_RS1, INNER_TRAIN of fold 0):
    LOGREG   float64   max|sum-1| = 2.220e-16   WITHIN 1e-9
    RF       float64   max|sum-1| = 1.332e-15   WITHIN 1e-9
    XGB      float32   max|sum-1| = 1.192e-07   NOT within 1e-9
    MLP      float32   max|sum-1| = 1.192e-07   NOT within 1e-9

1.192e-07 is EXACTLY 2^-23, i.e. float32 machine epsilon. XGBoost and Keras
return float32 probabilities, so this is a HARD FLOOR of the output dtype,
not an accumulation error and not an implementation defect. NO correct
implementation can satisfy a 1e-9 tolerance on a float32 probability row.

CONSEQUENCE: as written, the E10 gate is unattainable for 2 of the 4
algorithms and would STOP the study at E10 for a purely numeric reason.

NOT ACTED ON. No threshold was changed, and neither frozen document was
modified. E06 does not list this gate, so it does not affect the E06
verdict. It is raised here, before the expensive stage, for your decision.
```

- The real-data smoke fit is machinery evidence only. Its selected counts are **not** a research result and are not carried forward; E07 produces the reported feature sets from the full 80%, and E08 re-selects inside every tuning fit.

## 9. Deviations

**ONE deviation from the literal text of EXECUTION_FROM_POOLS.md, resolved in favour of COMPLETE_RESEARCH_PLAN.md.**

```
EXEC E14 gives the concrete call:  Z = final_pipe[:-1].transform(X_cand)

That call is INVALID for the pipeline SHAPES whose slice ends in the
sampler - RF|smote and XGB|smote. A resampler is not a transformer, so
such a slice exposes no .transform and raises AttributeError. imblearn
inactivates resamplers inside Pipeline.transform, but only on the FULL
pipeline - not on a slice. LOGREG|smote and MLP|smote slice LEGALLY
because a scale step follows the sampler; six of the eight arms are legal.

IMPLEMENTED INSTEAD, per PLAN 17.1 verbatim:
    apply the fitted deterministic steps in pipeline order,
    SKIPPING the resampler  ->  imputer -> selector -> scaler
    scripts/pipelines.py :: transform_preprocessing(pipe, X)

EQUIVALENCE EVIDENCE: for the 6 arms whose slice contains no
resampler, pipe[:-1].transform and transform_preprocessing return
bit-identical matrices.

AUTHORITY: EXECUTION_FROM_POOLS.md section 0 states that where it and
the plan appear to disagree, THE PLAN GOVERNS and the disagreement is
a defect in the execution document to be fixed. No methodology changed:
the preprocessing order, the skipped resampler and the explained
estimator are exactly as PLAN 17.1 specifies.

NOT AMENDED: the two frozen documents were not modified, as
instructed. Logged here for your decision.
```

This affects **E14**, not E00-E07: no SHAP value is computed in this
checkpoint. It is recorded now because E06 is the step that found it.

## 10. Stage verdict

```
PASS
```


---

# E07 - The reported feature sets

## 1. Purpose

Produce the one reported feature set per dataset (Table B) and report how selective `F > 0.4` actually is on the local 80%. **These sets are reporting and provenance only.**

> **The E07 set is the REPORTED feature set. It is NOT a pre-filter for E08.** When E08 runs, every tuning fit starts from **all candidate features** and performs selection inside its own training scope. `AUDIT 07-A` will verify mechanically that E08 imports nothing from E07, and `AUDIT 09-A` will verify at E10 that the final pipeline's own selector reproduces this set - proving Table B is what the final model used **without** Table B having influenced tuning.

## 2. Inputs actually used

```
e02_modeling_data/modeling/<DATASET_ID>_X.csv    all candidate columns
e02_modeling_data/modeling/<DATASET_ID>_y.csv    final_class_encoded
e04_split/SPLIT_MANIFEST.csv                     to take TRAIN rows ONLY
```

## 3. Operations performed

```
rows  = that dataset's TRAIN players, canonical order       (the full 80%)

1. SimpleImputer(strategy="median", keep_empty_features=True).fit(rows)
   medians stored for transform; keep_empty_features=True is REQUIRED
2. F, p = f_classif(Ximp, y)
   constant column            -> excluded, unscoreable_constant
   non-finite F               -> excluded, unscoreable_nonfinite
   retained_1 = { F_j > 0.4 }   STRICT inequality
   p-values stored, DESCRIPTIVE ONLY, never used to select
3. correlation pruning on Ximp[:, retained_1]
   absolute Pearson; remove one member of a pair only when |r| > 0.90 STRICT
   walk pairs in DESCENDING |r|; RECOMPUTE R after each removal
   pair enumeration sorted by (-abs_r, idx_a, idx_b) so the walk is a pure
     function of the matrix even under identical |r|
   resolution:  1 CONCEPT - the pre-registered table is EMPTY at freeze
                2 ANOVA   - keep the higher F
                3 TIE     - keep the lexicographically earlier name
4. selected_ in ORIGINAL POOL column order
   checksum = sha256("\n".join(sorted(selected_)))
```

Script: `scripts/e07_feature_sets.py`, selector `scripts/selector.py`.

## 4. Commands executed

```
python scripts/e07_feature_sets.py
```

## 5. Outputs produced

```
e07_feature_selection/selector_unit_tests.log
e07_feature_selection/anova_scores.csv
e07_feature_selection/unscoreable_features.csv
e07_feature_selection/correlation_decisions.csv
e07_feature_selection/feature_selection_provenance.csv
e07_feature_selection/final_feature_sets.json
e07_feature_selection/final_feature_sets.csv
e07_feature_selection/feature_set_checksums.txt
e07_feature_selection/anova_selectivity_summary.csv
e07_feature_selection/TABLE_A.csv
e07_feature_selection/TABLE_B_final_feature_sets.csv
e07_feature_selection/ANOVA_SELECTIVITY_REPORT.md
e07_feature_selection/figures/f_distribution_<DATASET_ID>.png   x16
e07_feature_selection/figures/corr_heatmap_<DATASET_ID>.png     x16
```

## 6. Realized results

### Selection funnel, all 16 datasets

| dataset_id | TRAIN rows | candidates | unscoreable | passed ANOVA | % | removed by \|r\|>0.90 | selected | % retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `GK_RS1` | 108 | 21 | 0 | 17 | 80.95 | 0 | 17 | 80.95 |
| `GK_RS1_2` | 108 | 29 | 0 | 24 | 82.76 | 2 | 22 | 75.86 |
| `GK_RS1_3` | 108 | 30 | 0 | 25 | 83.33 | 2 | 23 | 76.67 |
| `GK_RS1_5` | 108 | 30 | 0 | 26 | 86.67 | 1 | 25 | 83.33 |
| `DEF_RS1` | 635 | 30 | 0 | 26 | 86.67 | 0 | 26 | 86.67 |
| `DEF_RS1_2` | 642 | 39 | 0 | 31 | 79.49 | 1 | 30 | 76.92 |
| `DEF_RS1_3` | 640 | 40 | 0 | 37 | 92.50 | 1 | 36 | 90.00 |
| `DEF_RS1_5` | 649 | 40 | 0 | 39 | 97.50 | 0 | 39 | 97.50 |
| `MID_RS1` | 545 | 32 | 0 | 23 | 71.88 | 0 | 23 | 71.88 |
| `MID_RS1_2` | 532 | 40 | 0 | 36 | 90.00 | 1 | 35 | 87.50 |
| `MID_RS1_3` | 528 | 41 | 0 | 39 | 95.12 | 1 | 38 | 92.68 |
| `MID_RS1_5` | 525 | 41 | 0 | 39 | 95.12 | 1 | 38 | 92.68 |
| `FWD_RS1` | 392 | 30 | 0 | 29 | 96.67 | 0 | 29 | 96.67 |
| `FWD_RS1_2` | 398 | 38 | 0 | 34 | 89.47 | 1 | 33 | 86.84 |
| `FWD_RS1_3` | 404 | 39 | 0 | 36 | 92.31 | 1 | 35 | 89.74 |
| `FWD_RS1_5` | 398 | 39 | 0 | 36 | 92.31 | 1 | 35 | 89.74 |

### F-score distribution

| dataset_id | F min | p25 | median | p75 | F max |
|---|---:|---:|---:|---:|---:|
| `GK_RS1` | 0.10493 | 0.474731 | 0.862992 | 2.55824 | 5.74616 |
| `GK_RS1_2` | 0.180897 | 0.59292 | 1.59635 | 4.67876 | 8.75538 |
| `GK_RS1_3` | 0.0249787 | 0.938798 | 2.06922 | 5.50898 | 17.7896 |
| `GK_RS1_5` | 0.00114578 | 0.768645 | 2.19086 | 4.90418 | 44.6996 |
| `DEF_RS1` | 0.0512745 | 0.638899 | 1.61846 | 4.66403 | 35.3031 |
| `DEF_RS1_2` | 0.0208767 | 0.9709 | 2.53591 | 5.23192 | 55.5632 |
| `DEF_RS1_3` | 0.153571 | 1.45176 | 2.43275 | 6.43167 | 77.0049 |
| `DEF_RS1_5` | 0.250178 | 1.9301 | 4.25766 | 10.4148 | 112.93 |
| `MID_RS1` | 0.0409776 | 0.355172 | 1.0878 | 2.76101 | 29.7056 |
| `MID_RS1_2` | 0.0865309 | 0.833214 | 1.94965 | 4.67088 | 56.807 |
| `MID_RS1_3` | 0.335552 | 1.17409 | 3.89377 | 8.4288 | 82.45 |
| `MID_RS1_5` | 0.270453 | 1.79936 | 4.0242 | 13.5407 | 128.178 |
| `FWD_RS1` | 0.0866476 | 1.35493 | 3.54183 | 4.82462 | 33.2541 |
| `FWD_RS1_2` | 0.0167117 | 0.986292 | 3.57711 | 8.10438 | 52.1188 |
| `FWD_RS1_3` | 0.0857645 | 1.23296 | 3.66834 | 8.67016 | 71.4848 |
| `FWD_RS1_5` | 0.00712519 | 2.76924 | 5.70532 | 15.9174 | 101.991 |

### Correlation removals

```
total removals across the 16 datasets : 13
  reason anova_higher_F         13

|r| of the removed pairs:  min=0.901190  max=0.979087
```

The ten highest-|r| removals, in the order the walk encountered them:

| dataset_id | step | feature A | feature B | \|r\| | retained | removed | reason |
|---|---:|---|---|---:|---|---|---|
| `GK_RS1_3` | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.9791 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | anova_higher_F |
| `FWD_RS1_3` | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.9735 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | anova_higher_F |
| `MID_RS1_3` | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.9733 | `mv_vs_prior_peak_horizon` | `mv_recent_change_horizon` | anova_higher_F |
| `DEF_RS1_3` | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.9720 | `mv_vs_prior_peak_horizon` | `mv_recent_change_horizon` | anova_higher_F |
| `GK_RS1_2` | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.9305 | `weakest_season_minutes_share_horizon` | `minutes_share_horizon` | anova_higher_F |
| `MID_RS1_5` | 1 | `xG per 90` | `Non-penalty goals per 90` | 0.9228 | `Non-penalty goals per 90` | `xG per 90` | anova_higher_F |
| `DEF_RS1_2` | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.9193 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | anova_higher_F |
| `GK_RS1_5` | 1 | `Conceded goals per 90` | `xG against per 90` | 0.9158 | `Conceded goals per 90` | `xG against per 90` | anova_higher_F |
| `FWD_RS1_2` | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.9151 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | anova_higher_F |
| `MID_RS1_2` | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.9094 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | anova_higher_F |

### Unscoreable features

```
total unscoreable exclusions : 0
  none - no constant column and no non-finite F in any TRAIN scope
```

### The 16 reported feature sets and their checksums

| dataset_id | n_selected | checksum (sha256) |
|---|---:|---|
| `GK_RS1` | 17 | `8e14d6158184723c96a69ec0a308116a08b363b8b4dc27fb75b106e4b34152b9` |
| `GK_RS1_2` | 22 | `a9b0124b5a8c392cc60551e858cb54b9e4e4052f01f9b23a4238258766eeef82` |
| `GK_RS1_3` | 23 | `05cfbaa1be6dda26859950aae88f52ba6e43b9e8bccbf9d75c26881c11337eb2` |
| `GK_RS1_5` | 25 | `e1f3aea23f3281eb9db5315f96e5d1089eae8e02d9078903c87ff33bdb77e978` |
| `DEF_RS1` | 26 | `e0aedb7fa62ec4cc3c493e178c5a064f33f7fca0ced7c0efee9763c692e249fe` |
| `DEF_RS1_2` | 30 | `12f39b6c0615b6b9d790d871bdcacf05d99fb4f92e2224a337df02dcbc604b6c` |
| `DEF_RS1_3` | 36 | `c481168b761a4f4dcc504a11b19ce884b9afb62c0b05a65bd37c2dc823ee7d8d` |
| `DEF_RS1_5` | 39 | `454dc0627a8982918067a620b7385ff36e8cbf36988508b83cf652742bc42682` |
| `MID_RS1` | 23 | `252a4386caf8c90099572d9c06d44cebc63c6ca47dcf410ec43531fa8bc783e1` |
| `MID_RS1_2` | 35 | `d7b35d3a1710f582a0b26570f9c2a216b783fa310ed280cacd320b0f1aa54d11` |
| `MID_RS1_3` | 38 | `4800ddfd87e6a0795cec38826a99371349506dfaeec4d6094d7076d5015af8cb` |
| `MID_RS1_5` | 38 | `7d2acf5841bd076182e5d0e83bd0c48e9b311a59ebe6263a7e150701d5dde9b8` |
| `FWD_RS1` | 29 | `b3519c4312923ae8637155ba0f639a2728e153391853a13b3c681b8f82c3f2b0` |
| `FWD_RS1_2` | 33 | `b2d4afef19171e40ae7fc95c1a49313a9443a49409b15906cbabcc87aa2b4a6d` |
| `FWD_RS1_3` | 35 | `0fdd14ea4896f66e83aeafd1ee8e388334c6dd96745c5074a9e361623d670c64` |
| `FWD_RS1_5` | 35 | `b2e51113d8c6f2ed7f284d200f972ad0d7996b6d5c238067e7694f99e1abc0e1` |

### The selected features, per dataset

**`GK_RS1`** (17 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  minutes_per_appearance_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  Save rate, %
  Conceded goals per 90
  xG against per 90
  clean_sheet_rate
  Long passes per 90
  Accurate long passes, %
  Exits per 90
  Aerial duels won, %
```

**`GK_RS1_2`** (22 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_per_appearance_horizon
  weakest_season_minutes_share_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  Save rate, %
  Prevented goals per 90
  Conceded goals per 90
  clean_sheet_rate
  Long passes per 90
  Accurate long passes, %
  Exits per 90
  Aerial duels won, %
  trend_save_rate
  trend_clean_sheet_rate
  trend_avg_long_pass_length
  minutes_share_trend_horizon
  mv_recent_change_horizon
  tier_direction_horizon
```

**`GK_RS1_3`** (23 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  minutes_per_appearance_horizon
  weakest_season_minutes_share_horizon
  mv_log_last_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  Save rate, %
  Prevented goals per 90
  Conceded goals per 90
  clean_sheet_rate
  Long passes per 90
  Accurate long passes, %
  Exits per 90
  Aerial duels won, %
  trend_clean_sheet_rate
  trend_avg_long_pass_length
  trend_exits
  minutes_share_trend_horizon
  mv_recent_change_horizon
  tier_direction_horizon
```

**`GK_RS1_5`** (25 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  minutes_per_appearance_horizon
  weakest_season_minutes_share_horizon
  mv_log_last_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  Save rate, %
  Prevented goals per 90
  Conceded goals per 90
  clean_sheet_rate
  Passes per 90
  Long passes per 90
  Average long pass length, m
  Accurate long passes, %
  Exits per 90
  trend_save_rate
  trend_avg_long_pass_length
  trend_exits
  minutes_share_trend_horizon
  mv_recent_change_horizon
  mv_vs_prior_peak_horizon
  tier_direction_horizon
```

**`DEF_RS1`** (26 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  minutes_per_appearance_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  PAdj Interceptions
  PAdj Sliding tackles
  Defensive duels per 90
  Defensive duels won, %
  Shots blocked per 90
  Passes per 90
  Accurate passes, %
  Progressive passes per 90
  Accurate progressive passes, %
  Accurate long passes, %
  Progressive runs per 90
  Goals per 90
  xG per 90
  xA per 90
  Accurate crosses, %
  Touches in box per 90
  Yellow cards per 90
```

**`DEF_RS1_2`** (30 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  PAdj Interceptions
  PAdj Sliding tackles
  Defensive duels per 90
  Defensive duels won, %
  Aerial duels won, %
  Passes per 90
  Accurate passes, %
  Progressive passes per 90
  Accurate progressive passes, %
  Long passes per 90
  Accurate long passes, %
  Goals per 90
  xG per 90
  xA per 90
  Crosses per 90
  Yellow cards per 90
  trend_padj_interceptions
  trend_aerial_won_pct
  trend_progressive_passes
  trend_defensive_duels_won_pct
  mv_recent_change_horizon
  tier_direction_horizon
```

**`DEF_RS1_3`** (36 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  weakest_season_minutes_share_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  PAdj Interceptions
  PAdj Sliding tackles
  Defensive duels per 90
  Defensive duels won, %
  Aerial duels per 90
  Aerial duels won, %
  Passes per 90
  Accurate passes, %
  Progressive passes per 90
  Accurate progressive passes, %
  Long passes per 90
  Accurate long passes, %
  Progressive runs per 90
  Goals per 90
  xG per 90
  xA per 90
  Crosses per 90
  Accurate crosses, %
  Touches in box per 90
  Yellow cards per 90
  trend_padj_interceptions
  trend_progressive_passes
  trend_xa
  trend_defensive_duels_won_pct
  minutes_share_trend_horizon
  mv_vs_prior_peak_horizon
  tier_direction_horizon
```

**`DEF_RS1_5`** (39 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  minutes_per_appearance_horizon
  weakest_season_minutes_share_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  PAdj Interceptions
  PAdj Sliding tackles
  Defensive duels per 90
  Defensive duels won, %
  Shots blocked per 90
  Aerial duels per 90
  Aerial duels won, %
  Passes per 90
  Accurate passes, %
  Progressive passes per 90
  Accurate progressive passes, %
  Accurate long passes, %
  Progressive runs per 90
  Goals per 90
  xG per 90
  xA per 90
  Crosses per 90
  Accurate crosses, %
  Touches in box per 90
  Yellow cards per 90
  trend_padj_interceptions
  trend_aerial_won_pct
  trend_progressive_passes
  trend_xa
  trend_defensive_duels_won_pct
  minutes_share_trend_horizon
  mv_recent_change_horizon
  mv_vs_prior_peak_horizon
  tier_direction_horizon
```

**`MID_RS1`** (23 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_per_appearance_horizon
  mv_log_last_horizon
  prior_max_paid_transfer_fee_log_horizon
  tier1_minutes_share_horizon
  Passes per 90
  Accurate passes, %
  Long passes per 90
  Accurate long passes, %
  Passes to penalty area per 90
  xA per 90
  Assists per 90
  Smart passes per 90
  Dribbles per 90
  Progressive runs per 90
  xG per 90
  Non-penalty goals per 90
  Shots per 90
  PAdj Sliding tackles
  Aerial duels per 90
  Aerial duels won, %
  Yellow cards per 90
```

**`MID_RS1_2`** (35 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  Passes per 90
  Accurate passes, %
  Progressive passes per 90
  Long passes per 90
  Accurate long passes, %
  Passes to penalty area per 90
  xA per 90
  Assists per 90
  Smart passes per 90
  Dribbles per 90
  Successful dribbles, %
  Progressive runs per 90
  xG per 90
  Non-penalty goals per 90
  Shots per 90
  Defensive duels per 90
  Defensive duels won, %
  PAdj Interceptions
  PAdj Sliding tackles
  Aerial duels per 90
  Aerial duels won, %
  Yellow cards per 90
  trend_progressive_passes
  trend_xa
  trend_xg
  minutes_share_trend_horizon
  mv_recent_change_horizon
```

**`MID_RS1_3`** (38 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  minutes_per_appearance_horizon
  weakest_season_minutes_share_horizon
  mv_log_last_horizon
  prior_max_paid_transfer_fee_log_horizon
  tier1_minutes_share_horizon
  Passes per 90
  Accurate passes, %
  Progressive passes per 90
  Long passes per 90
  Accurate long passes, %
  Passes to penalty area per 90
  Crosses per 90
  xA per 90
  Assists per 90
  Smart passes per 90
  Dribbles per 90
  Successful dribbles, %
  Progressive runs per 90
  xG per 90
  Non-penalty goals per 90
  Shots per 90
  Defensive duels per 90
  Defensive duels won, %
  PAdj Interceptions
  PAdj Sliding tackles
  Aerial duels per 90
  Aerial duels won, %
  Yellow cards per 90
  trend_progressive_passes
  trend_xa
  trend_xg
  trend_padj_interceptions
  minutes_share_trend_horizon
  mv_vs_prior_peak_horizon
  tier_direction_horizon
```

**`MID_RS1_5`** (38 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  minutes_per_appearance_horizon
  weakest_season_minutes_share_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  Passes per 90
  Accurate passes, %
  Progressive passes per 90
  Long passes per 90
  Accurate long passes, %
  Passes to penalty area per 90
  Crosses per 90
  xA per 90
  Assists per 90
  Smart passes per 90
  Dribbles per 90
  Successful dribbles, %
  Progressive runs per 90
  Non-penalty goals per 90
  Shots per 90
  Defensive duels per 90
  PAdj Interceptions
  PAdj Sliding tackles
  Aerial duels per 90
  Aerial duels won, %
  Yellow cards per 90
  trend_progressive_passes
  trend_xa
  trend_xg
  trend_padj_interceptions
  minutes_share_trend_horizon
  mv_recent_change_horizon
  mv_vs_prior_peak_horizon
```

**`FWD_RS1`** (29 selected)

```
  age_at_first_observed_rs
  height_cm
  minutes_share_horizon
  minutes_per_appearance_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  inj_days_out_horizon
  tier1_minutes_share_horizon
  Non-penalty goals per 90
  xG per 90
  Shots per 90
  Shots on target, %
  Touches in box per 90
  Offensive duels per 90
  xA per 90
  Assists per 90
  Passes to penalty area per 90
  Crosses per 90
  Dribbles per 90
  Progressive runs per 90
  Aerial duels per 90
  Aerial duels won, %
  Passes per 90
  Accurate passes, %
  Defensive duels per 90
  Defensive duels won, %
  PAdj Interceptions
  Fouls suffered per 90
```

**`FWD_RS1_2`** (33 selected)

```
  age_at_first_observed_rs
  minutes_share_horizon
  minutes_per_appearance_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  tier1_minutes_share_horizon
  Non-penalty goals per 90
  xG per 90
  Shots per 90
  Shots on target, %
  Touches in box per 90
  Offensive duels per 90
  xA per 90
  Assists per 90
  Passes to penalty area per 90
  Crosses per 90
  Dribbles per 90
  Successful dribbles, %
  Progressive runs per 90
  Aerial duels per 90
  Aerial duels won, %
  Passes per 90
  Accurate passes, %
  Defensive duels per 90
  PAdj Interceptions
  Fouls suffered per 90
  trend_touches_in_box
  trend_xa
  trend_dribbles
  minutes_share_trend_horizon
  mv_recent_change_horizon
  tier_direction_horizon
```

**`FWD_RS1_3`** (35 selected)

```
  age_at_first_observed_rs
  minutes_share_horizon
  minutes_per_appearance_horizon
  weakest_season_minutes_share_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  tier1_minutes_share_horizon
  Non-penalty goals per 90
  xG per 90
  Shots per 90
  Shots on target, %
  Touches in box per 90
  Offensive duels per 90
  xA per 90
  Assists per 90
  Passes to penalty area per 90
  Crosses per 90
  Dribbles per 90
  Successful dribbles, %
  Progressive runs per 90
  Aerial duels per 90
  Aerial duels won, %
  Passes per 90
  Accurate passes, %
  Defensive duels per 90
  Defensive duels won, %
  PAdj Interceptions
  Fouls suffered per 90
  trend_xg
  trend_touches_in_box
  trend_xa
  trend_dribbles
  mv_recent_change_horizon
  tier_direction_horizon
```

**`FWD_RS1_5`** (35 selected)

```
  age_at_first_observed_rs
  minutes_share_horizon
  minutes_per_appearance_horizon
  weakest_season_minutes_share_horizon
  mv_log_last_horizon
  prior_paid_transfers_horizon
  prior_max_paid_transfer_fee_log_horizon
  tier1_minutes_share_horizon
  Non-penalty goals per 90
  Shots per 90
  Shots on target, %
  Touches in box per 90
  Offensive duels per 90
  xA per 90
  Assists per 90
  Passes to penalty area per 90
  Crosses per 90
  Dribbles per 90
  Successful dribbles, %
  Progressive runs per 90
  Aerial duels per 90
  Passes per 90
  Accurate passes, %
  Defensive duels per 90
  Defensive duels won, %
  PAdj Interceptions
  Fouls suffered per 90
  trend_xg
  trend_touches_in_box
  trend_xa
  trend_dribbles
  minutes_share_trend_horizon
  mv_recent_change_horizon
  mv_vs_prior_peak_horizon
  tier_direction_horizon
```

## 7. PASS / STOP checks

120 assertions, listed individually.

```
PASS - selector unit test: a perfectly collinear pair is pruned         ok
PASS - selector unit test: no surviving pair exceeds |r| = 0.90         ok
PASS - selector unit test: a constant column is excluded as unscoreable_constant ok
PASS - selector unit test: an all-missing column keeps the matrix width and is excluded ok
PASS - selector unit test: the median is computed only from the rows passed to fit ok
PASS - selector unit test: imputation precedes f_classif (imputed matrix is finite) ok
PASS - selector unit test: selected_ is in original column order        ok
PASS - selector unit test: p-values are stored but never used to select ok
PASS - GK_RS1: the selected set is non-empty                            17 selected
PASS - GK_RS1: every selected member is a candidate of that POOL        offenders: []
PASS - GK_RS1: no audit column and no final_class in the set            overlap: none
PASS - GK_RS1: provenance reconciles (cand = unsc + anova + corr + kept) 21 = 0 + 4 + 0 + 17
PASS - GK_RS1: checksum recorded                                        8e14d6158184723c...
PASS - GK_RS1: NO TEST identifier entered the fit                       fit rows = 108 TRAIN only; test overlap = 0
PASS - GK_RS1: no surviving pair exceeds |r| = 0.90                     guaranteed by the selector loop termination condition
PASS - GK_RS1_2: the selected set is non-empty                          22 selected
PASS - GK_RS1_2: every selected member is a candidate of that POOL      offenders: []
PASS - GK_RS1_2: no audit column and no final_class in the set          overlap: none
PASS - GK_RS1_2: provenance reconciles (cand = unsc + anova + corr + kept) 29 = 0 + 5 + 2 + 22
PASS - GK_RS1_2: checksum recorded                                      a9b0124b5a8c392c...
PASS - GK_RS1_2: NO TEST identifier entered the fit                     fit rows = 108 TRAIN only; test overlap = 0
PASS - GK_RS1_2: no surviving pair exceeds |r| = 0.90                   guaranteed by the selector loop termination condition
PASS - GK_RS1_3: the selected set is non-empty                          23 selected
PASS - GK_RS1_3: every selected member is a candidate of that POOL      offenders: []
PASS - GK_RS1_3: no audit column and no final_class in the set          overlap: none
PASS - GK_RS1_3: provenance reconciles (cand = unsc + anova + corr + kept) 30 = 0 + 5 + 2 + 23
PASS - GK_RS1_3: checksum recorded                                      05cfbaa1be6dda26...
PASS - GK_RS1_3: NO TEST identifier entered the fit                     fit rows = 108 TRAIN only; test overlap = 0
PASS - GK_RS1_3: no surviving pair exceeds |r| = 0.90                   guaranteed by the selector loop termination condition
PASS - GK_RS1_5: the selected set is non-empty                          25 selected
PASS - GK_RS1_5: every selected member is a candidate of that POOL      offenders: []
PASS - GK_RS1_5: no audit column and no final_class in the set          overlap: none
PASS - GK_RS1_5: provenance reconciles (cand = unsc + anova + corr + kept) 30 = 0 + 4 + 1 + 25
PASS - GK_RS1_5: checksum recorded                                      e1f3aea23f3281eb...
PASS - GK_RS1_5: NO TEST identifier entered the fit                     fit rows = 108 TRAIN only; test overlap = 0
PASS - GK_RS1_5: no surviving pair exceeds |r| = 0.90                   guaranteed by the selector loop termination condition
PASS - DEF_RS1: the selected set is non-empty                           26 selected
PASS - DEF_RS1: every selected member is a candidate of that POOL       offenders: []
PASS - DEF_RS1: no audit column and no final_class in the set           overlap: none
PASS - DEF_RS1: provenance reconciles (cand = unsc + anova + corr + kept) 30 = 0 + 4 + 0 + 26
PASS - DEF_RS1: checksum recorded                                       e0aedb7fa62ec4cc...
PASS - DEF_RS1: NO TEST identifier entered the fit                      fit rows = 635 TRAIN only; test overlap = 0
PASS - DEF_RS1: no surviving pair exceeds |r| = 0.90                    guaranteed by the selector loop termination condition
PASS - DEF_RS1_2: the selected set is non-empty                         30 selected
PASS - DEF_RS1_2: every selected member is a candidate of that POOL     offenders: []
PASS - DEF_RS1_2: no audit column and no final_class in the set         overlap: none
PASS - DEF_RS1_2: provenance reconciles (cand = unsc + anova + corr + kept) 39 = 0 + 8 + 1 + 30
PASS - DEF_RS1_2: checksum recorded                                     12f39b6c0615b6b9...
PASS - DEF_RS1_2: NO TEST identifier entered the fit                    fit rows = 642 TRAIN only; test overlap = 0
PASS - DEF_RS1_2: no surviving pair exceeds |r| = 0.90                  guaranteed by the selector loop termination condition
PASS - DEF_RS1_3: the selected set is non-empty                         36 selected
PASS - DEF_RS1_3: every selected member is a candidate of that POOL     offenders: []
PASS - DEF_RS1_3: no audit column and no final_class in the set         overlap: none
PASS - DEF_RS1_3: provenance reconciles (cand = unsc + anova + corr + kept) 40 = 0 + 3 + 1 + 36
PASS - DEF_RS1_3: checksum recorded                                     c481168b761a4f4d...
PASS - DEF_RS1_3: NO TEST identifier entered the fit                    fit rows = 640 TRAIN only; test overlap = 0
PASS - DEF_RS1_3: no surviving pair exceeds |r| = 0.90                  guaranteed by the selector loop termination condition
PASS - DEF_RS1_5: the selected set is non-empty                         39 selected
PASS - DEF_RS1_5: every selected member is a candidate of that POOL     offenders: []
PASS - DEF_RS1_5: no audit column and no final_class in the set         overlap: none
PASS - DEF_RS1_5: provenance reconciles (cand = unsc + anova + corr + kept) 40 = 0 + 1 + 0 + 39
PASS - DEF_RS1_5: checksum recorded                                     454dc0627a898291...
PASS - DEF_RS1_5: NO TEST identifier entered the fit                    fit rows = 649 TRAIN only; test overlap = 0
PASS - DEF_RS1_5: no surviving pair exceeds |r| = 0.90                  guaranteed by the selector loop termination condition
PASS - MID_RS1: the selected set is non-empty                           23 selected
PASS - MID_RS1: every selected member is a candidate of that POOL       offenders: []
PASS - MID_RS1: no audit column and no final_class in the set           overlap: none
PASS - MID_RS1: provenance reconciles (cand = unsc + anova + corr + kept) 32 = 0 + 9 + 0 + 23
PASS - MID_RS1: checksum recorded                                       252a4386caf8c900...
PASS - MID_RS1: NO TEST identifier entered the fit                      fit rows = 545 TRAIN only; test overlap = 0
PASS - MID_RS1: no surviving pair exceeds |r| = 0.90                    guaranteed by the selector loop termination condition
PASS - MID_RS1_2: the selected set is non-empty                         35 selected
PASS - MID_RS1_2: every selected member is a candidate of that POOL     offenders: []
PASS - MID_RS1_2: no audit column and no final_class in the set         overlap: none
PASS - MID_RS1_2: provenance reconciles (cand = unsc + anova + corr + kept) 40 = 0 + 4 + 1 + 35
PASS - MID_RS1_2: checksum recorded                                     d7b35d3a1710f582...
PASS - MID_RS1_2: NO TEST identifier entered the fit                    fit rows = 532 TRAIN only; test overlap = 0
PASS - MID_RS1_2: no surviving pair exceeds |r| = 0.90                  guaranteed by the selector loop termination condition
PASS - MID_RS1_3: the selected set is non-empty                         38 selected
PASS - MID_RS1_3: every selected member is a candidate of that POOL     offenders: []
PASS - MID_RS1_3: no audit column and no final_class in the set         overlap: none
PASS - MID_RS1_3: provenance reconciles (cand = unsc + anova + corr + kept) 41 = 0 + 2 + 1 + 38
PASS - MID_RS1_3: checksum recorded                                     4800ddfd87e6a079...
PASS - MID_RS1_3: NO TEST identifier entered the fit                    fit rows = 528 TRAIN only; test overlap = 0
PASS - MID_RS1_3: no surviving pair exceeds |r| = 0.90                  guaranteed by the selector loop termination condition
PASS - MID_RS1_5: the selected set is non-empty                         38 selected
PASS - MID_RS1_5: every selected member is a candidate of that POOL     offenders: []
PASS - MID_RS1_5: no audit column and no final_class in the set         overlap: none
PASS - MID_RS1_5: provenance reconciles (cand = unsc + anova + corr + kept) 41 = 0 + 2 + 1 + 38
PASS - MID_RS1_5: checksum recorded                                     7d2acf5841bd0761...
PASS - MID_RS1_5: NO TEST identifier entered the fit                    fit rows = 525 TRAIN only; test overlap = 0
PASS - MID_RS1_5: no surviving pair exceeds |r| = 0.90                  guaranteed by the selector loop termination condition
PASS - FWD_RS1: the selected set is non-empty                           29 selected
PASS - FWD_RS1: every selected member is a candidate of that POOL       offenders: []
PASS - FWD_RS1: no audit column and no final_class in the set           overlap: none
PASS - FWD_RS1: provenance reconciles (cand = unsc + anova + corr + kept) 30 = 0 + 1 + 0 + 29
PASS - FWD_RS1: checksum recorded                                       b3519c4312923ae8...
PASS - FWD_RS1: NO TEST identifier entered the fit                      fit rows = 392 TRAIN only; test overlap = 0
PASS - FWD_RS1: no surviving pair exceeds |r| = 0.90                    guaranteed by the selector loop termination condition
PASS - FWD_RS1_2: the selected set is non-empty                         33 selected
PASS - FWD_RS1_2: every selected member is a candidate of that POOL     offenders: []
PASS - FWD_RS1_2: no audit column and no final_class in the set         overlap: none
PASS - FWD_RS1_2: provenance reconciles (cand = unsc + anova + corr + kept) 38 = 0 + 4 + 1 + 33
PASS - FWD_RS1_2: checksum recorded                                     b2d4afef19171e40...
PASS - FWD_RS1_2: NO TEST identifier entered the fit                    fit rows = 398 TRAIN only; test overlap = 0
PASS - FWD_RS1_2: no surviving pair exceeds |r| = 0.90                  guaranteed by the selector loop termination condition
PASS - FWD_RS1_3: the selected set is non-empty                         35 selected
PASS - FWD_RS1_3: every selected member is a candidate of that POOL     offenders: []
PASS - FWD_RS1_3: no audit column and no final_class in the set         overlap: none
PASS - FWD_RS1_3: provenance reconciles (cand = unsc + anova + corr + kept) 39 = 0 + 3 + 1 + 35
PASS - FWD_RS1_3: checksum recorded                                     0fdd14ea4896f66e...
PASS - FWD_RS1_3: NO TEST identifier entered the fit                    fit rows = 404 TRAIN only; test overlap = 0
PASS - FWD_RS1_3: no surviving pair exceeds |r| = 0.90                  guaranteed by the selector loop termination condition
PASS - FWD_RS1_5: the selected set is non-empty                         35 selected
PASS - FWD_RS1_5: every selected member is a candidate of that POOL     offenders: []
PASS - FWD_RS1_5: no audit column and no final_class in the set         overlap: none
PASS - FWD_RS1_5: provenance reconciles (cand = unsc + anova + corr + kept) 39 = 0 + 3 + 1 + 35
PASS - FWD_RS1_5: checksum recorded                                     b2e51113d8c6f2ed...
PASS - FWD_RS1_5: NO TEST identifier entered the fit                    fit rows = 398 TRAIN only; test overlap = 0
PASS - FWD_RS1_5: no surviving pair exceeds |r| = 0.90                  guaranteed by the selector loop termination condition
```

## 8. Warnings / anomalies

- **ANOVA retention is high, as PLAN 9.1 predicted.** Across the 16 datasets 71.9%-97.5% of candidates passed `F > 0.4`. This is the anticipated behaviour of the published threshold, not a defect, and **not** a reason to change it. It is recorded as a finding.
- **Final retention after correlation pruning: 71.9%-97.5%.** Correlation pruning is doing the real reduction, exactly as the plan anticipated from the NBA study's own 59-to-final-set funnel.
- The concept-preference table is **empty at freeze**, so no removal used the CONCEPT branch. All removals resolved on ANOVA F, with the lexicographic rule as the documented fallback.
- Selected sets will differ from the NORMALIZED run. That is expected (PLAN 7.4) and is one of the H3 comparison levels.

## 9. Deviations

```
NONE
```

## 10. Stage verdict

```
PASS
```

---

## Checkpoint summary

```
E00: PASS
E01: PASS
E02: PASS
E03: PASS - PARTNER CROSS-CHECK PENDING
E04: PASS
E05: PASS - PARTNER CROSS-CHECK PENDING
E06: PASS
E07: PASS

Highest completed stage: E07

Methodological deviations:
  1 - and it is a deviation from the EXECUTION document, not from the plan.
      EXEC E14 "final_pipe[:-1].transform(X_cand)" is invalid for the four
      SMOTE arms; implemented per PLAN 17.1 instead, which the execution
      document itself designates as governing. Affects E14, not E00-E07.
      No threshold, seed, split, feature, class, horizon, model rule or
      population was altered anywhere.

Integrity failures:
  0

Pending partner hash comparisons:
  E03 - 16 per-dataset fingerprints + FP_PACKAGE   (17 values)
  E05 - H_SPLIT, H_OUTER, H_INNERCV, H_INNERFINAL, H_PLAN  (5 values)
  RAW HASH GENERATED / PARTNER COMPARISON = PENDING

Unexpected but valid findings:
  - K reduced for: GK_RS1 (K=8), GK_RS1_2 (K=8), GK_RS1_3 (K=8), GK_RS1_5 (K=8). Anticipated
    by PLAN 8.2 and confirmed from the realized assignment, never assumed.
  - SMOTE k_neighbors reduced for: GK_RS1 (k=4), GK_RS1_2 (k=4), GK_RS1_3 (k=4), GK_RS1_5 (k=4).
  - ANOVA retention is high (71.9%-97.5%). PLAN 9.1 predicts this: under the
    null P(F > 0.4) = 0.67. A recorded finding, never a reason to change the
    threshold.
  - Correlation pruning removed only 13 features in total, so the candidate
    pools are less collinear than the NBA 59-feature pool was.
  - Zero constant and zero near-constant features in any of the 16 POOLs.
  - 288 of 2,101 players occupy more than one position cohort across the four
    horizons - the position-switching property of the frozen design.
  - 64 wyscout_id values are negative, and integer order differs from text
    order, so the E02 ordering rule genuinely changes the split.

TEST touched for modeling/evaluation:
NO

E08 started:
NO
```

### Evidence that TEST was never touched for modeling or evaluation

```
E04  created the split from wyscout_id / pos_horizon / final_class only.
     No feature value was read. Only structural measurements were taken:
     identifiers, cohorts, class counts, proportions.
E05  asserted per dataset that NO TEST player appears in OUTER_FOLDS,
     INNER_SPLITS_CV or INNER_SPLIT_FINAL. 16 of 16 assertions passed.
E06  fitted only on the synthetic fixture and on INNER_TRAIN rows of
     DEF_RS1 fold 0. The leakage mutation test perturbed held-out rows
     precisely to prove that no fitted statistic responds to them.
E07  fitted the selector on TRAIN rows ONLY, with a per-dataset assertion
     that the fit-row set and the TEST set are disjoint. 16 of 16 passed.

No model was evaluated on TEST. No prediction exists. No test metric exists.
```

## Readiness for E08

```
LOCALLY READY FOR E08
GLOBAL ALIGNMENT PENDING E03/E05 PARTNER HASH CONFIRMATION
```

Every local PASS condition of E00-E07 passed (1211 assertions, 0 failures). E06 machinery validation passed in full, including all six weight-routing tests on captured weights and the leakage mutation test. No methodology was altered. No test leakage occurred.

**E08 is not started**, and should not be until:

1. the partner returns his E03 and E05 hashes and all 22 values match; and
2. you decide what to do about the E10 float32 probability-sum tolerance, since that gate as written would stop the study after the expensive stage has already been paid for.

The E14 transform item needs no decision before E08 - it is already resolved in favour of the plan - but it should be amended into `EXECUTION_FROM_POOLS.md` before E14 is reached, so the document and the implementation agree.

---

## Addendum 1 - 2026-10-07

Appended after the checkpoint was accepted. **No E00-E07 research result is affected and no stage was re-run as a research stage.** The original body above is otherwise unaltered except for one factual correction, itemised below.

### A1.1 Factual correction to the E14 statement

The accepted body described the E14 literal-slice defect as affecting "the four SMOTE arms". That overstated it. The defect is a property of the pipeline **shape**: a slice is itself a Pipeline whose last step decides whether `transform` is exposed, so only the shapes ending in the sampler fail.

```
ILLEGAL  (slice ends in the sampler)
    RF|smote      impute -> select -> smote
    XGB|smote     impute -> select -> smote
LEGAL    (slice ends in a transformer)
    LOGREG|smote  impute -> select -> smote -> scale
    MLP|smote     impute -> select -> smote -> scale
    LOGREG|weight  RF|weight  XGB|weight  MLP|weight

measured during E06: AttributeError = [RF|smote, XGB|smote]
                     6 of 8 arms legal and bit-identical to the helper
```

The E06 section's own recorded test output always carried the correct two-arm list; only the prose summary was imprecise. The statement has been corrected in place, and `COMPLETE_RESEARCH_PLAN.md` and `EXECUTION_FROM_POOLS.md` carry the precise rule.

### A1.2 Capture-bound change to the shared machinery

`01_execution_checkpoint_E00_E07/scripts/pipelines.py` was modified after acceptance, to bound two diagnostic capture lists before the E08 long run (~300k fits would otherwise retain hundreds of megabytes).

```
sha256 BEFORE  96e6986f775c0ebc717a5f66a8cd2227a25d26de95613d72bc3ae2b3b4aa4937
sha256 AFTER   0f8e871cc23205fdda9455e1f36f4ddc598032de94bb66270728c28c496ce60f

the entire behavioural change, two lines:
    RecordingXGB.fit : + del XGB_WEIGHT_CAPTURE[:]    before the append
    _recording_fit   : + del KERAS_WEIGHT_CAPTURE[:]  before the append
```

**Why it cannot affect model output.** Both lists are write-only diagnostic sinks; no fit, transform, predict or selection path reads them. The captured array is a defensive copy of a value that has **already** been handed to the estimator, so truncating the history cannot change what the estimator received. The estimator gets exactly the same `X`, `y` and `sample_weight`; no imputer, selector, scaler, resampler or estimator parameter is touched. WR-1 and WR-2 read index `[-1]`, which a length-1 list still provides.

**Validation re-run after the change: E06 machinery validation, 37 gates, 0 failures, PASS.** No E00-E07 artefact depends on the capture lists.

### A1.3 Machinery provenance for the E08/E09 run

From this point the accepted checkpoint directory is **not written to** by later stages. The exact machinery the long run executes was copied to `02_raw_E08_E09/scripts/` and revalidated there (37/37 PASS):

```
02_raw_E08_E09/scripts/selector.py    sha256 d177f3291122739183628b99...
02_raw_E08_E09/scripts/pipelines.py   sha256 0f8e871cc23205fdda9455e1...
common.py is still imported read-only from the checkpoint and is unmodified
```

Full record: `02_raw_E08_E09/audit/MACHINERY_PROVENANCE.json` and `02_raw_E08_E09/audit/machinery_revalidation/`.

### A1.4 Determinism findings recorded before the long run

```
XGBoost  at a FIXED n_jobs      bit-reproducible across repeated fits (0.0)
         changing n_jobs        output changes materially (~8.05e-03)
         -> the frozen n_jobs=-1 is NOT altered, for any reason
Random Forest  repeated fits    differ by ~2.22e-16 (one ULP) even
                                sequentially, from threaded vote
                                aggregation. Negligible for every reported
                                metric; recorded, methodology unchanged.
```

---

## Addendum 2 - 2026-10-11  ·  CROSS-REPRESENTATION SYNCHRONIZATION CONFIRMED

Appended after the NORMALIZED researcher returned his independently executed E00-E07 checkpoint.
**No RAW E00-E07 research result was altered, re-run or re-derived. No frozen document was
modified.** The original body and Addendum 1 above are unchanged.

### A2.1 The result

```
E03     17 / 17 identical
E05      5 /  5 identical
        -------------------
TOTAL   22 / 22 identical            SYNCHRONIZATION = PASS

compared_utc   2026-10-11T13:13:53Z
full record    e03_fingerprints/fingerprint_exchange.md  (Addendum)
               e05_folds/hash_exchange.md                (Addendum)
```

### A2.2 What was received and how it was verified

```
package      sagi_pool/SAGI_NORMALIZED_E00_E07/
researcher   Sagi Horowitz - representation_id = NORMALIZED
executed     2026-10-11T12:44:42Z .. 2026-10-11T12:47:50Z
gates        744 total: 700 PASS - 0 STOP - 44 RECORDED (measurements, not gates)
             E00 7 - E01 188 - E02 146 - E03 5 - E04 22 - E05 117 - E06 45 - E07 170
stage verdicts  E00-E07 all PASS; RUN_LOG carries an explicit E07 STOP-POINT
E08 artefacts   NONE present - he stopped where instructed

the 22 values were NOT accepted on the strength of his hash files:
  E03  recomputed by us from his e02_modeling_data/modeling/ keys + y      17 / 17
  E05  recomputed by us from his e04/e05 assignment files (134,688 rows)    5 / 5
  E04  TEST set RE-DERIVED from the frozen rule on the auditing machine    IDENTICAL
  E05  folds / inner splits / final inner split / K / k RE-DERIVED          IDENTICAL

input provenance
  his 16 staged POOLs are byte-identical (SHA-256) to the 16 approved files
  in sagi_pool/ that we validated on 2026-10-09                            CONFIRMED
  his CHECKPOINT_MANIFEST.csv: 162 entries, 0 digest failures, 0 missing    CONFIRMED
```

### A2.3 Three environments, one set of assignments

```
                    Python     scikit-learn   numpy
RAW (this run)      3.11.9     1.8.0          2.4.2
NORMALIZED (Sagi)   3.10.11    1.7.2          2.2.6
audit re-derivation 3.11.9     1.8.0          2.4.2

No version was matched in advance, as PLAN 21.2 directs. The 22 hashes are what
proves the deterministic population, split, fold and plan contracts reproduced.
```

### A2.4 Research integrity on the partner side

```
population recomputed from his staged pool   N 2101 - 1653 / 374 / 74 at every horizon
cohort counts                                 all 16 cells match the frozen table
switchers                                     288
E02 partition, all 16                         n_X + n_keys + 1 == n_POOL; X and keys
                                              disjoint; final_class in neither; X in
                                              original POOL column order; encoding frozen
his X carries NORMALIZED values               CONFIRMED (differs from the RAW POOL)
TEST sealing                                  0 TEST ids in any E05 artefact;
                                              0 TEST id tokens in any E07 artefact;
                                              TEST set identical across all four horizons
E06                                           45 / 45 gates, 0 failures,
                                              MACHINERY_VALIDATION = PASS
                                              WR-1..WR-6 all PASS on captured weights;
                                              leakage mutation test bit-identical, 8/8 arms
E07                                           procedurally valid: 8/8 selector unit tests;
                                              provenance reconciles in all 16; every
                                              checksum = sha256 of the sorted name list;
                                              no audit column or final_class in any set
```

**E07 was deliberately NOT compared for equality.** 8 of his 16 selected sets differ from the RAW
sets and 8 coincide. Per PLAN 7.4 that is a *result* and one of the H3 comparison levels - never a
compatibility failure. It forms no part of the 22-hash contract.

### A2.5 Two findings the partner contributed

**(a) He independently reproduced the E14 slice defect**, at the precision of Addendum 1's
correction - not the overstated "four SMOTE arms" version:

```
his e06_machinery/transform_invariance.log
    slice_legal = False   RF|smote, XGB|smote           (slice ends in the sampler)
    slice_legal = True    the other six, and the skip-resampler transform agrees
                          bit-for-bit with pipe[:-1].transform on all six

-> independent confirmation, on a different scikit-learn, of A1.1. The property is
   the pipeline SHAPE, exactly as corrected.
```

**(b) He flagged a prose defect in this checkpoint's own E03 narrative.** The sentence *"the four
GK datasets do **not** share a digest"* appears in `report_sections/e03.md`, `CHECKPOINT_REPORT.md`,
`scripts/e03_fingerprints.py` and the partner handoff. It is false, and it was false about this
run's own output: all four RAW GK digests are
`d90fc808a45a1e83297d3a89490a724e43de9e7c7ccb8bed95987e51f90e15cc`. GK membership is constant across
the four horizons (135 players, same id set, no switchers), and the frozen E03 line carries no
`dataset_id`, so an identical digest is mathematically required. The underlying reasoning is sound
but applies to DEF, MID and FWD, not GK. **No hash, gate, PASS condition or methodological rule is
affected**; `FP_PACKAGE` still binds each `dataset_id` to its digest. He flagged it rather than
altering anything, which is the correct handling. Correction pending separate authorisation.

He also re-observed the Random Forest `predict_proba` one-ULP variation under the frozen `n_jobs=-1`
(2.2e-16 .. 4.4e-16, labels identical) - already recorded independently in **A1.4**. Both sides now
have it on record; it matters only to any bit-exact probability comparison at E08/E10.

### A2.6 Readiness for E08 - one precondition met, one still open

The original body listed two conditions for starting E08. Their status:

```
1. partner returns E03 and E05 and all 22 values match
   -> MET.  22 / 22 confirmed 2026-10-11T13:13:53Z

2. decide what to do about the E10 float32 probability-sum tolerance
   -> STILL OPEN.  This is OUR decision, not a partner issue.

      EXEC E10 requires "every probability row sums to 1 within 1e-9".
      Measured independently on BOTH sides:

                      RAW            NORMALIZED (Sagi)   dtype     within 1e-9
          LOGREG      2.220e-16      2.220e-16           float64   yes
          RF          1.332e-15      1.110e-15           float64   yes
          XGB         1.192e-07      1.192e-07           float32   NO
          MLP         1.192e-07      1.192e-07           float32   NO

      1.192e-07 is exactly 2^-23, float32 machine epsilon - a hard floor of the
      output dtype, now confirmed by two independent implementations on different
      library versions. As written the gate would STOP the study at E10, after
      E08 and E09 have already been paid for.
```

```
VERDICT

    SYNCHRONIZATION          PASS - 22 / 22
    PARTNER PACKAGE          COMPLETE AND VALID
    RESEARCH INTEGRITY       CONFIRMED on both sides
    H3 PAIRED-COMPARISON     PREREQUISITES SATISFIED

    E08 AUTHORIZATION        WITHHELD pending condition 2 only.
                             Nothing in the partner package blocks it.
```

The E14 slice item needs no decision before E08 - it is resolved in favour of the plan and now
independently confirmed - but `EXECUTION_FROM_POOLS.md` should be amended before E14 is reached.
