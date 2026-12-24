# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `78657` |
| player | Alex Sandro |
| position | DEF |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.00011914458446 |
| p(Elite) | 6.12742223893e-06 |
| p(Superstar) | 0.999874711037 |
| SHAP drivers | `Accurate progressive passes, %(-0.342793); mv_log_last_horizon(-0.212995); prior_paid_transfers_horizon(-0.110213)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 24.427105 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.466959 |
| `minutes_per_appearance_horizon` | 72.5909 |
| `mv_log_last_horizon` | 17.073607 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.147715 |
| `inj_days_out_horizon` | 10 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 8.11 |
| `PAdj Sliding tackles` | 0.92 |
| `Defensive duels per 90` | 8.45 |
| `Defensive duels won, %` | 59.33 |
| `Shots blocked per 90` | 0.28 |
| `Passes per 90` | 46.89 |
| `Accurate passes, %` | 83.29 |
| `Progressive passes per 90` | 9.58 |
| `Accurate progressive passes, %` | 88.82 |
| `Accurate long passes, %` | 57.69 |
| `Progressive runs per 90` | 1.52 |
| `Goals per 90` | 0.11 |
| `xG per 90` | 0.05 |
| `xA per 90` | 0.18 |
| `Accurate crosses, %` | 41.67 |
| `Touches in box per 90` | 1.69 |
| `Yellow cards per 90` | 0.34 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

