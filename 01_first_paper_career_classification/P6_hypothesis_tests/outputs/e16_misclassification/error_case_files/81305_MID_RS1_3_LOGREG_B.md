# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `81305` |
| player | K. Kampl |
| position | MID |
| horizon | RS1_3 |
| algorithm | LOGREG |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.334710245948 |
| p(Elite) | 0.180934027773 |
| p(Superstar) | 0.484355726278 |
| SHAP drivers | `SHAP = N/A` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 24.72553 |
| `height_cm` | 178 |
| `minutes_share_horizon` | 0.724401 |
| `minutes_per_appearance_horizon` | 83.125 |
| `weakest_season_minutes_share_horizon` | 0.60098 |
| `mv_log_last_horizon` | 16.705882 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.811243 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 51.7117353383 |
| `Accurate passes, %` | 85.1077105539 |
| `Progressive passes per 90` | 8.70287368421 |
| `Long passes per 90` | 4.03311278195 |
| `Accurate long passes, %` | 54.0271315725 |
| `Passes to penalty area per 90` | 2.89388571429 |
| `Crosses per 90` | 1.40979849624 |
| `xA per 90` | 0.112902255639 |
| `Assists per 90` | 0.0676947368421 |
| `Smart passes per 90` | 2.4253593985 |
| `Dribbles per 90` | 3.04872330827 |
| `Successful dribbles, %` | 51.1108929857 |
| `Progressive runs per 90` | 1.50287368421 |
| `xG per 90` | 0.091845112782 |
| `Non-penalty goals per 90` | 0.0664105263158 |
| `Shots per 90` | 1.19193684211 |
| `Defensive duels per 90` | 6.13274135338 |
| `Defensive duels won, %` | 54.9665332556 |
| `PAdj Interceptions` | 6.19827368421 |
| `PAdj Sliding tackles` | 0.845777443609 |
| `Aerial duels per 90` | 1.66606616541 |
| `Aerial duels won, %` | 35.7706639655 |
| `Yellow cards per 90` | 0.153366917293 |
| `trend_progressive_passes` | -1.33 |
| `trend_xa` | 0.04 |
| `trend_xg` | -0.035 |
| `trend_padj_interceptions` | -0.025 |
| `minutes_share_trend_horizon` | -0.0351307189542 |
| `mv_vs_prior_peak_horizon` | 0.182321556794 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

