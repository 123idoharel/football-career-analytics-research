# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `115167` |
| player | Alex Telles |
| position | DEF |
| horizon | RS1_5 |
| algorithm | MLP |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.02764441818 |
| p(Elite) | 0.0435667037964 |
| p(Superstar) | 0.92878895998 |
| SHAP drivers | `xA per 90(-0.323393); mv_log_last_horizon(-0.253778); minutes_share_horizon(-0.208249)` |

## Feature values, that dataset's final selected set (39 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 22.540726 |
| `height_cm` | 181 |
| `minutes_share_horizon` | 0.850447 |
| `minutes_per_appearance_horizon` | 90.5986 |
| `weakest_season_minutes_share_horizon` | 0.476901 |
| `mv_log_last_horizon` | 17.50439 |
| `prior_paid_transfers_horizon` | 2 |
| `prior_max_paid_transfer_fee_log_horizon` | 15.810211 |
| `inj_days_out_horizon` | 43 |
| `tier1_minutes_share_horizon` | 0.122466 |
| `PAdj Interceptions` | 7.72402988437 |
| `PAdj Sliding tackles` | 0.570537618261 |
| `Defensive duels per 90` | 6.66056089503 |
| `Defensive duels won, %` | 60.8532106891 |
| `Shots blocked per 90` | 0.121589578015 |
| `Aerial duels per 90` | 3.29539345247 |
| `Aerial duels won, %` | 56.969825661 |
| `Passes per 90` | 39.7415009761 |
| `Accurate passes, %` | 78.9494658227 |
| `Progressive passes per 90` | 10.312601742 |
| `Accurate progressive passes, %` | 81.7828809844 |
| `Accurate long passes, %` | 54.0424721673 |
| `Progressive runs per 90` | 0.959370776393 |
| `Goals per 90` | 0.127667817991 |
| `xG per 90` | 0.106497221805 |
| `xA per 90` | 0.237574710918 |
| `Crosses per 90` | 4.60262276618 |
| `Accurate crosses, %` | 34.0673475804 |
| `Touches in box per 90` | 0.345242528908 |
| `Yellow cards per 90` | 0.166217900586 |
| `trend_padj_interceptions` | 1.2325 |
| `trend_aerial_won_pct` | 6.54 |
| `trend_progressive_passes` | -2.885 |
| `trend_xa` | -0.005 |
| `trend_defensive_duels_won_pct` | -5.87 |
| `minutes_share_trend_horizon` | 0.0423761609907 |
| `mv_recent_change_horizon` | 0.133531392625 |
| `mv_vs_prior_peak_horizon` | 0.133531392625 |
| `tier_direction_horizon` | -1 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

