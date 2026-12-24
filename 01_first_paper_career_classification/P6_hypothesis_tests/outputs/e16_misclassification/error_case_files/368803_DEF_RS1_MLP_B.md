# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `368803` |
| player | N. Mukiele |
| position | DEF |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0932622104883 |
| p(Elite) | 0.00159653136507 |
| p(Superstar) | 0.905141294003 |
| SHAP drivers | `age_at_first_observed_rs(-0.330975); PAdj Interceptions(-0.222768); Progressive runs per 90(-0.117852)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.663929 |
| `height_cm` | 187 |
| `minutes_share_horizon` | 0.440351 |
| `minutes_per_appearance_horizon` | 88.5882 |
| `mv_log_last_horizon` | 14.220976 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 10.17 |
| `PAdj Sliding tackles` | 0.96 |
| `Defensive duels per 90` | 8.96 |
| `Defensive duels won, %` | 66.67 |
| `Shots blocked per 90` | 0.3 |
| `Passes per 90` | 45.3 |
| `Accurate passes, %` | 80.61 |
| `Progressive passes per 90` | 10.52 |
| `Accurate progressive passes, %` | 80.11 |
| `Accurate long passes, %` | 46.88 |
| `Progressive runs per 90` | 1.37 |
| `Goals per 90` | 0 |
| `xG per 90` | 0.03 |
| `xA per 90` | 0.06 |
| `Accurate crosses, %` | 27.91 |
| `Touches in box per 90` | 0.84 |
| `Yellow cards per 90` | 0.12 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

