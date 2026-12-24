# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `18461` |
| player | R. Nainggolan |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.146975605908 |
| p(Elite) | 0.318921051169 |
| p(Superstar) | 0.534103342923 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 27.156742 |
| `height_cm` | 176 |
| `minutes_share_horizon` | 0.875439 |
| `minutes_per_appearance_horizon` | 87.2039 |
| `weakest_season_minutes_share_horizon` | 0.799415 |
| `mv_log_last_horizon` | 17.622173 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.523561 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 45.1386350479 |
| `Accurate passes, %` | 82.5934620821 |
| `Progressive passes per 90` | 7.94416833667 |
| `Long passes per 90` | 4.31837007348 |
| `Accurate long passes, %` | 67.9786671101 |
| `Passes to penalty area per 90` | 3.78556000891 |
| `Crosses per 90` | 2.35146292585 |
| `xA per 90` | 0.154618125139 |
| `Assists per 90` | 0.138490313961 |
| `Smart passes per 90` | 2.12089512358 |
| `Dribbles per 90` | 3.27543531507 |
| `Successful dribbles, %` | 58.7133554362 |
| `Progressive runs per 90` | 0.910596749054 |
| `xG per 90` | 0.151614339791 |
| `Non-penalty goals per 90` | 0.210574482298 |
| `Shots per 90` | 2.09632375863 |
| `Defensive duels per 90` | 5.79071698953 |
| `Defensive duels won, %` | 59.5135367381 |
| `PAdj Interceptions` | 4.2652326876 |
| `PAdj Sliding tackles` | 2.27669784012 |
| `Aerial duels per 90` | 1.99419505678 |
| `Aerial duels won, %` | 39.2011635643 |
| `Yellow cards per 90` | 0.201017590737 |
| `trend_progressive_passes` | -1.305 |
| `trend_xa` | 0.08 |
| `trend_xg` | -0.045 |
| `trend_padj_interceptions` | -0.875 |
| `minutes_share_trend_horizon` | -0.114035087719 |
| `mv_vs_prior_peak_horizon` | 0.117783035656 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

