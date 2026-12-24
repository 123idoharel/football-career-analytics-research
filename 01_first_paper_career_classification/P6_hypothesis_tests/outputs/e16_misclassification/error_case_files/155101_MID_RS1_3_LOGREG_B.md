# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `155101` |
| player | D. Praet |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.199393427637 |
| p(Elite) | 0.388632401743 |
| p(Superstar) | 0.41197417062 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.132786 |
| `height_cm` | 181 |
| `minutes_share_horizon` | 0.757212 |
| `minutes_per_appearance_horizon` | 79.2755 |
| `weakest_season_minutes_share_horizon` | 0.559064 |
| `mv_log_last_horizon` | 16.993564 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.894952 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 45.9200913889 |
| `Accurate passes, %` | 84.2572902359 |
| `Progressive passes per 90` | 6.7186330287 |
| `Long passes per 90` | 2.52888917493 |
| `Accurate long passes, %` | 54.1313856102 |
| `Passes to penalty area per 90` | 2.87317930236 |
| `Crosses per 90` | 2.83829321663 |
| `xA per 90` | 0.0960303771399 |
| `Assists per 90` | 0.0837405071438 |
| `Smart passes per 90` | 0.973631097953 |
| `Dribbles per 90` | 4.33133350496 |
| `Successful dribbles, %` | 54.8142138292 |
| `Progressive runs per 90` | 1.58797142489 |
| `xG per 90` | 0.0809679495431 |
| `Non-penalty goals per 90` | 0.04678465697 |
| `Shots per 90` | 1.15016475737 |
| `Defensive duels per 90` | 6.36004505084 |
| `Defensive duels won, %` | 61.1994181095 |
| `PAdj Interceptions` | 5.90619513451 |
| `PAdj Sliding tackles` | 1.75217917364 |
| `Aerial duels per 90` | 2.06356287811 |
| `Aerial duels won, %` | 33.1411552899 |
| `Yellow cards per 90` | 0.164537263483 |
| `trend_progressive_passes` | 0.82 |
| `trend_xa` | 0.035 |
| `trend_xg` | -0.02 |
| `trend_padj_interceptions` | -1.19 |
| `minutes_share_trend_horizon` | 0.211549707602 |
| `mv_vs_prior_peak_horizon` | -0.0408219945203 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

