# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `405620` |
| player | N. Aguerd |
| position | DEF |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.199275255203 |
| p(Elite) | 0.327927529812 |
| p(Superstar) | 0.472797185183 |
| SHAP drivers | `mv_log_last_horizon(-0.292266); mv_recent_change_horizon(+0.131077); mv_vs_prior_peak_horizon(-0.12434)` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.253251 |
| `height_cm` | 190 |
| `minutes_share_horizon` | 0.624198 |
| `minutes_per_appearance_horizon` | 93.6296 |
| `weakest_season_minutes_share_horizon` | 0.325731 |
| `mv_log_last_horizon` | 17.370859 |
| `prior_paid_transfers_horizon` | 4 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.370859 |
| `inj_days_out_horizon` | 330 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 6.71786689082 |
| `PAdj Sliding tackles` | 0.463536392405 |
| `Defensive duels per 90` | 4.76026898734 |
| `Defensive duels won, %` | 64.297258203 |
| `Shots blocked per 90` | 0.658482990506 |
| `Aerial duels per 90` | 5.56265130538 |
| `Aerial duels won, %` | 61.1223548055 |
| `Passes per 90` | 57.4436214399 |
| `Accurate passes, %` | 90.3752356743 |
| `Progressive passes per 90` | 10.1811342959 |
| `Accurate progressive passes, %` | 78.4095426172 |
| `Accurate long passes, %` | 57.9265714347 |
| `Progressive runs per 90` | 0.65870352057 |
| `Goals per 90` | 0.0963202136076 |
| `xG per 90` | 0.100005933544 |
| `xA per 90` | 0.010059335443 |
| `Crosses per 90` | 0.0537519778481 |
| `Accurate crosses, %` | 33.1364756964 |
| `Touches in box per 90` | 0.889131724684 |
| `Yellow cards per 90` | 0.168123022152 |
| `trend_padj_interceptions` | 0.0375 |
| `trend_aerial_won_pct` | -11.16 |
| `trend_progressive_passes` | -4.2225 |
| `trend_xa` | 0.015 |
| `trend_defensive_duels_won_pct` | 2.9725 |
| `minutes_share_trend_horizon` | -0.131437969925 |
| `mv_recent_change_horizon` | 1.0704414117 |
| `mv_vs_prior_peak_horizon` | 1.0704414117 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

