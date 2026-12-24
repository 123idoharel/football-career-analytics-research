# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `397869` |
| player | F. Valverde |
| position | MID |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.000260826316662 |
| p(Elite) | 0.999373376369 |
| p(Superstar) | 0.000365854124539 |
| SHAP drivers | `minutes_per_appearance_horizon(-0.102067); Accurate long passes, %(+0.0709701); age_at_first_observed_rs(-0.053071)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 18.94319 |
| `height_cm` | 182 |
| `minutes_share_horizon` | 0.435906 |
| `minutes_per_appearance_horizon` | 58.2344 |
| `weakest_season_minutes_share_horizon` | 0.204386 |
| `mv_log_last_horizon` | 18.064006 |
| `prior_paid_transfers_horizon` | 1 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.424949 |
| `inj_days_out_horizon` | 208 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 47.0752602629 |
| `Accurate passes, %` | 88.560647573 |
| `Progressive passes per 90` | 5.9658975047 |
| `Long passes per 90` | 2.87370270995 |
| `Accurate long passes, %` | 70.585614073 |
| `Passes to penalty area per 90` | 1.90684598873 |
| `Crosses per 90` | 1.17246713174 |
| `xA per 90` | 0.0704896699759 |
| `Assists per 90` | 0.0627569090421 |
| `Smart passes per 90` | 0.629286289241 |
| `Dribbles per 90` | 2.14819023343 |
| `Successful dribbles, %` | 50.5677488367 |
| `Progressive runs per 90` | 2.41598604776 |
| `Non-penalty goals per 90` | 0.0608465253555 |
| `Shots per 90` | 1.23039844379 |
| `Defensive duels per 90` | 4.96028575262 |
| `PAdj Interceptions` | 5.34063053394 |
| `PAdj Sliding tackles` | 0.59253420982 |
| `Aerial duels per 90` | 1.72613227797 |
| `Aerial duels won, %` | 57.3487818684 |
| `Yellow cards per 90` | 0.0951019586799 |
| `trend_progressive_passes` | -0.725 |
| `trend_xa` | 0.01 |
| `trend_xg` | -0.0325 |
| `trend_padj_interceptions` | 0.32 |
| `minutes_share_trend_horizon` | 0.179897660819 |
| `mv_recent_change_horizon` | 0.0741079721537 |
| `mv_vs_prior_peak_horizon` | 0.0741079721537 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

