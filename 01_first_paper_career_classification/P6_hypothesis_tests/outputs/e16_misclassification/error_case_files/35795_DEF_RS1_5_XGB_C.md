# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `35795` |
| player | D. Alaba |
| position | DEF |
| horizon | RS1_5 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0655195713043 |
| p(Elite) | 0.849081456661 |
| p(Superstar) | 0.0853990018368 |
| SHAP drivers | `mv_log_last_horizon(+0.101607); prior_max_paid_transfer_fee_log_horizon(-0.093948); Passes per 90(+0.0571369)` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.017112 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.788235 |
| `minutes_per_appearance_horizon` | 83.75 |
| `weakest_season_minutes_share_horizon` | 0.528431 |
| `mv_log_last_horizon` | 17.989898 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 11.918397 |
| `inj_days_out_horizon` | 216 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 6.86103233831 |
| `PAdj Sliding tackles` | 0.358474295191 |
| `Defensive duels per 90` | 4.01511028192 |
| `Defensive duels won, %` | 66.5454952859 |
| `Shots blocked per 90` | 0.208574626866 |
| `Aerial duels per 90` | 2.06094610282 |
| `Aerial duels won, %` | 48.1889225553 |
| `Passes per 90` | 70.6957421227 |
| `Accurate passes, %` | 89.2336804479 |
| `Progressive passes per 90` | 12.57513267 |
| `Accurate progressive passes, %` | 86.1746523351 |
| `Accurate long passes, %` | 58.0020214999 |
| `Progressive runs per 90` | 1.67202404643 |
| `Goals per 90` | 0.0819834162521 |
| `xG per 90` | 0.0566185737977 |
| `xA per 90` | 0.096407960199 |
| `Crosses per 90` | 3.20220812604 |
| `Accurate crosses, %` | 32.6343400815 |
| `Touches in box per 90` | 1.02056716418 |
| `Yellow cards per 90` | 0.0513888888889 |
| `trend_padj_interceptions` | -0.6725 |
| `trend_aerial_won_pct` | -5.8175 |
| `trend_progressive_passes` | 2.42 |
| `trend_xa` | -0.06 |
| `trend_defensive_duels_won_pct` | -2.41 |
| `minutes_share_trend_horizon` | 0.0878267973856 |
| `mv_recent_change_horizon` | 0.167054084663 |
| `mv_vs_prior_peak_horizon` | 0.167054084663 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

