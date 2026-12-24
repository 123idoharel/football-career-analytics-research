# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `399768` |
| player | M. de Ligt |
| position | DEF |
| horizon | RS1 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.987051129341 |
| p(Elite) | 0.0110577056184 |
| p(Superstar) | 0.00189120916184 |
| SHAP drivers | `age_at_first_observed_rs(+0.0504095); tier1_minutes_share_horizon(-0.04371); PAdj Sliding tackles(-0.0370094)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 16.887064 |
| `height_cm` | 189 |
| `minutes_share_horizon` | 0.18642 |
| `minutes_per_appearance_horizon` | 54.9091 |
| `mv_log_last_horizon` | 15.424948 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 12 |
| `tier1_minutes_share_horizon` | 0 |
| `PAdj Interceptions` | 9.1 |
| `PAdj Sliding tackles` | 1.72 |
| `Defensive duels per 90` | 9.09 |
| `Defensive duels won, %` | 78.69 |
| `Shots blocked per 90` | 0.89 |
| `Passes per 90` | 58.71 |
| `Accurate passes, %` | 88.32 |
| `Progressive passes per 90` | 13.71 |
| `Accurate progressive passes, %` | 72.83 |
| `Accurate long passes, %` | 55.88 |
| `Progressive runs per 90` | 1.94 |
| `Goals per 90` | 0.3 |
| `xG per 90` | 0.13 |
| `xA per 90` | 0 |
| `Accurate crosses, %` | nan |
| `Touches in box per 90` | 1.34 |
| `Yellow cards per 90` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

