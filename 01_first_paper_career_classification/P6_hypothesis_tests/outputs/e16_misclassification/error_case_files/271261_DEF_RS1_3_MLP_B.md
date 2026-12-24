# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `271261` |
| player | A. Diallo |
| position | DEF |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.170784905553 |
| p(Elite) | 0.0180157795548 |
| p(Superstar) | 0.811199307442 |
| SHAP drivers | `mv_log_last_horizon(-0.266147); prior_paid_transfers_horizon(-0.127023); inj_days_out_horizon(-0.116272)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.158111 |
| `height_cm` | 186 |
| `minutes_share_horizon` | 0.732523 |
| `weakest_season_minutes_share_horizon` | 0.507143 |
| `mv_log_last_horizon` | 17.147715 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.281246 |
| `inj_days_out_horizon` | 218 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 5.49980407647 |
| `PAdj Sliding tackles` | 0.309235266235 |
| `Defensive duels per 90` | 7.25242534366 |
| `Defensive duels won, %` | 65.68664407 |
| `Aerial duels per 90` | 3.92363090536 |
| `Aerial duels won, %` | 52.5347641533 |
| `Passes per 90` | 54.4099778796 |
| `Accurate passes, %` | 88.1354055815 |
| `Progressive passes per 90` | 10.8626354874 |
| `Accurate progressive passes, %` | 77.7497199403 |
| `Long passes per 90` | 5.30245852425 |
| `Accurate long passes, %` | 52.5459809841 |
| `Progressive runs per 90` | 1.5620777374 |
| `Goals per 90` | 0.0439532311582 |
| `xG per 90` | 0.0860862695529 |
| `xA per 90` | 0.017941222942 |
| `Crosses per 90` | 0.839165744983 |
| `Accurate crosses, %` | 44.0620067105 |
| `Touches in box per 90` | 0.553964291357 |
| `Yellow cards per 90` | 0.144604202876 |
| `trend_padj_interceptions` | 0.285 |
| `trend_progressive_passes` | 1.385 |
| `trend_xa` | -0.01 |
| `trend_defensive_duels_won_pct` | -0.72 |
| `minutes_share_trend_horizon` | -0.318183940243 |
| `mv_vs_prior_peak_horizon` | -0.223143551314 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

