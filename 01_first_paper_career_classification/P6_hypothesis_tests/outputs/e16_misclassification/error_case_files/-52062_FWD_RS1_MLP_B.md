# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `-52062` |
| player | M. Barrow |
| position | FWD |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 8.6517429736e-06 |
| p(Elite) | 0.0956535637379 |
| p(Superstar) | 0.904337823391 |
| SHAP drivers | `Shots per 90(-0.314142); Defensive duels won, %(-0.174923); age_at_first_observed_rs(-0.11962)` |

## Feature values, that dataset's final selected set (29 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.628337 |
| `height_cm` | 184 |
| `minutes_share_horizon` | 0.138304 |
| `minutes_per_appearance_horizon` | 39.4167 |
| `mv_log_last_horizon` | 15.60727 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 12.206078 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.57 |
| `xG per 90` | 0.57 |
| `Shots per 90` | 4.95 |
| `Shots on target, %` | 50 |
| `Touches in box per 90` | 5.52 |
| `Offensive duels per 90` | 14.65 |
| `xA per 90` | 0.24 |
| `Assists per 90` | 0.19 |
| `Passes to penalty area per 90` | 1.9 |
| `Crosses per 90` | 1.52 |
| `Dribbles per 90` | 6.66 |
| `Progressive runs per 90` | 1.33 |
| `Aerial duels per 90` | 4.19 |
| `Aerial duels won, %` | 27.27 |
| `Passes per 90` | 22.07 |
| `Accurate passes, %` | 81.03 |
| `Defensive duels per 90` | 2.66 |
| `Defensive duels won, %` | 92.86 |
| `PAdj Interceptions` | 1.35 |
| `Fouls suffered per 90` | 0.57 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

