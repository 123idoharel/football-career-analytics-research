# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `399768` |
| player | M. de Ligt |
| position | DEF |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.038514200598 |
| p(Elite) | 0.79009526968 |
| p(Superstar) | 0.171390578151 |
| SHAP drivers | `mv_log_last_horizon(+0.0579605); Passes per 90(+0.0575587); prior_max_paid_transfer_fee_log_horizon(-0.0512482)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 16.887064 |
| `height_cm` | 189 |
| `minutes_share_horizon` | 0.678579 |
| `weakest_season_minutes_share_horizon` | 0.18642 |
| `mv_log_last_horizon` | 18.132999 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 23 |
| `tier1_minutes_share_horizon` | 0 |
| `PAdj Interceptions` | 8.06944092049 |
| `PAdj Sliding tackles` | 0.627948074937 |
| `Defensive duels per 90` | 5.16293996165 |
| `Defensive duels won, %` | 71.9790104593 |
| `Aerial duels per 90` | 6.36867532084 |
| `Aerial duels won, %` | 57.5001344119 |
| `Passes per 90` | 59.6248620741 |
| `Accurate passes, %` | 91.2944356833 |
| `Progressive passes per 90` | 10.4634592123 |
| `Accurate progressive passes, %` | 78.9338052303 |
| `Long passes per 90` | 4.99426021537 |
| `Accurate long passes, %` | 59.0454176073 |
| `Progressive runs per 90` | 2.46744062546 |
| `Goals per 90` | 0.108710724296 |
| `xG per 90` | 0.107048237203 |
| `xA per 90` | 0.0137232630181 |
| `Crosses per 90` | 0.253066824015 |
| `Accurate crosses, %` | 31.6042151159 |
| `Touches in box per 90` | 1.08877120519 |
| `Yellow cards per 90` | 0.121717067414 |
| `trend_padj_interceptions` | -1.29 |
| `trend_progressive_passes` | -1.11 |
| `trend_xa` | 0.015 |
| `trend_defensive_duels_won_pct` | -10.66 |
| `minutes_share_trend_horizon` | 0.36390249899 |
| `mv_vs_prior_peak_horizon` | 0.628608659422 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

