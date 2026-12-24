# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `398451` |
| player | Rafa Mir |
| position | FWD |
| horizon | RS1 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.281329984385 |
| p(Elite) | 0.27111834629 |
| p(Superstar) | 0.447551669325 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (29 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.036277 |
| `height_cm` | 191 |
| `minutes_share_horizon` | 0.895029 |
| `minutes_per_appearance_horizon` | 80.5526 |
| `mv_log_last_horizon` | 16.300417 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.508658 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.32 |
| `xG per 90` | 0.5 |
| `Shots per 90` | 3.15 |
| `Shots on target, %` | 43.93 |
| `Touches in box per 90` | 3.91 |
| `Offensive duels per 90` | 5.53 |
| `xA per 90` | 0.02 |
| `Assists per 90` | 0.03 |
| `Passes to penalty area per 90` | 0.74 |
| `Crosses per 90` | 0.85 |
| `Dribbles per 90` | 2.23 |
| `Progressive runs per 90` | 1.09 |
| `Aerial duels per 90` | 7.88 |
| `Aerial duels won, %` | 46.27 |
| `Passes per 90` | 11.08 |
| `Accurate passes, %` | 65.25 |
| `Defensive duels per 90` | 2.97 |
| `Defensive duels won, %` | 48.51 |
| `PAdj Interceptions` | 2.04 |
| `Fouls suffered per 90` | 0.65 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

