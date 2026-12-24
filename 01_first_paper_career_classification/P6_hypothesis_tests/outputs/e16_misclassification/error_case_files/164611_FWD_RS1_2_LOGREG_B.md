# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `164611` |
| player | Paco Alcácer |
| position | FWD |
| horizon | RS1_2 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.344288955775 |
| p(Elite) | 0.188843077148 |
| p(Superstar) | 0.466867967077 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (33 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.83436 |
| `minutes_share_horizon` | 0.51769 |
| `minutes_per_appearance_horizon` | 64.3818 |
| `mv_log_last_horizon` | 16.705882 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.216708 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.432530358656 |
| `xG per 90` | 0.472987856538 |
| `Shots per 90` | 2.08149392827 |
| `Shots on target, %` | 52.4435958956 |
| `Touches in box per 90` | 3.50649251624 |
| `Offensive duels per 90` | 4.72408641627 |
| `xA per 90` | 0.157012143462 |
| `Assists per 90` | 0.201493928269 |
| `Passes to penalty area per 90` | 1.42460321943 |
| `Crosses per 90` | 0.614298220842 |
| `Dribbles per 90` | 1.11807963852 |
| `Successful dribbles, %` | 34.0928070884 |
| `Progressive runs per 90` | 0.175975713075 |
| `Aerial duels per 90` | 3.07512284665 |
| `Aerial duels won, %` | 21.4893274871 |
| `Passes per 90` | 15.8863089523 |
| `Accurate passes, %` | 78.5569184594 |
| `Defensive duels per 90` | 2.25972606608 |
| `PAdj Interceptions` | 2.23042643321 |
| `Fouls suffered per 90` | 0.508201073143 |
| `trend_touches_in_box` | 1.61 |
| `trend_xa` | 0.06 |
| `trend_dribbles` | -0.43 |
| `minutes_share_trend_horizon` | -0.448245614035 |
| `mv_recent_change_horizon` | -0.328504066972 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

