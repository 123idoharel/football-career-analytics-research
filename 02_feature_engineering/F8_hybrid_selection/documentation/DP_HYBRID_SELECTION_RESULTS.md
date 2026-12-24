# Destination performance, hybrid arm - selection results

Executed 2026-12-24 under the destination-performance methodology approved the same day. The approved procedure was applied to the eight verified hybrid candidate pools unchanged.

* **Relevance** - a candidate is retained when |Spearman rho| >= **0.100** *or* the bias-corrected correlation ratio >= **0.100**, for **at least one** of the unit's destination-performance targets (the approved `any` rule).
* **Redundancy** - Pearson |r| >= **0.90**, resolved by the established five-step retention rule.
* **Output** - one shared feature vector per position and history setting, across all of that unit's targets.

The approved implementation is reused, not reimplemented: `g00_stats.eta_corrected`, `g00_stats.feature_groups`, `_dp.num`, `_dp.spearman` and `gsel` are imported from the classical trees. The measurement loop mirrors `s01_measures.py` and the selection call reproduces `s04_select.select_pool` argument for argument. `s04_select.py` itself is **not imported**, because it executes its whole pipeline at import time and would overwrite the classical objective's own evidence and data.

Development rows only. Everything written is under `hybrid/out/dp/`.

---

## 1. Results per experimental unit

| unit | rows | players | targets | candidates | pool orig | pool gen | relevant | selected | sel orig | sel gen | categorical | columns | removed redundant | retention |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GK_s | 1150 | 1127 | 6 | 80 | 35 | 45 | 67 | 46 | 25 | 21 | 7 | 54 | 21 | 0.575 |
| DEF_s | 5807 | 5749 | 10 | 115 | 86 | 29 | 100 | 79 | 63 | 16 | 2 | 91 | 21 | 0.687 |
| MID_s | 4546 | 4503 | 10 | 103 | 86 | 17 | 96 | 86 | 72 | 14 | 5 | 102 | 10 | 0.835 |
| FWD_s | 4507 | 4453 | 10 | 118 | 83 | 35 | 105 | 90 | 68 | 22 | 2 | 96 | 15 | 0.763 |
| GK_m | 3461 | 2082 | 6 | 59 | 41 | 18 | 43 | 37 | 27 | 10 | 0 | 37 | 6 | 0.627 |
| DEF_m | 21763 | 12365 | 10 | 178 | 92 | 86 | 161 | 131 | 70 | 61 | 2 | 143 | 30 | 0.736 |
| MID_m | 17006 | 10467 | 10 | 166 | 92 | 74 | 152 | 130 | 76 | 54 | 2 | 144 | 22 | 0.783 |
| FWD_m | 15842 | 9345 | 10 | 148 | 89 | 59 | 137 | 127 | 77 | 50 | 3 | 175 | 10 | 0.858 |

**Totals: 967 candidates -> 861 relevant -> 726 selected (478 original, 248 MALMAS-generated) -> 842 model-ready columns.** Overall retention 75.1%.

## 2. Original versus MALMAS-generated retention

| unit | pool orig | sel orig | pool gen | sel gen | orig retention | gen retention |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GK_s | 35 | 25 | 45 | 21 | 0.714 | 0.467 |
| DEF_s | 86 | 63 | 29 | 16 | 0.733 | 0.552 |
| MID_s | 86 | 72 | 17 | 14 | 0.837 | 0.824 |
| FWD_s | 83 | 68 | 35 | 22 | 0.819 | 0.629 |
| GK_m | 41 | 27 | 18 | 10 | 0.659 | 0.556 |
| DEF_m | 92 | 70 | 86 | 61 | 0.761 | 0.709 |
| MID_m | 92 | 76 | 74 | 54 | 0.826 | 0.73 |
| FWD_m | 89 | 77 | 59 | 50 | 0.865 | 0.847 |

**Pooled: originals 79.1% (478 of 604), MALMAS-generated 68.3% (248 of 363).** Originals are retained more often than generated features.

## 3. Professional category retention

Categories come from the definition-based taxonomy built for the hybrid arm, applied to the destination-performance pools. A feature is *professional* if any of its evidence is professional football performance and *contextual* only if all of it is; the `unmatched` class is retained where a definition does not settle the question.

| nature | origin | candidates | selected | retention |
| --- | --- | ---: | ---: | ---: |
| contextual | gen | 52 | 26 | 0.5 |
| contextual | orig | 142 | 88 | 0.6197 |
| professional | gen | 310 | 221 | 0.7129 |
| professional | orig | 462 | 390 | 0.8442 |
| unmatched | gen | 1 | 1 | 1.0 |

| category | candidates | selected | retention |
| --- | ---: | ---: | ---: |
| Passing volume, accuracy and range | 181 | 136 | 0.751 |
| Finishing and shot volume | 90 | 74 | 0.822 |
| Chance creation | 89 | 81 | 0.91 |
| professional (composite) | 80 | 59 | 0.738 |
| Duels | 66 | 52 | 0.788 |
| Crossing | 62 | 55 | 0.887 |
| Progression | 52 | 42 | 0.808 |
| Defensive actions | 49 | 37 | 0.755 |
| competition and club context | 34 | 21 | 0.618 |
| contextual (composite) | 32 | 19 | 0.594 |
| Goalkeeping | 31 | 18 | 0.581 |
| playing time and availability | 27 | 6 | 0.222 |
| injury and availability | 27 | 5 | 0.185 |
| Dribbling | 24 | 17 | 0.708 |
| transfer history | 24 | 19 | 0.792 |
| Discipline and fouls | 22 | 21 | 0.955 |
| Aerial play | 16 | 12 | 0.75 |
| physical and anthropometric | 16 | 14 | 0.875 |
| market valuation | 16 | 15 | 0.938 |
| age and career stage | 12 | 9 | 0.75 |
| Provider composites | 10 | 7 | 0.7 |
| position and identity | 6 | 6 | 1.0 |
| unmatched | 1 | 1 | 1.0 |

Professional candidates retain at 79.1% and contextual at 58.8%.

**This reverses the pattern in the other three objectives**, where contextual features retained far more often than professional ones (62.0%% against 43.5%%). The reversal is professionally coherent rather than surprising: the destination-performance targets *are* professional metrics - passing accuracy, duels, interceptions, progressive passes - so on-ball performance features predict them directly, whereas career class and market value are driven more by age, valuation and competition context. The two lowest-retaining categories here are **playing time and availability (22.2%%)** and **injury and availability (18.5%%)**, which carry little information about how a player will perform once he arrives.

## 4. Representations applied

35 recodings. The approved dp pool held exactly two unordered categoricals, `foot` and `pos_primary`, so `s01.is_cat` hard-codes them. The hybrid pool holds 27 non-numeric candidates, almost all MALMAS band constructions, and the approved **categorical procedure** - pool levels held by fewer than ten players, screen by the correlation ratio alone, one-hot encode after selection - is applied to every one of them. That is the approved handling applied to the features that are categorical, not a new rule. Treating them as numeric instead would hand a string column to the numeric path and leave both measures undefined, silently dropping them - exactly the failure the classical author warns about.

| treatment | occurrences |
| --- | ---: |
| unordered categorical (approved dp procedure) | 27 |
| datetime -> elapsed days before transfer_cutoff | 8 |

**Consequence, stated plainly.** An unordered categorical has no Spearman correlation, so a band construction is screened on the correlation ratio alone. The approved rule accepts relevance on **either** measure, so eta alone can still establish it; but a band feature is screened on one measure where a numeric feature is screened on two.

The two datetime candidates are converted to elapsed days before each row's own exact `transfer_cutoff`, which this objective carries per row - no calendar convention is needed, unlike the classification objectives. Negative values, a transfer date after the cutoff, are set to missing.

## 5. Is the measurement itself unchanged?

Wherever the hybrid and classical dp pools share a feature in the same unit, the measured association against the same target must be the same number. Names are reconciled first: classical names are unsuffixed in the single setting and `_s1`-suffixed in multi.

| unit | shared_variables | shared_rows | abs_rho_compared | abs_rho_exact | eta_compared | eta_exact |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GK_s | 35 | 210 | 204 | 204 | 210 | 210 |
| DEF_s | 86 | 860 | 840 | 840 | 860 | 860 |
| MID_s | 86 | 860 | 840 | 840 | 860 | 860 |
| FWD_s | 83 | 830 | 810 | 810 | 830 | 830 |
| GK_m | 35 | 210 | 204 | 204 | 210 | 210 |
| DEF_m | 86 | 860 | 840 | 840 | 860 | 860 |
| MID_m | 86 | 860 | 840 | 840 | 860 | 860 |
| FWD_m | 83 | 830 | 810 | 810 | 830 | 830 |

Over **5,520 shared (variable, target) rows**: |Spearman rho| exact in 5,388 of 5,388 (maximum absolute difference 0.00e+00), bias-corrected eta exact in 5,520 of 5,520 (maximum 0.00e+00).

## 6. Threshold sensitivity

The approved aggregation rule (`any`) is held fixed - it is approved, and re-running the rule comparison would re-open a settled decision. The sensitivity reported is the threshold ladder the classical arm published, recomputed on the hybrid pools from the same measurements frame.

| threshold | candidates | relevant | selected | retention |
| --- | ---: | ---: | ---: | ---: |
| 0.050 | 967 | 959 | 803 | 0.83 |
| 0.070 | 967 | 933 | 782 | 0.809 |
| 0.085 | 967 | 906 | 761 | 0.787 |
| 0.100 (APPROVED) | 967 | 861 | 726 | 0.751 |

At the approved threshold the ladder reproduces the production selection exactly (726 variables in both), confirming the sensitivity pass and the production run agree.

| unit | selected @ 0.050 | selected @ 0.070 | selected @ 0.085 | selected @ 0.100 |
| --- | ---: | ---: | ---: | ---: |
| DEF_m | 144 | 142 | 136 | 131 |
| DEF_s | 90 | 85 | 82 | 79 |
| FWD_m | 135 | 134 | 133 | 127 |
| FWD_s | 100 | 97 | 95 | 90 |
| GK_m | 50 | 43 | 41 | 37 |
| GK_s | 54 | 54 | 50 | 46 |
| MID_m | 140 | 140 | 137 | 130 |
| MID_s | 90 | 87 | 87 | 86 |

## 7. Comparison with the classical dp arm

Recorded for reference only. The pools are **not nested**, so this is a comparison of two designs rather than of one method against another on a common pool.

| unit | candidates classical | relevant classical | selected classical | encoded_columns classical | candidates hybrid | relevant hybrid | selected hybrid | encoded_columns hybrid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GK_s | 46 | 40 | 38 | 40 | 80 | 67 | 46 | 54 |
| DEF_s | 109 | 98 | 86 | 98 | 115 | 100 | 79 | 91 |
| MID_s | 112 | 106 | 91 | 102 | 103 | 96 | 86 | 102 |
| FWD_s | 107 | 95 | 87 | 93 | 118 | 105 | 90 | 96 |
| GK_m | 95 | 72 | 68 | 68 | 59 | 43 | 37 | 37 |
| DEF_m | 180 | 153 | 140 | 152 | 178 | 161 | 131 | 143 |
| MID_m | 183 | 165 | 149 | 163 | 166 | 152 | 130 | 144 |
| FWD_m | 166 | 141 | 132 | 141 | 148 | 137 | 127 | 175 |

Classical: 998 candidates -> 791 selected (79.3%). Hybrid: 967 candidates -> 726 selected (75.1%).

## 8. The eight final vectors and their datasets

Per unit, under `hybrid/out/dp/selection/<unit>/`:

| file | content |
| --- | --- |
| `selected.parquet` | the final shared feature vector, materialised - identity columns plus the model-ready encoded features |
| `targets.parquet` | all of the unit's targets, aligned row for row |
| `selected_features.csv` | each selected variable with origin and kind |
| `selected_features.txt` | the vector as a plain ordered list |
| `measures.csv` | every (variable, target) measurement |
| `relevance.csv` | the best value of each measure per variable and what passed |
| `redundancy.csv` | every redundancy removal and the step that resolved it |
| `decisions.csv` | the per-candidate outcome record |
| `pooling.json` | categorical level pooling |
| `recoding.csv` | the representation applied |

Pooled: `DP_SELECTION_SUMMARY.csv`, `DP_SELECTED_FEATURES.csv`, `DP_RELEVANCE.csv`, `DP_REDUNDANCY.csv`, `DP_MEASURES.csv`, `DP_RECODING_LOG.csv`, `DP_THRESHOLD_SENSITIVITY.csv`, `DP_CATEGORY_DETAIL.csv`, `DP_MEASURE_REPRODUCTION.csv`.

Redundancy decisions resolved at each step of the five-step rule: step 1: 2, step 2: 60, step 3: 29, step 4: 41, step 5: 3.

## 9. Limitations

1. **Test feature values are not materialised** - 18,820 Test rows carry no generated value. Selection used Development only, which is correct, but the arm is not usable downstream until Test is materialised from the frozen definitions with development-fitted transformations.
2. **The pools are not nested** with the classical dp pool, so section 7 compares two designs, not two methods on common ground.
3. **Band constructions are screened on one measure, not two** - see section 4.
4. **`club_tier_d` carries the Club Tier retrospective limitation in its sharpest form**: the tier window contains the predicted season. It is present in the pools and is not repaired.
5. **No permutation null.** The dp methodology, like the market-value methodology it extends, does not specify one, and none was invented.
6. **No downstream model has been trained**, so nothing here speaks to predictive performance. Retention is not accuracy.
