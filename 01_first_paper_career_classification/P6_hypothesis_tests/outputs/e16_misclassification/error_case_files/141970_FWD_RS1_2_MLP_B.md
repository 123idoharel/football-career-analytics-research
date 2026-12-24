# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `141970` |
| player | Lucas Moura |
| position | FWD |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.00291386526078 |
| p(Elite) | 0.0135975405574 |
| p(Superstar) | 0.983488619328 |
| SHAP drivers | `mv_log_last_horizon(-0.296988); Passes per 90(-0.248306); Passes to penalty area per 90(+0.0816958)` |

## Feature values, that dataset's final selected set (33 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.880219 |
| `minutes_share_horizon` | 0.719737 |
| `minutes_per_appearance_horizon` | 67.4384 |
| `mv_log_last_horizon` | 17.453097 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.50439 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.350863294739 |
| `xG per 90` | 0.359827341052 |
| `Shots per 90` | 2.30120861263 |
| `Shots on target, %` | 46.0319604903 |
| `Touches in box per 90` | 2.8669855779 |
| `Offensive duels per 90` | 15.5241803778 |
| `xA per 90` | 0.204913670526 |
| `Assists per 90` | 0.125258988422 |
| `Passes to penalty area per 90` | 3.67431647369 |
| `Crosses per 90` | 2.37440991265 |
| `Dribbles per 90` | 8.28074141783 |
| `Successful dribbles, %` | 52.759888601 |
| `Progressive runs per 90` | 2.04741011578 |
| `Aerial duels per 90` | 2.53956124314 |
| `Aerial duels won, %` | 46.0401521805 |
| `Passes per 90` | 44.1320719074 |
| `Accurate passes, %` | 84.543932479 |
| `Defensive duels per 90` | 4.82982734105 |
| `PAdj Interceptions` | 3.92984156002 |
| `Fouls suffered per 90` | 1.64817997156 |
| `trend_touches_in_box` | 0.23 |
| `trend_xa` | -0.01 |
| `trend_dribbles` | -2.81 |
| `minutes_share_trend_horizon` | 0.0248538011696 |
| `mv_recent_change_horizon` | 0.082238098237 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

