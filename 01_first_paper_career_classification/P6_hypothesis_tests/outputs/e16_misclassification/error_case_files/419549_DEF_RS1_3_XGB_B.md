# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `419549` |
| player | D. Zagadou |
| position | DEF |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.174892291427 |
| p(Elite) | 0.0431200265884 |
| p(Superstar) | 0.781987667084 |
| SHAP drivers | `mv_log_last_horizon(-0.305023); age_at_first_observed_rs(-0.234239); trend_padj_interceptions(-0.088207)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.078029 |
| `height_cm` | 196 |
| `minutes_share_horizon` | 0.335185 |
| `weakest_season_minutes_share_horizon` | 0.226797 |
| `mv_log_last_horizon` | 17.265498 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 246 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 10.3758173546 |
| `PAdj Sliding tackles` | 0.115856353591 |
| `Defensive duels per 90` | 5.20579135522 |
| `Defensive duels won, %` | 67.9791813572 |
| `Aerial duels per 90` | 5.17887877803 |
| `Aerial duels won, %` | 65.5391098943 |
| `Passes per 90` | 64.8774065648 |
| `Accurate passes, %` | 90.217778204 |
| `Progressive passes per 90` | 11.0015047124 |
| `Accurate progressive passes, %` | 74.7323402861 |
| `Long passes per 90` | 4.21311342216 |
| `Accurate long passes, %` | 47.2296565346 |
| `Progressive runs per 90` | 1.08571335717 |
| `Goals per 90` | 0.116545336367 |
| `xG per 90` | 0.095216119597 |
| `xA per 90` | 0.0157101072473 |
| `Crosses per 90` | 0.411442963926 |
| `Accurate crosses, %` | 35.8637784852 |
| `Touches in box per 90` | 0.849255768606 |
| `Yellow cards per 90` | 0.148557036074 |
| `trend_padj_interceptions` | -5.155 |
| `trend_progressive_passes` | 1.455 |
| `trend_xa` | 0.035 |
| `trend_defensive_duels_won_pct` | 0.9 |
| `minutes_share_trend_horizon` | 0.00457516339869 |
| `mv_vs_prior_peak_horizon` | 0.117783035656 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

