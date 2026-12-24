# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `397869` |
| player | F. Valverde |
| position | MID |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.189582765102 |
| p(Elite) | 0.674203634262 |
| p(Superstar) | 0.136213615537 |
| SHAP drivers | `mv_log_last_horizon(+0.140964); trend_progressive_passes(-0.0528512); age_at_first_observed_rs(-0.0269363)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.94319 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.395127 |
| `minutes_per_appearance_horizon` | 55.5342 |
| `weakest_season_minutes_share_horizon` | 0.204386 |
| `mv_log_last_horizon` | 17.804495 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.424949 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 44.1767858905 |
| `Accurate passes, %` | 87.5390362549 |
| `Progressive passes per 90` | 5.99594474593 |
| `Long passes per 90` | 2.91031573754 |
| `Accurate long passes, %` | 70.2251606402 |
| `Passes to penalty area per 90` | 1.64138875185 |
| `Crosses per 90` | 0.911753823384 |
| `xA per 90` | 0.0604144055254 |
| `Assists per 90` | 0.0909324124322 |
| `Smart passes per 90` | 0.665740009867 |
| `Dribbles per 90` | 1.92860631475 |
| `Successful dribbles, %` | 44.8266227072 |
| `Progressive runs per 90` | 1.68934632462 |
| `xG per 90` | 0.0712752836704 |
| `Non-penalty goals per 90` | 0.0454662062161 |
| `Shots per 90` | 0.954681795757 |
| `Defensive duels per 90` | 5.01424272324 |
| `Defensive duels won, %` | 49.9986239493 |
| `PAdj Interceptions` | 5.32028613715 |
| `PAdj Sliding tackles` | 0.698122841638 |
| `Aerial duels per 90` | 1.97378885052 |
| `Aerial duels won, %` | 58.4326563972 |
| `Yellow cards per 90` | 0.109866798224 |
| `trend_progressive_passes` | -1.75 |
| `trend_xa` | 0.08 |
| `trend_xg` | 0.005 |
| `trend_padj_interceptions` | -1.4 |
| `minutes_share_trend_horizon` | 0.305555555556 |
| `mv_vs_prior_peak_horizon` | 0.99325177301 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

