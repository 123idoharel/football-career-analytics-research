# H2B - MARKET-VALUATION PROMINENCE: FULL ANALYSIS (NORMALIZED)

**H2B (declared extension, PLAN 23):** Market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory.

H2B is a sibling of H2/E15 with E15's rules unchanged; only the focal family differs. MARKET_VALUATION is a category-C football adaptation with no NBA analogue, so no H2B claim is attributed to the source study. Nothing was refitted, re-predicted or re-SHAP'd, TEST was never opened, and no p-value, no confidence interval and no significance test is computed.

## Verdict: **consistent evidence supporting H2B**

**Target-overlap limitation (mandatory; full discussion in H2B_MARKET_VALUATION_ANALYSIS.md, section 'The target-overlap limitation').** The target itself contains market-value criteria: the frozen upstream design that constructed final_class (PRE_MODEL_RESEARCH_DESIGN) defines the Elite tier with several qualification routes, one of which is a market-value route (MV_ELITE), and the Superstar criteria include league-independent routes including worldwide market value. There is therefore PARTIAL CONSTRUCT OVERLAP between the predictor family and the outcome. This is NOT temporal leakage - no future information enters the features - but H2B is NOT independent evidence that market value predicts pure football-development ability. Second caution: market value is partly a market consensus FORECAST of the same thing the model predicts, and mv_log_last_horizon is the last observed logged value inside the input window.

Prominence package: 5 of 5 components consistent.

| component | consistent | evidence |
|---|---|---|
| standing among all 6 families | yes | pooled family_rank_by_mean 1 of 6; per position GK 1, DEF 1, MID 1, FWD 2; top three pooled ['MARKET_VALUATION', 'PHYSICAL_DEMOGRAPHIC', 'CONTEXT_EXPOSURE'] |
| rank-percentile level | yes | mean_observation_weighted 0.6263, mean_cell_weighted 0.6287, median 0.6857, q25 0.3750, q75 0.9545; 114 of 177 member-observations at/above the 0.5 midpoint; per position GK 0.598, DEF 0.602, MID 0.678, FWD 0.636 |
| Top-3 prominence | yes | Top-3: ALL cells 47/48 rate/member 0.305, GK cells 11/12 rate/member 0.308, DEF cells 12/12 rate/member 0.292, MID cells 12/12 rate/member 0.333, FWD cells 12/12 rate/member 0.292 |
| selection frequency and stability | yes | frac horizons retained per position (mean over members) GK 0.650, DEF 0.800, MID 0.700, FWD 0.800; E09 per-fold retention GK 0.710, DEF 0.928, MID 0.848, FWD 0.858 |
| focal contrast vs TRADITIONAL_OUTPUT | yes | overall mean_diff +0.1678 median +0.1909 over 48 cells; per position GK +0.224, DEF +0.149, MID +0.197, FWD +0.101; agg_all_positive True; strict_subgroup_uniform False |

### Reasoning

All five prominence components point the same way. (1) Standing: MARKET_VALUATION is the top-ranked of the six families pooled and in GK, DEF and MID, and second in FWD. (2) Level: mean rank percentile 0.626 (observation-weighted; 0.629 cell-weighted), median 0.686, 114 of 177 member-observations at or above the 0.5 midpoint, and every position above the midpoint (GK 0.598 to MID 0.678). (3) Top-3: a market-valuation member is in the Top-3 in 47 of 48 cells and in every cell for DEF, MID and FWD (GK 11 of 12). (4) Selection: members are retained in most horizons in every position (0.65 to 0.80) and stably across E09 folds (0.71 to 0.93); GK is the lowest on both, which is recorded but remains well over half the time. (5) Contrast vs TRADITIONAL_OUTPUT: positive overall (mean +0.168, median +0.191 over 48 cells) and in every position (GK +0.224, DEF +0.149, MID +0.197, FWD +0.101), and every aggregate level is positive. Strict-subgroup uniformity does not hold: within DEF one algorithm (XGB) has a negative contrast; this exception is recorded, and cell-level negatives (9 of 48) are published in h2b_mkt_vs_traditional_contrast.csv. 5 of 5 components consistent -> the label follows by H2's own logic. Secondary comparison (not a necessary condition): MARKET_VALUATION also exceeds ADVANCED_PERFORMANCE overall (+0.197, 41 of 48 cells) and in all four positions, though not uniformly within GK. The verdict is about prominence only and is bounded by the mandatory target-overlap limitation: the target itself contains market-value criteria, so prominence partly reflects that overlap and is not evidence of independent predictive value.

### Secondary comparison vs ADVANCED_PERFORMANCE (scope qualification, beside the verdict)

MARKET_VALUATION vs ADVANCED_PERFORMANCE: overall mean_diff +0.1965 (median +0.1925), 41 of 48 cells positive; positive in all four positions. Not a necessary condition for the H2B label.

Per position: GK +0.1083 (+); DEF +0.0979 (+); MID +0.3121 (+); FWD +0.2677 (+). Positive cells 41/48; direction uniform False. Uniform superiority over ADVANCED_PERFORMANCE is not a necessary condition for the H2B label, because it does not follow from the H2B wording.

### Consistency (kept separate)

- agg_all_positive (every aggregate-level focal contrast positive): **True**
- strict_subgroup_uniform (every within-position subgroup positive as well): **False**
- subgroup_exceptions: ['DEF algorithm=XGB: -']

## Rank-percentile behaviour

Over 177 eligible member-observations: mean_observation_weighted 0.6263, median 0.6857, q25 0.3750, q75 0.9545; 114 at or above the 0.5 midpoint (a definitional property of the scale, not a chosen cut-point). mean_cell_weighted over the 48 per-cell family means: 0.6287.

| level | key | mean percentile (over cell means) | median | n cells |
|---|---|---|---|---|
| overall | ALL | 0.6287 | 0.6240 | 48 |
| position | GK | 0.5983 | 0.6187 | 12 |
| position | DEF | 0.6017 | 0.5926 | 12 |
| position | MID | 0.6784 | 0.6988 | 12 |
| position | FWD | 0.6362 | 0.6176 | 12 |
| horizon | RS1 | 0.6200 | 0.5326 | 12 |
| horizon | RS1_2 | 0.5832 | 0.6055 | 12 |
| horizon | RS1_3 | 0.6805 | 0.6393 | 12 |
| horizon | RS1_5 | 0.6310 | 0.6507 | 12 |
| algorithm | RF | 0.6818 | 0.6954 | 16 |
| algorithm | XGB | 0.5845 | 0.5563 | 16 |
| algorithm | MLP | 0.6196 | 0.6240 | 16 |

## Standing among all six families

MARKET_VALUATION family_rank_by_mean: ALL 1, GK 1, DEF 1, MID 1, FWD 2.
Top three families per scope: ALL: MARKET_VALUATION, PHYSICAL_DEMOGRAPHIC, CONTEXT_EXPOSURE; GK: MARKET_VALUATION, PHYSICAL_DEMOGRAPHIC, DEVELOPMENT_TREND; DEF: MARKET_VALUATION, CONTEXT_EXPOSURE, PHYSICAL_DEMOGRAPHIC; MID: MARKET_VALUATION, PHYSICAL_DEMOGRAPHIC, CONTEXT_EXPOSURE; FWD: PHYSICAL_DEMOGRAPHIC, MARKET_VALUATION, TRADITIONAL_OUTPUT.

## Top-3 / Top-5 prominence (cell-level frequency AND per-eligible-member rate)

| k | scope | cells with a member / eligible | hits / member slots | rate per member |
|---|---|---|---|---|
| 3 | ALL | 47/48 | 54/177 | 0.305 |
| 3 | GK | 11/12 | 12/39 | 0.308 |
| 3 | DEF | 12/12 | 14/48 | 0.292 |
| 3 | MID | 12/12 | 14/42 | 0.333 |
| 3 | FWD | 12/12 | 14/48 | 0.292 |
| 5 | ALL | 48/48 | 68/177 | 0.384 |
| 5 | GK | 12/12 | 16/39 | 0.410 |
| 5 | DEF | 12/12 | 17/48 | 0.354 |
| 5 | MID | 12/12 | 19/42 | 0.452 |
| 5 | FWD | 12/12 | 16/48 | 0.333 |

## Selection frequency and stability

| position | feature | horizons in final set | E09 per-fold retention |
|---|---|---|---|
| GK | mv_log_last_horizon | 4/4 | 1.000 |
| GK | mv_recent_change_horizon | 3/4 | 0.833 |
| GK | mv_vs_prior_peak_horizon | 1/4 | 0.688 |
| GK | prior_paid_transfers_horizon | 2/4 | 0.344 |
| GK | prior_max_paid_transfer_fee_log_horizon | 3/4 | 0.688 |
| DEF | mv_log_last_horizon | 4/4 | 1.000 |
| DEF | mv_recent_change_horizon | 2/4 | 0.667 |
| DEF | mv_vs_prior_peak_horizon | 2/4 | 1.000 |
| DEF | prior_paid_transfers_horizon | 4/4 | 0.975 |
| DEF | prior_max_paid_transfer_fee_log_horizon | 4/4 | 1.000 |
| MID | mv_log_last_horizon | 4/4 | 1.000 |
| MID | mv_recent_change_horizon | 2/4 | 0.667 |
| MID | mv_vs_prior_peak_horizon | 2/4 | 1.000 |
| MID | prior_paid_transfers_horizon | 2/4 | 0.625 |
| MID | prior_max_paid_transfer_fee_log_horizon | 4/4 | 0.950 |
| FWD | mv_log_last_horizon | 4/4 | 1.000 |
| FWD | mv_recent_change_horizon | 3/4 | 0.767 |
| FWD | mv_vs_prior_peak_horizon | 1/4 | 0.650 |
| FWD | prior_paid_transfers_horizon | 4/4 | 0.875 |
| FWD | prior_max_paid_transfer_fee_log_horizon | 4/4 | 1.000 |

## Focal contrast vs TRADITIONAL_OUTPUT

Overall mean of per-cell differences +0.1678, median +0.1909, over 48 cells (both families present in every cell).

| level | key | mean_diff | median_diff | sign | n_cells |
|---|---|---|---|---|---|
| position | GK | +0.2241 | +0.2357 | + | 12 |
| position | DEF | +0.1491 | +0.1849 | + | 12 |
| position | MID | +0.1971 | +0.2274 | + | 12 |
| position | FWD | +0.1010 | +0.0551 | + | 12 |
| horizon | RS1 | +0.1742 | +0.2167 | + | 12 |
| horizon | RS1_2 | +0.0990 | +0.0874 | + | 12 |
| horizon | RS1_3 | +0.2238 | +0.1807 | + | 12 |
| horizon | RS1_5 | +0.1742 | +0.2028 | + | 12 |
| algorithm | RF | +0.2100 | +0.2198 | + | 16 |
| algorithm | XGB | +0.1273 | +0.0551 | + | 16 |
| algorithm | MLP | +0.1661 | +0.1849 | + | 16 |
| overall | ALL | +0.1678 | +0.1909 | + | 48 |

## Member-level analysis (all five members, including any that weaken H2B)

| member | eligible cells | mean percentile | in Top-3 | share of family obs | leave-one-out family mean | shift |
|---|---|---|---|---|---|---|
| mv_log_last_horizon | 48 | 0.9818 | 47 | 0.271 | 0.4940 | +0.1323 |
| mv_recent_change_horizon | 30 | 0.5066 | 1 | 0.169 | 0.6507 | -0.0244 |
| mv_vs_prior_peak_horizon | 18 | 0.6541 | 4 | 0.102 | 0.6231 | +0.0031 |
| prior_paid_transfers_horizon | 36 | 0.3229 | 0 | 0.203 | 0.7037 | -0.0774 |
| prior_max_paid_transfer_fee_log_horizon | 45 | 0.5584 | 2 | 0.254 | 0.6494 | -0.0231 |

The leave-one-out is ARITHMETIC (the family mean over the remaining members' existing percentiles), not an ablation: no model is refitted and no feature is removed from any pipeline.

## The target-overlap limitation

What it is: the outcome final_class was constructed by the frozen upstream design (PRE_MODEL_RESEARCH_DESIGN) with an Elite tier reachable through several routes, one of them a market-value route (MV_ELITE), and Superstar criteria that include league-independent routes including worldwide market value. Market value therefore appears on both sides: in the predictor family and in the definition of the target. This is partial construct overlap.

What it does NOT mean: it is not temporal leakage. Every market-value feature is observed inside the input window; no future information enters the features, and the frozen split and pipeline guarantees are unaffected.

What it DOES mean: a high SHAP prominence of MARKET_VALUATION partly reflects that market value is one of the criteria that define the classes. H2B is therefore not independent evidence that market value predicts pure football-development ability. In addition, market value is partly a market consensus forecast of the same career outcome the model predicts, and mv_log_last_horizon is the last observed logged value inside the input window.

How it bears on the verdict: the label ('consistent evidence supporting H2B') describes how prominent market-valuation information is in the models' explanations; it is read as prominence of a signal that is partly constitutive of the target, not as evidence of an independent developmental mechanism.

No p-value, no confidence interval and no significance test is computed anywhere in H2B; no numeric threshold is introduced.
