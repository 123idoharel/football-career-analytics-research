# H2B FINDINGS - NORMALIZED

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

### The two named means

- mean_observation_weighted (over all 177 eligible cell x member observations): 0.6263
- mean_cell_weighted (over the 48 per-cell family means): 0.6287
Neither is 'the overall mean'; they are different aggregations, not competing estimates.
