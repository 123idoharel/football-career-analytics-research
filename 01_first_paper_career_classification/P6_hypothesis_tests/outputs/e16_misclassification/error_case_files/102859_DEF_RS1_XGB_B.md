# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `102859` |
| player | J. Murillo |
| position | DEF |
| horizon | RS1 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.176846668124 |
| p(Elite) | 0.255528926849 |
| p(Superstar) | 0.567624390125 |
| SHAP drivers | `mv_log_last_horizon(-0.20926); Accurate progressive passes, %(-0.132954); Goals per 90(-0.0968164)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.093771 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.878363 |
| `minutes_per_appearance_horizon` | 88.3529 |
| `mv_log_last_horizon` | 16.705882 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.894952 |
| `inj_days_out_horizon` | 13 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.59 |
| `PAdj Sliding tackles` | 0.96 |
| `Defensive duels per 90` | 7.73 |
| `Defensive duels won, %` | 70.16 |
| `Shots blocked per 90` | 0.66 |
| `Passes per 90` | 41.85 |
| `Accurate passes, %` | 90.91 |
| `Progressive passes per 90` | 7.97 |
| `Accurate progressive passes, %` | 81.58 |
| `Accurate long passes, %` | 61.04 |
| `Progressive runs per 90` | 0.3 |
| `Goals per 90` | 0.06 |
| `xG per 90` | 0.05 |
| `xA per 90` | 0.02 |
| `Accurate crosses, %` | 75 |
| `Touches in box per 90` | 0.6 |
| `Yellow cards per 90` | 0.18 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

