# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `248739` |
| player | G. Maripán |
| position | DEF |
| horizon | RS1_2 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0844910740852 |
| p(Elite) | 0.0118961138651 |
| p(Superstar) | 0.903612911701 |
| SHAP drivers | `mv_recent_change_horizon(-0.200144); mv_log_last_horizon(-0.199138); Defensive duels won, %(-0.175871)` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.154004 |
| `height_cm` | 190 |
| `minutes_share_horizon` | 0.548392 |
| `mv_log_last_horizon` | 16.523561 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.731802 |
| `inj_days_out_horizon` | 53 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.0726926153 |
| `PAdj Sliding tackles` | 0.744102905892 |
| `Defensive duels per 90` | 6.88346041056 |
| `Defensive duels won, %` | 73.8718808313 |
| `Aerial duels won, %` | 57.2678197647 |
| `Passes per 90` | 25.0046814183 |
| `Accurate passes, %` | 82.630793854 |
| `Progressive passes per 90` | 5.54186083711 |
| `Accurate progressive passes, %` | 70.562024888 |
| `Long passes per 90` | 4.72788589709 |
| `Accurate long passes, %` | 50.25993459 |
| `Goals per 90` | 0.0456411623567 |
| `xG per 90` | 0.0756411623567 |
| `xA per 90` | 0 |
| `Crosses per 90` | 0.0228205811784 |
| `Yellow cards per 90` | 0.214294854705 |
| `trend_padj_interceptions` | 0.18 |
| `trend_aerial_won_pct` | 11.49 |
| `trend_progressive_passes` | 1.09 |
| `trend_defensive_duels_won_pct` | 0.04 |
| `mv_recent_change_horizon` | 2.30258509299 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

