# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `35795` |
| player | D. Alaba |
| position | DEF |
| horizon | RS1 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 1.32926049318e-14 |
| p(Elite) | 1 |
| p(Superstar) | 2.22115771956e-12 |
| SHAP drivers | `Defensive duels per 90(-0.0521579); Passes per 90(-0.0494788); Accurate progressive passes, %(+0.0452657)` |

## Feature values, that dataset's final selected set (26 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.017112 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.836601 |
| `minutes_per_appearance_horizon` | 85.3333 |
| `mv_log_last_horizon` | 17.622173 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 11.918397 |
| `inj_days_out_horizon` | 50 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 8.93 |
| `PAdj Sliding tackles` | 0.22 |
| `Defensive duels per 90` | 4.11 |
| `Defensive duels won, %` | 66.67 |
| `Shots blocked per 90` | 0.18 |
| `Passes per 90` | 82.2 |
| `Accurate passes, %` | 93.58 |
| `Progressive passes per 90` | 14.24 |
| `Accurate progressive passes, %` | 89.88 |
| `Accurate long passes, %` | 64.54 |
| `Progressive runs per 90` | 0.6 |
| `Goals per 90` | 0.04 |
| `xG per 90` | 0.04 |
| `xA per 90` | 0.05 |
| `Accurate crosses, %` | 30.56 |
| `Touches in box per 90` | 0.49 |
| `Yellow cards per 90` | 0.07 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

