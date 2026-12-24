# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `161784` |
| player | João Cancelo |
| position | DEF |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.277112424374 |
| p(Elite) | 0.594748556614 |
| p(Superstar) | 0.128139063716 |
| SHAP drivers | `minutes_share_trend_horizon(-0.043669); Accurate crosses, %(-0.039397); PAdj Sliding tackles(-0.0372524)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.09514 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.657992 |
| `weakest_season_minutes_share_horizon` | 0.577193 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.523561 |
| `inj_days_out_horizon` | 90 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.58112131536 |
| `PAdj Sliding tackles` | 1.09542141905 |
| `Defensive duels per 90` | 8.17347800326 |
| `Defensive duels won, %` | 59.8715291102 |
| `Aerial duels per 90` | 2.41422455932 |
| `Aerial duels won, %` | 46.9619528568 |
| `Passes per 90` | 43.5907776626 |
| `Accurate passes, %` | 77.6762293409 |
| `Progressive passes per 90` | 10.0790238483 |
| `Accurate progressive passes, %` | 79.8963938137 |
| `Long passes per 90` | 4.68380091838 |
| `Accurate long passes, %` | 57.5518577473 |
| `Progressive runs per 90` | 1.75923566879 |
| `Goals per 90` | 0.0429240112576 |
| `xG per 90` | 0.0337994371204 |
| `xA per 90` | 0.118717227077 |
| `Crosses per 90` | 4.31966079099 |
| `Accurate crosses, %` | 27.7773838687 |
| `Touches in box per 90` | 1.19802547771 |
| `Yellow cards per 90` | 0.211057621093 |
| `trend_padj_interceptions` | -0.235 |
| `trend_progressive_passes` | 4.49 |
| `trend_xa` | 0.1 |
| `trend_defensive_duels_won_pct` | 0.965 |
| `minutes_share_trend_horizon` | -0.121198830409 |
| `mv_vs_prior_peak_horizon` | 0.559615787935 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

