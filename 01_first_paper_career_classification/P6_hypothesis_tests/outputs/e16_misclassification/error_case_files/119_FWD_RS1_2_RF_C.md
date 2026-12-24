# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `119` |
| player | L. Messi |
| position | FWD |
| horizon | RS1_2 |
| algorithm | RF |
| true class | **Superstar** |
| predicted class | **Elite** |
| p(Regular) | 0.341663333432 |
| p(Elite) | 0.372088797208 |
| p(Superstar) | 0.28624786936 |
| SHAP drivers | `mv_log_last_horizon(+0.102755); Non-penalty goals per 90(+0.0580001); Shots per 90(+0.0340148)` |

## Feature values, that dataset's final selected set (33 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 28.019165 |
| `minutes_share_horizon` | 0.84386 |
| `minutes_per_appearance_horizon` | 86.1493 |
| `mv_log_last_horizon` | 18.603002 |
| `prior_paid_transfers_horizon` | 0 |
| `prior_max_paid_transfer_fee_log_horizon` | 0 |
| `tier1_minutes_share_horizon` | 1 |
| `Non-penalty goals per 90` | 0.842210672211 |
| `xG per 90` | 0.765301455301 |
| `Shots per 90` | 5.14361746362 |
| `Shots on target, %` | 45.7588290327 |
| `Touches in box per 90` | 4.67562716563 |
| `Offensive duels per 90` | 20.1603534304 |
| `xA per 90` | 0.358995148995 |
| `Assists per 90` | 0.372286902287 |
| `Passes to penalty area per 90` | 8.38778932779 |
| `Crosses per 90` | 0.874698544699 |
| `Dribbles per 90` | 11.5881427581 |
| `Successful dribbles, %` | 54.5063649368 |
| `Progressive runs per 90` | 2.7297990298 |
| `Aerial duels per 90` | 0.747789327789 |
| `Aerial duels won, %` | 24.9919533668 |
| `Passes per 90` | 52.0825017325 |
| `Accurate passes, %` | 81.9775605791 |
| `Defensive duels per 90` | 1.99482328482 |
| `PAdj Interceptions` | 1.02859320859 |
| `Fouls suffered per 90` | 2.07442134442 |
| `trend_touches_in_box` | 0.56 |
| `trend_xa` | -0.1 |
| `trend_dribbles` | -1.18 |
| `minutes_share_trend_horizon` | 0.033918128655 |
| `mv_recent_change_horizon` | 0 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

