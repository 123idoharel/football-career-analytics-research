# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `290253` |
| player | Rúben Dias |
| position | DEF |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.230556353927 |
| p(Elite) | 0.751829326153 |
| p(Superstar) | 0.0176142510027 |
| SHAP drivers | `tier_direction_horizon(-0.0994559); mv_log_last_horizon(+0.0487446); Passes per 90(+0.041323)` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.131417 |
| `height_cm` | 187 |
| `minutes_share_horizon` | 0.883084 |
| `minutes_per_appearance_horizon` | 94.3133 |
| `weakest_season_minutes_share_horizon` | 0.747386 |
| `mv_log_last_horizon` | 18.132999 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 18.086606 |
| `inj_days_out_horizon` | 118 |
| `tier1_minutes_share_horizon` | 0.395985 |
| `PAdj Interceptions` | 5.88492330529 |
| `PAdj Sliding tackles` | 0.691099879833 |
| `Defensive duels per 90` | 4.66788011593 |
| `Defensive duels won, %` | 65.6655352797 |
| `Shots blocked per 90` | 0.500938008058 |
| `Aerial duels per 90` | 4.64437972715 |
| `Aerial duels won, %` | 57.1254468766 |
| `Passes per 90` | 62.4719502368 |
| `Accurate passes, %` | 91.6999904389 |
| `Progressive passes per 90` | 10.321239132 |
| `Accurate progressive passes, %` | 81.8740126626 |
| `Accurate long passes, %` | 54.9304160381 |
| `Progressive runs per 90` | 1.57871421503 |
| `Goals per 90` | 0.0716003392946 |
| `xG per 90` | 0.0579295963809 |
| `xA per 90` | 0.0220074927546 |
| `Crosses per 90` | 0.236911712731 |
| `Accurate crosses, %` | 43.2600009548 |
| `Touches in box per 90` | 0.741465328338 |
| `Yellow cards per 90` | 0.18571923376 |
| `trend_padj_interceptions` | 0.5475 |
| `trend_aerial_won_pct` | -2.6625 |
| `trend_progressive_passes` | -1.525 |
| `trend_xa` | 0.035 |
| `trend_defensive_duels_won_pct` | -1.28 |
| `minutes_share_trend_horizon` | -0.160986412109 |
| `mv_recent_change_horizon` | 0 |
| `mv_vs_prior_peak_horizon` | 0 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

