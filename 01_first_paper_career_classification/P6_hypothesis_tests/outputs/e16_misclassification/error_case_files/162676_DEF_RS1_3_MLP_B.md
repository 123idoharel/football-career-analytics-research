# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `162676` |
| player | D. Rugani |
| position | DEF |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.294649630785 |
| p(Elite) | 0.172395184636 |
| p(Superstar) | 0.532955169678 |
| SHAP drivers | `mv_log_last_horizon(-0.178077); minutes_share_horizon(+0.155861); Accurate progressive passes, %(-0.0976883)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.922656 |
| `height_cm` | 190 |
| `minutes_share_horizon` | 0.433626 |
| `weakest_season_minutes_share_horizon` | 0.335673 |
| `mv_log_last_horizon` | 16.906553 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.201805 |
| `inj_days_out_horizon` | 70 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 6.24948527759 |
| `PAdj Sliding tackles` | 0.390285457406 |
| `Defensive duels per 90` | 5.8473432232 |
| `Defensive duels won, %` | 66.4364264883 |
| `Aerial duels per 90` | 3.70253090582 |
| `Aerial duels won, %` | 63.385210969 |
| `Passes per 90` | 60.9693369296 |
| `Accurate passes, %` | 92.5673378038 |
| `Progressive passes per 90` | 9.87094178467 |
| `Accurate progressive passes, %` | 80.7355467574 |
| `Long passes per 90` | 4.63065183187 |
| `Accurate long passes, %` | 53.708118283 |
| `Progressive runs per 90` | 0.427358957069 |
| `Goals per 90` | 0.0828568217577 |
| `xG per 90` | 0.0506158687345 |
| `xA per 90` | 0.0138570465273 |
| `Crosses per 90` | 0.0793661496966 |
| `Accurate crosses, %` | 0 |
| `Touches in box per 90` | 0.262998426613 |
| `Yellow cards per 90` | 0.179247021803 |
| `trend_padj_interceptions` | -1.135 |
| `trend_progressive_passes` | -2.05 |
| `trend_xa` | 0.03 |
| `trend_defensive_duels_won_pct` | -5.105 |
| `minutes_share_trend_horizon` | 0.250877192982 |
| `mv_vs_prior_peak_horizon` | 0.257829109302 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

