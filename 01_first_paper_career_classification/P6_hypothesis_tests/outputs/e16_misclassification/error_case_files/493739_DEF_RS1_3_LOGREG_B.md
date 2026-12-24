# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `493739` |
| player | M. Bard |
| position | DEF |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.326633923891 |
| p(Elite) | 0.253347222429 |
| p(Superstar) | 0.42001885368 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 19.649555 |
| `height_cm` | 173 |
| `minutes_share_horizon` | 0.570273 |
| `weakest_season_minutes_share_horizon` | 0.144152 |
| `mv_log_last_horizon` | 15.761421 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.914123 |
| `inj_days_out_horizon` | 91 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 6.74757648265 |
| `PAdj Sliding tackles` | 0.192305588788 |
| `Defensive duels per 90` | 7.99725346095 |
| `Defensive duels won, %` | 63.0771271521 |
| `Aerial duels per 90` | 2.83117415826 |
| `Aerial duels won, %` | 55.4318596999 |
| `Passes per 90` | 48.3743924116 |
| `Accurate passes, %` | 82.0021183685 |
| `Progressive passes per 90` | 8.41727567937 |
| `Accurate progressive passes, %` | 68.5565958138 |
| `Long passes per 90` | 3.37020680226 |
| `Accurate long passes, %` | 45.6584086327 |
| `Progressive runs per 90` | 1.61520252948 |
| `Goals per 90` | 0.0329841052811 |
| `xG per 90` | 0.0247120150402 |
| `xA per 90` | 0.0432934541104 |
| `Crosses per 90` | 2.83092121005 |
| `Accurate crosses, %` | 24.9970115952 |
| `Touches in box per 90` | 0.618195180311 |
| `Yellow cards per 90` | 0.140473423346 |
| `trend_padj_interceptions` | -2.18 |
| `trend_progressive_passes` | -2.055 |
| `trend_xa` | -0.01 |
| `trend_defensive_duels_won_pct` | -1.105 |
| `minutes_share_trend_horizon` | 0.285380116959 |
| `mv_vs_prior_peak_horizon` | -0.251314428281 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

