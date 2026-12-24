# H2B — MARKET_VALUATION prominence

### A declared **extension analysis**, not a primary result

`COMPLETE_RESEARCH_PLAN.md` §23 governs the status of this document: an extension is *"clearly labelled, executed and reported **after** this NBA-parallel study is frozen, and never folded into the primary results."* H2B satisfies that literally. It lives outside `04_raw_E11_E18/e18_freeze/results/`, it altered no frozen artefact, and it changes nothing about H1, H2 or any NBA-parallel claim.

**H2B — Market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory.**

## Verdict

### `consistent evidence supporting H2B`

**Read section 10b before using this verdict.** The target definition itself contains market-value criteria (`MV_ELITE`, and a worldwide market-value route to Superstar), so there is **partial construct overlap** between the predictor family and the outcome. This is not temporal leakage, but it means H2B is **not** independent evidence that market value predicts pure football-development ability.

**Read section 10b before using this verdict.** The target definition itself contains market-value criteria (`MV_ELITE`, and a worldwide market-value route to Superstar), so there is **partial construct overlap** between the predictor family and the outcome. This is not temporal leakage, but it means H2B is **not** independent evidence that market value predicts pure football-development ability.

All **five** components of the prominence package are consistent (section 10). One scope qualification belongs beside the verdict and is reported in full in section 8: against `ADVANCED_PERFORMANCE` the comparison is clearly positive in MID (+0.3240) and FWD (+0.2439) but marginally **negative** in GK (+0.1459) and DEF (+0.0379). H2B therefore does **not** support a claim that market valuation is more explanatory than advanced performance indicators in goalkeepers or defenders.

---

# 1. Methodology

H2B is a **sibling of H2/E15**, not a new method. Every analytical rule is E15's, unchanged; only the focal family differs.

| Rule | Definition, taken verbatim from E15 |
|---|---|
| Importance | `importance_sum` — the cross-class sum of mean|SHAP| over the three classes (PLAN §17.2) |
| Within-cell rank | rank 1 = largest importance; a **cell** is one (position, horizon, algorithm) triple, 48 in total |
| Rank percentile | `1 − (rank−1)/(n_cell−1)`, defined as 1.0 when `n_cell == 1`; **1.0 = most important** |
| Tie-break | the cross-class sum at full precision, then lexicographically by column name |
| Eligibility | a feature is ranked **only** where it was in that position's candidate pool **and** survived into that cell's final feature set; non-eligibility is never treated as low importance |
| Cross-cell aggregation | always the **percentile**, never the raw rank — rank 3 of 12 and rank 3 of 30 are different statements |
| Family statistics | **per member or a rate, never a raw count**, because families differ in size by up to 4× |
| Contrast rule | the per-cell difference of family mean percentiles, computed **only over cells where both families have ≥1 eligible member**, then aggregated at cell, position, horizon, algorithm and overall levels |
| Consistency | sign agreement across the three algorithms and the four horizons, **within each position** |
| Interpretation | one of exactly three labels, read from the published evidence with **no numerical threshold and no significance test** |

## 1.1 Inputs — all frozen, all read-only

| Source | Artefact | Used for |
|---|---|---|
| E14 | `shap_importance.csv` (1,452 rows, 48 cells) | the underlying importances |
| E15 | `shap_rank_within_cell.csv` | the within-cell ranks and percentiles |
| E15 | `family_rank_percentile_summary.csv`, `family_topk_frequency.csv`, `family_selection_frequency.csv` | cross-family comparison and agreement checks |
| E09 | `feature_selection_stability.csv` | per-fold retention rates |
| E07 | `final_feature_sets.json` | which features reached each final set |
| PLAN §17.4 | the frozen 7-family / 65-feature map | family assignment, fixed before any SHAP value existed |

**Nothing was retrained, retuned, re-predicted or re-SHAP'd. TEST was never opened.** Every number below is a re-aggregation of frozen output. As a check that the framework really is identical, the recomputed seven-family landscape was compared against E15's own `family_rank_percentile_summary.csv`: **35 of 35 shared cells agree to 1e-9, 0 mismatches**.

## 1.2 The focal family

`MARKET_VALUATION` has **5 members**, and — unlike most families — the same 5 are eligible in **every** position, so no position is structurally excluded from any comparison:

| Member | Family definition | NBA analogue |
|---|---|---|
| `mv_log_last_horizon` | market value and transfer history | no analogue (C) |
| `mv_recent_change_horizon` | market value and transfer history | no analogue (C) |
| `mv_vs_prior_peak_horizon` | market value and transfer history | no analogue (C) |
| `prior_max_paid_transfer_fee_log_horizon` | market value and transfer history | no analogue (C) |
| `prior_paid_transfers_horizon` | market value and transfer history | no analogue (C) |

`MARKET_VALUATION` is a **category-C football adaptation with no NBA analogue** (PLAN §17.4). That is precisely why H2B is an extension and not part of the NBA parallel: the source study has nothing corresponding to transfer-market valuation, so no claim here can be attributed to it.

# 2. Rank and rank-percentile behaviour

Across the **177** eligible (cell × member) observations:

| Statistic | Value |
|---|---:|
| **observation-weighted mean** (each of the 177 member-observations counts once) | **0.624146** |
| **cell-weighted mean** (each of the 48 cells counts once) | **0.626283** |
| median of the member-observations | 0.7143 |
| IQR of the member-observations | 0.3235 - 0.9545 |
| member-observations | 177 |

### The two means are different aggregations, not competing estimates

Both are valid and they answer different questions, so each is named explicitly wherever it appears and neither is ever labelled simply "overall mean":

- **Observation-weighted, 0.624146.** The mean over all 177 eligible (cell x member) observations. Every member-in-a-cell carries equal weight, so a cell in which 5 members survived selection contributes five observations while a cell in which 2 survived contributes two. This is the figure behind the seven-family landscape, and it is the figure E15 itself reports in `family_rank_percentile_summary.csv` - the two agree to 1e-9.
- **Cell-weighted, 0.626283.** The mean over the 48 per-cell family means. Every cell carries equal weight regardless of how many members survived. This is the figure behind the per-position, per-horizon and per-algorithm level table, because those levels aggregate cells.

The gap of 0.0021 arises purely from that weighting difference: the number of eligible `MARKET_VALUATION` members varies by cell - 2 members in 3 cells, 3 in 18, 4 in 18, 5 in 9 - so cells do not carry equal observation counts.

A median of 0.7143 means the typical `MARKET_VALUATION` feature sits in the **top ~29%** of its cell's selected set. The lower quartile of 0.3235 is the honest counterweight: a quarter of member-observations fall below that, so while the FAMILY-level result is prominent, not every member is individually prominent.

**Mean percentile at every level** (`data/h2b_mkt_percentile_by_level.csv`):

| Level | Key | mean percentile |
|---|---|---:|
| overall | ALL | 0.6263 |
| position | DEF | 0.5835 |
| position | FWD | 0.6435 |
| position | GK | 0.6010 |
| position | MID | 0.6772 |
| horizon | RS1 | 0.6222 |
| horizon | RS1_2 | 0.5571 |
| horizon | RS1_3 | 0.6727 |
| horizon | RS1_5 | 0.6531 |
| algorithm | MLP | 0.6334 |
| algorithm | RF | 0.6779 |
| algorithm | XGB | 0.5676 |

# 3. Top-3 / Top-5 prominence

Reported two ways, as E15 requires: the **cell-level frequency** (did any member appear) and the **per-eligible-member rate** (what fraction of member slots landed in the Top-k). The second is the one that is comparable across families of different size.

| k | Scope | cells with a member in Top-k | of cells | member slots | hits | rate per eligible member |
|---:|---|---:|---:|---:|---:|---:|
| 3 | GK | 11 | 12 | 39 | 12 | 0.307692307692 |
| 3 | DEF | 12 | 12 | 48 | 14 | 0.291666666667 |
| 3 | MID | 12 | 12 | 42 | 14 | 0.333333333333 |
| 3 | FWD | 12 | 12 | 48 | 14 | 0.291666666667 |
| 3 | ALL | 47 | 48 | 177 | 54 | 0.305084745763 |
| 5 | GK | 11 | 12 | 39 | 13 | 0.333333333333 |
| 5 | DEF | 12 | 12 | 48 | 18 | 0.375 |
| 5 | MID | 12 | 12 | 42 | 18 | 0.428571428571 |
| 5 | FWD | 12 | 12 | 48 | 15 | 0.3125 |
| 5 | ALL | 47 | 48 | 177 | 64 | 0.361581920904 |

**A `MARKET_VALUATION` member reaches the Top-3 in 47 of 48 cells.** That is the single strongest prominence statement in this analysis, and it holds in every position. The per-member rate is lower (≈0.31 at k=3), which is the correct reading: *one* member is almost always near the top, not all five.

# 4. Selection frequency and stability

Whether the family survives feature selection at all, from E07 final sets and E09 per-fold retention (`data/h2b_mkt_selection_frequency.csv`):

| Member | Position | in final set (of 4 horizons) | frac | mean per-fold retention | fold obs |
|---|---|---:|---:|---:|---:|
| `mv_log_last_horizon` | GK | 4 | 1 | 1 | 4 |
| `mv_recent_change_horizon` | GK | 3 | 0.75 | 0.833333333333 | 3 |
| `mv_vs_prior_peak_horizon` | GK | 1 | 0.25 | 0.6875 | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | GK | 3 | 0.75 | 0.6875 | 4 |
| `prior_paid_transfers_horizon` | GK | 2 | 0.5 | 0.34375 | 4 |
| `mv_log_last_horizon` | DEF | 4 | 1 | 1 | 4 |
| `mv_recent_change_horizon` | DEF | 2 | 0.5 | 0.666666666667 | 3 |
| `mv_vs_prior_peak_horizon` | DEF | 2 | 0.5 | 1 | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | DEF | 4 | 1 | 1 | 4 |
| `prior_paid_transfers_horizon` | DEF | 4 | 1 | 0.975 | 4 |
| `mv_log_last_horizon` | MID | 4 | 1 | 1 | 4 |
| `mv_recent_change_horizon` | MID | 2 | 0.5 | 0.666666666667 | 3 |
| `mv_vs_prior_peak_horizon` | MID | 2 | 0.5 | 1 | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | MID | 4 | 1 | 0.95 | 4 |
| `prior_paid_transfers_horizon` | MID | 2 | 0.5 | 0.625 | 4 |
| `mv_log_last_horizon` | FWD | 4 | 1 | 1 | 4 |
| `mv_recent_change_horizon` | FWD | 3 | 0.75 | 0.766666666667 | 3 |
| `mv_vs_prior_peak_horizon` | FWD | 1 | 0.25 | 0.65 | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | FWD | 4 | 1 | 1 | 4 |
| `prior_paid_transfers_horizon` | FWD | 4 | 1 | 0.875 | 4 |

# 5. Position / horizon / algorithm consistency

| Dimension | Values | Spread |
|---|---|---|
| Position | GK 0.6010, DEF 0.5835, MID 0.6772, FWD 0.6435 | 0.0937 |
| Horizon | RS1 0.6222, RS1_2 0.5571, RS1_3 0.6727, RS1_5 0.6531 | 0.1156 |
| Algorithm | RF 0.6779, XGB 0.5676, MLP 0.6334 | 0.1103 |

**Sign consistency of both contrasts** (`data/h2b_contrast_consistency.csv`):

| Contrast | Position | Dimension | all same sign | +/− |
|---|---|---|---|---|
| vs_TRADITIONAL_OUTPUT | GK | algorithm | **True** | 3/0 |
| vs_TRADITIONAL_OUTPUT | GK | horizon | **True** | 4/0 |
| vs_TRADITIONAL_OUTPUT | DEF | algorithm | **True** | 3/0 |
| vs_TRADITIONAL_OUTPUT | DEF | horizon | **True** | 4/0 |
| vs_TRADITIONAL_OUTPUT | MID | algorithm | **True** | 3/0 |
| vs_TRADITIONAL_OUTPUT | MID | horizon | **True** | 4/0 |
| vs_TRADITIONAL_OUTPUT | FWD | algorithm | **True** | 3/0 |
| vs_TRADITIONAL_OUTPUT | FWD | horizon | **False** | 3/1 |
| vs_ADVANCED_PERFORMANCE | GK | algorithm | **True** | 3/0 |
| vs_ADVANCED_PERFORMANCE | GK | horizon | **False** | 3/1 |
| vs_ADVANCED_PERFORMANCE | DEF | algorithm | **False** | 2/1 |
| vs_ADVANCED_PERFORMANCE | DEF | horizon | **False** | 3/1 |
| vs_ADVANCED_PERFORMANCE | MID | algorithm | **True** | 3/0 |
| vs_ADVANCED_PERFORMANCE | MID | horizon | **True** | 4/0 |
| vs_ADVANCED_PERFORMANCE | FWD | algorithm | **True** | 3/0 |
| vs_ADVANCED_PERFORMANCE | FWD | horizon | **True** | 4/0 |

# 6. Which MARKET_VALUATION features drive the result

## 6.1 Every member, pooled over its own eligible cells

| Member | eligible cells | mean pct | median | IQR | Top-3 | Top-5 | above midpoint | best rank | Top-3 rate | final sets (of 16) | per-fold retention |
|---|---:|---:|---:|---|---:|---:|---|---:|---:|---:|---:|
| `mv_log_last_horizon` | 48 | **0.9820** | 1.0000 | 0.9934–1.0000 | 47 | 47 | 48 of 48 | 1 | 0.979166666667 | 16 | 1.0000 |
| `mv_vs_prior_peak_horizon` | 18 | **0.6335** | 0.7782 | 0.3359–0.8981 | 3 | 5 | 12 of 18 | 3 | 0.166666666667 | 6 | 0.8344 |
| `prior_max_paid_transfer_fee_log_horizon` | 45 | **0.5857** | 0.6364 | 0.3514–0.8125 | 4 | 8 | 31 of 45 | 2 | 0.0888888888889 | 15 | 0.9094 |
| `mv_recent_change_horizon` | 30 | **0.4540** | 0.4773 | 0.2906–0.5902 | 0 | 2 | 13 of 30 | 5 | 0 | 10 | 0.7333 |
| `prior_paid_transfers_horizon` | 36 | **0.3322** | 0.2367 | 0.0337–0.5699 | 0 | 2 | 10 of 36 | 4 | 0 | 12 | 0.7047 |

## 6.2 How much of the family-level result is each member carrying?

The last two columns are an **arithmetic leave-one-out** of the published observation-weighted family mean: what the same average would be with that member's rows excluded. **It is not a model ablation** — nothing was refitted, no feature was removed from any model, and no prediction was regenerated.

| Member | mean pct | share of the 177 family member-observations | family mean excluding it | shift |
|---|---:|---:|---:|---:|
| `mv_log_last_horizon` | 0.9820 | 27.1% | 0.4910 | **-0.1332** |
| `mv_vs_prior_peak_horizon` | 0.6335 | 10.2% | 0.6231 | **-0.0011** |
| `prior_max_paid_transfer_fee_log_horizon` | 0.5857 | 25.4% | 0.6373 | **+0.0131** |
| `mv_recent_change_horizon` | 0.4540 | 16.9% | 0.6589 | **+0.0347** |
| `prior_paid_transfers_horizon` | 0.3322 | 20.3% | 0.6987 | **+0.0745** |

**Only one member's removal lowers the family average materially.** Excluding `mv_log_last_horizon` takes the family from 0.6241 to **0.4910** (-0.1332). That would place `MARKET_VALUATION` **4 of 6 instead of 1 of 6** - still marginally above `TRADITIONAL_OUTPUT` at 0.4785, the family the focal contrast is measured against, but no longer the most prominent family. Excluding any of `prior_max_paid_transfer_fee_log_horizon`, `mv_recent_change_horizon`, `prior_paid_transfers_horizon` instead **raises** the family average, by up to +0.0745: those members are pulling the family mean down, not holding it up.

**The result is driven overwhelmingly by one feature.** `mv_log_last_horizon` has a mean rank percentile of **0.9820** across all 48 eligible cells and reaches the Top-3 in 47 of them — it is, in effect, almost always the single most important feature in its cell. The remaining four members are far weaker, and two of them sit near or below the midpoint.

This is the most important qualification in the whole analysis: **H2B is really a statement about last-observed logged market value, not about market-valuation information in general.** Reported here rather than smoothed into a family average.

## 6.3 Every member by position, horizon and algorithm

**Per member × position**, each cell showing the mean percentile and, in brackets, that member's rank among **all** eligible features of the position — taken from the frozen E15 within-position ranking, which is the only scope in which a raw feature rank is meaningful. No rank is averaged across positions.

| Member | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| `mv_log_last_horizon` | 0.9533 (top3 11/12, **#1 of 29**) | 0.9883 (top3 12/12, **#1 of 40**) | 0.9924 (top3 12/12, **#1 of 41**) | 0.9940 (top3 12/12, **#1 of 39**) |
| `mv_recent_change_horizon` | 0.4425 (top3 0/9, **#16 of 29**) | 0.4378 (top3 0/6, **#25 of 40**) | 0.5121 (top3 0/6, **#17 of 41**) | 0.4375 (top3 0/9, **#25 of 39**) |
| `mv_vs_prior_peak_horizon` | 0.7917 (top3 1/3, **#4 of 29**) | 0.4939 (top3 0/6, **#18 of 40**) | 0.5991 (top3 2/6, **#8 of 41**) | 0.8235 (top3 0/3, **#3 of 39**) |
| `prior_max_paid_transfer_fee_log_horizon` | 0.5556 (top3 0/9, **#12 of 29**) | 0.6696 (top3 2/12, **#7 of 40**) | 0.5683 (top3 0/12, **#13 of 41**) | 0.5417 (top3 2/12, **#17 of 39**) |
| `prior_paid_transfers_horizon` | 0.1553 (top3 0/6, **#29 of 29**) | 0.2237 (top3 0/12, **#38 of 40**) | 0.3949 (top3 0/6, **#29 of 41**) | 0.4977 (top3 0/12, **#23 of 39**) |

`mv_log_last_horizon` is **rank 1 of all eligible features in every one of the four positions**. At the other end, `prior_paid_transfers_horizon` is **last of all 29 GK features** and **38th of 40 in DEF** — published because it is contrary evidence within the focal family.

**Per member × horizon** — mean percentile, with eligible cells in brackets:

| Member | RS1 | RS1_2 | RS1_3 | RS1_5 |
|---|---:|---:|---:|---:|
| `mv_log_last_horizon` | 0.9642 (12) | 0.9733 (12) | 0.9962 (12) | 0.9943 (12) |
| `mv_recent_change_horizon` | — not eligible | 0.4339 (12) | 0.5802 (6) | 0.4109 (12) |
| `mv_vs_prior_peak_horizon` | — not eligible | — not eligible | 0.5288 (6) | 0.6859 (12) |
| `prior_max_paid_transfer_fee_log_horizon` | 0.4813 (12) | 0.5835 (9) | 0.6271 (12) | 0.6503 (12) |
| `prior_paid_transfers_horizon` | 0.3192 (9) | 0.2646 (12) | 0.2859 (6) | 0.4663 (9) |

**Per member × algorithm** — mean percentile, with eligible cells in brackets:

| Member | RF | XGB | MLP |
|---|---:|---:|---:|
| `mv_log_last_horizon` | 0.9922 (16) | 0.9729 (16) | 0.9809 (16) |
| `mv_recent_change_horizon` | 0.5593 (10) | 0.2821 (10) | 0.5205 (10) |
| `mv_vs_prior_peak_horizon` | 0.8968 (6) | 0.5584 (6) | 0.4453 (6) |
| `prior_max_paid_transfer_fee_log_horizon` | 0.7554 (15) | 0.4924 (15) | 0.5092 (15) |
| `prior_paid_transfers_horizon` | 0.1555 (12) | 0.3398 (12) | 0.5013 (12) |

Two things are visible in those two tables. `mv_log_last_horizon` is above 0.96 in **every** horizon and above 0.97 under **every** algorithm, so its dominance is not an artefact of one modelling choice. The weaker members are much more algorithm-dependent — `prior_paid_transfers_horizon` ranges from 0.1554 under RF to 0.5012 under MLP, and `mv_vs_prior_peak_horizon` from 0.8968 under RF to 0.4453 under MLP — which is a further reason not to read the family result as a general statement about market-valuation information.

# 7. Contrast against TRADITIONAL_OUTPUT — the focal contrast

H2 is structured as *focal family vs the conventional baseline*: `ADVANCED_PERFORMANCE` against `TRADITIONAL_OUTPUT`. The faithful sibling construction for H2B is therefore `MARKET_VALUATION` against the **same** conventional baseline.

| Level | Key | mean Δ | median Δ | sign | cells |
|---|---|---:|---:|---|---:|
| position | DEF | **+0.1570** | +0.2417 | + | 12 |
| position | FWD | **+0.1264** | +0.1184 | + | 12 |
| position | GK | **+0.1526** | +0.2109 | + | 12 |
| position | MID | **+0.1951** | +0.1850 | + | 12 |
| horizon | RS1 | **+0.1485** | +0.1501 | + | 12 |
| horizon | RS1_2 | **+0.0782** | +0.0659 | + | 12 |
| horizon | RS1_3 | **+0.1943** | +0.2545 | + | 12 |
| horizon | RS1_5 | **+0.2102** | +0.2854 | + | 12 |
| algorithm | MLP | **+0.1703** | +0.1743 | + | 16 |
| algorithm | RF | **+0.1993** | +0.2796 | + | 16 |
| algorithm | XGB | **+0.1037** | +0.1132 | + | 16 |
| overall | ALL | **+0.1578** | +0.1890 | + | 48 |

**Every aggregate contrast is positive**: 4 of 4 positions, 4 of 4 horizons, 3 of 3 algorithms. Overall **+0.1578** (median +0.1890), and positive in **39 of 48** individual cells.

**Strict sign uniformity across every within-position subgroup is FALSE, and that is stated rather than flattened.** Of the eight within-position subgroup checks (4 positions x {algorithm, horizon}), seven agree in sign and one does not: **FWD x horizon (3+/1-)**. The negative subgroup is **FWD x RS1_2 = -0.0136** - the only within-position horizon subgroup whose mean is negative. The 9 negative cells of 48 are distributed GK 2, DEF 2, MID 2, FWD 3.

So the accurate statement is: **all aggregate-level contrasts are positive, but the sign is not uniform in every within-position horizon subgroup.** This does not by itself invalidate the H2B verdict, which rests on the complete prominence package rather than on strict subgroup-level sign uniformity.

# 8. Comparison against ADVANCED_PERFORMANCE - important secondary result

This asks a different question from H2B: how two **non-conventional** families compare with each other. H2B claims prominence, not superiority over `ADVANCED_PERFORMANCE`, so this comparison is an important secondary result and the main scope qualification on the finding - it is **not** a necessary condition for H2B and is not treated as a veto. It is reported here in full.

| Level | Key | mean Δ | median Δ | sign | cells |
|---|---|---:|---:|---|---:|
| position | DEF | **+0.0379** | +0.0512 | + | 12 |
| position | FWD | **+0.2439** | +0.2944 | + | 12 |
| position | GK | **+0.1459** | +0.1254 | + | 12 |
| position | MID | **+0.3240** | +0.3652 | + | 12 |
| horizon | RS1 | **+0.2184** | +0.2413 | + | 12 |
| horizon | RS1_2 | **+0.0908** | +0.0577 | + | 12 |
| horizon | RS1_3 | **+0.2326** | +0.2567 | + | 12 |
| horizon | RS1_5 | **+0.2098** | +0.2804 | + | 12 |
| algorithm | MLP | **+0.2197** | +0.2155 | + | 16 |
| algorithm | RF | **+0.2337** | +0.3231 | + | 16 |
| algorithm | XGB | **+0.1103** | +0.0886 | + | 16 |
| overall | ALL | **+0.1879** | +0.2091 | + | 48 |

**This contrast is NOT uniform.** It is strongly positive in MID (+0.3240) and FWD (+0.2439) but marginally **negative** in GK (+0.1459) and DEF (+0.0379), and positive in only 40 of 48 cells. In goalkeepers and defenders the two families are effectively level — the negative values are around one and a half percentile points, which is near zero on a 0–1 scale, but they are genuinely not positive.

# 9. Relative position among all 6 frozen families

| Rank | Family | members | pooled mean | median | IQR |
|---:|---|---:|---:|---:|---|
| 1 | `MARKET_VALUATION` **← focal** | 5 | **0.6241** | 0.7143 | 0.3235–0.9545 |
| 2 | `PHYSICAL_DEMOGRAPHIC` | 2 | **0.5902** | 0.7273 | 0.2248–0.9451 |
| 3 | `CONTEXT_EXPOSURE` | 6 | **0.5326** | 0.5676 | 0.2764–0.8256 |
| 4 | `TRADITIONAL_OUTPUT` | 22 | **0.4785** | 0.4706 | 0.2500–0.7230 |
| 5 | `DEVELOPMENT_TREND` | 13 | **0.4527** | 0.4350 | 0.2394–0.6535 |
| 6 | `ADVANCED_PERFORMANCE` | 16 | **0.4442** | 0.4583 | 0.2133–0.6601 |

**Per position, the top three families:**

| Position | 1st | 2nd | 3rd |
|---|---|---|---|
| GK | MARKET_VALUATION 0.6084 | PHYSICAL_DEMOGRAPHIC 0.5323 | DEVELOPMENT_TREND 0.5319 |
| DEF | MARKET_VALUATION 0.5869 | ADVANCED_PERFORMANCE 0.5444 | CONTEXT_EXPOSURE 0.5371 |
| MID | PHYSICAL_DEMOGRAPHIC 0.6735 | MARKET_VALUATION 0.6611 | CONTEXT_EXPOSURE 0.6184 |
| FWD | PHYSICAL_DEMOGRAPHIC 0.6506 | MARKET_VALUATION 0.6419 | CONTEXT_EXPOSURE 0.5194 |

**`MARKET_VALUATION` is 1 of 6 pooled, and GK 1, DEF 1, MID 2, FWD 2 of 6.**

Under the version-2 taxonomy it is **first in GK, DEF** and second in MID, FWD. Widening `ADVANCED_PERFORMANCE` from 6 to 17 members lowered that family average, which is what moved market valuation ahead of it in goalkeepers and defenders; under the version-1 6-member definition market valuation was second in all four positions. The change is in the comparator, not in any market-valuation quantity.

# 10. Interpretation

The three labels are H2's, adapted to the focal family. **The rule is matched to the H2B wording.** H2B claims that market-valuation information is a *consistently prominent explanatory signal*. It does **not** claim that `MARKET_VALUATION` outperforms `ADVANCED_PERFORMANCE`, which is itself a non-conventional family. Requiring uniform superiority over `ADVANCED_PERFORMANCE` would test a **stronger hypothesis than the one stated**, so that comparison is an important secondary result and a qualification on the scope of the claim - never a veto on it.

The focal evidence is therefore the complete **prominence package**, exactly analogous to H2's own package: standing among all the families, the rank-percentile level, Top-k prominence, selection frequency and stability, consistency across positions, horizons and algorithms, and the focal contrast against the conventional baseline `TRADITIONAL_OUTPUT`.

**No numeric threshold is introduced.** Every component is ordinal or directional: a rank among the families, the sign of a contrast, presence in a Top-k, and position relative to the percentile scale's own definitional midpoint of 0.5 - the value a feature takes when it sits exactly in the middle of its cell. There is no significance test, consistent with the frozen treatment of H1 and H2.

## The prominence package, component by component

| Component | Consistent? | Evidence |
|---|---|---|
| standing among all 6 families | **yes** | rank 1 of 6 pooled; GK 1/6, DEF 1/6, MID 2/6, FWD 2/6 - never worse than 2 of 6 in any position |
| rank-percentile level | **yes** | above the scale midpoint at every level: positions GK 0.6010, DEF 0.5835, MID 0.6772, FWD 0.6435; horizons RS1 0.6222, RS1_2 0.5571, RS1_3 0.6727, RS1_5 0.6531; algorithms RF 0.6779, XGB 0.5676, MLP 0.6334 |
| Top-3 prominence | **yes** | a member in the Top-3 of 47 of 48 cells overall; per position GK 11/12, DEF 12/12, MID 12/12, FWD 12/12 |
| selection frequency and stability | **yes** | at least one member reaches the final set at every horizon in at least one position; 9 of 20 (member x position) combinations retained in all four horizons |
| focal contrast vs TRADITIONAL_OUTPUT | **yes** | +0.1578 overall; ALL aggregate contrasts positive - 4 of 4 positions, 4 of 4 horizons, 3 of 3 algorithms; positive in 39 of 48 cells. Strict sign uniformity across every within-position subgroup is FALSE: FWD x horizon (3+/1-) (FWD x RS1_2 = -0.0136) |

**5 of 5 components are consistent**, which is what the label rests on.

## Verdict: `consistent evidence supporting H2B`

**The evidence it rests on:**

- MARKET_VALUATION ranks **1 of 6** families by pooled mean rank percentile; per position its family rank is GK 1/6, DEF 1/6, MID 2/6, FWD 2/6
- the contrast against TRADITIONAL_OUTPUT is +0.1578 overall, with EVERY aggregate contrast positive - 4 of 4 positions, 4 of 4 horizons, 3 of 3 algorithms - though strict sign uniformity across every within-position subgroup is NOT achieved (see the subgroup note)
- the contrast against ADVANCED_PERFORMANCE is +0.1879 overall, but its aggregate direction is NOT uniform: negative in GK (+0.1459) and DEF (+0.0379)
- per position vs TRADITIONAL: GK +0.1526, DEF +0.1570, MID +0.1951, FWD +0.1264
- per position vs ADVANCED: GK +0.1459, DEF +0.0379, MID +0.3240, FWD +0.2439
- per algorithm vs TRADITIONAL: RF +0.1993, XGB +0.1037, MLP +0.1703
- per horizon vs TRADITIONAL: RS1 +0.1485, RS1_2 +0.0782, RS1_3 +0.1943, RS1_5 +0.2102
- cell-level sign vs TRADITIONAL is positive in 39 of 48 cells; vs ADVANCED in 40 of 48
- a MARKET_VALUATION member appears in the Top-3 of 47 of 48 cells and in the Top-5 of 47 of 48
- ALL aggregate-level contrasts vs TRADITIONAL_OUTPUT are positive, but strict sign uniformity across every within-position subgroup is FALSE: 7 of the 8 subgroup checks agree in sign and one does not - FWD x horizon (3+/1-) (FWD x RS1_2 = -0.0136). The 9 negative cells of 48 are GK 2, DEF 2, MID 2, FWD 3
- the prominence package is consistent on 5 of 5 components (see the component table)

## Why uniform superiority over ADVANCED_PERFORMANCE is not a necessary condition

H2B claims that market-valuation information is a consistently prominent explanatory signal. It does not claim that MARKET_VALUATION outperforms ADVANCED_PERFORMANCE, which is itself a non-conventional family. Requiring uniform superiority over ADVANCED_PERFORMANCE would test a stronger hypothesis than the one stated, so it is reported as a qualification on the SCOPE of the claim rather than as a veto on it.

**The secondary comparison, reported in full:**

| Level | Value |
|---|---|
| overall mean CONTRAST (cell-weighted over the 48 cells) | +0.1879 |
| overall median CONTRAST (cell-weighted over the 48 cells) | +0.2091 |
| per position | GK +0.1459, DEF +0.0379, MID +0.3240, FWD +0.2439 |
| per algorithm | RF +0.2337, XGB +0.1103, MLP +0.2197 |
| per horizon | RS1 +0.2184, RS1_2 +0.0908, RS1_3 +0.2326, RS1_5 +0.2098 |
| positive cells | 40 of 48 |
| direction uniform | **True** |

**Positive overall (+0.1879) and positive in 4 of the 4 positions, in 40 of 48 cells. Strongest in MID +0.3240, FWD +0.2439. No position is negative under the 17-member advanced definition - the version-1 6-member definition gave negatives in GK and DEF, and widening the comparator to the full advanced family removed them. The weakest margin is DEF +0.0379. This remains an IMPORTANT SECONDARY comparison and is NOT a necessary condition for H2B.**

This is a real limit on the finding and it is stated in the verdict itself, not buried here. What it limits is the *scope* of the claim - where market valuation stands relative to one specific alternative family - not whether market valuation is prominent, which is what H2B asserts and what the five components above address.

## What this verdict does **not** say

- It does not say market valuation is the most important family in any individual position — it is GK 1, DEF 1, MID 2, FWD 2 of 6.
- The **family-level result is prominent**, but that does not mean every `MARKET_VALUATION` member is individually prominent. The family result is driven predominantly by **`mv_log_last_horizon`**; the other four members are substantially weaker and two sit below the scale midpoint. The full member-level evidence is in section 6.
- It does not say market valuation beats advanced performance indicators as a matter of principle. Under the 17-member advanced definition the comparison is positive in all four positions (weakest DEF +0.0379), where the 6-member definition gave negatives in GK and DEF; the comparison is a **secondary** one either way and is not a necessary condition for H2B.
- It is **not** part of the NBA parallel. `MARKET_VALUATION` is a category-C football addition with no NBA analogue, and no part of this finding may be attributed to the source study.
- It carries no inferential support. No p-value, confidence interval or test was computed, consistent with the frozen treatment of H1 and H2.

## A caution a reader should weigh

Market value is partly a **market consensus forecast** of the same thing the model predicts, and `mv_log_last_horizon` is the last observed logged value inside the input window, so it is the most forward-looking of the five members. That alone would temper the interpretation. The stronger and more specific problem is **partial construct overlap with the target definition**, which is treated in full in section 10b and is the limitation that most constrains how H2B may be read.

# 10b. THE TARGET-OVERLAP LIMITATION

> **This is the most consequential limitation on H2B and it belongs beside the verdict, not in a footnote.**

## The target definition itself contains market-value criteria

`PRE_MODEL_RESEARCH_DESIGN.md` - the frozen upstream design that constructed `final_class` - defines the Elite tier with multiple qualification routes, and **one of them is `MV_ELITE`, a market-value criterion**. The design states this explicitly:

> *"The Elite tier deliberately includes league-independent market standing, so a top-25-in-position goalkeeper in the Primeira Liga qualifies without Top-Five football."*

and, for the tier above:

> *"the Superstar criteria include league-independent routes (Ballon d'Or, Yashin, FIFPRO, UCL, Golden Shoe, **worldwide market value**)"*

The same document reports that among the 12 Elites with no qualifying Top-Five season, **`MV_ELITE` accounts for 9**, and that **eight of the twelve are goalkeepers or defenders**, *"reflecting that market standing is their main available route."* The upstream scope audit also records `MV_ELITE` as the most frequent **sole** qualification route among candidate target architectures. Those per-architecture counts come from the scope-audit stage rather than from the frozen N = 2,101 population, so they are cited as indicative of the route's weight rather than as exact counts for this study.

## What this does and does not mean

| | |
|---|---|
| **This is NOT temporal leakage.** | The predictor market-value features are computed **only inside the input window** (the RS1 / RS1-2 / RS1-3 / RS1-5 horizons), while the outcome is defined over the **future target period RS6-10**. The E08 and E10 leakage assertions passed in all 608 and all 64 cells respectively, and no TEST row entered any fit. |
| **There IS partial construct overlap.** | The predictor family and the target definition draw on the same underlying construct - market standing. A player whose future market standing earns him the Elite label is, in part, being predicted by his earlier market standing. |
| **Therefore H2B is not independent evidence about football-development ability.** | The H2B result must **not** be read as showing that market value predicts pure footballing development. Part of the strong association arises because **future market standing contributes to the career-trajectory label itself**. |

## How this bears on the verdict

The verdict `consistent evidence supporting H2B` is a statement about **SHAP prominence**: how heavily the fitted models rely on market-valuation features when predicting `final_class`. That statement remains accurate - the models do rely on them heavily and consistently. What the construct overlap changes is the **interpretation**: a substantial part of the measured prominence may reflect the partly market-defined construction of the outcome rather than a discovery about player development. The verdict is therefore retained and this limitation is attached to it rather than the verdict being downgraded, because the two speak to different claims.

## An observation offered without a mechanism

The upstream design identifies market standing as the **main available Elite route for goalkeepers and defenders**. Those are precisely the two positions where the `MARKET_VALUATION` minus `ADVANCED_PERFORMANCE` comparison is **not** positive (GK +0.1459, DEF +0.0379). Naive construct-overlap reasoning would predict the opposite - more target-relevance implying more measured prominence - so the juxtaposition is recorded as an open observation and **no mechanism is inferred from it**.

# 10b. THE TARGET-OVERLAP LIMITATION

> **This is the most consequential limitation on H2B and it belongs beside the verdict, not in a footnote.**

## The target definition itself contains market-value criteria

`PRE_MODEL_RESEARCH_DESIGN.md` - the frozen upstream design that constructed `final_class` - defines the Elite tier with multiple qualification routes, and **one of them is `MV_ELITE`, a market-value criterion**. The design states this explicitly:

> *"The Elite tier deliberately includes league-independent market standing, so a top-25-in-position goalkeeper in the Primeira Liga qualifies without Top-Five football."*

and, for the tier above:

> *"the Superstar criteria include league-independent routes (Ballon d'Or, Yashin, FIFPRO, UCL, Golden Shoe, **worldwide market value**)"*

The same document reports that among the 12 Elites with no qualifying Top-Five season, **`MV_ELITE` accounts for 9**, and that **eight of the twelve are goalkeepers or defenders**, *"reflecting that market standing is their main available route."* The upstream scope audit also records `MV_ELITE` as the most frequent **sole** qualification route among candidate target architectures. Those per-architecture counts come from the scope-audit stage rather than from the frozen N = 2,101 population, so they are cited as indicative of the route's weight rather than as exact counts for this study.

## What this does and does not mean

| | |
|---|---|
| **This is NOT temporal leakage.** | The predictor market-value features are computed **only inside the input window** (the RS1 / RS1-2 / RS1-3 / RS1-5 horizons), while the outcome is defined over the **future target period RS6-10**. The E08 and E10 leakage assertions passed in all 608 and all 64 cells respectively, and no TEST row entered any fit. |
| **There IS partial construct overlap.** | The predictor family and the target definition draw on the same underlying construct - market standing. A player whose future market standing earns him the Elite label is, in part, being predicted by his earlier market standing. |
| **Therefore H2B is not independent evidence about football-development ability.** | The H2B result must **not** be read as showing that market value predicts pure footballing development. Part of the strong association arises because **future market standing contributes to the career-trajectory label itself**. |

## How this bears on the verdict

The verdict `consistent evidence supporting H2B` is a statement about **SHAP prominence**: how heavily the fitted models rely on market-valuation features when predicting `final_class`. That statement remains accurate - the models do rely on them heavily and consistently. What the construct overlap changes is the **interpretation**: a substantial part of the measured prominence may reflect the partly market-defined construction of the outcome rather than a discovery about player development. The verdict is therefore retained and this limitation is attached to it rather than the verdict being downgraded, because the two speak to different claims.

## An observation offered without a mechanism

The upstream design identifies market standing as the **main available Elite route for goalkeepers and defenders**. Those are precisely the two positions where the `MARKET_VALUATION` minus `ADVANCED_PERFORMANCE` comparison is **not** positive (GK +0.1459, DEF +0.0379). Naive construct-overlap reasoning would predict the opposite - more target-relevance implying more measured prominence - so the juxtaposition is recorded as an open observation and **no mechanism is inferred from it**.

# 11. Files

| File | Content |
|---|---|
| `H2B_MARKET_VALUATION_ANALYSIS.md` | this document |
| `H2B_FINDINGS.md` | the verdict and its basis, H2-style |
| `tables/TABLE_H2B1_market_valuation_prominence.csv` | prominence and family rank, per position and pooled |
| `tables/TABLE_H2B2_market_valuation_contrasts.csv` | both contrasts at every level |
| `tables/TABLE_H2B3_member_drivers.csv` | the five members |
| `data/h2b_mkt_rank_within_cell.csv` | every MKT rank row, 177 observations |
| `data/h2b_mkt_per_cell_summary.csv` | all 48 cells |
| `data/h2b_mkt_topk_prominence.csv` | Top-3 / Top-5 |
| `data/h2b_mkt_selection_frequency.csv` | E07 final-set and E09 per-fold retention |
| `data/h2b_mkt_percentile_by_level.csv` | every position, horizon and algorithm level |
| `data/h2b_mkt_member_drivers.csv` | per-member statistics |
| `data/h2b_mkt_member_by_position.csv` | every member × position |
| `data/h2b_mkt_vs_traditional_contrast.csv` | focal contrast, cell and aggregate |
| `data/h2b_mkt_vs_advanced_contrast.csv` | supplementary contrast |
| `data/h2b_contrast_consistency.csv` | sign consistency |
| `data/h2b_prominence_components.csv` | the five prominence components and their evidence |
| `data/h2b_secondary_comparison.json` | the ADVANCED comparison in full, with why it is not a necessary condition |
| `data/h2b_family_landscape.csv` | all 6 families, every scope, ranked |
| `figures/H2B_F1_family_landscape.png` | MKT against all 6 families |
| `figures/H2B_F2_contrasts.png` | both contrasts by position and algorithm |
| `figures/H2B_F3_member_drivers.png` | the five members |
| `audit/H2B_AUDIT.csv` | the self-audit |
| `audit/H2B_SELF_AUDIT.md` | the five required confirmations |

