# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `278876` |
| player | F. Bernardeschi |
| position | MID |
| horizon | RS1_3 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.289125025272 |
| p(Elite) | 0.0693950504065 |
| p(Superstar) | 0.641479969025 |
| SHAP drivers | `mv_log_last_horizon(-0.267193); Shots per 90(-0.261893); Non-penalty goals per 90(-0.0910689)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 21.368925 |
| `height_cm` | 185 |
| `minutes_share_horizon` | 0.555361 |
| `minutes_per_appearance_horizon` | 65.4943 |
| `weakest_season_minutes_share_horizon` | 0.261404 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.50439 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 33.830965251 |
| `Accurate passes, %` | 80.95397502 |
| `Progressive passes per 90` | 5.4639031239 |
| `Long passes per 90` | 3.79386100386 |
| `Accurate long passes, %` | 59.9982397437 |
| `Passes to penalty area per 90` | 3.56812214812 |
| `Crosses per 90` | 2.35382239382 |
| `xA per 90` | 0.167525447525 |
| `Assists per 90` | 0.17118989119 |
| `Smart passes per 90` | 1.86107757108 |
| `Dribbles per 90` | 7.34341172341 |
| `Successful dribbles, %` | 49.2475326771 |
| `Progressive runs per 90` | 1.65848718849 |
| `xG per 90` | 0.210958230958 |
| `Non-penalty goals per 90` | 0.223488943489 |
| `Shots per 90` | 2.40075114075 |
| `Defensive duels per 90` | 5.2748964549 |
| `Defensive duels won, %` | 52.0951328238 |
| `PAdj Interceptions` | 4.24257985258 |
| `PAdj Sliding tackles` | 0.38952965953 |
| `Aerial duels per 90` | 1.21584064584 |
| `Aerial duels won, %` | 29.8532775489 |
| `Yellow cards per 90` | 0.239712179712 |
| `trend_progressive_passes` | 0.325 |
| `trend_xa` | 0.015 |
| `trend_xg` | 0.035 |
| `trend_padj_interceptions` | 1.12 |
| `minutes_share_trend_horizon` | -0.440935672515 |
| `mv_vs_prior_peak_horizon` | 0.287682072452 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

