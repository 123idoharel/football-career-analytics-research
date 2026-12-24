# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `162676` |
| player | D. Rugani |
| position | DEF |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0209803711623 |
| p(Elite) | 3.85386611512e-09 |
| p(Superstar) | 0.979019582272 |
| SHAP drivers | `Accurate progressive passes, %(-0.21205); mv_log_last_horizon(-0.192151); age_at_first_observed_rs(-0.167669)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.922656 |
| `height_cm` | 190 |
| `minutes_share_horizon` | 0.364327 |
| `minutes_per_appearance_horizon` | 73.2941 |
| `mv_log_last_horizon` | 16.38046 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.201805 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.83 |
| `PAdj Sliding tackles` | 0.39 |
| `Defensive duels per 90` | 8.31 |
| `Defensive duels won, %` | 70.43 |
| `Shots blocked per 90` | 0.14 |
| `Passes per 90` | 53.16 |
| `Accurate passes, %` | 91.98 |
| `Progressive passes per 90` | 9.39 |
| `Accurate progressive passes, %` | 83.85 |
| `Accurate long passes, %` | 51.92 |
| `Progressive runs per 90` | 0.29 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.01 |
| `xA per 90` | 0 |
| `Accurate crosses, %` | 0 |
| `Touches in box per 90` | 0 |
| `Yellow cards per 90` | 0.14 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

