# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `164611` |
| player | Paco Alcácer |
| position | FWD |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.275693207979 |
| p(Elite) | 0.0412721410394 |
| p(Superstar) | 0.683034658432 |
| SHAP drivers | `Offensive duels per 90(-0.172008); mv_log_last_horizon(-0.149415); prior_max_paid_transfer_fee_log_horizon(+0.122862)` |

## Feature values, that dataset's final selected set (29 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.83436 |
| `height_cm` | 175 |
| `minutes_share_horizon` | 0.741813 |
| `minutes_per_appearance_horizon` | 74.6176 |
| `mv_log_last_horizon` | 17.034386 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 22 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.39 |
| `xG per 90` | 0.49 |
| `Shots per 90` | 2.09 |
| `Shots on target, %` | 47.46 |
| `Touches in box per 90` | 3.05 |
| `Offensive duels per 90` | 5.07 |
| `xA per 90` | 0.14 |
| `Assists per 90` | 0.21 |
| `Passes to penalty area per 90` | 1.28 |
| `Crosses per 90` | 0.43 |
| `Dribbles per 90` | 1.24 |
| `Progressive runs per 90` | 0.21 |
| `Aerial duels per 90` | 3.37 |
| `Aerial duels won, %` | 18.95 |
| `Passes per 90` | 15.22 |
| `Accurate passes, %` | 76.92 |
| `Defensive duels per 90` | 2.41 |
| `Defensive duels won, %` | 55.88 |
| `PAdj Interceptions` | 2.1 |
| `Fouls suffered per 90` | 0.46 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

