# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `115167` |
| player | Alex Telles |
| position | DEF |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.196924686432 |
| p(Elite) | 0.0276896506548 |
| p(Superstar) | 0.775385737419 |
| SHAP drivers | `xA per 90(-0.289544); Accurate progressive passes, %(-0.183985); mv_log_last_horizon(-0.169648)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.540726 |
| `height_cm` | 181 |
| `minutes_share_horizon` | 0.780189 |
| `weakest_season_minutes_share_horizon` | 0.476901 |
| `mv_log_last_horizon` | 17.034386 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.810211 |
| `inj_days_out_horizon` | 35 |
| `tier1_minutes_share_horizon` | 0.219132 |
| `PAdj Interceptions` | 7.50097541314 |
| `PAdj Sliding tackles` | 0.768844551928 |
| `Defensive duels per 90` | 7.33635765148 |
| `Defensive duels won, %` | 62.9347122536 |
| `Aerial duels per 90` | 3.22496439608 |
| `Aerial duels won, %` | 53.5594109462 |
| `Passes per 90` | 42.4412226253 |
| `Accurate passes, %` | 79.3424258158 |
| `Progressive passes per 90` | 11.6453553675 |
| `Accurate progressive passes, %` | 84.9431411533 |
| `Long passes per 90` | 5.50264812576 |
| `Accurate long passes, %` | 58.2424076569 |
| `Progressive runs per 90` | 0.905993550988 |
| `Goals per 90` | 0.049815934435 |
| `xG per 90` | 0.041309955663 |
| `xA per 90` | 0.234561332796 |
| `Crosses per 90` | 4.72901383851 |
| `Accurate crosses, %` | 32.4805103237 |
| `Touches in box per 90` | 0.292653499933 |
| `Yellow cards per 90` | 0.155513905683 |
| `trend_padj_interceptions` | -0.375 |
| `trend_progressive_passes` | -3.125 |
| `trend_xa` | 0.19 |
| `trend_defensive_duels_won_pct` | -1.52 |
| `minutes_share_trend_horizon` | 0.187366701066 |
| `mv_vs_prior_peak_horizon` | 1.02165124753 |
| `tier_direction_horizon` | -1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

