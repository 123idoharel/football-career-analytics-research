# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `276371` |
| player | Bruno Fernandes |
| position | MID |
| horizon | RS1_2 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.495299309492 |
| p(Elite) | 0.5001065135 |
| p(Superstar) | 0.00459411367774 |
| SHAP drivers | `trend_progressive_passes(-0.0145526); mv_log_last_horizon(-0.0145437); Defensive duels per 90(+0.00592136)` |

## Feature values, that dataset's final selected set (35 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.810404 |
| `height_cm` | 179 |
| `minutes_share_horizon` | 0.588889 |
| `mv_log_last_horizon` | 15.830414 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 14.731802 |
| `inj_days_out_horizon` | 3 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 42.360754717 |
| `Accurate passes, %` | 74.7370013407 |
| `Progressive passes per 90` | 8.18028301887 |
| `Long passes per 90` | 5.35957298908 |
| `Accurate long passes, %` | 50.8329471067 |
| `Passes to penalty area per 90` | 4.95702085402 |
| `xA per 90` | 0.181663356504 |
| `Assists per 90` | 0.132859980139 |
| `Smart passes per 90` | 2.61168321748 |
| `Dribbles per 90` | 3.95213008937 |
| `Successful dribbles, %` | 47.457053102 |
| `Progressive runs per 90` | 1.1157000993 |
| `xG per 90` | 0.222373386296 |
| `Non-penalty goals per 90` | 0.156896722939 |
| `Shots per 90` | 2.5444836147 |
| `Defensive duels per 90` | 6.01220953327 |
| `Defensive duels won, %` | 58.7372977779 |
| `PAdj Interceptions` | 4.39127606753 |
| `PAdj Sliding tackles` | 0.481663356504 |
| `Aerial duels per 90` | 2.03121648461 |
| `Aerial duels won, %` | 26.3701913285 |
| `Yellow cards per 90` | 0.2259632572 |
| `trend_progressive_passes` | -0.95 |
| `trend_xa` | 0.07 |
| `trend_xg` | 0.16 |
| `minutes_share_trend_horizon` | -0.112280701754 |
| `mv_recent_change_horizon` | 0.143100843641 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

