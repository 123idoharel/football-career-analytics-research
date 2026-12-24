# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `68886` |
| player | D. Blind |
| position | DEF |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.147602155805 |
| p(Elite) | 0.0343064926565 |
| p(Superstar) | 0.818091332912 |
| SHAP drivers | `Accurate progressive passes, %(-0.308204); minutes_share_horizon(-0.159435); Passes per 90(-0.109343)` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 25.311431 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.776578 |
| `minutes_per_appearance_horizon` | 91.1185 |
| `weakest_season_minutes_share_horizon` | 0.573392 |
| `mv_log_last_horizon` | 16.523561 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 16.677711 |
| `inj_days_out_horizon` | 155 |
| `tier1_minutes_share_horizon` | 0.427689 |
| `PAdj Interceptions` | 8.40863832209 |
| `PAdj Sliding tackles` | 0.397314852451 |
| `Defensive duels per 90` | 8.1873099748 |
| `Defensive duels won, %` | 71.045783734 |
| `Shots blocked per 90` | 0.387483944395 |
| `Aerial duels per 90` | 3.34446467767 |
| `Aerial duels won, %` | 47.0466330937 |
| `Passes per 90` | 67.5732688399 |
| `Accurate passes, %` | 88.3258545061 |
| `Progressive passes per 90` | 18.671949435 |
| `Accurate progressive passes, %` | 86.5566396716 |
| `Accurate long passes, %` | 57.8240003364 |
| `Progressive runs per 90` | 1.38830745468 |
| `Goals per 90` | 0.0582692464027 |
| `xG per 90` | 0.0549142346151 |
| `xA per 90` | 0.0816632794082 |
| `Crosses per 90` | 1.17099097634 |
| `Accurate crosses, %` | 31.8798174511 |
| `Touches in box per 90` | 0.577273392407 |
| `Yellow cards per 90` | 0.0646841720185 |
| `trend_padj_interceptions` | -0.245 |
| `trend_aerial_won_pct` | 5.1875 |
| `trend_progressive_passes` | 2.445 |
| `trend_xa` | -0.0075 |
| `trend_defensive_duels_won_pct` | -4.38 |
| `minutes_share_trend_horizon` | -0.170160443845 |
| `mv_recent_change_horizon` | -0.287682072452 |
| `mv_vs_prior_peak_horizon` | -0.470003629246 |
| `tier_direction_horizon` | -1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

