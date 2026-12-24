# H2 FINDINGS - NORMALIZED  (amended two-component H2, PLAN 17.6)

**H2:** advanced professional indicators, and information describing the player's development across the observed window, provide substantial explanatory value relative to traditional/basic professional statistics. A comparative reading of SHAP prominence (RF, XGB, MLP; Logistic Regression excluded, PLAN 17.2). No ablation is performed anywhere in this study.

## Verdict: Component A **mixed evidence**, Component D **mixed evidence** -> integrated **mixed evidence**

Integration by the frozen conjunction: both components consistent -> consistent evidence supporting H2; neither component prominent -> no evidence supporting H2; anything else -> mixed evidence.

### Component A - advanced-current information (ADVANCED_PERFORMANCE 17 vs TRADITIONAL_OUTPUT 22)

ADVANCED_PERFORMANCE is not prominent when pooled (mean percentile 0.435, below the 0.5 midpoint; TRADITIONAL_OUTPUT 0.482) and the pooled contrast is slightly negative (mean diff -0.029). But the direction varies materially across positions: the contrast favours ADVANCED_PERFORMANCE for GK (+0.116, same sign for all algorithms and horizons) and DEF (+0.051), and favours TRADITIONAL_OUTPUT for MID (-0.115) and FWD (-0.167), each uniform in sign across algorithms and horizons. This is the pre-specified 'mixed evidence' case (direction varies materially across positions). 'No evidence' was not chosen because the contrast does favour advanced indicators, consistently, in two of four positions; 'consistent' is excluded by the pooled prominence and the MID/FWD reversal.

### Component D - development across the observed window (16 features, four sub-domains)

Development across the window is not prominent when pooled (mean 0.445, median 0.464 over 240 member-observations) and the pooled contrast with TRADITIONAL_OUTPUT is slightly negative (-0.021). It is, however, partly prominent: 7 of 16 members sit at or above the midpoint, the market-value-development sub-domain is prominent (mean 0.562), professional development is close to it (0.475), and MID is at the midpoint (0.511). The contrast with TRADITIONAL_OUTPUT changes sign by position (GK +, MID +, DEF -, FWD -). Competition-tier development is clearly low (0.165) and role development below the midpoint (0.405). Neither 'consistently prominent' nor 'not prominent and not favoured' describes this, so the component is mixed. Absence at RS1 is structural, not weakness.

## Evidence published beside the verdict

| component | dimension | observed | reading |
|---|---|---|---|
| A | strength / prominence | ADV mean 0.435 median 0.429 (n members 17); TRAD mean 0.482 median 0.482 (n members 22) | ADV pooled mean below the 0.5 midpoint |
| A | contrast vs TRADITIONAL (overall) | mean_diff -0.029, median_diff -0.040, n_cells 48 | direction - |
| A | per-position contrast | GK +0.116; DEF +0.051; MID -0.115; FWD -0.167 | 2 of 4 positions positive |
| A | consistency (sign within position) | GK/algorithm same=True +3 -0; GK/horizon same=True +4 -0; DEF/algorithm same=False +2 -1; DEF/horizon same=False +3 -1; MID/algorithm same=True +0 -3; MID/horizon same=True +0 -4; FWD/algorithm same=True +0 -3; FWD/horizon same=True +0 -4 | 6 of 8 position x dimension groups uniform in sign |
| A | Top-3 per eligible member (pooled) | ADV 0.022 vs TRAD 0.043 | rate per eligible member |
| D | strength / prominence | pooled mean 0.445 median 0.464 over 240 member-observations | below the 0.5 midpoint |
| D | breadth (members prominent) | 7 of 16 eligible members prominent (0 never eligible) | per member |
| D | persistence (RS1_2, RS1_3, RS1_5) | RS1_2 mean 0.399 (14 members); RS1_3 mean 0.468 (14 members); RS1_5 mean 0.461 (15 members) | trend features cannot exist at RS1 - not read as weakness |
| D | consistency across positions / algorithms | GK 0.467; DEF 0.413; MID 0.511; FWD 0.397; RF 0.419; XGB 0.480; MLP 0.435 | 1 of 7 scopes at/above midpoint |
| D | contrast vs TRADITIONAL (overall) | mean_diff -0.021, n_cells 36 | direction -; per position GK +, DEF -, MID +, FWD - |
| D | sub-domain professional_development | 12 members, 36 cells, mean 0.475, median 0.486 | below the midpoint |
| D | sub-domain role_development | 1 members, 30 cells, mean 0.405, median 0.385 | below the midpoint |
| D | sub-domain market_value_development | 2 members, 36 cells, mean 0.562, median 0.569 | at/above the midpoint |
| D | sub-domain competition_tier_development | 1 members, 30 cells, mean 0.165, median 0.014 | below the midpoint |

### Family rank-percentile landscape (per member; eligible cells only)

| family | scope | mean | median | q25 | q75 | eligible members |
|---|---|---|---|---|---|---|
| TRADITIONAL_OUTPUT | GK | 0.378 | 0.307 | 0.151 | 0.625 | 5 |
| TRADITIONAL_OUTPUT | DEF | 0.454 | 0.412 | 0.200 | 0.704 | 11 |
| TRADITIONAL_OUTPUT | MID | 0.479 | 0.493 | 0.258 | 0.706 | 14 |
| TRADITIONAL_OUTPUT | FWD | 0.535 | 0.571 | 0.286 | 0.782 | 13 |
| TRADITIONAL_OUTPUT | ALL | 0.482 | 0.482 | 0.235 | 0.727 | 22 |
| ADVANCED_PERFORMANCE | GK | 0.491 | 0.500 | 0.314 | 0.706 | 7 |
| ADVANCED_PERFORMANCE | DEF | 0.503 | 0.500 | 0.316 | 0.698 | 10 |
| ADVANCED_PERFORMANCE | MID | 0.373 | 0.353 | 0.136 | 0.549 | 9 |
| ADVANCED_PERFORMANCE | FWD | 0.369 | 0.321 | 0.143 | 0.551 | 8 |
| ADVANCED_PERFORMANCE | ALL | 0.435 | 0.429 | 0.211 | 0.645 | 17 |
| DEVELOPMENT_TREND | GK | 0.530 | 0.531 | 0.371 | 0.728 | 5 |
| DEVELOPMENT_TREND | DEF | 0.417 | 0.419 | 0.226 | 0.613 | 6 |
| DEVELOPMENT_TREND | MID | 0.528 | 0.566 | 0.284 | 0.734 | 5 |
| DEVELOPMENT_TREND | FWD | 0.381 | 0.314 | 0.171 | 0.594 | 5 |
| DEVELOPMENT_TREND | ALL | 0.462 | 0.474 | 0.245 | 0.703 | 13 |
| CONTEXT_EXPOSURE | GK | 0.503 | 0.471 | 0.238 | 0.812 | 6 |
| CONTEXT_EXPOSURE | DEF | 0.545 | 0.600 | 0.270 | 0.829 | 6 |
| CONTEXT_EXPOSURE | MID | 0.588 | 0.647 | 0.289 | 0.909 | 6 |
| CONTEXT_EXPOSURE | FWD | 0.522 | 0.533 | 0.277 | 0.816 | 6 |
| CONTEXT_EXPOSURE | ALL | 0.536 | 0.581 | 0.267 | 0.829 | 6 |
| MARKET_VALUATION | GK | 0.600 | 0.667 | 0.333 | 0.920 | 5 |
| MARKET_VALUATION | DEF | 0.600 | 0.660 | 0.356 | 0.949 | 5 |
| MARKET_VALUATION | MID | 0.665 | 0.859 | 0.426 | 0.968 | 5 |
| MARKET_VALUATION | FWD | 0.640 | 0.686 | 0.398 | 0.969 | 5 |
| MARKET_VALUATION | ALL | 0.626 | 0.686 | 0.375 | 0.955 | 5 |
| PHYSICAL_DEMOGRAPHIC | GK | 0.556 | 0.653 | 0.198 | 0.889 | 2 |
| PHYSICAL_DEMOGRAPHIC | DEF | 0.541 | 0.706 | 0.084 | 0.969 | 2 |
| PHYSICAL_DEMOGRAPHIC | MID | 0.643 | 0.773 | 0.357 | 0.959 | 2 |
| PHYSICAL_DEMOGRAPHIC | FWD | 0.673 | 0.781 | 0.471 | 0.967 | 2 |
| PHYSICAL_DEMOGRAPHIC | ALL | 0.596 | 0.706 | 0.209 | 0.961 | 2 |

### Component A contrast (ADV - TRAD mean percentile), per position / horizon / algorithm / overall

| level | key | mean_diff | median_diff | sign | n_cells_used |
|---|---|---|---|---|---|
| position | GK | +0.1158 | +0.1062 | + | 12 |
| position | DEF | +0.0512 | +0.0390 | + | 12 |
| position | MID | -0.1150 | -0.1251 | - | 12 |
| position | FWD | -0.1666 | -0.1634 | - | 12 |
| horizon | RS1 | -0.0354 | -0.0217 | - | 12 |
| horizon | RS1_2 | -0.0442 | -0.0894 | - | 12 |
| horizon | RS1_3 | -0.0311 | -0.0029 | - | 12 |
| horizon | RS1_5 | -0.0039 | -0.0303 | - | 12 |
| algorithm | RF | -0.0328 | -0.0459 | - | 16 |
| algorithm | XGB | -0.0231 | -0.0553 | - | 16 |
| algorithm | MLP | -0.0301 | -0.0222 | - | 16 |
| overall | ALL | -0.0287 | -0.0401 | - | 48 |

### Top-3 / Top-5 per eligible member (pooled)

| family | k | cells with a member / eligible cells | rate per eligible member |
|---|---|---|---|
| TRADITIONAL_OUTPUT | 3 | 19/48 | 0.043 |
| TRADITIONAL_OUTPUT | 5 | 32/48 | 0.105 |
| ADVANCED_PERFORMANCE | 3 | 8/48 | 0.022 |
| ADVANCED_PERFORMANCE | 5 | 20/48 | 0.076 |
| DEVELOPMENT_TREND | 3 | 5/36 | 0.031 |
| DEVELOPMENT_TREND | 5 | 7/36 | 0.062 |
| CONTEXT_EXPOSURE | 3 | 27/48 | 0.132 |
| CONTEXT_EXPOSURE | 5 | 38/48 | 0.219 |
| MARKET_VALUATION | 3 | 47/48 | 0.305 |
| MARKET_VALUATION | 5 | 48/48 | 0.384 |
| PHYSICAL_DEMOGRAPHIC | 3 | 28/48 | 0.322 |
| PHYSICAL_DEMOGRAPHIC | 5 | 37/48 | 0.425 |

### Selection frequency (pooled; a family dropped before SHAP is visible here)

| family | fraction of eligible candidates retained | E09 per-fold retention |
|---|---|---|
| TRADITIONAL_OUTPUT | 0.907 | 0.899 |
| ADVANCED_PERFORMANCE | 0.904 | 0.867 |
| DEVELOPMENT_TREND | 0.857 | 0.855 |
| CONTEXT_EXPOSURE | 0.830 | 0.819 |
| MARKET_VALUATION | 0.868 | 0.850 |
| PHYSICAL_DEMOGRAPHIC | 0.906 | 0.868 |

### Component D sub-domains (reported separately)

| sub-domain | members | cells | mean percentile | median percentile |
|---|---|---|---|---|
| professional_development | 12 | 36 | 0.475 | 0.486 |
| role_development | 1 | 30 | 0.405 | 0.385 |
| market_value_development | 2 | 36 | 0.562 | 0.569 |
| competition_tier_development | 1 | 30 | 0.165 | 0.014 |

Sub-domains: professional_development (12 trend_* features), role_development (minutes_share_trend_horizon), market_value_development (mv_recent_change_horizon, mv_vs_prior_peak_horizon), competition_tier_development (tier_direction_horizon).

### Component D members

| feature | sub-domain | eligible cells | mean | median | prominent |
|---|---|---|---|---|---|
| trend_aerial_won_pct | professional_development | 6 | 0.49142691078174944 | 0.554054054054054 | no |
| trend_avg_long_pass_length | professional_development | 9 | 0.4924074074074074 | 0.56 | no |
| trend_clean_sheet_rate | professional_development | 6 | 0.7569444444444445 | 0.7708333333333333 | yes |
| trend_defensive_duels_won_pct | professional_development | 9 | 0.2963092124382447 | 0.29729729729729726 | no |
| trend_dribbles | professional_development | 9 | 0.5852065826330531 | 0.59375 | yes |
| trend_exits | professional_development | 6 | 0.4975 | 0.4583333333333333 | no |
| trend_padj_interceptions | professional_development | 15 | 0.4954715472202738 | 0.5135135135135135 | no |
| trend_progressive_passes | professional_development | 18 | 0.5217534493875251 | 0.5928509154315607 | yes |
| trend_save_rate | professional_development | 6 | 0.5280555555555555 | 0.4583333333333333 | yes |
| trend_touches_in_box | professional_development | 9 | 0.33240546218487393 | 0.3142857142857143 | no |
| trend_xa | professional_development | 24 | 0.3540269094835658 | 0.31339285714285714 | no |
| trend_xg | professional_development | 15 | 0.5610492048882141 | 0.6216216216216216 | yes |
| minutes_share_trend_horizon | role_development | 30 | 0.40538501028671303 | 0.3848684210526316 | no |
| mv_recent_change_horizon | market_value_development | 30 | 0.5066235984329338 | 0.5364583333333334 | yes |
| mv_vs_prior_peak_horizon | market_value_development | 18 | 0.6540529251055568 | 0.7505791505791506 | yes |
| tier_direction_horizon | competition_tier_development | 30 | 0.16487770017917075 | 0.013513513513513487 | no |

### Component D vs TRADITIONAL_OUTPUT (where both are eligible: RS1_2, RS1_3, RS1_5)

| level | key | mean_diff | sign | n_cells_used |
|---|---|---|---|---|
| position | GK | +0.0860 | + | 9 |
| position | DEF | -0.0572 | - | 9 |
| position | MID | +0.0407 | + | 9 |
| position | FWD | -0.1546 | - | 9 |
| horizon | RS1_2 | -0.0811 | - | 12 |
| horizon | RS1_3 | +0.0094 | + | 12 |
| horizon | RS1_5 | +0.0078 | + | 12 |
| algorithm | RF | -0.0466 | - | 12 |
| algorithm | XGB | +0.0299 | + | 12 |
| algorithm | MLP | -0.0471 | - | 12 |
| overall | ALL | -0.0213 | - | 36 |

Notes: trend features cannot exist at RS1 (a single season has no trend), so Component D is eligible only at RS1_2, RS1_3 and RS1_5; absence at RS1 is not read as weakness. Three Component D members keep their own family labels (two MARKET_VALUATION, one CONTEXT_EXPOSURE) in every family statistic. 'Prominent' means at or above the midpoint (0.5) of the rank-percentile scale - a property of the scale, not a chosen cut-point. A negative or non-supported result is a FINDING (PLAN 22.2).
