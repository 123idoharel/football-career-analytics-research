# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `408158` |
| player | D. Rice |
| position | MID |
| horizon | RS1_5 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.000922013248783 |
| p(Elite) | 0.986495256424 |
| p(Superstar) | 0.0125827081501 |
| SHAP drivers | `mv_log_last_horizon(+0.160113); age_at_first_observed_rs(-0.0679336); trend_xg(-0.0412704)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.461328 |
| `height_cm` | 185 |
| `minutes_share_horizon` | 0.877895 |
| `minutes_per_appearance_horizon` | 90.4337 |
| `weakest_season_minutes_share_horizon` | 0.460234 |
| `mv_log_last_horizon` | 18.197537 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `inj_days_out_horizon` | 57 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 43.4121276312 |
| `Accurate passes, %` | 89.3257826648 |
| `Progressive passes per 90` | 6.15057154277 |
| `Long passes per 90` | 3.59351985079 |
| `Accurate long passes, %` | 61.2676569275 |
| `Passes to penalty area per 90` | 1.009267919 |
| `Crosses per 90` | 0.63704636291 |
| `xA per 90` | 0.0337483346656 |
| `Assists per 90` | 0.0418052224887 |
| `Smart passes per 90` | 0.178168132161 |
| `Dribbles per 90` | 1.36838928857 |
| `Successful dribbles, %` | 59.6550498825 |
| `Progressive runs per 90` | 1.55998601119 |
| `Non-penalty goals per 90` | 0.0307986943778 |
| `Shots per 90` | 0.612342126299 |
| `Defensive duels per 90` | 6.5604203304 |
| `PAdj Interceptions` | 5.92546429523 |
| `PAdj Sliding tackles` | 0.769632294165 |
| `Aerial duels per 90` | 2.6576065814 |
| `Aerial duels won, %` | 53.7227616159 |
| `Yellow cards per 90` | 0.127366107114 |
| `trend_progressive_passes` | 1.0475 |
| `trend_xa` | -6.93889390391e-18 |
| `trend_xg` | -0.01 |
| `trend_padj_interceptions` | 0.3 |
| `minutes_share_trend_horizon` | 0.172660818713 |
| `mv_recent_change_horizon` | 0.133531392625 |
| `mv_vs_prior_peak_horizon` | 0.133531392625 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

