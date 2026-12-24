# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `19655` |
| player | Fernandinho |
| position | MID |
| horizon | RS1_2 |
| algorithm | RF |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.295597515754 |
| p(Elite) | 0.186916366784 |
| p(Superstar) | 0.517486117462 |
| SHAP drivers | `mv_log_last_horizon(-0.107614); prior_max_paid_transfer_fee_log_horizon(-0.0602106); tier1_minutes_share_horizon(-0.0578177)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 30.157426 |
| `height_cm` | 179 |
| `minutes_share_horizon` | 0.859064 |
| `mv_log_last_horizon` | 16.705882 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.50439 |
| `inj_days_out_horizon` | 18 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 59.3479867257 |
| `Accurate passes, %` | 89.059528484 |
| `Progressive passes per 90` | 12.2818260722 |
| `Long passes per 90` | 4.04289823009 |
| `Accurate long passes, %` | 58.7094606978 |
| `Passes to penalty area per 90` | 2.29536078965 |
| `xA per 90` | 0.0600714771954 |
| `Assists per 90` | 0.03 |
| `Smart passes per 90` | 1.65424948945 |
| `Dribbles per 90` | 1.76303437713 |
| `Successful dribbles, %` | 54.7744362566 |
| `Progressive runs per 90` | 0.796465282505 |
| `xG per 90` | 0.06 |
| `Non-penalty goals per 90` | 0.06 |
| `Shots per 90` | 0.945393124575 |
| `Defensive duels per 90` | 8.80938904016 |
| `Defensive duels won, %` | 61.9104831913 |
| `PAdj Interceptions` | 8.35943498979 |
| `PAdj Sliding tackles` | 0.905321647379 |
| `Aerial duels per 90` | 3.62689414568 |
| `Aerial duels won, %` | 50.6318787911 |
| `Yellow cards per 90` | 0.18453539823 |
| `trend_progressive_passes` | 1.91 |
| `trend_xa` | 0.02 |
| `trend_xg` | 6.93889390391e-18 |
| `minutes_share_trend_horizon` | 0.0122807017544 |
| `mv_recent_change_horizon` | -0.441832752279 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

