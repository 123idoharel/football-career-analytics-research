# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `459986` |
| player | João Félix |
| position | FWD |
| horizon | RS1 |
| algorithm | RF |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.2074744557 |
| p(Elite) | 0.205381653108 |
| p(Superstar) | 0.587143891192 |
| SHAP drivers | `mv_log_last_horizon(-0.174151); Shots per 90(-0.0652648); tier1_minutes_share_horizon(+0.0531355)` |

## Feature values, that dataset's final selected set (29 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.639288 |
| `height_cm` | 181 |
| `minutes_share_horizon` | 0.592484 |
| `minutes_per_appearance_horizon` | 69.7308 |
| `mv_log_last_horizon` | 18.064006 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 27 |
| `tier1_minutes_share_horizon` | 0 |
| `Non-penalty goals per 90` | 0.74 |
| `xG per 90` | 0.53 |
| `Shots per 90` | 3.18 |
| `Shots on target, %` | 43.75 |
| `Touches in box per 90` | 5.56 |
| `Offensive duels per 90` | 9.68 |
| `xA per 90` | 0.2 |
| `Assists per 90` | 0.3 |
| `Passes to penalty area per 90` | 3.28 |
| `Crosses per 90` | 2.43 |
| `Dribbles per 90` | 3.18 |
| `Progressive runs per 90` | 0.84 |
| `Aerial duels per 90` | 3.52 |
| `Aerial duels won, %` | 50.7 |
| `Passes per 90` | 32.27 |
| `Accurate passes, %` | 74 |
| `Defensive duels per 90` | 3.67 |
| `Defensive duels won, %` | 51.35 |
| `PAdj Interceptions` | 1.82 |
| `Fouls suffered per 90` | 2.53 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

