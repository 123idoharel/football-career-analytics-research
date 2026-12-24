# Hybrid arm — categorical and datetime features: individual review

**For approval (brief item 3).** Every non-numeric candidate in the 24 hybrid pools,
reviewed individually. 23 distinct features: 5 original and 18 MALMAS-generated.
Machine-readable: `hybrid/pools/CATDATE_TREATMENT.csv`.

Recommended: **15 ordinal**, **5 unordered categorical**, **1 binary**, **2 datetime → elapsed days**.

Three of these carry a development-fitted population statistic and are cross-referenced
to `DEV_TEST_AND_VALIDATION.md` §1.2: `career_phase_by_competitive_context`,
`low_vertical_accuracy_tail_flag`, and (in the numeric set) five cB/MID/multi features.

---


## A. Unordered categorical — one criterion (ω² / η), pooled below 10 distinct players, one-hot

### `career_phase_by_competitive_context`

* **Units:** cB/FWD_s
* **Observed levels / values:** peak|1.0_4, pre_peak|1.0_3, ... (24)
* **Population-dependent:** YES
* **Encoding:** pool levels <10 distinct players -> one-hot
* **Tests applied:** cls: group omega^2 >= 0.010
* **Justification:** A composite interaction cell (career phase x competitive context). The two factors are each ordered but their product is not totally ordered, so an ordinal code would impose an arbitrary ranking. Smallest level holds 3 distinct players, so pooling is essential. ALSO population-dependent (groupby/transform) - see the Dev/Test note.

### `competition_context_cell`

* **Units:** cB/FWD_s
* **Observed levels / values:** 1_4, 1_3, 1_2, 2_4, 2_2, 2_3, 1_1, 2_1 (8)
* **Population-dependent:** no
* **Encoding:** pool levels <10 distinct players -> one-hot
* **Tests applied:** cls: group omega^2 >= 0.010
* **Justification:** Two-dimensional cell: league tier x club standing within league. Neither dimension dominates the other, so there is no defensible single ordering (is 1_1 above or below 2_4?). Unordered is the honest reading.

### `foot`

* **Units:** all 24
* **Observed levels / values:** right / left / both / unknown (4)
* **Population-dependent:** no
* **Encoding:** pool levels <10 distinct players -> one-hot
* **Tests applied:** cls: group omega^2 >= 0.010 | mv: eta >= 0.050
* **Justification:** Approved precedent - already declared unordered in both frozen configs. No order exists. "unknown" is a genuine observed level, not missingness, and is pooled if support is short (worst-unit support is 2 players).

### `pos_primary`

* **Units:** 9 (single)
* **Observed levels / values:** CF/LB/RB/RCB/LCB/RW/AMF/LW... (up to 26)
* **Population-dependent:** no
* **Encoding:** pool levels <10 distinct players -> one-hot
* **Tests applied:** cls: group omega^2 >= 0.010 | mv: eta >= 0.050
* **Justification:** Approved precedent. Positions have no total order. Worst-unit level support is 1 player, so pooling at 10 distinct players will fire and is required.

### `pos_primary_s1`

* **Units:** 9 (multi)
* **Observed levels / values:** same vocabulary as pos_primary (up to 26)
* **Population-dependent:** no
* **Encoding:** pool levels <10 distinct players -> one-hot
* **Tests applied:** cls: group omega^2 >= 0.010 | mv: eta >= 0.050
* **Justification:** The SAME variable as pos_primary, measured in the cutoff season; the suffix is the multi-unit naming convention. Must be added to the unordered list under its _s1 name or it would be mis-screened as numeric.


## B. Ordinal — integer code, then the full numeric screen (2-of-3 for classification)

### `aerial_dominance_band`

* **Units:** cA/MID_s
* **Observed levels / values:** <30 / 30-45 / 45-55 / >=55 (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Bands of a percentage, monotone in aerial win rate. The underlying quantity is continuous and ordered; the band is a coarsening of it.

### `age_band_at_cutoff`

* **Units:** cA/DEF_m
* **Observed levels / values:** <=21 / 22-24 / 25-28 / >=29 (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3 in stated age order
* **Tests applied:** cls: eta^2 >= 0.0085, |rho| >= 0.085, max|delta| >= 0.12495, 2-of-3
* **Justification:** Age bands are strictly ordered by construction and the cut points are hardcoded, not fitted. Treating them as unordered would discard the order and apply one criterion instead of three, which weakens the approved screen for no reason.

### `age_career_phase`

* **Units:** cB/FWD_s
* **Observed levels / values:** pre_peak / peak / post_peak (3)
* **Population-dependent:** no
* **Encoding:** 0,1,2
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Career phase is monotone in age. Ordered by construction; cut points hardcoded.

### `age_career_stage`

* **Units:** cB/GK_s
* **Observed levels / values:** development / ascending / prime / veteran (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Explicit age thresholds in the definition (<=21, 22-24, 25-29, >=30). Strictly ordered.

### `age_development_stage`

* **Units:** cA/DEF_s
* **Observed levels / values:** youth / early_prime / peak / late (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Career-arc stages, strictly ordered by age.

### `card_discipline_band`

* **Units:** cA/MID_s
* **Observed levels / values:** 0 / >0 and <0.15 / 0.15-0.30 / >=0.30 (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Monotone in cards per 90. The isolated 0 level is the natural bottom of the order, not a separate kind.

### `career_stage_band`

* **Units:** cA/MID_s
* **Observed levels / values:** <=20 / 21-23 / 24-26 / >=27 (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Age bands, strictly ordered, hardcoded cut points.

### `competition_tier_step_s1_vs_s2`

* **Units:** cA/GK_m
* **Observed levels / values:** down / same / up (3); down=9 rows (8 players), up=16
* **Population-dependent:** no
* **Encoding:** -1, 0, +1
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Tier movement is naturally signed and ordered. NOTE: the "down" level holds 8 distinct players, below the 10-player pooling floor - but pooling applies to unordered variables only, so under an ordinal code no pooling occurs. The Cliff-delta contrast support rule (min 10 distinct players per class) remains in force and may make some contrasts unscoreable; the approved 2-of-3 rule handles that natively.

### `final_ball_precision_band`

* **Units:** cA/MID_s
* **Observed levels / values:** <40% / 40-55% / 55-70% / >=70% (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Coarsening of a completion percentage; strictly ordered.

### `finishing_quality_band`

* **Units:** cA/MID_s
* **Observed levels / values:** <5% / 5-10% / 10-15% / >=15% (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Coarsening of goal conversion; strictly ordered.

### `height_band`

* **Units:** cB/DEF_s AND mv/GK_m
* **Observed levels / values:** cB/DEF_s: short / average / tall / very_tall (4). mv/GK_m: under_185 / 185_to_191 / over_191 (3) + unknown
* **Population-dependent:** no
* **Encoding:** cB/DEF_s: 0,1,2,3. mv/GK_m: 0,1,2 with "unknown" mapped to MISSING, not to a level
* **Tests applied:** cls: 2-of-3 | mv: |rho| OR eta >= 0.050
* **Justification:** TWO DIFFERENT FEATURES SHARING A NAME - generated independently in two units with different vocabularies and different cut points. They must never be pooled or compared across units. In mv/GK_m, "unknown" encodes a missing height and must be restored to NaN so the coverage and pairwise-complete logic sees it correctly; mapping it to an integer would fabricate a height.

### `height_stature_band`

* **Units:** cB/FWD_s
* **Observed levels / values:** short / average / tall (3)
* **Population-dependent:** no
* **Encoding:** 0,1,2
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Coarsening of height in cm; strictly ordered.

### `key_pass_creation_band`

* **Units:** cA/MID_s
* **Observed levels / values:** <0.15 / 0.15-0.30 / 0.30-0.50 / >=0.50 (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Coarsening of key passes per 90. The definition cites population quartiles as the MOTIVATION for the cut points, but the cut points themselves are hardcoded constants, so the feature is row-wise.

### `pass_completion_band`

* **Units:** cA/MID_s
* **Observed levels / values:** <75 / 75-85 / >=85 (3)
* **Population-dependent:** no
* **Encoding:** 0,1,2
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Coarsening of pass completion percentage; strictly ordered.

### `workload_role_band`

* **Units:** cA/MID_s
* **Observed levels / values:** <900 / 900-1799 / 1800-2699 / >=2700 (4)
* **Population-dependent:** no
* **Encoding:** 0,1,2,3
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** Minutes bands, strictly ordered, hardcoded cut points.


## C. Binary — numeric 0/1

### `low_vertical_accuracy_tail_flag`

* **Units:** cB/GK_s
* **Observed levels / values:** at_or_above / below_tier_p25 (2)
* **Population-dependent:** YES
* **Encoding:** 0 = at_or_above, 1 = below_tier_p25
* **Tests applied:** cls: 2-of-3 numeric criteria
* **Justification:** A binary indicator. Its correlation ratio and rank correlation are both well defined - the market-value arm already settled this precedent when deciles collapsed a binary feature and eta came back undefined (the g01b_regroup fix). ALSO population-dependent: the threshold is the bottom quartile of the player's own TIER, so it carries a development-fitted cutpoint - see the Dev/Test note.


## D. Datetime — elapsed days before the cutoff

### `tm_prior_last_paid_date_s1`

* **Units:** 12 units
* **Observed levels / values:** dates 1999-07-01 .. 2024-09-01; identical missingness to max_fee_date
* **Population-dependent:** no
* **Encoding:** days_since_last_paid = (cutoff_date - date).days; NaN stays NaN
* **Tests applied:** cls: 2-of-3 numeric criteria | mv: |rho| OR eta >= 0.050
* **Justification:** Same reasoning as tm_prior_max_fee_date_s1. The two share an identical non-null pattern (17,283 rows in both), so they are likely to be highly correlated; the approved |r| >= 0.90 redundancy step with its five-step retention rule will resolve the pair on its own, and must be allowed to.

### `tm_prior_max_fee_date_s1`

* **Units:** 12 units
* **Observed levels / values:** dates 1999-07-01 .. 2024-08-31; coverage 0.25-0.80 by unit
* **Population-dependent:** no
* **Encoding:** days_since_max_fee = (cutoff_date - date).days; NaN stays NaN
* **Tests applied:** cls: 2-of-3 numeric criteria | mv: |rho| OR eta >= 0.050
* **Justification:** A date is ordinal, and elapsed time is a strictly monotone transform of it, so no ordering information is lost. Elapsed time is also the quantity with football meaning ("how long since the player last commanded a fee"), whereas a raw timestamp mixes that with calendar era. Missingness is STRUCTURAL ("never had a paid transfer") and stays NaN; both procedures work on pairwise-complete rows, so the association is estimated on players who have had a paid transfer. That subpopulation restriction must be recorded as a limitation. It is NOT confounded with the has/hasn't question, because tm_prior_paid_transfer_count is fully observed and already in the pool.


---

## Summary table

| feature | origin | levels | treatment |
|---|---|---|---|
| `career_phase_by_competitive_context` | generated | peak\|1.0_4, pre_peak\|1.0_3, ... (24) | UNORDERED categorical |
| `competition_context_cell` | generated | 1_4, 1_3, 1_2, 2_4, 2_2, 2_3, 1_1, 2_1 (8) | UNORDERED categorical |
| `foot` | original | right / left / both / unknown (4) | UNORDERED categorical |
| `pos_primary` | original | CF/LB/RB/RCB/LCB/RW/AMF/LW... (up to 26) | UNORDERED categorical |
| `pos_primary_s1` | original | same vocabulary as pos_primary (up to 26) | UNORDERED categorical |
| `aerial_dominance_band` | generated | <30 / 30-45 / 45-55 / >=55 (4) | ORDINAL -> integer code |
| `age_band_at_cutoff` | generated | <=21 / 22-24 / 25-28 / >=29 (4) | ORDINAL -> integer code |
| `age_career_phase` | generated | pre_peak / peak / post_peak (3) | ORDINAL -> integer code |
| `age_career_stage` | generated | development / ascending / prime / veteran (4) | ORDINAL -> integer code |
| `age_development_stage` | generated | youth / early_prime / peak / late (4) | ORDINAL -> integer code |
| `card_discipline_band` | generated | 0 / >0 and <0.15 / 0.15-0.30 / >=0.30 (4) | ORDINAL -> integer code |
| `career_stage_band` | generated | <=20 / 21-23 / 24-26 / >=27 (4) | ORDINAL -> integer code |
| `competition_tier_step_s1_vs_s2` | generated | down / same / up (3); down=9 rows (8 players), up=16 | ORDINAL -> integer code |
| `final_ball_precision_band` | generated | <40% / 40-55% / 55-70% / >=70% (4) | ORDINAL -> integer code |
| `finishing_quality_band` | generated | <5% / 5-10% / 10-15% / >=15% (4) | ORDINAL -> integer code |
| `height_band` | generated | cB/DEF_s: under_185 / 185_to_191 / over_191 (3). mv/… | ORDINAL -> integer code, SEPARATELY PER UNIT |
| `height_stature_band` | generated | short / average / tall (3) | ORDINAL -> integer code |
| `key_pass_creation_band` | generated | <0.15 / 0.15-0.30 / 0.30-0.50 / >=0.50 (4) | ORDINAL -> integer code |
| `pass_completion_band` | generated | <75 / 75-85 / >=85 (3) | ORDINAL -> integer code |
| `workload_role_band` | generated | <900 / 900-1799 / 1800-2699 / >=2700 (4) | ORDINAL -> integer code |
| `low_vertical_accuracy_tail_flag` | generated | at_or_above / below_tier_p25 (2) | BINARY -> numeric 0/1 |
| `tm_prior_last_paid_date_s1` | original | dates 1999-07-01 .. 2024-09-01; identical missingnes… | DATETIME -> elapsed days before cutoff |
| `tm_prior_max_fee_date_s1` | original | dates 1999-07-01 .. 2024-08-31; coverage 0.25-0.80 b… | DATETIME -> elapsed days before cutoff |
