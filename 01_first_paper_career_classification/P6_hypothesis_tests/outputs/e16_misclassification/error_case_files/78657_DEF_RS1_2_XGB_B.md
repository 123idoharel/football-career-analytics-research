# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `78657` |
| player | Alex Sandro |
| position | DEF |
| horizon | RS1_2 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.267517596483 |
| p(Elite) | 0.310773551464 |
| p(Superstar) | 0.42170882225 |
| SHAP drivers | `mv_log_last_horizon(-0.319634); prior_max_paid_transfer_fee_log_horizon(-0.0974356); Progressive passes per 90(-0.0786472)` |

## Feature values, that dataset's final selected set (30 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 24.427105 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.593275 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.147715 |
| `inj_days_out_horizon` | 26 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 7.30341301134 |
| `PAdj Sliding tackles` | 1.06554953179 |
| `Defensive duels per 90` | 7.94057663874 |
| `Defensive duels won, %` | 63.9680462752 |
| `Aerial duels won, %` | 62.0252031655 |
| `Passes per 90` | 48.5941424347 |
| `Accurate passes, %` | 83.5194952819 |
| `Progressive passes per 90` | 9.82258255298 |
| `Accurate progressive passes, %` | 82.6151127345 |
| `Long passes per 90` | 3.90033021193 |
| `Accurate long passes, %` | 63.6348218232 |
| `Goals per 90` | 0.11 |
| `xG per 90` | 0.0439354361755 |
| `xA per 90` | 0.155741744702 |
| `Crosses per 90` | 4.7914144899 |
| `Yellow cards per 90` | 0.242966978807 |
| `trend_padj_interceptions` | -1.33 |
| `trend_aerial_won_pct` | -3.1 |
| `trend_progressive_passes` | 0.4 |
| `trend_defensive_duels_won_pct` | 7.98 |
| `mv_recent_change_horizon` | 0.297251523468 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

