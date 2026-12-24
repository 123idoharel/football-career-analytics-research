# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `18461` |
| player | R. Nainggolan |
| position | MID |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0428771562874 |
| p(Elite) | 0.00109883828554 |
| p(Superstar) | 0.956023931503 |
| SHAP drivers | `Accurate long passes, %(-0.178304); prior_paid_transfers_horizon(+0.16269); Shots per 90(-0.149532)` |

## Feature values, that dataset's final selected set (38 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 27.156742 |
| `height_cm` | 176 |
| `minutes_share_horizon` | 0.775731 |
| `minutes_per_appearance_horizon` | 83.9557 |
| `weakest_season_minutes_share_horizon` | 0.604678 |
| `mv_log_last_horizon` | 16.523561 |
| `prior_paid_transfers_horizon` | 4 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.453097 |
| `inj_days_out_horizon` | 185 |
| `tier1_minutes_share_horizon` | 1 |
| `Passes per 90` | 44.5814685262 |
| `Accurate passes, %` | 82.4815373795 |
| `Progressive passes per 90` | 7.40112250283 |
| `Long passes per 90` | 4.31604297022 |
| `Accurate long passes, %` | 67.1368211222 |
| `Passes to penalty area per 90` | 3.94086015831 |
| `Crosses per 90` | 2.58324236713 |
| `xA per 90` | 0.159917075009 |
| `Assists per 90` | 0.147437617791 |
| `Smart passes per 90` | 1.73514511873 |
| `Dribbles per 90` | 3.30961025254 |
| `Successful dribbles, %` | 57.16965315 |
| `Progressive runs per 90` | 1.16669053901 |
| `Non-penalty goals per 90` | 0.223193366001 |
| `Shots per 90` | 2.30772257821 |
| `Defensive duels per 90` | 5.25053071994 |
| `PAdj Interceptions` | 4.0314828496 |
| `PAdj Sliding tackles` | 2.17423595929 |
| `Aerial duels per 90` | 1.89943460234 |
| `Aerial duels won, %` | 37.5033101127 |
| `Yellow cards per 90` | 0.189776102525 |
| `trend_progressive_passes` | -0.2625 |
| `trend_xa` | 0.0475 |
| `trend_xg` | -0.04 |
| `trend_padj_interceptions` | 0.2325 |
| `minutes_share_trend_horizon` | -0.160087719298 |
| `mv_recent_change_horizon` | -0.624154309073 |
| `mv_vs_prior_peak_horizon` | -1.09861228867 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

