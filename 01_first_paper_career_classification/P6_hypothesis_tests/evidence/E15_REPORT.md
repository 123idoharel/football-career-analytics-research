# E15 — H2 - SHAP family evidence

**Status:** ACCEPTED AND FROZEN for downstream use · **Audit:** PASS (64 assertions, 0 failed) · **Outputs:** 21 files

Analysis-only stage: **no model is fitted, refitted, tuned, reselected or re-evaluated**, and TEST predictions are read from the frozen E10 artefacts.

## 1. Purpose

The evidence for H2 **as amended on 2026-10-11** (PLAN §15, §17.6, §26) — advanced professional indicators **and** development across the observed window, alongside traditional football statistics — evidenced as two components over three analytical levels: the frozen family level - eligibility-aware SHAP ranks and the five pre-specified family summaries - and, integrated into the same outputs, the individual-indicator level over every ADVANCED_PERFORMANCE and TRADITIONAL_OUTPUT member, and the complete 65-feature landscape over all seven frozen families. No ablation at any level, and the five families outside the H2 contrast are reported as broader SHAP findings, never as H2 evidence.

## 2. Exact inputs

- `e14_shap/shap_importance.csv` - per-cell importances for all 48 cells
- `01_execution_checkpoint_E00_E07/e07_feature_selection/final_feature_sets.json`
- `02_raw_E08_E09/e09_cv_results/feature_selection_stability.csv` - for summary 5
- the frozen feature-family map, PLAN 17.4, transcribed verbatim into `scripts/family_map.py`

## 3. Procedure actually executed

**(a) The family map was validated first, before any rank existed.** 65/65 candidates mapped, each to exactly one family; 0 candidates without a family; 0 map entries that are not candidates; and every per-position eligible count matches PLAN 17.4 exactly (GK 30, DEF 40, MID 41, FWD 39, with the declared family breakdowns).

**(b) Within-cell rank.** `importance = importance_sum` (the cross-class sum); rank 1 = largest; `percentile = 1 - (rank-1)/(n_cell-1)`, defined as 1.0 when `n_cell == 1`. Ties broken by the cross-class sum at full precision, then lexicographically by column name.

**(c) The eligibility rule.** A feature is ranked only where it was in that position pool **and** survived into that cell final set - 0 violations over 1,452 rank rows. Non-eligibility is never treated as low importance.

**(d) Both perspectives**, aggregating the **percentile** and never the raw rank: across horizons within a position per algorithm (447 rows, each with `n_eligible_cells`), and across algorithms within a dataset (484 rows, each with `n_eligible_algorithms`). No column-level quantity is aggregated across positions; cross-position statements go only through the family map.

**(e) All five frozen summaries**, every one per-member or a rate: Top-3/Top-5 family frequency with `rate_per_eligible_member`; percentile distribution (mean, median, IQR) per position and pooled; the ADVANCED vs TRADITIONAL contrast computed **only over cells where both families have at least one eligible member**, at cell, position, horizon, algorithm and overall levels; sign consistency across algorithms and horizons within each position; and family selection frequency with the E09 per-fold retention rate.

**(f) A second analytical level, at the individual indicator.** Added after the family level was complete and **without altering it**: the family-level outputs are byte-for-byte unchanged apart from the two reporting files this level was integrated into. Every one of the 6 ADVANCED_PERFORMANCE and all 22 TRADITIONAL_OUTPUT members is analysed - no feature is filtered for being weak or unsupportive. It reuses the identical frozen E14 importances, the identical within-cell percentile and the identical eligibility rule; nothing was recomputed, refitted or reselected. The eligibility-aware rules are preserved exactly: individual-feature rankings are formed **within a position**, where the candidate pool is fixed, and **no cross-position raw-feature average or ranking is produced**. The breadth leave-one-out is arithmetic on an already-computed average, not an ablation.

**(g) A third analytical level: the complete 65-feature landscape.** The individual lens was widened from the two H2 families to **all seven frozen families**, so every one of the 65 PLAN 17.4 candidates is reported individually - with family, eligible positions, eligible-cell count, mean and median percentile, quartiles, Top-3 and Top-5 frequency, cells above the midpoint, best and worst rank observed, the E07 final-set count, the E09 per-fold retention rate, and breakdowns by position, horizon and algorithm. The one candidate that reached no final set anywhere is published as eligible-nowhere rather than dropped. Each family also gets the same arithmetic leave-one-out decomposition, per position and pooled, so a high-ranked family carried by a single member is visible. The eligibility rules are unchanged and rankings remain within-position only. This level is **explicitly not H2 evidence**: the five families outside the pre-specified ADVANCED-versus-TRADITIONAL contrast are reported as broader SHAP findings and are never offered as support for H2.

**(h) A position-wide horizon-robustness view.** The conditional-on-selection summaries of (f) and (g) answer "how important was this feature where it was selected". They cannot answer "is this feature consistently important for this position across the horizons", because a feature selected in one horizon only is averaged over that horizon alone. Step (h) adds the second quantity - persistence - beside the first, for every candidate feature of every position. The exact rule is in section 3b. Nothing in (b) through (g) changed; this is an additional descriptive view over the same frozen rank rows.

**(i) The amended two-component H2 evidence package.** H2 was restored to its original full formulation on 2026-10-11 (PLAN §15, §17.6 and §26). Component **A**, advanced-current, is the pre-existing analysis of (b)-(e), unchanged and re-used in full. Component **D**, development across the observed window, is restored: its membership is the 16 development features of `PRE_MODEL_RESEARCH_DESIGN.md` §18-§21, in four sub-domains (professional 12, role 1, market-value 2, competition-tier 1), fixed from the upstream design **before any value was read** and deliberately excluding level market value, transfer history, age, height, current minutes share, current tier-1 exposure and injury burden. Both components are evidenced on the same five dimensions, labelled separately, then integrated by a stated conjunction. **No ablation, no significance test and no numeric threshold was introduced, and no family identity in §17.4 was changed.** The amendment was satisfied by re-running **E15 only**.

**(j) A professional-only descriptive ranking lens.** The same already-computed percentiles, re-ranked within each position over football-content families only — `ADVANCED_PERFORMANCE`, `TRADITIONAL_OUTPUT` (basic) and `DEVELOPMENT_TREND`. Market value, age, height and context were **not removed from any model** and **no SHAP value was recomputed**; they are set aside for this ranking only. Both ranks are carried side by side on every row of `individual_feature_rank_within_position.csv`: the all-feature rank is the primary model interpretation, the professional-only rank is the football-content reading. **Descriptive lens, not a hypothesis test.**

## 3b. The position-wide horizon-robustness rule, in exact terms

Grain: **(position, feature)**, for every candidate feature of the position - 30 GK + 40 DEF + 41 MID + 39 FWD = **150 rows** - including features that survived selection in no cell at all.

**Step A, within each horizon.** For each of RS1, RS1_2, RS1_3, RS1_5: the mean rank percentile over the RF/XGB/MLP cells in which the feature was selected, together with the count of selecting algorithms (`0/3` … `3/3`). If the feature was selected by no algorithm at that horizon the value is recorded as `NA`; if it is not a candidate at that horizon at all the value is `not a candidate`. **No percentile of zero is ever imputed for non-selection.**

**Step B, across horizons within the position.** An **equal-horizon-weighted** mean over the horizons where the feature is present, plus the median, minimum and maximum horizon value, the count of present horizons, the count of present (horizon × algorithm) cells, and the E09 per-fold retention rate for that (position, feature).

The equal-horizon mean is deliberately **not** the same statistic as the conditional mean of (f)/(g): the latter weights each (horizon × algorithm) cell equally, so a feature present in 3 cells of one horizon and 12 cells of another is dominated by the second. Both are carried on every row, side by side, and neither replaces the other. Where a feature is present in all its candidate horizons with 3/3 algorithms in each, the two coincide exactly - which is the arithmetic check that the new statistic is computed from the same rank rows.

**Coverage classes.** The denominator is the feature own candidate-horizon count, never a flat 4. A Form-A `trend_*` feature is a candidate only at the three multi-season horizons, so `4/4` is impossible for it by construction and scoring it against 4 would penalise it for a horizon in which it cannot exist. This is a necessary refinement of a flat "out of 4" rule, and it is the only point at which the implemented rule departs from the plainest reading of the request.

```
PERSISTENT   present in every candidate horizon
BROAD        present in all but one candidate horizon
LIMITED      present in a minority of its candidate horizons
ABSENT       selected in no cell of this position
```

Measured coverage: GK 17 PERSISTENT / 8 BROAD / 4 LIMITED / 1 ABSENT; DEF 26 / 10 / 4 / 0; MID 26 / 10 / 5 / 0; FWD 29 / 8 / 2 / 0.

**Eligibility and aggregation rules are unchanged.** Rankings remain **within-position only**; no raw feature rank is averaged across positions; every cross-cell aggregate is a percentile statistic. The view adds no hypothesis, no threshold and no verdict.

**Where it is stored.** In the existing `individual_feature_rank_within_position.csv`, whose key was already `(position, feature)` - the same grain - so the columns were added to it rather than to a new file. That file is now the single source of truth for the position-level feature view, carrying both the conditional-on-selection quantities and the horizon robustness quantities.

## 3c. Dependency and rerun map - what must be rerun if a SHAP result looks suspicious

Derived from the implementation and from `EXECUTION_FROM_POOLS.md`. **Nothing in this table was executed in this pass except Case 1.** Fit counts are the frozen design figures: 2,000 configurations per tuning event; ΣK = 152 outer folds; 16 datasets × 4 algorithms = 64 final cells; 48 of those 64 carry SHAP (LOGREG excluded).

| # | Suspected fault | Minimum rerun | Models fitted | SHAP recomputed | TEST | Downstream invalidated |
|---:|---|---|---:|---|---|---|
| 1 | E15 aggregation / reporting only (e.g. a conditional-on-selection average read as a general position result) | **E15 alone** | **0** | no | not reopened | nothing - E16/E17 do not read E15 |
| 2 | The SHAP computation itself (wrong explainer input, wrong selected feature space, wrong aggregation) | **E14 → E15** | **0 - the 48 existing final E10 models are reloaded** | yes, 48 explainers | **explained again, not re-evaluated**: no metric, no prediction file, write-once TEST log untouched | E15, E16 SHAP drivers, E18 re-freeze, H2B |
| 3 | The fitted final model | **E10** (and E07 if the feature space is implicated) | **32,064** = 32,000 tuning + 64 refits | yes, after E10 | **the seal must be reopened by a dated amendment** - see below | E11-E18 entirely, plus H2B |
| 4 | Tuning / CV / model-selection logic | **E08 → E09 → E10** | **304,608** in E08 (304,000 tuning + 608 refits) **+ 32,064** in E10 | yes | as Case 3 | E09-E18, plus H2B |
| 5a | Error only in the **reported** E07 full-TRAIN final set | **E07 → E10** | 32,064 | yes | as Case 3 | E10-E18, H2B. **E08/E09 are unaffected** - they run selection independently inside each fold |
| 5b | Error in the feature-selection **machinery** used inside CV and final training | **E06/E07 → E08 → E09 → E10** | 304,608 + 32,064 | yes | as Case 3 | everything from E08 onward, plus H2B |
| 6 | The source feature itself (wrong construction, coverage artefact, wrong horizon boundary) | **the POOL build, upstream of E00** | all of the above | yes | as Case 3 | the entire study, E00-E18 and H2B. A horizon-boundary error would additionally change the target window and so invalidate H1 |

**Case 1 in detail, because it is the case that applied here.** E15 reads exactly five frozen inputs and fits nothing: `e14_shap/shap_importance.csv` (the 48 cells), the E07 `final_feature_sets.json`, the E09 `feature_selection_stability.csv`, the frozen family map transcribed in `scripts/family_map.py`, and the per-position candidate **column names** via the read-only E10 accessor (documented "TRAIN rows only"). No model is instantiated, no explainer is constructed, no probability is produced, and no TEST artefact is read. Re-running it is seconds of work and cannot change any frozen result.

**On reopening TEST (Cases 3-6).** The E10 pre-TEST gate was designed to be satisfiable exactly once and has been consumed: `e10_gate.py` now fails on its two seal-state assertions, which permanently blocks `e10_test.py`. That is a deliberate guard, not an obstacle to be worked around. Reopening would be methodologically justified only by a defect that makes the existing TEST numbers **wrong as computed** - a proven bug in the refit or persist path, a label or row misalignment, a feature-space mismatch between fit and predict - and never because a result is surprising or unwelcome. It requires a dated, reasoned amendment to PLAN §26 recording what was wrong, what is being invalidated, and that the reopening precedes seeing any new TEST number.

**The suspicious FWD injury result was Case 1.** Selection, SHAP and the models all behaved exactly as specified; the defect was in how E15 reported a conditional-on-selection average. Diagnosis from frozen artefacts only, in `H2_FINDINGS.md` §7.2; the fix is step (h) and part 6 of that document. **No model was retrained, no SHAP recomputed, and TEST was not reopened.**

### Classification of every anomaly found to date

| Anomaly | Class | Minimum rerun | Verdict |
|---|---|---|---|
| FWD `inj_days_out_horizon` read as the #2 forward feature while present in RS1 only | **A** reporting/aggregation | E15 only | fixed by step (h); the underlying selection behaviour is correct |
| GK `xG against per 90` read as the strongest ADVANCED member while `LIMITED 1/4` | **A** reporting/aggregation | E15 only | fixed by step (h); it lost to `Conceded goals per 90` at `|r|` 0.901-0.916 |
| MID / FWD `xG per 90` absent at RS1_5 | **not an anomaly** | none | the frozen `|r| > 0.90` rule firing as specified, logged in `correlation_decisions.csv` with reason `anova_higher_F` |
| MID `Progressive passes per 90` absent at RS1; MID `trend_padj_interceptions` and FWD `trend_xg` absent at RS1_2 | **not an anomaly** | none | the frozen `F > 0.4` ANOVA screen firing as specified |
| MID passing / creation metrics ranking below football intuition | **not an anomaly** | none | they entered every candidate model; the low value is attribution, explained by collinearity and by MID role heterogeneity; signed directions are coherent where stable |
| MID / FWD `xG per 90` signed SHAP flipping between algorithms | **not a defect** | none | expected SHAP behaviour under the measured collinearity with `Shots per 90` and `Non-penalty goals per 90`; published as an instability rather than interpreted |
| H2 narrowed from its upstream formulation | **documentary, not technical** | E15 only | corrected by the amendment of 2026-10-11, PLAN §26 |

**No anomaly reached class B, C, D or E.** Every published MID/FWD SHAP number reconstructs exactly from the raw E14 arrays across all 24 (cell × algorithm) combinations, the explained feature sets and orders match the E07 final sets, and the additivity audits pass. **NO MODEL RERUN REQUIRED.**

## 3d. The final professional taxonomy (version 2, implemented 2026-10-11)

The taxonomy recorded here as a proposal in the previous pass has been **implemented**. PLAN §17.4, PROTOCOL, `EXECUTION_FROM_POOLS.md`, `family_map.py`, every E15 family summary, Table G, the three E15/H2 documents and the whole H2B package now use it; PLAN §26 carries the dated amendment.

**Exactly two professional-statistics families**, plus development as the separate temporal component of H2, plus three non-professional information families. **Six families over the same 65 candidates.**

| Family | n | Definition |
|---|---:|---|
| `TRADITIONAL_OUTPUT` — basic | **22** | direct output, volume or count-rate statistics |
| `ADVANCED_PERFORMANCE` | **17** | derived, quality, expected, adjusted, possession-adjusted, success-rate or outcome-over-expectation measures |
| `DEVELOPMENT_TREND` | 13 | Form-A change features |
| `CONTEXT_EXPOSURE` | 6 | participation, tier, availability |
| `MARKET_VALUATION` | 5 | market value and transfer history |
| `PHYSICAL_DEMOGRAPHIC` | 2 | age and height |

**`EFFICIENCY_RATE` no longer exists as a professional family.** Its 11 success-rate members are advanced professional information and sit inside `ADVANCED_PERFORMANCE`, taking it from 6 to 17. Per-position eligible advanced counts become GK 7, DEF 10, MID 9, FWD 8 (were 2/4/4/3); the candidate totals GK 30, DEF 40, MID 41, FWD 39 are unchanged.

**No feature was added, dropped or re-valued.** The 65 candidates, the E07 final sets, the E10 models and every E14 SHAP value are bit-for-bit unchanged; only the family label of 11 features moved. They were moved as a declared conceptual class **before** the re-aggregated numbers were read, not selected on their SHAP results.

**Why no model work was needed.** `family_map.py` is imported by E15 and by the H2B scripts, and by nothing in E06-E10 or E14. Selection screens on ANOVA F and on correlation, never on family; SHAP is computed per feature. Family membership is purely an E15-level interpretation and aggregation construct, so the change was satisfied by re-running **E15 and H2B only**. **No retraining, no retuning, no CV re-run, no prediction regeneration, no SHAP recomputation, and TEST was not reopened.**

**Version 1 is retained, not erased.** `family_map.py` carries `TAXONOMY_VERSION = 2` with `V1_ADVANCED_CORE_6` and `V1_EFFICIENCY_RATE_11`, needed only to read pre-amendment artefacts; that is the partition inside the superseded E18 snapshot.

**What it changed in the results.** The focal H2 comparison becomes 17 vs 22. The overall ADVANCED-minus-BASIC mean rank-percentile contrast moves from +0.0232 to **-0.0301**; per position DEF **+0.1192** (sign-uniform across all three algorithms and all four horizons), GK +0.0067, FWD -0.1175, MID -0.1289 (uniformly negative). `ADVANCED_PERFORMANCE` moves to last of the six families on the pooled mean (0.4442) while simultaneously supplying **five of the six strongest professional features in DEF** - which is exactly why the H2 rule reads both levels and never the family mean alone.

## 4. Audit and gate results

| # | Assertion | Verdict | Detail |
|---:|---|---|---|
| 1 | all 65 distinct candidates are mapped, each to exactly one family | **PASS** | 65/65, 0 unmapped, 0 stray entries |
| 2 | every declared family size matches PLAN 17.4 | **PASS** | ADVA=17, TRAD=22, DEVE=13, CONT=6, MARK=5, PHYS=2 |
| 3 | per-position eligible counts match PLAN 17.4 for all four positions | **PASS** | GK 30 / DEF 40 / MID 41 / FWD 39, families as declared |
| 4 | the ADVANCED vs TRADITIONAL contrast is computable in all four positions | **PASS** | ADV >= 2 and TRAD >= 5 in every position |
| 5 | E14 importances read for all 48 cells | **PASS** | 1452 rows over 48 cells |
| 6 | no Logistic Regression row appears in the primary comparison | **PASS** | ['MLP', 'RF', 'XGB'] |
| 7 | every ranked feature carries exactly one family | **PASS** | 1452 rank rows |
| 8 | no feature is ranked in a cell where it was INELIGIBLE (not in that position pool) | **PASS** | 0 offenders |
| 9 | ranks run 1..n_cell within every cell, n_cell = that cell selected set size | **PASS** | 48 cells |
| 10 | Perspective 1 (across horizons within a position, per algorithm) records n_eligible_cells beside every mean | **PASS** | 447 rows |
| 11 | Perspective 2 (across algorithms within a dataset) records n_eligible_algorithms beside every mean | **PASS** | 484 rows |
| 12 | NO raw column rank is averaged across positions - every cross-cell aggregation uses the percentile | **PASS** | both perspectives aggregate `percentile`; `rank` is never averaged |
| 13 | summary 1: Top-3 and Top-5 family frequency reported WITH the per-eligible-member rate | **PASS** | 48 rows |
| 14 | summary 2: percentile distribution by family (mean, median, IQR) per position and pooled | **PASS** | 30 rows |
| 15 | summary 3: ADVANCED vs TRADITIONAL contrast computed ONLY over cells where BOTH families have >= 1 eligible member, at cell, position, horizon, algorithm and overall levels | **PASS** | 48 cell-level + 12 aggregate rows |
| 16 | summary 4: sign consistency of the contrast across the three algorithms and the four horizons, within each position | **PASS** | 8 rows |
| 17 | summary 5: family selection frequency, with the E09 per-fold retention rate | **PASS** | 24 rows |
| 18 | every family statistic is PER MEMBER or a rate, never a raw count comparison between families of different size | **PASS** | Top-k uses rate_per_eligible_member; distributions use percentiles; the contrast uses per-family mean/median percentile |
| 19 | every individual ADVANCED_PERFORMANCE feature analysed, including weak ones and any eligible nowhere | **PASS** | 17 of 17 ADV members; Accurate crosses, % 0.327435254804; Accurate long passes,  0.461752758879; Accurate passes, % 0.434073460604; Accurate |
| 20 | every individual TRADITIONAL_OUTPUT feature analysed, so the advanced indicators face their real conventional competitors | **PASS** | 22 of 22 TRAD members |
| 21 | per-feature breakdowns by position, horizon and algorithm present | **PASS** | 629 individual-feature rows across all scopes |
| 22 | EVERY family of the current taxonomy is represented in the individual-feature layer, not only the two in the H2 contrast | **PASS** | 6 families: ADVANCED_PERFORMANCE, TRADITIONAL_OUTPUT, DEVELOPMENT_TREND, CONTEXT_EXPOSURE, MARKET_VALUATION, PHYSICAL_DEMOGRAPHIC |
| 23 | every one of the 65 frozen candidates appears exactly once at the pooled scope - none omitted, none duplicated | **PASS** | 65 of 65 candidates |
| 24 | all 17 declared ADVANCED_PERFORMANCE members are individually reported | **PASS** | 17 of 17; xG against per 90 0.729166666667; Accurate progressive passes, % 0.692951343877; Prevented goals per 90 0.575156325157 |
| 25 | all 22 declared TRADITIONAL_OUTPUT members are individually reported | **PASS** | 22 of 22; Conceded goals per 90 0.806141774892; Shots per 90 0.696140399495; Non-penalty goals per 90 0.623124261222 |
| 26 | all 13 declared DEVELOPMENT_TREND members are individually reported | **PASS** | 13 of 13; trend_clean_sheet_rate 0.785714285714; trend_save_rate 0.603174603174; trend_dribbles 0.55330882353 |
| 27 | all 6 declared CONTEXT_EXPOSURE members are individually reported | **PASS** | 6 of 6; tier1_minutes_share_horizon 0.798114926593; minutes_share_horizon 0.57529963618; minutes_per_appearance_horizon 0.568947892957 |
| 28 | all 5 declared MARKET_VALUATION members are individually reported | **PASS** | 5 of 5; mv_log_last_horizon 0.982011006078; mv_vs_prior_peak_horizon 0.633518929146; prior_max_paid_transfer_fee_lo 0.58568561752 |
| 29 | all 2 declared PHYSICAL_DEMOGRAPHIC members are individually reported | **PASS** | 2 of 2; age_at_first_observed_rs 0.853909006467; height_cm 0.265527874322 |
| 30 | candidates that reached NO final set are published explicitly as eligible-nowhere rather than silently dropped | **PASS** | 1 of 65 candidates eligible in no cell: Accurate short / medium passes, % |
| 31 | selection and retention are carried on every pooled row, from the frozen E07 final sets and the E09 stability file | **PASS** | 65 pooled rows carry candidate-position count, final-set count and the E09 per-fold retention rate |
| 32 | the position-wide horizon-robustness view covers EVERY candidate feature of every position, including those selected in no cell | **PASS** | 150 rows = GK 30 + DEF 40 + MID 41 + FWD 39 |
| 33 | non-selection is recorded as NA or `not a candidate`, NEVER as a percentile of zero - importance-when-selected and persistence are two separate quantities | **PASS** | 75 (feature x horizon) slots marked NA for non-selection |
| 34 | the coverage denominator is the feature OWN candidate-horizon count, so a Form-A trend feature - a candidate only at the three multi-season horizons - is never penalised for a horizon in which it cannot exist | **PASS** | 33 candidate rows have 3 candidate horizons, 113 have 4 |
| 35 | the PROFESSIONAL-ONLY descriptive rank covers exactly the four football-content families and is a re-ranking of the SAME frozen percentiles - the model is unchanged and nothing was recomputed | **PASS** | GK 16 professional of 29 eligible; DEF 27 professional of 40 eligible; MID 28 professional of 41 eligible; FWD 26 professional of 39 eligibl |
| 36 | every coverage class is one of the four frozen labels | **PASS** | PERSISTENT 98; BROAD 36; LIMITED 15; ABSENT 1 |
| 37 | the equal-horizon mean is computed over the horizons where the feature is PRESENT and is reported beside the conditional-on-selection mean, never replacing it | **PASS** | both quantities carried on every row |
| 38 | the conditional-on-selection within-position rank and mean are retained unchanged for every eligible feature | **PASS** | 149 eligible features keep their conditional rank |
| 39 | within-position individual-feature ranking covers every eligible feature in all four positions | **PASS** | GK 29 features; DEF 40 features; MID 41 features; FWD 39 features |
| 40 | NO cross-position individual-feature ranking was produced - the E15 rule that no column-level quantity is aggregated across positions is preserved | **PASS** | rankings are within-position only; per-position values are shown side by side, never averaged |
| 41 | the within-position ranking spans EVERY family over one shared candidate pool per position, so no family is ranked against a narrower comparison set than another | **PASS** | 6 families share each position pool |
| 42 | the strongest ADVANCED and strongest TRADITIONAL individual feature is identified in every position, with its rank among ALL features of that position | **PASS** | GK: ADV xG against per at 8/29 vs TRAD Conceded goals at 2/29; DEF: ADV Accurate progr at 4/40 vs TRAD Progressive pa at 8/40; MID: ADV Defe |
| 43 | the breadth question is answered per position: how many ADVANCED members are individually above the scale midpoint, and what the published family average would be with the strongest member excluded (an ARITHMETIC leave-one-out, not a model ablation) | **PASS** | GK 3 of 6 members above midpoint; DEF 5 of 10 members above midpoint; MID 2 of 9 members above midpoint; FWD 2 of 8 members above midpoint |
| 44 | the same breadth decomposition is published for EVERY family, per position and pooled, so a high-ranked family that is carried by one member cannot pass unnoticed | **PASS** | 30 rows: 6 pooled + 24 family x position |
| 45 | no model ablation was performed - the leave-one-out is arithmetic on an already-published average | **PASS** | nothing refitted, no feature removed from any model |
| 46 | every eligible ADVANCED feature is compared against the strongest individual TRADITIONAL competitor in its own position | **PASS** | 33 (advanced x position) comparisons, over 34 declared eligible advanced slots - the difference is advanced candidates that reached no final |
| 47 | the strongest and weakest member of EVERY family is identified in EVERY position where that family has an eligible member, each with its rank among all eligible features of that position | **PASS** | 24 (family x position) rows |
| 48 | cross-family highlights are published: every Top-5 feature of every position, labelled with where its family sits in the pooled family ordering, so a strong member of a weaker family is visible | **PASS** | 20 Top-5 slots; 5 of them held by a family ranked 4th or lower overall |
| 49 | family pooled ordering is taken from the already-published summary 2 percentile means - the lens introduces no second family-level quantity | **PASS** | MARKET_VALUA 0.6241 > PHYSICAL_DEM 0.5902 > CONTEXT_EXPO 0.5326 > TRADITIONAL_ 0.4785 > DEVELOPMENT_ 0.4527 > ADVANCED_PER 0.4442 |
| 50 | the individual lens records the strongest and weakest advanced indicator and the strongest traditional competitor | **PASS** | strongest ADV xG against per 90 0.7292; weakest ADV clean_sheet_rate 0.2929; strongest TRAD Conceded goals per 90 0.8061 |
| 51 | contrary individual evidence is published, not filtered | **PASS** | 3 of 17 advanced members are individually above the scale midpoint; all 17 are published either way |
| 52 | H2 component A (advanced-current) is evaluated on the five frozen evidence dimensions and labelled from the three frozen labels | **PASS** | mixed evidence / mean 0.4442, 3 of 16 members above midpoint, dims {'prominent': False, 'broad': False, 'persistent': True, 'algorithm_consi |
| 53 | H2 component D (development across the window) is restored and evaluated on the SAME five dimensions | **PASS** | mixed evidence / mean 0.4303, 6 of 16 members above midpoint, dims {'prominent': False, 'broad': False, 'persistent': True, 'algorithm_consi |
| 54 | component D membership is exactly the 16 frozen development features of PRE_MODEL 18-21, in four declared sub-domains, and excludes level market value, transfer history, age, height, current minutes share, current tier exposure and injury burden | **PASS** | 16 = professional_development 12; role_development 1; market_value_development 2; competition_tier_development 1 |
| 55 | all four development sub-domains are reported separately | **PASS** | development mean 0.4743 (12 members); development mean 0.3574 (1 members); value_development mean 0.5213 (2 members); tier_development mean  |
| 56 | the integrated H2 label is a stated conjunction of the two component labels, not a new numeric rule | **PASS** | A=mixed evidence, D=mixed evidence -> H2=mixed evidence |
| 57 | no ablation, no significance test and no numeric threshold was introduced by the amendment - "prominent" is the midpoint of the rank-percentile scale itself | **PASS** | the five dimensions are the ones the frozen rule already used |
| 58 | Table G retains the ORIGINAL family-level sections unchanged: the Top-5 per cell, both perspectives and all five summaries | **PASS** | 8 family-level sections |
| 59 | Table G ALSO carries the six individual-indicator sections, in the SAME existing table rather than a new file | **PASS** | 6 sections |
| 60 | Table G carries the four all-family landscape sections too - the pooled family ordering, the per-family member decomposition, the strongest member of every family in every position, and the cross-family Top-5 highlights | **PASS** | 1847 rows over 18 sections total |
| 61 | Table G carries the amended two-component H2 evidence and the full development-member listing | **PASS** | 2 sections, 1847 rows total |
| 62 | H2 verdict drawn from exactly one of the three frozen labels | **PASS** | mixed evidence |
| 63 | no ablation experiment was performed or substituted | **PASS** | H2 rests on SHAP ranks and the frozen family map only |
| 64 | magnitudes, per-position contrasts, per-member rates and eligible-member counts are all published beside the verdict | **PASS** | see H2_FINDINGS.md and the five summary CSVs |

## 5. Output inventory

21 files, each with its SHA-256 recorded in `audit/E15_OUTPUT_INVENTORY.csv`.

| Path | Bytes |
|---|---:|
| `advanced_family_breadth.csv` | 5638 |
| `advanced_vs_traditional_contrast.csv` | 3131 |
| `advanced_vs_traditional_individual.csv` | 3102 |
| `audit/E15_AUDIT.csv` | 12525 |
| `audit/E15_AUDIT.json` | 18362 |
| `audit/E15_OUTPUT_INVENTORY.csv` | 2119 |
| `contrast_consistency.csv` | 257 |
| `family_map_validation.log` | 422 |
| `family_rank_percentile_summary.csv` | 2623 |
| `family_selection_frequency.csv` | 1184 |
| `family_topk_frequency.csv` | 2353 |
| `feature_family_map.csv` | 7906 |
| `findings/H2_FINDINGS.md` | 120340 |
| `individual_feature_rank_within_position.csv` | 34595 |
| `individual_feature_stats.csv` | 116687 |
| `individual_lens_summary.json` | 44260 |
| `individual_top_of_ranking.csv` | 768 |
| `shap_rank_within_cell.csv` | 141633 |
| `shap_rank_within_dataset.csv` | 32166 |
| `shap_rank_within_position.csv` | 29071 |
| `tables/TABLE_G_shap_ranking.csv` | 179106 |

## 6. Numerical findings

**Verdict: `mixed evidence`** - one of the three frozen PLAN 17.6 labels.

The overall ADVANCED minus TRADITIONAL mean rank-percentile contrast is **+0.0232**, but that average conceals a genuine disagreement:

| Position | eligible ADV | eligible TRAD | mean delta | sign |
|---|---:|---:|---:|---|
| GK | 7 | 5 | +0.0067 | + |
| DEF | 10 | 11 | +0.1192 | + |
| MID | 9 | 14 | -0.1289 | - |
| FWD | 8 | 13 | -0.1175 | - |

DEF and GK favour ADVANCED by roughly +0.17; MID and FWD favour TRADITIONAL by -0.19 and -0.05. The direction also flips across horizons. At cell level the split is 26 positive / 22 negative of 48. The algorithm dimension is uniform but tiny (+0.021 to +0.027), which is consistency without prominence.

`consistent evidence supporting H2` requires the contrast to hold in direction **across positions, algorithms and horizons**; it does not. `no evidence supporting H2` would be equally wrong, since ADVANCED indicators are clearly prominent in DEF and GK. `mixed evidence` is the label the frozen rule assigns to exactly this pattern.

**Family ranking, pooled mean rank percentile (1.0 = most important):**

| Family | members | mean | median |
|---|---:|---:|---:|
| `MARKET_VALUATION` | 5 | 0.6241 | 0.7143 |
| `PHYSICAL_DEMOGRAPHIC` | 2 | 0.5902 | 0.7273 |
| `CONTEXT_EXPOSURE` | 6 | 0.5326 | 0.5676 |
| `TRADITIONAL_OUTPUT` | 22 | 0.4785 | 0.4706 |
| `DEVELOPMENT_TREND` | 13 | 0.4527 | 0.4350 |
| `ADVANCED_PERFORMANCE` | 16 | 0.4442 | 0.4583 |

`MARKET_VALUATION` ranks above every other family, including both families in the H2 contrast. It is a **category-C football addition with no NBA analogue**, so it is reported as a descriptive observation and is explicitly not evidence for or against H2.

### Second analytical level - the individual indicator

The family average above could in principle conceal a very strong individual advanced indicator, or be propped up by one. The individual lens tests both readings against the same frozen E14 importances and the same eligibility rules. **The family-level result is unchanged by it.**

**All 16 ADVANCED_PERFORMANCE indicators, strongest to weakest:**

| Indicator | eligible in | cells | mean pct | best rank seen | cells above midpoint |
|---|---|---:|---:|---:|---|
| `xG against per 90` | GK | 3 | **0.7292** | 4 | 3 of 3 |
| `Accurate progressive passes, %` | DEF | 12 | **0.6930** | 3 | 11 of 12 |
| `Prevented goals per 90` | GK | 9 | **0.5752** | 6 | 7 of 9 |
| `Aerial duels won, %` | DEF, FWD, GK, MID | 39 | **0.4667** | 4 | 19 of 39 |
| `xG per 90` | DEF, FWD, MID | 30 | **0.4663** | 3 | 16 of 30 |
| `Defensive duels won, %` | DEF, FWD, MID | 27 | **0.4649** | 5 | 12 of 27 |
| `Accurate long passes, %` | DEF, GK, MID | 36 | **0.4618** | 3 | 15 of 36 |
| `PAdj Sliding tackles` | DEF, MID | 24 | **0.4564** | 7 | 12 of 24 |
| `PAdj Interceptions` | DEF, FWD, MID | 33 | **0.4555** | 3 | 15 of 33 |
| `xA per 90` | DEF, FWD, MID | 36 | **0.4415** | 3 | 15 of 36 |
| `Accurate passes, %` | DEF, FWD, MID | 36 | **0.4341** | 4 | 15 of 36 |
| `Save rate, %` | GK | 12 | **0.3620** | 6 | 4 of 12 |
| `Accurate crosses, %` | DEF | 9 | **0.3274** | 11 | 2 of 9 |
| `Shots on target, %` | FWD | 12 | **0.3083** | 17 | 1 of 12 |
| `Successful dribbles, %` | FWD, MID | 18 | **0.3071** | 5 | 4 of 18 |
| `clean_sheet_rate` | GK | 12 | **0.2929** | 5 | 1 of 12 |

Two of the six are above the 0.5 scale midpoint, and **both are goalkeeping-specific**; all four field-position advanced metrics sit below it. **No advanced indicator is eligible in all four positions** - the family splits into two GK metrics and four field metrics, so it is not one construct measured everywhere.

Among the 22 TRADITIONAL_OUTPUT indicators the strongest is `Conceded goals per 90` at **0.8061** - **the strongest individual feature in either family** - and the weakest is `Fouls suffered per 90` at 0.2162. All 22 are published in `individual_feature_stats.csv`.

**Where the best advanced indicator ranks among all individual features of its position** (ranked within position only - no cross-position raw-feature ranking was produced):

| Position | features | best ADVANCED | rank | best TRADITIONAL | rank | ADV ahead? | ADV at rank 1 |
|---|---:|---|---:|---|---:|---|---:|
| GK | 29 | `xG against per 90` | **#8** | `Conceded goals per 90` | #2 | no | 0 of 12 |
| DEF | 40 | `Accurate progressive passes, %` | **#4** | `Progressive passes per 90` | #8 | **yes** | 0 of 12 |
| MID | 41 | `Defensive duels won, %` | **#9** | `Shots per 90` | #6 | no | 0 of 12 |
| FWD | 39 | `Aerial duels won, %` | **#10** | `Shots per 90` | #5 | no | 0 of 12 |

An advanced feature is the single most important feature of its cell in **0 of the 48 cells**, and the best advanced indicator outranks the best traditional one in **1 of 4 positions** (DEF).

**Breadth.** Members above the midpoint: GK 3 of 6, DEF 5 of 10, MID 2 of 9, FWD 2 of 8. An **arithmetic** leave-one-out of the strongest member - recomputing the same published percentile average without its rows, **not** a model ablation - shifts the family mean by only -0.0152 to -0.0245. The family signal is therefore broad-based rather than carried by one indicator, and MID weak family result reflects genuinely weak members throughout (0 of 4 above the midpoint) rather than an averaging artefact.

**What the second level changes: nothing in the verdict, and that is the result.** It rules out the specific alternative it was added to test - the only strong advanced indicators are the two GK metrics, and GK is already one of the two positions where the family contrast favours advanced indicators, so the family average was not hiding them. The two levels agree, and `mixed evidence` remains the accurate label; the individual lens makes the shape of the mixture legible rather than altering it.

### Third analytical level - the complete 65-feature landscape, all six families

**Scope, stated first.** `CONTEXT_EXPOSURE`, `MARKET_VALUATION` and `PHYSICAL_DEMOGRAPHIC` are the non-professional information families and are **not part of H2**. Nothing said about them here is evidence for or against H2; it is a broader SHAP finding over the whole family map. All 65 candidates are reported individually - 64 eligible somewhere, and 1 (`Accurate short / medium passes, %`) reaching no final set in any of the 16 datasets, published as such rather than dropped.

**The ten strongest individual features overall:**

| # | Family | Indicator | eligible in | cells | mean pct | Top-3 | above midpoint |
|---:|---|---|---|---:|---:|---:|---|
| 1 | Market | `mv_log_last_horizon` | DEF, FWD, GK, MID | 48 | **0.9820** | 47 | 48 of 48 |
| 2 | Physical | `age_at_first_observed_rs` | DEF, FWD, GK, MID | 48 | **0.8539** | 25 | 44 of 48 |
| 3 | Traditional | `Conceded goals per 90` | GK | 12 | **0.8061** | 5 | 11 of 12 |
| 4 | Context | `tier1_minutes_share_horizon` | DEF, FWD, GK, MID | 48 | **0.7981** | 19 | 43 of 48 |
| 5 | Trend | `trend_clean_sheet_rate` | GK | 6 | **0.7857** | 2 | 5 of 6 |
| 6 | Advanced | `xG against per 90` | GK | 3 | **0.7292** | 0 | 3 of 3 |
| 7 | Traditional | `Shots per 90` | FWD, MID | 24 | **0.6961** | 4 | 19 of 24 |
| 8 | Advanced | `Accurate progressive passes, %` | DEF | 12 | **0.6930** | 1 | 11 of 12 |
| 9 | Market | `mv_vs_prior_peak_horizon` | DEF, FWD, GK, MID | 18 | **0.6335** | 3 | 12 of 18 |
| 10 | Traditional | `Non-penalty goals per 90` | FWD, MID | 24 | **0.6231** | 0 | 18 of 24 |

**Family decomposition - is each family broad-based or carried by one member?** The last column is an **arithmetic** leave-one-out of the published percentile average, not a model ablation.

| Family | pooled rank | members | mean pct | strongest member | its mean | above midpoint | shift if strongest excluded |
|---|---:|---:|---:|---|---:|---|---:|
| `MARKET_VALUATION` | 1 | 5 | 0.6241 | `mv_log_last_horizon` | 0.9820 | 3 of 5 | **-0.1332** |
| `PHYSICAL_DEMOGRAPHIC` | 2 | 2 | 0.5902 | `age_at_first_observed_rs` | 0.8539 | 1 of 2 | **-0.3246** |
| `CONTEXT_EXPOSURE` | 3 | 6 | 0.5326 | `tier1_minutes_share_horizon` | 0.7981 | 3 of 6 | **-0.0745** |
| `TRADITIONAL_OUTPUT` | 4 | 22 | 0.4785 | `Conceded goals per 90` | 0.8061 | 8 of 22 | **-0.0088** |
| `DEVELOPMENT_TREND` | 5 | 13 | 0.4527 | `trend_clean_sheet_rate` | 0.7857 | 5 of 13 | **-0.0128** |
| `ADVANCED_PERFORMANCE` | 6 | 16 | 0.4442 | `xG against per 90` | 0.7292 | 3 of 16 | **-0.0025** |

**The two highest-ranked families are the two most concentrated.** `PHYSICAL_DEMOGRAPHIC` moves by -0.3246 when its strongest member is excluded and `MARKET_VALUATION` by -0.1332, while the four broad-based families move by only -0.0025 to -0.0128. `CONTEXT_EXPOSURE` sits between the two groups at -0.0745.

- **`PHYSICAL_DEMOGRAPHIC` is an age effect, not a physique effect.** `age_at_first_observed_rs` is the 2nd strongest of all 65 (0.8539, above the midpoint in 44 of 48 cells, #2 of 40 in DEF and #2 of 41 in MID); `height_cm` is the 5th weakest of all 65 (0.2655, Top-3 in none, and **last of all 40 DEF features**).
- **`MARKET_VALUATION` is predominantly `mv_log_last_horizon`** - rank 1 in all four positions, Top-3 in 47 of its 48 cells. Excluding it the family falls to 0.4910, which would place it 4 of 7 rather than 1 of 7 — marginally above `TRADITIONAL_OUTPUT` at 0.4785, but no longer the most prominent family. Full member detail is in the H2B analysis.
- **`CONTEXT_EXPOSURE`**: `tier1_minutes_share_horizon` 0.7981 is the strongest; `tier_direction_horizon` 0.1640 is the weakest of the 64 features eligible anywhere, despite a 0.80 per-fold retention rate - selection frequency and SHAP attribution diverge sharply for it.
- **`DEVELOPMENT_TREND`**: `trend_clean_sheet_rate` 0.7857 and `trend_save_rate` 0.6031 lead; `trend_touches_in_box` 0.2691 and `trend_xa` 0.3990 are in the bottom third.
- **`ADVANCED_PERFORMANCE` (17)** is last of the six families on the pooled mean, yet it supplies five of the six strongest professional features in DEF, led by `Accurate progressive passes, %` 0.6930 - **4th of all 40 DEF features and 1st of the 27 professional ones**.
- **Weaker families do hold strong members:** 5 of the 20 Top-5 slots across the four positions belong to a family ranked 4th or lower overall.

A family average is therefore not a safe proxy for its members in either direction. That is the methodological reason the family-level H2 result is reported together with its members rather than on its own.

## 7. Anomalies and undefined cases

- No feature was ranked where ineligible; no candidate was unmapped.
- The contrast sign genuinely varies by position and horizon - published rather than averaged away.

## 8. Deviations from the frozen plan

- **None methodological.** No ablation was performed or substituted at either level. Two files beyond the named list were produced for the family level: `feature_family_map.csv` (the frozen map as an artefact) and `family_map_validation.log` (the (a) assertions). Classified **A/B** - provenance for a step the plan already requires.
- The individual-indicator level is an **additional reporting lens over already-frozen E14/E15 quantities**, not a change to the H2 method: the PLAN 17.6 interpretation rule, the three permitted labels, the family map, the rank and percentile definitions and the eligibility rule are all untouched, and the family verdict is unchanged. It adds 6 data files and appends to the two existing H2 reporting files - `TABLE_G_shap_ranking.csv` (6 new `lens2_*` sections after the 8 unchanged family-level sections) and `H2_FINDINGS.md` (a pure insertion; 0 lines of the family-level text removed). Classified **A/B** - descriptive depth, no methodological effect.
- The third level widens that same lens to all six families and all 65 candidates. It likewise changes no definition, adds no file, and is fenced off from H2: the five non-contrast families are labelled broader SHAP findings in every place they appear. Classified **A/B** - interpretive depth over frozen quantities.

## 9. Acceptance

**E15 is ACCEPTED and frozen for downstream use.** E18 collects Table G, the five summaries, both perspectives and `H2_FINDINGS.md`. The immutable E18 frozen snapshot holds the family-level H2 result as it stood at freeze time and is **not** modified by the second level, which lives in the working H2 layer outside it.

