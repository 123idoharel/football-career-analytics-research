# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `84284` |
| player | N. Maksimović |
| position | DEF |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.172161671403 |
| p(Elite) | 0.354257606879 |
| p(Superstar) | 0.473580721718 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 23.597536 |
| `height_cm` | 193 |
| `minutes_share_horizon` | 0.364425 |
| `weakest_season_minutes_share_horizon` | 0.211988 |
| `mv_log_last_horizon` | 16.648724 |
| `prior_paid_transfers_horizon` | 4 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.860033 |
| `inj_days_out_horizon` | 146 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 8.40986359989 |
| `PAdj Sliding tackles` | 0.830264776678 |
| `Defensive duels per 90` | 5.72680395828 |
| `Defensive duels won, %` | 71.8499151338 |
| `Aerial duels per 90` | 3.44140946777 |
| `Aerial duels won, %` | 56.6507874144 |
| `Passes per 90` | 50.6702380316 |
| `Accurate passes, %` | 89.8839365738 |
| `Progressive passes per 90` | 10.8317625033 |
| `Accurate progressive passes, %` | 80.8871022836 |
| `Long passes per 90` | 4.28554158866 |
| `Accurate long passes, %` | 56.1835063257 |
| `Progressive runs per 90` | 1.08092805563 |
| `Goals per 90` | 0.0232682535437 |
| `xG per 90` | 0.0255121690292 |
| `xA per 90` | 0.0200722118213 |
| `Crosses per 90` | 0.384541321209 |
| `Accurate crosses, %` | 31.10713312 |
| `Touches in box per 90` | 0.340473388607 |
| `Yellow cards per 90` | 0.192099491843 |
| `trend_padj_interceptions` | -1.515 |
| `trend_progressive_passes` | -4.545 |
| `trend_xa` | -0.035 |
| `trend_defensive_duels_won_pct` | -6.165 |
| `minutes_share_trend_horizon` | 0.102046783626 |
| `mv_vs_prior_peak_horizon` | 0.530628251062 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

