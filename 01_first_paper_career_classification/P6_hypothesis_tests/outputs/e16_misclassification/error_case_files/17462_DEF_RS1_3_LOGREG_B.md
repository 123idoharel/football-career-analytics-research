# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `17462` |
| player | Marcelo |
| position | DEF |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0946875284096 |
| p(Elite) | 0.297737194264 |
| p(Superstar) | 0.607575277327 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 27.134839 |
| `height_cm` | 174 |
| `minutes_share_horizon` | 0.713158 |
| `weakest_season_minutes_share_horizon` | 0.688889 |
| `mv_log_last_horizon` | 17.909855 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.687313 |
| `inj_days_out_horizon` | 111 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 6.17084870849 |
| `PAdj Sliding tackles` | 0.708660653273 |
| `Defensive duels per 90` | 6.28401940686 |
| `Defensive duels won, %` | 60.8618059176 |
| `Aerial duels per 90` | 1.11976766434 |
| `Aerial duels won, %` | 28.5644840322 |
| `Passes per 90` | 62.0665928659 |
| `Accurate passes, %` | 80.6793454341 |
| `Progressive passes per 90` | 14.9560584939 |
| `Accurate progressive passes, %` | 85.3626033569 |
| `Long passes per 90` | 7.55036353697 |
| `Accurate long passes, %` | 52.929167167 |
| `Progressive runs per 90` | 1.43977449774 |
| `Goals per 90` | 0.0764889982233 |
| `xG per 90` | 0.0532198988657 |
| `xA per 90` | 0.178593685937 |
| `Crosses per 90` | 6.13854585213 |
| `Accurate crosses, %` | 34.8710221406 |
| `Touches in box per 90` | 2.01750034167 |
| `Yellow cards per 90` | 0.0861486948203 |
| `trend_padj_interceptions` | -1.17 |
| `trend_progressive_passes` | 1.07 |
| `trend_xa` | 0.06 |
| `trend_defensive_duels_won_pct` | -8.67 |
| `minutes_share_trend_horizon` | -0.0364035087719 |
| `mv_vs_prior_peak_horizon` | 0.456758402496 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

