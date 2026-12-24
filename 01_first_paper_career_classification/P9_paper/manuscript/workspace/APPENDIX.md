# Appendix

> Every table in this appendix is reproduced from the two frozen experiment result sets and
> the sealed joint comparison. The RAW arm is frozen at root
> `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` (249 artefacts), the
> NORMALIZED arm at `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f`
> (168 artefacts), and the joint comparison at
> `1a88227d3c1448276a398bb9e2e034fbc4eaa0549b894d084590c9b662d19d41` (97 artefacts). No value
> in this appendix was recomputed, re-tuned or re-evaluated; the source file for each table is
> named beneath it. Throughout, **RAW** denotes the original representation and
> **NORMALIZED** the season-and-position context-adjusted representation, and every reported
> difference is defined as **NORMALIZED minus RAW**.

**Contents**

- **Appendix A** — Dataset, population and feature documentation
- **Appendix B** — Model training and tuning documentation
- **Appendix C** — Cross-validation results
- **Appendix D** — Held-out test-set results
- **Appendix E** — Explainability (SHAP) results
- **Appendix F** — Misclassification analysis
- **Appendix G** — Statistical comparison of algorithms
- **Appendix H** — Paired comparison of the two data representations
- **Appendix I** — Reproducibility record

---

## Appendix A — Dataset, population and feature documentation

### A.1 Competition universe and research-season definitions

| Element | Specification |
|---|---|
| Study period | 2015/16 to 2025/26 (eleven seasons) |
| Source corpus | 2,044 league-season files; 533,198 qualifying senior player-league-season rows; 150,238 players; 217 senior leagues |
| Input competition universe (8) | Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie, Primeira Liga, EFL Championship |
| Tier 1 (5) | Premier League, La Liga, Serie A, Bundesliga, Ligue 1 |
| Tier 2 (3) | Eredivisie, Primeira Liga, EFL Championship |
| Domestic outcome universe | Tier 1 only. League-independent evidence (Ballon d'Or, Yashin Trophy, FIFPRO World 11, Champions League awards, European Golden Shoe, worldwide market-value standing) applies regardless of domestic league |
| Qualifying season | >= 450 league minutes for a senior team in one of the eight competitions; youth, academy, reserve and B teams excluded |
| Eligibility | >= 6 qualifying research seasons |
| Research-season clock | Dense consecutive numbering of a player's qualifying seasons inside the universe; calendar gaps are not filled |
| Observation windows | RS1, RS1-2, RS1-3, RS1-5 |
| Nominal outcome window | RS6 to RS10 |
| Realized outcome window | RS6 to the last observed qualifying season, capped at RS10 (length 1 to 5) |
| Class priority | Superstar, then Elite, then Regular; strict |
| Eligible population | 2,101 players |

*Source: `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md`; `FINAL_POPULATION_DEFINITION.md`;*
*`data/verify_q1_player_level.csv` (2,101 rows).*

The senior-team filter removed 77,836 player-seasons across 1,197 (league, club) pairs. One
false positive was detected and corrected: the reserve-team name pattern also matched
Willem II, a senior Eredivisie club, which had silently removed eight eligible players.

### A.2 Sequential construction of the input competition universe

| Step | Universe | Leagues | Eligible players | Benchmark Superstars | % | Benchmark Elites | % |
|---|---|---:|---:|---:|---:|---:|---:|
| U0 | Top five only | 5 | 1,324 | 73 | 90.1 | 222 | 75.5 |
| U1 | + Eredivisie | 6 | 1,518 | 73 | 90.1 | 232 | 78.9 |
| U2 | + Primeira Liga | 7 | 1,685 | 75 | 92.6 | 241 | 82.0 |
| U3 | + EFL Championship (final) | 8 | **2,101** | **77** | **95.1** | **248** | **84.4** |

*Benchmark: 81 reference Superstars and 294 reference Elites, compiled on the all-senior-career*
*chronology and used only as an external coverage yardstick, never to construct a candidate*
*universe. The percentages are benchmark coverage, not classification accuracy.*

The four benchmark Superstars the eight-competition universe does not reach, and the
competitions that would be required to reach them:

| Player | Position | Qualifying seasons inside the universe | Short by | Early-career leagues outside the universe |
|---|---|---:|---:|---|
| Khvicha Kvaratskhelia | FWD | 4 | 2 | Erovnuli Liga (x2), Russian Premier League (x3) |
| Deniz Undav | FWD | 4 | 2 | 3. Liga (x2), Belgian First Division B (x1) |
| Artem Dovbyk | FWD | 2 | 4 | Ukrainian Premier League (x4), Superliga (x1) |
| Mateo Retegui | FWD | 2 | 4 | Argentine Primera Division (x5), Saudi Pro League (x1) |

Reaching 100% benchmark Superstar coverage would require four separate additional
competitions, one player each, including a German third division, and would widen the
cross-competition comparability band from 9.2x to 25.4x. No competition added beyond the
Championship recovers a further benchmark Superstar.

### A.3 Class distribution of the eligible population

| Class | Players | % |
|---|---:|---:|
| Superstar | 74 | 3.52 |
| Elite | 374 | 17.80 |
| Regular | 1,653 | 78.68 |
| **Total** | **2,101** | **100.00** |

Class ratio 1 : 5.1 : 22.3 (Superstar : Elite : Regular).

**By career-wide position** (the position used by the population definition, not the
per-window modelling cohort):

| Position | Eligible | Superstar | % | Elite | % | Regular | % |
|---|---:|---:|---:|---:|---:|---:|---:|
| GK | 135 | 10 | 7.41 | 37 | 27.41 | 88 | 65.19 |
| DEF | 823 | 21 | 2.55 | 114 | 13.85 | 688 | 83.60 |
| MID | 664 | 24 | 3.61 | 125 | 18.83 | 515 | 77.56 |
| FWD | 479 | 19 | 3.97 | 98 | 20.46 | 362 | 75.57 |

### A.4 Realized outcome-window length and class rates

| Outcome seasons observed | Players | Superstar | % | Elite | % | Regular | % |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 585 | 2 | 0.34 | 31 | 5.30 | 552 | 94.36 |
| 2 | 485 | 3 | 0.62 | 55 | 11.34 | 427 | 88.04 |
| 3 | 360 | 14 | 3.89 | 63 | 17.50 | 283 | 78.61 |
| 4 | 293 | 10 | 3.41 | 80 | 27.30 | 203 | 69.28 |
| 5 | 378 | 45 | **11.90** | 145 | **38.36** | 188 | 49.74 |

The Superstar rate spans 11.56 percentage points between the shortest and longest realized
outcome window, a 35.0-fold difference; the Elite rate spans 33.06 points, a 7.24-fold
difference. The progression is monotonically non-decreasing in outcome-window length. This is
the steepest confounder in the design and it constrains how every absolute performance figure
in this study is read. Because the population, the labels and the train/test split are
identical in both representations, it cannot account for any difference between them.

### A.5 The 65 candidate features

`Component D` marks membership of the 16-feature development component used to evaluate the
second part of H2; it is an overlay on the six families, not a seventh family, which is why
three of its members carry Market or Context family labels. `Normalized` marks the features
whose values are replaced by robust context-adjusted scores in the NORMALIZED representation.

| # | Feature | Family | Component D | Positions | First window |
|---:|---|---|:-:|---|---|
| 1 | `Aerial duels per 90` | Traditional |  | GK . DEF Y MID Y FWD Y | RS1 |
| 2 | `Assists per 90` | Traditional |  | GK . DEF . MID Y FWD Y | RS1 |
| 3 | `Average long pass length, m` | Traditional |  | GK Y DEF . MID . FWD . | RS1 |
| 4 | `Conceded goals per 90` | Traditional |  | GK Y DEF . MID . FWD . | RS1 |
| 5 | `Crosses per 90` | Traditional |  | GK . DEF Y MID Y FWD Y | RS1 |
| 6 | `Defensive duels per 90` | Traditional |  | GK . DEF Y MID Y FWD Y | RS1 |
| 7 | `Dribbles per 90` | Traditional |  | GK . DEF . MID Y FWD Y | RS1 |
| 8 | `Exits per 90` | Traditional |  | GK Y DEF . MID . FWD . | RS1 |
| 9 | `Fouls suffered per 90` | Traditional |  | GK . DEF . MID . FWD Y | RS1 |
| 10 | `Goals per 90` | Traditional |  | GK . DEF Y MID . FWD . | RS1 |
| 11 | `Long passes per 90` | Traditional |  | GK Y DEF Y MID Y FWD . | RS1 |
| 12 | `Non-penalty goals per 90` | Traditional |  | GK . DEF . MID Y FWD Y | RS1 |
| 13 | `Offensive duels per 90` | Traditional |  | GK . DEF . MID . FWD Y | RS1 |
| 14 | `Passes per 90` | Traditional |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 15 | `Passes to penalty area per 90` | Traditional |  | GK . DEF . MID Y FWD Y | RS1 |
| 16 | `Progressive passes per 90` | Traditional |  | GK . DEF Y MID Y FWD . | RS1 |
| 17 | `Progressive runs per 90` | Traditional |  | GK . DEF Y MID Y FWD Y | RS1 |
| 18 | `Shots blocked per 90` | Traditional |  | GK . DEF Y MID . FWD . | RS1 |
| 19 | `Shots per 90` | Traditional |  | GK . DEF . MID Y FWD Y | RS1 |
| 20 | `Smart passes per 90` | Traditional |  | GK . DEF . MID Y FWD . | RS1 |
| 21 | `Touches in box per 90` | Traditional |  | GK . DEF Y MID . FWD Y | RS1 |
| 22 | `Yellow cards per 90` | Traditional |  | GK . DEF Y MID Y FWD . | RS1 |
| 23 | `Accurate crosses, %` | Advanced |  | GK . DEF Y MID . FWD . | RS1 |
| 24 | `Accurate long passes, %` | Advanced |  | GK Y DEF Y MID Y FWD . | RS1 |
| 25 | `Accurate passes, %` | Advanced |  | GK . DEF Y MID Y FWD Y | RS1 |
| 26 | `Accurate progressive passes, %` | Advanced |  | GK . DEF Y MID . FWD . | RS1 |
| 27 | `Accurate short / medium passes, %` | Advanced |  | GK Y DEF . MID . FWD . | RS1 |
| 28 | `Aerial duels won, %` | Advanced |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 29 | `clean_sheet_rate` | Advanced |  | GK Y DEF . MID . FWD . | RS1 |
| 30 | `Defensive duels won, %` | Advanced |  | GK . DEF Y MID Y FWD Y | RS1 |
| 31 | `PAdj Interceptions` | Advanced |  | GK . DEF Y MID Y FWD Y | RS1 |
| 32 | `PAdj Sliding tackles` | Advanced |  | GK . DEF Y MID Y FWD . | RS1 |
| 33 | `Prevented goals per 90` | Advanced |  | GK Y DEF . MID . FWD . | RS1 |
| 34 | `Save rate, %` | Advanced |  | GK Y DEF . MID . FWD . | RS1 |
| 35 | `Shots on target, %` | Advanced |  | GK . DEF . MID . FWD Y | RS1 |
| 36 | `Successful dribbles, %` | Advanced |  | GK . DEF . MID Y FWD Y | RS1 |
| 37 | `xA per 90` | Advanced |  | GK . DEF Y MID Y FWD Y | RS1 |
| 38 | `xG against per 90` | Advanced |  | GK Y DEF . MID . FWD . | RS1 |
| 39 | `xG per 90` | Advanced |  | GK . DEF Y MID Y FWD Y | RS1 |
| 40 | `minutes_share_trend_horizon` | Development | Y | GK Y DEF Y MID Y FWD Y | RS1-2 |
| 41 | `trend_aerial_won_pct` | Development | Y | GK . DEF Y MID . FWD . | RS1-2 |
| 42 | `trend_avg_long_pass_length` | Development | Y | GK Y DEF . MID . FWD . | RS1-2 |
| 43 | `trend_clean_sheet_rate` | Development | Y | GK Y DEF . MID . FWD . | RS1-2 |
| 44 | `trend_defensive_duels_won_pct` | Development | Y | GK . DEF Y MID . FWD . | RS1-2 |
| 45 | `trend_dribbles` | Development | Y | GK . DEF . MID . FWD Y | RS1-2 |
| 46 | `trend_exits` | Development | Y | GK Y DEF . MID . FWD . | RS1-2 |
| 47 | `trend_padj_interceptions` | Development | Y | GK . DEF Y MID Y FWD . | RS1-2 |
| 48 | `trend_progressive_passes` | Development | Y | GK . DEF Y MID Y FWD . | RS1-2 |
| 49 | `trend_save_rate` | Development | Y | GK Y DEF . MID . FWD . | RS1-2 |
| 50 | `trend_touches_in_box` | Development | Y | GK . DEF . MID . FWD Y | RS1-2 |
| 51 | `trend_xa` | Development | Y | GK . DEF Y MID Y FWD Y | RS1-2 |
| 52 | `trend_xg` | Development | Y | GK . DEF . MID Y FWD Y | RS1-2 |
| 53 | `inj_days_out_horizon` | Context |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 54 | `minutes_per_appearance_horizon` | Context |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 55 | `minutes_share_horizon` | Context |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 56 | `tier1_minutes_share_horizon` | Context |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 57 | `tier_direction_horizon` | Context | Y | GK Y DEF Y MID Y FWD Y | RS1-2 |
| 58 | `weakest_season_minutes_share_horizon` | Context |  | GK Y DEF Y MID Y FWD Y | RS1-2 |
| 59 | `mv_log_last_horizon` | Market |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 60 | `mv_recent_change_horizon` | Market | Y | GK Y DEF Y MID Y FWD Y | RS1-2 |
| 61 | `mv_vs_prior_peak_horizon` | Market | Y | GK Y DEF Y MID Y FWD Y | RS1-3 |
| 62 | `prior_max_paid_transfer_fee_log_horizon` | Market |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 63 | `prior_paid_transfers_horizon` | Market |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 64 | `age_at_first_observed_rs` | Physical |  | GK Y DEF Y MID Y FWD Y | RS1 |
| 65 | `height_cm` | Physical |  | GK Y DEF Y MID Y FWD Y | RS1 |

*Source: `e18_freeze/results/shap/feature_family_map.csv` (65 rows, taxonomy version 2);*
*`e18_freeze/results/feature_sets/anova_scores.csv` (559 rows) for positional availability.*

**Family totals.** Traditional 22, Advanced 17, Development 13, Context 6, Market 5,
Physical 2; total 65. The Advanced family comprises six derived quality or
expectation-relative measures and eleven success-rate measures.

### A.6 Construction of the engineered features

| Feature | Construction |
|---|---|
| `minutes_share_horizon` | window minutes played divided by window available minutes, where available minutes are `max(matches played) * 90` per league-season; clipped to [0, 1.05] |
| `weakest_season_minutes_share_horizon` | the minimum per-season minutes share over the window |
| `minutes_per_appearance_horizon` | window minutes divided by window appearances |
| `tier1_minutes_share_horizon` | window minutes in the top five divided by total window minutes; strictly between 0 and 1 for a season split across tiers |
| `tier_direction_horizon` | direction of competitive-tier movement across the window |
| `inj_days_out_horizon` | documented days absent through injury across the window |
| `mv_log_last_horizon` | `log1p` of the last market valuation observed inside the window |
| `mv_recent_change_horizon` | most recent change in valuation inside the window |
| `mv_vs_prior_peak_horizon` | current valuation against the prior peak inside the window; structurally undefined before three seasons, where it would restate the recent-change feature |
| `prior_paid_transfers_horizon` | count of prior permanent fee-paying transfers at the window cutoff |
| `prior_max_paid_transfer_fee_log_horizon` | `log1p` of the highest prior fee, read at the last research season of the window |
| `age_at_first_observed_rs` | age at the first observed research season; verified identical for 2,101 of 2,101 players across all four windows |
| `height_cm` | height in centimetres |
| `trend_*`, `minutes_share_trend_horizon` | value in the final research season of the window minus the mean of the preceding research seasons in the window; undefined at RS1 |

Market-value features read only research seasons at or before the window cutoff; there is no
future fallback. The only fallback is from end-of-season to start-of-season valuation within
the same research season. The transfer-fee field was verified rather than assumed: zero nulls
in 47,572 universe rows, `max_fee == 0` exactly when `paid_count == 0`, the running maximum
never decreases for any of 14,014 players, every fee date at or before its row cutoff (zero
violations in 28,604 dated rows), and recomputation from source matched 400 of 400 sampled
rows. `log1p` reduces the raw fee skew from 5.12 to -0.33.

**Two measurement limitations carried into the Limitations section.** The available-minutes
denominator is inflated by play-offs in the Championship and the Eredivisie, which slightly
deflates those players' minutes shares; the convention is retained for consistency with the
population artefact. Injury days are a lower bound: a zero means nothing documented, not
never injured.

### A.7 Observed missingness in the sixteen constructed datasets

No imputation was performed at build time. Imputation occurs once, inside each fit, on the
rows being fitted.

| Column | Datasets affected | Missing values | Worst dataset | Cause |
|---|---:|---:|---:|---|
| `Accurate crosses, %` | 4 | 98 | 8.93% | structural - zero denominator over the window |
| `mv_log_last_horizon` | 12 | 58 | 1.76% | source gap - no valuation inside the window |
| `mv_recent_change_horizon` | 9 | 52 | 2.01% | source gap |
| `mv_vs_prior_peak_horizon` | 6 | 16 | 0.61% | source gap |
| `Aerial duels won, %` | 2 | 3 | 1.48% | structural - zero denominator |

A zero is always a real observed zero and never a fill. Structural absences — the trend
features at RS1 and `mv_vs_prior_peak_horizon` at RS1 and RS1-2 — are absent columns, not
zeros and not missing values.

### A.8 The sixteen modelling datasets

| Dataset | Position | Window | n | Regular | Elite | Superstar | Candidate features | Selected, RAW | Selected, NORMALIZED |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| GK RS1 | GK | RS1 | 135 | 88 | 37 | 10 | 21 | 17 | 18 |
| GK RS1-2 | GK | RS1-2 | 135 | 88 | 37 | 10 | 29 | 22 | 25 |
| GK RS1-3 | GK | RS1-3 | 135 | 88 | 37 | 10 | 30 | 23 | 25 |
| GK RS1-5 | GK | RS1-5 | 135 | 88 | 37 | 10 | 30 | 25 | 26 |
| DEF RS1 | DEF | RS1 | 795 | 656 | 116 | 23 | 30 | 26 | 26 |
| DEF RS1-2 | DEF | RS1-2 | 804 | 672 | 111 | 21 | 39 | 30 | 32 |
| DEF RS1-3 | DEF | RS1-3 | 801 | 670 | 109 | 22 | 40 | 36 | 36 |
| DEF RS1-5 | DEF | RS1-5 | 812 | 680 | 110 | 22 | 40 | 39 | 38 |
| MID RS1 | MID | RS1 | 681 | 540 | 116 | 25 | 32 | 23 | 23 |
| MID RS1-2 | MID | RS1-2 | 664 | 526 | 113 | 25 | 40 | 35 | 35 |
| MID RS1-3 | MID | RS1-3 | 658 | 519 | 115 | 24 | 41 | 38 | 38 |
| MID RS1-5 | MID | RS1-5 | 655 | 515 | 117 | 23 | 41 | 38 | 39 |
| FWD RS1 | FWD | RS1 | 490 | 369 | 105 | 16 | 30 | 29 | 29 |
| FWD RS1-2 | FWD | RS1-2 | 498 | 367 | 113 | 18 | 38 | 33 | 33 |
| FWD RS1-3 | FWD | RS1-3 | 507 | 376 | 113 | 18 | 39 | 35 | 35 |
| FWD RS1-5 | FWD | RS1-5 | 499 | 370 | 110 | 19 | 39 | 35 | 36 |

*Source: `e18_freeze/results/tables/TABLE_A.csv` in each arm (16 rows each).*

Cohort membership changes between windows because the positional group is reassigned from
the minutes actually played inside each window. The class composition shown is that of the
full cohort; the held-out portion of every cohort is given in Appendix B.4.

### A.9 Final selected feature sets

The sets below are those fitted on the complete training cohort of each dataset after ANOVA
screening and correlation pruning. Feature selection was additionally repeated inside every
training fold during cross-validation; the per-fold retention frequencies are in the frozen
stability artefacts.

**GK RS1** — RAW 17 features, NORMALIZED 18, intersection 16.

> *Shared:* `Accurate long passes, %`, `Aerial duels won, %`, `Conceded goals per 90`, `Exits per 90`, `Long passes per 90`, `age_at_first_observed_rs`, `clean_sheet_rate`, `height_cm`, `inj_days_out_horizon`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `mv_log_last_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `xG against per 90`
>
> *RAW only:* `Save rate, %`
>
> *NORMALIZED only:* `Accurate short / medium passes, %`, `Prevented goals per 90`

**GK RS1-2** — RAW 22 features, NORMALIZED 25, intersection 22.

> *Shared:* `Accurate long passes, %`, `Aerial duels won, %`, `Conceded goals per 90`, `Exits per 90`, `Long passes per 90`, `Prevented goals per 90`, `Save rate, %`, `age_at_first_observed_rs`, `clean_sheet_rate`, `height_cm`, `inj_days_out_horizon`, `minutes_per_appearance_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_avg_long_pass_length`, `trend_clean_sheet_rate`, `trend_save_rate`, `weakest_season_minutes_share_horizon`
>
> *NORMALIZED only:* `Accurate short / medium passes, %`, `Passes per 90`, `xG against per 90`

**GK RS1-3** — RAW 23 features, NORMALIZED 25, intersection 23.

> *Shared:* `Accurate long passes, %`, `Aerial duels won, %`, `Conceded goals per 90`, `Exits per 90`, `Long passes per 90`, `Prevented goals per 90`, `Save rate, %`, `age_at_first_observed_rs`, `clean_sheet_rate`, `height_cm`, `inj_days_out_horizon`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_avg_long_pass_length`, `trend_clean_sheet_rate`, `trend_exits`, `weakest_season_minutes_share_horizon`
>
> *NORMALIZED only:* `Accurate short / medium passes, %`, `Passes per 90`

**GK RS1-5** — RAW 25 features, NORMALIZED 26, intersection 25.

> *Shared:* `Accurate long passes, %`, `Average long pass length, m`, `Conceded goals per 90`, `Exits per 90`, `Long passes per 90`, `Passes per 90`, `Prevented goals per 90`, `Save rate, %`, `age_at_first_observed_rs`, `clean_sheet_rate`, `height_cm`, `inj_days_out_horizon`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_avg_long_pass_length`, `trend_exits`, `trend_save_rate`, `weakest_season_minutes_share_horizon`
>
> *NORMALIZED only:* `Aerial duels won, %`

**DEF RS1** — RAW 26 features, NORMALIZED 26, intersection 26.

> *Shared:* `Accurate crosses, %`, `Accurate long passes, %`, `Accurate passes, %`, `Accurate progressive passes, %`, `Defensive duels per 90`, `Defensive duels won, %`, `Goals per 90`, `PAdj Interceptions`, `PAdj Sliding tackles`, `Passes per 90`, `Progressive passes per 90`, `Progressive runs per 90`, `Shots blocked per 90`, `Touches in box per 90`, `Yellow cards per 90`, `age_at_first_observed_rs`, `height_cm`, `inj_days_out_horizon`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `mv_log_last_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `xA per 90`, `xG per 90`

**DEF RS1-2** — RAW 30 features, NORMALIZED 32, intersection 29.

> *Shared:* `Accurate long passes, %`, `Accurate passes, %`, `Accurate progressive passes, %`, `Aerial duels won, %`, `Crosses per 90`, `Defensive duels per 90`, `Defensive duels won, %`, `Goals per 90`, `Long passes per 90`, `PAdj Interceptions`, `PAdj Sliding tackles`, `Passes per 90`, `Progressive passes per 90`, `Yellow cards per 90`, `age_at_first_observed_rs`, `height_cm`, `inj_days_out_horizon`, `minutes_share_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_aerial_won_pct`, `trend_defensive_duels_won_pct`, `trend_padj_interceptions`, `trend_progressive_passes`, `xG per 90`
>
> *RAW only:* `xA per 90`
>
> *NORMALIZED only:* `Accurate crosses, %`, `Progressive runs per 90`, `Touches in box per 90`

**DEF RS1-3** — RAW 36 features, NORMALIZED 36, intersection 36.

> *Shared:* `Accurate crosses, %`, `Accurate long passes, %`, `Accurate passes, %`, `Accurate progressive passes, %`, `Aerial duels per 90`, `Aerial duels won, %`, `Crosses per 90`, `Defensive duels per 90`, `Defensive duels won, %`, `Goals per 90`, `Long passes per 90`, `PAdj Interceptions`, `PAdj Sliding tackles`, `Passes per 90`, `Progressive passes per 90`, `Progressive runs per 90`, `Touches in box per 90`, `Yellow cards per 90`, `age_at_first_observed_rs`, `height_cm`, `inj_days_out_horizon`, `minutes_share_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_vs_prior_peak_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_defensive_duels_won_pct`, `trend_padj_interceptions`, `trend_progressive_passes`, `trend_xa`, `weakest_season_minutes_share_horizon`, `xA per 90`, `xG per 90`

**DEF RS1-5** — RAW 39 features, NORMALIZED 38, intersection 38.

> *Shared:* `Accurate crosses, %`, `Accurate long passes, %`, `Accurate passes, %`, `Accurate progressive passes, %`, `Aerial duels per 90`, `Aerial duels won, %`, `Defensive duels per 90`, `Defensive duels won, %`, `Goals per 90`, `PAdj Interceptions`, `PAdj Sliding tackles`, `Passes per 90`, `Progressive passes per 90`, `Progressive runs per 90`, `Shots blocked per 90`, `Touches in box per 90`, `Yellow cards per 90`, `age_at_first_observed_rs`, `height_cm`, `inj_days_out_horizon`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_aerial_won_pct`, `trend_defensive_duels_won_pct`, `trend_padj_interceptions`, `trend_progressive_passes`, `trend_xa`, `weakest_season_minutes_share_horizon`, `xA per 90`, `xG per 90`
>
> *RAW only:* `Crosses per 90`

**MID RS1** — RAW 23 features, NORMALIZED 23, intersection 23.

> *Shared:* `Accurate long passes, %`, `Accurate passes, %`, `Aerial duels per 90`, `Aerial duels won, %`, `Assists per 90`, `Dribbles per 90`, `Long passes per 90`, `Non-penalty goals per 90`, `PAdj Sliding tackles`, `Passes per 90`, `Passes to penalty area per 90`, `Progressive runs per 90`, `Shots per 90`, `Smart passes per 90`, `Yellow cards per 90`, `age_at_first_observed_rs`, `height_cm`, `minutes_per_appearance_horizon`, `mv_log_last_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `tier1_minutes_share_horizon`, `xA per 90`, `xG per 90`

**MID RS1-2** — RAW 35 features, NORMALIZED 35, intersection 35.

> *Shared:* `Accurate long passes, %`, `Accurate passes, %`, `Aerial duels per 90`, `Aerial duels won, %`, `Assists per 90`, `Defensive duels per 90`, `Defensive duels won, %`, `Dribbles per 90`, `Long passes per 90`, `Non-penalty goals per 90`, `PAdj Interceptions`, `PAdj Sliding tackles`, `Passes per 90`, `Passes to penalty area per 90`, `Progressive passes per 90`, `Progressive runs per 90`, `Shots per 90`, `Smart passes per 90`, `Successful dribbles, %`, `Yellow cards per 90`, `age_at_first_observed_rs`, `height_cm`, `inj_days_out_horizon`, `minutes_share_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `trend_progressive_passes`, `trend_xa`, `trend_xg`, `xA per 90`, `xG per 90`

**MID RS1-3** — RAW 38 features, NORMALIZED 38, intersection 38.

> *Shared:* `Accurate long passes, %`, `Accurate passes, %`, `Aerial duels per 90`, `Aerial duels won, %`, `Assists per 90`, `Crosses per 90`, `Defensive duels per 90`, `Defensive duels won, %`, `Dribbles per 90`, `Long passes per 90`, `Non-penalty goals per 90`, `PAdj Interceptions`, `PAdj Sliding tackles`, `Passes per 90`, `Passes to penalty area per 90`, `Progressive passes per 90`, `Progressive runs per 90`, `Shots per 90`, `Smart passes per 90`, `Successful dribbles, %`, `Yellow cards per 90`, `age_at_first_observed_rs`, `height_cm`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_vs_prior_peak_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_padj_interceptions`, `trend_progressive_passes`, `trend_xa`, `trend_xg`, `weakest_season_minutes_share_horizon`, `xA per 90`, `xG per 90`

**MID RS1-5** — RAW 38 features, NORMALIZED 39, intersection 38.

> *Shared:* `Accurate long passes, %`, `Accurate passes, %`, `Aerial duels per 90`, `Aerial duels won, %`, `Assists per 90`, `Crosses per 90`, `Defensive duels per 90`, `Dribbles per 90`, `Long passes per 90`, `Non-penalty goals per 90`, `PAdj Interceptions`, `PAdj Sliding tackles`, `Passes per 90`, `Passes to penalty area per 90`, `Progressive passes per 90`, `Progressive runs per 90`, `Shots per 90`, `Smart passes per 90`, `Successful dribbles, %`, `Yellow cards per 90`, `age_at_first_observed_rs`, `height_cm`, `inj_days_out_horizon`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `trend_padj_interceptions`, `trend_progressive_passes`, `trend_xa`, `trend_xg`, `weakest_season_minutes_share_horizon`, `xA per 90`
>
> *NORMALIZED only:* `Defensive duels won, %`

**FWD RS1** — RAW 29 features, NORMALIZED 29, intersection 29.

> *Shared:* `Accurate passes, %`, `Aerial duels per 90`, `Aerial duels won, %`, `Assists per 90`, `Crosses per 90`, `Defensive duels per 90`, `Defensive duels won, %`, `Dribbles per 90`, `Fouls suffered per 90`, `Non-penalty goals per 90`, `Offensive duels per 90`, `PAdj Interceptions`, `Passes per 90`, `Passes to penalty area per 90`, `Progressive runs per 90`, `Shots on target, %`, `Shots per 90`, `Touches in box per 90`, `age_at_first_observed_rs`, `height_cm`, `inj_days_out_horizon`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `mv_log_last_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `xA per 90`, `xG per 90`

**FWD RS1-2** — RAW 33 features, NORMALIZED 33, intersection 33.

> *Shared:* `Accurate passes, %`, `Aerial duels per 90`, `Aerial duels won, %`, `Assists per 90`, `Crosses per 90`, `Defensive duels per 90`, `Dribbles per 90`, `Fouls suffered per 90`, `Non-penalty goals per 90`, `Offensive duels per 90`, `PAdj Interceptions`, `Passes per 90`, `Passes to penalty area per 90`, `Progressive runs per 90`, `Shots on target, %`, `Shots per 90`, `Successful dribbles, %`, `Touches in box per 90`, `age_at_first_observed_rs`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_dribbles`, `trend_touches_in_box`, `trend_xa`, `xA per 90`, `xG per 90`

**FWD RS1-3** — RAW 35 features, NORMALIZED 35, intersection 35.

> *Shared:* `Accurate passes, %`, `Aerial duels per 90`, `Aerial duels won, %`, `Assists per 90`, `Crosses per 90`, `Defensive duels per 90`, `Defensive duels won, %`, `Dribbles per 90`, `Fouls suffered per 90`, `Non-penalty goals per 90`, `Offensive duels per 90`, `PAdj Interceptions`, `Passes per 90`, `Passes to penalty area per 90`, `Progressive runs per 90`, `Shots on target, %`, `Shots per 90`, `Successful dribbles, %`, `Touches in box per 90`, `age_at_first_observed_rs`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_dribbles`, `trend_touches_in_box`, `trend_xa`, `trend_xg`, `weakest_season_minutes_share_horizon`, `xA per 90`, `xG per 90`

**FWD RS1-5** — RAW 35 features, NORMALIZED 36, intersection 35.

> *Shared:* `Accurate passes, %`, `Aerial duels per 90`, `Assists per 90`, `Crosses per 90`, `Defensive duels per 90`, `Defensive duels won, %`, `Dribbles per 90`, `Fouls suffered per 90`, `Non-penalty goals per 90`, `Offensive duels per 90`, `PAdj Interceptions`, `Passes per 90`, `Passes to penalty area per 90`, `Progressive runs per 90`, `Shots on target, %`, `Shots per 90`, `Successful dribbles, %`, `Touches in box per 90`, `age_at_first_observed_rs`, `minutes_per_appearance_horizon`, `minutes_share_horizon`, `minutes_share_trend_horizon`, `mv_log_last_horizon`, `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon`, `prior_max_paid_transfer_fee_log_horizon`, `prior_paid_transfers_horizon`, `tier1_minutes_share_horizon`, `tier_direction_horizon`, `trend_dribbles`, `trend_touches_in_box`, `trend_xa`, `trend_xg`, `weakest_season_minutes_share_horizon`, `xA per 90`
>
> *NORMALIZED only:* `xG per 90`

*Source: `e18_freeze/results/feature_sets/final_feature_sets.csv` in each arm.*

### A.10 Every correlation-pruning decision, RAW arm

Pairs with absolute Pearson correlation above 0.90 were pruned, the pair list walked in
descending correlation and recomputed after each removal. The concept-preference table was
left deliberately empty, so no football assumption was encoded and every decision was
resolved by the measured ANOVA F statistic. All thirteen removals carry the reason code
`anova_higher_F`.

| Dataset | Step | Feature A | Feature B | abs r | F(A) | F(B) | Removed |
|---|---:|---|---|---:|---:|---:|---|
| GK RS1-2 | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.93048 | 2.7359 | 2.9942 | `minutes_share_horizon` |
| GK RS1-2 | 2 | `Conceded goals per 90` | `xG against per 90` | 0.90119 | 8.1187 | 8.0496 | `xG against per 90` |
| GK RS1-3 | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.97909 | 5.8312 | 5.7069 | `mv_vs_prior_peak_horizon` |
| GK RS1-3 | 2 | `Conceded goals per 90` | `xG against per 90` | 0.90613 | 10.6412 | 10.4459 | `xG against per 90` |
| GK RS1-5 | 1 | `Conceded goals per 90` | `xG against per 90` | 0.91579 | 17.9777 | 15.3533 | `xG against per 90` |
| DEF RS1-2 | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.91926 | 3.5314 | 2.3862 | `weakest_season_minutes_share_horizon` |
| DEF RS1-3 | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.97203 | 5.5159 | 6.4012 | `mv_recent_change_horizon` |
| MID RS1-2 | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.90944 | 1.9029 | 1.1133 | `weakest_season_minutes_share_horizon` |
| MID RS1-3 | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.97330 | 7.7083 | 9.0078 | `mv_recent_change_horizon` |
| MID RS1-5 | 1 | `xG per 90` | `Non-penalty goals per 90` | 0.92285 | 13.5407 | 14.1504 | `xG per 90` |
| FWD RS1-2 | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.91505 | 9.8855 | 8.3041 | `weakest_season_minutes_share_horizon` |
| FWD RS1-3 | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.97355 | 3.6683 | 3.5780 | `mv_vs_prior_peak_horizon` |
| FWD RS1-5 | 1 | `Non-penalty goals per 90` | `xG per 90` | 0.90282 | 33.8549 | 21.8109 | `xG per 90` |

*Source: `e18_freeze/results/feature_sets/correlation_decisions.csv` (13 rows).*

Three of the fourteen pairs considered were resolved differently by the two
representations, in every case at a correlation within 0.003 of the shared 0.90 threshold:
`Crosses per 90` against `xA per 90` in DEF RS1-5, `Non-penalty goals per 90` against
`xG per 90` in FWD RS1-5, and `Conceded goals per 90` against `xG against per 90` in
GK RS1-2.

---

## Appendix B — Model training and tuning documentation

### B.1 Hyperparameter search spaces

Every search space was applied identically to all four positional groups, all four
observation windows and both data representations. Both class-imbalance treatments are an
axis of the grid rather than a prior choice, which is why each algorithm's combination count
is twice its hyperparameter count.

| Algorithm | Axis | Values |
|---|---|---|
| Logistic Regression | Regularization strength `C` | 0.01, 0.1, 1, 10 |
|  | Class-imbalance treatment | SMOTE, inverse class-frequency weighting |
|  | Fixed | `penalty='l2'`, `solver='lbfgs'`, `max_iter=1000`, `random_state=42`, StandardScaler in the pipeline |
|  | **Combinations** | **8** |
| Random Forest | Trees `n_estimators` | 100, 200, 300, 400, 500 |
|  | Maximum depth | None, 10, 20, 50 |
|  | Minimum samples to split | 2, 5, 10 |
|  | Minimum samples per leaf | 1, 2, 5 |
|  | Maximum leaf nodes | 10, 20, 25, 30 |
|  | Class-imbalance treatment | SMOTE, inverse class-frequency weighting |
|  | Fixed | `criterion='gini'`, `bootstrap=True`, `max_features='sqrt'`, `random_state=42`, no scaling |
|  | **Combinations** | **1,440** |
| XGBoost | Trees `n_estimators` | 100, 200, 300, 400, 500 |
|  | Learning rate | 0.01, 0.1, 0.3, 0.4 |
|  | Maximum depth | 3, 4, 5, 6 |
|  | Row subsample | 0.8, 0.9, 1.0 |
|  | Class-imbalance treatment | SMOTE, inverse class-frequency weighting |
|  | Fixed | `eval_metric='mlogloss'`, `random_state=42`, no scaling; `objective` inferred as `multi:softprob` |
|  | **Combinations** | **480** |
| Multilayer Perceptron | Architecture | [64], [128], [300], [128, 64], [300, 128], [300, 128, 64] |
|  | Activation | ReLU, tanh |
|  | Batch size | 16, 32, 64 |
|  | Class-imbalance treatment | SMOTE, inverse class-frequency weighting |
|  | Fixed | three-unit softmax output, sparse categorical cross-entropy, Adam with Keras defaults, Glorot-uniform initialization, 100 epochs, no dropout, no regularization, no early stopping, no callbacks, StandardScaler in the pipeline |
|  | **Combinations** | **72** |
| **Total** |  | **2,000 combinations per tuning procedure** |

The single tuning objective for all four algorithms was one-vs-rest macro ROC AUC on an
internal validation split, never the held-out test set. Ties were resolved by pre-registered
rules favouring the simpler structure. SMOTE was applied only to training rows, after
imputation and feature selection and before standardization, with `k_neighbors = 5` reduced
to 4 in the goalkeeper datasets where the realized minority count required it.

### B.2 Cross-validation plan

| Dataset | Training players | Smallest training class | Outer folds K | Reason |
|---|---:|---:|---:|---|
| GK RS1 | 108 | 8 | 8 | reduced to the maximum valid K: smallest TRAIN class count = 8 |
| GK RS1-2 | 108 | 8 | 8 | reduced to the maximum valid K: smallest TRAIN class count = 8 |
| GK RS1-3 | 108 | 8 | 8 | reduced to the maximum valid K: smallest TRAIN class count = 8 |
| GK RS1-5 | 108 | 8 | 8 | reduced to the maximum valid K: smallest TRAIN class count = 8 |
| DEF RS1 | 635 | 18 | 10 | paper default |
| DEF RS1-2 | 642 | 17 | 10 | paper default |
| DEF RS1-3 | 640 | 18 | 10 | paper default |
| DEF RS1-5 | 649 | 18 | 10 | paper default |
| MID RS1 | 545 | 20 | 10 | paper default |
| MID RS1-2 | 532 | 20 | 10 | paper default |
| MID RS1-3 | 528 | 20 | 10 | paper default |
| MID RS1-5 | 525 | 19 | 10 | paper default |
| FWD RS1 | 392 | 13 | 10 | paper default |
| FWD RS1-2 | 398 | 14 | 10 | paper default |
| FWD RS1-3 | 404 | 13 | 10 | paper default |
| FWD RS1-5 | 398 | 14 | 10 | paper default |

*Source: `e18_freeze/results/configurations/cv_plan.csv` (16 rows). The same folds, inner*
*splits and SMOTE neighbourhood plan were persisted by player identifier and reused by all*
*four algorithms and both representations.*

### B.3 The sixty-four selected final configurations, RAW arm

| Dataset | Algorithm | Imbalance arm | Hyperparameters | Inner macro ROC AUC | Tied at top | Tie-break applied |
|---|---|---|---|---:|---:|:-:|
| GK RS1 | LogReg | weight | `C`=10 | 0.5749 | 1 |  |
| GK RS1 | RF | weight | `max_depth`=10, `max_leaf_nodes`=10, `min_samples_leaf`=5, `min_samples_split`=10, `n_estimators`=100 | 0.4557 | 48 | yes |
| GK RS1 | XGB | weight | `learning_rate`=0.01, `max_depth`=6, `n_estimators`=200, `subsample`=1.0 | 0.6672 | 1 |  |
| GK RS1 | MLP | smote | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128] | 0.6482 | 1 |  |
| GK RS1-2 | LogReg | weight | `C`=10 | 0.7124 | 1 |  |
| GK RS1-2 | RF | weight | `max_depth`=10, `max_leaf_nodes`=10, `min_samples_leaf`=5, `min_samples_split`=10, `n_estimators`=500 | 0.5336 | 48 | yes |
| GK RS1-2 | XGB | smote | `learning_rate`=0.01, `max_depth`=6, `n_estimators`=200, `subsample`=1.0 | 0.6092 | 1 |  |
| GK RS1-2 | MLP | weight | `activation`="tanh", `batch_size`=32, `epochs`=100, `hidden_layers`=[128, 64] | 0.8266 | 1 |  |
| GK RS1-3 | LogReg | weight | `C`=1 | 0.7678 | 1 |  |
| GK RS1-3 | RF | weight | `max_depth`=10, `max_leaf_nodes`=20, `min_samples_leaf`=1, `min_samples_split`=5, `n_estimators`=500 | 0.7513 | 12 | yes |
| GK RS1-3 | XGB | smote | `learning_rate`=0.4, `max_depth`=6, `n_estimators`=100, `subsample`=0.9 | 0.7476 | 5 | yes |
| GK RS1-3 | MLP | weight | `activation`="relu", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128, 64] | 0.8718 | 1 |  |
| GK RS1-5 | LogReg | weight | `C`=10 | 0.7878 | 1 |  |
| GK RS1-5 | RF | smote | `max_depth`=10, `max_leaf_nodes`=20, `min_samples_leaf`=2, `min_samples_split`=5, `n_estimators`=200 | 0.8462 | 4 | yes |
| GK RS1-5 | XGB | smote | `learning_rate`=0.01, `max_depth`=5, `n_estimators`=500, `subsample`=1.0 | 0.8939 | 1 |  |
| GK RS1-5 | MLP | weight | `activation`="tanh", `batch_size`=64, `epochs`=100, `hidden_layers`=[128, 64] | 0.7974 | 1 |  |
| DEF RS1 | LogReg | smote | `C`=0.01 | 0.7615 | 1 |  |
| DEF RS1 | RF | weight | `max_depth`=10, `max_leaf_nodes`=25, `min_samples_leaf`=1, `min_samples_split`=5, `n_estimators`=100 | 0.7883 | 1 |  |
| DEF RS1 | XGB | smote | `learning_rate`=0.3, `max_depth`=3, `n_estimators`=100, `subsample`=1.0 | 0.8515 | 1 |  |
| DEF RS1 | MLP | smote | `activation`="relu", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128] | 0.8096 | 1 |  |
| DEF RS1-2 | LogReg | smote | `C`=0.01 | 0.7840 | 1 |  |
| DEF RS1-2 | RF | weight | `max_depth`=10, `max_leaf_nodes`=10, `min_samples_leaf`=2, `min_samples_split`=10, `n_estimators`=100 | 0.8531 | 4 | yes |
| DEF RS1-2 | XGB | weight | `learning_rate`=0.4, `max_depth`=5, `n_estimators`=100, `subsample`=0.8 | 0.8164 | 1 |  |
| DEF RS1-2 | MLP | weight | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[128, 64] | 0.8035 | 1 |  |
| DEF RS1-3 | LogReg | weight | `C`=0.01 | 0.8319 | 1 |  |
| DEF RS1-3 | RF | weight | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=2, `min_samples_split`=2, `n_estimators`=200 | 0.8640 | 1 |  |
| DEF RS1-3 | XGB | weight | `learning_rate`=0.3, `max_depth`=4, `n_estimators`=500, `subsample`=0.8 | 0.8881 | 1 |  |
| DEF RS1-3 | MLP | weight | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[128, 64] | 0.8215 | 1 |  |
| DEF RS1-5 | LogReg | weight | `C`=0.01 | 0.8821 | 1 |  |
| DEF RS1-5 | RF | weight | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=1, `min_samples_split`=5, `n_estimators`=200 | 0.9019 | 1 |  |
| DEF RS1-5 | XGB | weight | `learning_rate`=0.1, `max_depth`=6, `n_estimators`=100, `subsample`=0.9 | 0.9051 | 1 |  |
| DEF RS1-5 | MLP | weight | `activation`="tanh", `batch_size`=32, `epochs`=100, `hidden_layers`=[128] | 0.8774 | 1 |  |
| MID RS1 | LogReg | weight | `C`=10 | 0.6442 | 1 |  |
| MID RS1 | RF | weight | `max_depth`=20, `max_leaf_nodes`=30, `min_samples_leaf`=1, `min_samples_split`=5, `n_estimators`=200 | 0.6734 | 3 | yes |
| MID RS1 | XGB | smote | `learning_rate`=0.4, `max_depth`=6, `n_estimators`=100, `subsample`=1.0 | 0.7160 | 1 |  |
| MID RS1 | MLP | weight | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128] | 0.6655 | 1 |  |
| MID RS1-2 | LogReg | weight | `C`=0.01 | 0.7507 | 1 |  |
| MID RS1-2 | RF | smote | `max_depth`=10, `max_leaf_nodes`=10, `min_samples_leaf`=2, `min_samples_split`=10, `n_estimators`=300 | 0.7510 | 8 | yes |
| MID RS1-2 | XGB | weight | `learning_rate`=0.4, `max_depth`=4, `n_estimators`=100, `subsample`=1.0 | 0.7762 | 1 |  |
| MID RS1-2 | MLP | weight | `activation`="relu", `batch_size`=32, `epochs`=100, `hidden_layers`=[128, 64] | 0.7429 | 1 |  |
| MID RS1-3 | LogReg | smote | `C`=0.01 | 0.7989 | 1 |  |
| MID RS1-3 | RF | weight | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=2, `min_samples_split`=10, `n_estimators`=100 | 0.8461 | 1 |  |
| MID RS1-3 | XGB | weight | `learning_rate`=0.01, `max_depth`=6, `n_estimators`=500, `subsample`=0.9 | 0.8428 | 1 |  |
| MID RS1-3 | MLP | weight | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[300] | 0.7574 | 1 |  |
| MID RS1-5 | LogReg | weight | `C`=0.01 | 0.8891 | 1 |  |
| MID RS1-5 | RF | weight | `max_depth`=20, `max_leaf_nodes`=20, `min_samples_leaf`=1, `min_samples_split`=10, `n_estimators`=500 | 0.9190 | 3 | yes |
| MID RS1-5 | XGB | weight | `learning_rate`=0.3, `max_depth`=4, `n_estimators`=100, `subsample`=0.9 | 0.9131 | 1 |  |
| MID RS1-5 | MLP | smote | `activation`="relu", `batch_size`=16, `epochs`=100, `hidden_layers`=[64] | 0.9057 | 1 |  |
| FWD RS1 | LogReg | weight | `C`=0.01 | 0.7373 | 1 |  |
| FWD RS1 | RF | smote | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=2, `min_samples_split`=2, `n_estimators`=500 | 0.7937 | 1 |  |
| FWD RS1 | XGB | smote | `learning_rate`=0.01, `max_depth`=4, `n_estimators`=500, `subsample`=0.9 | 0.8098 | 1 |  |
| FWD RS1 | MLP | weight | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128, 64] | 0.7480 | 1 |  |
| FWD RS1-2 | LogReg | smote | `C`=0.01 | 0.7793 | 1 |  |
| FWD RS1-2 | RF | weight | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=1, `min_samples_split`=2, `n_estimators`=300 | 0.7609 | 1 |  |
| FWD RS1-2 | XGB | smote | `learning_rate`=0.01, `max_depth`=3, `n_estimators`=100, `subsample`=0.9 | 0.7651 | 1 |  |
| FWD RS1-2 | MLP | smote | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[300] | 0.7474 | 1 |  |
| FWD RS1-3 | LogReg | weight | `C`=0.01 | 0.8184 | 1 |  |
| FWD RS1-3 | RF | weight | `max_depth`=20, `max_leaf_nodes`=30, `min_samples_leaf`=5, `min_samples_split`=10, `n_estimators`=200 | 0.8712 | 9 | yes |
| FWD RS1-3 | XGB | weight | `learning_rate`=0.1, `max_depth`=3, `n_estimators`=100, `subsample`=0.8 | 0.8431 | 1 |  |
| FWD RS1-3 | MLP | weight | `activation`="tanh", `batch_size`=64, `epochs`=100, `hidden_layers`=[64] | 0.8124 | 1 |  |
| FWD RS1-5 | LogReg | smote | `C`=10 | 0.8392 | 1 |  |
| FWD RS1-5 | RF | smote | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=1, `min_samples_split`=2, `n_estimators`=400 | 0.8876 | 1 |  |
| FWD RS1-5 | XGB | smote | `learning_rate`=0.01, `max_depth`=3, `n_estimators`=500, `subsample`=1.0 | 0.8870 | 1 |  |
| FWD RS1-5 | MLP | smote | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128] | 0.8489 | 1 |  |

*Source: `e18_freeze/results/configurations/final_configurations.csv` (64 rows).*

### B.4 The sixty-four selected final configurations, NORMALIZED arm

| Dataset | Algorithm | Imbalance arm | Hyperparameters | Inner macro ROC AUC |
|---|---|---|---|---:|
| GK RS1 | LogReg | weight | `C`=10 | 0.6009 |
| GK RS1 | RF | weight | `max_depth`=10, `max_leaf_nodes`=20, `min_samples_leaf`=2, `min_samples_split`=5, `n_estimators`=300 | 0.5070 |
| GK RS1 | XGB | weight | `learning_rate`=0.01, `max_depth`=6, `n_estimators`=400, `subsample`=0.9 | 0.6114 |
| GK RS1 | MLP | smote | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[128, 64] | 0.6296 |
| GK RS1-2 | LogReg | weight | `C`=10 | 0.7094 |
| GK RS1-2 | RF | weight | `max_depth`=10, `max_leaf_nodes`=10, `min_samples_leaf`=5, `min_samples_split`=10, `n_estimators`=300 | 0.6080 |
| GK RS1-2 | XGB | smote | `learning_rate`=0.1, `max_depth`=4, `n_estimators`=200, `subsample`=1.0 | 0.6802 |
| GK RS1-2 | MLP | weight | `activation`="tanh", `batch_size`=32, `epochs`=100, `hidden_layers`=[128] | 0.7923 |
| GK RS1-3 | LogReg | smote | `C`=10 | 0.7572 |
| GK RS1-3 | RF | weight | `max_depth`=10, `max_leaf_nodes`=10, `min_samples_leaf`=1, `min_samples_split`=10, `n_estimators`=100 | 0.7492 |
| GK RS1-3 | XGB | weight | `learning_rate`=0.01, `max_depth`=5, `n_estimators`=100, `subsample`=0.9 | 0.8150 |
| GK RS1-3 | MLP | weight | `activation`="relu", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128] | 0.8448 |
| GK RS1-5 | LogReg | weight | `C`=10 | 0.8129 |
| GK RS1-5 | RF | smote | `max_depth`=10, `max_leaf_nodes`=20, `min_samples_leaf`=1, `min_samples_split`=2, `n_estimators`=100 | 0.8567 |
| GK RS1-5 | XGB | smote | `learning_rate`=0.01, `max_depth`=6, `n_estimators`=300, `subsample`=1.0 | 0.9171 |
| GK RS1-5 | MLP | weight | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[128, 64] | 0.8148 |
| DEF RS1 | LogReg | smote | `C`=0.01 | 0.7386 |
| DEF RS1 | RF | smote | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=2, `min_samples_split`=10, `n_estimators`=200 | 0.7929 |
| DEF RS1 | XGB | weight | `learning_rate`=0.3, `max_depth`=3, `n_estimators`=100, `subsample`=0.8 | 0.8277 |
| DEF RS1 | MLP | smote | `activation`="relu", `batch_size`=32, `epochs`=100, `hidden_layers`=[300, 128, 64] | 0.8044 |
| DEF RS1-2 | LogReg | smote | `C`=0.01 | 0.7766 |
| DEF RS1-2 | RF | weight | `max_depth`=10, `max_leaf_nodes`=10, `min_samples_leaf`=5, `min_samples_split`=10, `n_estimators`=200 | 0.8191 |
| DEF RS1-2 | XGB | weight | `learning_rate`=0.1, `max_depth`=3, `n_estimators`=400, `subsample`=0.9 | 0.8150 |
| DEF RS1-2 | MLP | weight | `activation`="relu", `batch_size`=64, `epochs`=100, `hidden_layers`=[128, 64] | 0.8094 |
| DEF RS1-3 | LogReg | weight | `C`=0.01 | 0.8501 |
| DEF RS1-3 | RF | weight | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=5, `min_samples_split`=10, `n_estimators`=200 | 0.8746 |
| DEF RS1-3 | XGB | smote | `learning_rate`=0.01, `max_depth`=6, `n_estimators`=500, `subsample`=1.0 | 0.8899 |
| DEF RS1-3 | MLP | smote | `activation`="relu", `batch_size`=16, `epochs`=100, `hidden_layers`=[128] | 0.8378 |
| DEF RS1-5 | LogReg | weight | `C`=0.01 | 0.8815 |
| DEF RS1-5 | RF | weight | `max_depth`=10, `max_leaf_nodes`=10, `min_samples_leaf`=2, `min_samples_split`=10, `n_estimators`=100 | 0.9126 |
| DEF RS1-5 | XGB | weight | `learning_rate`=0.3, `max_depth`=6, `n_estimators`=100, `subsample`=0.9 | 0.8996 |
| DEF RS1-5 | MLP | weight | `activation`="tanh", `batch_size`=32, `epochs`=100, `hidden_layers`=[300, 128, 64] | 0.8650 |
| MID RS1 | LogReg | weight | `C`=1 | 0.6551 |
| MID RS1 | RF | weight | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=1, `min_samples_split`=2, `n_estimators`=200 | 0.6708 |
| MID RS1 | XGB | smote | `learning_rate`=0.3, `max_depth`=6, `n_estimators`=400, `subsample`=1.0 | 0.7165 |
| MID RS1 | MLP | weight | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128, 64] | 0.7218 |
| MID RS1-2 | LogReg | weight | `C`=0.01 | 0.7576 |
| MID RS1-2 | RF | weight | `max_depth`=20, `max_leaf_nodes`=30, `min_samples_leaf`=5, `min_samples_split`=10, `n_estimators`=100 | 0.7800 |
| MID RS1-2 | XGB | smote | `learning_rate`=0.01, `max_depth`=3, `n_estimators`=200, `subsample`=0.9 | 0.7538 |
| MID RS1-2 | MLP | weight | `activation`="tanh", `batch_size`=32, `epochs`=100, `hidden_layers`=[64] | 0.7430 |
| MID RS1-3 | LogReg | smote | `C`=0.1 | 0.8249 |
| MID RS1-3 | RF | weight | `max_depth`=20, `max_leaf_nodes`=25, `min_samples_leaf`=1, `min_samples_split`=2, `n_estimators`=200 | 0.8423 |
| MID RS1-3 | XGB | weight | `learning_rate`=0.1, `max_depth`=5, `n_estimators`=200, `subsample`=1.0 | 0.8573 |
| MID RS1-3 | MLP | weight | `activation`="tanh", `batch_size`=32, `epochs`=100, `hidden_layers`=[64] | 0.7931 |
| MID RS1-5 | LogReg | weight | `C`=0.01 | 0.8897 |
| MID RS1-5 | RF | weight | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=2, `min_samples_split`=10, `n_estimators`=500 | 0.9247 |
| MID RS1-5 | XGB | weight | `learning_rate`=0.4, `max_depth`=5, `n_estimators`=100, `subsample`=0.8 | 0.9116 |
| MID RS1-5 | MLP | weight | `activation`="relu", `batch_size`=32, `epochs`=100, `hidden_layers`=[128, 64] | 0.9090 |
| FWD RS1 | LogReg | weight | `C`=0.01 | 0.7699 |
| FWD RS1 | RF | smote | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=1, `min_samples_split`=2, `n_estimators`=100 | 0.7966 |
| FWD RS1 | XGB | smote | `learning_rate`=0.1, `max_depth`=5, `n_estimators`=100, `subsample`=1.0 | 0.8027 |
| FWD RS1 | MLP | weight | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128, 64] | 0.7584 |
| FWD RS1-2 | LogReg | smote | `C`=0.01 | 0.7727 |
| FWD RS1-2 | RF | smote | `max_depth`=20, `max_leaf_nodes`=30, `min_samples_leaf`=5, `min_samples_split`=10, `n_estimators`=100 | 0.7539 |
| FWD RS1-2 | XGB | smote | `learning_rate`=0.01, `max_depth`=6, `n_estimators`=200, `subsample`=1.0 | 0.8164 |
| FWD RS1-2 | MLP | smote | `activation`="relu", `batch_size`=16, `epochs`=100, `hidden_layers`=[300, 128, 64] | 0.7564 |
| FWD RS1-3 | LogReg | smote | `C`=0.01 | 0.8243 |
| FWD RS1-3 | RF | weight | `max_depth`=10, `max_leaf_nodes`=30, `min_samples_leaf`=1, `min_samples_split`=10, `n_estimators`=100 | 0.8632 |
| FWD RS1-3 | XGB | weight | `learning_rate`=0.4, `max_depth`=6, `n_estimators`=100, `subsample`=0.8 | 0.8417 |
| FWD RS1-3 | MLP | weight | `activation`="relu", `batch_size`=64, `epochs`=100, `hidden_layers`=[300, 128, 64] | 0.8710 |
| FWD RS1-5 | LogReg | smote | `C`=10 | 0.8381 |
| FWD RS1-5 | RF | weight | `max_depth`=20, `max_leaf_nodes`=25, `min_samples_leaf`=1, `min_samples_split`=5, `n_estimators`=200 | 0.8770 |
| FWD RS1-5 | XGB | weight | `learning_rate`=0.1, `max_depth`=3, `n_estimators`=100, `subsample`=0.9 | 0.8683 |
| FWD RS1-5 | MLP | smote | `activation`="tanh", `batch_size`=16, `epochs`=100, `hidden_layers`=[128, 64] | 0.8402 |

*Source: the NORMALIZED arm's `e18_freeze/results/configurations/final_configurations.csv`.*

The two arms selected the same configuration identifier in 13 of 64 cells, the same
imbalance arm in 51 of 64, the same hyperparameters in 14 of 64 and an identical final
feature-set digest in 32 of 64. Under the protocol these are results, not compatibility
failures: selected configurations were never required to match.

---

## Appendix C — Cross-validation results

Every value is the mean and standard deviation across the outer cross-validation folds of
the training set only (eight folds for goalkeepers, ten for the other three positional
groups). These figures estimate the whole pipeline including per-fold feature selection, and
are never mixed with the held-out test figures of Appendix D.

### C.1 Cross-validated performance, RAW representation (64 cells)

| Dataset | Algorithm | Macro ROC AUC | Macro AP | Macro F1 | Macro precision | Macro recall | Accuracy |
|---|---|---|---|---|---|---|---|
| GK RS1 | LogReg | 0.600 ± 0.186 | 0.551 ± 0.190 | 0.457 ± 0.155 | 0.448 ± 0.146 | 0.514 ± 0.201 | 0.591 ± 0.112 |
| GK RS1 | RF | 0.522 ± 0.183 | 0.469 ± 0.117 | 0.382 ± 0.087 | 0.435 ± 0.147 | 0.398 ± 0.078 | 0.621 ± 0.103 |
| GK RS1 | XGB | 0.474 ± 0.152 | 0.438 ± 0.123 | 0.335 ± 0.085 | 0.344 ± 0.106 | 0.355 ± 0.115 | 0.510 ± 0.056 |
| GK RS1 | MLP | 0.597 ± 0.164 | 0.562 ± 0.195 | 0.416 ± 0.167 | 0.416 ± 0.151 | 0.465 ± 0.227 | 0.535 ± 0.118 |
| GK RS1-2 | LogReg | 0.592 ± 0.213 | 0.548 ± 0.195 | 0.416 ± 0.147 | 0.412 ± 0.140 | 0.477 ± 0.197 | 0.555 ± 0.090 |
| GK RS1-2 | RF | 0.581 ± 0.208 | 0.518 ± 0.192 | 0.342 ± 0.081 | 0.358 ± 0.137 | 0.357 ± 0.055 | 0.602 ± 0.105 |
| GK RS1-2 | XGB | 0.654 ± 0.145 | 0.550 ± 0.128 | 0.399 ± 0.116 | 0.386 ± 0.122 | 0.443 ± 0.143 | 0.610 ± 0.046 |
| GK RS1-2 | MLP | 0.610 ± 0.185 | 0.549 ± 0.218 | 0.458 ± 0.220 | 0.455 ± 0.215 | 0.486 ± 0.234 | 0.613 ± 0.141 |
| GK RS1-3 | LogReg | 0.747 ± 0.121 | 0.616 ± 0.103 | 0.515 ± 0.082 | 0.559 ± 0.114 | 0.525 ± 0.104 | 0.715 ± 0.102 |
| GK RS1-3 | RF | 0.746 ± 0.136 | 0.642 ± 0.130 | 0.474 ± 0.056 | 0.482 ± 0.061 | 0.489 ± 0.051 | 0.759 ± 0.054 |
| GK RS1-3 | XGB | 0.657 ± 0.134 | 0.555 ± 0.085 | 0.438 ± 0.083 | 0.449 ± 0.071 | 0.440 ± 0.090 | 0.674 ± 0.133 |
| GK RS1-3 | MLP | 0.756 ± 0.148 | 0.652 ± 0.108 | 0.554 ± 0.113 | 0.595 ± 0.127 | 0.573 ± 0.148 | 0.725 ± 0.139 |
| GK RS1-5 | LogReg | 0.849 ± 0.154 | 0.735 ± 0.196 | 0.602 ± 0.183 | 0.609 ± 0.166 | 0.638 ± 0.216 | 0.780 ± 0.165 |
| GK RS1-5 | RF | 0.889 ± 0.078 | 0.776 ± 0.154 | 0.535 ± 0.096 | 0.518 ± 0.083 | 0.575 ± 0.123 | 0.769 ± 0.096 |
| GK RS1-5 | XGB | 0.892 ± 0.093 | 0.782 ± 0.157 | 0.626 ± 0.135 | 0.619 ± 0.153 | 0.669 ± 0.152 | 0.788 ± 0.109 |
| GK RS1-5 | MLP | 0.848 ± 0.164 | 0.722 ± 0.186 | 0.618 ± 0.215 | 0.624 ± 0.223 | 0.673 ± 0.237 | 0.799 ± 0.154 |
| DEF RS1 | LogReg | 0.734 ± 0.067 | 0.495 ± 0.098 | 0.434 ± 0.113 | 0.442 ± 0.104 | 0.519 ± 0.136 | 0.646 ± 0.060 |
| DEF RS1 | RF | 0.720 ± 0.090 | 0.476 ± 0.105 | 0.390 ± 0.046 | 0.397 ± 0.061 | 0.396 ± 0.047 | 0.775 ± 0.059 |
| DEF RS1 | XGB | 0.720 ± 0.079 | 0.470 ± 0.067 | 0.381 ± 0.066 | 0.389 ± 0.075 | 0.380 ± 0.064 | 0.772 ± 0.063 |
| DEF RS1 | MLP | 0.714 ± 0.110 | 0.448 ± 0.056 | 0.359 ± 0.059 | 0.362 ± 0.064 | 0.361 ± 0.059 | 0.731 ± 0.054 |
| DEF RS1-2 | LogReg | 0.786 ± 0.047 | 0.558 ± 0.124 | 0.450 ± 0.054 | 0.440 ± 0.040 | 0.562 ± 0.132 | 0.687 ± 0.037 |
| DEF RS1-2 | RF | 0.803 ± 0.068 | 0.556 ± 0.124 | 0.426 ± 0.044 | 0.445 ± 0.048 | 0.427 ± 0.047 | 0.833 ± 0.030 |
| DEF RS1-2 | XGB | 0.817 ± 0.053 | 0.583 ± 0.105 | 0.474 ± 0.086 | 0.524 ± 0.120 | 0.473 ± 0.107 | 0.849 ± 0.029 |
| DEF RS1-2 | MLP | 0.790 ± 0.064 | 0.578 ± 0.118 | 0.519 ± 0.131 | 0.543 ± 0.151 | 0.524 ± 0.139 | 0.804 ± 0.042 |
| DEF RS1-3 | LogReg | 0.793 ± 0.070 | 0.525 ± 0.097 | 0.473 ± 0.067 | 0.466 ± 0.059 | 0.550 ± 0.100 | 0.716 ± 0.046 |
| DEF RS1-3 | RF | 0.827 ± 0.074 | 0.580 ± 0.100 | 0.418 ± 0.049 | 0.424 ± 0.061 | 0.423 ± 0.048 | 0.827 ± 0.019 |
| DEF RS1-3 | XGB | 0.824 ± 0.075 | 0.528 ± 0.069 | 0.441 ± 0.072 | 0.465 ± 0.068 | 0.436 ± 0.073 | 0.830 ± 0.024 |
| DEF RS1-3 | MLP | 0.791 ± 0.078 | 0.524 ± 0.085 | 0.451 ± 0.081 | 0.465 ± 0.093 | 0.462 ± 0.092 | 0.806 ± 0.048 |
| DEF RS1-5 | LogReg | 0.858 ± 0.050 | 0.582 ± 0.083 | 0.511 ± 0.082 | 0.488 ± 0.059 | 0.616 ± 0.166 | 0.750 ± 0.048 |
| DEF RS1-5 | RF | 0.881 ± 0.040 | 0.644 ± 0.102 | 0.508 ± 0.094 | 0.494 ± 0.075 | 0.539 ± 0.127 | 0.835 ± 0.035 |
| DEF RS1-5 | XGB | 0.863 ± 0.047 | 0.643 ± 0.097 | 0.544 ± 0.084 | 0.538 ± 0.096 | 0.603 ± 0.142 | 0.826 ± 0.041 |
| DEF RS1-5 | MLP | 0.846 ± 0.070 | 0.614 ± 0.100 | 0.544 ± 0.101 | 0.528 ± 0.094 | 0.586 ± 0.142 | 0.821 ± 0.037 |
| MID RS1 | LogReg | 0.650 ± 0.081 | 0.457 ± 0.053 | 0.373 ± 0.060 | 0.410 ± 0.044 | 0.376 ± 0.112 | 0.576 ± 0.063 |
| MID RS1 | RF | 0.648 ± 0.094 | 0.456 ± 0.054 | 0.384 ± 0.044 | 0.396 ± 0.056 | 0.392 ± 0.053 | 0.723 ± 0.075 |
| MID RS1 | XGB | 0.683 ± 0.099 | 0.476 ± 0.067 | 0.421 ± 0.059 | 0.424 ± 0.059 | 0.436 ± 0.064 | 0.749 ± 0.078 |
| MID RS1 | MLP | 0.671 ± 0.052 | 0.471 ± 0.027 | 0.407 ± 0.042 | 0.411 ± 0.047 | 0.409 ± 0.037 | 0.732 ± 0.056 |
| MID RS1-2 | LogReg | 0.756 ± 0.069 | 0.486 ± 0.062 | 0.412 ± 0.064 | 0.425 ± 0.045 | 0.452 ± 0.098 | 0.656 ± 0.086 |
| MID RS1-2 | RF | 0.790 ± 0.051 | 0.524 ± 0.059 | 0.422 ± 0.058 | 0.424 ± 0.066 | 0.431 ± 0.064 | 0.778 ± 0.042 |
| MID RS1-2 | XGB | 0.762 ± 0.050 | 0.525 ± 0.066 | 0.398 ± 0.076 | 0.397 ± 0.074 | 0.406 ± 0.081 | 0.737 ± 0.035 |
| MID RS1-2 | MLP | 0.733 ± 0.061 | 0.494 ± 0.066 | 0.435 ± 0.087 | 0.449 ± 0.106 | 0.432 ± 0.082 | 0.740 ± 0.056 |
| MID RS1-3 | LogReg | 0.782 ± 0.035 | 0.513 ± 0.058 | 0.425 ± 0.060 | 0.428 ± 0.058 | 0.492 ± 0.099 | 0.669 ± 0.030 |
| MID RS1-3 | RF | 0.817 ± 0.056 | 0.555 ± 0.059 | 0.451 ± 0.049 | 0.461 ± 0.072 | 0.462 ± 0.045 | 0.788 ± 0.063 |
| MID RS1-3 | XGB | 0.797 ± 0.046 | 0.517 ± 0.030 | 0.449 ± 0.033 | 0.449 ± 0.029 | 0.460 ± 0.048 | 0.780 ± 0.049 |
| MID RS1-3 | MLP | 0.754 ± 0.053 | 0.510 ± 0.042 | 0.438 ± 0.060 | 0.434 ± 0.051 | 0.452 ± 0.074 | 0.756 ± 0.040 |
| MID RS1-5 | LogReg | 0.848 ± 0.059 | 0.575 ± 0.114 | 0.529 ± 0.089 | 0.518 ± 0.074 | 0.583 ± 0.126 | 0.775 ± 0.073 |
| MID RS1-5 | RF | 0.896 ± 0.042 | 0.671 ± 0.107 | 0.484 ± 0.072 | 0.480 ± 0.067 | 0.503 ± 0.087 | 0.821 ± 0.049 |
| MID RS1-5 | XGB | 0.899 ± 0.036 | 0.669 ± 0.099 | 0.555 ± 0.143 | 0.545 ± 0.138 | 0.572 ± 0.150 | 0.825 ± 0.036 |
| MID RS1-5 | MLP | 0.843 ± 0.052 | 0.544 ± 0.043 | 0.493 ± 0.066 | 0.488 ± 0.065 | 0.504 ± 0.072 | 0.806 ± 0.046 |
| FWD RS1 | LogReg | 0.710 ± 0.114 | 0.587 ± 0.144 | 0.442 ± 0.076 | 0.435 ± 0.055 | 0.530 ± 0.150 | 0.597 ± 0.080 |
| FWD RS1 | RF | 0.740 ± 0.087 | 0.635 ± 0.130 | 0.504 ± 0.138 | 0.528 ± 0.159 | 0.510 ± 0.146 | 0.742 ± 0.059 |
| FWD RS1 | XGB | 0.725 ± 0.072 | 0.584 ± 0.135 | 0.497 ± 0.130 | 0.489 ± 0.126 | 0.536 ± 0.169 | 0.722 ± 0.055 |
| FWD RS1 | MLP | 0.714 ± 0.089 | 0.591 ± 0.147 | 0.484 ± 0.146 | 0.492 ± 0.148 | 0.524 ± 0.185 | 0.691 ± 0.082 |
| FWD RS1-2 | LogReg | 0.748 ± 0.086 | 0.616 ± 0.167 | 0.469 ± 0.089 | 0.460 ± 0.066 | 0.549 ± 0.158 | 0.610 ± 0.055 |
| FWD RS1-2 | RF | 0.747 ± 0.127 | 0.612 ± 0.148 | 0.506 ± 0.106 | 0.519 ± 0.112 | 0.518 ± 0.137 | 0.721 ± 0.063 |
| FWD RS1-2 | XGB | 0.752 ± 0.082 | 0.574 ± 0.121 | 0.500 ± 0.127 | 0.494 ± 0.130 | 0.531 ± 0.149 | 0.688 ± 0.061 |
| FWD RS1-2 | MLP | 0.728 ± 0.070 | 0.544 ± 0.132 | 0.434 ± 0.132 | 0.445 ± 0.158 | 0.457 ± 0.159 | 0.666 ± 0.066 |
| FWD RS1-3 | LogReg | 0.762 ± 0.088 | 0.597 ± 0.124 | 0.495 ± 0.094 | 0.486 ± 0.074 | 0.575 ± 0.159 | 0.658 ± 0.051 |
| FWD RS1-3 | RF | 0.828 ± 0.071 | 0.660 ± 0.117 | 0.490 ± 0.129 | 0.490 ± 0.126 | 0.509 ± 0.143 | 0.750 ± 0.051 |
| FWD RS1-3 | XGB | 0.789 ± 0.076 | 0.610 ± 0.125 | 0.493 ± 0.125 | 0.486 ± 0.134 | 0.532 ± 0.148 | 0.708 ± 0.046 |
| FWD RS1-3 | MLP | 0.712 ± 0.096 | 0.545 ± 0.138 | 0.498 ± 0.132 | 0.498 ± 0.137 | 0.511 ± 0.141 | 0.710 ± 0.052 |
| FWD RS1-5 | LogReg | 0.834 ± 0.056 | 0.655 ± 0.115 | 0.510 ± 0.087 | 0.495 ± 0.067 | 0.580 ± 0.149 | 0.721 ± 0.064 |
| FWD RS1-5 | RF | 0.875 ± 0.047 | 0.704 ± 0.083 | 0.557 ± 0.110 | 0.583 ± 0.136 | 0.564 ± 0.121 | 0.819 ± 0.052 |
| FWD RS1-5 | XGB | 0.863 ± 0.051 | 0.698 ± 0.096 | 0.584 ± 0.113 | 0.590 ± 0.136 | 0.627 ± 0.135 | 0.794 ± 0.064 |
| FWD RS1-5 | MLP | 0.851 ± 0.045 | 0.667 ± 0.117 | 0.575 ± 0.116 | 0.572 ± 0.120 | 0.622 ± 0.150 | 0.782 ± 0.052 |

*Source: `04_raw_E11_E18/e18_freeze/results/tables/TABLE_C_cv_performance.csv`.*

### C.2 Cross-validated performance, NORMALIZED representation (64 cells)

| Dataset | Algorithm | Macro ROC AUC | Macro AP | Macro F1 | Macro precision | Macro recall | Accuracy |
|---|---|---|---|---|---|---|---|
| GK RS1 | LogReg | 0.606 ± 0.164 | 0.533 ± 0.155 | 0.413 ± 0.194 | 0.426 ± 0.195 | 0.414 ± 0.204 | 0.562 ± 0.160 |
| GK RS1 | RF | 0.514 ± 0.164 | 0.452 ± 0.088 | 0.370 ± 0.102 | 0.405 ± 0.136 | 0.376 ± 0.103 | 0.600 ± 0.154 |
| GK RS1 | XGB | 0.507 ± 0.115 | 0.440 ± 0.086 | 0.369 ± 0.079 | 0.393 ± 0.101 | 0.367 ± 0.079 | 0.573 ± 0.141 |
| GK RS1 | MLP | 0.600 ± 0.151 | 0.531 ± 0.158 | 0.434 ± 0.169 | 0.441 ± 0.164 | 0.430 ± 0.176 | 0.591 ± 0.109 |
| GK RS1-2 | LogReg | 0.632 ± 0.226 | 0.571 ± 0.205 | 0.436 ± 0.166 | 0.434 ± 0.161 | 0.490 ± 0.216 | 0.592 ± 0.105 |
| GK RS1-2 | RF | 0.660 ± 0.159 | 0.572 ± 0.194 | 0.328 ± 0.083 | 0.331 ± 0.134 | 0.361 ± 0.065 | 0.621 ± 0.069 |
| GK RS1-2 | XGB | 0.614 ± 0.154 | 0.542 ± 0.177 | 0.433 ± 0.186 | 0.444 ± 0.214 | 0.444 ± 0.174 | 0.638 ± 0.153 |
| GK RS1-2 | MLP | 0.636 ± 0.201 | 0.572 ± 0.211 | 0.423 ± 0.212 | 0.410 ± 0.202 | 0.457 ± 0.248 | 0.613 ± 0.154 |
| GK RS1-3 | LogReg | 0.727 ± 0.146 | 0.630 ± 0.124 | 0.516 ± 0.093 | 0.519 ± 0.087 | 0.539 ± 0.129 | 0.724 ± 0.088 |
| GK RS1-3 | RF | 0.728 ± 0.142 | 0.646 ± 0.155 | 0.492 ± 0.071 | 0.500 ± 0.074 | 0.505 ± 0.062 | 0.779 ± 0.065 |
| GK RS1-3 | XGB | 0.720 ± 0.177 | 0.617 ± 0.128 | 0.460 ± 0.059 | 0.478 ± 0.051 | 0.455 ± 0.068 | 0.694 ± 0.097 |
| GK RS1-3 | MLP | 0.754 ± 0.169 | 0.659 ± 0.158 | 0.491 ± 0.103 | 0.533 ± 0.132 | 0.497 ± 0.138 | 0.689 ± 0.148 |
| GK RS1-5 | LogReg | 0.838 ± 0.147 | 0.720 ± 0.200 | 0.595 ± 0.207 | 0.598 ± 0.214 | 0.636 ± 0.227 | 0.780 ± 0.141 |
| GK RS1-5 | RF | 0.880 ± 0.095 | 0.776 ± 0.173 | 0.588 ± 0.151 | 0.580 ± 0.149 | 0.615 ± 0.167 | 0.788 ± 0.088 |
| GK RS1-5 | XGB | 0.894 ± 0.103 | 0.780 ± 0.195 | 0.677 ± 0.212 | 0.679 ± 0.230 | 0.699 ± 0.210 | 0.808 ± 0.119 |
| GK RS1-5 | MLP | 0.869 ± 0.174 | 0.787 ± 0.212 | 0.596 ± 0.210 | 0.599 ± 0.220 | 0.631 ± 0.231 | 0.780 ± 0.118 |
| DEF RS1 | LogReg | 0.733 ± 0.078 | 0.491 ± 0.105 | 0.417 ± 0.071 | 0.419 ± 0.051 | 0.512 ± 0.115 | 0.638 ± 0.054 |
| DEF RS1 | RF | 0.726 ± 0.078 | 0.474 ± 0.067 | 0.401 ± 0.072 | 0.431 ± 0.117 | 0.405 ± 0.078 | 0.765 ± 0.076 |
| DEF RS1 | XGB | 0.716 ± 0.080 | 0.471 ± 0.073 | 0.408 ± 0.081 | 0.445 ± 0.119 | 0.408 ± 0.086 | 0.777 ± 0.060 |
| DEF RS1 | MLP | 0.707 ± 0.045 | 0.447 ± 0.037 | 0.386 ± 0.057 | 0.390 ± 0.064 | 0.389 ± 0.053 | 0.756 ± 0.063 |
| DEF RS1-2 | LogReg | 0.790 ± 0.037 | 0.516 ± 0.054 | 0.459 ± 0.056 | 0.454 ± 0.054 | 0.589 ± 0.108 | 0.681 ± 0.041 |
| DEF RS1-2 | RF | 0.767 ± 0.097 | 0.545 ± 0.124 | 0.461 ± 0.093 | 0.472 ± 0.075 | 0.472 ± 0.126 | 0.832 ± 0.041 |
| DEF RS1-2 | XGB | 0.789 ± 0.068 | 0.552 ± 0.122 | 0.493 ± 0.112 | 0.527 ± 0.124 | 0.488 ± 0.129 | 0.840 ± 0.031 |
| DEF RS1-2 | MLP | 0.807 ± 0.048 | 0.579 ± 0.116 | 0.456 ± 0.136 | 0.458 ± 0.136 | 0.473 ± 0.158 | 0.802 ± 0.040 |
| DEF RS1-3 | LogReg | 0.805 ± 0.038 | 0.520 ± 0.055 | 0.476 ± 0.077 | 0.464 ± 0.062 | 0.551 ± 0.117 | 0.727 ± 0.050 |
| DEF RS1-3 | RF | 0.813 ± 0.092 | 0.579 ± 0.106 | 0.441 ± 0.064 | 0.448 ± 0.061 | 0.442 ± 0.070 | 0.844 ± 0.035 |
| DEF RS1-3 | XGB | 0.826 ± 0.074 | 0.563 ± 0.105 | 0.429 ± 0.094 | 0.460 ± 0.091 | 0.427 ± 0.099 | 0.820 ± 0.026 |
| DEF RS1-3 | MLP | 0.786 ± 0.076 | 0.531 ± 0.088 | 0.451 ± 0.093 | 0.461 ± 0.087 | 0.465 ± 0.116 | 0.805 ± 0.048 |
| DEF RS1-5 | LogReg | 0.854 ± 0.048 | 0.613 ± 0.100 | 0.537 ± 0.094 | 0.507 ± 0.070 | 0.647 ± 0.162 | 0.767 ± 0.043 |
| DEF RS1-5 | RF | 0.882 ± 0.039 | 0.666 ± 0.131 | 0.558 ± 0.128 | 0.564 ± 0.140 | 0.596 ± 0.175 | 0.838 ± 0.024 |
| DEF RS1-5 | XGB | 0.861 ± 0.060 | 0.646 ± 0.100 | 0.575 ± 0.131 | 0.587 ± 0.146 | 0.594 ± 0.156 | 0.843 ± 0.030 |
| DEF RS1-5 | MLP | 0.849 ± 0.069 | 0.600 ± 0.100 | 0.522 ± 0.132 | 0.523 ± 0.144 | 0.534 ± 0.149 | 0.820 ± 0.050 |
| MID RS1 | LogReg | 0.653 ± 0.087 | 0.451 ± 0.033 | 0.373 ± 0.051 | 0.408 ± 0.040 | 0.367 ± 0.090 | 0.589 ± 0.049 |
| MID RS1 | RF | 0.670 ± 0.096 | 0.483 ± 0.072 | 0.393 ± 0.063 | 0.397 ± 0.072 | 0.413 ± 0.076 | 0.763 ± 0.032 |
| MID RS1 | XGB | 0.688 ± 0.113 | 0.482 ± 0.082 | 0.407 ± 0.060 | 0.416 ± 0.070 | 0.419 ± 0.068 | 0.732 ± 0.078 |
| MID RS1 | MLP | 0.665 ± 0.072 | 0.470 ± 0.033 | 0.422 ± 0.031 | 0.426 ± 0.026 | 0.434 ± 0.036 | 0.736 ± 0.064 |
| MID RS1-2 | LogReg | 0.769 ± 0.056 | 0.506 ± 0.082 | 0.439 ± 0.082 | 0.450 ± 0.067 | 0.484 ± 0.117 | 0.669 ± 0.075 |
| MID RS1-2 | RF | 0.777 ± 0.055 | 0.521 ± 0.063 | 0.407 ± 0.057 | 0.403 ± 0.059 | 0.428 ± 0.066 | 0.744 ± 0.043 |
| MID RS1-2 | XGB | 0.777 ± 0.058 | 0.559 ± 0.095 | 0.426 ± 0.077 | 0.432 ± 0.073 | 0.433 ± 0.082 | 0.770 ± 0.066 |
| MID RS1-2 | MLP | 0.773 ± 0.059 | 0.525 ± 0.064 | 0.439 ± 0.075 | 0.444 ± 0.079 | 0.447 ± 0.082 | 0.759 ± 0.037 |
| MID RS1-3 | LogReg | 0.788 ± 0.037 | 0.521 ± 0.066 | 0.444 ± 0.058 | 0.448 ± 0.049 | 0.493 ± 0.097 | 0.697 ± 0.029 |
| MID RS1-3 | RF | 0.806 ± 0.064 | 0.553 ± 0.062 | 0.438 ± 0.043 | 0.437 ± 0.046 | 0.451 ± 0.041 | 0.775 ± 0.056 |
| MID RS1-3 | XGB | 0.801 ± 0.052 | 0.536 ± 0.028 | 0.454 ± 0.025 | 0.458 ± 0.034 | 0.460 ± 0.039 | 0.790 ± 0.053 |
| MID RS1-3 | MLP | 0.781 ± 0.050 | 0.542 ± 0.071 | 0.459 ± 0.086 | 0.463 ± 0.083 | 0.461 ± 0.088 | 0.775 ± 0.063 |
| MID RS1-5 | LogReg | 0.856 ± 0.056 | 0.581 ± 0.120 | 0.504 ± 0.100 | 0.500 ± 0.081 | 0.546 ± 0.145 | 0.756 ± 0.078 |
| MID RS1-5 | RF | 0.893 ± 0.048 | 0.642 ± 0.104 | 0.489 ± 0.038 | 0.485 ± 0.035 | 0.507 ± 0.056 | 0.832 ± 0.028 |
| MID RS1-5 | XGB | 0.874 ± 0.033 | 0.610 ± 0.071 | 0.543 ± 0.110 | 0.549 ± 0.137 | 0.558 ± 0.124 | 0.821 ± 0.039 |
| MID RS1-5 | MLP | 0.853 ± 0.059 | 0.572 ± 0.074 | 0.480 ± 0.059 | 0.480 ± 0.051 | 0.485 ± 0.071 | 0.823 ± 0.049 |
| FWD RS1 | LogReg | 0.715 ± 0.110 | 0.587 ± 0.141 | 0.457 ± 0.100 | 0.451 ± 0.074 | 0.525 ± 0.166 | 0.623 ± 0.070 |
| FWD RS1 | RF | 0.742 ± 0.081 | 0.638 ± 0.141 | 0.469 ± 0.139 | 0.505 ± 0.185 | 0.474 ± 0.145 | 0.740 ± 0.027 |
| FWD RS1 | XGB | 0.720 ± 0.089 | 0.567 ± 0.130 | 0.476 ± 0.174 | 0.496 ± 0.202 | 0.486 ± 0.176 | 0.719 ± 0.051 |
| FWD RS1 | MLP | 0.709 ± 0.104 | 0.568 ± 0.137 | 0.504 ± 0.171 | 0.508 ± 0.171 | 0.532 ± 0.199 | 0.681 ± 0.063 |
| FWD RS1-2 | LogReg | 0.765 ± 0.075 | 0.620 ± 0.153 | 0.507 ± 0.089 | 0.493 ± 0.070 | 0.607 ± 0.161 | 0.661 ± 0.054 |
| FWD RS1-2 | RF | 0.758 ± 0.104 | 0.617 ± 0.145 | 0.509 ± 0.133 | 0.503 ± 0.115 | 0.548 ± 0.182 | 0.724 ± 0.078 |
| FWD RS1-2 | XGB | 0.728 ± 0.117 | 0.587 ± 0.123 | 0.515 ± 0.139 | 0.524 ± 0.147 | 0.532 ± 0.158 | 0.698 ± 0.082 |
| FWD RS1-2 | MLP | 0.723 ± 0.097 | 0.573 ± 0.149 | 0.427 ± 0.096 | 0.432 ± 0.100 | 0.438 ± 0.124 | 0.653 ± 0.067 |
| FWD RS1-3 | LogReg | 0.770 ± 0.070 | 0.587 ± 0.122 | 0.472 ± 0.093 | 0.465 ± 0.068 | 0.555 ± 0.148 | 0.644 ± 0.063 |
| FWD RS1-3 | RF | 0.823 ± 0.084 | 0.649 ± 0.134 | 0.508 ± 0.127 | 0.507 ± 0.119 | 0.540 ± 0.147 | 0.747 ± 0.057 |
| FWD RS1-3 | XGB | 0.799 ± 0.079 | 0.595 ± 0.119 | 0.521 ± 0.095 | 0.520 ± 0.090 | 0.546 ± 0.120 | 0.740 ± 0.047 |
| FWD RS1-3 | MLP | 0.748 ± 0.060 | 0.536 ± 0.098 | 0.446 ± 0.125 | 0.437 ± 0.108 | 0.470 ± 0.164 | 0.695 ± 0.069 |
| FWD RS1-5 | LogReg | 0.842 ± 0.049 | 0.667 ± 0.112 | 0.528 ± 0.077 | 0.512 ± 0.061 | 0.603 ± 0.136 | 0.739 ± 0.057 |
| FWD RS1-5 | RF | 0.879 ± 0.043 | 0.713 ± 0.101 | 0.563 ± 0.098 | 0.580 ± 0.113 | 0.558 ± 0.092 | 0.832 ± 0.038 |
| FWD RS1-5 | XGB | 0.869 ± 0.046 | 0.708 ± 0.083 | 0.557 ± 0.101 | 0.551 ± 0.092 | 0.575 ± 0.121 | 0.804 ± 0.042 |
| FWD RS1-5 | MLP | 0.818 ± 0.068 | 0.622 ± 0.126 | 0.573 ± 0.133 | 0.564 ± 0.141 | 0.612 ± 0.151 | 0.779 ± 0.071 |

*Source: `SAGI_NORMALIZED_E10_E18/e18_freeze/results/tables/TABLE_C_cv_performance.csv`.*

### C.3 Cross-validated per-class ROC AUC and F1

| Dataset | Algorithm | ROC AUC Regular | ROC AUC Elite | ROC AUC Superstar | F1 Regular | F1 Elite | F1 Superstar |
|---|---|---|---|---|---|---|---|
| **RAW representation** | | | | | | | |
| GK RS1 | LogReg | 0.663 ± 0.140 | 0.593 ± 0.206 | 0.545 ± 0.366 | 0.687 ± 0.131 | 0.455 ± 0.243 | 0.229 ± 0.320 |
| GK RS1 | RF | 0.631 ± 0.162 | 0.511 ± 0.246 | 0.423 ± 0.357 | 0.737 ± 0.095 | 0.409 ± 0.222 | 0.000 ± 0.000 |
| GK RS1 | XGB | 0.560 ± 0.215 | 0.451 ± 0.163 | 0.413 ± 0.331 | 0.672 ± 0.079 | 0.271 ± 0.193 | 0.063 ± 0.177 |
| GK RS1 | MLP | 0.623 ± 0.122 | 0.625 ± 0.207 | 0.544 ± 0.378 | 0.651 ± 0.071 | 0.389 ± 0.214 | 0.208 ± 0.292 |
| GK RS1-2 | LogReg | 0.680 ± 0.186 | 0.594 ± 0.199 | 0.503 ± 0.399 | 0.685 ± 0.086 | 0.356 ± 0.243 | 0.208 ± 0.292 |
| GK RS1-2 | RF | 0.660 ± 0.188 | 0.541 ± 0.202 | 0.541 ± 0.412 | 0.749 ± 0.112 | 0.278 ± 0.236 | 0.000 ± 0.000 |
| GK RS1-2 | XGB | 0.749 ± 0.101 | 0.636 ± 0.102 | 0.577 ± 0.383 | 0.749 ± 0.048 | 0.282 ± 0.211 | 0.167 ± 0.309 |
| GK RS1-2 | MLP | 0.688 ± 0.174 | 0.635 ± 0.210 | 0.508 ± 0.341 | 0.716 ± 0.127 | 0.449 ± 0.259 | 0.208 ± 0.396 |
| GK RS1-3 | LogReg | 0.856 ± 0.131 | 0.785 ± 0.162 | 0.601 ± 0.283 | 0.830 ± 0.105 | 0.674 ± 0.183 | 0.042 ± 0.118 |
| GK RS1-3 | RF | 0.856 ± 0.116 | 0.831 ± 0.149 | 0.552 ± 0.352 | 0.863 ± 0.052 | 0.558 ± 0.152 | 0.000 ± 0.000 |
| GK RS1-3 | XGB | 0.801 ± 0.126 | 0.759 ± 0.145 | 0.410 ± 0.365 | 0.809 ± 0.128 | 0.505 ± 0.169 | 0.000 ± 0.000 |
| GK RS1-3 | MLP | 0.835 ± 0.124 | 0.844 ± 0.117 | 0.590 ± 0.356 | 0.828 ± 0.150 | 0.701 ± 0.163 | 0.133 ± 0.257 |
| GK RS1-5 | LogReg | 0.957 ± 0.052 | 0.833 ± 0.179 | 0.758 ± 0.270 | 0.893 ± 0.138 | 0.664 ± 0.185 | 0.250 ± 0.345 |
| GK RS1-5 | RF | 0.934 ± 0.083 | 0.872 ± 0.098 | 0.862 ± 0.179 | 0.867 ± 0.083 | 0.655 ± 0.132 | 0.083 ± 0.236 |
| GK RS1-5 | XGB | 0.933 ± 0.102 | 0.868 ± 0.107 | 0.874 ± 0.197 | 0.887 ± 0.088 | 0.617 ± 0.184 | 0.375 ± 0.415 |
| GK RS1-5 | MLP | 0.930 ± 0.097 | 0.839 ± 0.167 | 0.776 ± 0.273 | 0.912 ± 0.107 | 0.630 ± 0.304 | 0.313 ± 0.339 |
| DEF RS1 | LogReg | 0.767 ± 0.098 | 0.664 ± 0.083 | 0.770 ± 0.167 | 0.787 ± 0.051 | 0.299 ± 0.109 | 0.215 ± 0.303 |
| DEF RS1 | RF | 0.757 ± 0.091 | 0.687 ± 0.107 | 0.716 ± 0.174 | 0.875 ± 0.039 | 0.293 ± 0.117 | 0.000 ± 0.000 |
| DEF RS1 | XGB | 0.739 ± 0.085 | 0.690 ± 0.114 | 0.732 ± 0.183 | 0.876 ± 0.039 | 0.266 ± 0.171 | 0.000 ± 0.000 |
| DEF RS1 | MLP | 0.718 ± 0.131 | 0.672 ± 0.112 | 0.752 ± 0.130 | 0.851 ± 0.040 | 0.225 ± 0.145 | 0.000 ± 0.000 |
| DEF RS1-2 | LogReg | 0.801 ± 0.054 | 0.670 ± 0.100 | 0.887 ± 0.091 | 0.817 ± 0.022 | 0.323 ± 0.127 | 0.210 ± 0.166 |
| DEF RS1-2 | RF | 0.818 ± 0.075 | 0.763 ± 0.099 | 0.829 ± 0.087 | 0.913 ± 0.019 | 0.364 ± 0.131 | 0.000 ± 0.000 |
| DEF RS1-2 | XGB | 0.811 ± 0.077 | 0.765 ± 0.099 | 0.874 ± 0.096 | 0.922 ± 0.020 | 0.384 ± 0.128 | 0.117 ± 0.249 |
| DEF RS1-2 | MLP | 0.768 ± 0.090 | 0.720 ± 0.113 | 0.883 ± 0.120 | 0.894 ± 0.022 | 0.323 ± 0.160 | 0.340 ± 0.381 |
| DEF RS1-3 | LogReg | 0.830 ± 0.062 | 0.727 ± 0.099 | 0.822 ± 0.133 | 0.836 ± 0.029 | 0.393 ± 0.092 | 0.189 ± 0.157 |
| DEF RS1-3 | RF | 0.841 ± 0.072 | 0.808 ± 0.075 | 0.832 ± 0.163 | 0.909 ± 0.012 | 0.345 ± 0.145 | 0.000 ± 0.000 |
| DEF RS1-3 | XGB | 0.830 ± 0.077 | 0.789 ± 0.091 | 0.852 ± 0.125 | 0.912 ± 0.016 | 0.362 ± 0.107 | 0.050 ± 0.158 |
| DEF RS1-3 | MLP | 0.797 ± 0.092 | 0.746 ± 0.076 | 0.828 ± 0.114 | 0.896 ± 0.034 | 0.377 ± 0.114 | 0.080 ± 0.169 |
| DEF RS1-5 | LogReg | 0.871 ± 0.058 | 0.766 ± 0.087 | 0.937 ± 0.053 | 0.865 ± 0.031 | 0.410 ± 0.105 | 0.259 ± 0.187 |
| DEF RS1-5 | RF | 0.882 ± 0.035 | 0.835 ± 0.052 | 0.928 ± 0.086 | 0.916 ± 0.020 | 0.491 ± 0.119 | 0.117 ± 0.249 |
| DEF RS1-5 | XGB | 0.866 ± 0.048 | 0.815 ± 0.039 | 0.907 ± 0.096 | 0.910 ± 0.029 | 0.476 ± 0.090 | 0.247 ± 0.281 |
| DEF RS1-5 | MLP | 0.841 ± 0.065 | 0.786 ± 0.090 | 0.912 ± 0.105 | 0.906 ± 0.023 | 0.430 ± 0.116 | 0.297 ± 0.265 |
| MID RS1 | LogReg | 0.777 ± 0.078 | 0.689 ± 0.058 | 0.485 ± 0.199 | 0.747 ± 0.046 | 0.339 ± 0.099 | 0.033 ± 0.070 |
| MID RS1 | RF | 0.725 ± 0.101 | 0.679 ± 0.091 | 0.539 ± 0.202 | 0.837 ± 0.051 | 0.314 ± 0.116 | 0.000 ± 0.000 |
| MID RS1 | XGB | 0.737 ± 0.093 | 0.715 ± 0.103 | 0.597 ± 0.186 | 0.853 ± 0.055 | 0.393 ± 0.161 | 0.018 ± 0.057 |
| MID RS1 | MLP | 0.768 ± 0.031 | 0.725 ± 0.047 | 0.521 ± 0.143 | 0.847 ± 0.043 | 0.375 ± 0.118 | 0.000 ± 0.000 |
| MID RS1-2 | LogReg | 0.826 ± 0.057 | 0.719 ± 0.123 | 0.723 ± 0.149 | 0.805 ± 0.052 | 0.378 ± 0.133 | 0.052 ± 0.086 |
| MID RS1-2 | RF | 0.809 ± 0.041 | 0.760 ± 0.082 | 0.802 ± 0.144 | 0.879 ± 0.022 | 0.360 ± 0.152 | 0.029 ± 0.090 |
| MID RS1-2 | XGB | 0.775 ± 0.058 | 0.728 ± 0.101 | 0.782 ± 0.156 | 0.853 ± 0.023 | 0.290 ± 0.172 | 0.050 ± 0.158 |
| MID RS1-2 | MLP | 0.776 ± 0.045 | 0.748 ± 0.101 | 0.673 ± 0.135 | 0.854 ± 0.035 | 0.334 ± 0.127 | 0.117 ± 0.249 |
| MID RS1-3 | LogReg | 0.847 ± 0.058 | 0.747 ± 0.064 | 0.753 ± 0.119 | 0.822 ± 0.037 | 0.318 ± 0.179 | 0.135 ± 0.094 |
| MID RS1-3 | RF | 0.869 ± 0.052 | 0.807 ± 0.051 | 0.775 ± 0.113 | 0.886 ± 0.040 | 0.468 ± 0.118 | 0.000 ± 0.000 |
| MID RS1-3 | XGB | 0.824 ± 0.059 | 0.758 ± 0.056 | 0.809 ± 0.070 | 0.890 ± 0.037 | 0.384 ± 0.130 | 0.073 ± 0.155 |
| MID RS1-3 | MLP | 0.805 ± 0.075 | 0.770 ± 0.078 | 0.687 ± 0.112 | 0.867 ± 0.031 | 0.408 ± 0.113 | 0.040 ± 0.126 |
| MID RS1-5 | LogReg | 0.917 ± 0.038 | 0.803 ± 0.081 | 0.822 ± 0.149 | 0.891 ± 0.045 | 0.510 ± 0.143 | 0.185 ± 0.177 |
| MID RS1-5 | RF | 0.924 ± 0.040 | 0.885 ± 0.044 | 0.878 ± 0.111 | 0.908 ± 0.032 | 0.495 ± 0.176 | 0.050 ± 0.158 |
| MID RS1-5 | XGB | 0.928 ± 0.038 | 0.875 ± 0.046 | 0.894 ± 0.085 | 0.917 ± 0.021 | 0.518 ± 0.139 | 0.230 ± 0.340 |
| MID RS1-5 | MLP | 0.895 ± 0.049 | 0.846 ± 0.065 | 0.788 ± 0.117 | 0.907 ± 0.031 | 0.483 ± 0.142 | 0.090 ± 0.191 |
| FWD RS1 | LogReg | 0.718 ± 0.096 | 0.618 ± 0.083 | 0.793 ± 0.304 | 0.730 ± 0.081 | 0.355 ± 0.086 | 0.242 ± 0.224 |
| FWD RS1 | RF | 0.722 ± 0.088 | 0.640 ± 0.095 | 0.859 ± 0.224 | 0.849 ± 0.037 | 0.331 ± 0.132 | 0.333 ± 0.444 |
| FWD RS1 | XGB | 0.695 ± 0.082 | 0.625 ± 0.068 | 0.854 ± 0.203 | 0.839 ± 0.038 | 0.328 ± 0.140 | 0.323 ± 0.373 |
| FWD RS1 | MLP | 0.688 ± 0.096 | 0.605 ± 0.093 | 0.850 ± 0.252 | 0.814 ± 0.062 | 0.306 ± 0.120 | 0.333 ± 0.377 |
| FWD RS1-2 | LogReg | 0.758 ± 0.067 | 0.647 ± 0.067 | 0.838 ± 0.189 | 0.741 ± 0.058 | 0.360 ± 0.081 | 0.305 ± 0.250 |
| FWD RS1-2 | RF | 0.761 ± 0.094 | 0.692 ± 0.109 | 0.788 ± 0.304 | 0.825 ± 0.052 | 0.474 ± 0.121 | 0.217 ± 0.284 |
| FWD RS1-2 | XGB | 0.732 ± 0.088 | 0.668 ± 0.100 | 0.857 ± 0.158 | 0.800 ± 0.048 | 0.427 ± 0.121 | 0.273 ± 0.337 |
| FWD RS1-2 | MLP | 0.722 ± 0.077 | 0.661 ± 0.084 | 0.800 ± 0.145 | 0.792 ± 0.048 | 0.367 ± 0.142 | 0.142 ± 0.249 |
| FWD RS1-3 | LogReg | 0.797 ± 0.079 | 0.688 ± 0.088 | 0.800 ± 0.234 | 0.775 ± 0.047 | 0.436 ± 0.093 | 0.273 ± 0.254 |
| FWD RS1-3 | RF | 0.801 ± 0.098 | 0.745 ± 0.095 | 0.938 ± 0.075 | 0.856 ± 0.034 | 0.449 ± 0.149 | 0.167 ± 0.360 |
| FWD RS1-3 | XGB | 0.770 ± 0.080 | 0.690 ± 0.080 | 0.906 ± 0.106 | 0.831 ± 0.029 | 0.352 ± 0.159 | 0.297 ± 0.355 |
| FWD RS1-3 | MLP | 0.760 ± 0.055 | 0.680 ± 0.079 | 0.697 ± 0.268 | 0.830 ± 0.033 | 0.398 ± 0.113 | 0.267 ± 0.370 |
| FWD RS1-5 | LogReg | 0.881 ± 0.058 | 0.759 ± 0.096 | 0.861 ± 0.209 | 0.837 ± 0.038 | 0.519 ± 0.108 | 0.175 ± 0.250 |
| FWD RS1-5 | RF | 0.885 ± 0.048 | 0.828 ± 0.068 | 0.913 ± 0.135 | 0.904 ± 0.038 | 0.583 ± 0.150 | 0.183 ± 0.299 |
| FWD RS1-5 | XGB | 0.867 ± 0.043 | 0.813 ± 0.052 | 0.911 ± 0.135 | 0.889 ± 0.044 | 0.550 ± 0.137 | 0.313 ± 0.284 |
| FWD RS1-5 | MLP | 0.868 ± 0.045 | 0.812 ± 0.066 | 0.874 ± 0.165 | 0.879 ± 0.039 | 0.543 ± 0.135 | 0.302 ± 0.368 |
| **NORMALIZED representation** | | | | | | | |
| GK RS1 | LogReg | 0.658 ± 0.128 | 0.663 ± 0.217 | 0.498 ± 0.345 | 0.698 ± 0.126 | 0.414 ± 0.291 | 0.125 ± 0.354 |
| GK RS1 | RF | 0.634 ± 0.157 | 0.555 ± 0.198 | 0.353 ± 0.298 | 0.737 ± 0.125 | 0.373 ± 0.206 | 0.000 ± 0.000 |
| GK RS1 | XGB | 0.572 ± 0.158 | 0.511 ± 0.137 | 0.438 ± 0.248 | 0.722 ± 0.134 | 0.385 ± 0.148 | 0.000 ± 0.000 |
| GK RS1 | MLP | 0.670 ± 0.131 | 0.635 ± 0.141 | 0.494 ± 0.323 | 0.721 ± 0.086 | 0.456 ± 0.160 | 0.125 ± 0.354 |
| GK RS1-2 | LogReg | 0.735 ± 0.167 | 0.618 ± 0.213 | 0.542 ± 0.419 | 0.735 ± 0.104 | 0.377 ± 0.226 | 0.196 ± 0.280 |
| GK RS1-2 | RF | 0.702 ± 0.109 | 0.599 ± 0.119 | 0.680 ± 0.336 | 0.760 ± 0.046 | 0.225 ± 0.249 | 0.000 ± 0.000 |
| GK RS1-2 | XGB | 0.662 ± 0.124 | 0.594 ± 0.123 | 0.586 ± 0.359 | 0.762 ± 0.139 | 0.412 ± 0.162 | 0.125 ± 0.354 |
| GK RS1-2 | MLP | 0.712 ± 0.171 | 0.665 ± 0.187 | 0.531 ± 0.382 | 0.755 ± 0.133 | 0.347 ± 0.292 | 0.167 ± 0.309 |
| GK RS1-3 | LogReg | 0.848 ± 0.104 | 0.802 ± 0.122 | 0.531 ± 0.355 | 0.842 ± 0.092 | 0.645 ± 0.135 | 0.063 ± 0.177 |
| GK RS1-3 | RF | 0.862 ± 0.105 | 0.827 ± 0.118 | 0.494 ± 0.366 | 0.877 ± 0.051 | 0.600 ± 0.192 | 0.000 ± 0.000 |
| GK RS1-3 | XGB | 0.856 ± 0.122 | 0.816 ± 0.119 | 0.488 ± 0.383 | 0.854 ± 0.090 | 0.527 ± 0.131 | 0.000 ± 0.000 |
| GK RS1-3 | MLP | 0.828 ± 0.117 | 0.851 ± 0.129 | 0.582 ± 0.354 | 0.808 ± 0.151 | 0.604 ± 0.126 | 0.063 ± 0.177 |
| GK RS1-5 | LogReg | 0.946 ± 0.074 | 0.820 ± 0.146 | 0.748 ± 0.274 | 0.900 ± 0.093 | 0.615 ± 0.287 | 0.271 ± 0.398 |
| GK RS1-5 | RF | 0.920 ± 0.110 | 0.875 ± 0.119 | 0.844 ± 0.222 | 0.872 ± 0.079 | 0.684 ± 0.134 | 0.208 ± 0.396 |
| GK RS1-5 | XGB | 0.937 ± 0.091 | 0.880 ± 0.103 | 0.865 ± 0.173 | 0.884 ± 0.085 | 0.690 ± 0.152 | 0.458 ± 0.502 |
| GK RS1-5 | MLP | 0.947 ± 0.092 | 0.863 ± 0.168 | 0.796 ± 0.315 | 0.910 ± 0.078 | 0.587 ± 0.266 | 0.292 ± 0.415 |
| DEF RS1 | LogReg | 0.769 ± 0.105 | 0.657 ± 0.087 | 0.773 ± 0.174 | 0.780 ± 0.041 | 0.294 ± 0.092 | 0.179 ± 0.194 |
| DEF RS1 | RF | 0.764 ± 0.090 | 0.705 ± 0.106 | 0.709 ± 0.136 | 0.870 ± 0.045 | 0.293 ± 0.155 | 0.040 ± 0.126 |
| DEF RS1 | XGB | 0.734 ± 0.097 | 0.686 ± 0.111 | 0.727 ± 0.130 | 0.879 ± 0.040 | 0.250 ± 0.142 | 0.095 ± 0.220 |
| DEF RS1 | MLP | 0.716 ± 0.077 | 0.675 ± 0.077 | 0.731 ± 0.162 | 0.866 ± 0.041 | 0.293 ± 0.140 | 0.000 ± 0.000 |
| DEF RS1-2 | LogReg | 0.800 ± 0.053 | 0.688 ± 0.101 | 0.882 ± 0.073 | 0.808 ± 0.035 | 0.343 ± 0.096 | 0.228 ± 0.171 |
| DEF RS1-2 | RF | 0.803 ± 0.058 | 0.739 ± 0.092 | 0.758 ± 0.202 | 0.913 ± 0.021 | 0.403 ± 0.122 | 0.067 ± 0.211 |
| DEF RS1-2 | XGB | 0.780 ± 0.072 | 0.739 ± 0.101 | 0.849 ± 0.086 | 0.914 ± 0.017 | 0.380 ± 0.135 | 0.183 ± 0.299 |
| DEF RS1-2 | MLP | 0.784 ± 0.055 | 0.737 ± 0.081 | 0.901 ± 0.100 | 0.896 ± 0.025 | 0.321 ± 0.135 | 0.150 ± 0.337 |
| DEF RS1-3 | LogReg | 0.829 ± 0.053 | 0.737 ± 0.082 | 0.850 ± 0.052 | 0.841 ± 0.034 | 0.415 ± 0.110 | 0.171 ± 0.156 |
| DEF RS1-3 | RF | 0.836 ± 0.073 | 0.801 ± 0.088 | 0.801 ± 0.188 | 0.921 ± 0.020 | 0.401 ± 0.175 | 0.000 ± 0.000 |
| DEF RS1-3 | XGB | 0.829 ± 0.077 | 0.783 ± 0.091 | 0.865 ± 0.116 | 0.908 ± 0.011 | 0.330 ± 0.141 | 0.050 ± 0.158 |
| DEF RS1-3 | MLP | 0.774 ± 0.083 | 0.742 ± 0.082 | 0.841 ± 0.105 | 0.896 ± 0.030 | 0.376 ± 0.177 | 0.080 ± 0.169 |
| DEF RS1-5 | LogReg | 0.862 ± 0.060 | 0.764 ± 0.071 | 0.934 ± 0.067 | 0.874 ± 0.031 | 0.437 ± 0.064 | 0.298 ± 0.253 |
| DEF RS1-5 | RF | 0.879 ± 0.035 | 0.832 ± 0.050 | 0.935 ± 0.087 | 0.914 ± 0.014 | 0.510 ± 0.110 | 0.250 ± 0.326 |
| DEF RS1-5 | XGB | 0.857 ± 0.064 | 0.811 ± 0.053 | 0.916 ± 0.092 | 0.919 ± 0.020 | 0.490 ± 0.080 | 0.317 ± 0.337 |
| DEF RS1-5 | MLP | 0.849 ± 0.065 | 0.803 ± 0.096 | 0.895 ± 0.104 | 0.906 ± 0.025 | 0.435 ± 0.139 | 0.223 ± 0.298 |
| MID RS1 | LogReg | 0.777 ± 0.078 | 0.702 ± 0.071 | 0.480 ± 0.224 | 0.759 ± 0.036 | 0.345 ± 0.129 | 0.014 ± 0.045 |
| MID RS1 | RF | 0.760 ± 0.076 | 0.726 ± 0.084 | 0.525 ± 0.248 | 0.863 ± 0.024 | 0.316 ± 0.195 | 0.000 ± 0.000 |
| MID RS1 | XGB | 0.741 ± 0.076 | 0.697 ± 0.081 | 0.627 ± 0.263 | 0.846 ± 0.046 | 0.327 ± 0.146 | 0.047 ± 0.102 |
| MID RS1 | MLP | 0.760 ± 0.060 | 0.736 ± 0.067 | 0.498 ± 0.212 | 0.844 ± 0.047 | 0.424 ± 0.067 | 0.000 ± 0.000 |
| MID RS1-2 | LogReg | 0.819 ± 0.050 | 0.727 ± 0.122 | 0.762 ± 0.137 | 0.810 ± 0.043 | 0.420 ± 0.156 | 0.087 ± 0.123 |
| MID RS1-2 | RF | 0.810 ± 0.044 | 0.742 ± 0.084 | 0.778 ± 0.183 | 0.857 ± 0.022 | 0.340 ± 0.163 | 0.025 ± 0.079 |
| MID RS1-2 | XGB | 0.790 ± 0.053 | 0.729 ± 0.081 | 0.811 ± 0.161 | 0.874 ± 0.039 | 0.355 ± 0.165 | 0.050 ± 0.158 |
| MID RS1-2 | MLP | 0.801 ± 0.037 | 0.778 ± 0.087 | 0.741 ± 0.164 | 0.867 ± 0.021 | 0.375 ± 0.111 | 0.075 ± 0.169 |
| MID RS1-3 | LogReg | 0.847 ± 0.061 | 0.756 ± 0.064 | 0.762 ± 0.116 | 0.842 ± 0.032 | 0.390 ± 0.155 | 0.101 ± 0.108 |
| MID RS1-3 | RF | 0.861 ± 0.047 | 0.802 ± 0.056 | 0.755 ± 0.116 | 0.879 ± 0.036 | 0.436 ± 0.101 | 0.000 ± 0.000 |
| MID RS1-3 | XGB | 0.844 ± 0.056 | 0.790 ± 0.063 | 0.770 ± 0.089 | 0.896 ± 0.047 | 0.428 ± 0.062 | 0.040 ± 0.126 |
| MID RS1-3 | MLP | 0.829 ± 0.058 | 0.772 ± 0.078 | 0.743 ± 0.098 | 0.885 ± 0.040 | 0.402 ± 0.159 | 0.090 ± 0.191 |
| MID RS1-5 | LogReg | 0.913 ± 0.038 | 0.813 ± 0.083 | 0.843 ± 0.117 | 0.882 ± 0.047 | 0.501 ± 0.148 | 0.130 ± 0.185 |
| MID RS1-5 | RF | 0.924 ± 0.042 | 0.880 ± 0.036 | 0.876 ± 0.119 | 0.915 ± 0.024 | 0.554 ± 0.104 | 0.000 ± 0.000 |
| MID RS1-5 | XGB | 0.916 ± 0.038 | 0.853 ± 0.049 | 0.853 ± 0.087 | 0.914 ± 0.019 | 0.531 ± 0.088 | 0.183 ± 0.299 |
| MID RS1-5 | MLP | 0.908 ± 0.052 | 0.865 ± 0.058 | 0.785 ± 0.131 | 0.918 ± 0.032 | 0.521 ± 0.149 | 0.000 ± 0.000 |
| FWD RS1 | LogReg | 0.716 ± 0.099 | 0.634 ± 0.070 | 0.795 ± 0.287 | 0.750 ± 0.063 | 0.407 ± 0.074 | 0.214 ± 0.250 |
| FWD RS1 | RF | 0.722 ± 0.080 | 0.640 ± 0.093 | 0.864 ± 0.188 | 0.850 ± 0.017 | 0.255 ± 0.127 | 0.300 ± 0.399 |
| FWD RS1 | XGB | 0.687 ± 0.082 | 0.618 ± 0.100 | 0.855 ± 0.198 | 0.837 ± 0.030 | 0.258 ± 0.138 | 0.333 ± 0.444 |
| FWD RS1 | MLP | 0.693 ± 0.083 | 0.601 ± 0.087 | 0.834 ± 0.246 | 0.801 ± 0.041 | 0.328 ± 0.131 | 0.383 ± 0.431 |
| FWD RS1-2 | LogReg | 0.769 ± 0.057 | 0.662 ± 0.062 | 0.864 ± 0.168 | 0.777 ± 0.053 | 0.441 ± 0.096 | 0.304 ± 0.236 |
| FWD RS1-2 | RF | 0.748 ± 0.080 | 0.703 ± 0.087 | 0.821 ± 0.243 | 0.826 ± 0.068 | 0.456 ± 0.132 | 0.247 ± 0.329 |
| FWD RS1-2 | XGB | 0.723 ± 0.118 | 0.655 ± 0.137 | 0.806 ± 0.245 | 0.809 ± 0.052 | 0.436 ± 0.152 | 0.300 ± 0.367 |
| FWD RS1-2 | MLP | 0.713 ± 0.079 | 0.650 ± 0.098 | 0.808 ± 0.195 | 0.778 ± 0.058 | 0.319 ± 0.142 | 0.183 ± 0.299 |
| FWD RS1-3 | LogReg | 0.787 ± 0.074 | 0.680 ± 0.085 | 0.844 ± 0.151 | 0.758 ± 0.062 | 0.424 ± 0.096 | 0.235 ± 0.277 |
| FWD RS1-3 | RF | 0.796 ± 0.105 | 0.735 ± 0.110 | 0.938 ± 0.070 | 0.849 ± 0.039 | 0.458 ± 0.138 | 0.217 ± 0.369 |
| FWD RS1-3 | XGB | 0.791 ± 0.078 | 0.718 ± 0.108 | 0.886 ± 0.122 | 0.845 ± 0.042 | 0.485 ± 0.099 | 0.233 ± 0.344 |
| FWD RS1-3 | MLP | 0.752 ± 0.069 | 0.674 ± 0.076 | 0.818 ± 0.153 | 0.822 ± 0.045 | 0.382 ± 0.123 | 0.133 ± 0.281 |
| FWD RS1-5 | LogReg | 0.890 ± 0.048 | 0.771 ± 0.079 | 0.865 ± 0.192 | 0.853 ± 0.034 | 0.536 ± 0.104 | 0.196 ± 0.234 |
| FWD RS1-5 | RF | 0.881 ± 0.054 | 0.832 ± 0.062 | 0.925 ± 0.089 | 0.912 ± 0.025 | 0.609 ± 0.107 | 0.167 ± 0.272 |
| FWD RS1-5 | XGB | 0.871 ± 0.039 | 0.819 ± 0.039 | 0.916 ± 0.153 | 0.897 ± 0.028 | 0.568 ± 0.125 | 0.207 ± 0.274 |
| FWD RS1-5 | MLP | 0.866 ± 0.044 | 0.800 ± 0.078 | 0.788 ± 0.223 | 0.876 ± 0.052 | 0.554 ± 0.138 | 0.290 ± 0.353 |

The Superstar standard deviations are wide by construction: the realized per-fold Superstar
count is small, and in the goalkeeper datasets a single fold contains one or two positive
cases. These dispersions describe fold-to-fold variability in a small minority class, not
instability of the pipeline.

---

## Appendix D — Held-out test-set results

Each of the 64 final models per representation was applied to the 421 held-out players
exactly once, after hyperparameter tuning and final fitting were complete. The held-out set
contains 332 Regular, 74 Elite and 15 Superstar players at every observation window. No
parameter, feature set or model was changed in response to these results, and no confidence
intervals were computed for them.

### D.1 Macro performance, both representations (64 matched cells)

| Dataset | Algorithm | ROC AUC RAW | ROC AUC NORM | Δ | AP RAW | AP NORM | Δ |
|---|---|---:|---:|---:|---:|---:|---:|
| GK RS1 | LogReg | 0.529 | 0.620 | +0.0905 | 0.411 | 0.424 | +0.0132 |
| GK RS1 | RF | 0.744 | 0.752 | +0.0081 | 0.594 | 0.640 | +0.0456 |
| GK RS1 | XGB | 0.713 | 0.719 | +0.0066 | 0.501 | 0.602 | +0.1011 |
| GK RS1 | MLP | 0.677 | 0.638 | -0.0388 | 0.454 | 0.546 | +0.0925 |
| GK RS1-2 | LogReg | 0.598 | 0.553 | -0.0454 | 0.444 | 0.408 | -0.0360 |
| GK RS1-2 | RF | 0.732 | 0.709 | -0.0230 | 0.549 | 0.528 | -0.0206 |
| GK RS1-2 | XGB | 0.729 | 0.711 | -0.0176 | 0.535 | 0.536 | +0.0008 |
| GK RS1-2 | MLP | 0.620 | 0.575 | -0.0447 | 0.424 | 0.405 | -0.0190 |
| GK RS1-3 | LogReg | 0.653 | 0.696 | +0.0437 | 0.476 | 0.523 | +0.0475 |
| GK RS1-3 | RF | 0.795 | 0.817 | +0.0220 | 0.615 | 0.592 | -0.0226 |
| GK RS1-3 | XGB | 0.791 | 0.807 | +0.0160 | 0.606 | 0.641 | +0.0352 |
| GK RS1-3 | MLP | 0.735 | 0.749 | +0.0142 | 0.518 | 0.532 | +0.0142 |
| GK RS1-5 | LogReg | 0.816 | 0.757 | -0.0592 | 0.574 | 0.531 | -0.0432 |
| GK RS1-5 | RF | 0.926 | 0.944 | +0.0187 | 0.757 | 0.820 | +0.0635 |
| GK RS1-5 | XGB | 0.866 | 0.876 | +0.0099 | 0.626 | 0.635 | +0.0092 |
| GK RS1-5 | MLP | 0.784 | 0.749 | -0.0347 | 0.543 | 0.516 | -0.0262 |
| DEF RS1 | LogReg | 0.757 | 0.760 | +0.0032 | 0.443 | 0.433 | -0.0102 |
| DEF RS1 | RF | 0.754 | 0.702 | -0.0519 | 0.430 | 0.422 | -0.0085 |
| DEF RS1 | XGB | 0.757 | 0.748 | -0.0093 | 0.444 | 0.451 | +0.0064 |
| DEF RS1 | MLP | 0.750 | 0.754 | +0.0043 | 0.444 | 0.437 | -0.0066 |
| DEF RS1-2 | LogReg | 0.691 | 0.704 | +0.0134 | 0.424 | 0.433 | +0.0091 |
| DEF RS1-2 | RF | 0.740 | 0.765 | +0.0246 | 0.418 | 0.428 | +0.0100 |
| DEF RS1-2 | XGB | 0.703 | 0.730 | +0.0270 | 0.405 | 0.427 | +0.0222 |
| DEF RS1-2 | MLP | 0.733 | 0.761 | +0.0274 | 0.462 | 0.438 | -0.0238 |
| DEF RS1-3 | LogReg | 0.784 | 0.791 | +0.0068 | 0.465 | 0.488 | +0.0236 |
| DEF RS1-3 | RF | 0.822 | 0.822 | +0.0006 | 0.494 | 0.488 | -0.0059 |
| DEF RS1-3 | XGB | 0.803 | 0.848 | +0.0459 | 0.467 | 0.528 | +0.0606 |
| DEF RS1-3 | MLP | 0.816 | 0.819 | +0.0033 | 0.513 | 0.556 | +0.0431 |
| DEF RS1-5 | LogReg | 0.806 | 0.823 | +0.0162 | 0.453 | 0.490 | +0.0374 |
| DEF RS1-5 | RF | 0.858 | 0.867 | +0.0099 | 0.546 | 0.560 | +0.0141 |
| DEF RS1-5 | XGB | 0.841 | 0.847 | +0.0055 | 0.510 | 0.520 | +0.0102 |
| DEF RS1-5 | MLP | 0.809 | 0.784 | -0.0248 | 0.448 | 0.471 | +0.0232 |
| MID RS1 | LogReg | 0.685 | 0.661 | -0.0236 | 0.401 | 0.406 | +0.0052 |
| MID RS1 | RF | 0.677 | 0.647 | -0.0298 | 0.406 | 0.406 | -0.0001 |
| MID RS1 | XGB | 0.694 | 0.697 | +0.0033 | 0.430 | 0.416 | -0.0133 |
| MID RS1 | MLP | 0.721 | 0.727 | +0.0065 | 0.440 | 0.452 | +0.0120 |
| MID RS1-2 | LogReg | 0.743 | 0.738 | -0.0050 | 0.451 | 0.443 | -0.0088 |
| MID RS1-2 | RF | 0.734 | 0.756 | +0.0227 | 0.501 | 0.490 | -0.0106 |
| MID RS1-2 | XGB | 0.801 | 0.739 | -0.0622 | 0.562 | 0.538 | -0.0248 |
| MID RS1-2 | MLP | 0.762 | 0.748 | -0.0141 | 0.486 | 0.489 | +0.0034 |
| MID RS1-3 | LogReg | 0.768 | 0.731 | -0.0366 | 0.500 | 0.487 | -0.0120 |
| MID RS1-3 | RF | 0.773 | 0.795 | +0.0216 | 0.449 | 0.460 | +0.0117 |
| MID RS1-3 | XGB | 0.807 | 0.801 | -0.0064 | 0.489 | 0.475 | -0.0134 |
| MID RS1-3 | MLP | 0.820 | 0.780 | -0.0396 | 0.541 | 0.562 | +0.0208 |
| MID RS1-5 | LogReg | 0.886 | 0.882 | -0.0048 | 0.584 | 0.576 | -0.0084 |
| MID RS1-5 | RF | 0.901 | 0.897 | -0.0039 | 0.600 | 0.607 | +0.0070 |
| MID RS1-5 | XGB | 0.882 | 0.892 | +0.0108 | 0.575 | 0.626 | +0.0509 |
| MID RS1-5 | MLP | 0.835 | 0.876 | +0.0412 | 0.508 | 0.577 | +0.0695 |
| FWD RS1 | LogReg | 0.793 | 0.790 | -0.0027 | 0.627 | 0.557 | -0.0700 |
| FWD RS1 | RF | 0.742 | 0.733 | -0.0095 | 0.555 | 0.485 | -0.0695 |
| FWD RS1 | XGB | 0.733 | 0.707 | -0.0261 | 0.488 | 0.486 | -0.0028 |
| FWD RS1 | MLP | 0.753 | 0.759 | +0.0057 | 0.581 | 0.602 | +0.0207 |
| FWD RS1-2 | LogReg | 0.761 | 0.764 | +0.0029 | 0.609 | 0.593 | -0.0162 |
| FWD RS1-2 | RF | 0.799 | 0.765 | -0.0333 | 0.558 | 0.556 | -0.0027 |
| FWD RS1-2 | XGB | 0.744 | 0.829 | +0.0848 | 0.505 | 0.519 | +0.0140 |
| FWD RS1-2 | MLP | 0.739 | 0.706 | -0.0332 | 0.458 | 0.450 | -0.0081 |
| FWD RS1-3 | LogReg | 0.809 | 0.809 | -0.0002 | 0.652 | 0.617 | -0.0353 |
| FWD RS1-3 | RF | 0.863 | 0.847 | -0.0159 | 0.628 | 0.603 | -0.0253 |
| FWD RS1-3 | XGB | 0.845 | 0.853 | +0.0075 | 0.655 | 0.685 | +0.0296 |
| FWD RS1-3 | MLP | 0.793 | 0.736 | -0.0568 | 0.496 | 0.477 | -0.0191 |
| FWD RS1-5 | LogReg | 0.807 | 0.819 | +0.0119 | 0.571 | 0.552 | -0.0195 |
| FWD RS1-5 | RF | 0.907 | 0.881 | -0.0260 | 0.816 | 0.766 | -0.0502 |
| FWD RS1-5 | XGB | 0.901 | 0.886 | -0.0144 | 0.837 | 0.801 | -0.0364 |
| FWD RS1-5 | MLP | 0.818 | 0.807 | -0.0113 | 0.609 | 0.568 | -0.0416 |

*Source: `E19_RAW_VS_NORMALIZED/tables/TABLE_J1_coprimary_matched_cells.csv` (128 rows).*

### D.2 Aggregate performance by observation window and algorithm

ROC AUC and average precision are aggregated across the four positional groups by
position-stratified weighting — pair counts for ROC AUC and positive counts for average
precision — because no calibration step was performed and probabilities from separately
trained models are therefore not on a common scale. The categorical metrics are computed on
the pooled predictions of all four groups. The average-precision prevalence baseline is
reported beside every average-precision value, as the protocol requires.

| Window | Algorithm | Representation | Macro ROC AUC | Macro AP | AP baseline | Macro F1 | Macro precision | Macro recall | Accuracy |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| RS1 | LogReg | RAW | 0.731 | 0.467 | 0.337 | 0.408 | 0.414 | 0.476 | 0.627 |
| RS1 | LogReg | NORMALIZED | 0.726 | 0.454 | 0.337 | 0.419 | -- | -- | -- |
| RS1 | RF | RAW | 0.721 | 0.472 | 0.337 | 0.466 | 0.537 | 0.440 | 0.741 |
| RS1 | RF | NORMALIZED | 0.686 | 0.460 | 0.337 | 0.441 | -- | -- | -- |
| RS1 | XGB | RAW | 0.726 | 0.457 | 0.337 | 0.451 | 0.450 | 0.459 | 0.743 |
| RS1 | XGB | NORMALIZED | 0.720 | 0.468 | 0.337 | 0.436 | -- | -- | -- |
| RS1 | MLP | RAW | 0.736 | 0.473 | 0.337 | 0.437 | 0.438 | 0.443 | 0.732 |
| RS1 | MLP | NORMALIZED | 0.741 | 0.494 | 0.337 | 0.435 | -- | -- | -- |
| RS1-2 | LogReg | RAW | 0.724 | 0.487 | 0.337 | 0.418 | 0.414 | 0.482 | 0.632 |
| RS1-2 | LogReg | NORMALIZED | 0.727 | 0.479 | 0.337 | 0.433 | -- | -- | -- |
| RS1-2 | RF | RAW | 0.751 | 0.498 | 0.337 | 0.424 | 0.420 | 0.435 | 0.696 |
| RS1-2 | RF | NORMALIZED | 0.760 | 0.496 | 0.337 | 0.475 | -- | -- | -- |
| RS1-2 | XGB | RAW | 0.746 | 0.497 | 0.337 | 0.450 | 0.451 | 0.450 | 0.748 |
| RS1-2 | XGB | NORMALIZED | 0.753 | 0.499 | 0.337 | 0.448 | -- | -- | -- |
| RS1-2 | MLP | RAW | 0.745 | 0.470 | 0.337 | 0.428 | 0.426 | 0.431 | 0.729 |
| RS1-2 | MLP | NORMALIZED | 0.741 | 0.458 | 0.337 | 0.423 | -- | -- | -- |
| RS1-3 | LogReg | RAW | 0.783 | 0.538 | 0.339 | 0.487 | 0.474 | 0.592 | 0.691 |
| RS1-3 | LogReg | NORMALIZED | 0.774 | 0.534 | 0.339 | 0.469 | -- | -- | -- |
| RS1-3 | RF | RAW | 0.816 | 0.542 | 0.339 | 0.504 | 0.604 | 0.472 | 0.777 |
| RS1-3 | RF | NORMALIZED | 0.820 | 0.534 | 0.339 | 0.478 | -- | -- | -- |
| RS1-3 | XGB | RAW | 0.814 | 0.554 | 0.339 | 0.530 | 0.542 | 0.521 | 0.784 |
| RS1-3 | XGB | NORMALIZED | 0.833 | 0.581 | 0.339 | 0.529 | -- | -- | -- |
| RS1-3 | MLP | RAW | 0.808 | 0.520 | 0.339 | 0.490 | 0.494 | 0.488 | 0.781 |
| RS1-3 | MLP | NORMALIZED | 0.783 | 0.535 | 0.339 | 0.475 | -- | -- | -- |
| RS1-5 | LogReg | RAW | 0.834 | 0.548 | 0.339 | 0.554 | 0.523 | 0.658 | 0.741 |
| RS1-5 | LogReg | NORMALIZED | 0.840 | 0.545 | 0.339 | 0.544 | -- | -- | -- |
| RS1-5 | RF | RAW | 0.887 | 0.676 | 0.339 | 0.669 | 0.701 | 0.651 | 0.850 |
| RS1-5 | RF | NORMALIZED | 0.884 | 0.677 | 0.339 | 0.566 | -- | -- | -- |
| RS1-5 | XGB | RAW | 0.872 | 0.648 | 0.339 | 0.546 | 0.558 | 0.539 | 0.817 |
| RS1-5 | XGB | NORMALIZED | 0.873 | 0.657 | 0.339 | 0.602 | -- | -- | -- |
| RS1-5 | MLP | RAW | 0.821 | 0.533 | 0.339 | 0.517 | 0.502 | 0.550 | 0.760 |
| RS1-5 | MLP | NORMALIZED | 0.822 | 0.547 | 0.339 | 0.516 | -- | -- | -- |

*Sources: `e18_freeze/results/tables/TABLE_D2_overall_horizon_performance.csv` (RAW, 16 rows);*
*`E19_RAW_VS_NORMALIZED/tables/TABLE_J2_coprimary_overall_horizon.csv` for the NORMALIZED*
*values on the harmonized metric identities. The prevalence baseline is identical in the two*
*arms to within 1e-9 at every window.*

Three cells are marked `--` for the context-adjusted representation. Its frozen aggregate
table reports pooled precision, pooled recall and pooled F1 **per class** rather than as
macro summaries, and does not report pooled accuracy at all. The per-class values are given
in full in Appendix D.6. They were deliberately not averaged into macro figures here, because
doing so would introduce a quantity that exists in neither frozen result set.

### D.3 Mean aggregate performance across the four algorithms

| Window | RAW macro ROC AUC | RAW macro AP | NORMALIZED macro ROC AUC | NORMALIZED macro AP |
|---|---:|---:|---:|---:|
| RS1 | 0.7285 | 0.4673 | 0.7180 | 0.4689 |
| RS1-2 | 0.7413 | 0.4878 | 0.7451 | 0.4831 |
| RS1-3 | 0.8053 | 0.5385 | 0.8023 | 0.5461 |
| RS1-5 | 0.8535 | 0.6014 | 0.8551 | 0.6063 |

These are averages of the aggregate figures of Appendix D.2, computed after aggregation.
They were not obtained by pooling probabilities from different models.

### D.4 Per-class held-out performance, RAW representation

| Dataset | Algorithm | Class | n | Precision | Recall | F1 | ROC AUC | AP |
|---|---|---|---:|---:|---:|---:|---:|---:|
| GK RS1 | LogReg | Regular | 18 | 0.857 | 0.667 | 0.750 | 0.735 | 0.876 |
| GK RS1 | LogReg | Elite | 7 | 0.273 | 0.429 | 0.333 | 0.493 | 0.269 |
| GK RS1 | LogReg | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.360 | 0.087 |
| GK RS1 | RF | Regular | 18 | 0.750 | 0.833 | 0.789 | 0.728 | 0.796 |
| GK RS1 | RF | Elite | 7 | 0.400 | 0.286 | 0.333 | 0.643 | 0.376 |
| GK RS1 | RF | Superstar | 2 | 0.500 | 0.500 | 0.500 | 0.860 | 0.611 |
| GK RS1 | XGB | Regular | 18 | 0.833 | 0.833 | 0.833 | 0.784 | 0.847 |
| GK RS1 | XGB | Elite | 7 | 0.333 | 0.286 | 0.308 | 0.514 | 0.364 |
| GK RS1 | XGB | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.840 | 0.292 |
| GK RS1 | MLP | Regular | 18 | 0.667 | 0.667 | 0.667 | 0.667 | 0.836 |
| GK RS1 | MLP | Elite | 7 | 0.143 | 0.143 | 0.143 | 0.564 | 0.300 |
| GK RS1 | MLP | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.800 | 0.225 |
| GK RS1-2 | LogReg | Regular | 18 | 0.813 | 0.722 | 0.765 | 0.704 | 0.862 |
| GK RS1-2 | LogReg | Elite | 7 | 0.300 | 0.429 | 0.353 | 0.571 | 0.325 |
| GK RS1-2 | LogReg | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.520 | 0.145 |
| GK RS1-2 | RF | Regular | 18 | 0.762 | 0.889 | 0.821 | 0.802 | 0.878 |
| GK RS1-2 | RF | Elite | 7 | 0.400 | 0.286 | 0.333 | 0.593 | 0.501 |
| GK RS1-2 | RF | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.800 | 0.267 |
| GK RS1-2 | XGB | Regular | 18 | 0.909 | 0.556 | 0.690 | 0.809 | 0.891 |
| GK RS1-2 | XGB | Elite | 7 | 0.333 | 0.571 | 0.421 | 0.679 | 0.537 |
| GK RS1-2 | XGB | Superstar | 2 | 0.250 | 0.500 | 0.333 | 0.700 | 0.177 |
| GK RS1-2 | MLP | Regular | 18 | 0.778 | 0.778 | 0.778 | 0.654 | 0.781 |
| GK RS1-2 | MLP | Elite | 7 | 0.429 | 0.429 | 0.429 | 0.564 | 0.341 |
| GK RS1-2 | MLP | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.640 | 0.150 |
| GK RS1-3 | LogReg | Regular | 18 | 0.882 | 0.833 | 0.857 | 0.858 | 0.923 |
| GK RS1-3 | LogReg | Elite | 7 | 0.333 | 0.286 | 0.308 | 0.500 | 0.326 |
| GK RS1-3 | LogReg | Superstar | 2 | 0.250 | 0.500 | 0.333 | 0.600 | 0.178 |
| GK RS1-3 | RF | Regular | 18 | 0.750 | 0.833 | 0.789 | 0.796 | 0.873 |
| GK RS1-3 | RF | Elite | 7 | 0.167 | 0.143 | 0.154 | 0.629 | 0.388 |
| GK RS1-3 | RF | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.960 | 0.583 |
| GK RS1-3 | XGB | Regular | 18 | 0.875 | 0.778 | 0.824 | 0.790 | 0.860 |
| GK RS1-3 | XGB | Elite | 7 | 0.375 | 0.429 | 0.400 | 0.643 | 0.458 |
| GK RS1-3 | XGB | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.940 | 0.500 |
| GK RS1-3 | MLP | Regular | 18 | 0.833 | 0.833 | 0.833 | 0.784 | 0.834 |
| GK RS1-3 | MLP | Elite | 7 | 0.500 | 0.429 | 0.462 | 0.600 | 0.369 |
| GK RS1-3 | MLP | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.820 | 0.350 |
| GK RS1-5 | LogReg | Regular | 18 | 0.938 | 0.833 | 0.882 | 0.963 | 0.980 |
| GK RS1-5 | LogReg | Elite | 7 | 0.500 | 0.571 | 0.533 | 0.686 | 0.476 |
| GK RS1-5 | LogReg | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.800 | 0.267 |
| GK RS1-5 | RF | Regular | 18 | 1.000 | 0.944 | 0.971 | 0.981 | 0.992 |
| GK RS1-5 | RF | Elite | 7 | 0.833 | 0.714 | 0.769 | 0.836 | 0.695 |
| GK RS1-5 | RF | Superstar | 2 | 0.500 | 1.000 | 0.667 | 0.960 | 0.583 |
| GK RS1-5 | XGB | Regular | 18 | 0.941 | 0.889 | 0.914 | 0.951 | 0.980 |
| GK RS1-5 | XGB | Elite | 7 | 0.429 | 0.429 | 0.429 | 0.807 | 0.630 |
| GK RS1-5 | XGB | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.840 | 0.267 |
| GK RS1-5 | MLP | Regular | 18 | 1.000 | 0.722 | 0.839 | 0.944 | 0.975 |
| GK RS1-5 | MLP | Elite | 7 | 0.444 | 0.571 | 0.500 | 0.707 | 0.475 |
| GK RS1-5 | MLP | Superstar | 2 | 0.200 | 0.500 | 0.286 | 0.700 | 0.177 |
| DEF RS1 | LogReg | Regular | 132 | 0.919 | 0.689 | 0.788 | 0.774 | 0.940 |
| DEF RS1 | LogReg | Elite | 23 | 0.216 | 0.348 | 0.267 | 0.646 | 0.265 |
| DEF RS1 | LogReg | Superstar | 5 | 0.083 | 0.400 | 0.138 | 0.850 | 0.124 |
| DEF RS1 | RF | Regular | 132 | 0.863 | 0.856 | 0.859 | 0.757 | 0.936 |
| DEF RS1 | RF | Elite | 23 | 0.241 | 0.304 | 0.269 | 0.685 | 0.229 |
| DEF RS1 | RF | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.821 | 0.125 |
| DEF RS1 | XGB | Regular | 132 | 0.879 | 0.879 | 0.879 | 0.781 | 0.942 |
| DEF RS1 | XGB | Elite | 23 | 0.250 | 0.217 | 0.233 | 0.742 | 0.289 |
| DEF RS1 | XGB | Superstar | 5 | 0.125 | 0.200 | 0.154 | 0.748 | 0.102 |
| DEF RS1 | MLP | Regular | 132 | 0.871 | 0.871 | 0.871 | 0.709 | 0.899 |
| DEF RS1 | MLP | Elite | 23 | 0.412 | 0.304 | 0.350 | 0.709 | 0.305 |
| DEF RS1 | MLP | Superstar | 5 | 0.091 | 0.200 | 0.125 | 0.832 | 0.127 |
| DEF RS1-2 | LogReg | Regular | 135 | 0.909 | 0.667 | 0.769 | 0.757 | 0.937 |
| DEF RS1-2 | LogReg | Elite | 23 | 0.182 | 0.348 | 0.239 | 0.635 | 0.290 |
| DEF RS1-2 | LogReg | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.680 | 0.045 |
| DEF RS1-2 | RF | Regular | 135 | 0.898 | 0.785 | 0.838 | 0.744 | 0.928 |
| DEF RS1-2 | RF | Elite | 23 | 0.256 | 0.478 | 0.333 | 0.684 | 0.252 |
| DEF RS1-2 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.793 | 0.074 |
| DEF RS1-2 | XGB | Regular | 135 | 0.867 | 0.919 | 0.892 | 0.672 | 0.886 |
| DEF RS1-2 | XGB | Elite | 23 | 0.250 | 0.174 | 0.205 | 0.604 | 0.240 |
| DEF RS1-2 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.834 | 0.089 |
| DEF RS1-2 | MLP | Regular | 135 | 0.907 | 0.867 | 0.886 | 0.767 | 0.937 |
| DEF RS1-2 | MLP | Elite | 23 | 0.360 | 0.391 | 0.375 | 0.748 | 0.400 |
| DEF RS1-2 | MLP | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.685 | 0.048 |
| DEF RS1-3 | LogReg | Regular | 136 | 0.925 | 0.721 | 0.810 | 0.781 | 0.950 |
| DEF RS1-3 | LogReg | Elite | 21 | 0.265 | 0.429 | 0.327 | 0.686 | 0.296 |
| DEF RS1-3 | LogReg | Superstar | 4 | 0.143 | 0.750 | 0.240 | 0.884 | 0.149 |
| DEF RS1-3 | RF | Regular | 136 | 0.892 | 0.912 | 0.902 | 0.800 | 0.953 |
| DEF RS1-3 | RF | Elite | 21 | 0.273 | 0.286 | 0.279 | 0.761 | 0.360 |
| DEF RS1-3 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.904 | 0.169 |
| DEF RS1-3 | XGB | Regular | 136 | 0.893 | 0.919 | 0.906 | 0.780 | 0.941 |
| DEF RS1-3 | XGB | Elite | 21 | 0.278 | 0.238 | 0.256 | 0.718 | 0.296 |
| DEF RS1-3 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.909 | 0.165 |
| DEF RS1-3 | MLP | Regular | 136 | 0.896 | 0.882 | 0.889 | 0.791 | 0.947 |
| DEF RS1-3 | MLP | Elite | 21 | 0.368 | 0.333 | 0.350 | 0.737 | 0.342 |
| DEF RS1-3 | MLP | Superstar | 4 | 0.125 | 0.250 | 0.167 | 0.919 | 0.250 |
| DEF RS1-5 | LogReg | Regular | 138 | 0.936 | 0.746 | 0.831 | 0.825 | 0.957 |
| DEF RS1-5 | LogReg | Elite | 21 | 0.184 | 0.333 | 0.237 | 0.664 | 0.206 |
| DEF RS1-5 | LogReg | Superstar | 4 | 0.133 | 0.500 | 0.211 | 0.931 | 0.195 |
| DEF RS1-5 | RF | Regular | 138 | 0.917 | 0.957 | 0.936 | 0.823 | 0.951 |
| DEF RS1-5 | RF | Elite | 21 | 0.526 | 0.476 | 0.500 | 0.782 | 0.360 |
| DEF RS1-5 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.967 | 0.325 |
| DEF RS1-5 | XGB | Regular | 138 | 0.915 | 0.935 | 0.925 | 0.819 | 0.948 |
| DEF RS1-5 | XGB | Elite | 21 | 0.368 | 0.333 | 0.350 | 0.764 | 0.365 |
| DEF RS1-5 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.940 | 0.216 |
| DEF RS1-5 | MLP | Regular | 138 | 0.910 | 0.877 | 0.893 | 0.798 | 0.955 |
| DEF RS1-5 | MLP | Elite | 21 | 0.238 | 0.238 | 0.238 | 0.726 | 0.239 |
| DEF RS1-5 | MLP | Superstar | 4 | 0.111 | 0.250 | 0.154 | 0.903 | 0.149 |
| MID RS1 | LogReg | Regular | 108 | 0.919 | 0.731 | 0.814 | 0.773 | 0.917 |
| MID RS1 | LogReg | Elite | 23 | 0.261 | 0.261 | 0.261 | 0.555 | 0.207 |
| MID RS1 | LogReg | Superstar | 5 | 0.037 | 0.200 | 0.063 | 0.727 | 0.079 |
| MID RS1 | RF | Regular | 108 | 0.793 | 0.889 | 0.838 | 0.713 | 0.912 |
| MID RS1 | RF | Elite | 23 | 0.133 | 0.087 | 0.105 | 0.652 | 0.238 |
| MID RS1 | RF | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.667 | 0.069 |
| MID RS1 | XGB | Regular | 108 | 0.815 | 0.898 | 0.855 | 0.689 | 0.889 |
| MID RS1 | XGB | Elite | 23 | 0.231 | 0.130 | 0.167 | 0.629 | 0.277 |
| MID RS1 | XGB | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.763 | 0.122 |
| MID RS1 | MLP | Regular | 108 | 0.848 | 0.880 | 0.864 | 0.751 | 0.920 |
| MID RS1 | MLP | Elite | 23 | 0.333 | 0.304 | 0.318 | 0.661 | 0.300 |
| MID RS1 | MLP | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.751 | 0.100 |
| MID RS1-2 | LogReg | Regular | 102 | 0.871 | 0.725 | 0.791 | 0.786 | 0.924 |
| MID RS1-2 | LogReg | Elite | 25 | 0.179 | 0.200 | 0.189 | 0.588 | 0.243 |
| MID RS1-2 | LogReg | Superstar | 5 | 0.158 | 0.600 | 0.250 | 0.855 | 0.187 |
| MID RS1-2 | RF | Regular | 102 | 0.860 | 0.725 | 0.787 | 0.768 | 0.922 |
| MID RS1-2 | RF | Elite | 25 | 0.226 | 0.280 | 0.250 | 0.621 | 0.252 |
| MID RS1-2 | RF | Superstar | 5 | 0.133 | 0.400 | 0.200 | 0.813 | 0.328 |
| MID RS1-2 | XGB | Regular | 102 | 0.847 | 0.922 | 0.883 | 0.788 | 0.924 |
| MID RS1-2 | XGB | Elite | 25 | 0.471 | 0.320 | 0.381 | 0.735 | 0.417 |
| MID RS1-2 | XGB | Superstar | 5 | 0.250 | 0.200 | 0.222 | 0.880 | 0.346 |
| MID RS1-2 | MLP | Regular | 102 | 0.821 | 0.902 | 0.860 | 0.735 | 0.898 |
| MID RS1-2 | MLP | Elite | 25 | 0.333 | 0.200 | 0.250 | 0.668 | 0.361 |
| MID RS1-2 | MLP | Superstar | 5 | 0.200 | 0.200 | 0.200 | 0.883 | 0.199 |
| MID RS1-3 | LogReg | Regular | 99 | 0.910 | 0.717 | 0.802 | 0.816 | 0.934 |
| MID RS1-3 | LogReg | Elite | 27 | 0.483 | 0.519 | 0.500 | 0.718 | 0.427 |
| MID RS1-3 | LogReg | Superstar | 4 | 0.043 | 0.250 | 0.074 | 0.768 | 0.137 |
| MID RS1-3 | RF | Regular | 99 | 0.817 | 0.899 | 0.856 | 0.802 | 0.916 |
| MID RS1-3 | RF | Elite | 27 | 0.381 | 0.296 | 0.333 | 0.725 | 0.333 |
| MID RS1-3 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.794 | 0.097 |
| MID RS1-3 | XGB | Regular | 99 | 0.870 | 0.879 | 0.874 | 0.785 | 0.903 |
| MID RS1-3 | XGB | Elite | 27 | 0.464 | 0.481 | 0.473 | 0.731 | 0.401 |
| MID RS1-3 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.905 | 0.163 |
| MID RS1-3 | MLP | Regular | 99 | 0.853 | 0.939 | 0.894 | 0.829 | 0.935 |
| MID RS1-3 | MLP | Elite | 27 | 0.500 | 0.296 | 0.372 | 0.760 | 0.459 |
| MID RS1-3 | MLP | Superstar | 4 | 0.200 | 0.250 | 0.222 | 0.871 | 0.230 |
| MID RS1-5 | LogReg | Regular | 99 | 0.954 | 0.838 | 0.892 | 0.921 | 0.975 |
| MID RS1-5 | LogReg | Elite | 27 | 0.607 | 0.630 | 0.618 | 0.822 | 0.589 |
| MID RS1-5 | LogReg | Superstar | 4 | 0.200 | 0.750 | 0.316 | 0.917 | 0.189 |
| MID RS1-5 | RF | Regular | 99 | 0.908 | 0.899 | 0.904 | 0.918 | 0.972 |
| MID RS1-5 | RF | Elite | 27 | 0.563 | 0.667 | 0.610 | 0.881 | 0.661 |
| MID RS1-5 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.905 | 0.167 |
| MID RS1-5 | XGB | Regular | 99 | 0.903 | 0.939 | 0.921 | 0.901 | 0.954 |
| MID RS1-5 | XGB | Elite | 27 | 0.654 | 0.630 | 0.642 | 0.866 | 0.608 |
| MID RS1-5 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.879 | 0.164 |
| MID RS1-5 | MLP | Regular | 99 | 0.880 | 0.889 | 0.884 | 0.865 | 0.943 |
| MID RS1-5 | MLP | Elite | 27 | 0.545 | 0.444 | 0.490 | 0.839 | 0.496 |
| MID RS1-5 | MLP | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.800 | 0.086 |
| FWD RS1 | LogReg | Regular | 74 | 0.839 | 0.703 | 0.765 | 0.757 | 0.905 |
| FWD RS1 | LogReg | Elite | 21 | 0.304 | 0.333 | 0.318 | 0.650 | 0.385 |
| FWD RS1 | LogReg | Superstar | 3 | 0.231 | 1.000 | 0.375 | 0.972 | 0.592 |
| FWD RS1 | RF | Regular | 74 | 0.838 | 0.905 | 0.870 | 0.686 | 0.848 |
| FWD RS1 | RF | Elite | 21 | 0.500 | 0.333 | 0.400 | 0.565 | 0.303 |
| FWD RS1 | RF | Superstar | 3 | 0.500 | 0.667 | 0.571 | 0.975 | 0.514 |
| FWD RS1 | XGB | Regular | 74 | 0.842 | 0.865 | 0.853 | 0.685 | 0.848 |
| FWD RS1 | XGB | Elite | 21 | 0.412 | 0.333 | 0.368 | 0.563 | 0.310 |
| FWD RS1 | XGB | Superstar | 3 | 0.400 | 0.667 | 0.500 | 0.951 | 0.308 |
| FWD RS1 | MLP | Regular | 74 | 0.808 | 0.851 | 0.829 | 0.681 | 0.879 |
| FWD RS1 | MLP | Elite | 21 | 0.357 | 0.238 | 0.286 | 0.614 | 0.298 |
| FWD RS1 | MLP | Superstar | 3 | 0.333 | 0.667 | 0.444 | 0.965 | 0.567 |
| FWD RS1-2 | LogReg | Regular | 77 | 0.879 | 0.753 | 0.811 | 0.794 | 0.911 |
| FWD RS1-2 | LogReg | Elite | 19 | 0.360 | 0.474 | 0.409 | 0.647 | 0.458 |
| FWD RS1-2 | LogReg | Superstar | 4 | 0.333 | 0.750 | 0.462 | 0.841 | 0.458 |
| FWD RS1-2 | RF | Regular | 77 | 0.859 | 0.870 | 0.865 | 0.792 | 0.922 |
| FWD RS1-2 | RF | Elite | 19 | 0.381 | 0.421 | 0.400 | 0.701 | 0.366 |
| FWD RS1-2 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.904 | 0.387 |
| FWD RS1-2 | XGB | Regular | 77 | 0.881 | 0.766 | 0.819 | 0.780 | 0.912 |
| FWD RS1-2 | XGB | Elite | 19 | 0.333 | 0.526 | 0.408 | 0.673 | 0.374 |
| FWD RS1-2 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.779 | 0.229 |
| FWD RS1-2 | MLP | Regular | 77 | 0.831 | 0.766 | 0.797 | 0.719 | 0.889 |
| FWD RS1-2 | MLP | Elite | 19 | 0.261 | 0.316 | 0.286 | 0.640 | 0.315 |
| FWD RS1-2 | MLP | Superstar | 4 | 0.167 | 0.250 | 0.200 | 0.859 | 0.171 |
| FWD RS1-3 | LogReg | Regular | 79 | 0.870 | 0.848 | 0.859 | 0.858 | 0.952 |
| FWD RS1-3 | LogReg | Elite | 19 | 0.353 | 0.316 | 0.333 | 0.670 | 0.450 |
| FWD RS1-3 | LogReg | Superstar | 5 | 0.444 | 0.800 | 0.571 | 0.900 | 0.556 |
| FWD RS1-3 | RF | Regular | 79 | 0.880 | 0.924 | 0.901 | 0.864 | 0.946 |
| FWD RS1-3 | RF | Elite | 19 | 0.500 | 0.421 | 0.457 | 0.777 | 0.434 |
| FWD RS1-3 | RF | Superstar | 5 | 0.750 | 0.600 | 0.667 | 0.947 | 0.504 |
| FWD RS1-3 | XGB | Regular | 79 | 0.875 | 0.886 | 0.881 | 0.833 | 0.944 |
| FWD RS1-3 | XGB | Elite | 19 | 0.474 | 0.474 | 0.474 | 0.778 | 0.436 |
| FWD RS1-3 | XGB | Superstar | 5 | 0.750 | 0.600 | 0.667 | 0.924 | 0.586 |
| FWD RS1-3 | MLP | Regular | 79 | 0.888 | 0.899 | 0.893 | 0.843 | 0.944 |
| FWD RS1-3 | MLP | Elite | 19 | 0.409 | 0.474 | 0.439 | 0.742 | 0.413 |
| FWD RS1-3 | MLP | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.794 | 0.132 |
| FWD RS1-5 | LogReg | Regular | 77 | 0.887 | 0.818 | 0.851 | 0.830 | 0.944 |
| FWD RS1-5 | LogReg | Elite | 19 | 0.455 | 0.526 | 0.488 | 0.738 | 0.387 |
| FWD RS1-5 | LogReg | Superstar | 5 | 0.500 | 0.800 | 0.615 | 0.854 | 0.382 |
| FWD RS1-5 | RF | Regular | 77 | 0.944 | 0.870 | 0.905 | 0.894 | 0.961 |
| FWD RS1-5 | RF | Elite | 19 | 0.583 | 0.737 | 0.651 | 0.850 | 0.625 |
| FWD RS1-5 | RF | Superstar | 5 | 0.667 | 0.800 | 0.727 | 0.977 | 0.863 |
| FWD RS1-5 | XGB | Regular | 77 | 0.892 | 0.857 | 0.874 | 0.878 | 0.959 |
| FWD RS1-5 | XGB | Elite | 19 | 0.435 | 0.526 | 0.476 | 0.829 | 0.627 |
| FWD RS1-5 | XGB | Superstar | 5 | 0.750 | 0.600 | 0.667 | 0.996 | 0.927 |
| FWD RS1-5 | MLP | Regular | 77 | 0.851 | 0.818 | 0.834 | 0.805 | 0.925 |
| FWD RS1-5 | MLP | Elite | 19 | 0.364 | 0.421 | 0.390 | 0.745 | 0.338 |
| FWD RS1-5 | MLP | Superstar | 5 | 0.800 | 0.800 | 0.800 | 0.904 | 0.565 |

*Source: `04_raw_E11_E18/e18_freeze/results/tables/TABLE_D_test_performance.csv`.*

### D.5 Per-class held-out performance, NORMALIZED representation

| Dataset | Algorithm | Class | n | Precision | Recall | F1 | ROC AUC | AP |
|---|---|---|---:|---:|---:|---:|---:|---:|
| GK RS1 | LogReg | Regular | 18 | 0.769 | 0.556 | 0.645 | 0.660 | 0.838 |
| GK RS1 | LogReg | Elite | 7 | 0.167 | 0.286 | 0.211 | 0.479 | 0.259 |
| GK RS1 | LogReg | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.720 | 0.174 |
| GK RS1 | RF | Regular | 18 | 0.727 | 0.889 | 0.800 | 0.710 | 0.826 |
| GK RS1 | RF | Elite | 7 | 0.500 | 0.286 | 0.364 | 0.586 | 0.345 |
| GK RS1 | RF | Superstar | 2 | 1.000 | 0.500 | 0.667 | 0.960 | 0.750 |
| GK RS1 | XGB | Regular | 18 | 0.714 | 0.833 | 0.769 | 0.722 | 0.851 |
| GK RS1 | XGB | Elite | 7 | 0.200 | 0.143 | 0.167 | 0.536 | 0.313 |
| GK RS1 | XGB | Superstar | 2 | 1.000 | 0.500 | 0.667 | 0.900 | 0.643 |
| GK RS1 | MLP | Regular | 18 | 0.722 | 0.722 | 0.722 | 0.599 | 0.775 |
| GK RS1 | MLP | Elite | 7 | 0.167 | 0.143 | 0.154 | 0.536 | 0.287 |
| GK RS1 | MLP | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.780 | 0.577 |
| GK RS1-2 | LogReg | Regular | 18 | 0.765 | 0.722 | 0.743 | 0.679 | 0.843 |
| GK RS1-2 | LogReg | Elite | 7 | 0.333 | 0.429 | 0.375 | 0.500 | 0.276 |
| GK RS1-2 | LogReg | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.480 | 0.106 |
| GK RS1-2 | RF | Regular | 18 | 0.739 | 0.944 | 0.829 | 0.741 | 0.831 |
| GK RS1-2 | RF | Elite | 7 | 0.333 | 0.143 | 0.200 | 0.586 | 0.412 |
| GK RS1-2 | RF | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.800 | 0.341 |
| GK RS1-2 | XGB | Regular | 18 | 0.813 | 0.722 | 0.765 | 0.790 | 0.897 |
| GK RS1-2 | XGB | Elite | 7 | 0.375 | 0.429 | 0.400 | 0.664 | 0.481 |
| GK RS1-2 | XGB | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.680 | 0.229 |
| GK RS1-2 | MLP | Regular | 18 | 0.750 | 0.667 | 0.706 | 0.636 | 0.810 |
| GK RS1-2 | MLP | Elite | 7 | 0.200 | 0.286 | 0.235 | 0.529 | 0.288 |
| GK RS1-2 | MLP | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.560 | 0.117 |
| GK RS1-3 | LogReg | Regular | 18 | 0.789 | 0.833 | 0.811 | 0.852 | 0.926 |
| GK RS1-3 | LogReg | Elite | 7 | 0.333 | 0.286 | 0.308 | 0.557 | 0.334 |
| GK RS1-3 | LogReg | Superstar | 2 | 0.500 | 0.500 | 0.500 | 0.680 | 0.309 |
| GK RS1-3 | RF | Regular | 18 | 0.800 | 0.889 | 0.842 | 0.840 | 0.864 |
| GK RS1-3 | RF | Elite | 7 | 0.429 | 0.429 | 0.429 | 0.671 | 0.412 |
| GK RS1-3 | RF | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.940 | 0.500 |
| GK RS1-3 | XGB | Regular | 18 | 0.789 | 0.833 | 0.811 | 0.802 | 0.822 |
| GK RS1-3 | XGB | Elite | 7 | 0.500 | 0.429 | 0.462 | 0.679 | 0.602 |
| GK RS1-3 | XGB | Superstar | 2 | 0.500 | 0.500 | 0.500 | 0.940 | 0.500 |
| GK RS1-3 | MLP | Regular | 18 | 0.833 | 0.833 | 0.833 | 0.799 | 0.830 |
| GK RS1-3 | MLP | Elite | 7 | 0.429 | 0.429 | 0.429 | 0.607 | 0.405 |
| GK RS1-3 | MLP | Superstar | 2 | 0.500 | 0.500 | 0.500 | 0.840 | 0.361 |
| GK RS1-5 | LogReg | Regular | 18 | 0.938 | 0.833 | 0.882 | 0.938 | 0.966 |
| GK RS1-5 | LogReg | Elite | 7 | 0.429 | 0.429 | 0.429 | 0.693 | 0.465 |
| GK RS1-5 | LogReg | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.640 | 0.163 |
| GK RS1-5 | RF | Regular | 18 | 1.000 | 0.944 | 0.971 | 0.988 | 0.994 |
| GK RS1-5 | RF | Elite | 7 | 0.714 | 0.714 | 0.714 | 0.886 | 0.716 |
| GK RS1-5 | RF | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.960 | 0.750 |
| GK RS1-5 | XGB | Regular | 18 | 0.889 | 0.889 | 0.889 | 0.926 | 0.972 |
| GK RS1-5 | XGB | Elite | 7 | 0.400 | 0.286 | 0.333 | 0.821 | 0.599 |
| GK RS1-5 | XGB | Superstar | 2 | 0.250 | 0.500 | 0.333 | 0.880 | 0.333 |
| GK RS1-5 | MLP | Regular | 18 | 0.933 | 0.778 | 0.848 | 0.907 | 0.953 |
| GK RS1-5 | MLP | Elite | 7 | 0.375 | 0.429 | 0.400 | 0.700 | 0.446 |
| GK RS1-5 | MLP | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.640 | 0.150 |
| DEF RS1 | LogReg | Regular | 132 | 0.947 | 0.682 | 0.793 | 0.775 | 0.940 |
| DEF RS1 | LogReg | Elite | 23 | 0.286 | 0.435 | 0.345 | 0.662 | 0.224 |
| DEF RS1 | LogReg | Superstar | 5 | 0.100 | 0.600 | 0.171 | 0.844 | 0.135 |
| DEF RS1 | RF | Regular | 132 | 0.891 | 0.803 | 0.845 | 0.756 | 0.934 |
| DEF RS1 | RF | Elite | 23 | 0.310 | 0.391 | 0.346 | 0.709 | 0.271 |
| DEF RS1 | RF | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.641 | 0.060 |
| DEF RS1 | XGB | Regular | 132 | 0.875 | 0.902 | 0.888 | 0.748 | 0.935 |
| DEF RS1 | XGB | Elite | 23 | 0.368 | 0.304 | 0.333 | 0.706 | 0.331 |
| DEF RS1 | XGB | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.790 | 0.086 |
| DEF RS1 | MLP | Regular | 132 | 0.863 | 0.856 | 0.859 | 0.732 | 0.915 |
| DEF RS1 | MLP | Elite | 23 | 0.273 | 0.261 | 0.267 | 0.715 | 0.293 |
| DEF RS1 | MLP | Superstar | 5 | 0.143 | 0.200 | 0.167 | 0.815 | 0.102 |
| DEF RS1-2 | LogReg | Regular | 135 | 0.928 | 0.667 | 0.776 | 0.761 | 0.941 |
| DEF RS1-2 | LogReg | Elite | 23 | 0.229 | 0.478 | 0.310 | 0.655 | 0.313 |
| DEF RS1-2 | LogReg | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.696 | 0.047 |
| DEF RS1-2 | RF | Regular | 135 | 0.906 | 0.785 | 0.841 | 0.743 | 0.928 |
| DEF RS1-2 | RF | Elite | 23 | 0.267 | 0.522 | 0.353 | 0.685 | 0.248 |
| DEF RS1-2 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.867 | 0.108 |
| DEF RS1-2 | XGB | Regular | 135 | 0.879 | 0.911 | 0.895 | 0.715 | 0.900 |
| DEF RS1-2 | XGB | Elite | 23 | 0.350 | 0.304 | 0.326 | 0.656 | 0.279 |
| DEF RS1-2 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.820 | 0.102 |
| DEF RS1-2 | MLP | Regular | 135 | 0.892 | 0.919 | 0.905 | 0.789 | 0.935 |
| DEF RS1-2 | MLP | Elite | 23 | 0.316 | 0.261 | 0.286 | 0.710 | 0.315 |
| DEF RS1-2 | MLP | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.783 | 0.064 |
| DEF RS1-3 | LogReg | Regular | 136 | 0.942 | 0.713 | 0.812 | 0.786 | 0.951 |
| DEF RS1-3 | LogReg | Elite | 21 | 0.316 | 0.571 | 0.407 | 0.686 | 0.330 |
| DEF RS1-3 | LogReg | Superstar | 4 | 0.150 | 0.750 | 0.250 | 0.900 | 0.184 |
| DEF RS1-3 | RF | Regular | 136 | 0.897 | 0.897 | 0.897 | 0.791 | 0.946 |
| DEF RS1-3 | RF | Elite | 21 | 0.318 | 0.333 | 0.326 | 0.760 | 0.348 |
| DEF RS1-3 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.916 | 0.171 |
| DEF RS1-3 | XGB | Regular | 136 | 0.931 | 0.890 | 0.910 | 0.817 | 0.953 |
| DEF RS1-3 | XGB | Elite | 21 | 0.400 | 0.381 | 0.390 | 0.784 | 0.398 |
| DEF RS1-3 | XGB | Superstar | 4 | 0.182 | 0.500 | 0.267 | 0.944 | 0.233 |
| DEF RS1-3 | MLP | Regular | 136 | 0.915 | 0.875 | 0.895 | 0.810 | 0.949 |
| DEF RS1-3 | MLP | Elite | 21 | 0.364 | 0.381 | 0.372 | 0.746 | 0.317 |
| DEF RS1-3 | MLP | Superstar | 4 | 0.222 | 0.500 | 0.308 | 0.901 | 0.403 |
| DEF RS1-5 | LogReg | Regular | 138 | 0.928 | 0.746 | 0.827 | 0.830 | 0.961 |
| DEF RS1-5 | LogReg | Elite | 21 | 0.205 | 0.381 | 0.267 | 0.692 | 0.227 |
| DEF RS1-5 | LogReg | Superstar | 4 | 0.231 | 0.750 | 0.353 | 0.945 | 0.283 |
| DEF RS1-5 | RF | Regular | 138 | 0.923 | 0.870 | 0.896 | 0.839 | 0.965 |
| DEF RS1-5 | RF | Elite | 21 | 0.313 | 0.476 | 0.377 | 0.797 | 0.353 |
| DEF RS1-5 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.965 | 0.361 |
| DEF RS1-5 | XGB | Regular | 138 | 0.903 | 0.942 | 0.922 | 0.813 | 0.944 |
| DEF RS1-5 | XGB | Elite | 21 | 0.375 | 0.286 | 0.324 | 0.760 | 0.308 |
| DEF RS1-5 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.967 | 0.308 |
| DEF RS1-5 | MLP | Regular | 138 | 0.905 | 0.899 | 0.902 | 0.768 | 0.938 |
| DEF RS1-5 | MLP | Elite | 21 | 0.316 | 0.286 | 0.300 | 0.715 | 0.283 |
| DEF RS1-5 | MLP | Superstar | 4 | 0.143 | 0.250 | 0.182 | 0.869 | 0.191 |
| MID RS1 | LogReg | Regular | 108 | 0.907 | 0.722 | 0.804 | 0.762 | 0.918 |
| MID RS1 | LogReg | Elite | 23 | 0.304 | 0.304 | 0.304 | 0.573 | 0.234 |
| MID RS1 | LogReg | Superstar | 5 | 0.037 | 0.200 | 0.063 | 0.649 | 0.066 |
| MID RS1 | RF | Regular | 108 | 0.814 | 0.889 | 0.850 | 0.705 | 0.904 |
| MID RS1 | RF | Elite | 23 | 0.278 | 0.217 | 0.244 | 0.646 | 0.257 |
| MID RS1 | RF | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.591 | 0.057 |
| MID RS1 | XGB | Regular | 108 | 0.825 | 0.870 | 0.847 | 0.701 | 0.898 |
| MID RS1 | XGB | Elite | 23 | 0.200 | 0.130 | 0.158 | 0.633 | 0.244 |
| MID RS1 | XGB | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.757 | 0.107 |
| MID RS1 | MLP | Regular | 108 | 0.843 | 0.898 | 0.870 | 0.756 | 0.913 |
| MID RS1 | MLP | Elite | 23 | 0.316 | 0.261 | 0.286 | 0.679 | 0.309 |
| MID RS1 | MLP | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.747 | 0.135 |
| MID RS1-2 | LogReg | Regular | 102 | 0.882 | 0.735 | 0.802 | 0.789 | 0.927 |
| MID RS1-2 | LogReg | Elite | 25 | 0.192 | 0.200 | 0.196 | 0.597 | 0.247 |
| MID RS1-2 | LogReg | Superstar | 5 | 0.143 | 0.600 | 0.231 | 0.828 | 0.153 |
| MID RS1-2 | RF | Regular | 102 | 0.814 | 0.902 | 0.856 | 0.776 | 0.916 |
| MID RS1-2 | RF | Elite | 25 | 0.267 | 0.160 | 0.200 | 0.698 | 0.320 |
| MID RS1-2 | RF | Superstar | 5 | 0.250 | 0.200 | 0.222 | 0.795 | 0.234 |
| MID RS1-2 | XGB | Regular | 102 | 0.864 | 0.745 | 0.800 | 0.774 | 0.919 |
| MID RS1-2 | XGB | Elite | 25 | 0.286 | 0.320 | 0.302 | 0.643 | 0.328 |
| MID RS1-2 | XGB | Superstar | 5 | 0.125 | 0.400 | 0.190 | 0.800 | 0.366 |
| MID RS1-2 | MLP | Regular | 102 | 0.844 | 0.794 | 0.818 | 0.745 | 0.906 |
| MID RS1-2 | MLP | Elite | 25 | 0.250 | 0.280 | 0.264 | 0.635 | 0.323 |
| MID RS1-2 | MLP | Superstar | 5 | 0.250 | 0.400 | 0.308 | 0.863 | 0.239 |
| MID RS1-3 | LogReg | Regular | 99 | 0.864 | 0.707 | 0.778 | 0.796 | 0.922 |
| MID RS1-3 | LogReg | Elite | 27 | 0.333 | 0.333 | 0.333 | 0.676 | 0.371 |
| MID RS1-3 | LogReg | Superstar | 4 | 0.045 | 0.250 | 0.077 | 0.720 | 0.170 |
| MID RS1-3 | RF | Regular | 99 | 0.833 | 0.859 | 0.846 | 0.802 | 0.912 |
| MID RS1-3 | RF | Elite | 27 | 0.393 | 0.407 | 0.400 | 0.744 | 0.363 |
| MID RS1-3 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.839 | 0.106 |
| MID RS1-3 | XGB | Regular | 99 | 0.846 | 0.889 | 0.867 | 0.792 | 0.901 |
| MID RS1-3 | XGB | Elite | 27 | 0.409 | 0.333 | 0.367 | 0.733 | 0.391 |
| MID RS1-3 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.877 | 0.134 |
| MID RS1-3 | MLP | Regular | 99 | 0.844 | 0.818 | 0.831 | 0.797 | 0.922 |
| MID RS1-3 | MLP | Elite | 27 | 0.333 | 0.296 | 0.314 | 0.746 | 0.444 |
| MID RS1-3 | MLP | Superstar | 4 | 0.100 | 0.250 | 0.143 | 0.798 | 0.320 |
| MID RS1-5 | LogReg | Regular | 99 | 0.955 | 0.848 | 0.898 | 0.924 | 0.975 |
| MID RS1-5 | LogReg | Elite | 27 | 0.615 | 0.593 | 0.604 | 0.810 | 0.569 |
| MID RS1-5 | LogReg | Superstar | 4 | 0.188 | 0.750 | 0.300 | 0.911 | 0.183 |
| MID RS1-5 | RF | Regular | 99 | 0.886 | 0.939 | 0.912 | 0.909 | 0.962 |
| MID RS1-5 | RF | Elite | 27 | 0.625 | 0.556 | 0.588 | 0.886 | 0.706 |
| MID RS1-5 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.897 | 0.154 |
| MID RS1-5 | XGB | Regular | 99 | 0.876 | 0.929 | 0.902 | 0.893 | 0.955 |
| MID RS1-5 | XGB | Elite | 27 | 0.652 | 0.556 | 0.600 | 0.864 | 0.657 |
| MID RS1-5 | XGB | Superstar | 4 | 0.500 | 0.250 | 0.333 | 0.921 | 0.266 |
| MID RS1-5 | MLP | Regular | 99 | 0.883 | 0.919 | 0.901 | 0.895 | 0.958 |
| MID RS1-5 | MLP | Elite | 27 | 0.700 | 0.519 | 0.596 | 0.891 | 0.655 |
| MID RS1-5 | MLP | Superstar | 4 | 0.143 | 0.250 | 0.182 | 0.841 | 0.119 |
| FWD RS1 | LogReg | Regular | 74 | 0.847 | 0.676 | 0.752 | 0.764 | 0.908 |
| FWD RS1 | LogReg | Elite | 21 | 0.308 | 0.381 | 0.340 | 0.646 | 0.375 |
| FWD RS1 | LogReg | Superstar | 3 | 0.231 | 1.000 | 0.375 | 0.961 | 0.389 |
| FWD RS1 | RF | Regular | 74 | 0.824 | 0.824 | 0.824 | 0.680 | 0.842 |
| FWD RS1 | RF | Elite | 21 | 0.333 | 0.286 | 0.308 | 0.575 | 0.269 |
| FWD RS1 | RF | Superstar | 3 | 0.333 | 0.667 | 0.444 | 0.944 | 0.344 |
| FWD RS1 | XGB | Regular | 74 | 0.824 | 0.824 | 0.824 | 0.685 | 0.866 |
| FWD RS1 | XGB | Elite | 21 | 0.368 | 0.333 | 0.350 | 0.566 | 0.286 |
| FWD RS1 | XGB | Superstar | 3 | 0.400 | 0.667 | 0.500 | 0.870 | 0.306 |
| FWD RS1 | MLP | Regular | 74 | 0.800 | 0.811 | 0.805 | 0.678 | 0.878 |
| FWD RS1 | MLP | Elite | 21 | 0.333 | 0.286 | 0.308 | 0.627 | 0.341 |
| FWD RS1 | MLP | Superstar | 3 | 0.200 | 0.333 | 0.250 | 0.972 | 0.587 |
| FWD RS1-2 | LogReg | Regular | 77 | 0.882 | 0.779 | 0.828 | 0.788 | 0.910 |
| FWD RS1-2 | LogReg | Elite | 19 | 0.375 | 0.474 | 0.419 | 0.660 | 0.465 |
| FWD RS1-2 | LogReg | Superstar | 4 | 0.375 | 0.750 | 0.500 | 0.844 | 0.403 |
| FWD RS1-2 | RF | Regular | 77 | 0.865 | 0.831 | 0.848 | 0.777 | 0.924 |
| FWD RS1-2 | RF | Elite | 19 | 0.409 | 0.474 | 0.439 | 0.725 | 0.396 |
| FWD RS1-2 | RF | Superstar | 4 | 0.500 | 0.500 | 0.500 | 0.794 | 0.346 |
| FWD RS1-2 | XGB | Regular | 77 | 0.865 | 0.831 | 0.848 | 0.837 | 0.950 |
| FWD RS1-2 | XGB | Elite | 19 | 0.348 | 0.421 | 0.381 | 0.737 | 0.389 |
| FWD RS1-2 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.911 | 0.216 |
| FWD RS1-2 | MLP | Regular | 77 | 0.825 | 0.857 | 0.841 | 0.727 | 0.874 |
| FWD RS1-2 | MLP | Elite | 19 | 0.333 | 0.316 | 0.324 | 0.667 | 0.354 |
| FWD RS1-2 | MLP | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.724 | 0.122 |
| FWD RS1-3 | LogReg | Regular | 79 | 0.877 | 0.810 | 0.842 | 0.854 | 0.951 |
| FWD RS1-3 | LogReg | Elite | 19 | 0.318 | 0.368 | 0.341 | 0.690 | 0.448 |
| FWD RS1-3 | LogReg | Superstar | 5 | 0.375 | 0.600 | 0.462 | 0.884 | 0.453 |
| FWD RS1-3 | RF | Regular | 79 | 0.849 | 0.924 | 0.885 | 0.838 | 0.939 |
| FWD RS1-3 | RF | Elite | 19 | 0.462 | 0.316 | 0.375 | 0.758 | 0.362 |
| FWD RS1-3 | RF | Superstar | 5 | 0.500 | 0.400 | 0.444 | 0.945 | 0.507 |
| FWD RS1-3 | XGB | Regular | 79 | 0.878 | 0.911 | 0.894 | 0.826 | 0.932 |
| FWD RS1-3 | XGB | Elite | 19 | 0.500 | 0.474 | 0.486 | 0.769 | 0.433 |
| FWD RS1-3 | XGB | Superstar | 5 | 0.667 | 0.400 | 0.500 | 0.963 | 0.690 |
| FWD RS1-3 | MLP | Regular | 79 | 0.835 | 0.899 | 0.866 | 0.771 | 0.904 |
| FWD RS1-3 | MLP | Elite | 19 | 0.375 | 0.316 | 0.343 | 0.737 | 0.354 |
| FWD RS1-3 | MLP | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.702 | 0.174 |
| FWD RS1-5 | LogReg | Regular | 77 | 0.889 | 0.831 | 0.859 | 0.831 | 0.945 |
| FWD RS1-5 | LogReg | Elite | 19 | 0.435 | 0.526 | 0.476 | 0.737 | 0.345 |
| FWD RS1-5 | LogReg | Superstar | 5 | 0.500 | 0.600 | 0.545 | 0.890 | 0.365 |
| FWD RS1-5 | RF | Regular | 77 | 0.897 | 0.909 | 0.903 | 0.870 | 0.943 |
| FWD RS1-5 | RF | Elite | 19 | 0.524 | 0.579 | 0.550 | 0.813 | 0.576 |
| FWD RS1-5 | RF | Superstar | 5 | 1.000 | 0.400 | 0.571 | 0.960 | 0.779 |
| FWD RS1-5 | XGB | Regular | 77 | 0.905 | 0.870 | 0.887 | 0.865 | 0.950 |
| FWD RS1-5 | XGB | Elite | 19 | 0.500 | 0.579 | 0.537 | 0.820 | 0.594 |
| FWD RS1-5 | XGB | Superstar | 5 | 0.800 | 0.800 | 0.800 | 0.975 | 0.859 |
| FWD RS1-5 | MLP | Regular | 77 | 0.853 | 0.831 | 0.842 | 0.799 | 0.931 |
| FWD RS1-5 | MLP | Elite | 19 | 0.316 | 0.316 | 0.316 | 0.723 | 0.316 |
| FWD RS1-5 | MLP | Superstar | 5 | 0.429 | 0.600 | 0.500 | 0.898 | 0.456 |

*Source: the NORMALIZED arm's `TABLE_D_test_performance.csv`.*

The realized held-out Superstar count is two in every goalkeeper dataset and four or five
elsewhere. A single case therefore moves Superstar recall by 20 to 50 percentage points, and
neither a zero nor a perfect Superstar recall in these tables supports an inference about a
broader population. Superstar precision falls as low as 0.231 against a recall of 1.000 in
one cell, which is the direct signature of the two minority-class treatments: both raise
minority recall at the cost of minority precision.

### D.6 Aggregate per-class performance, NORMALIZED representation

| Window | Algorithm | Class | n | Pooled precision | Pooled recall | Pooled F1 | Stratified ROC AUC | Stratified AP | AP baseline | AP lift |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RS1 | LogReg | Regular | 332 | 0.901 | 0.687 | 0.779 | 0.766 | 0.920 | 0.791 | 1.1637 |
| RS1 | LogReg | Elite | 74 | 0.281 | 0.365 | 0.318 | 0.624 | 0.273 | 0.183 | 1.4967 |
| RS1 | LogReg | Superstar | 15 | 0.097 | 0.467 | 0.161 | 0.787 | 0.168 | 0.039 | 4.3438 |
| RS1 | RF | Regular | 332 | 0.838 | 0.840 | 0.839 | 0.722 | 0.898 | 0.791 | 1.1356 |
| RS1 | RF | Elite | 74 | 0.319 | 0.297 | 0.308 | 0.656 | 0.273 | 0.183 | 1.4964 |
| RS1 | RF | Superstar | 15 | 0.158 | 0.200 | 0.176 | 0.680 | 0.208 | 0.039 | 5.3758 |
| RS1 | XGB | Regular | 332 | 0.838 | 0.870 | 0.854 | 0.718 | 0.903 | 0.791 | 1.1419 |
| RS1 | XGB | Elite | 74 | 0.310 | 0.243 | 0.273 | 0.647 | 0.289 | 0.183 | 1.5854 |
| RS1 | XGB | Superstar | 15 | 0.167 | 0.200 | 0.182 | 0.794 | 0.211 | 0.039 | 5.4620 |
| RS1 | MLP | Regular | 332 | 0.835 | 0.852 | 0.844 | 0.727 | 0.899 | 0.791 | 1.1364 |
| RS1 | MLP | Elite | 74 | 0.292 | 0.257 | 0.273 | 0.680 | 0.311 | 0.183 | 1.7029 |
| RS1 | MLP | Superstar | 15 | 0.176 | 0.200 | 0.188 | 0.814 | 0.273 | 0.039 | 7.0685 |
| RS1-2 | LogReg | Regular | 332 | 0.891 | 0.717 | 0.795 | 0.775 | 0.924 | 0.791 | 1.1685 |
| RS1-2 | LogReg | Elite | 74 | 0.262 | 0.378 | 0.309 | 0.633 | 0.326 | 0.181 | 1.7980 |
| RS1-2 | LogReg | Superstar | 15 | 0.128 | 0.400 | 0.194 | 0.772 | 0.185 | 0.040 | 4.6563 |
| RS1-2 | RF | Regular | 332 | 0.853 | 0.840 | 0.847 | 0.762 | 0.918 | 0.791 | 1.1608 |
| RS1-2 | RF | Elite | 74 | 0.306 | 0.351 | 0.327 | 0.696 | 0.326 | 0.181 | 1.7952 |
| RS1-2 | RF | Superstar | 15 | 0.333 | 0.200 | 0.250 | 0.822 | 0.245 | 0.040 | 6.1520 |
| RS1-2 | XGB | Regular | 332 | 0.868 | 0.831 | 0.849 | 0.762 | 0.917 | 0.791 | 1.1599 |
| RS1-2 | XGB | Elite | 74 | 0.329 | 0.351 | 0.340 | 0.668 | 0.343 | 0.181 | 1.8903 |
| RS1-2 | XGB | Superstar | 15 | 0.125 | 0.200 | 0.154 | 0.829 | 0.237 | 0.040 | 5.9730 |
| RS1-2 | MLP | Regular | 332 | 0.855 | 0.852 | 0.854 | 0.758 | 0.905 | 0.791 | 1.1442 |
| RS1-2 | MLP | Elite | 74 | 0.280 | 0.284 | 0.282 | 0.671 | 0.325 | 0.181 | 1.7930 |
| RS1-2 | MLP | Superstar | 15 | 0.133 | 0.133 | 0.133 | 0.793 | 0.145 | 0.040 | 3.6472 |
| RS1-3 | LogReg | Regular | 332 | 0.891 | 0.741 | 0.809 | 0.806 | 0.941 | 0.792 | 1.1881 |
| RS1-3 | LogReg | Elite | 74 | 0.323 | 0.405 | 0.359 | 0.681 | 0.376 | 0.185 | 2.0345 |
| RS1-3 | LogReg | Superstar | 15 | 0.154 | 0.533 | 0.239 | 0.834 | 0.286 | 0.041 | 7.0068 |
| RS1-3 | RF | Regular | 332 | 0.860 | 0.892 | 0.876 | 0.806 | 0.929 | 0.792 | 1.1738 |
| RS1-3 | RF | Elite | 74 | 0.386 | 0.365 | 0.375 | 0.752 | 0.363 | 0.185 | 1.9677 |
| RS1-3 | RF | Superstar | 15 | 0.286 | 0.133 | 0.182 | 0.902 | 0.310 | 0.041 | 7.5719 |
| RS1-3 | XGB | Regular | 332 | 0.884 | 0.892 | 0.888 | 0.810 | 0.925 | 0.792 | 1.1688 |
| RS1-3 | XGB | Elite | 74 | 0.439 | 0.392 | 0.414 | 0.760 | 0.424 | 0.185 | 2.2953 |
| RS1-3 | XGB | Superstar | 15 | 0.250 | 0.333 | 0.286 | 0.929 | 0.394 | 0.041 | 9.6438 |
| RS1-3 | MLP | Regular | 332 | 0.869 | 0.861 | 0.865 | 0.797 | 0.924 | 0.792 | 1.1672 |
| RS1-3 | MLP | Elite | 74 | 0.362 | 0.338 | 0.350 | 0.741 | 0.381 | 0.185 | 2.0623 |
| RS1-3 | MLP | Superstar | 15 | 0.174 | 0.267 | 0.211 | 0.810 | 0.299 | 0.041 | 7.3071 |
| RS1-5 | LogReg | Regular | 332 | 0.927 | 0.801 | 0.859 | 0.866 | 0.962 | 0.792 | 1.2143 |
| RS1-5 | LogReg | Elite | 74 | 0.389 | 0.500 | 0.438 | 0.745 | 0.404 | 0.185 | 2.1839 |
| RS1-5 | LogReg | Superstar | 15 | 0.231 | 0.600 | 0.333 | 0.910 | 0.268 | 0.041 | 6.5074 |
| RS1-5 | RF | Regular | 332 | 0.909 | 0.904 | 0.906 | 0.874 | 0.960 | 0.792 | 1.2125 |
| RS1-5 | RF | Elite | 74 | 0.488 | 0.554 | 0.519 | 0.835 | 0.574 | 0.185 | 3.0974 |
| RS1-5 | RF | Superstar | 15 | 0.429 | 0.200 | 0.273 | 0.943 | 0.497 | 0.041 | 12.0800 |
| RS1-5 | XGB | Regular | 332 | 0.894 | 0.919 | 0.906 | 0.855 | 0.950 | 0.792 | 1.2001 |
| RS1-5 | XGB | Elite | 74 | 0.515 | 0.459 | 0.486 | 0.812 | 0.536 | 0.185 | 2.8961 |
| RS1-5 | XGB | Superstar | 15 | 0.429 | 0.400 | 0.414 | 0.953 | 0.484 | 0.041 | 11.7584 |
| RS1-5 | MLP | Regular | 332 | 0.888 | 0.883 | 0.885 | 0.823 | 0.944 | 0.792 | 1.1914 |
| RS1-5 | MLP | Elite | 74 | 0.439 | 0.392 | 0.414 | 0.782 | 0.443 | 0.185 | 2.3905 |
| RS1-5 | MLP | Superstar | 15 | 0.200 | 0.333 | 0.250 | 0.862 | 0.255 | 0.041 | 6.1903 |

*Source: the NORMALIZED arm's `TABLE_D2_overall_horizon_performance.csv` (64 rows). The AP*
*lift column is the ratio of stratified average precision to its prevalence baseline and is*
*descriptive only; it carries no interval and no test.*

---

## Appendix E — Explainability (SHAP) results

SHAP values were computed on the held-out set using the already-fitted final models, in the
final feature space of each model, with up to 100 preprocessed training rows as the
background population. The resolved mechanism was the permutation explainer in every one of
the 48 explained models per representation (three non-linear algorithms x four positional
groups x four observation windows). Logistic Regression is excluded by design, as the
reference study excludes its interpretable benchmark.

A feature's global importance within a model is the sum over the three classes of its mean
absolute SHAP value for that class. Because the number of selected features differs across
models, ranks are converted to a rank percentile,
`1 - (rank - 1) / (n_selected - 1)`, where 1.000 marks the most important feature in its
model. Only features actually selected into a model contribute; no feature is given an
artificial rank or a zero. All cross-representation comparisons are on this scale-free
percentile; absolute SHAP magnitudes are never compared between representations.

### E.1 The six feature families, pooled over all explained models

| Family | RAW mean percentile | RAW rank | NORMALIZED mean percentile | NORMALIZED rank | Δ | Member-observations, RAW / NORM |
|---|---:|---:|---:|---:|---:|---:|
| Market | 0.6241 | 1 | 0.6263 | 1 | +0.0021 | 177 / 177 |
| Physical | 0.5902 | 2 | 0.5962 | 2 | +0.0061 | 87 / 87 |
| Context | 0.5326 | 3 | 0.5363 | 3 | +0.0037 | 219 / 219 |
| Traditional | 0.4785 | 4 | 0.4816 | 4 | +0.0031 | 459 / 468 |
| Development | 0.4527 | 5 | 0.4623 | 5 | +0.0097 | 162 / 162 |
| Advanced | 0.4442 | 6 | 0.4351 | 6 | -0.0091 | 348 / 369 |

*Source: `E19_RAW_VS_NORMALIZED/tables/TABLE_J17b_family_standing_overall.csv`. No family*
*changes rank between the two representations.*

### E.2 The six feature families by positional group

| Position | Family | RAW mean | RAW rank | NORMALIZED mean | NORMALIZED rank | Rank changed |
|---|---|---:|---:|---:|---:|:-:|
| GK | Market | 0.6084 | 1 | 0.5997 | 1 |  |
| GK | Physical | 0.5323 | 2 | 0.5565 | 2 |  |
| GK | Development | 0.5319 | 3 | 0.5303 | 3 |  |
| GK | Context | 0.4785 | 4 | 0.5031 | 4 |  |
| GK | Advanced | 0.4551 | 5 | 0.4908 | 5 |  |
| GK | Traditional | 0.4467 | 6 | 0.3777 | 6 |  |
| DEF | Market | 0.5869 | 1 | 0.6002 | 1 |  |
| DEF | Advanced | 0.5444 | 2 | 0.5029 | 4 | yes |
| DEF | Context | 0.5371 | 3 | 0.5450 | 2 | yes |
| DEF | Physical | 0.5269 | 4 | 0.5410 | 3 | yes |
| DEF | Traditional | 0.4313 | 5 | 0.4540 | 5 |  |
| DEF | Development | 0.3937 | 6 | 0.4173 | 6 |  |
| MID | Physical | 0.6735 | 1 | 0.6433 | 2 | yes |
| MID | Market | 0.6611 | 2 | 0.6648 | 1 | yes |
| MID | Context | 0.6184 | 3 | 0.5883 | 3 |  |
| MID | Development | 0.5056 | 4 | 0.5278 | 4 |  |
| MID | Traditional | 0.4802 | 5 | 0.4790 | 5 |  |
| MID | Advanced | 0.3558 | 6 | 0.3726 | 6 |  |
| FWD | Physical | 0.6506 | 1 | 0.6728 | 1 |  |
| FWD | Market | 0.6419 | 2 | 0.6402 | 2 |  |
| FWD | Context | 0.5194 | 3 | 0.5225 | 4 | yes |
| FWD | Traditional | 0.5171 | 4 | 0.5352 | 3 | yes |
| FWD | Advanced | 0.3986 | 5 | 0.3690 | 6 | yes |
| FWD | Development | 0.3905 | 6 | 0.3811 | 5 | yes |

*Source: `TABLE_J17_family_standing_by_position.csv`.*

The positional pattern is the substantive H2 result. Advanced measures stand second among
defenders in the original representation and last among midfielders, where their pooled mean
is 0.356. The demographic and physical family stands first among both midfielders and
forwards in the original representation, and market valuation stands first among
goalkeepers and defenders.

### E.3 Advanced against traditional measures, every aggregation level

Each value is the mean, over the models in that group, of the within-model difference
between the mean rank percentile of the advanced family and that of the traditional family.
A positive value favours advanced measures.

| Level | Group | Models | RAW contrast | NORMALIZED contrast | Direction stable |
|---|---|---:|---:|---:|:-:|
| overall | all models | 48 | -0.0301 | -0.0287 | yes |
| position | DEF | 12 | +0.1192 | +0.0512 | yes |
| position | FWD | 12 | -0.1175 | -0.1666 | yes |
| position | GK | 12 | +0.0067 | +0.1158 | yes |
| position | MID | 12 | -0.1289 | -0.1150 | yes |
| horizon | RS1 | 12 | -0.0699 | -0.0354 | yes |
| horizon | RS1-2 | 12 | -0.0127 | -0.0442 | yes |
| horizon | RS1-3 | 12 | -0.0384 | -0.0311 | yes |
| horizon | RS1-5 | 12 | +0.0004 | -0.0039 | no |
| algorithm | MLP | 16 | -0.0494 | -0.0301 | yes |
| algorithm | RF | 16 | -0.0344 | -0.0328 | yes |
| algorithm | XGB | 16 | -0.0066 | -0.0231 | yes |
| position x horizon | DEF RS1 | -- | -- | +0.1483 | no |
| position x horizon | DEF RS1-2 | -- | -- | +0.0287 | no |
| position x horizon | DEF RS1-3 | -- | -- | +0.0381 | no |
| position x horizon | DEF RS1-5 | -- | -- | -0.0102 | no |
| position x horizon | FWD RS1 | -- | -- | -0.1934 | no |
| position x horizon | FWD RS1-2 | -- | -- | -0.1828 | no |
| position x horizon | FWD RS1-3 | -- | -- | -0.2338 | no |
| position x horizon | FWD RS1-5 | -- | -- | -0.0566 | no |
| position x horizon | GK RS1 | -- | -- | +0.1307 | no |
| position x horizon | GK RS1-2 | -- | -- | +0.1141 | no |
| position x horizon | GK RS1-3 | -- | -- | +0.1065 | no |
| position x horizon | GK RS1-5 | -- | -- | +0.1120 | no |
| position x horizon | MID RS1 | -- | -- | -0.2273 | no |
| position x horizon | MID RS1-2 | -- | -- | -0.1368 | no |
| position x horizon | MID RS1-3 | -- | -- | -0.0350 | no |
| position x horizon | MID RS1-5 | -- | -- | -0.0609 | no |
| position x algorithm | DEF MLP | -- | -- | +0.1160 | no |
| position x algorithm | DEF RF | -- | -- | +0.0669 | no |
| position x algorithm | DEF XGB | -- | -- | -0.0292 | no |
| position x algorithm | FWD MLP | -- | -- | -0.1340 | no |
| position x algorithm | FWD RF | -- | -- | -0.2131 | no |
| position x algorithm | FWD XGB | -- | -- | -0.1529 | no |
| position x algorithm | GK MLP | -- | -- | +0.0149 | no |
| position x algorithm | GK RF | -- | -- | +0.1515 | no |
| position x algorithm | GK XGB | -- | -- | +0.1811 | no |
| position x algorithm | MID MLP | -- | -- | -0.1172 | no |
| position x algorithm | MID RF | -- | -- | -0.1365 | no |
| position x algorithm | MID XGB | -- | -- | -0.0914 | no |

**Cell level, all 48 explained models.**

| Position | Window | Algorithm | RAW contrast | NORMALIZED contrast |
|---|---|---|---:|---:|
| GK | RS1 | RF | -0.1583 | +0.0000 |
| GK | RS1 | XGB | +0.0125 | +0.2353 |
| GK | RS1 | MLP | -0.1583 | +0.1569 |
| GK | RS1-2 | RF | +0.0794 | +0.2143 |
| GK | RS1-2 | XGB | +0.2921 | +0.2292 |
| GK | RS1-2 | MLP | -0.2159 | -0.1012 |
| GK | RS1-3 | RF | +0.0758 | +0.0556 |
| GK | RS1-3 | XGB | +0.0576 | +0.2118 |
| GK | RS1-3 | MLP | +0.0394 | +0.0521 |
| GK | RS1-5 | RF | +0.3875 | +0.3360 |
| GK | RS1-5 | XGB | -0.2708 | +0.0480 |
| GK | RS1-5 | MLP | -0.0604 | -0.0480 |
| DEF | RS1 | RF | +0.0906 | -0.0117 |
| DEF | RS1 | XGB | +0.2450 | +0.1233 |
| DEF | RS1 | MLP | +0.3706 | +0.3333 |
| DEF | RS1-2 | RF | +0.0602 | +0.0323 |
| DEF | RS1-2 | XGB | +0.0662 | -0.0323 |
| DEF | RS1-2 | MLP | +0.2540 | +0.0860 |
| DEF | RS1-3 | RF | +0.1086 | +0.1200 |
| DEF | RS1-3 | XGB | -0.1486 | -0.0514 |
| DEF | RS1-3 | MLP | +0.1600 | +0.0457 |
| DEF | RS1-5 | RF | +0.1395 | +0.1270 |
| DEF | RS1-5 | XGB | -0.0395 | -0.1565 |
| DEF | RS1-5 | MLP | +0.1237 | -0.0012 |
| MID | RS1 | RF | -0.3216 | -0.2314 |
| MID | RS1 | XGB | -0.2087 | -0.2975 |
| MID | RS1 | MLP | -0.0620 | -0.1529 |
| MID | RS1-2 | RF | -0.0465 | -0.1234 |
| MID | RS1-2 | XGB | -0.0870 | -0.1267 |
| MID | RS1-2 | MLP | -0.4198 | -0.1604 |
| MID | RS1-3 | RF | -0.1592 | -0.0802 |
| MID | RS1-3 | XGB | +0.0358 | +0.1178 |
| MID | RS1-3 | MLP | -0.0905 | -0.1426 |
| MID | RS1-5 | RF | -0.1274 | -0.1109 |
| MID | RS1-5 | XGB | -0.0077 | -0.0592 |
| MID | RS1-5 | MLP | -0.0521 | -0.0127 |
| FWD | RS1 | RF | -0.1966 | -0.2445 |
| FWD | RS1 | XGB | -0.2641 | -0.3038 |
| FWD | RS1 | MLP | -0.1876 | -0.0318 |
| FWD | RS1-2 | RF | -0.1607 | -0.1865 |
| FWD | RS1-2 | XGB | +0.2486 | -0.0776 |
| FWD | RS1-2 | MLP | -0.2225 | -0.2843 |
| FWD | RS1-3 | RF | -0.2240 | -0.2814 |
| FWD | RS1-3 | XGB | -0.1779 | -0.1403 |
| FWD | RS1-3 | MLP | -0.1377 | -0.2797 |
| FWD | RS1-5 | RF | -0.0980 | -0.1400 |
| FWD | RS1-5 | XGB | +0.1414 | -0.0898 |
| FWD | RS1-5 | MLP | -0.1312 | +0.0600 |

*Source: `TABLE_J20_adv_vs_trad_contrast.csv` (88 rows: 48 model-level rows plus 40*
*aggregate rows).*

The sixteen position-by-window rows and the twelve position-by-algorithm rows are marked
`--` in the original representation, because those two aggregation levels were computed in
the context-adjusted arm only. The frozen table records this explicitly as
`not comparable (level present in one arm only)`, and the
context-adjusted values are reproduced above for completeness rather than for comparison.
They are nevertheless the clearest statement of the positional pattern: the advanced family
stands above the traditional family among defenders at the three shorter windows and below
it among forwards at all four.

### E.4 The sixteen development-component members

| Feature | Family | RAW mean percentile | Eligible models, RAW | RAW top-3 count | NORMALIZED mean percentile | Eligible models, NORM | NORMALIZED top-3 count | Δ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `trend_clean_sheet_rate` | Development | 0.7857 | 6 | 2 | 0.7569 | 6 | 1 | -0.0288 |
| `mv_vs_prior_peak_horizon` | Market | 0.6335 | 18 | 3 | 0.6541 | 18 | 4 | +0.0205 |
| `trend_save_rate` | Development | 0.6032 | 6 | 1 | 0.5281 | 6 | 0 | -0.0751 |
| `trend_dribbles` | Development | 0.5533 | 9 | 0 | 0.5852 | 9 | 0 | +0.0319 |
| `trend_xg` | Development | 0.5515 | 15 | 2 | 0.5610 | 15 | 1 | +0.0096 |
| `trend_padj_interceptions` | Development | 0.5473 | 15 | 1 | 0.4955 | 15 | 0 | -0.0518 |
| `trend_avg_long_pass_length` | Development | 0.4784 | 9 | 1 | 0.4924 | 9 | 1 | +0.0141 |
| `trend_aerial_won_pct` | Development | 0.4687 | 6 | 0 | 0.4914 | 6 | 0 | +0.0227 |
| `trend_exits` | Development | 0.4628 | 6 | 0 | 0.4975 | 6 | 0 | +0.0347 |
| `mv_recent_change_horizon` | Market | 0.4540 | 30 | 0 | 0.5066 | 30 | 1 | +0.0526 |
| `trend_progressive_passes` | Development | 0.4252 | 18 | 1 | 0.5218 | 18 | 2 | +0.0965 |
| `trend_xa` | Development | 0.3991 | 24 | 0 | 0.3540 | 24 | 0 | -0.0450 |
| `trend_defensive_duels_won_pct` | Development | 0.3629 | 9 | 0 | 0.2963 | 9 | 0 | -0.0666 |
| `minutes_share_trend_horizon` | Development | 0.3575 | 30 | 0 | 0.4054 | 30 | 0 | +0.0479 |
| `trend_touches_in_box` | Development | 0.2692 | 9 | 0 | 0.3324 | 9 | 0 | +0.0632 |
| `tier_direction_horizon` | Context | 0.1640 | 30 | 0 | 0.1649 | 30 | 0 | +0.0008 |

*Source: `TABLE_J21_component_d_members.csv`.*

**Development-component aggregates.**

| Dimension | RAW | NORMALIZED |
|---|---|---|
| Pooled mean rank percentile | 0.4303 (median 0.4305) | 0.4450 (median 0.4640) |
| By observation window | RS1 structurally absent; RS1-2 0.3854; RS1-3 0.4359; RS1-5 0.4588 | RS1 structurally absent; RS1-2 0.3990; RS1-3 0.4680; RS1-5 0.4610 |
| By positional group | GK 0.4740; DEF 0.3749; MID 0.4904; FWD 0.3925 | GK 0.4670; DEF 0.4130; MID 0.5110; FWD 0.3970 |
| Contrast against traditional measures | overall -0.0482 | overall -0.0213; RS1-2 -0.0811; RS1-3 +0.0094; RS1-5 +0.0078 |
| Members reaching 0.5 or above | -- | 7 of 16 |

In the original representation the pooled development percentile rises monotonically with
the length of the observation window. In the context-adjusted representation it rises from
the two-season to the three-season window and then falls slightly. In both representations
the pooled development mean stays below the traditional mean; in the context-adjusted
representation the paired contrast nevertheless turns slightly positive at the two longest
windows.

### E.5 The five market-valuation and transfer features

| Feature | RAW mean percentile | RAW best rank | RAW top-3 count | NORMALIZED mean percentile | NORMALIZED best rank | NORMALIZED top-3 count |
|---|---:|---:|---:|---:|---:|---:|
| `mv_log_last_horizon` | 0.9820 | 1 | 47 | 0.9818 | 1 | 47 |
| `mv_vs_prior_peak_horizon` | 0.6335 | 3 | 3 | 0.6541 | 2 | 4 |
| `prior_max_paid_transfer_fee_log_horizon` | 0.5857 | 2 | 4 | 0.5584 | 2 | 2 |
| `mv_recent_change_horizon` | 0.4540 | 5 | 0 | 0.5066 | 3 | 1 |
| `prior_paid_transfers_horizon` | 0.3322 | 4 | 0 | 0.3229 | 5 | 0 |

*Source: `TABLE_J24_market_members.csv`.*

The family's standing is concentrated in one member. Excluding `mv_log_last_horizon` leaves
the family mean at 0.4910, which is still above the traditional family's 0.4785 but demotes
it from first of six to fourth. `mv_log_last_horizon` itself was selected into all 16
datasets, appears in the top three features of 47 of the 48 explained models, and has a mean
rank percentile of 0.9820, rising from 0.9533 at the one-season window to 0.9940 at the
five-season window. Every statement about this family must be read beside the conceptual
overlap between market value as an input and the market-value conditions inside the outcome
definition.

### E.6 The five most important features of every explained model

| Dataset | Algorithm | Representation | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|
| GK RS1 | RF | RAW | `age_at_first_observed_rs` | `minutes_share_horizon` | `mv_log_last_horizon` | `Aerial duels won, %` | `Conceded goals per 90` |
| GK RS1 | RF | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `Aerial duels won, %` | `minutes_share_horizon` | `xG against per 90` |
| GK RS1 | XGB | RAW | `age_at_first_observed_rs` | `mv_log_last_horizon` | `minutes_share_horizon` | `Accurate long passes, %` | `minutes_per_appearance_horizon` |
| GK RS1 | XGB | NORM | `age_at_first_observed_rs` | `minutes_share_horizon` | `mv_log_last_horizon` | `Aerial duels won, %` | `Accurate long passes, %` |
| GK RS1 | MLP | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `tier1_minutes_share_horizon` | `xG against per 90` | `Conceded goals per 90` |
| GK RS1 | MLP | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `xG against per 90` | `prior_max_paid_transfer_fee_log_horizon` |
| GK RS1-2 | RF | RAW | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `trend_clean_sheet_rate` | `minutes_per_appearance_horizon` | `age_at_first_observed_rs` |
| GK RS1-2 | RF | NORM | `mv_log_last_horizon` | `minutes_per_appearance_horizon` | `age_at_first_observed_rs` | `xG against per 90` | `Aerial duels won, %` |
| GK RS1-2 | XGB | RAW | `tier1_minutes_share_horizon` | `trend_clean_sheet_rate` | `Accurate long passes, %` | `age_at_first_observed_rs` | `minutes_per_appearance_horizon` |
| GK RS1-2 | XGB | NORM | `xG against per 90` | `tier1_minutes_share_horizon` | `age_at_first_observed_rs` | `mv_log_last_horizon` | `trend_clean_sheet_rate` |
| GK RS1-2 | MLP | RAW | `mv_log_last_horizon` | `Conceded goals per 90` | `age_at_first_observed_rs` | `trend_clean_sheet_rate` | `inj_days_out_horizon` |
| GK RS1-2 | MLP | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `trend_clean_sheet_rate` | `inj_days_out_horizon` | `tier1_minutes_share_horizon` |
| GK RS1-3 | RF | RAW | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `Conceded goals per 90` | `trend_avg_long_pass_length` | `mv_recent_change_horizon` |
| GK RS1-3 | RF | NORM | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `Conceded goals per 90` | `mv_recent_change_horizon` | `age_at_first_observed_rs` |
| GK RS1-3 | XGB | RAW | `mv_log_last_horizon` | `trend_avg_long_pass_length` | `tier1_minutes_share_horizon` | `trend_clean_sheet_rate` | `Conceded goals per 90` |
| GK RS1-3 | XGB | NORM | `mv_log_last_horizon` | `trend_avg_long_pass_length` | `tier1_minutes_share_horizon` | `trend_clean_sheet_rate` | `Accurate long passes, %` |
| GK RS1-3 | MLP | RAW | `Conceded goals per 90` | `mv_log_last_horizon` | `minutes_per_appearance_horizon` | `tier1_minutes_share_horizon` | `Aerial duels won, %` |
| GK RS1-3 | MLP | NORM | `Conceded goals per 90` | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `minutes_per_appearance_horizon` | `Aerial duels won, %` |
| GK RS1-5 | RF | RAW | `mv_log_last_horizon` | `Conceded goals per 90` | `mv_vs_prior_peak_horizon` | `tier1_minutes_share_horizon` | `clean_sheet_rate` |
| GK RS1-5 | RF | NORM | `mv_log_last_horizon` | `Conceded goals per 90` | `mv_vs_prior_peak_horizon` | `tier1_minutes_share_horizon` | `clean_sheet_rate` |
| GK RS1-5 | XGB | RAW | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `trend_save_rate` | `minutes_per_appearance_horizon` | `Conceded goals per 90` |
| GK RS1-5 | XGB | NORM | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `minutes_per_appearance_horizon` | `Conceded goals per 90` | `mv_vs_prior_peak_horizon` |
| GK RS1-5 | MLP | RAW | `tier1_minutes_share_horizon` | `mv_log_last_horizon` | `Conceded goals per 90` | `age_at_first_observed_rs` | `minutes_per_appearance_horizon` |
| GK RS1-5 | MLP | NORM | `Conceded goals per 90` | `tier1_minutes_share_horizon` | `mv_log_last_horizon` | `age_at_first_observed_rs` | `minutes_per_appearance_horizon` |
| DEF RS1 | RF | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `prior_max_paid_transfer_fee_log_horizon` | `Passes per 90` | `Defensive duels won, %` |
| DEF RS1 | RF | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `Goals per 90` | `prior_max_paid_transfer_fee_log_horizon` |
| DEF RS1 | XGB | RAW | `age_at_first_observed_rs` | `mv_log_last_horizon` | `xG per 90` | `Accurate long passes, %` | `tier1_minutes_share_horizon` |
| DEF RS1 | XGB | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `PAdj Sliding tackles` | `xG per 90` | `Accurate long passes, %` |
| DEF RS1 | MLP | RAW | `age_at_first_observed_rs` | `mv_log_last_horizon` | `Accurate progressive passes, %` | `Accurate passes, %` | `tier1_minutes_share_horizon` |
| DEF RS1 | MLP | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `PAdj Sliding tackles` | `PAdj Interceptions` |
| DEF RS1-2 | RF | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Passes per 90` | `prior_max_paid_transfer_fee_log_horizon` | `Progressive passes per 90` |
| DEF RS1-2 | RF | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `mv_recent_change_horizon` | `prior_max_paid_transfer_fee_log_horizon` | `Progressive passes per 90` |
| DEF RS1-2 | XGB | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Progressive passes per 90` | `PAdj Interceptions` | `xG per 90` |
| DEF RS1-2 | XGB | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Progressive passes per 90` | `Crosses per 90` | `minutes_share_horizon` |
| DEF RS1-2 | MLP | RAW | `age_at_first_observed_rs` | `mv_log_last_horizon` | `xA per 90` | `minutes_share_horizon` | `prior_paid_transfers_horizon` |
| DEF RS1-2 | MLP | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `minutes_share_horizon` | `tier1_minutes_share_horizon` | `Progressive passes per 90` |
| DEF RS1-3 | RF | RAW | `mv_log_last_horizon` | `Passes per 90` | `age_at_first_observed_rs` | `prior_max_paid_transfer_fee_log_horizon` | `tier1_minutes_share_horizon` |
| DEF RS1-3 | RF | NORM | `mv_log_last_horizon` | `Passes per 90` | `age_at_first_observed_rs` | `prior_max_paid_transfer_fee_log_horizon` | `Accurate progressive passes, %` |
| DEF RS1-3 | XGB | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Progressive passes per 90` | `Passes per 90` | `Yellow cards per 90` |
| DEF RS1-3 | XGB | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Accurate long passes, %` | `inj_days_out_horizon` | `Passes per 90` |
| DEF RS1-3 | MLP | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `minutes_share_horizon` | `Accurate progressive passes, %` | `weakest_season_minutes_share_horizon` |
| DEF RS1-3 | MLP | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `minutes_share_horizon` | `xA per 90` | `Accurate passes, %` |
| DEF RS1-5 | RF | RAW | `mv_log_last_horizon` | `Passes per 90` | `prior_max_paid_transfer_fee_log_horizon` | `mv_vs_prior_peak_horizon` | `tier1_minutes_share_horizon` |
| DEF RS1-5 | RF | NORM | `mv_log_last_horizon` | `prior_max_paid_transfer_fee_log_horizon` | `Passes per 90` | `tier1_minutes_share_horizon` | `age_at_first_observed_rs` |
| DEF RS1-5 | XGB | RAW | `mv_log_last_horizon` | `Passes per 90` | `minutes_share_horizon` | `Progressive passes per 90` | `PAdj Interceptions` |
| DEF RS1-5 | XGB | NORM | `mv_log_last_horizon` | `Progressive passes per 90` | `Passes per 90` | `minutes_share_horizon` | `age_at_first_observed_rs` |
| DEF RS1-5 | MLP | RAW | `minutes_share_horizon` | `mv_log_last_horizon` | `age_at_first_observed_rs` | `tier1_minutes_share_horizon` | `Progressive runs per 90` |
| DEF RS1-5 | MLP | NORM | `minutes_share_horizon` | `Accurate passes, %` | `mv_log_last_horizon` | `Progressive passes per 90` | `age_at_first_observed_rs` |
| MID RS1 | RF | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `tier1_minutes_share_horizon` | `Shots per 90` | `Yellow cards per 90` |
| MID RS1 | RF | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `tier1_minutes_share_horizon` | `Yellow cards per 90` | `Smart passes per 90` |
| MID RS1 | XGB | RAW | `age_at_first_observed_rs` | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `Aerial duels per 90` | `Non-penalty goals per 90` |
| MID RS1 | XGB | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `Aerial duels per 90` | `minutes_per_appearance_horizon` |
| MID RS1 | MLP | RAW | `age_at_first_observed_rs` | `mv_log_last_horizon` | `Long passes per 90` | `Shots per 90` | `tier1_minutes_share_horizon` |
| MID RS1 | MLP | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `Long passes per 90` | `Aerial duels per 90` | `tier1_minutes_share_horizon` |
| MID RS1-2 | RF | RAW | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `trend_progressive_passes` | `age_at_first_observed_rs` | `mv_recent_change_horizon` |
| MID RS1-2 | RF | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `tier1_minutes_share_horizon` | `prior_max_paid_transfer_fee_log_horizon` | `trend_progressive_passes` |
| MID RS1-2 | XGB | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `tier1_minutes_share_horizon` | `minutes_share_horizon` | `trend_progressive_passes` |
| MID RS1-2 | XGB | NORM | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `trend_progressive_passes` | `age_at_first_observed_rs` | `prior_paid_transfers_horizon` |
| MID RS1-2 | MLP | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `tier1_minutes_share_horizon` | `Assists per 90` | `Shots per 90` |
| MID RS1-2 | MLP | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `minutes_share_horizon` | `tier1_minutes_share_horizon` | `Progressive runs per 90` |
| MID RS1-3 | RF | RAW | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `mv_vs_prior_peak_horizon` | `age_at_first_observed_rs` | `prior_max_paid_transfer_fee_log_horizon` |
| MID RS1-3 | RF | NORM | `mv_log_last_horizon` | `mv_vs_prior_peak_horizon` | `tier1_minutes_share_horizon` | `age_at_first_observed_rs` | `prior_max_paid_transfer_fee_log_horizon` |
| MID RS1-3 | XGB | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `trend_xg` | `trend_progressive_passes` | `trend_padj_interceptions` |
| MID RS1-3 | XGB | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `trend_progressive_passes` | `trend_xg` | `Defensive duels won, %` |
| MID RS1-3 | MLP | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Shots per 90` | `tier1_minutes_share_horizon` | `Aerial duels per 90` |
| MID RS1-3 | MLP | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `tier1_minutes_share_horizon` | `Shots per 90` | `Assists per 90` |
| MID RS1-5 | RF | RAW | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `mv_vs_prior_peak_horizon` | `prior_max_paid_transfer_fee_log_horizon` | `minutes_share_horizon` |
| MID RS1-5 | RF | NORM | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `mv_vs_prior_peak_horizon` | `prior_max_paid_transfer_fee_log_horizon` | `Accurate long passes, %` |
| MID RS1-5 | XGB | RAW | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `minutes_per_appearance_horizon` | `age_at_first_observed_rs` | `trend_padj_interceptions` |
| MID RS1-5 | XGB | NORM | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `Defensive duels won, %` | `Assists per 90` | `age_at_first_observed_rs` |
| MID RS1-5 | MLP | RAW | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `trend_padj_interceptions` | `prior_paid_transfers_horizon` | `age_at_first_observed_rs` |
| MID RS1-5 | MLP | NORM | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `minutes_per_appearance_horizon` | `Assists per 90` | `prior_paid_transfers_horizon` |
| FWD RS1 | RF | RAW | `mv_log_last_horizon` | `Shots per 90` | `inj_days_out_horizon` | `Offensive duels per 90` | `tier1_minutes_share_horizon` |
| FWD RS1 | RF | NORM | `mv_log_last_horizon` | `Shots per 90` | `tier1_minutes_share_horizon` | `age_at_first_observed_rs` | `inj_days_out_horizon` |
| FWD RS1 | XGB | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Shots per 90` | `inj_days_out_horizon` | `Offensive duels per 90` |
| FWD RS1 | XGB | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Shots per 90` | `Defensive duels per 90` | `Assists per 90` |
| FWD RS1 | MLP | RAW | `age_at_first_observed_rs` | `Shots per 90` | `mv_log_last_horizon` | `Dribbles per 90` | `Assists per 90` |
| FWD RS1 | MLP | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `Shots per 90` | `Assists per 90` | `prior_max_paid_transfer_fee_log_horizon` |
| FWD RS1-2 | RF | RAW | `mv_log_last_horizon` | `Passes per 90` | `xA per 90` | `age_at_first_observed_rs` | `Shots per 90` |
| FWD RS1-2 | RF | NORM | `mv_log_last_horizon` | `xA per 90` | `Progressive runs per 90` | `minutes_share_horizon` | `Shots per 90` |
| FWD RS1-2 | XGB | RAW | `mv_log_last_horizon` | `Progressive runs per 90` | `PAdj Interceptions` | `Aerial duels won, %` | `Offensive duels per 90` |
| FWD RS1-2 | XGB | NORM | `mv_log_last_horizon` | `Progressive runs per 90` | `Aerial duels won, %` | `xA per 90` | `Shots per 90` |
| FWD RS1-2 | MLP | RAW | `mv_log_last_horizon` | `Passes per 90` | `Passes to penalty area per 90` | `age_at_first_observed_rs` | `Shots per 90` |
| FWD RS1-2 | MLP | NORM | `age_at_first_observed_rs` | `mv_log_last_horizon` | `Assists per 90` | `Shots per 90` | `Crosses per 90` |
| FWD RS1-3 | RF | RAW | `mv_log_last_horizon` | `prior_max_paid_transfer_fee_log_horizon` | `Passes per 90` | `Non-penalty goals per 90` | `age_at_first_observed_rs` |
| FWD RS1-3 | RF | NORM | `mv_log_last_horizon` | `Progressive runs per 90` | `age_at_first_observed_rs` | `Shots per 90` | `prior_max_paid_transfer_fee_log_horizon` |
| FWD RS1-3 | XGB | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Passes per 90` | `Progressive runs per 90` | `Aerial duels won, %` |
| FWD RS1-3 | XGB | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Passes per 90` | `Shots per 90` | `Crosses per 90` |
| FWD RS1-3 | MLP | RAW | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Passes per 90` | `tier1_minutes_share_horizon` | `minutes_share_horizon` |
| FWD RS1-3 | MLP | NORM | `mv_log_last_horizon` | `age_at_first_observed_rs` | `Shots per 90` | `Crosses per 90` | `tier1_minutes_share_horizon` |
| FWD RS1-5 | RF | RAW | `mv_log_last_horizon` | `prior_max_paid_transfer_fee_log_horizon` | `tier1_minutes_share_horizon` | `xA per 90` | `Non-penalty goals per 90` |
| FWD RS1-5 | RF | NORM | `mv_log_last_horizon` | `prior_max_paid_transfer_fee_log_horizon` | `minutes_share_horizon` | `xA per 90` | `tier1_minutes_share_horizon` |
| FWD RS1-5 | XGB | RAW | `mv_log_last_horizon` | `trend_xg` | `tier1_minutes_share_horizon` | `weakest_season_minutes_share_horizon` | `Successful dribbles, %` |
| FWD RS1-5 | XGB | NORM | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `trend_xg` | `Aerial duels per 90` | `trend_dribbles` |
| FWD RS1-5 | MLP | RAW | `mv_log_last_horizon` | `tier1_minutes_share_horizon` | `minutes_share_horizon` | `mv_vs_prior_peak_horizon` | `Passes to penalty area per 90` |
| FWD RS1-5 | MLP | NORM | `mv_log_last_horizon` | `mv_vs_prior_peak_horizon` | `Crosses per 90` | `tier1_minutes_share_horizon` | `Non-penalty goals per 90` |

*Sources: `e18_freeze/results/tables/TABLE_G_shap_ranking.csv` in each arm, section*
*`top5_per_cell` / `top5_cell` (240 rows each).*

### E.7 Agreement of the two representations within every explained model

| Dataset | Algorithm | Features shared | Top-3 overlap | Top-5 overlap | Same rank-1 feature | Spearman ρ of rank percentiles |
|---|---|---:|---:|---:|:-:|---:|
| GK RS1 | RF | 16 | 2 of 3 | 4 of 5 | yes | 0.753 |
| GK RS1 | XGB | 16 | 3 of 3 | 4 of 5 | yes | 0.782 |
| GK RS1 | MLP | 16 | 3 of 3 | 4 of 5 | no | 0.791 |
| GK RS1-2 | RF | 22 | 1 of 3 | 3 of 5 | yes | 0.920 |
| GK RS1-2 | XGB | 22 | 1 of 3 | 3 of 5 | no | 0.870 |
| GK RS1-2 | MLP | 22 | 2 of 3 | 4 of 5 | yes | 0.919 |
| GK RS1-3 | RF | 23 | 3 of 3 | 4 of 5 | yes | 0.916 |
| GK RS1-3 | XGB | 23 | 3 of 3 | 4 of 5 | yes | 0.895 |
| GK RS1-3 | MLP | 23 | 2 of 3 | 5 of 5 | yes | 0.958 |
| GK RS1-5 | RF | 25 | 3 of 3 | 5 of 5 | yes | 0.931 |
| GK RS1-5 | XGB | 25 | 2 of 3 | 4 of 5 | yes | 0.677 |
| GK RS1-5 | MLP | 25 | 3 of 3 | 5 of 5 | no | 0.920 |
| DEF RS1 | RF | 26 | 2 of 3 | 3 of 5 | no | 0.616 |
| DEF RS1 | XGB | 26 | 2 of 3 | 4 of 5 | yes | 0.708 |
| DEF RS1 | MLP | 26 | 2 of 3 | 3 of 5 | yes | 0.850 |
| DEF RS1-2 | RF | 29 | 2 of 3 | 4 of 5 | yes | 0.938 |
| DEF RS1-2 | XGB | 29 | 3 of 3 | 3 of 5 | yes | 0.804 |
| DEF RS1-2 | MLP | 29 | 2 of 3 | 3 of 5 | yes | 0.640 |
| DEF RS1-3 | RF | 36 | 3 of 3 | 4 of 5 | yes | 0.909 |
| DEF RS1-3 | XGB | 36 | 2 of 3 | 3 of 5 | yes | 0.561 |
| DEF RS1-3 | MLP | 36 | 3 of 3 | 3 of 5 | no | 0.493 |
| DEF RS1-5 | RF | 38 | 3 of 3 | 4 of 5 | yes | 0.914 |
| DEF RS1-5 | XGB | 38 | 2 of 3 | 4 of 5 | yes | 0.906 |
| DEF RS1-5 | MLP | 38 | 2 of 3 | 3 of 5 | yes | 0.680 |
| MID RS1 | RF | 23 | 3 of 3 | 4 of 5 | yes | 0.859 |
| MID RS1 | XGB | 23 | 3 of 3 | 4 of 5 | yes | 0.912 |
| MID RS1 | MLP | 23 | 3 of 3 | 4 of 5 | yes | 0.921 |
| MID RS1-2 | RF | 35 | 2 of 3 | 4 of 5 | yes | 0.739 |
| MID RS1-2 | XGB | 35 | 2 of 3 | 4 of 5 | yes | 0.296 |
| MID RS1-2 | MLP | 35 | 2 of 3 | 3 of 5 | yes | 0.519 |
| MID RS1-3 | RF | 38 | 3 of 3 | 5 of 5 | yes | 0.852 |
| MID RS1-3 | XGB | 38 | 2 of 3 | 4 of 5 | yes | 0.811 |
| MID RS1-3 | MLP | 38 | 2 of 3 | 4 of 5 | yes | 0.840 |
| MID RS1-5 | RF | 38 | 3 of 3 | 4 of 5 | yes | 0.955 |
| MID RS1-5 | XGB | 38 | 2 of 3 | 3 of 5 | yes | 0.747 |
| MID RS1-5 | MLP | 38 | 2 of 3 | 3 of 5 | yes | 0.527 |
| FWD RS1 | RF | 29 | 2 of 3 | 4 of 5 | yes | 0.868 |
| FWD RS1 | XGB | 29 | 3 of 3 | 3 of 5 | yes | 0.758 |
| FWD RS1 | MLP | 29 | 3 of 3 | 4 of 5 | yes | 0.728 |
| FWD RS1-2 | RF | 33 | 2 of 3 | 3 of 5 | yes | 0.857 |
| FWD RS1-2 | XGB | 33 | 2 of 3 | 3 of 5 | yes | 0.456 |
| FWD RS1-2 | MLP | 33 | 1 of 3 | 3 of 5 | no | 0.558 |
| FWD RS1-3 | RF | 35 | 1 of 3 | 3 of 5 | yes | 0.951 |
| FWD RS1-3 | XGB | 35 | 3 of 3 | 3 of 5 | yes | 0.881 |
| FWD RS1-3 | MLP | 35 | 2 of 3 | 3 of 5 | yes | 0.394 |
| FWD RS1-5 | RF | 35 | 2 of 3 | 4 of 5 | yes | 0.903 |
| FWD RS1-5 | XGB | 35 | 3 of 3 | 3 of 5 | yes | 0.670 |
| FWD RS1-5 | MLP | 35 | 1 of 3 | 3 of 5 | yes | 0.778 |

*Source: `TABLE_J15_shap_cell_agreement.csv` (48 rows). Pooled: mean top-3 overlap 2.29 of 3,*
*mean top-5 overlap 3.65 of 5, identical rank-1 feature in 42 of 48 models, mean Spearman ρ*
*0.774 (median 0.826, range 0.296 to 0.958).*

---

## Appendix F — Misclassification analysis

Three extreme error shapes — those crossing the full span of the ordered target — were
exported for all four algorithms in all 64 cells of each representation. Each shape is
evaluated independently per held-out row.

| Shape | Definition | Case rows, RAW | Case rows, NORMALIZED |
|---|---|---:|---:|
| A | true Superstar predicted Regular | 38 | 41 |
| B | true Regular predicted Superstar | 174 | 192 |
| C | true Superstar predicted not Superstar | 168 | 168 |
| | **Total case rows** | **380** | **401** |

Shape C contains shape A by construction and was deliberately not de-duplicated, so that
the export mirrors the three files of the reference study. **The three shape counts must
never be summed into a single error count.** Where a non-overlapping decomposition is
wanted, the three disjoint events are A, C minus A (true Superstar predicted Elite) and B.

### F.1 Case rows by shape, dataset and algorithm, RAW representation

| Dataset | Algorithm | Held-out n | Shape A | Shape B | Shape C | A as % | B as % | C as % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| GK RS1 | LogReg | 27 | 0 | 0 | 2 | 0.00 | 0.00 | 7.41 |
| GK RS1 | RF | 27 | 1 | 0 | 1 | 3.70 | 0.00 | 3.70 |
| GK RS1 | XGB | 27 | 0 | 0 | 1 | 0.00 | 0.00 | 3.70 |
| GK RS1 | MLP | 27 | 2 | 0 | 2 | 7.41 | 0.00 | 7.41 |
| GK RS1-2 | LogReg | 27 | 0 | 0 | 2 | 0.00 | 0.00 | 7.41 |
| GK RS1-2 | RF | 27 | 1 | 0 | 2 | 3.70 | 0.00 | 7.41 |
| GK RS1-2 | XGB | 27 | 0 | 1 | 1 | 0.00 | 3.70 | 3.70 |
| GK RS1-2 | MLP | 27 | 1 | 1 | 2 | 3.70 | 3.70 | 7.41 |
| GK RS1-3 | LogReg | 27 | 0 | 0 | 1 | 0.00 | 0.00 | 3.70 |
| GK RS1-3 | RF | 27 | 0 | 0 | 2 | 0.00 | 0.00 | 7.41 |
| GK RS1-3 | XGB | 27 | 0 | 0 | 1 | 0.00 | 0.00 | 3.70 |
| GK RS1-3 | MLP | 27 | 0 | 1 | 1 | 0.00 | 3.70 | 3.70 |
| GK RS1-5 | LogReg | 27 | 0 | 0 | 1 | 0.00 | 0.00 | 3.70 |
| GK RS1-5 | RF | 27 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 |
| GK RS1-5 | XGB | 27 | 0 | 0 | 2 | 0.00 | 0.00 | 7.41 |
| GK RS1-5 | MLP | 27 | 0 | 1 | 1 | 0.00 | 3.70 | 3.70 |
| DEF RS1 | LogReg | 160 | 0 | 15 | 3 | 0.00 | 9.38 | 1.88 |
| DEF RS1 | RF | 160 | 2 | 0 | 5 | 1.25 | 0.00 | 3.13 |
| DEF RS1 | XGB | 160 | 1 | 4 | 4 | 0.63 | 2.50 | 2.50 |
| DEF RS1 | MLP | 160 | 3 | 8 | 4 | 1.88 | 5.00 | 2.50 |
| DEF RS1-2 | LogReg | 162 | 0 | 13 | 4 | 0.00 | 8.02 | 2.47 |
| DEF RS1-2 | RF | 162 | 0 | 1 | 4 | 0.00 | 0.62 | 2.47 |
| DEF RS1-2 | XGB | 162 | 1 | 2 | 4 | 0.62 | 1.23 | 2.47 |
| DEF RS1-2 | MLP | 162 | 2 | 4 | 4 | 1.23 | 2.47 | 2.47 |
| DEF RS1-3 | LogReg | 161 | 0 | 14 | 1 | 0.00 | 8.70 | 0.62 |
| DEF RS1-3 | RF | 161 | 0 | 0 | 4 | 0.00 | 0.00 | 2.48 |
| DEF RS1-3 | XGB | 161 | 0 | 2 | 4 | 0.00 | 1.24 | 2.48 |
| DEF RS1-3 | MLP | 161 | 1 | 6 | 3 | 0.62 | 3.73 | 1.86 |
| DEF RS1-5 | LogReg | 163 | 0 | 6 | 2 | 0.00 | 3.68 | 1.23 |
| DEF RS1-5 | RF | 163 | 1 | 0 | 4 | 0.61 | 0.00 | 2.45 |
| DEF RS1-5 | XGB | 163 | 0 | 1 | 4 | 0.00 | 0.61 | 2.45 |
| DEF RS1-5 | MLP | 163 | 1 | 3 | 3 | 0.61 | 1.84 | 1.84 |
| MID RS1 | LogReg | 136 | 0 | 16 | 4 | 0.00 | 11.76 | 2.94 |
| MID RS1 | RF | 136 | 4 | 0 | 5 | 2.94 | 0.00 | 3.68 |
| MID RS1 | XGB | 136 | 3 | 3 | 5 | 2.21 | 2.21 | 3.68 |
| MID RS1 | MLP | 136 | 2 | 2 | 5 | 1.47 | 1.47 | 3.68 |
| MID RS1-2 | LogReg | 132 | 0 | 7 | 2 | 0.00 | 5.30 | 1.52 |
| MID RS1-2 | RF | 132 | 0 | 7 | 3 | 0.00 | 5.30 | 2.27 |
| MID RS1-2 | XGB | 132 | 2 | 1 | 4 | 1.52 | 0.76 | 3.03 |
| MID RS1-2 | MLP | 132 | 1 | 3 | 4 | 0.76 | 2.27 | 3.03 |
| MID RS1-3 | LogReg | 130 | 0 | 16 | 3 | 0.00 | 12.31 | 2.31 |
| MID RS1-3 | RF | 130 | 1 | 0 | 4 | 0.77 | 0.00 | 3.08 |
| MID RS1-3 | XGB | 130 | 0 | 1 | 4 | 0.00 | 0.77 | 3.08 |
| MID RS1-3 | MLP | 130 | 0 | 1 | 3 | 0.00 | 0.77 | 2.31 |
| MID RS1-5 | LogReg | 130 | 0 | 6 | 1 | 0.00 | 4.62 | 0.77 |
| MID RS1-5 | RF | 130 | 0 | 0 | 4 | 0.00 | 0.00 | 3.08 |
| MID RS1-5 | XGB | 130 | 1 | 0 | 4 | 0.77 | 0.00 | 3.08 |
| MID RS1-5 | MLP | 130 | 1 | 4 | 4 | 0.77 | 3.08 | 3.08 |
| FWD RS1 | LogReg | 98 | 0 | 6 | 0 | 0.00 | 6.12 | 0.00 |
| FWD RS1 | RF | 98 | 0 | 1 | 1 | 0.00 | 1.02 | 1.02 |
| FWD RS1 | XGB | 98 | 0 | 1 | 1 | 0.00 | 1.02 | 1.02 |
| FWD RS1 | MLP | 98 | 0 | 3 | 1 | 0.00 | 3.06 | 1.02 |
| FWD RS1-2 | LogReg | 100 | 0 | 4 | 1 | 0.00 | 4.00 | 1.00 |
| FWD RS1-2 | RF | 100 | 1 | 0 | 4 | 1.00 | 0.00 | 4.00 |
| FWD RS1-2 | XGB | 100 | 1 | 1 | 4 | 1.00 | 1.00 | 4.00 |
| FWD RS1-2 | MLP | 100 | 1 | 3 | 3 | 1.00 | 3.00 | 3.00 |
| FWD RS1-3 | LogReg | 103 | 0 | 2 | 1 | 0.00 | 1.94 | 0.97 |
| FWD RS1-3 | RF | 103 | 0 | 0 | 2 | 0.00 | 0.00 | 1.94 |
| FWD RS1-3 | XGB | 103 | 1 | 0 | 2 | 0.97 | 0.00 | 1.94 |
| FWD RS1-3 | MLP | 103 | 0 | 0 | 5 | 0.00 | 0.00 | 4.85 |
| FWD RS1-5 | LogReg | 101 | 1 | 2 | 1 | 0.99 | 1.98 | 0.99 |
| FWD RS1-5 | RF | 101 | 0 | 1 | 1 | 0.00 | 0.99 | 0.99 |
| FWD RS1-5 | XGB | 101 | 0 | 0 | 2 | 0.00 | 0.00 | 1.98 |
| FWD RS1-5 | MLP | 101 | 1 | 0 | 1 | 0.99 | 0.00 | 0.99 |

*Source: `04_raw_E11_E18/e18_freeze/results/tables/TABLE_H_misclassification.csv` (192 rows).*

### F.2 Case rows by shape, dataset and algorithm, NORMALIZED representation

| Dataset | Algorithm | Held-out n | Shape A | Shape B | Shape C |
|---|---|---:|---:|---:|---:|
| GK RS1 | LogReg | 27 | 0 | 0 | 2 |
| GK RS1 | RF | 27 | 1 | 0 | 1 |
| GK RS1 | XGB | 27 | 0 | 0 | 1 |
| GK RS1 | MLP | 27 | 1 | 0 | 1 |
| GK RS1-2 | LogReg | 27 | 1 | 0 | 2 |
| GK RS1-2 | RF | 27 | 1 | 0 | 2 |
| GK RS1-2 | XGB | 27 | 0 | 1 | 1 |
| GK RS1-2 | MLP | 27 | 0 | 0 | 2 |
| GK RS1-3 | LogReg | 27 | 0 | 0 | 1 |
| GK RS1-3 | RF | 27 | 0 | 0 | 2 |
| GK RS1-3 | XGB | 27 | 1 | 0 | 1 |
| GK RS1-3 | MLP | 27 | 0 | 0 | 1 |
| GK RS1-5 | LogReg | 27 | 0 | 1 | 2 |
| GK RS1-5 | RF | 27 | 0 | 0 | 1 |
| GK RS1-5 | XGB | 27 | 0 | 0 | 1 |
| GK RS1-5 | MLP | 27 | 0 | 1 | 2 |
| DEF RS1 | LogReg | 160 | 0 | 19 | 2 |
| DEF RS1 | RF | 160 | 2 | 9 | 5 |
| DEF RS1 | XGB | 160 | 2 | 4 | 5 |
| DEF RS1 | MLP | 160 | 2 | 5 | 4 |
| DEF RS1-2 | LogReg | 162 | 0 | 12 | 4 |
| DEF RS1-2 | RF | 162 | 0 | 0 | 4 |
| DEF RS1-2 | XGB | 162 | 2 | 1 | 4 |
| DEF RS1-2 | MLP | 162 | 0 | 2 | 4 |
| DEF RS1-3 | LogReg | 161 | 0 | 14 | 1 |
| DEF RS1-3 | RF | 161 | 0 | 3 | 4 |
| DEF RS1-3 | XGB | 161 | 0 | 5 | 2 |
| DEF RS1-3 | MLP | 161 | 0 | 5 | 2 |
| DEF RS1-5 | LogReg | 163 | 0 | 5 | 1 |
| DEF RS1-5 | RF | 163 | 0 | 0 | 4 |
| DEF RS1-5 | XGB | 163 | 1 | 1 | 4 |
| DEF RS1-5 | MLP | 163 | 1 | 3 | 3 |
| MID RS1 | LogReg | 136 | 0 | 18 | 4 |
| MID RS1 | RF | 136 | 4 | 0 | 5 |
| MID RS1 | XGB | 136 | 3 | 4 | 5 |
| MID RS1 | MLP | 136 | 2 | 1 | 5 |
| MID RS1-2 | LogReg | 132 | 0 | 8 | 2 |
| MID RS1-2 | RF | 132 | 3 | 0 | 4 |
| MID RS1-2 | XGB | 132 | 2 | 7 | 3 |
| MID RS1-2 | MLP | 132 | 0 | 3 | 3 |
| MID RS1-3 | LogReg | 130 | 0 | 14 | 3 |
| MID RS1-3 | RF | 130 | 1 | 0 | 4 |
| MID RS1-3 | XGB | 130 | 1 | 1 | 4 |
| MID RS1-3 | MLP | 130 | 0 | 5 | 3 |
| MID RS1-5 | LogReg | 130 | 0 | 6 | 1 |
| MID RS1-5 | RF | 130 | 1 | 0 | 4 |
| MID RS1-5 | XGB | 130 | 2 | 0 | 3 |
| MID RS1-5 | MLP | 130 | 2 | 3 | 3 |
| FWD RS1 | LogReg | 98 | 0 | 6 | 0 |
| FWD RS1 | RF | 98 | 0 | 2 | 1 |
| FWD RS1 | XGB | 98 | 0 | 2 | 1 |
| FWD RS1 | MLP | 98 | 1 | 3 | 2 |
| FWD RS1-2 | LogReg | 100 | 0 | 3 | 1 |
| FWD RS1-2 | RF | 100 | 1 | 1 | 2 |
| FWD RS1-2 | XGB | 100 | 2 | 0 | 4 |
| FWD RS1-2 | MLP | 100 | 2 | 1 | 4 |
| FWD RS1-3 | LogReg | 103 | 0 | 2 | 2 |
| FWD RS1-3 | RF | 103 | 1 | 1 | 3 |
| FWD RS1-3 | XGB | 103 | 1 | 0 | 3 |
| FWD RS1-3 | MLP | 103 | 3 | 0 | 5 |
| FWD RS1-5 | LogReg | 101 | 1 | 1 | 2 |
| FWD RS1-5 | RF | 101 | 0 | 0 | 3 |
| FWD RS1-5 | XGB | 101 | 0 | 0 | 1 |
| FWD RS1-5 | MLP | 101 | 1 | 1 | 2 |

*Source: the NORMALIZED arm's `TABLE_H_misclassification.csv` (64 rows).*

### F.3 RAW case rows aggregated

**By algorithm**

| Algorithm | Shape A | Shape B | Shape C | Total |
|---|---:|---:|---:|---:|
| LogReg | 1 | 107 | 29 | 137 |
| MLP | 16 | 40 | 46 | 102 |
| XGB | 10 | 17 | 47 | 74 |
| RF | 11 | 10 | 46 | 67 |

Logistic Regression produces 107 of the 174 shape-B errors, 61% of them, but only one of the
38 shape-A errors. With strong regularization and class weighting it is the most liberal
classifier in the study: it almost never misses a Superstar completely and pays for that
with by far the most false Superstar calls. Random Forest is the mirror image with ten
shape-B errors, the fewest of any algorithm, and eleven shape-A errors. This is a
decision-rule difference, not a ranking difference: Appendix G shows the four algorithms to
be largely statistically indistinguishable on fold-level ranking metrics.

**By positional group**

| Position | Shape A | Shape B | Shape C | Total |
|---|---:|---:|---:|---:|
| DEF | 12 | 79 | 57 | 148 |
| MID | 15 | 67 | 59 | 141 |
| FWD | 6 | 24 | 30 | 60 |
| GK | 5 | 4 | 22 | 31 |

**By observation window**

| Window | Shape A | Shape B | Shape C | Total | Disjoint decomposition: A, C−A, B | Disjoint total |
|---|---:|---:|---:|---:|---|---:|
| RS1 | 18 | 59 | 44 | 121 | 18, 26, 59 | 103 |
| RS1-2 | 11 | 48 | 48 | 107 | 11, 37, 48 | 96 |
| RS1-3 | 3 | 43 | 41 | 87 | 3, 38, 43 | 84 |
| RS1-5 | 6 | 24 | 35 | 65 | 6, 29, 24 | 59 |

Extreme errors fall monotonically as the observation window lengthens, from 121 case rows at
one season to 65 at five, a 46% reduction. Shape A falls from 18 to 6 and shape B from 59 to
24. This corroborates the observation-window finding from the error side, on a quantity that
is not one of the two primary evaluation metrics. Defenders and midfielders account for 289
of the 380 case rows.

### F.4 Representation-invariant hard cases

| Quantity | Value |
|---|---|
| Matched player x model predictions compared | 6,736 |
| Correct under both representations | 4,688 |
| Incorrect under RAW, correct under NORMALIZED | 266 |
| Correct under RAW, incorrect under NORMALIZED | 301 |
| Incorrect under both, same predicted class | 1,366 |
| Incorrect under both, different predicted class | 115 |
| Net change in correct predictions | -35 |
| Players misclassified under both representations in at least one model | 239 |
| Players misclassified in every model in which they appear | 7 (4 Elite, 2 Superstar, 1 Regular) |
| Players whose error status changes in at least one model | 232 (net positive 83, net negative 105, net zero 44) |

*Source: `E19_RAW_VS_NORMALIZED/tables/TABLE_J31_player_level_error_transitions.csv`,*
*`TABLE_J32_recurring_hard_cases.csv`, `data/E19_player_level_transitions_all.csv`.*

Four of the seven players misclassified in every model are Elite players predicted Regular
by both representations in every model in which they appear. The representation question
does not reach these cases.

### F.5 Case-file contents

Each exported case row carries the player identifier and name, positional group,
observation window, algorithm, true class, predicted class, all three predicted class
probabilities, the player's value for every feature in that dataset's final feature set,
and the top three features by absolute SHAP for the true class, rendered as
`feature(signed value)`. For the 137 Logistic Regression case rows the SHAP field holds the
literal string `SHAP = N/A`, because Logistic Regression is excluded from the explainability
analysis by design and was not back-filled to populate this section. Row ordering is
deterministic. Percentages use the realized held-out size of each dataset, which ranges from
27 to 163.

Because the realized held-out minority counts are two to five Superstars per model, this is
a case-study section and not an error-rate analysis, and it must not be reported as one.

---

## Appendix G — Statistical comparison of algorithms

Friedman omnibus tests were computed on the shared outer cross-validation folds, which are
the blocks, separately for every combination of positional group and observation window and
separately for two metric families. The Holm correction was applied across the 16 omnibus
tests within each metric family of each representation, at a 0.05 threshold. A Nemenyi
post-hoc test was run only where the Holm-adjusted p-value fell below 0.05, at the 0.10
level used by the reference study. The held-out set was never used in any of these tests,
and no test of any kind was computed for the four research hypotheses or for the comparison
between the two representations.

### G.1 All 32 Friedman tests, RAW representation

| Metric family | Dataset | Blocks | Rows dropped | Friedman χ² | p | Holm-adjusted p | Significant | Nemenyi run |
|---|---|---:|---:|---:|---:|---:|:-:|:-:|
| Macro ROC AUC | GK RS1 | 8 | 0 | 5.5063 | 0.138261 | 1.000000 | no |  |
| Macro ROC AUC | GK RS1-2 | 8 | 0 | 1.5000 | 0.682270 | 1.000000 | no |  |
| Macro ROC AUC | GK RS1-3 | 8 | 0 | 4.1392 | 0.246816 | 1.000000 | no |  |
| Macro ROC AUC | GK RS1-5 | 8 | 0 | 0.4500 | 0.929731 | 1.000000 | no |  |
| Macro ROC AUC | DEF RS1 | 10 | 0 | 0.3600 | 0.948376 | 1.000000 | no |  |
| Macro ROC AUC | DEF RS1-2 | 10 | 0 | 3.0000 | 0.391625 | 1.000000 | no |  |
| Macro ROC AUC | DEF RS1-3 | 10 | 0 | 7.3200 | 0.062368 | 0.810788 | no |  |
| Macro ROC AUC | DEF RS1-5 | 10 | 0 | 5.4000 | 0.144744 | 1.000000 | no |  |
| Macro ROC AUC | MID RS1 | 10 | 0 | 5.8800 | 0.117597 | 1.000000 | no |  |
| Macro ROC AUC | MID RS1-2 | 10 | 0 | 5.2800 | 0.152405 | 1.000000 | no |  |
| Macro ROC AUC | MID RS1-3 | 10 | 0 | 12.3600 | 0.006246 | 0.093696 | no |  |
| Macro ROC AUC | MID RS1-5 | 10 | 0 | 8.8800 | 0.030930 | 0.433015 | no |  |
| Macro ROC AUC | FWD RS1 | 10 | 0 | 3.2400 | 0.356081 | 1.000000 | no |  |
| Macro ROC AUC | FWD RS1-2 | 10 | 0 | 1.8000 | 0.614935 | 1.000000 | no |  |
| Macro ROC AUC | FWD RS1-3 | 10 | 0 | 17.1600 | 0.000655 | 0.010483 | **yes** | yes |
| Macro ROC AUC | FWD RS1-5 | 10 | 0 | 3.3600 | 0.339379 | 1.000000 | no |  |
| Macro F1 | GK RS1 | 8 | 0 | 5.8101 | 0.121222 | 1.000000 | no |  |
| Macro F1 | GK RS1-2 | 8 | 0 | 1.8846 | 0.596697 | 1.000000 | no |  |
| Macro F1 | GK RS1-3 | 8 | 0 | 5.0921 | 0.165176 | 1.000000 | no |  |
| Macro F1 | GK RS1-5 | 8 | 0 | 2.1081 | 0.550274 | 1.000000 | no |  |
| Macro F1 | DEF RS1 | 10 | 0 | 5.2800 | 0.152405 | 1.000000 | no |  |
| Macro F1 | DEF RS1-2 | 10 | 0 | 4.3200 | 0.228919 | 1.000000 | no |  |
| Macro F1 | DEF RS1-3 | 10 | 0 | 3.7200 | 0.293330 | 1.000000 | no |  |
| Macro F1 | DEF RS1-5 | 10 | 0 | 0.9600 | 0.810929 | 1.000000 | no |  |
| Macro F1 | MID RS1 | 10 | 0 | 7.5600 | 0.056037 | 0.784513 | no |  |
| Macro F1 | MID RS1-2 | 10 | 0 | 2.2800 | 0.516363 | 1.000000 | no |  |
| Macro F1 | MID RS1-3 | 10 | 0 | 2.1122 | 0.549440 | 1.000000 | no |  |
| Macro F1 | MID RS1-5 | 10 | 0 | 1.5600 | 0.668493 | 1.000000 | no |  |
| Macro F1 | FWD RS1 | 10 | 0 | 8.4000 | 0.038429 | 0.614869 | no |  |
| Macro F1 | FWD RS1-2 | 10 | 0 | 8.1600 | 0.042818 | 0.642273 | no |  |
| Macro F1 | FWD RS1-3 | 10 | 0 | 1.0102 | 0.798783 | 1.000000 | no |  |
| Macro F1 | FWD RS1-5 | 10 | 0 | 4.9200 | 0.177750 | 1.000000 | no |  |

*Source: `04_raw_E11_E18/e18_freeze/results/tables/TABLE_I_statistical_comparison.csv`*
*(32 rows; zero rows dropped; all 32 computable; one significant after correction).*

### G.2 All 32 Friedman tests, NORMALIZED representation

| Metric family | Dataset | Blocks | Friedman χ² | p | Holm-adjusted p | Significant |
|---|---|---:|---:|---:|---:|:-:|
| Macro ROC AUC | GK RS1 | 8 | 9.4500 | 0.023869 | 0.358039 | no |
| Macro ROC AUC | GK RS1-2 | 8 | 1.0500 | 0.789156 | 1.000000 | no |
| Macro ROC AUC | GK RS1-3 | 8 | 3.1500 | 0.369071 | 1.000000 | no |
| Macro ROC AUC | GK RS1-5 | 8 | 3.0759 | 0.380063 | 1.000000 | no |
| Macro ROC AUC | DEF RS1 | 10 | 1.5600 | 0.668493 | 1.000000 | no |
| Macro ROC AUC | DEF RS1-2 | 10 | 5.6400 | 0.130501 | 1.000000 | no |
| Macro ROC AUC | DEF RS1-3 | 10 | 2.4000 | 0.493635 | 1.000000 | no |
| Macro ROC AUC | DEF RS1-5 | 10 | 4.5600 | 0.207000 | 1.000000 | no |
| Macro ROC AUC | MID RS1 | 10 | 5.1600 | 0.160449 | 1.000000 | no |
| Macro ROC AUC | MID RS1-2 | 10 | 1.2000 | 0.753004 | 1.000000 | no |
| Macro ROC AUC | MID RS1-3 | 10 | 2.5200 | 0.471687 | 1.000000 | no |
| Macro ROC AUC | MID RS1-5 | 10 | 2.1600 | 0.539870 | 1.000000 | no |
| Macro ROC AUC | FWD RS1 | 10 | 1.9200 | 0.589176 | 1.000000 | no |
| Macro ROC AUC | FWD RS1-2 | 10 | 7.2000 | 0.065789 | 0.921047 | no |
| Macro ROC AUC | FWD RS1-3 | 10 | 10.2000 | 0.016940 | 0.271046 | no |
| Macro ROC AUC | FWD RS1-5 | 10 | 4.4400 | 0.217705 | 1.000000 | no |
| Macro F1 | GK RS1 | 8 | 1.6538 | 0.647243 | 1.000000 | no |
| Macro F1 | GK RS1-2 | 8 | 3.3158 | 0.345451 | 1.000000 | no |
| Macro F1 | GK RS1-3 | 8 | 2.2208 | 0.527867 | 1.000000 | no |
| Macro F1 | GK RS1-5 | 8 | 2.6800 | 0.443637 | 1.000000 | no |
| Macro F1 | DEF RS1 | 10 | 0.8400 | 0.839878 | 1.000000 | no |
| Macro F1 | DEF RS1-2 | 10 | 1.2000 | 0.753004 | 1.000000 | no |
| Macro F1 | DEF RS1-3 | 10 | 5.5455 | 0.135945 | 1.000000 | no |
| Macro F1 | DEF RS1-5 | 10 | 3.2400 | 0.356081 | 1.000000 | no |
| Macro F1 | MID RS1 | 10 | 3.8400 | 0.279268 | 1.000000 | no |
| Macro F1 | MID RS1-2 | 10 | 0.6000 | 0.896432 | 1.000000 | no |
| Macro F1 | MID RS1-3 | 10 | 1.0000 | 0.801252 | 1.000000 | no |
| Macro F1 | MID RS1-5 | 10 | 1.4400 | 0.696186 | 1.000000 | no |
| Macro F1 | FWD RS1 | 10 | 1.4400 | 0.696186 | 1.000000 | no |
| Macro F1 | FWD RS1-2 | 10 | 6.6000 | 0.085801 | 1.000000 | no |
| Macro F1 | FWD RS1-3 | 10 | 10.5758 | 0.014256 | 0.228091 | no |
| Macro F1 | FWD RS1-5 | 10 | 2.4000 | 0.493635 | 1.000000 | no |

*Source: the NORMALIZED arm's `TABLE_I_statistical_comparison.csv` (32 rows; none*
*significant after correction, so no post-hoc test was run in this representation). The*
*smallest Holm-adjusted p-value in this representation is 0.2281, for macro F1 on the*
*forwards three-season dataset.*

### G.3 The one post-hoc test in the study

The only omnibus test surviving Holm correction anywhere in the study is macro ROC AUC on
the forwards three-season dataset in the original representation: Friedman χ² = 17.1600,
p = 0.00065516, Holm-adjusted p = 0.01048256. Mean fold ranks were Random Forest 1.2,
XGBoost 2.3, the multilayer perceptron 3.2 and Logistic Regression 3.3.

| Pair | Nemenyi p | Separated at the 0.10 level |
|---|---:|:-:|
| Random Forest against Logistic Regression | 0.001570 | yes |
| Random Forest against Multilayer Perceptron | 0.002989 | yes |
| Random Forest against XGBoost | 0.2257 | no |

*Source: `e18_freeze/results/tables/TABLE_I_statistical_comparison.csv` and the single*
*critical-difference diagram `I_critical_difference_roc_auc_FWD_RS1_3.png`.*

Effect sizes for the Friedman and Nemenyi procedures were not computed; the χ² statistic,
both p-values and the mean fold ranks are reported in their place. A non-significant omnibus
test does not establish that the algorithms perform equivalently.

---

## Appendix H — Paired comparison of the two data representations

Every difference is defined as NORMALIZED minus RAW, so a positive value favours the
context-adjusted representation. The comparison is paired on an identical cohort of 2,101
players, an identical label set, an identical 1,680/421 split, identical outer folds and
inner splits, identical search spaces and tuning rules, and identical metric definitions.
The pre-registered interpretation label for the result is `mixed / partial evidence`.

### H.1 Difference summaries by grouping

| Comparison set | Metric | Grouping | Group | n | Mean Δ | Median Δ | SD | Min | Max | Positive |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 64 matched cells | Macro ROC AUC | ALL | ALL | 64 | -0.0026 | +0.0018 | 0.0300 | -0.0622 | +0.0905 | 33 of 64 |
| 64 matched cells | Macro ROC AUC | position | GK | 16 | -0.0021 | +0.0073 | 0.0389 | -0.0592 | +0.0905 | 9 of 16 |
| 64 matched cells | Macro ROC AUC | position | DEF | 16 | +0.0064 | +0.0062 | 0.0225 | -0.0519 | +0.0459 | 13 of 16 |
| 64 matched cells | Macro ROC AUC | position | MID | 16 | -0.0075 | -0.0049 | 0.0264 | -0.0622 | +0.0412 | 6 of 16 |
| 64 matched cells | Macro ROC AUC | position | FWD | 16 | -0.0073 | -0.0104 | 0.0306 | -0.0568 | +0.0848 | 5 of 16 |
| 64 matched cells | Macro ROC AUC | horizon | RS1 | 16 | -0.0040 | +0.0002 | 0.0313 | -0.0519 | +0.0905 | 8 of 16 |
| 64 matched cells | Macro ROC AUC | horizon | RS1-2 | 16 | -0.0047 | -0.0095 | 0.0373 | -0.0622 | +0.0848 | 7 of 16 |
| 64 matched cells | Macro ROC AUC | horizon | RS1-3 | 16 | +0.0016 | +0.0050 | 0.0282 | -0.0568 | +0.0459 | 10 of 16 |
| 64 matched cells | Macro ROC AUC | horizon | RS1-5 | 16 | -0.0034 | +0.0008 | 0.0245 | -0.0592 | +0.0412 | 8 of 16 |
| 64 matched cells | Macro ROC AUC | algorithm | LOGREG | 16 | +0.0007 | +0.0014 | 0.0349 | -0.0592 | +0.0905 | 8 of 16 |
| 64 matched cells | Macro ROC AUC | algorithm | RF | 16 | -0.0041 | -0.0016 | 0.0239 | -0.0519 | +0.0246 | 8 of 16 |
| 64 matched cells | Macro ROC AUC | algorithm | XGB | 16 | +0.0051 | +0.0061 | 0.0321 | -0.0622 | +0.0848 | 10 of 16 |
| 64 matched cells | Macro ROC AUC | algorithm | MLP | 16 | -0.0122 | -0.0127 | 0.0282 | -0.0568 | +0.0412 | 7 of 16 |
| 64 matched cells | Macro ROC AUC | position x horizon | GK RS1 | 4 | +0.0166 | +0.0073 | 0.0539 | -0.0388 | +0.0905 | 3 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | GK RS1-2 | 4 | -0.0327 | -0.0339 | 0.0145 | -0.0454 | -0.0176 | 0 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | GK RS1-3 | 4 | +0.0240 | +0.0190 | 0.0135 | +0.0142 | +0.0437 | 4 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | GK RS1-5 | 4 | -0.0163 | -0.0124 | 0.0369 | -0.0592 | +0.0187 | 2 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | DEF RS1 | 4 | -0.0134 | -0.0030 | 0.0264 | -0.0519 | +0.0043 | 2 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | DEF RS1-2 | 4 | +0.0231 | +0.0258 | 0.0066 | +0.0134 | +0.0274 | 4 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | DEF RS1-3 | 4 | +0.0142 | +0.0050 | 0.0213 | +0.0006 | +0.0459 | 4 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | DEF RS1-5 | 4 | +0.0017 | +0.0077 | 0.0182 | -0.0248 | +0.0162 | 3 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | MID RS1 | 4 | -0.0109 | -0.0101 | 0.0185 | -0.0298 | +0.0065 | 2 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | MID RS1-2 | 4 | -0.0146 | -0.0095 | 0.0354 | -0.0622 | +0.0227 | 1 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | MID RS1-3 | 4 | -0.0153 | -0.0215 | 0.0288 | -0.0396 | +0.0216 | 1 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | MID RS1-5 | 4 | +0.0108 | +0.0034 | 0.0215 | -0.0048 | +0.0412 | 2 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | FWD RS1 | 4 | -0.0081 | -0.0061 | 0.0135 | -0.0261 | +0.0057 | 1 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | FWD RS1-2 | 4 | +0.0053 | -0.0152 | 0.0557 | -0.0333 | +0.0848 | 2 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | FWD RS1-3 | 4 | -0.0163 | -0.0081 | 0.0287 | -0.0568 | +0.0075 | 1 of 4 |
| 64 matched cells | Macro ROC AUC | position x horizon | FWD RS1-5 | 4 | -0.0100 | -0.0129 | 0.0159 | -0.0260 | +0.0119 | 1 of 4 |
| 64 matched cells | Macro Average Precision | ALL | ALL | 64 | +0.0034 | +0.0003 | 0.0339 | -0.0700 | +0.1011 | 32 of 64 |
| 64 matched cells | Macro Average Precision | position | GK | 16 | +0.0159 | +0.0112 | 0.0447 | -0.0432 | +0.1011 | 10 of 16 |
| 64 matched cells | Macro Average Precision | position | DEF | 16 | +0.0128 | +0.0101 | 0.0220 | -0.0238 | +0.0606 | 11 of 16 |
| 64 matched cells | Macro Average Precision | position | MID | 16 | +0.0056 | +0.0017 | 0.0246 | -0.0248 | +0.0695 | 8 of 16 |
| 64 matched cells | Macro Average Precision | position | FWD | 16 | -0.0208 | -0.0193 | 0.0293 | -0.0700 | +0.0296 | 3 of 16 |
| 64 matched cells | Macro Average Precision | horizon | RS1 | 16 | +0.0072 | +0.0026 | 0.0454 | -0.0700 | +0.1011 | 8 of 16 |
| 64 matched cells | Macro Average Precision | horizon | RS1-2 | 16 | -0.0069 | -0.0084 | 0.0161 | -0.0360 | +0.0222 | 6 of 16 |
| 64 matched cells | Macro Average Precision | horizon | RS1-3 | 16 | +0.0096 | +0.0130 | 0.0293 | -0.0353 | +0.0606 | 9 of 16 |
| 64 matched cells | Macro Average Precision | horizon | RS1-5 | 16 | +0.0037 | +0.0081 | 0.0385 | -0.0502 | +0.0695 | 9 of 16 |
| 64 matched cells | Macro Average Precision | algorithm | LOGREG | 16 | -0.0077 | -0.0095 | 0.0304 | -0.0700 | +0.0475 | 6 of 16 |
| 64 matched cells | Macro Average Precision | algorithm | RF | 16 | -0.0040 | -0.0043 | 0.0321 | -0.0695 | +0.0635 | 6 of 16 |
| 64 matched cells | Macro Average Precision | algorithm | XGB | 16 | +0.0156 | +0.0097 | 0.0346 | -0.0364 | +0.1011 | 11 of 16 |
| 64 matched cells | Macro Average Precision | algorithm | MLP | 16 | +0.0097 | +0.0077 | 0.0359 | -0.0416 | +0.0925 | 9 of 16 |
| 64 matched cells | Macro Average Precision | position x horizon | GK RS1 | 4 | +0.0631 | +0.0691 | 0.0413 | +0.0132 | +0.1011 | 4 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | GK RS1-2 | 4 | -0.0187 | -0.0198 | 0.0151 | -0.0360 | +0.0008 | 1 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | GK RS1-3 | 4 | +0.0186 | +0.0247 | 0.0307 | -0.0226 | +0.0475 | 3 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | GK RS1-5 | 4 | +0.0008 | -0.0085 | 0.0471 | -0.0432 | +0.0635 | 2 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | DEF RS1 | 4 | -0.0047 | -0.0075 | 0.0076 | -0.0102 | +0.0064 | 1 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | DEF RS1-2 | 4 | +0.0044 | +0.0095 | 0.0197 | -0.0238 | +0.0222 | 3 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | DEF RS1-3 | 4 | +0.0304 | +0.0334 | 0.0285 | -0.0059 | +0.0606 | 3 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | DEF RS1-5 | 4 | +0.0212 | +0.0186 | 0.0121 | +0.0102 | +0.0374 | 4 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | MID RS1 | 4 | +0.0010 | +0.0026 | 0.0107 | -0.0133 | +0.0120 | 2 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | MID RS1-2 | 4 | -0.0102 | -0.0097 | 0.0116 | -0.0248 | +0.0034 | 1 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | MID RS1-3 | 4 | +0.0018 | -0.0002 | 0.0171 | -0.0134 | +0.0208 | 2 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | MID RS1-5 | 4 | +0.0298 | +0.0290 | 0.0365 | -0.0084 | +0.0695 | 3 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | FWD RS1 | 4 | -0.0304 | -0.0362 | 0.0465 | -0.0700 | +0.0207 | 1 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | FWD RS1-2 | 4 | -0.0032 | -0.0054 | 0.0128 | -0.0162 | +0.0140 | 1 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | FWD RS1-3 | 4 | -0.0125 | -0.0222 | 0.0289 | -0.0353 | +0.0296 | 1 of 4 |
| 64 matched cells | Macro Average Precision | position x horizon | FWD RS1-5 | 4 | -0.0369 | -0.0390 | 0.0130 | -0.0502 | -0.0195 | 0 of 4 |
| 16 overall-horizon cells | Position-stratified Macro ROC AUC | ALL | ALL | 16 | -0.0020 | +0.0015 | 0.0131 | -0.0349 | +0.0191 | 9 of 16 |
| 16 overall-horizon cells | Position-stratified Macro ROC AUC | horizon | RS1 | 4 | -0.0105 | -0.0058 | 0.0169 | -0.0349 | +0.0043 | 1 of 4 |
| 16 overall-horizon cells | Position-stratified Macro ROC AUC | horizon | RS1-2 | 4 | +0.0038 | +0.0050 | 0.0058 | -0.0041 | +0.0090 | 3 of 4 |
| 16 overall-horizon cells | Position-stratified Macro ROC AUC | horizon | RS1-3 | 4 | -0.0030 | -0.0027 | 0.0191 | -0.0259 | +0.0191 | 2 of 4 |
| 16 overall-horizon cells | Position-stratified Macro ROC AUC | horizon | RS1-5 | 4 | +0.0016 | +0.0015 | 0.0038 | -0.0028 | +0.0064 | 3 of 4 |
| 16 overall-horizon cells | Position-stratified Macro ROC AUC | algorithm | LOGREG | 4 | -0.0012 | -0.0010 | 0.0072 | -0.0092 | +0.0064 | 2 of 4 |
| 16 overall-horizon cells | Position-stratified Macro ROC AUC | algorithm | RF | 4 | -0.0062 | +0.0006 | 0.0197 | -0.0349 | +0.0090 | 2 of 4 |
| 16 overall-horizon cells | Position-stratified Macro ROC AUC | algorithm | XGB | 4 | +0.0054 | +0.0044 | 0.0107 | -0.0064 | +0.0191 | 3 of 4 |
| 16 overall-horizon cells | Position-stratified Macro ROC AUC | algorithm | MLP | 4 | -0.0062 | -0.0015 | 0.0136 | -0.0259 | +0.0043 | 2 of 4 |
| 16 overall-horizon cells | Position-stratified Macro AP | ALL | ALL | 16 | +0.0023 | -0.0006 | 0.0124 | -0.0130 | +0.0276 | 8 of 16 |
| 16 overall-horizon cells | Position-stratified Macro AP | horizon | RS1 | 4 | +0.0016 | -0.0010 | 0.0172 | -0.0130 | +0.0216 | 2 of 4 |
| 16 overall-horizon cells | Position-stratified Macro AP | horizon | RS1-2 | 4 | -0.0047 | -0.0050 | 0.0063 | -0.0114 | +0.0027 | 1 of 4 |
| 16 overall-horizon cells | Position-stratified Macro AP | horizon | RS1-3 | 4 | +0.0076 | +0.0051 | 0.0164 | -0.0074 | +0.0276 | 2 of 4 |
| 16 overall-horizon cells | Position-stratified Macro AP | horizon | RS1-5 | 4 | +0.0048 | +0.0046 | 0.0075 | -0.0033 | +0.0135 | 3 of 4 |
| 16 overall-horizon cells | Position-stratified Macro AP | algorithm | LOGREG | 4 | -0.0071 | -0.0061 | 0.0044 | -0.0130 | -0.0033 | 0 of 4 |
| 16 overall-horizon cells | Position-stratified Macro AP | algorithm | RF | 4 | -0.0052 | -0.0047 | 0.0059 | -0.0125 | +0.0009 | 1 of 4 |
| 16 overall-horizon cells | Position-stratified Macro AP | algorithm | XGB | 4 | +0.0122 | +0.0093 | 0.0107 | +0.0027 | +0.0276 | 4 of 4 |
| 16 overall-horizon cells | Position-stratified Macro AP | algorithm | MLP | 4 | +0.0095 | +0.0139 | 0.0144 | -0.0114 | +0.0216 | 3 of 4 |
| 16 overall-horizon cells | Pooled Macro F1 (secondary) | ALL | ALL | 16 | -0.0057 | -0.0037 | 0.0351 | -0.1033 | +0.0556 | 4 of 16 |
| 16 overall-horizon cells | Pooled Macro F1 (secondary) | horizon | RS1 | 4 | -0.0077 | -0.0085 | 0.0160 | -0.0254 | +0.0117 | 1 of 4 |
| 16 overall-horizon cells | Pooled Macro F1 (secondary) | horizon | RS1-2 | 4 | +0.0146 | +0.0061 | 0.0257 | -0.0045 | +0.0508 | 2 of 4 |
| 16 overall-horizon cells | Pooled Macro F1 (secondary) | horizon | RS1-3 | 4 | -0.0151 | -0.0163 | 0.0106 | -0.0266 | -0.0010 | 0 of 4 |
| 16 overall-horizon cells | Pooled Macro F1 (secondary) | horizon | RS1-5 | 4 | -0.0147 | -0.0055 | 0.0659 | -0.1033 | +0.0556 | 1 of 4 |
| 16 overall-horizon cells | Pooled Macro F1 (secondary) | algorithm | LOGREG | 4 | -0.0003 | +0.0007 | 0.0161 | -0.0177 | +0.0150 | 2 of 4 |
| 16 overall-horizon cells | Pooled Macro F1 (secondary) | algorithm | RF | 4 | -0.0261 | -0.0260 | 0.0629 | -0.1033 | +0.0508 | 1 of 4 |
| 16 overall-horizon cells | Pooled Macro F1 (secondary) | algorithm | XGB | 4 | +0.0092 | -0.0019 | 0.0315 | -0.0148 | +0.0556 | 1 of 4 |
| 16 overall-horizon cells | Pooled Macro F1 (secondary) | algorithm | MLP | 4 | -0.0056 | -0.0034 | 0.0064 | -0.0149 | -0.0008 | 0 of 4 |

*Source: `TABLE_J3_delta_summaries.csv`.*

### H.2 Agreement of the two primary metrics at the aggregate level

| Window | Algorithm | Δ macro ROC AUC | Δ macro AP | Agreement |
|---|---|---:|---:|---|
| RS1 | LogReg | -0.0051 | -0.0130 | both favour RAW |
| RS1 | RF | -0.0349 | -0.0125 | both favour RAW |
| RS1 | XGB | -0.0064 | +0.0104 | co-primary metrics disagree |
| RS1 | MLP | +0.0043 | +0.0216 | both favour NORMALIZED |
| RS1-2 | LogReg | +0.0031 | -0.0080 | co-primary metrics disagree |
| RS1-2 | RF | +0.0090 | -0.0020 | co-primary metrics disagree |
| RS1-2 | XGB | +0.0070 | +0.0027 | both favour NORMALIZED |
| RS1-2 | MLP | -0.0041 | -0.0114 | both favour RAW |
| RS1-3 | LogReg | -0.0092 | -0.0042 | both favour RAW |
| RS1-3 | RF | +0.0039 | -0.0074 | co-primary metrics disagree |
| RS1-3 | XGB | +0.0191 | +0.0276 | both favour NORMALIZED |
| RS1-3 | MLP | -0.0259 | +0.0143 | co-primary metrics disagree |
| RS1-5 | LogReg | +0.0064 | -0.0033 | co-primary metrics disagree |
| RS1-5 | RF | -0.0028 | +0.0009 | co-primary metrics disagree |
| RS1-5 | XGB | +0.0018 | +0.0083 | both favour NORMALIZED |
| RS1-5 | MLP | +0.0011 | +0.0135 | both favour NORMALIZED |

*Source: `TABLE_J4b_coprimary_agreement_overall.csv`. The two primary metrics disagree in 7*
*of 16 aggregate comparisons and in 17 of 64 model-level comparisons.*

### H.3 Direction consistency across the four algorithms

| Metric | Window | Signs by algorithm | Positive | Negative | All four agree | Mean Δ |
|---|---|---|---:|---:|:-:|---:|
| roc_auc_strat | RS1 | LOGREG:- RF:- XGB:- MLP:+ | 1 | 3 | **no** | -0.0105 |
| roc_auc_strat | RS1-2 | LOGREG:+ RF:+ XGB:+ MLP:- | 3 | 1 | **no** | +0.0038 |
| roc_auc_strat | RS1-3 | LOGREG:- RF:+ XGB:+ MLP:- | 2 | 2 | **no** | -0.0030 |
| roc_auc_strat | RS1-5 | LOGREG:+ RF:- XGB:+ MLP:+ | 3 | 1 | **no** | +0.0016 |
| average_precision_strat | RS1 | LOGREG:- RF:- XGB:+ MLP:+ | 2 | 2 | **no** | +0.0016 |
| average_precision_strat | RS1-2 | LOGREG:- RF:- XGB:+ MLP:- | 1 | 3 | **no** | -0.0047 |
| average_precision_strat | RS1-3 | LOGREG:- RF:- XGB:+ MLP:+ | 2 | 2 | **no** | +0.0076 |
| average_precision_strat | RS1-5 | LOGREG:- RF:+ XGB:+ MLP:+ | 3 | 1 | **no** | +0.0048 |
| roc_auc (16 cells per horizon) | RS1 | n/a - 4 positions x 4 algorithms | 8 | 8 | **no** | -0.0040 |
| roc_auc (16 cells per horizon) | RS1-2 | n/a - 4 positions x 4 algorithms | 7 | 9 | **no** | -0.0047 |
| roc_auc (16 cells per horizon) | RS1-3 | n/a - 4 positions x 4 algorithms | 10 | 6 | **no** | +0.0016 |
| roc_auc (16 cells per horizon) | RS1-5 | n/a - 4 positions x 4 algorithms | 8 | 8 | **no** | -0.0034 |
| average_precision (16 cells per horizon) | RS1 | n/a - 4 positions x 4 algorithms | 8 | 8 | **no** | +0.0072 |
| average_precision (16 cells per horizon) | RS1-2 | n/a - 4 positions x 4 algorithms | 6 | 10 | **no** | -0.0069 |
| average_precision (16 cells per horizon) | RS1-3 | n/a - 4 positions x 4 algorithms | 9 | 7 | **no** | +0.0096 |
| average_precision (16 cells per horizon) | RS1-5 | n/a - 4 positions x 4 algorithms | 9 | 7 | **no** | +0.0037 |

*Source: `TABLE_J5_direction_consistency.csv`. No window shows four-way algorithm agreement*
*on either primary metric.*

### H.4 Cross-validation differences and their agreement with the held-out differences

| Dataset | Algorithm | Δ CV ROC AUC | Δ test ROC AUC | Signs agree | Δ CV AP | Δ test AP | Signs agree |
|---|---|---:|---:|:-:|---:|---:|:-:|
| GK RS1 | LogReg | +0.0057 | +0.0905 | yes | -0.0174 | +0.0132 | no |
| GK RS1 | RF | -0.0079 | +0.0081 | no | -0.0168 | +0.0456 | no |
| GK RS1 | XGB | +0.0322 | +0.0066 | yes | +0.0013 | +0.1011 | yes |
| GK RS1 | MLP | +0.0026 | -0.0388 | no | -0.0313 | +0.0925 | no |
| GK RS1-2 | LogReg | +0.0399 | -0.0454 | no | +0.0227 | -0.0360 | no |
| GK RS1-2 | RF | +0.0798 | -0.0230 | no | +0.0538 | -0.0206 | no |
| GK RS1-2 | XGB | -0.0403 | -0.0176 | yes | -0.0080 | +0.0008 | no |
| GK RS1-2 | MLP | +0.0260 | -0.0447 | no | +0.0228 | -0.0190 | no |
| GK RS1-3 | LogReg | -0.0200 | +0.0437 | no | +0.0139 | +0.0475 | yes |
| GK RS1-3 | RF | -0.0185 | +0.0220 | no | +0.0041 | -0.0226 | no |
| GK RS1-3 | XGB | +0.0633 | +0.0160 | yes | +0.0620 | +0.0352 | yes |
| GK RS1-3 | MLP | -0.0027 | +0.0142 | no | +0.0069 | +0.0142 | yes |
| GK RS1-5 | LogReg | -0.0114 | -0.0592 | yes | -0.0155 | -0.0432 | yes |
| GK RS1-5 | RF | -0.0098 | +0.0187 | no | +0.0003 | +0.0635 | yes |
| GK RS1-5 | XGB | +0.0019 | +0.0099 | yes | -0.0025 | +0.0092 | no |
| GK RS1-5 | MLP | +0.0203 | -0.0347 | no | +0.0652 | -0.0262 | no |
| DEF RS1 | LogReg | -0.0006 | +0.0032 | no | -0.0041 | -0.0102 | yes |
| DEF RS1 | RF | +0.0062 | -0.0519 | no | -0.0017 | -0.0085 | yes |
| DEF RS1 | XGB | -0.0049 | -0.0093 | yes | +0.0011 | +0.0064 | yes |
| DEF RS1 | MLP | -0.0070 | +0.0043 | no | -0.0001 | -0.0066 | yes |
| DEF RS1-2 | LogReg | +0.0044 | +0.0134 | yes | -0.0420 | +0.0091 | no |
| DEF RS1-2 | RF | -0.0364 | +0.0246 | no | -0.0110 | +0.0100 | no |
| DEF RS1-2 | XGB | -0.0278 | +0.0270 | no | -0.0308 | +0.0222 | no |
| DEF RS1-2 | MLP | +0.0173 | +0.0274 | yes | +0.0008 | -0.0238 | no |
| DEF RS1-3 | LogReg | +0.0123 | +0.0068 | yes | -0.0048 | +0.0236 | no |
| DEF RS1-3 | RF | -0.0144 | +0.0006 | no | -0.0005 | -0.0059 | yes |
| DEF RS1-3 | XGB | +0.0022 | +0.0459 | yes | +0.0341 | +0.0606 | yes |
| DEF RS1-3 | MLP | -0.0049 | +0.0033 | no | +0.0062 | +0.0431 | yes |
| DEF RS1-5 | LogReg | -0.0046 | +0.0162 | no | +0.0309 | +0.0374 | yes |
| DEF RS1-5 | RF | +0.0003 | +0.0099 | yes | +0.0220 | +0.0141 | yes |
| DEF RS1-5 | XGB | -0.0012 | +0.0055 | no | +0.0031 | +0.0102 | yes |
| DEF RS1-5 | MLP | +0.0027 | -0.0248 | no | -0.0143 | +0.0232 | no |
| MID RS1 | LogReg | +0.0024 | -0.0236 | no | -0.0058 | +0.0052 | no |
| MID RS1 | RF | +0.0227 | -0.0298 | no | +0.0261 | -0.0001 | no |
| MID RS1 | XGB | +0.0051 | +0.0033 | yes | +0.0063 | -0.0133 | no |
| MID RS1 | MLP | -0.0062 | +0.0065 | no | -0.0008 | +0.0120 | no |
| MID RS1-2 | LogReg | +0.0134 | -0.0050 | no | +0.0208 | -0.0088 | no |
| MID RS1-2 | RF | -0.0138 | +0.0227 | no | -0.0039 | -0.0106 | yes |
| MID RS1-2 | XGB | +0.0146 | -0.0622 | no | +0.0343 | -0.0248 | no |
| MID RS1-2 | MLP | +0.0407 | -0.0141 | no | +0.0314 | +0.0034 | yes |
| MID RS1-3 | LogReg | +0.0059 | -0.0366 | no | +0.0077 | -0.0120 | no |
| MID RS1-3 | RF | -0.0111 | +0.0216 | no | -0.0017 | +0.0117 | no |
| MID RS1-3 | XGB | +0.0043 | -0.0064 | no | +0.0190 | -0.0134 | no |
| MID RS1-3 | MLP | +0.0271 | -0.0396 | no | +0.0324 | +0.0208 | yes |
| MID RS1-5 | LogReg | +0.0086 | -0.0048 | no | +0.0069 | -0.0084 | no |
| MID RS1-5 | RF | -0.0026 | -0.0039 | yes | -0.0290 | +0.0070 | no |
| MID RS1-5 | XGB | -0.0249 | +0.0108 | no | -0.0584 | +0.0509 | no |
| MID RS1-5 | MLP | +0.0099 | +0.0412 | yes | +0.0275 | +0.0695 | yes |
| FWD RS1 | LogReg | +0.0052 | -0.0027 | no | +0.0004 | -0.0700 | no |
| FWD RS1 | RF | +0.0017 | -0.0095 | no | +0.0032 | -0.0695 | no |
| FWD RS1 | XGB | -0.0046 | -0.0261 | yes | -0.0167 | -0.0028 | yes |
| FWD RS1 | MLP | -0.0047 | +0.0057 | no | -0.0235 | +0.0207 | no |
| FWD RS1-2 | LogReg | +0.0173 | +0.0029 | yes | +0.0031 | -0.0162 | no |
| FWD RS1-2 | RF | +0.0107 | -0.0333 | no | +0.0055 | -0.0027 | no |
| FWD RS1-2 | XGB | -0.0242 | +0.0848 | no | +0.0127 | +0.0140 | yes |
| FWD RS1-2 | MLP | -0.0042 | -0.0332 | yes | +0.0285 | -0.0081 | no |
| FWD RS1-3 | LogReg | +0.0085 | -0.0002 | no | -0.0100 | -0.0353 | yes |
| FWD RS1-3 | RF | -0.0051 | -0.0159 | yes | -0.0108 | -0.0253 | yes |
| FWD RS1-3 | XGB | +0.0094 | +0.0075 | yes | -0.0154 | +0.0296 | no |
| FWD RS1-3 | MLP | +0.0356 | -0.0568 | no | -0.0087 | -0.0191 | yes |
| FWD RS1-5 | LogReg | +0.0081 | +0.0119 | yes | +0.0121 | -0.0195 | no |
| FWD RS1-5 | RF | +0.0037 | -0.0260 | no | +0.0083 | -0.0502 | no |
| FWD RS1-5 | XGB | +0.0052 | -0.0144 | no | +0.0098 | -0.0364 | no |
| FWD RS1-5 | MLP | -0.0332 | -0.0113 | yes | -0.0457 | -0.0416 | yes |

*Sources: `TABLE_J6_cv_comparison.csv`, `TABLE_J7_cv_vs_test_agreement.csv`.*

Across the 64 models the cross-validation differences average +0.0036 on macro ROC AUC
(37 of 64 positive) and +0.0034 on macro average precision (36 of 64 positive), whereas the
held-out differences average -0.0026 and +0.0034. The sign of the difference agrees between
the two evaluation stages in only 22 of 64 comparisons on ROC AUC and 26 of 64 on average
precision. An improvement observed in cross-validation therefore does not carry over to the
held-out evaluation.

### H.5 Per-class differences, summary

| Metric and class | n | Mean Δ | Median Δ | Min | Max | Positive |
|---|---:|---:|---:|---:|---:|---:|
| roc_auc (Regular) | 64 | -0.0063 | -0.0048 | -0.0741 | +0.0565 | 26 of 64 |
| roc_auc (Elite) | 64 | +0.0035 | +0.0034 | -0.0920 | +0.0774 | 35 of 64 |
| roc_auc (Superstar) | 64 | -0.0051 | -0.0064 | -0.1794 | +0.3600 | 24 of 64 |
| average_precision (Regular) | 64 | -0.0036 | -0.0013 | -0.0619 | +0.0384 | 28 of 64 |
| average_precision (Elite) | 64 | -0.0023 | -0.0096 | -0.0893 | +0.1591 | 27 of 64 |
| average_precision (Superstar) | 64 | +0.0161 | +0.0060 | -0.2028 | +0.3519 | 35 of 64 |
| f1 (Regular) | 64 | -0.0054 | +0.0000 | -0.1048 | +0.0751 | 30 of 64 |
| f1 (Elite) | 64 | -0.0090 | -0.0044 | -0.1933 | +0.2747 | 31 of 64 |
| f1 (Superstar) | 64 | +0.0123 | +0.0000 | -0.4000 | +0.5000 | 23 of 64 |
| precision (Regular) | 64 | -0.0113 | -0.0042 | -0.1190 | +0.0556 | 28 of 64 |
| precision (Elite) | 64 | -0.0066 | +0.0050 | -0.2286 | +0.2619 | 33 of 64 |
| precision (Superstar) | 64 | +0.0362 | +0.0000 | -0.3714 | +0.6667 | 24 of 64 |
| recall (Regular) | 64 | -0.0006 | +0.0000 | -0.1765 | +0.1765 | 26 of 64 |
| recall (Elite) | 64 | -0.0116 | +0.0000 | -0.1852 | +0.2857 | 23 of 64 |
| recall (Superstar) | 64 | -0.0013 | +0.0000 | -0.5000 | +0.5000 | 12 of 64 |

*Source: `TABLE_J9b_perclass_delta_summaries.csv`. Every Superstar figure in this table rests*
*on two to five held-out positive cases per model; the wide ranges are the signature of*
*single-case movements, not of a stable representation effect.*

### H.6 Final feature-set overlap, by dataset

| Dataset | Selected, RAW | Selected, NORM | Intersection | RAW only | NORM only | Jaccard |
|---|---:|---:|---:|---|---|---:|
| GK RS1 | 17 | 18 | 16 | Save rate, % | Accurate short / medium passes, %, Prevented goals per 90 | 0.8421 |
| GK RS1-2 | 22 | 25 | 22 | -- | Accurate short / medium passes, %, Passes per 90, xG against per 90 | 0.8800 |
| GK RS1-3 | 23 | 25 | 23 | -- | Accurate short / medium passes, %, Passes per 90 | 0.9200 |
| GK RS1-5 | 25 | 26 | 25 | -- | Aerial duels won, % | 0.9615 |
| DEF RS1 | 26 | 26 | 26 | -- | -- | 1.0000 |
| DEF RS1-2 | 30 | 32 | 29 | xA per 90 | Accurate crosses, %, Progressive runs per 90, Touches in box per 90 | 0.8788 |
| DEF RS1-3 | 36 | 36 | 36 | -- | -- | 1.0000 |
| DEF RS1-5 | 39 | 38 | 38 | Crosses per 90 | -- | 0.9744 |
| MID RS1 | 23 | 23 | 23 | -- | -- | 1.0000 |
| MID RS1-2 | 35 | 35 | 35 | -- | -- | 1.0000 |
| MID RS1-3 | 38 | 38 | 38 | -- | -- | 1.0000 |
| MID RS1-5 | 38 | 39 | 38 | -- | Defensive duels won, % | 0.9744 |
| FWD RS1 | 29 | 29 | 29 | -- | -- | 1.0000 |
| FWD RS1-2 | 33 | 33 | 33 | -- | -- | 1.0000 |
| FWD RS1-3 | 35 | 35 | 35 | -- | -- | 1.0000 |
| FWD RS1-5 | 35 | 36 | 35 | -- | xG per 90 | 0.9722 |

*Source: `TABLE_J11_feature_set_overlap.csv`. Mean Jaccard 0.9627; minimum 0.8421 on the*
*goalkeeper one-season dataset; identical sets in 8 of 16 datasets; 484 selections in the*
*original representation against 494 in the context-adjusted one; three features selected*
*only in the original representation and thirteen only in the context-adjusted one.*

A `--` in either arm-only column means that the arm selected no feature the other arm did
not; the eight datasets with `--` in both columns selected identical sets.

### H.7 What the comparison does and does not license

| Can be stated | Cannot be stated |
|---|---|
| That the two representations were compared paired, with every difference confined to how the input statistics are expressed. | That context adjustment causes any change in performance, feature selection or attributed importance. |
| That the context-adjusted representation did not produce a broadly consistent improvement, and that the pre-registered label is therefore mixed or partial evidence. | That any difference between the representations is statistically significant, non-significant or within noise. No representation-level test, interval or effect size exists. |
| That the direction of the effect depends on the subgroup, and which subgroups: defenders and XGBoost lean positive, forwards and the multilayer perceptron lean negative. | That any feature family adds incremental predictive value. No ablation was run in either representation. |
| That the two representations agree far more about which features matter than about how well the models score. | That market-valuation information carries independent predictive value, given its overlap with the outcome definition. |
| That a substantial set of players is misclassified under both representations and is therefore representation-invariant. | That either representation is superior overall, or that the two are equivalent. |

---

## Appendix I — Reproducibility record

### I.1 Freeze manifests

| | RAW arm | NORMALIZED arm | Joint comparison |
|---|---|---|---|
| Frozen (UTC) | 2026-10-11T14:38:38Z, amended 2026-10-20T16:33:33Z | 2026-10-20T08:50:28Z | 2026-10-21 |
| Artefacts | 249 | 168 | 97 |
| Root digest (SHA-256) | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` | `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` | `1a88227d3c1448276a398bb9e2e034fbc4eaa0549b894d084590c9b662d19d41` |
| Long-form result rows | 17,800 | 19,612 | 1,152 paired rows |
| Feature taxonomy version | 2 | 2 | 2 |
| Executed by | first author | second author | first author |

One serialization amendment is recorded against the original representation: on 2026-10-20,
64 redundant duplicate aggregate rows were removed from the long-form results file, reducing
it from 17,864 to 17,800 rows. The amendment is serialization only; no value, model, method
or conclusion changed.

### I.2 Software environments

The protocol deliberately excluded the computing environment from the set of properties
required to be identical across the two representations, and the two arms were executed by
two researchers on two machines. The environments are therefore disclosed rather than
matched. Agreement between the arms is established instead by digest equality on the shared
inputs: identical cohort, labels, split manifest, outer folds, inner splits, tuning plan and
feature package, and 16 of 16 identical dataset fingerprints.

| | RAW arm | NORMALIZED arm |
|---|---|---|
| Python | 3.11.9 (CPython) | 3.10.11 (CPython) |
| numpy | 2.4.2 | 2.2.6 |
| pandas | 2.3.3 | 2.3.3 |
| scikit-learn | 1.8.0 | 1.7.2 |
| scipy | 1.17.1 | 1.15.3 |
| imbalanced-learn | 0.14.2 | 0.14.2 |
| xgboost | 3.2.0 | 3.2.0 |
| tensorflow | 2.21.0 | 2.21.0 |
| keras | 3.15.1 | 3.12.4 |
| scikeras | 0.13.0 | 0.13.0 |
| shap | 0.51.0 | 0.49.1 |
| scikit-posthocs | 0.17.0 | 0.17.1 |
| Operating system | Windows 10.0.26200, AMD64 | Windows 10.0.26200, AMD64 |
| Processor | Intel 12 logical cores | Intel i7-1165G7, 4 physical / 8 logical cores |
| Accelerator | CPU only, `CUDA_VISIBLE_DEVICES=-1` | CPU only, `CUDA_VISIBLE_DEVICES=-1` |

### I.3 Seeds and determinism

| Element | Setting |
|---|---|
| Global seed | 42 |
| `PYTHONHASHSEED` | 42 |
| Estimator `random_state` | 42 |
| SMOTE `random_state` | 42 |
| Train/test split | `random_state=42`, stratified on the one-season positional group crossed with the career class, 20% held out |
| Outer folds | `StratifiedKFold(n_splits=K, shuffle=True, random_state=42)` |
| Inner cross-validation splits | `random_state = 42 + fold index` |
| Final inner split | `random_state=42`, an 80/20 split of the complete training cohort |
| Neural-network determinism | `tf.keras.utils.set_random_seed(42)` and `enable_op_determinism()` before each fit; outcome recorded as `success` rather than assumed; the network is reseeded before every fit |
| Re-execution check | four cells deleted and re-run; all four reproduced within the per-algorithm tolerance (1e-6 for Random Forest, 1e-9 for the other three) |

### I.4 How the held-out evaluation was sealed

All 64 final models of the original representation were applied to the 421 held-out players
once, on 2026-10-10 at 20:56:28Z, after a 30-assertion pre-evaluation gate returned 30 of 30
passes. The write-once evaluation log holds exactly 64 rows with no duplicates, and no model,
grid or bundle was modified afterwards. Imputation, feature screening, correlation pruning,
standardization and class-imbalance handling are all inside the fitted pipeline, so none of
them ever saw a validation or held-out row. No calibration step and no decision-threshold
adjustment was performed at any point, by design.

### I.5 Principal frozen artefacts

| Content | Path within each arm's freeze |
|---|---|
| Dataset inventory | `results/tables/TABLE_A.csv` |
| Final feature sets | `results/tables/TABLE_B_final_feature_sets.csv`, `results/feature_sets/final_feature_sets.csv` |
| Feature-selection stability | `results/tables/TABLE_B2_selection_stability.csv` |
| ANOVA screening scores | `results/feature_sets/anova_scores.csv` |
| Correlation-pruning decisions | `results/feature_sets/correlation_decisions.csv` |
| Cross-validated performance | `results/tables/TABLE_C_cv_performance.csv` |
| Held-out performance, per class | `results/tables/TABLE_D_test_performance.csv` |
| Held-out performance, aggregate | `results/tables/TABLE_D2_overall_horizon_performance.csv` |
| Algorithm comparison | `results/tables/TABLE_E1_algorithm_comparison.csv` |
| SHAP rankings | `results/tables/TABLE_G_shap_ranking.csv` |
| Misclassification case counts | `results/tables/TABLE_H_misclassification.csv` |
| Statistical tests | `results/tables/TABLE_I_statistical_comparison.csv` |
| Selected configurations | `results/configurations/final_configurations.csv` |
| Split, folds and inner splits | `results/configurations/SPLIT_MANIFEST.csv`, `OUTER_FOLDS.csv`, `INNER_SPLITS_CV.csv`, `INNER_SPLIT_FINAL.csv` |
| Environment and run identity | `results/environment_lock.json`, `results/RUN_IDENTITY.json` |
| Freeze header and manifest | `results/FROZEN.txt`, `results/ARTEFACT_MANIFEST.csv` |
| Joint comparison tables | `E19_RAW_VS_NORMALIZED/tables/TABLE_J*.csv` (44 tables) |
| Joint comparison long form | `E19_RAW_VS_NORMALIZED/data/E19_COMPARISON_LONG.csv` (1,152 rows) |

