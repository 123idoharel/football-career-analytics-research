# Extreme error case — shape C

**Shape C:** y_true == Superstar AND y_pred != Superstar   (includes shape A)

| field | value |
|---|---|
| wyscout_id | `276371` |
| player | Bruno Fernandes |
| position | MID |
| horizon | RS1_5 |
| algorithm | XGB |
| true class | **Superstar** |
| predicted class | **Regular** |
| p(Regular) | 0.838046312332 |
| p(Elite) | 0.105609297752 |
| p(Superstar) | 0.0563444308937 |
| SHAP drivers | `mv_log_last_horizon(+0.160435); Accurate long passes, %(-0.0991739); tier1_minutes_share_horizon(-0.0367803)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 20.810404 |
| `height_cm` | 179 |
| `minutes_share_horizon` | 0.674383 |
| `minutes_per_appearance_horizon` | 81.4286 |
| `weakest_season_minutes_share_horizon` | 0.453086 |
| `mv_log_last_horizon` | 18.064006 |
| `prior_paid_transfers_horizon` | 4 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.087637 |
| `inj_days_out_horizon` | 14 |
| `tier1_minutes_share_horizon` | 0.404653 |
| `Passes per 90` | 47.182706331 |
| `Accurate passes, %` | 74.8738082778 |
| `Progressive passes per 90` | 9.00741037376 |
| `Long passes per 90` | 5.70438749047 |
| `Accurate long passes, %` | 50.9010761733 |
| `Passes to penalty area per 90` | 5.39560411899 |
| `Crosses per 90` | 3.53524103738 |
| `xA per 90` | 0.21795423341 |
| `Assists per 90` | 0.234399694889 |
| `Smart passes per 90` | 2.87554309687 |
| `Dribbles per 90` | 3.8296590389 |
| `Successful dribbles, %` | 53.5870880994 |
| `Progressive runs per 90` | 1.50986117468 |
| `Non-penalty goals per 90` | 0.261181540809 |
| `Shots per 90` | 2.90408009153 |
| `Defensive duels per 90` | 6.08883981693 |
| `PAdj Interceptions` | 4.21574218154 |
| `PAdj Sliding tackles` | 0.63055682685 |
| `Aerial duels per 90` | 1.91688939741 |
| `Aerial duels won, %` | 39.0768942938 |
| `Yellow cards per 90` | 0.207320366133 |
| `trend_progressive_passes` | 0.78689373297 |
| `trend_xa` | 0.0471559945504 |
| `trend_xg` | 0.117397820163 |
| `trend_padj_interceptions` | -1.12092983651 |
| `minutes_share_trend_horizon` | -0.343482207698 |
| `mv_recent_change_horizon` | 0.241162056817 |
| `mv_vs_prior_peak_horizon` | 0.241162056817 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

