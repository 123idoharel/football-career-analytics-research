# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `419549` |
| player | D. Zagadou |
| position | DEF |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 9.13641633815e-06 |
| p(Elite) | 0.0231032148004 |
| p(Superstar) | 0.976887702942 |
| SHAP drivers | `age_at_first_observed_rs(-0.420634); PAdj Interceptions(-0.305769); Yellow cards per 90(+0.0837697)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.078029 |
| `height_cm` | 196 |
| `minutes_share_horizon` | 0.226797 |
| `minutes_per_appearance_horizon` | 63.0909 |
| `mv_log_last_horizon` | 15.424948 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 62 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 16.19 |
| `PAdj Sliding tackles` | 0 |
| `Defensive duels per 90` | 7.39 |
| `Defensive duels won, %` | 63.16 |
| `Shots blocked per 90` | 0 |
| `Passes per 90` | 52.13 |
| `Accurate passes, %` | 86.07 |
| `Progressive passes per 90` | 9.73 |
| `Accurate progressive passes, %` | 74.67 |
| `Accurate long passes, %` | 38.1 |
| `Progressive runs per 90` | 0.78 |
| `Goals per 90` | 0.13 |
| `xG per 90` | 0.11 |
| `xA per 90` | 0.01 |
| `Accurate crosses, %` | 30.77 |
| `Touches in box per 90` | 1.3 |
| `Yellow cards per 90` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

