# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `399768` |
| player | M. de Ligt |
| position | DEF |
| horizon | RS1_5 |
| algorithm | LOGREG |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.0607653128362 |
| p(Elite) | 0.515876954376 |
| p(Superstar) | 0.423357732787 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 16.887064 |
| `height_cm` | 189 |
| `minutes_share_horizon` | 0.700832 |
| `minutes_per_appearance_horizon` | 88.6842 |
| `weakest_season_minutes_share_horizon` | 0.18642 |
| `mv_log_last_horizon` | 18.132999 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 18.264027 |
| `inj_days_out_horizon` | 198 |
| `tier1_minutes_share_horizon` | 0.425265 |
| `PAdj Interceptions` | 7.4483365833 |
| `PAdj Sliding tackles` | 0.554211954218 |
| `Defensive duels per 90` | 5.30880712166 |
| `Defensive duels won, %` | 71.4074906823 |
| `Shots blocked per 90` | 0.695350572276 |
| `Aerial duels per 90` | 5.38487579483 |
| `Aerial duels won, %` | 60.0572988357 |
| `Passes per 90` | 57.8994082238 |
| `Accurate passes, %` | 92.1572119458 |
| `Progressive passes per 90` | 8.95119796524 |
| `Accurate progressive passes, %` | 77.6644278163 |
| `Accurate long passes, %` | 56.9424166681 |
| `Progressive runs per 90` | 1.81547011446 |
| `Goals per 90` | 0.101915218313 |
| `xG per 90` | 0.0960101738025 |
| `xA per 90` | 0.0161602373887 |
| `Crosses per 90` | 0.214105129292 |
| `Accurate crosses, %` | 39.2493021617 |
| `Touches in box per 90` | 0.976553624417 |
| `Yellow cards per 90` | 0.138229758372 |
| `trend_padj_interceptions` | -1.635 |
| `trend_aerial_won_pct` | -1.2025 |
| `trend_progressive_passes` | -2.665 |
| `trend_xa` | 0.02 |
| `trend_defensive_duels_won_pct` | -5.63 |
| `minutes_share_trend_horizon` | -0.0040867622008 |
| `mv_recent_change_horizon` | 0.068992871487 |
| `mv_vs_prior_peak_horizon` | 0 |
| `tier_direction_horizon` | 1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

