# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `97835` |
| player | D. Sidibé |
| position | DEF |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.370146602392 |
| p(Elite) | 0.199280127883 |
| p(Superstar) | 0.430573284626 |
| SHAP drivers | `Goals per 90(-0.151456); prior_max_paid_transfer_fee_log_horizon(-0.11385); PAdj Sliding tackles(+0.0855318)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.921287 |
| `height_cm` | 183 |
| `minutes_share_horizon` | 1.014327 |
| `minutes_per_appearance_horizon` | 93.7568 |
| `mv_log_last_horizon` | 16.118096 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.731802 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.96 |
| `PAdj Sliding tackles` | 1.39 |
| `Defensive duels per 90` | 9.94 |
| `Defensive duels won, %` | 67.1 |
| `Shots blocked per 90` | 0.18 |
| `Passes per 90` | 39.51 |
| `Accurate passes, %` | 79.65 |
| `Progressive passes per 90` | 10.09 |
| `Accurate progressive passes, %` | 80.21 |
| `Accurate long passes, %` | 49.3 |
| `Progressive runs per 90` | 1.19 |
| `Goals per 90` | 0.1 |
| `xG per 90` | 0.07 |
| `xA per 90` | 0.1 |
| `Accurate crosses, %` | 31 |
| `Touches in box per 90` | 1.22 |
| `Yellow cards per 90` | 0.08 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

