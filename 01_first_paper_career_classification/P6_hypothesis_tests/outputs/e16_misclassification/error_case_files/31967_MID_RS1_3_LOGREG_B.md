# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `31967` |
| player | G. Bonaventura |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.230163180142 |
| p(Elite) | 0.332318777049 |
| p(Superstar) | 0.437518042809 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 25.856263 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.714717 |
| `minutes_per_appearance_horizon` | 86.2706 |
| `weakest_season_minutes_share_horizon` | 0.482456 |
| `mv_log_last_horizon` | 16.951005 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.483218 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 43.6917591709 |
| `Accurate passes, %` | 84.8285788601 |
| `Progressive passes per 90` | 6.39559661803 |
| `Long passes per 90` | 2.58947497614 |
| `Accurate long passes, %` | 62.0864693801 |
| `Passes to penalty area per 90` | 3.14260602755 |
| `Crosses per 90` | 2.01186690304 |
| `xA per 90` | 0.147327151234 |
| `Assists per 90` | 0.170947770353 |
| `Smart passes per 90` | 1.71590072276 |
| `Dribbles per 90` | 6.2487617619 |
| `Successful dribbles, %` | 57.5676322924 |
| `Progressive runs per 90` | 1.61002181917 |
| `xG per 90` | 0.195413882449 |
| `Non-penalty goals per 90` | 0.208318559935 |
| `Shots per 90` | 2.56565389336 |
| `Defensive duels per 90` | 4.79823401064 |
| `Defensive duels won, %` | 56.2625976561 |
| `PAdj Interceptions` | 4.63249965908 |
| `PAdj Sliding tackles` | 0.11422337379 |
| `Aerial duels per 90` | 2.30544797491 |
| `Aerial duels won, %` | 35.6360299896 |
| `Yellow cards per 90` | 0.170947770353 |
| `trend_progressive_passes` | -1.225 |
| `trend_xa` | -0.05 |
| `trend_xg` | -0.04 |
| `trend_padj_interceptions` | -0.77 |
| `minutes_share_trend_horizon` | 0.100730994152 |
| `mv_vs_prior_peak_horizon` | -0.0425596144188 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

