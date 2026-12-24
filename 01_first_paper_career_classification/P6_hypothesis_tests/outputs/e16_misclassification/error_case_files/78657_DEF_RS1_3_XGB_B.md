# Extreme error case — shape B

**Shape B:** y_true == Regular    AND y_pred == Superstar

| field | value |
|---|---|
| wyscout_id | `78657` |
| player | Alex Sandro |
| position | DEF |
| horizon | RS1_3 |
| algorithm | XGB |
| true class | **Regular** |
| predicted class | **Superstar** |
| p(Regular) | 0.0229917652905 |
| p(Elite) | 0.0115933706984 |
| p(Superstar) | 0.965414822102 |
| SHAP drivers | `mv_log_last_horizon(-0.344123); prior_max_paid_transfer_fee_log_horizon(-0.122372); Progressive passes per 90(-0.0887652)` |

## Feature values, that dataset's final selected set (36 features)

| feature | value |
|---|---:|
| `age_at_first_observed_rs` | 24.427105 |
| `height_cm` | 180 |
| `minutes_share_horizon` | 0.614425 |
| `weakest_season_minutes_share_horizon` | 0.466959 |
| `mv_log_last_horizon` | 17.622173 |
| `prior_paid_transfers_horizon` | 3 |
| `prior_max_paid_transfer_fee_log_horizon` | 17.147715 |
| `inj_days_out_horizon` | 42 |
| `tier1_minutes_share_horizon` | 1 |
| `PAdj Interceptions` | 6.48631186548 |
| `PAdj Sliding tackles` | 1.11701459391 |
| `Defensive duels per 90` | 7.93680837563 |
| `Defensive duels won, %` | 61.3345186199 |
| `Aerial duels per 90` | 3.46913705584 |
| `Aerial duels won, %` | 59.6664789313 |
| `Passes per 90` | 51.938151967 |
| `Accurate passes, %` | 84.3310594594 |
| `Progressive passes per 90` | 9.83591370558 |
| `Accurate progressive passes, %` | 82.5811428226 |
| `Long passes per 90` | 4.46670050761 |
| `Accurate long passes, %` | 64.5347928694 |
| `Progressive runs per 90` | 1.95572335025 |
| `Goals per 90` | 0.127814086294 |
| `xG per 90` | 0.0496589467005 |
| `xA per 90` | 0.128756345178 |
| `Crosses per 90` | 4.4702569797 |
| `Accurate crosses, %` | 42.8095395752 |
| `Touches in box per 90` | 1.4420463198 |
| `Yellow cards per 90` | 0.270412436548 |
| `trend_padj_interceptions` | -2.435 |
| `trend_progressive_passes` | 0.08 |
| `trend_xa` | -0.08 |
| `trend_defensive_duels_won_pct` | -6.75 |
| `minutes_share_trend_horizon` | 0.0634502923977 |
| `mv_vs_prior_peak_horizon` | 0.251314428281 |
| `tier_direction_horizon` | 0 |

## Reading

Descriptive only. Candidate readings of why an early-career profile may have produced an incorrect long-term prediction: late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

