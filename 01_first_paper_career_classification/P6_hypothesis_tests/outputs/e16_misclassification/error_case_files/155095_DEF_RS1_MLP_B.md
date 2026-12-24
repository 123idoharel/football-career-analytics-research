# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `155095` |
| player | L. Kurzawa |
| position | DEF |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 2.12170316871e-08 |
| p(Elite) | 6.65254901833e-07 |
| p(Superstar) | 0.999999284744 |
| SHAP drivers | `mv_log_last_horizon(-0.175506); Accurate progressive passes, %(-0.14552); Goals per 90(-0.127583)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.819986 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.466374 |
| `minutes_per_appearance_horizon` | 83.9474 |
| `mv_log_last_horizon` | 16.811243 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.034386 |
| `inj_days_out_horizon` | 20 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 10.25 |
| `PAdj Sliding tackles` | 0.57 |
| `Defensive duels per 90` | 8.24 |
| `Defensive duels won, %` | 67.81 |
| `Shots blocked per 90` | 0.23 |
| `Passes per 90` | 53.1 |
| `Accurate passes, %` | 87.46 |
| `Progressive passes per 90` | 8.07 |
| `Accurate progressive passes, %` | 83.92 |
| `Accurate long passes, %` | 41.86 |
| `Progressive runs per 90` | 1.35 |
| `Goals per 90` | 0.23 |
| `xG per 90` | 0.17 |
| `xA per 90` | 0.22 |
| `Accurate crosses, %` | 37.04 |
| `Touches in box per 90` | 1.69 |
| `Yellow cards per 90` | 0.11 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

