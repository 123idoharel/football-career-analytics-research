# Pre-Model Research Design

### The complete research methodology, from Combined Data to the RAW / TIME-ADJUSTED split

```
POPULATION / TARGET DEFINITION:      FROZEN — Q1
SHARED PRE-MODEL INPUT DESIGN:       FROZEN / IMPLEMENTATION-READY
IMPLEMENTATION:                      BUILT — 16 RAW datasets, revision 3, 2026-10-06
CANDIDATE POOL:                      REVISION 3 — FROZEN (golden reference)
```

**All consistency checks pass. No model trained, no feature selection run, no dataset generated,
no population label altered.**

> **This document is self-contained.** A reader who has seen no other project file can follow it
> from top to bottom and understand who enters the study, why these eight competitions were
> chosen, how Research Seasons work, how the three target classes are defined and why they are
> defined that way, what the hypotheses are, exactly how the input data are built, which variables
> are used and why each family was selected, how rows and seasons are aggregated, how development
> is represented, what was tested and rejected, what limitations exist, and exactly where the two
> experiments diverge. References to scripts and to the population companion file are provenance,
> **not** substitutes for the methodology, which is reproduced here in full.

| | |
|---|---|
| Document role | **The complete standalone research methodology for the study up to the experimental split**, and the authoritative source for the **`X`** / input side. Every future revision of the input-side design updates *this* file. |
| Covers | Everything from Combined Data to the point at which the 16 candidate modelling files can be generated, including the integrated population and target methodology, and the exact point at which Experiment 1 and Experiment 2 diverge. |
| Does **not** cover | Feature selection, imbalance handling, hyperparameter tuning, model training, evaluation, SHAP. Those are downstream and run independently inside each experiment (§26). |
| Authoritative `Y` companion | `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` — the frozen `Q1` population/target definition. Its substantive methodology is **integrated** into §3, §4 and §5 here so this document reads on its own; it remains the definitive statement of the `Y` side, and **where the two appear to differ on a population fact, that document wins**. |
| Working substrate | The 8-competition universe panel and the consolidated player × Research-Season panel described in §8 and §10. Rebuildable; held outside the project tree. Audit scripts named inline and listed in the provenance appendix. |
| Revision history | **v1 — 2026-10-05.** First consolidated version: the RAW market-value correction, the Tier/context redesign, and the concept-driven re-selection of the development metrics.<br>**v2 — 2026-10-05.** Population side frozen: class references updated from the in-revision `M1` to the verified final `Q1`, final counts recorded.<br>**v3 — 2026-10-05 — input-side freeze pass.** Eight changes: horizon-restricted position frozen; the two volume composites finally excluded; the FWD development pair finally retained; European / national-team exposure removed from the active design; market-value development redesigned to the recent-change + prior-peak pair; Research-Season continuity wording corrected; the NBA positional-methodology description corrected; population references synchronised and the §25 per-file class cells recomputed from the `Q1` artefact, which also corrected a row-total defect inherited from v1.<br>**v4 — 2026-10-05 — standalone-methodology pass.** No decision changed. The document was restructured into a single logical narrative and the **full population methodology was integrated** rather than cited: the Competition Universe and the complete record of how it was selected and what was rejected (§3), eligibility and the Research-Season clock with the senior-team rule (§4), and the complete `Q1` target architecture with its calibration findings, route usage, counts and verification (§5). Role development was promoted to its own section (§19). A provenance appendix was added (§28). **§2 was additionally rewritten against the NBA source paper itself**, which became available during this pass (`nba-player-career-trajectories-with-machine-learning.pdf`): every NBA claim is now quoted or cited rather than inferred, the one-hot shared-feature-space fact is confirmed verbatim, four further structural inheritances were identified (the seasons-6–10 target window, the ≥1-primary-OR-≥2-secondary class architecture, the most-frequently-played-position rule, and the ANOVA-then-correlation selection procedure), and **three deliberate deviations are now documented explicitly** — retaining age and height where the NBA study excluded them, minutes-weighted rather than arithmetic cross-season aggregation, and our substitutes for its `SP` and `GS` durability variables. All cross-references were remapped to the new numbering and re-verified.<br>**v5 — 2026-10-06 — implementation.** **No methodological change.** The frozen specification was implemented and the 16 RAW candidate datasets generated; see the *Implementation status* block above. Two documentation-only repairs were made in the same pass: the §25.1 cross-reference `§13–13` was corrected to `§13–16`, and `§20.3–17.4` to `§20.3–20.4` — both were stale link targets left by the v4 renumbering, neither changed any rule, threshold, column or count. The build exposed **no contradiction** with the frozen specification: every pool, feature count, row count, class total and aggregation rule reproduced as written.<br>**v6 — 2026-10-06 — candidate-pool revision 2 (this is the frozen golden reference).** Five changes to the *common* block only; the professional pools, the four development trends per position, the role trend, the market-value design, the tier design, the position-assignment rule, every aggregation rule and the Q1 population/target are **unchanged**. (1) **`foot_is_left` removed** from the pool and not retained as an audit column — dominant foot is not central enough to career trajectory, exposure, professional performance, competitive context, market history or development to occupy a slot in a disciplined shared pool. (2) **`league_changed_in_horizon_h` removed** — the competition-context block should describe the competitive *level actually experienced*; a move between two competitions inside the same Tier is not a change of Tier and is not needed by H1/H2/H3. League identity is still retained at row level in the forthcoming PRE-AGG substrate because the temporal-adjustment experiment needs it; that is separate from whether a league-change flag is a predictor. No replacement movement feature was created. (3) **`prior_max_paid_transfer_fee_log_horizon` added** at all four horizons and all four positions, from Transfermarkt transfer history, complementing the existing count (§12.4). (4) **All horizon-level columns renamed `_h` → `_horizon`**, and `pos_h` → `pos_horizon`; no formula changed. (5) **`age_at_rs1` renamed `age_at_first_observed_rs`** — a naming clarification only, because the corpus begins in 2015/16 and some players were already established when first observed; the value remains the exact continuous age from DOB to the RS1 season start, unrounded and identical across all four horizons. Additionally, the audit block now carries **one `rsN_calendar_year` column per observed Research Season** (§25.1) instead of only `rs1_calendar_year`, because Research Seasons need not be adjacent calendar seasons. Net effect on model features: RS1 unchanged (−1 foot, +1 max fee); each multi-season file −1 (league change). Totals 20/26/27/27 · 28/34/35/35 · 29/35/36/36 · 29/35/36/36 = **504 slots**. Row counts, class counts and the position assignment are bit-for-bit unchanged.<br>**v7 — 2026-10-06 — candidate-pool revision 3 (this is the frozen golden reference).** A **professional-pool expansion decided on football-concept grounds only**: no ANOVA, no target label, no correlation or redundancy threshold was used to admit or reject anything — those belong to the downstream selection stage (§26). **Thirteen professional LEVEL features** were added and **one professional TREND**. Nothing was removed and no existing feature changed value. (1) **GK +1** — `Accurate short / medium passes, %` (§13): the pool measured distribution volume and long-pass accuracy but had no representation of **short build-up**, the defining change in the goalkeeper's job over the study period. (2) **DEF +4** (§14) — `PAdj Sliding tackles` (**tackling**, previously absent from every pool: a defensive duel is an engagement, an interception a pass cut out, a block a shot stopped, and none of them is a tackle), `Accurate progressive passes, %` (**progression quality**, which was represented only as attempted volume), `Accurate crosses, %` (**crossing quality**, likewise volume-only, and crossing is the attacking full-back's main output), `Touches in box per 90` (**attacking penetration** — box arrival is a different act from delivery into the box). (3) **MID +5** (§15) — `Long passes per 90` and `Accurate long passes, %` (**long distribution / switching play**, which had **no representation of any kind** in the MID pool although it is a defining central-midfield function; both halves are admitted because volume alone identifies the role while a completion rate over an unknown number of attempts is not interpretable), `PAdj Sliding tackles` (**tackling**), `Aerial duels per 90` (**aerial involvement** — the pool held a win rate with no indication of how many duels it was computed over), `Crosses per 90` (**wide delivery**, because `RMF`/`LMF`/`RAMF`/`LAMF` sit in this pool). (4) **FWD +3** (§16) — `Defensive duels won, %` (**pressing outcome**: the pool counted defensive engagements and nothing about whether the press succeeded), `PAdj Interceptions` (**counter-pressing / anticipation high up**), `Crosses per 90` (**wide delivery**, because `LW`/`RW`/`LWF`/`RWF` sit in this pool). (5) **One new professional trend, DEF only** — `trend_defensive_duels_won_pct` (Table C, §18.3): the DEF trend block tracked reading, aerial play, progression and creation but contained **no measure of ground defending at all**, although becoming a reliable one-on-one defender is the central developmental task of a young defender. Same frozen Form A, same naming convention, multi-season horizons only. Pools become **GK 12 · DEF 21 · MID 23 · FWD 21**; professional trends become **GK 4 · DEF 5 · MID 4 · FWD 4**. Totals 21/30/32/30 · 29/39/40/38 · 30/40/41/39 · 30/40/41/39 = **559 slots** (504 + 13 level × 4 horizons + 1 DEF trend × 3 multi-season horizons). The `Q1` population and target, every row count, every class count, the position assignment, every aggregation rule, the common block, the role trend, the market-value design, the tier design and all audit columns are **bit-for-bit unchanged**; an old-versus-new column diff confirmed that **every pre-existing model-feature value is identical** to revision 2. **Considered and not approved** in the same decision, and deliberately absent: GK `Interceptions per 90`, GK `Defensive duels won, %`, FWD `Yellow cards per 90`, and the proposed GK short-build-up, MID long-distribution and FWD pressing trends. |

### How to update this document

1. Edit this file in place; do not create a parallel version.
2. Add a row to the revision history and state what changed and why.
3. Keep the *frozen vs open* register at the end accurate — move items between the two lists
   rather than deleting them.
4. **Do not edit `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md`.** If the population side is ever
   revised, replace that file wholesale from
   `research/career_population_scope_audit/FINAL_POPULATION_DEFINITION.md` and then refresh §3,
   §4, §5, §25 and the register here in the same pass.
5. When an empirical claim is added, record its provenance in §28: the script, what was tested,
   the numeric result, and the conclusion drawn.

### Implementation status

This specification has been **implemented and the 16 RAW candidate datasets generated**. The
methodology below is unchanged by the build; this block records provenance only.

| | |
|---|---|
| Status | **BUILT** — 16 RAW candidate modelling datasets generated |
| Date | **2026-10-06** |
| Build script | `research/academic_research/scripts/build_pre_model_raw_datasets.py` |
| Independent verifier | `research/academic_research/scripts/verify_pre_model_raw_datasets.py` |
| Output location | `research/academic_research/data/pre_model_raw/` |
| The 16 files | `{GK,DEF,MID,FWD}_{RS1,RS1_2,RS1_3,RS1_5}_RAW.csv` — **revision 3, the frozen golden reference** |
| PRE-AGG stage | **BUILT, 2026-10-06.** The pre-aggregation substrate that sits immediately before horizon aggregation exists at `data/pre_agg/` as **16 position × horizon CSV files** (`<HORIZON>_<POS>_PRE.csv`), aligned one-to-one with the 16 RAW files above. Each keeps the `player × competition × calendar season` grain (+ `research_season_index`) and carries only and all the fields needed to reconstruct its own POOL, so the 16 schemas differ in width by design. Scripts: `build_pre_agg.py`, the fixed one-file-in/one-file-out transformation `build_pool_from_pre_agg.py`, `verify_pre_agg_roundtrip.py` and `test_pre_agg_mutability.py`. **PRE → identity transform → fixed aggregation reproduces all 16 files above byte-for-byte.** The complete contract — including the normalization roles and the literal 16 final schemas — is `PRE_AGG_TO_POOL_HANDOFF.md`. **No normalization has been applied and the normalization method remains deliberately open**; this methodology document is unchanged by the PRE-AGG stage. |
| Manifests | `FEATURE_MANIFEST.csv` · `DATASET_MANIFEST.csv` (16 rows with sha1 hashes) · `MISSINGNESS_REPORT.csv` |
| Build audit | `research/academic_research/data/pre_model_raw/BUILD_AUDIT.md` |
| Verification | All frozen row counts, feature counts and class counts reproduced exactly. Each horizon partitions the 2,101 `Q1` players exactly once at 74 / 374 / 1,653. Independent verifier passes all checks. Leakage audit clean; no duplicate, byte-identical or degenerate model-feature column. All 16 CSVs byte-identical across repeated full runs (deterministic). |
| Stop point | Nothing downstream was run — no ANOVA, correlation pruning, standardisation, temporal adjustment, SMOTE, class weighting, tuning, LR/RF/XGB/MLP or SHAP; no "selected features" variant exists. |

---

## Contents

**Part I — the study**

1. [Research objective](#1-research-objective)
2. [Relationship to the NBA study](#2-relationship-to-the-nba-study)
3. [The Competition Universe and why these eight competitions](#3-the-competition-universe-and-why-these-eight-competitions)
4. [Who enters the study: eligibility and the Research-Season clock](#4-who-enters-the-study-eligibility-and-the-research-season-clock)
5. [The target: the `Q1` career-trajectory classes](#5-the-target-the-q1-career-trajectory-classes)
6. [Hypotheses H1 / H2 / H3](#6-hypotheses)
7. [Observation horizons](#7-observation-horizons)

**Part II — building the input data**

8. [Raw data and source-column audit](#8-raw-data-and-source-column-audit)
9. [Position definition](#9-position-definition)
10. [Player × Research-Season construction](#10-player--research-season-construction)
11. [Horizon aggregation rules](#11-horizon-aggregation-rules)

**Part III — the candidate features**

12. [Common candidate pool](#12-common-candidate-pool)
13. [GK professional pool](#13-gk-professional-pool)
14. [DEF professional pool](#14-def-professional-pool)
15. [MID professional pool](#15-mid-professional-pool)
16. [FWD professional pool](#16-fwd-professional-pool)
17. [Tier / competition context](#17-tier--competition-context)

**Part IV — development features**

18. [Professional development](#18-professional-development)
19. [Role development](#19-role-development)
20. [Market value — level and development](#20-market-value--level-and-development)
21. [Tier development](#21-tier-development)
22. [Rookie vs multi-season structure](#22-rookie-vs-multi-season-structure)

**Part V — validity, schema and the split**

23. [Leakage rules and exclusions](#23-leakage-rules-and-exclusions)
24. [Missingness, reliability and limitations](#24-missingness-reliability-and-limitations)
25. [The final 16-file schema](#25-the-final-16-file-schema)
26. [Where Experiment 1 and Experiment 2 diverge](#26-where-experiment-1-and-experiment-2-diverge)
27. [Downstream-only open decisions](#27-downstream-only-open-decisions)
28. [Provenance of the empirical claims](#28-provenance-of-the-empirical-claims)

**Registers**

- [Table A — common features](#table-a--common-features)
- [Table B — position-specific pools](#table-b--position-specific-pools)
- [Table C — development features](#table-c--development-features)
- [Table D — decision register](#table-d--decision-register)
- [Frozen vs open](#frozen-vs-open)

---

## 1. Research objective

Predict a professional footballer's **later career trajectory class** from **early-career
information only**.

```
early-career information  (RS1 … RS5)
            ↓
    predict later career
            ↓
  Regular / Elite / Superstar
```

The study is a classification problem at **one row per player**. The predictors describe a
bounded early-career observation window; the class describes a later, strictly disjoint window.
The scientific interest is in **how much of a career is legible from its opening seasons**, and
in **which kinds of information carry that legibility** — traditional performance, advanced
performance, participation, market valuation, competitive level, or development across the window.

This document specifies the predictor side only. **No feature specified here reads a class
label**, so the predictor side and the class side were finalised independently.

**The class side is now final.** The target is the three-class career-trajectory label defined
by **`Q1`**:

```
Elite = NOT Superstar AND ( DIRECT ACHIEVEMENT
                          OR ESTABLISHED_HIGH_LEVEL_PLAYER
                          OR REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT )

Regular = eligible AND NOT Superstar AND NOT Elite
```

Class priority is strict: **Superstar -> Elite among non-Superstars -> Regular.** The Superstar
definition is unchanged from the original frozen baseline. The three Elite concepts, the seven
`DIRECT ACHIEVEMENT` criteria, the two `ESTABLISHED_HIGH_LEVEL_PLAYER` branches, the support
conditions of `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` and the four position-level
performance concepts are specified in full in **`POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` §8**
and in **`research/career_population_scope_audit/FINAL_POPULATION_DEFINITION.md` §8**. They are
deliberately **not** duplicated here, because nothing in this document depends on them.

---

## 2. Relationship to the NBA study

> **Source.** Milošević, Milošević, Milenković, Dragović, Rakićević and Zukanović, *"From rookie
> to contract extension: Modeling NBA player career trajectories with machine learning"*,
> *Journal of Sports Analytics* 12(0), 2026, DOI 10.1177/22150218261484000. A copy is held at
> `research/academic_research/nba-player-career-trajectories-with-machine-learning.pdf`. Every
> claim about the NBA study in this section is taken from that paper, not inferred.

The NBA study predicts whether a player reaches **Elite Player**, **High-Impact Starter** or
**Rotation Player** status from his first one, three and five NBA seasons: 942 players, 60
attributes, an ordinal three-class problem, with Logistic Regression as a benchmark against
Random Forest, XGBoost and a Multilayer Perceptron, and two parallel experiments — one accounting
for the NBA era the player was active in and one neglecting it.

### 2.1 What this study inherits

These are structural choices taken directly from the NBA design, and the correspondence is close
enough to be worth stating precisely:

| NBA study | This study |
|---|---|
| Career clock starts at entry into the NBA | Clock starts at entry into the 8-competition **Competition Universe** (§4.2) |
| Input windows: the **first one, three and five** seasons | **RS1**, **RS1–3**, **RS1–5** — plus **RS1–2** as a football-specific addition (§7) |
| **Target window: seasons six through 10**, extending to the final active season for careers shorter than 10 seasons | **Research Seasons 6–10**, or 6 → last available (§5.1) — the same rule |
| Three ordinal career tiers, the lowest being the residual class | **Superstar / Elite / Regular**, Regular the residual (§5.2) |
| Top tier = **≥ 1 primary criterion** (MVP, All-NBA First, ≥ 3 All-Star appearances) **OR ≥ 2 secondary** criteria | **Superstar** = ≥ 1 Primary **OR** ≥ 2 counted Secondary (§5.3) — the same architecture |
| Middle tier = **≥ 2 of several** sustained-contribution conditions (15 ppg, PER ≥ 15, 28 mpg, 75% of games started, WS ≥ 2, VORP ≥ 1.5) | **Elite** = any one of three concepts, two of which combine participation with independent evidence (§5.5, §5.6) |
| Thresholds **expert-defined** with five basketball professionals, explicitly "rather than optimize model performance on the available sample" | `Q1` thresholds calibrated on football evidence and player-level audits, never against model performance (§5.8) |
| Labels determined **solely** by seasons 6–10; features **exclusively** from the observation window | The same separation, enforced and audited column by column (§23) |
| Position taken as the **most frequently played position within the aggregation period** | Minutes-majority coarse position **within the horizon** (§9) — the same principle, resolved on minutes rather than frequency |
| Broad attribute pool, then univariate **ANOVA F-test** followed by **correlation pruning at \|r\| > 0.9**, preferring the more interpretable or aggregate variable of each pair | The same two-stage procedure, run downstream and independently in each experiment (§26) |
| **Two experiments**, era-aware and era-neglecting | **Experiment 1 RAW** and **Experiment 2 TIME-ADJUSTED** (§6 H3, §26) |
| Imbalance handled by SMOTE **or** cost-sensitive inverse-frequency weighting, chosen by cross-validation | Same options, a downstream decision (§27) |

The headline NBA result is also the reason H1 is worth testing at all: Random Forest reached only
**ROC AUC 0.671 ± 0.039** after the rookie season, which the authors read as career outcomes being
predictable "only to a limited extent from rookie-season data". Our RS1 files are the direct
analogue of that finding.

### 2.2 Why we separate positions when the NBA study did not

The NBA paper keeps **one shared feature space** and lets position enter as a variable:

> "Player position information was encoded using one-hot encoding into five binary indicators,
> representing standard player positions (PG, SG, SF, PF, C) and allowing the model to capture
> heterogeneity without imposing ordinal structure."

That works because every basketball player is measured on **the same box score**: a centre and a
guard both have points, rebounds, assists and minutes, differing in magnitude rather than in
kind. Position is then a modifier on a common measurement space.

Football does not have that property, and three specific facts make a single shared space the
wrong choice here:

1. **Goalkeeper data are structurally different, not merely different in magnitude.** The
   goalkeeping block (`Save rate, %`, `Clean sheets`, `Prevented goals`, `Conceded goals`,
   `xG against`) is populated for **100% of goalkeeper seasons and 0% of all other positions** — a
   fact recorded independently on the target side (§5.7) and reproduced on the input side (§8.2).
   Symmetrically, shooting, dribbling, crossing and key-pass columns are structurally inapplicable
   to a keeper: the project's audit finds **42 dead columns** for GK. There is no basketball
   equivalent of a player for whom two-thirds of the box score does not exist.
2. **Football metrics are position-specific in meaning, not just in level.**
   `Aerial duels won, %` describes a centre-back's core job and a winger's incidental one.
   `PAdj Interceptions` is a defensive-line quality for a defender and a role marker for a
   midfielder. The same number carries a different meaning, which a one-hot indicator cannot
   express — it shifts an intercept, it does not re-interpret a variable.
3. **A single shared space would be mostly irrelevant columns.** Pooling the four pools of §13–16
   would give every row large blocks of structurally inapplicable variables, forcing either an
   imputation decision with no defensible answer or a sparsity pattern that encodes position
   anyway — the thing the one-hot was supposed to do.

**So the four separate GK / DEF / MID / FWD datasets are a football-specific methodological
adaptation, not a copy of the NBA architecture.** The cost must be stated plainly: it **splits an
already small sample four ways**, and it is why the GK file carries 135 rows and a 10-player
Superstar class (§24.2). That trade is accepted deliberately, and both the reasoning and the cost
belong in the paper alongside this contrast.

### 2.3 Three further deliberate deviations

Each departs from the NBA paper's choice for a stated football reason. They are listed here so
that no reader mistakes them for inherited decisions.

| # | NBA study | This study | Why we deviate |
|---|---|---|---|
| 1 | **Age, height and weight were excluded** from the modelling dataset, "due to redundancy, limited predictive value, or conceptual incompatibility with the forecasting framework" | **`age_at_first_observed_rs` and `height_cm` are retained**; weight is excluded | NBA entry is tightly age-banded by the draft, so age carries little information there. Football has no draft: **age at Research Season 1 ranges 16–35 with a mean of 23.45** (§12.1), making it the dominant career-stage confound and the necessary control for H1. Height has direct football meaning for goalkeepers and aerial duels. **Weight we also exclude**, for the NBA paper's reason — no independent rationale beyond height. |
| 2 | Cross-season aggregation: **arithmetic means** for numerical performance indicators, cumulative totals for counts | **Minutes-weighted means** for rates, **numerator/denominator reconstruction** for percentages, sums for accumulators (§11) | A basketball per-game average over equal-length seasons is well-behaved. Football per-90 rates come from wildly unequal exposure — the qualifying floor is 450 minutes against a ~3,400-minute maximum — so an arithmetic mean of per-90 rates lets a thin season dominate. Measured: plain versus minutes-weighted means agree at r 0.938–0.997, but diverge most exactly where it matters (`Save rate, %`, r 0.938), and denominator reconstruction beats minutes-weighting by a further 0.24–0.65 pp (§11). |
| 3 | A purpose-built durability variable, **`SP` (Seasons Played)** = seasons with more than 500 minutes, and `GS` (games started) in the final feature set | `minutes_share_horizon`, `minutes_per_appearance_horizon` and `weakest_season_minutes_share_horizon` (§12.2) | The same concept, built from what football data actually has. **There is no `starts` field for domestic league seasons** (§8.7), so `GS` has no counterpart and `minutes_per_appearance_horizon` is the honest substitute. `weakest_season_minutes_share_horizon` is the closest analogue of `SP`: it identifies players with a thin season inside the window. Because every eligible player has ≥ 6 Research Seasons by construction, a count of qualifying seasons would be a constant within a horizon and carries no information here. |

### 2.4 Three extensions with no NBA counterpart

1. **Competitive-level context.** The NBA is one league. Football is not: the universe spans two
   tiers, and a player's numbers mean different things in each. Handled as explicit context
   features (§17), never as a rescaling of performance.
2. **Market valuation.** Football has a continuous, dated, public price signal with no NBA
   counterpart — there is no equivalent of a Transfermarkt valuation for an NBA player. Included
   as one RAW level and two self-relative development features (§20).
3. **Explicit development features.** The NBA paper works with level aggregates over the window.
   Because research seasons are consecutive observations in research time with no missing step,
   within-window **development** is cleanly measurable here and is treated as a first-class
   information domain (§18–§21). Note the chronology caveat of §4.4: consecutive *research*
   seasons need not be adjacent *calendar* seasons, which is why the chosen trend form makes no
   equal-spacing assumption (§18.1).

A fourth, smaller extension: **RS1–2**. The NBA horizons are 1, 3 and 5; football careers
re-price and re-level faster, and a two-season window is a realistic scouting decision point, so
it is reported as an additional intermediate horizon (§7).

### 2.5 One inherited result that bears on an open decision

The NBA paper's era experiment scaled **each data point by the era average for each statistic**,
across three discrete eras, and states why it chose that form:

> "We opted for data scaling rather than within-era standardization because the attribute
> distributions are highly skewed (e.g., 3PA or blocks), robustness across eras is important, and
> the target variable is ordinal."

This is directly relevant to the Experiment 2 adjustment formula, which this document
deliberately leaves open (§27). It is **evidence bearing on that decision, not a closure of it**:
our axes are finer than the NBA paper's (league × coarse position × calendar season, against era
averages), our distributions are skewed in the same way, and our target is likewise ordinal — so
a mean-ratio form has a stated precedent, while a z-score form does not. The choice is still to
be audited inside Experiment 2.

---

## 3. The Competition Universe and why these eight competitions

> Integrated from the frozen population methodology (`POPULATION_AND_LEAGUE_SCOPE_CURRENT.md`
> §2, §11, §12, §13). Reproduced here in full because no reader can evaluate the input design
> without knowing which competitions supply the data and why.

### 3.1 The universe

```
Tier 1  ("Top Five")
    Premier League (England) · La Liga (Spain) · Serie A (Italy)
    Bundesliga (Germany) · Ligue 1 (France)

Tier 2  (development / pathway competitions)
    Eredivisie (Netherlands) · Primeira Liga (Portugal) · Championship (England)
```

Study period **2015/16 – 2025/26**. These eight competitions define research time, the
eligibility test, and **every input feature in this document**.

The Tier 1 / Tier 2 split is read from the existing project artefact `tiers/league_tiers.csv`.
Verified: across these eight competitions that file's `tier` column is exactly this split, so no
new tier table is needed. The tier is used **only as explicit context** (§17), never to rescale a
performance metric.

### 3.2 How the universe was constructed — sequentially, against a benchmark

The universe was not assumed. It was built one competition at a time and measured against an
external yardstick: **81 reference Superstars and 294 reference Elites**, computed on the
all-senior career chronology and used *only* as a coverage benchmark, never to build a candidate
universe.

| Step | Universe | #lg | Eligible | Ref S | S % | Ref E | E % | Marg. S | Marg. E | Marg. Regular | RS1–3 Top-Five share |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **U0** | Top Five only | 5 | 1,324 | 73 | 90.1 | 222 | 75.5 | — | — | — | 100.0% |
| **U1** | + Eredivisie | 6 | 1,518 | 73 | 90.1 | 232 | 78.9 | 0 | **+10** | +179 | 87.8% |
| **U2** | + Primeira Liga | 7 | 1,685 | 75 | 92.6 | 241 | 82.0 | **+2** | +9 | +154 | 80.1% |
| **U3** | **+ Championship (FINAL)** | **8** | **2,101** | **77** | **95.1** | **248** | **84.4** | **+2** | **+7** | **+402** | **66.8%** |

Exact contribution of each addition:

| | Eredivisie | Primeira Liga | **Championship** |
|---|---:|---:|---:|
| New eligible players | +194 | +167 | **+416** |
| Additional reference Superstars | 0 | **+2** | **+2** |
| Additional reference Elites | +10 | +9 | +7 |
| Superstars actually recovered | — | Grimaldo, Vítor Ferreira | **David Raya, Michael Olise** |
| High-level careers touched in RS1–5 | — | — | **40 of 375** |
| Would be Research Season 1 for | — | — | **30 players** |
| Share of RS1–3 input rows | 9.5% | 7.3% | **16.8%** |

### 3.3 What was rejected, and why

**No addition beyond the Championship recovers a single further Superstar.**

| Candidate | Ref S | Ref E | Eligible | Verdict |
|---|---:|---:|---:|---|
| + Belgium | 77 | 249 | 2,298 | **0 Superstars, +1 Elite** for ~190 extra players |
| + Ligue 2 | 77 | 251 | 2,349 | +0 S; widens the competitive band to 13.0× |
| + 2. Bundesliga | 77 | 253 | 2,366 | +0 S; widens the band to 10.8× |
| + Ligue 2 + Serie B | 77 | 255 | 2,695 | +0 S |
| + four second tiers | 77 | 260 | 2,965 | +0 S; RS1–3 Top-Five share falls to 51.2% |
| + five second tiers | 77 | 262 | 3,367 | +0 S; falls to 46.9% |
| Top-division bundle (BE, AT, CH, TR) | 75 | 245 | 2,477 | dominated by U3 |

**The comparability test that decided it.** The relevant question is not *"is the candidate as
strong as the Premier League?"* but *"does it lie inside the competitive band the universe
already accepts?"* — because U2 already contains the Eredivisie at **8.8×** and the Primeira Liga
at **9.2×** the Premier League's median world market-value rank.

| Competition | × vs Premier League | Inside the accepted ≤ 9.2× band? | New Superstars |
|---|---:|:-:|---:|
| **Championship** | **6.5×** | **yes — stronger than two leagues already in** | **2** |
| Belgium | 7.3× | yes | 0 |
| 2. Bundesliga | 10.8× | no | 0 |
| Ligue 2 / La Liga 2 | 13.0× | no | 0 |
| Serie B | 13.3× | no | 0 |
| League One | 22.5× | far outside | 0 |
| 3. Liga | 25.4× | far outside | 0 |
| Regionalliga | 46.2× | far outside | 0 |

So the Championship **narrows** rather than widens the band while recovering two Superstars and
touching 40 high-level careers early. Every second tier below it both fails the band test and
recovers nothing.

**Why not Belgium.** Belgium is comparability-excellent — inside the band at 7.3× and the most
*translatable* league in the corpus (percentile shift −11.8pp, easier than the Eredivisie's
−12.7pp). It was rejected purely on coverage-per-cost: **0 Superstars and 1 Elite** for 188–197
additional eligible players, an order of magnitude worse than the Primeira Liga (+2 S, +9 E for
167) or the Championship (+2 S, +7 E for 416). Belgium remains the first league to reconsider if
early-career feature coverage ever proves more valuable than a compact feature matrix.

**The 95% elbow.** The final universe retains **77 / 81 = 95.1%** of benchmark Superstars. The
four it misses would each require a different competition — the Russian Premier League, the German
3. Liga, the Ukrainian Premier League and the Argentine LPF, one player apiece — taking the band
from 9.2× to 25.4×. That is not one coherent additional layer but four one-off annexations, so
the four players (Kvaratskhelia, Undav, Dovbyk, Retegui) are documented individually as a
limitation instead (§24).

> **One note on the numbers above.** This analysis was computed under the Elite form current when
> the universe was chosen, which is why its `Ref E` column reads 248 rather than the 374 of the
> final `Q1` definition (§5). The marginal-contribution argument is unaffected — it compares *the
> same* Elite definition across candidate universes, and the later revision moves every row in the
> same direction. **The Competition Universe decision is not reopened by `Q1`.**

### 3.4 Why the input universe is broader than the outcome universe

This asymmetry is the single most important structural property of the study, and it is
deliberate:

```
Broader developmental environment  →  Narrower high-level outcome
```

| | Question it answers | Consequence |
|---|---|---|
| **Input universe** — all 8 competitions | *What did this player's development look like before the outcome period?* | Strong developmental pathways belong in it |
| **Outcome universe** — Top Five only, for *domestic* evidence | *Did this player subsequently reach genuinely high professional achievement?* | Domestic outcome evidence stays Top-Five |

Eredivisie, Primeira Liga and Championship seasons supply Research Seasons, input features and
development history. Their **domestic** achievements do **not** count toward Top-Five outcome
criteria:

- an Eredivisie Team of the Season is not a Top-Five TOTS;
- a Primeira Liga Player of the Season is not a Top-Five POTS;
- a Championship scoring rank is not Top-Five scoring evidence;
- Championship clean sheets are not Top-Five clean-sheet evidence;
- Dutch, Portuguese or Championship G+A does not satisfy a criterion requiring Top-Five G+A.

**Global, European and worldwide evidence remains valid regardless of domestic league:** Ballon
d'Or, Yashin Trophy, FIFPRO World 11, Champions League, European Golden Shoe, and worldwide
market-value ranking.

**Why this matters methodologically.** Equating an Eredivisie Team of the Season with a Premier
League one would weaken what the outcome class means, and — more seriously — it would introduce
**circularity**: the same competition would supply both the predictor and the evidence that the
prediction was correct. Keeping them separate enforces

```
Predictor  ≠  OutcomeEvidence
```

which is what makes the prediction task well-posed at all. For the input side specified in this
document, the operational consequence is simply that **all predictors are drawn from the eight
competitions**, and a player's Tier-2 seasons are legitimate, measured, in-universe observations —
not a degraded substitute for Tier-1 data.

### 3.5 Empirical validation of the Top-Five outcome anchor

The asymmetry above was tested rather than assumed, on the whole corpus:

| | |
|---|---:|
| Players with **zero** qualifying Top-Five seasons, 2015/16–2025/26 | **144,242** |
| Of those, satisfying the **Superstar** definition on the most generous window available (their entire qualifying senior career) | **0** |
| Of those, satisfying the **Elite** definition on the same window | **12** |

> In the observed corpus, no player without any qualifying Top-Five season satisfied the Superstar
> definition, even when league-independent criteria were evaluated across his complete available
> senior career.

This is an **empirical corpus result, not a claim of theoretical impossibility**: the Superstar
criteria include league-independent routes (Ballon d'Or, Yashin, FIFPRO, UCL, Golden Shoe,
worldwide market value), so a zero-Top-Five Superstar is not structurally forbidden — it simply
does not occur here.

The 12 zero-Top-Five Elites are **expected and the definition is not changed because of them**:
by position GK 6, DEF 2, MID 1, FWD 3; by criterion `MV_ELITE` 9, `BDOR_YASHIN_LIST` 3,
`SCORE_TOP5_ANY` 1. The Elite tier deliberately includes league-independent market standing, so a
top-25-in-position goalkeeper in the Primeira Liga qualifies without Top-Five football. The
asymmetry is itself informative: **the Superstar boundary is empirically unreachable without
Top-Five football, while the Elite boundary is porous by design**, and eight of the twelve are
goalkeepers or defenders, reflecting that market standing is their main available route.

---

## 4. Who enters the study: eligibility and the Research-Season clock

> Integrated from `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` §1, §3 and §4, with the input-side
> validation and chronology analysis added.

### 4.1 The population definition, in full

| Component | Decision |
|---|---|
| Study period | **2015/16 – 2025/26** |
| Qualifying season | **≥ 450 league minutes** in a senior first-team competition |
| Senior-team rule | reserve, B, academy and youth football excluded (§4.3) |
| Competition Universe | the 8 competitions of §3 |
| Research Season 1 | the player's **first qualifying season inside the Competition Universe** |
| Eligibility | **≥ 6 qualifying Research Seasons** inside the Competition Universe |
| Input horizons | Research Seasons **1 · 1–2 · 1–3 · 1–5** |
| Target window | Research Seasons **6–10**, or 6 → last available (§5.1) |
| Target domestic universe | **Top Five only** (§3.4) |
| Class priority | Superstar → Elite → Regular |
| **Eligible population** | **2,101 players** |

### 4.2 The Research-Season clock — the key structural choice

This is deliberately **not** an all-senior career clock:

```
ResearchSeason1       = first qualifying season inside the Competition Universe
ResearchSeason2,3,…   = the player's subsequent qualifying seasons inside that universe
```

Seasons played **outside** the eight competitions are ignored entirely — for research-season
numbering, for the ≥ 6-season eligibility test, for feature construction and for target-window
numbering. A worked example:

| Real career | Under the Competition Universe |
|---|---|
| Argentina (season 1) | ignored — outside the study environment |
| Championship | **Research Season 1** |
| Premier League | **Research Season 2** |
| Premier League | Research Season 3 |
| Premier League | Research Season 4 |
| … | … |

**This is the direct analogue of defining an NBA career from entry into the NBA environment
rather than from every professional competition a player appeared in beforehand** (§2). The study
measures development *inside a defined competitive environment*, so the clock starts when the
player enters that environment. A player's pre-universe football is part of his history but not
part of his research career.

### 4.3 The senior-team exclusion rule

```
non-senior league : (U1[5-9]|U2[0-3]|Youth|Junior|Primavera|Reserve|Development|Academy|Revela)
reserve club      : (\sII$|\sB$|Atl[eè]tic$|Castilla$|\sU2[0-3]\b|\sRes\.?$|Futuro$)
whitelist         : Willem II, Vejgaard B, Holbæk B&I, Slagelse B&I, Juan Pablo II College
```

77,836 player-seasons were excluded across 1,197 (league, club) pairs — overwhelmingly real youth
competitions (U19 and U17 Bundesliga, Primavera 1, Regionalliga II-teams, Danish U17/U19, Liga
Revelação).

**The Willem II false positive must stay resolved.** The pattern `\sII$` matched Willem II, a
genuine senior Eredivisie club, silently removing 8 players — including Kostas Tsimikas and
Vangelis Pavlidis — from the eligible population. It was caught by a programmatic test: a true
reserve team's parent club name also appears in the corpus (`PSV II` → `PSV`), so any match whose
stripped name is *absent* is a false-positive candidate. Willem II was the only such case reaching
one of the eight competitions. This matters to the input side too, since those players' Research
Seasons and features exist only because the whitelist is in place.

### 4.4 Research time is not calendar time — stated precisely

> **Research Seasons are consecutive qualifying observations in research time, but adjacent
> Research Seasons need not be adjacent calendar seasons.**

Both halves of that sentence matter, and earlier drafts of this document stated only the first
half ("contiguous by construction"), which was correct about research time but would mislead a
reader about calendar time.

**What is guaranteed.** RS1 … RS*H* are always *H* observations with no missing step: the clock is
defined by *counting* qualifying seasons, so there is no such thing as a skipped Research Season
and **no input vector contains a gap**. Every horizon is fully populated for every eligible
player, which is why no horizon comparison in H1 is contaminated by differential availability.

**What is not guaranteed.** The calendar distance between RS*k* and RS*k+1* can exceed one year. A
player may spend an intervening calendar season **outside the eight-competition universe** (a
transfer abroad, or a drop to a league not in the universe) or **inside it but below the
450-minute qualification threshold** (injury, loss of place, a partial debut season). Measured on
the eligible population:

| Window | Players with ≥ 1 calendar gap | Share | Total gap steps | Largest gap |
|---|---:|---:|---:|---:|
| RS1–2 | 192 | **9.1%** | 192 | 6 years |
| RS1–3 | 305 | **14.5%** | 319 | 6 years |
| RS1–5 | 518 | **24.7%** | 589 | 6 years |
| all Research Seasons | 820 | 39.0% | 1,007 | 6 years |

So roughly **a quarter of players have at least one non-adjacent calendar step inside RS1–5**.
This is not a data defect — it is what the Research-Season clock is *for*.

**Why it matters for the input design.** It governs how development features may be defined. A
linear slope on a calendar axis, or any formulation presuming equal time spacing, would be
mis-specified for a quarter of the RS1–5 population. The chosen trend form —
`last − mean(earlier)` (§18.1) — makes **no equal-spacing assumption**: it compares one
observation against the average of the others and is indifferent to how much calendar time
separates them. That is an advantage of the form, not an incidental property, and it is why
nothing in this specification is called a calendar-time slope or a per-year rate of change.

*(Provenance: measured in `w1_final.py` part (C) over the per-player Research-Season year
sequence.)*

### 4.5 Scale of the input substrate

| Quantity | Value |
|---|---:|
| Universe club-league-season rows, 2015/16–2025/26 | **47,572** |
| Distinct players in those rows | 14,014 |
| Source columns per row | **142** |
| Rows clearing the 450-minute qualifying bar | 34,664 |
| **Eligible players** (frozen `Q1` population) | **2,101** |
| Their consolidated player × Research-Season rows | **16,369** |

### 4.6 Validation of the reconstruction

The Research-Season index built independently for this specification reproduces the frozen label
file's `n_senior_qualifying_seasons` for **2,101 of 2,101 players** — an exact match. The input
panel and the population artefact are therefore demonstrably on the same clock, which is the
precondition for joining a target computed on one to features computed on the other.

The eligible population's Research-Season counts: 585 players with exactly 6, then 485 · 360 · 293
· 211 · 167 at 7 · 8 · 9 · 10 · 11 seasons. Every eligible player therefore has a complete RS1–5
input window, and the 585 with exactly six Research Seasons are the one-season-target-window
cohort that drives the censoring gradient in §5.9 and §24.

*(Provenance: `u6_rs.py` built the index and asserted the match against
`FINAL_POPULATION_M1_LABELS.csv`; re-verified against the `Q1` artefact in `w1_final.py`.)*

---

## 5. The target: the `Q1` career-trajectory classes

> **POPULATION / TARGET DEFINITION: FROZEN — `Q1`.** Integrated in full from
> `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` §5–§10, which remains the authoritative `Y`-side
> document. Reproduced here with its rationale so this document is readable on its own. **Nothing
> in the input design depends on these rules** — no feature reads a class label — but a reader
> cannot judge whether the predictors are sensible without knowing precisely what is being
> predicted.

### 5.1 The target window

```
Target window = Research Seasons 6–10,
                or Research Season 6 → last available season when fewer than ten exist
```

**Five target seasons are not required.** Short target windows are retained and the resulting
right-censoring is documented as a limitation (§24) rather than removed by discarding young
players. The window is disjoint from every input horizon by construction: inputs end at RS5 at the
latest, the target begins at RS6.

### 5.2 Class architecture and priority

```
Superstar  ≥ 1 Primary criterion  OR  ≥ 2 counted Secondary criteria
Elite      NOT Superstar AND ( DIRECT ACHIEVEMENT
                             OR ESTABLISHED_HIGH_LEVEL_PLAYER
                             OR REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT )
Regular    eligible AND NOT Superstar AND NOT Elite
```

Class priority is strict: **Superstar → Elite among non-Superstars → Regular.** Every criterion
below is evaluated **strictly inside the target window**.

In one sentence: *a non-Superstar is Elite if he either demonstrates direct high-level achievement
or recognition, or shows sustained high impact through a combination of playing importance and
independent evidence of quality.*

### 5.3 Superstar

**Primary — any one is sufficient**

| Criterion | Definition |
|---|---|
| `BDOR_OR_YASHIN_WIN` | Ballon d'Or winner; goalkeeper: Yashin Trophy winner |
| `FIFPRO_XI` | FIFPRO World 11 selection |
| `T5_TOTS_2X` | Top-Five league Team of the Season in ≥ 2 target seasons |
| `UCL_TOTS_2X` | Champions League Team of the Season in ≥ 2 target seasons |
| `POTS_T5_OR_UCL` | Top-Five league Player of the Season, or UCL Player of the Season |
| `UCL_SCORE_LEADER_2X` | MID/FWD: UCL top scorer in ≥ 2 target seasons |
| `GOLDEN_SHOE` | MID/FWD: European Golden Shoe winner |

**Secondary — any two *counted* are sufficient**

| Criterion | Definition |
|---|---|
| `TOTS_ANY` | ≥ 1 Top-Five or UCL Team of the Season |
| `MAJOR_AWARD_RANK` | Ballon d'Or Top 5; GK: Yashin Trophy Top 3 |
| `MV_STANDING` | market value Top 10 worldwide **or** Top 3 worldwide within position |
| `GA_HIGH_PRODUCTION` | MID/FWD: G+A ≥ 30 in one Top-Five target season **or** ≥ 25 in ≥ 2 |
| `T5_SCORE_LEADER_2X` | MID/FWD: Top-Five scoring leader in ≥ 2 target seasons |
| `T5_ASSIST_LEADER_2X` | MID/FWD: Top-Five assist leader in ≥ 2 target seasons |
| `CS_TOP2_TWICE` | GK/DEF: club top 2 in its Top-Five league for clean sheets, player ≥ 80% of available league minutes, in ≥ 2 target seasons |

**Nested-evidence suppression — exactly three cases.** These prevent one achievement being counted
twice as "independent" evidence:

| Suppression | Why it is containment |
|---|---|
| `T5_TOTS_2X` or `UCL_TOTS_2X` ⟹ `TOTS_ANY` not counted | "two selections" contains "one selection" |
| Ballon d'Or **winner** ⟹ Ballon d'Or Top 5 not counted | the winner is a member of the Top 5 |
| Yashin **winner** ⟹ Yashin Top 3 not counted | the winner is a member of the Top 3 |

**Deliberately not suppressed:** TOTS + Ballon d'Or ranking, and TOTS + Yashin ranking. Different
electorates, different candidate pools, different questions — genuinely independent evidence.

**Calibration.** 74 Superstars: **59 reach it through ≥ 1 Primary, 15 are secondary-only.** The
most load-bearing Primary is `T5_TOTS_2X` (43 players, sole route for 17); `TOTS_ANY` is a leg in
14 of the 15 secondary-only Superstars. Both were tested for demotion or removal and both are
structurally indispensable.

### 5.4 Elite — `DIRECT ACHIEVEMENT` (any one of seven)

Each is a single achievement carrying **no participation condition**, presented flat with no
internal grouping, and each is individually load-bearing.

| # | Criterion | Definition |
|---|---|---|
| 1 | `TOTS_ANY` | ≥ 1 Top-Five or UCL Team of the Season |
| 2 | `BDOR_YASHIN_LIST` | Ballon d'Or list; GK: Yashin Trophy list |
| 3 | `GA_ELITE` | MID/FWD: G+A ≥ 15 in ≥ 2 Top-Five target seasons **OR** mean Top-Five target-season G+A ≥ 15 |
| 4 | `SCORE_TOP5_ANY` | MID/FWD: top-5 scorer in a Top-Five league **or** top-5 UCL scorer |
| 5 | `ASSIST_TOP_ANY` | MID/FWD: top-5 assists in a Top-Five league **or** top-2 UCL assists |
| 6 | `MV_ELITE` | best target-season positional world market-value rank ≤ **28** **OR** mean target-season positional market-value percentile ≤ **0.60%** |
| 7 | `CS_ELITE` | GK/DEF: club top 2 in Top-Five clean sheets, player ≥ 80% of minutes, ≥ 2 target seasons |

**The market criterion, and why it has two differently-shaped branches:**

```
MV_ELITE fires  ⟺  min( positional rank over target seasons ) ≤ 28
                OR  mean( 100 × positional rank / positional population ) ≤ 0.60%
```

A **fixed rank** is the right form for the peak branch — rank 28 is the top 0.84% of goalkeepers
but the top 0.17% of defenders, so converting it to a percentile would make goalkeepers far harder
to qualify. A **percentile** is the right form for the sustained branch, which is a relative
standard by intent. The earlier scaled-mean branch
`mean(positional rank) ≤ mean(max(20, round(0.006 × N(s,p))))` is **superseded**: it needed a
floor, a population-scaling parameter and a mean-of-changing-thresholds comparison, and its
absolute strictness drifted by a factor of 2.6 across the study period (the defender threshold ran
37 in 2015/16 to 97 in 2025/26). The percentile form states the same relative standard directly
and differs for exactly one player.

### 5.5 Elite — `ESTABLISHED_HIGH_LEVEL_PLAYER` (either branch)

*Strong market standing with meaningful participation — or sustained importance at successful
clubs, backed by either market standing or starter-level minutes.*

Team success is measured from the **validated real final domestic league standings**
(`data/top5_actual_league_standings_2015_2026.csv` — 1,072 club-seasons reconstructed from match
results, checked against published tables, 100% club-name reconciliation). **It is not measured
from squad market value**; the earlier market-value `CLUB_LEVEL` variable is superseded and is
used by no criterion. A successful club means an actual final league finish in the **Top 30%**:

```
finish_fraction = final_position / league_size ≤ 0.30
    → position ≤ 6 of 20
    → position ≤ 5 of 18
```

**Branch A — strong market standing**

```
≥ 2 Top-Five target seasons
AND mean Top-Five target minutes share ≥ 40%
AND best positional world market-value rank ≤ 70
```

**Branch B — established at a successful club**

```
≥ 2 Top-Five target seasons in which
      the club finished in the actual Top 30% of its league
  AND the player played ≥ 50% of available league minutes
AND either
      best positional world market-value rank ≤ 100
  OR  ≥ 70% of available league minutes in at least two of those successful-club seasons
```

Either branch alone is sufficient; the two form a single concept, not a priority order. Branch
usage: **A 189 players (33 satisfying nothing else), B 160 (23 satisfying nothing else), overlap
96.** Both are load-bearing.

### 5.6 Elite — `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT`

Requires **all** of:

```
≥ 2 Top-Five target seasons
AND the relevant position-level performance concept satisfied in ≥ 2 Top-Five target seasons
AND mean Top-Five target minutes share ≥ 60%
AND at least one support condition:
      a Top-Five target season with G+A ≥ 12
  OR  ≥ 2 Top-Five target seasons at an actual Top-30% club with ≥ 50% of available minutes
  OR  mean Top-Five target minutes share ≥ 80%
```

**The repeat requirement applies to the position-level concept, not to the same underlying metric
form repeating twice.** All three support conditions are load-bearing, and the per-season ≥ 50%
clause in the second is not redundant — removing it admits players who average 60% overall while
barely featuring in the successful-club seasons themselves.

### 5.7 The four position-level performance concepts

**Four concepts, one per position, built from nine underlying metric forms.** Each form is a
**conjunction of named original Combined Data columns**, percentile-normalised **within
`league × season × position`** at the **75th percentile**. No composite score, no weighting, no
Premier-League-only construction. A concept is satisfied in a target season if **any one** form
for that position is satisfied that season.

| Concept | Form | Combined Data columns |
|---|---|---|
| **GK — GOALKEEPING** | GK-1 | `Prevented goals per 90` **AND** `clean_sheet_rate` |
| **DEF — DEFENDER IMPACT** | DEF-A | team clean sheets per match **AND** (`Defensive duels won, %` **OR** `PAdj Interceptions` **OR** `Aerial duels won, %` **OR** `Shots blocked per 90`) |
| | DEF-B | `Assists per 90` **AND** (`Key passes per 90` **OR** `xA per 90`) |
| | DEF-D | `Aerial duels won, %` **AND** `Aerial duels per 90` |
| **MID — MIDFIELD PLAY** | MID-A | `Assists per 90` **AND** (`Key passes per 90` **OR** `xA per 90`) |
| | MID-B | `Progressive passes per 90` **AND** `Accurate passes, %` |
| | MID-C | `Defensive duels won, %` **AND** `PAdj Interceptions` |
| **FWD — ATTACKING OUTPUT** | FWD-A | `Goals per 90` **AND** (`Shots per 90` **OR** `xG per 90`) |
| | FWD-B | `Assists per 90` **AND** (`Key passes per 90` **OR** `xA per 90`) |

Two ratios are derived and declared: `clean_sheet_rate = Clean sheets / Matches played`
(goalkeepers) and the club's team clean sheets per match, percentile-ranked inside the
league-season.

The goalkeeper concept is a **conjunction** of shot-stopping and clean-sheet evidence, so clean
sheets alone can never qualify a goalkeeper. A high-participation defender never needs goals or
assists: DEF-A and DEF-D are purely defensive, and DEF-A carries the team clean-sheet context.

**Multi-league target seasons.** A player can appear in two Top-Five leagues in one target season
after a mid-season transfer abroad. The percentiles are then taken from **the league in which he
played the most minutes that season**, with the league name as a stable tie-break. This affects
**41 of 2,101** players and no class label.

> **Two input-side cross-checks worth noting.** First, the target side independently declares
> `clean_sheet_rate = Clean sheets / Matches played` — the identical definition this document uses
> in the GK pool (§13) and the GK development set (§18). Second, the target side records the
> goalkeeper outcome columns as populated for **100% of goalkeeper seasons and 0% of all other
> positions**, which is the same structural fact the input-side source audit finds independently
> (§8.2) and the reason the four positional files have separate feature spaces (§2).

### 5.8 Why the rules are shaped this way — the substantive findings

These are the empirical findings that produced the thresholds above. They are recorded because a
reader needs to know the definition was calibrated, not chosen.

| Finding | Consequence for the definition |
|---|---|
| A three-season participation gate was too restrictive; two seasons was preferable on every axis — more admissions at a lower error rate | every sustained concept requires **≥ 2** Top-Five target seasons, never three |
| 75th-percentile performance evidence was preferable to the earlier 80th-percentile setup | all nine metric forms use the **75th** percentile |
| The earlier performance pathways were engineering-driven; natural football statistics replaced them | each form is a conjunction of **named original columns** |
| Squad-market-value club strength was unreliable | replaced by **actual final league standing** |
| **Performance evidence alone is far too broad** — at the 75th percentile in two seasons it covers 21.6% of the whole population, a fifth of them demonstrably peripheral players | §5.6 never lets performance qualify alone: it always appears with participation **and** a support condition. Removing the support condition gives 410 Elites (19.51%) |
| **Market standing safely compensates for low participation; performance does not** — 17–25% questionable admissions in every performance × participation cell against 0% for market | §5.5 branch A is market-gated, not performance-gated |
| Successful-team participation is a genuinely distinct career type | §5.5 branch B — 160 players, 23 of whom satisfy nothing else |
| High-minute players at weaker clubs are legitimate when a second signal exists; minutes alone are not | near-full participation enters only as a **support** condition |
| Recognised players below starter minutes had no route, since rank ≤ 28 is already a direct criterion | branch A covers the 29–70 band at ≥ 40% minutes |
| The branch-A market ceiling was set at 70 after auditing the 51–80 band player by player: 61–70 is nine of nine significant, 71–80 is four of six | ceiling **≤ 70**; ≤ 80 was tested and **not** adopted |
| Three market branches collapse to two — the near-full branch `mean ≥ 80% AND market ≤ 80` was worth one player | §5.5 has exactly two branches |
| The nine named pathways collapse to four position concepts at **zero** classification cost, but the nine metric forms are irreducible — every removal costs 1–7 labels and every composite replacement is looser | four concepts, nine forms, repeat at **concept** level |
| The remaining Regular population contains no repeated, generalisable high-impact career type | the definition is closed |

**The nine-to-four repeat collapse is verified, not assumed:** 36 players satisfy their position
concept in two seasons only by way of two *different* underlying forms — they would fail a
same-form rule — and **none of them** qualifies as Elite solely through that, so moving the repeat
requirement to concept level changes no label.

### 5.9 Final population and class counts

| | N | % |
|---|---:|---:|
| **Eligible** | **2,101** | 100 |
| Superstar | **74** | **3.52** |
| Elite | **374** | **17.80** |
| Regular | **1,653** | **78.68** |
| High-level (S + E) | **448** | **21.32** |

Class ratio **1 : 5.1 : 22.3** (Superstar : Elite : Regular) — the imbalance that drives the
downstream modelling decisions.

**By position** — note these are the target side's **career-wide** coarse positions; this document
splits its files by the **horizon-restricted** position of §9, so the per-file counts in §25 are
not expected to match row for row:

| Position | Eligible | Superstar | % | Elite | % | Regular | % | S+E % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GK | 135 | 10 | **7.41** | **37** | **27.41** | 88 | 65.19 | 34.81 |
| DEF | 823 | 21 | 2.55 | **114** | **13.85** | 688 | 83.60 | 16.40 |
| MID | 664 | 24 | 3.61 | **125** | **18.83** | 515 | 77.56 | 22.44 |
| FWD | 479 | 19 | 3.97 | **98** | **20.46** | 362 | 75.57 | 24.43 |

Positional spread: Superstar 4.86pp, Elite 13.56pp. Goalkeepers have the **highest** Elite rate,
reflecting the goalkeeper-specific shot-stopping and clean-sheet pathways; the defender rate rose
from 6.32% under the seven-criteria-only form because the defensive performance concepts and the
real-standings team route give defenders evidence routes the scoring, assist and G+A criteria never
could.

**By target-window length** — the censoring gradient, and the single most important confounder in
the study (§24):

| Target seasons *t* | Players | Elite | Elite % |
|---:|---:|---:|---:|
| 1 | 585 | 31 | **5.30** |
| 2 | 485 | 55 | 11.34 |
| 3 | 360 | 63 | 17.50 |
| 4 | 293 | 80 | 27.30 |
| 5 | 378 | 145 | **38.36** |

Ratio t5 : t1 = **7.24** for Elite and 35.0 for Superstar.

**Route usage among the 374 Elites** (every route is evaluated for every Elite, so counts sum to
more than 374; "sole route" means the player satisfies that route and no other):

| Route | Type | Elites | % of Elite | Sole route |
|---|---|---:|---:|---:|
| `ESTABLISHED_HIGH_LEVEL_PLAYER` | concept | **253** | 67.6 | **71** |
| `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` | concept | **148** | 39.6 | **31** |
| `MV_ELITE` | direct | **138** | 36.9 | **30** |
| `GA_ELITE` | direct | 61 | 16.3 | 3 |
| `TOTS_ANY` | direct | 61 | 16.3 | 9 |
| `SCORE_TOP5_ANY` | direct | 45 | 12.0 | 2 |
| `ASSIST_TOP_ANY` | direct | 39 | 10.4 | 4 |
| `BDOR_YASHIN_LIST` | direct | 25 | 6.7 | 2 |
| `CS_ELITE` | direct | 8 | 2.1 | 1 |

At concept level: `DIRECT ACHIEVEMENT` **237** (70 sole) · `ESTABLISHED_HIGH_LEVEL_PLAYER` **253**
(71 sole) · `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` **148** (31 sole). **153 Elites qualify
on exactly one route.** Concept overlaps: DIRECT ∩ ESTABLISHED 147, DIRECT ∩ PERFORMANCE 82,
ESTABLISHED ∩ PERFORMANCE 97, all three 62.

### 5.10 Verification, and what `Q1` superseded

Verified independently by `research/career_population_scope_audit/scripts/VERIFY_Q1.py`: **all
checks pass, 0 discrepancies, 18/18 regression cases.** The union of the three concepts is exactly
the 374-player Elite set, every Elite is in the union, and no Regular or Superstar is. The
Superstar set is byte-identical to the previously frozen baseline (symmetric difference 0), and
`Q1` is **label-for-label identical to `P1`**. Canonical artifact:
`research/career_population_scope_audit/data/verify_q1_player_level.csv`, 2,101 rows.

`Q1` supersedes, and none of these is active: the seven-criteria-only form (222 Elites at
≤ 25/0.005; 238 at ≤ 28/0.006), `H8`, `L`, `L+` (350), `M1` (373), the simplification baseline
(372), `P0` (375) and `P1` (374, same labels as `Q1`). Also superseded internally: the
`MULTI_EVIDENCE` 2-of-4 counter, `HIGH_MINUTE_STARTER`, `RECOGNISED_HIGH_IMPACT`, the
`SUCCESSFUL_TEAM_PLAYER` A/B/C tiers, the Tier 1 / Tier 2 route wrappers, the nine separate
same-form repeat rules, the near-full market branch, the `MV_ELITE` scaled-mean branch, and
market-value `CLUB_LEVEL` club strength.

**Benchmark coverage:** 77/81 reference Superstars (95.1%), 248/294 reference Elites (84.4%).

### 5.11 How the target enters the input files

Exactly one column, joined last:

```
final_class ∈ { Superstar, Elite, Regular }
    source: research/career_population_scope_audit/data/verify_q1_player_level.csv
    key:    wyscout_id
```

**No feature specified anywhere in this document reads it**, and no threshold, metric selection or
cut-point in the input design was chosen against it (§23). The only other interface between the
two sides is the coarse position convention, which §9 deliberately resolves in favour of the
population's mapping.

---

## 6. Hypotheses

### H1 — Observation horizon

> Early-career football performance contains predictive information about later career
> trajectory, and predictive performance improves as the observation window expands.

```
RS1  →  RS1–3  →  RS1–5          (primary, NBA-comparable)
         RS1–2                   (additional intermediate horizon)
```

Tested downstream by comparing the four horizons within each position under an identical
modelling pipeline. Two confounds must be reported alongside any result:

- **Information vs maturity.** A longer window adds both more observations *and* more of the
  player's career. A rise from RS1 to RS1–5 is not purely an information effect. The
  `age_at_first_observed_rs` feature and the entry-year distribution are the controls to report.
- **Window length is fixed, not observed.** Every eligible player has ≥6 research seasons, so
  no horizon is truncated for anybody. This is a strength of the eligibility rule: horizon
  comparisons are not contaminated by differential availability.

### H2 — Advanced and developmental information

> Advanced professional indicators, and information describing the player's development across
> the observed window, provide substantial explanatory value alongside traditional football
> statistics.

The candidate pool therefore spans six information domains:

```
traditional professional statistics
advanced professional statistics        (xG, xA, possession-adjusted, model-based)
participation / role
market-value information
competition-level context
development across the window           (multi-season horizons only)
```

Development is represented in **four** domains, all retained:

```
professional development      §18   4 concepts per position, form: last - mean(earlier)
role development              §19 1 concept, same form  (minutes_share_trend_h)
market-value development      §20   2 self-relative concepts (1 at RS1-2, see below)
competition-tier development  §21   1 ordinal concept       (tier_direction_h)
```

**Market-value development is deliberately two concepts, not one trajectory number**, because it
answers two different questions that diverge as the window lengthens:

```
mv_recent_change_h   = log(MV_last) - log(MV_previous_RS)
                       "what happened economically in the latest observed step?"

mv_vs_prior_peak_h   = log(MV_last) - max( log(MV) over earlier observed Research Seasons )
                       "is he above, at, or below the highest level he previously reached?"
```

Both compare the player **only to himself**, so both are RAW-safe under the §6 pre-split rule.
At RS1–2 they are **arithmetically identical** — there is a single earlier observation, so the
previous Research Season *is* the prior peak — and only one column is exported there (§20.4).
All other development domains carry one concept each. Full specification and the measured
correlations are in §20.

**H2 is not implemented as an ablation experiment.** As in the NBA methodology, all approved
candidate information enters the pool and the downstream feature selection plus model
importance / SHAP answers which domains matter. Nothing in this stage pre-judges that.

### H3 — Temporal / era adjustment

> Bringing historical measurements onto a common temporal scale improves prediction.

The study splits into two parallel experiments **after** this shared stage:

```
Experiment 1    RAW historical representation
Experiment 2    TIME-ADJUSTED historical representation
```

Both start from the **same candidate concepts** and run the **same downstream pipeline**, but
feature selection runs independently in each, so they are not required to end with the same
selected features.

#### Why the hypothesis is non-trivial — measured era drift

Mean values across the eligible panel by calendar season. The 2015 and 2025 entry cohorts are
**not measured on the same scale**:

| Metric | 2015 | 2020 | 2025 | Change |
|---|---:|---:|---:|---|
| `PAdj Interceptions` | 5.63 | 4.89 | 4.32 | **−23%** |
| `Progressive passes per 90` | 7.42 | 6.16 | 5.96 | **−20%** |
| `Non-penalty goals per 90` | 0.126 | 0.111 | 0.105 | −17% |
| `Save rate, %` | 72.10 | 68.31 | 67.26 | −4.8 pp |
| `Accurate passes, %` | 80.31 | 81.94 | 82.56 | +2.3 pp |
| `xG per 90` | 0.130 | 0.131 | 0.130 | stable |
| mean `log(market value)` | 15.30 | 15.61 | 15.30 | non-monotone, peak 15.84 in 2018 |

Two readings, both of which H3 must survive:

1. **A cohort confound.** RS1 falls in a different calendar year for every player, so a raw
   model can learn *"players whose RS1 was early have high progressive-pass numbers"* — a
   measurement-regime fact, not a player fact.
2. **Part of the drift is definitional, not footballing.** A monotone 20–23% fall in
   `Progressive passes per 90` and `PAdj Interceptions` while `xG per 90` stays flat looks like
   a provider re-specification rather than a change in the game. An adjustment made *within the
   contemporaneous pool* absorbs definitional and footballing drift alike without needing to
   tell them apart — which is the argument for the normalisation axes below.

#### Adjustment axes — direction agreed, formula deliberately open

**Professional metrics** are to be adjusted within:

```
same league  ×  same coarse position  ×  calendar season
```

relative to a common anchor season. **Tier is not an axis.** A historical Serie A forward is
adjusted against Serie A forwards of that season, never pooled with Championship forwards.
Using the league itself as the axis is strictly finer than using the tier, and it keeps the
adjustment free of any assumption about how much "better" one tier is.

**Market value** is to be adjusted within:

```
calendar season  ×  coarse position
```

relative to a common anchor season. League is not an axis here: valuation is set in a single
global market, not per competition.

**Deliberately unresolved, to be audited inside Experiment 2:** the anchor/reference season; the
professional-stat adjustment formula; whether mean-ratio, median-ratio, z-score, quantile
mapping or another method is preferable; and the market-value adjustment formula.

#### The pre-split rule that governs this document

> **The RAW candidate pool must not already contain any feature that performs temporal
> normalisation.**

This rule has a concrete consequence, applied in §20: **season-relative positional
percentile / rank representations of market value are removed from the RAW pool.** A feature
computed as a percentile within `season × position` *is* a temporal normalisation. Leaving it in
Experiment 1 would hand Experiment 1 part of the very treatment H3 exists to test, and the
comparison would understate the adjustment's effect. See §20.1.

---

## 7. Observation horizons

```
RS1       the rookie Research Season
RS1–2     the first two
RS1–3     the first three        } NBA-comparable
RS1–5     the first five         } NBA-comparable
```

`RS1`, `RS1–3`, `RS1–5` are the NBA-comparable horizons. **`RS1–2` is a football-study
extension**: football careers re-price and re-level much faster than NBA careers, and a
two-season window is a realistic scouting decision point. It is reported as an additional
intermediate horizon, not as a replacement for either neighbour.

Crossed with four positional groups:

```
4 horizons × 4 positions = 16 candidate modelling files
```

One row per player per file. The class column `final_class` is joined **last**, after the
population definitions freeze.

---

## 8. Raw data and source-column audit

Full machine-readable audit: `u4_column_audit.csv` in the working substrate. Inside the universe,
**every Wyscout metric has a null fraction of 0.00** — the coverage problems are elsewhere.

### 8.1 Column families and their aggregation class

| Family | n | Example | Aggregation class |
|---|---:|---|---|
| Accumulators | 17 | `Goals`, `Minutes played`, `Clean sheets` | sum |
| Per-90 rates | 57 | `xG per 90`, `Dribbles per 90` | minutes-weighted mean |
| Percentages | 24 | `Accurate passes, %`, `Save rate, %` | numerator/denominator reconstruction |
| Possession-adjusted | 2 | `PAdj Interceptions` | minutes-weighted mean |
| Volume-weighted averages | 2 | `Average long pass length, m` | event-volume-weighted mean |
| Profile attributes | ~12 | `Height`, `Foot`, `Birthday` | highest-minutes context |
| Transfermarkt enrichment | 16 | `mv_end_eur`, `tm_prior_move_count` | per-feature (§12, §20) |

**All 24 percentages have a reconstructable volume partner.** This matters: it means percentage
aggregation is exact at both the within-season and the across-horizon level, and never has to be
approximated by a weighted average of percentages.

### 8.2 Structural vs real missingness — the inconsistency to handle

The goalkeeping block is structurally inapplicable to 92.8% of rows, but the source encodes that
inapplicability **two different ways**. Code checking only one will silently do the wrong thing:

| Columns | For an outfielder | Consequence |
|---|---|---|
| `Conceded goals per 90`, `Shots against per 90`, `Prevented goals`, `Prevented goals per 90`, `Exits per 90` | **null** (92.83%) | a null-based dead-column test finds these |
| `Save rate, %`, `Clean sheets`, `Conceded goals`, `Shots against`, `xG against`, `xG against per 90` | **structural zero** (92.8%) | a null-based test **misses** these entirely |

The dead-column rule must therefore be *"≥90% null **or** structurally zero for this position"*.
Because the pools in §13–13 are explicit and position-specific, **no imputation decision is
needed**: the GK block never appears in a DEF/MID/FWD file, and the outfield blocks never appear
in the GK file.

### 8.3 Real missingness, stable across seasons

`Free kicks per 90`, `Direct free kicks per 90` and `Direct free kicks on target, %` are null on
**7.0–7.5% of qualifying rows in every one of the eleven seasons** — a genuine per-row gap, not a
late-introduced column. All three are excluded from the pools on other grounds anyway.

Profile coverage degrades only in the newest cohort (`Height` zero on 1.4% of 2024 and 4.0% of
2025 rows; `Weight` 1.6% / 5.6%). On the **eligible panel**, where attributes come from the
highest-minutes context across many seasons, this resolves to Height **100%**, Weight 99.6%,
Foot **100%**.

### 8.4 Duplicate and near-duplicate concepts

Measured on the consolidated eligible panel, per position. This is a duplicate-*concept* audit
for pool design — it is **not** feature selection, and no target label was consulted.

| Redundant pair | \|r\| | Keep | Reason |
|---|---:|---|---|
| `Aerial duels per 90.1` ↔ `Aerial duels per 90` | **1.000** | the first | byte-identical export artefact |
| `Short / medium passes per 90` ↔ `Passes per 90` | .985–.989 | `Passes per 90` | short/medium *is* most passing |
| `PAdj Sliding tackles` ↔ `Sliding tackles per 90` | .977–.988 | neither | tackling carried by defensive duels |
| `Received passes per 90` ↔ `Passes per 90` | .969–.975 | `Passes per 90` | involvement measured once |
| `Non-penalty goals per 90` ↔ `Goals per 90` | .959–.977 | NPG (MID/FWD), Goals (DEF) | penalties are a role artefact |
| `Offensive duels per 90` ↔ `Dribbles per 90` | .935–.957 | by position | same 1v1 action counted twice |
| `Deep completed crosses per 90` ↔ `Crosses per 90` | .924–.951 | `Crosses per 90` | subset of the parent |
| `Accurate short / medium passes, %` ↔ `Accurate passes, %` | .940–.947 | `Accurate passes, %` | same |
| `Successful attacking actions per 90` ↔ `Dribbles per 90` | .925–.937 | `Dribbles per 90` | composite of kept components |
| `PAdj Interceptions` ↔ `Interceptions per 90` | .913–.937 | `PAdj Interceptions` | possession-adjusted is correct |
| `Vertical passes per 90` ↔ `Passes per 90` | .910–.947 | `Passes per 90` | same |
| `Progressive passes per 90` ↔ `Passes to final third per 90` | .806–.893 | `Progressive passes per 90` | general progression concept |
| `Key passes per 90` ↔ `xA per 90` | .814–.867 | `xA per 90` | model-based, more stable |
| `xG against per 90` ↔ `Shots against per 90` *(GK)* | .881 | `xG against per 90` | carries shot quality faced |
| `Smart passes per 90` ↔ `Through passes per 90` | .764–.882 | `Smart passes per 90` | one line-breaking-pass metric |
| `Deep completions per 90` ↔ `Passes to penalty area per 90` | .676–.791 | `Passes to penalty area per 90` | clearer concept |
| `Accelerations per 90` ↔ `Progressive runs per 90` | .680–.745 | `Progressive runs per 90` | outcome, not raw motion |
| `Exits per 90` ↔ `Aerial duels per 90` *(GK)* | .710 | `Exits per 90` + win % | GK box control measured once |
| `minutes_share` ↔ `Minutes played` ↔ `Matches played` | .854–.998 | `minutes_share` | **one concept, one column** |

### 8.5 Low-information columns excluded on their own distributions

`Red cards` / per 90 (85.2% zero) · `Head goals` / per 90 (75.6%) · `Third assists per 90` (66.1%)
· `Corners per 90` (61.4%) · `Second assists per 90` (56.2%) · `Penalties taken` (88.4%) ·
`Penalty conversion, %` (90.4%) · `Direct free kicks on target, %` (79.6% zero + 7.2% null) · the
four flank-split crossing columns (25–40% zero, redundant with `Crosses per 90`) ·
`Crosses to goalie box per 90` (34.3%).

### 8.6 Columns built for other project targets — not reusable here

The four `Final Vector - {GK,DEF,MID,ATT}.csv` files (238 / 265 / 234 / 286 features) are the
A1–A7 **market-value** vectors. Their block 6 is effectively every Wyscout column for every
position — MID and ATT are identical lists apart from penalties — which is exactly the
kitchen-sink this stage must avoid. Their blocks 3, 4, 7, 8, 13, 15 are cutoff-cohort and
peer-fold constructions that would leak or be undefined on a Research-Season clock. **Use them as
a reference for which columns exist, never as a candidate pool.**

Also excluded: everything prefixed `A_` / `R_` / `P_` / `V_` in those files; `log_v_cut`,
`stale_cut`, `season_delta`, `peak_ratio`, the `ec_*` and `mv_*` trajectory blocks; `oof_B1/B2/B3`,
`b4_*`, `b7_*`, `PL_CANON`, `pl_*`, `ctier_*`; everything under `production_vectors/`,
`production_professional/`; and all of `awards_and_extra_data_collection/`, which is the **target**
substrate.

### 8.7 Three things that cannot be built — reported, not approximated

| Requested concept | Finding |
|---|---|
| **starts / start share** | **No `starts` field exists for domestic league seasons.** The Wyscout league-season schema carries `Matches played` and `Minutes played` and nothing else on availability. `matchesStarted` exists only in `tournament_detail.csv`, which covers 17 continental and international competitions and **no domestic league**. The nearest honest substitute is `minutes_per_appearance`, which is in the common pool. |
| `Recoveries per 90`, `Clearances per 90` | **Do not exist in this schema.** Clearances have no counterpart; recoveries are partly carried by `Interceptions per 90` and `Defensive duels per 90`. |
| non-penalty **xG** | **Does not exist.** `Non-penalty goals` exists; non-penalty *expected* goals does not. `xG per 90` therefore includes penalty xG and is read alongside `Non-penalty goals per 90`. |

---

## 9. Position definition

> **FROZEN.** `position_h` — the coarse position with the largest total minutes inside the
> observed horizon only — is the file-assignment rule. Career-wide position is **never** used to
> assign a player's input file. This was the last open methodological conflict in the
> specification and it is now closed.

### The rule — frozen

> A player's coarse positional group for a horizon is the **pitch-area position in which he
> played the majority of his minutes inside that horizon only**.

```
1. Coarsen `Primary position` on every club-league-season row to GK / DEF / MID / FWD.
2. Sum `Minutes played` by (player, coarse position) over the horizon's Research Seasons only.
3. Assign the position with the largest total. Record `pos_dominant_share` beside it.
4. Tie-break (never yet needed): more minutes in the latest horizon season,
   then GK > DEF > MID > FWD as a deterministic final fallback.
```

### The mapping — population-compatible

```
GK   GK
DEF  CB LCB RCB LCB3 RCB3 LB RB LB5 RB5 LWB RWB
MID  DMF LDMF RDMF CMF LCMF RCMF LCMF3 RCMF3 RMF LMF  +  AMF LAMF RAMF
FWD  LW RW LWF RWF CF SS
```

**`AMF` / `RAMF` / `LAMF` → MID.** This is the mapping used by `a1_build_panel.py` `role()`,
which is the mapping the frozen population was built with. The production pipeline's
`s2d2_rebuild.py` `POSFAM` map sends the same three codes to **ATT** instead. The two disagree on
**5,409 of 47,572 universe rows (11.4%)** and on nothing else — the disagreement is entirely the
attacking-midfield codes. Because the label file's positional criteria (`GA_ELITE`, `CS_ELITE`,
the MID/FWD scoring and assist routes) were evaluated under the MID reading, **this stage must
use the population mapping.** Coverage: 99.91% of universe rows resolve; the 43 that do not
(0.09%) include no eligible player.

### Edge cases — measured, not assumed

| Case | RS1 | RS1–2 | RS1–3 | RS1–5 |
|---|---:|---:|---:|---:|
| Exact ties at the top | **0** | **0** | **0** | **0** |
| Dominant share < 0.50 (plurality, not majority) | 0 | 0 | 12 | 15 |
| Median dominant share | 1.00 | 1.00 | 1.00 | 1.00 |

The rule is effectively unambiguous: most players are single-position within a horizon, the tie
branch has never fired, and the handful of genuine plurality cases are surfaced by
`pos_dominant_share` rather than hidden.

All four figures are recomputed under the frozen `Q1` population and are **unchanged** from the
earlier pass, because position assignment does not depend on the class label.

**The NBA study resolves position the same way.** It retains "the most frequently played position
within the aggregation period ... to represent the player's primary role during early career
development" (§2.1). Our rule differs only in resolving on **minutes** rather than frequency,
which is strictly better where it differs: a player can appear more often in one role while
playing most of his minutes in another, and minutes are the exposure that actually generated the
per-90 statistics in the pool.

> **Implementation note — compute at row level, not from the consolidated season.** The sum in
> step 2 must be taken over the **club-league-season rows**, pairing each row's own coarsened
> `Primary position` with that row's own `Minutes played`. Taking the position from the
> consolidated Research Season's attribute row instead (the highest-minutes context of §10.2) and
> multiplying by the season total gives a different answer for multi-competition Research
> Seasons, where the two rows can carry different positions. The v1/v2 schema table was built the
> second way and its DEF/MID/FWD row totals were wrong by up to 3 players per file; §25.2 is now
> computed the first way, as written here. GK was unaffected at every horizon.

### Why horizon-restricted, despite disagreeing with the label's position

The frozen label file's `position` is **also** a minutes-majority assignment, but computed over
the player's **entire qualifying career** (`b2_labels_fixed.py` lines 52–58). Measured
disagreement with the horizon-restricted assignment:

| Horizon | Players assigned differently | Share |
|---|---:|---:|
| RS1 | **254** | 12.1% |
| RS1–2 | 210 | 10.0% |
| RS1–3 | 166 | 7.9% |
| RS1–5 | **90** | 4.3% |

GK agrees 135 / 135 at every horizon; the disagreement is entirely MID ↔ FWD and MID ↔ DEF.

**Horizon-restricted is the methodologically correct choice**, for three independent reasons:

1. **It is observable.** The career-wide position reads Research Seasons inside the target
   window. Using it to route a player into an input file imports post-horizon information into
   the design — the same class of defect as the project's confirmed `age_first_top3` leak, which
   was a career-wide minimum that collapsed from +0.078 to +0.0001 once windowed.
2. **It is deployable.** At prediction time for a real rookie, the career-wide position does not
   exist. A model whose file assignment depends on it cannot be used for its stated purpose.
3. **It matches the research question.** The question is what a player's *first seasons* say.
   The positional group is part of the early-career description, not part of the answer.

**The consequence must be reported in the paper, not hidden.** For those players, the positional
criteria that determined their class were evaluated under a different positional reading than the
file they sit in. `pos_label_mismatch` is therefore carried in every file as an **audit-only
column**, so the effect can be measured and quoted.

> `pos_label_mismatch` must never be used as a model feature. It is a function of the label's
> position, which is a function of the target window.

---

## 10. Player × Research-Season construction

### 10.1 The structural finding — the problem is smaller than expected

Inside the eight research competitions there are **47,568 distinct (player, league, season)
groups and only 4 duplicate rows**. Cross-checked against `PRODUCTION_SPELLS.parquet`: of 47,539
universe spells, a (player, season, competition) triple has exactly **one** club in **47,537**
cases.

> **Wyscout has already consolidated intra-league mid-season transfers into a single row**,
> labelling it with one club.

So *"multiple clubs in one Research Season"* reduces, inside this universe, to *"**multiple
leagues** in one Research Season"*: 1,272 player-seasons in two leagues and 1 in three, out of
46,294 — **2.75%**, of which 593 cross the Tier 1 / Tier 2 boundary. On the eligible population:
**175 of 16,369** research seasons.

The cost, which must be documented as a limitation: **an intra-league January move cannot be
detected from Wyscout at all**, and the club label for such a season is whichever club the export
chose.

### 10.2 The consolidation rules — reused, not redesigned

These are the Part-A/A6 rules already implemented and validated in the project at
**`C:\ml_work\mv_panel\s2d2_rebuild.py` lines 86–240**, applied at the **(player × Research
Season)** grain instead of (production id × calendar season).

| Family | n | Rule |
|---|---:|---|
| Accumulators | 17 | `sum(min_count=1)` |
| Per-90 and possession-adjusted | 59 | `Σ(x·min) / Σ(min where x is non-null)` — minutes-weighted, **never** an arithmetic mean of club rows |
| Percentages | 24 | Reconstruct, aggregate, recompute: `den = partner_per90 · min/90` (or the partner accumulator), `num = x/100 · den`, `den` masked where `x` is null, result `100 · Σnum / Σden` |
| Volume-weighted averages | 2 | Event-volume-weighted mean — **see the correction below** |
| Profile attributes | — | Taken from the **highest-minutes context** of the Research Season |

The percentage partner map is the existing `partner()` function: strip `, %`, strip a leading
`Accurate ` / `Successful `, strip a trailing ` won`, then look for `<base> per 90`, with five
explicit specials — `Goal conversion, %`→`Shots per 90`, `Shots on target, %`→`Shots per 90`,
`Save rate, %`→`Shots against per 90`, `Penalty conversion, %`→`Penalties taken`,
`Direct free kicks on target, %`→`Direct free kicks per 90`.

### 10.3 Required corrections to the reused logic

| Item | Change |
|---|---|
| **`Average long pass length, m` weighting** | The existing code weights **both** `Average …, m` columns by total pass volume `Passes per 90 · min/90`. `Average long pass length, m` must be weighted by **long-pass volume** `Long passes per 90 · min/90`. Material: this is a core GK metric and a GK development metric (§18). `Average pass length, m` keeps total-pass weighting and is not in any pool. |
| **`POSFAM` / `fam()`** | Replace with the population-compatible mapping (§9): `AMF`/`RAMF`/`LAMF` → MID. |
| **`pos_family` career-carry** | The existing code carries a player's *latest* resolved family backwards when a row is unresolved — future information. Replace with horizon-restricted minutes aggregation (§9). |
| **`moved_mid_season`** | Defined as `n_clubs > 1`. Inside this universe that can only fire for a cross-*league* move (§10.1), so the name is wrong and the signal is near-empty. Not used; replaced by §17. |

### 10.4 Why consolidation, and not the alternatives

Settled by **prior measurement in the project**, not re-litigated here
(`feature engineering/FEATURE_ENGINEERING_PLAN.md` §A5). Measured head-to-head on a different
target but the same input data:

| Representation | All | Movers | Non-movers |
|---|---:|---:|---:|
| **consolidated + context block** | **0.8116** | **0.7581** | 0.8157 |
| per-row, minutes-weighted | 0.8114 | 0.7521 | 0.8162 |
| per-row, simple mean | 0.8116 | 0.7536 | 0.8162 |
| per-row, highest-minutes row only | 0.8110 | 0.7476 | 0.8162 |

Consolidation wins overall **and** on the movers it was meant to help. Also rejected there, on
measurement: signed transfer direction, `tier_delta`, fee and move timing at **+0.0000 R²**;
best-tier / worst-tier split stat lines neutral-to-negative at every tier gap and every position;
tier-relative z-scored performance the same.

The mechanism behind the split-stat-line failure is sample size: in seasons with a tier gap ≥2,
the best-tier context holds a **median of 335 minutes**, 57.4% of them under 450. Per-90 rates on
that sample are mostly noise.

### 10.5 Movement context preserved through consolidation

**Consolidation must preserve observable competition-movement context, not erase it.** The
per-Research-Season substrate below is computed from the surviving spells *before* the stat lines
are merged, and is carried forward alongside them:

| Substrate field | Definition | Consumed by |
|---|---|---|
| `n_universe_leagues` | distinct universe competitions the player appeared in that Research Season | audit/substrate only — it fed the now-**removed** `league_changed_in_horizon_h` (§17.5) and is retained because the PRE-AGG substrate needs league identity for the temporal adjustment |
| `n_tiers` | distinct tiers appeared in that Research Season | audit; the mixed-tier case behind `tier1_minutes_share` ∈ (0,1) |
| `tier1_minutes_share` | Tier-1 minutes ÷ all universe minutes that Research Season | `tier1_minutes_share_horizon` (§17.4) |
| `tier_main` | tier of the competition with the most minutes that Research Season | `tier_direction_horizon` (§21) |
| `season_minutes` | Σ minutes across the Research Season's spells | `minutes_share_horizon`, all minutes weighting |
| `season_avail_minutes` | Σ `max(Matches played) × 90` over the competitions played | `minutes_share_horizon`, `weakest_season_minutes_share_horizon` |
| `on_loan_any` | any spell flagged on loan | audit only — **not** a model feature |

Only the subset named in §17 becomes a model column. **Separate club-specific stat lines are not
kept** (§10.4) — the movement information is retained as context, not as parallel performance
vectors.

### 10.6 The structural limitation, stated precisely

Three statements, in decreasing strength. The specification claims only the first two.

1. **A player who actually played in two different universe competitions in one Research Season
   is detectable.** He produces two league-season rows, and `n_universe_leagues = 2`. This occurs
   for 1,273 of 46,294 universe player-seasons (**2.75%**) and 175 of 16,369 eligible-population
   Research Seasons.
2. **A cross-tier split inside a Research Season is detectable, through actual minutes in the two
   competitions.** `tier1_minutes_share` then takes a value strictly between 0 and 1, and the
   split is quantified rather than merely flagged. This occurs for 593 universe player-seasons;
   on the eligible population it affects 10 players at RS1 rising to 50 across RS1–5 (§17.7).
3. **An intra-league club transfer is generally *not* reliably reconstructable from the Wyscout
   performance rows.** Wyscout has already consolidated most intra-league club changes into a
   single league-season row, labelled with one club — verified at 47,537 of 47,539 universe
   spells carrying exactly one club per (player, season, competition) (§10.1).

> **The model therefore does not have complete club-transfer information, and this document does
> not claim that it does.** What the competition-context features describe is the **competitive
> environment the player actually played in** — which competitions, at which tier, for how many
> minutes — and nothing more.

**Transfermarkt transaction mechanics are not model features.** Whether a move was permanent, a
loan, a loan return, a January deal or a free transfer is a contractual fact about a transaction,
not a description of the environment in which performance was produced. `transfers.csv` remains
available **internally** for chronology if a future revision needs it, and was used in the audit
of §17.7 to establish that intra-season direction is not recoverable; it contributes **no model
column** (§17.6).

---

## 11. Horizon aggregation rules

One row per player per horizon. **One rule per feature type, applied without exception.**

| Feature type | Rule | Why, and what was measured |
|---|---|---|
| Per-90 rates, PAdj | **Minutes-weighted mean** across horizon seasons | The correct estimator, free, and the **same** rule used within a season — one concept, one formula at both levels. Against a plain mean it agrees at r 0.988–0.997 for most metrics but diverges most where it matters: `Save rate, %` r **0.938–0.955**, mean absolute difference 0.11–0.13 sd — precisely the GK case where one thin season would otherwise distort the aggregate. |
| Percentages | **Denominator reconstruction** across horizon seasons | Measured against the true reconstructed value: minutes-weighting is off by **0.24–0.65 pp**, a plain mean by **0.50–1.08 pp**. Reconstruction is exact, and the partner map already exists, so there is no reason to approximate. |
| Volume-weighted averages | Event-volume-weighted mean — **long-pass** volume for `Average long pass length, m` | Consistent with the corrected within-season rule (§10.3). |
| Participation / exposure | **Ratios of summed exposure**: `minutes_share_horizon` = Σ minutes ÷ Σ available minutes; `minutes_per_appearance_horizon` = Σ minutes ÷ Σ matches. `weakest_season_minutes_share_horizon` is a **min** | Ratios of sums, never means of ratios. The *min* is the one place a non-mean aggregate earns its column — it is the reliability signal, which no mean can express. |
| Market-value level | **Latest** observed horizon season | Mean and max are near-duplicates of each other (r 0.985) and of the last value (0.915). The end-of-horizon state is the decision-relevant one and the only one available at deployment. |
| Cumulative market history | **Latest** cumulative value of `tm_prior_paid_transfer_count` | Already a cumulative career count; summing would double-count. |
| Injuries | **Sum** of `inj_days_out` | Total time lost is the quantity of interest. |
| Age | **Anchored to RS1** | Must not be averaged, or it becomes a restatement of horizon length. |
| Tier exposure | **Horizon minutes ratio** — Tier-1 minutes ÷ all horizon minutes | §17.4. |

| Accumulators (goals, minutes, matches, …) | **Not exported as features** — retained only as weights and denominators | Every season total is a minutes artefact, and `minutes_share_horizon` already carries exposure at r 0.94–0.95 with raw minutes. |

**Deviation from the NBA study, stated deliberately.** The NBA paper computes **arithmetic means**
across the selected seasons for numerical performance indicators and cumulative totals for counts
(§2.3, deviation 2). We do not, because football exposure is far more unequal than basketball
exposure — the qualifying floor is 450 minutes against a ~3,400-minute maximum — so an unweighted
mean of per-90 rates lets a thin season dominate a player's aggregate. The measurements above are
the warrant for departing.

**Internal-consistency check.** Three properties hold across §10 and §11 by construction: every
rate is minutes-weighted at both levels; every percentage is denominator-reconstructed at both
levels; and no quantity appears twice in two different aggregations (there is no `*_mean` and
`*_last` pair for the same concept anywhere in the schema).

---

## 12. Common candidate pool

Information applicable to all four positions: **9 columns at RS1, 10 at the multi-season
horizons** (revision 2). Each answers a different question; §8.4 governs what was dropped.

```
RS1 (9)
    age_at_first_observed_rs
    height_cm
    minutes_share_horizon
    minutes_per_appearance_horizon
    mv_log_last_horizon
    prior_paid_transfers_horizon
    prior_max_paid_transfer_fee_log_horizon
    inj_days_out_horizon
    tier1_minutes_share_horizon

RS1-2 / RS1-3 / RS1-5 (10)
    the nine above, plus weakest_season_minutes_share_horizon
```

**Removed in revision 2 and not present anywhere:** `foot_is_left` (§12.1) and
`league_changed_in_horizon_h` (§17.5).

### 12.1 Profile — 2

| Column | Definition | Why |
|---|---|---|
| `age_at_first_observed_rs` | **Exact continuous** years from `Birthday` to the start of the **first observed** Research Season (1 July of the RS1 season). **Never rounded; anchored at RS1, so it is numerically identical for the same player in the RS1, RS1–2, RS1–3 and RS1–5 files.** | **Essential, and a deliberate deviation from the NBA study, which excluded age, height and weight (§2.3)** — NBA entry is age-banded by the draft, football has no draft. The name says *first observed* deliberately: the corpus begins in 2015/16, so for the ~50% of players whose RS1 is 2015 this is the first season **observable in the corpus**, not necessarily their true first qualifying universe season. Age at entry ranges **16–35** (mean 23.45) in the eligible population — the dominant career-stage confound and the control for H1. Derived from `Birthday` rather than the raw `Age` column, which sits ~0.63 y ahead of the season start with sd 0.33. `Birthday` coverage is complete on the eligible panel. |
| `height_cm` | Highest-minutes context. | 100% coverage; real football meaning for GK and for aerial duels. |

> **`foot_is_left` was REMOVED in revision 2 and is no longer a candidate feature.** It is not
> retained as an audit column either. The revised common block is deliberately confined to
> variables with a clear relationship to career trajectory, exposure, professional performance,
> competitive context, market history or development; dominant foot does not meet that bar for a
> disciplined shared pool. **No alternative foot representation replaces it.**

**`Weight` excluded**: no independent football rationale beyond height, and 0.37% zero.
**Nationality (`Birth country`, `Passport country`) excluded**: high cardinality on 2,101 rows,
never used by the project, and a protected-attribute proxy with no mechanism linking it to the
target that competition context does not already carry.

### 12.2 Participation / role — 2 at RS1, 3 at multi-season

| Column | Definition | Why |
|---|---|---|
| `minutes_share_horizon` | `Σ minutes over the horizon ÷ Σ available minutes`, where available minutes per league-season = `max(Matches played) × 90`. Clipped to [0, 1.05]. | **The single participation level feature.** Must be a share, not raw minutes: the Championship plays 46 league matches to the Bundesliga's 34, so raw minutes are not comparable across the two tiers. Replaces `Minutes played` (r 0.94–0.95) and `Matches played` (r 0.85–1.00). The denominator convention is the one the frozen labels already use (`b2_labels_fixed.py` lines 44–47); reproducing `mean_top5_minutes_share` from it matches the frozen file exactly for 81.1% of players and within 0.01 for 83.9%. |
| `minutes_per_appearance_horizon` | `Σ minutes ÷ Σ matches` over the horizon. | The only available proxy for starter-vs-substitute, since no `starts` field exists (§8.7). Genuinely distinct for **GK (r 0.21** with minutes share) and **DEF (0.69)**; weaker but retained for MID (0.80) and FWD (0.84). |
| `weakest_season_minutes_share_horizon` | The **minimum** single-season `minutes_share` inside the horizon. *Omitted at RS1 — it equals `minutes_share_horizon`.* | Addresses the project's measured **~900-minute reliability threshold**: it tells the model which players have a thin season dragging their per-90 rates around, without dropping those rows. The qualifying bar is 450 minutes, so such seasons are in the data by design. |

### 12.3 Market-value level — 1

| Column | Definition | Why |
|---|---|---|
| `mv_log_last_horizon` | `log(mv_end_eur)` of the last horizon season, falling back to `mv_start_eur`. | A compact, self-contained absolute level. Log is required and sufficient: raw skew **3.45** → log skew **−0.25**. |

**Revised from the earlier draft.** `mv_pos_pctile_last_h` has been **removed** — it is a
`season × position` normalisation and therefore violates the H3 pre-split rule (§6, §20.1). Also
excluded as near-duplicates: MV mean (r 0.915 with last), MV max (0.985 with mean), world rank
(0.949 with positional rank).

### 12.4 Market history — 2

**Revision 2 added the second column.** The two describe prior transaction history on two
different scales — *how often* the market has paid for this player, and *how much* at its peak —
and together they are the whole of the prior-transaction block.

| Column | Definition | Why |
|---|---|---|
| `prior_paid_transfers_horizon` | `tm_prior_paid_transfer_count` read off the **last** horizon season's row. | *"The market has already paid a fee for him"* as a discrete career-event **count**, distinct from the MV level. The project measured this block at +0.0017 to +0.0038 incremental, positive in all folds. |
| `prior_max_paid_transfer_fee_log_horizon` | `log1p(tm_prior_max_fee_eur)` read off the **same last horizon season's row**. | The **magnitude** of the market's largest prior commitment, which the count cannot express: one €60m transfer and one €200k transfer both give a count of 1. Correlated with the count at only **0.775** on the universe rows, so it is not a restatement. `log1p` because the raw distribution is extreme (0 … €222m, skew **5.12**; log1p skew **−0.33**), and because `log1p(0) = 0` maps "no prior fee-paying transfer" to exactly zero without a special case. |

**Both read the same field at the same point in time**, so the two are exactly comparable.

#### Verified source semantics — not assumed

`tm_prior_max_fee_eur` was checked against the Transfermarkt source before use, because equivalence
with the count's cutoff could not be taken on trust:

| Check | Result |
|---|---|
| Same cutoff as the count? | Yes — both are built from everything documented up to `transfer_history_cutoff` = `season_start + 2 months`, resolved per league-season in `_seasons_dates_mapping/map_season_windows.csv` |
| Null handling | **0 nulls** in 47,572 universe rows. The field is `0`, never null, when no qualifying transfer exists |
| Zero agreement with the count | `max_fee == 0` **exactly** when `paid_count == 0` — 18,968 rows each, symmetric difference **0** |
| Cumulative? | Ordered by `transfer_history_cutoff`, the value **never decreases** for any of the 14,014 players — it is a cumulative running maximum |
| Time-valid? | Every `tm_prior_max_fee_date` ≤ its row's cutoff — **0 violations** in 28,604 dated rows. No post-cutoff transfer can contribute |
| Reproducible from source? | Recomputed from `Values_Transfers_Injuries/transfers.csv` under the rule *permanent (not loan) transfer with `fee_eur > 0`, dated ≤ cutoff* — **400 / 400 sampled rows exact**, for both the max fee and the count |

Excluded, so that prior transaction history is exactly two columns: `tm_prior_last_paid_fee_eur`
(last fee — a recency variant of the same quantity), any mean or sum of fees, and
`tm_prior_move_count` (counts loans and administrative endpoints; 99.4% non-zero here, so
near-constant).

### 12.5 Availability — 1

| Column | Definition | Why |
|---|---|---|
| `inj_days_out_horizon` | `Σ inj_days_out` over the horizon seasons. | One column for an otherwise invisible dimension. **Caveat carried forward:** a zero means *"no documented injury"*, not *"no injury"* — 46.1% of rows are zero — so this is a **lower bound**, and must be described as such in the paper. |

### 12.6 Tier / competition context — 1 at RS1, 1 + 1 development at multi-season

Specified in §17. `tier1_minutes_share_horizon` at every horizon; `tier_direction_horizon`
(development) at multi-season horizons only. **`league_changed_in_horizon_h` was removed in
revision 2** — see §17.5.

---

## 13. GK professional pool

**12 professional columns** (revision 3: +1). Built on the project's measured finding that **goalkeeper
distribution is ambition, not accuracy** — high volume with low accuracy scored +0.048 against
high-volume/high-accuracy at +0.012, and `Average long pass length, m` is a top-three GK signal
overall.

| Block | Columns | Notes |
|---|---|---|
| **Shot stopping — 4** | `Save rate, %` · `Prevented goals per 90` · `Conceded goals per 90` · `xG against per 90` | Raw stopping and xG-adjusted stopping are a standard pair (r 0.757). `xG against per 90` is the **workload-quality** term and replaces `Shots against per 90` (r 0.881). |
| **Clean-sheet outcome — 1** | `clean_sheet_rate` = `Clean sheets ÷ Matches played` | **Retained as a dimension in its own right**, per §11 of the brief. A rate, not the raw count, which is a minutes artefact. Only −0.62 with `Conceded goals per 90`, so it is not a restatement of shot-stopping: it carries the team-outcome dimension that the `CS_TOP2_TWICE` / `CS_ELITE` target routes are built on. |
| **Distribution — 5** | `Passes per 90` · **`Accurate short / medium passes, %`** · `Long passes per 90` · `Average long pass length, m` · `Accurate long passes, %` | Volume and **range** primary for the long game, plus — **revision 3** — the **short build-up** term. `Progressive passes per 90` dropped (r 0.967 with long passes for GK). **Overall** pass accuracy is still excluded: for a keeper it blends the five-metre pass under pressure with the 60-metre kick into one number, and the long half is already measured separately; `Accurate short / medium passes, %` is the half that was missing. |
| **Box control — 2** | `Exits per 90` · `Aerial duels won, %` | Sweeper-keeper reach plus success in the air. GK aerial **volume** dropped (r 0.710 with exits). |

**Excluded for GK:** all shooting, crossing, dribbling, carrying, key-pass, xA, touches-in-box and
set-piece columns — the project's structural audit finds **42 dead columns** for GK;
`Interceptions per 90` / `Successful defensive actions per 90` (r 0.991 with each other for GK and
largely artefactual for a keeper); `Yellow cards per 90` (63.6% non-zero, no mechanism);
`Back passes received as GK per 90` — which is additionally **unusable as recorded**: only 49.6% of goalkeepers have a non-zero value across five Research Seasons, contradicting the metric's own definition.

**Considered in revision 3 and not added:** `Interceptions per 90` and `Defensive duels won, %`. Proactive sweeping beyond the goal area and the one-on-one against an onrushing attacker are real facets, but with **n = 135** the GK file is the one place where pool breadth has a genuine statistical cost, and `Defensive duels won, %` is additionally thin at the shortest horizon (14.8% null, 22.2% exact-zero at RS1). Box control stays represented by `Exits per 90` and `Aerial duels won, %`.

---

## 14. DEF professional pool

**21 professional columns** (revision 3: +4). Defenders are not restricted to defensive metrics: a modern
full-back's value is substantially in the final third, and the pool reflects that.

| Block | Columns | Notes |
|---|---|---|
| **Defending — 5** | `PAdj Interceptions` · **`PAdj Sliding tackles`** · `Defensive duels per 90` · `Defensive duels won, %` · `Shots blocked per 90` | `PAdj Interceptions` is the project's top measured DEF volume signal (0.275). Raw interceptions dropped (r 0.913–0.937). **Revision 3 adds `PAdj Sliding tackles`**, reversing the earlier judgement that tackling is "carried by defensive duels": a defensive duel is an engagement of any kind, an interception is a pass cut out and a block is a shot stopped, so **no pool contained a tackle metric at all** — a distinct technical act with a distinct risk profile. Possession-adjusted form chosen so the two defensive-action features share one scale. *Recoveries and clearances do not exist in this schema (§8.7).* |
| **Aerial — 2** | `Aerial duels per 90` · `Aerial duels won, %` | Volume **and** success: for centre-backs these are separate selections, not one concept. |
| **Passing / progression — 6** | `Passes per 90` · `Accurate passes, %` · `Progressive passes per 90` · **`Accurate progressive passes, %`** · `Long passes per 90` · `Accurate long passes, %` | Volume, security, progression, and the switch-of-play dimension. **Revision 3 adds `Accurate progressive passes, %`**: progression was represented only as *attempted* volume, and for a defender that is the decisive distinction — a centre-back who attempts many forward passes and loses them is a liability, while the same volume completed is the ball-playing profile clubs pay for. Short/medium, received, vertical, forward and final-third passing all stay dropped as near-duplicates (r 0.806–0.985). |
| **Carrying — 1** | `Progressive runs per 90` | `Accelerations per 90` (r 0.707) and `Dribbles per 90` (r 0.617 here, 0.957 with offensive duels) dropped. |
| **Attacking / creation — 6** | `Goals per 90` · `xG per 90` · `xA per 90` · `Crosses per 90` · **`Accurate crosses, %`** · **`Touches in box per 90`** | Realised and expected scoring as a pair — set-piece centre-backs are a real archetype. `xA per 90` over `Key passes per 90` (r 0.867). `Goals per 90` rather than non-penalty goals, because defenders take almost no penalties. **Revision 3 adds two terms.** `Accurate crosses, %`: crossing was volume-only, and for full-backs — the primary crossers in this corpus — delivery that does not arrive is not an attacking contribution. `Touches in box per 90`: the attacking full-back is one of the defining modern defensive profiles and could previously only be inferred indirectly from crossing volume and `xA`; arriving in the box is a different act from delivering into it. Flank splits and deep-completed crosses stay dropped. |
| **Discipline — 1** | `Yellow cards per 90` | 92.6% non-zero for DEF; card risk is a genuine defender trait, not noise. |

---

## 15. MID professional pool

**23 professional columns** (revision 3: +5). Because `AMF` / `RAMF` / `LAMF` → MID (§9), this pool must serve the
whole range from holding midfielder to attacking midfielder, and is sized accordingly.

| Block | Columns | Notes |
|---|---|---|
| **Passing — 2** | `Passes per 90` · `Accurate passes, %` | Involvement and security. Every other passing-volume variant is ≥0.92 correlated with these. |
| **Progression — 2** | `Progressive passes per 90` · `Passes to penalty area per 90` | Progression through midfield and into the box. Final-third passes (r 0.893) and deep completions (0.791) dropped. |
| **Long distribution — 2** *(revision 3)* | **`Long passes per 90`** · **`Accurate long passes, %`** | **The MID pool previously contained no long-pass metric of any kind**, although switching the point of attack is a defining central-midfield function and the deep-lying playmaker's signature act. `Progressive passes per 90` counts forward progress of any length and `Passes to penalty area per 90` counts final delivery; neither identifies the player who changes the side of the pitch. **Both halves are admitted**, not for symmetry but because neither represents the concept alone: volume identifies the role, and a completion rate over an unknown number of attempts is not interpretable. |
| **Creation / delivery — 4** | `xA per 90` · `Assists per 90` · `Smart passes per 90` · **`Crosses per 90`** | Expected and realised creation as a pair, plus one line-breaking-pass metric. `Key passes per 90` (0.814) and `Through passes per 90` (0.764) dropped. **Revision 3 adds `Crosses per 90`** as the **wide-delivery** term: `RMF` / `LMF` / `RAMF` / `LAMF` sit in this pool and crossing is their primary attacking output, while `Passes to penalty area per 90` counts ground passes into the box — a different act from a different place on the pitch. Crossing *accuracy* was considered and left out: delivery quality is already reflected in `xA per 90` and `Assists per 90`. |
| **Carrying — 3** | `Dribbles per 90` · `Successful dribbles, %` · `Progressive runs per 90` | Volume, success, ground gained. Volume primary per the project's measured pattern; the success rate is secondary and never a standalone ranking. |
| **Scoring — 3** | `xG per 90` · `Non-penalty goals per 90` · `Shots per 90` | Chance quality, output, volume. The `GA_ELITE` / `GA_HIGH_PRODUCTION` target routes are MID/FWD goal-contribution routes, so this block has to be real. |
| **Defending — 4** | `Defensive duels per 90` · `Defensive duels won, %` · `PAdj Interceptions` · **`PAdj Sliding tackles`** | Separates the No. 6 from the No. 10 — exactly the within-MID variance that matters when one file holds both. **Revision 3 adds `PAdj Sliding tackles`**: for the holding midfielder the committed tackle is a core function, and it is distinct from the engagement count in `Defensive duels per 90` and from the anticipation in `PAdj Interceptions`. |
| **Aerial / discipline — 3** | **`Aerial duels per 90`** · `Aerial duels won, %` · `Yellow cards per 90` | **Revision 3 restores aerial volume**, reversing the earlier judgement that "the success rate carries the duel-strength dimension". It does not: a win rate gives no indication of how many duels it was computed over, so the holding midfielder who contests headers in front of the back four and the technician who avoids them can register the same rate on entirely different **involvement**. Aerial involvement is the facet, and it was the one the pool could not see. |

---

## 16. FWD professional pool

**21 professional columns** (revision 3: +3). Finishing-efficiency measures are deliberately thin: the project
measured `Shots on target, %` at **0.007** signal against `Shots per 90` at **0.318**, consistent
with the published year-on-year reliability of shot volume (r² 0.435) versus conversion (0.007).

| Block | Columns | Notes |
|---|---|---|
| **Scoring — 4** | `Non-penalty goals per 90` · `xG per 90` · `Shots per 90` · `Shots on target, %` | Output, chance quality, volume, and one efficiency term as secondary only. `Goal conversion, %` excluded as unreliable. NPG rather than `Goals per 90` (r 0.960) so penalty duty does not masquerade as finishing. |
| **Box involvement — 2** | `Touches in box per 90` · `Offensive duels per 90` | Where a striker operates and how often he contests there. `Received passes per 90` dropped (r 0.969 with passes). |
| **Creation / delivery — 4** | `xA per 90` · `Assists per 90` · `Passes to penalty area per 90` · **`Crosses per 90`** | The wide-forward and false-nine contribution. `Smart passes per 90` left to MID (r 0.882 with through passes for FWD). **Revision 3 adds `Crosses per 90`** as the **wide-delivery** term: `LW` / `RW` / `LWF` / `RWF` sit in this pool and crossing is a primary output for them, while `Passes to penalty area per 90` counts ground passes into the box. Without it the pool could not distinguish a wide forward's creative output from a central striker's. |
| **Carrying / 1v1 — 3** | `Dribbles per 90` · `Successful dribbles, %` · `Progressive runs per 90` | The project measured dribbling signal **rising** in weaker leagues (0.040 at T1–2 → 0.091 at T7–8) — directly relevant to the Tier-2 half of this universe. |
| **Aerial — 2** | `Aerial duels per 90` · `Aerial duels won, %` | Both retained: the target-man dimension needs volume as well as success. |
| **Link play — 2** | `Passes per 90` · `Accurate passes, %` | Involvement in build-up. |
| **Pressing / work rate — 4** | `Defensive duels per 90` · **`Defensive duels won, %`** · **`PAdj Interceptions`** | Pressing contribution. **Revision 3 adds the two terms that make it a measurement.** The pool previously counted how often a forward *engages* defensively and nothing about the outcome, so a forward who presses constantly and wins nothing scored identically to one who presses constantly and wins the ball — `Defensive duels won, %` closes that. `PAdj Interceptions` adds **counter-pressing**: reading and taking the opponent's first pass out of defence is a distinct act from contesting a ball both players can reach, and front-line pressing is now a first-order criterion in forward recruitment. Possession-adjusted, matching its use in the DEF and MID pools. |
| **Fouls drawn — 1** | `Fouls suffered per 90` | Drawing fouls as a distinct ball-retention outcome (r 0.508 with offensive duels). |

### The two volume composites — FINAL EXCLUSION

`Duels per 90` and `Successful attacking actions per 90` are **not** in the frozen first-pass MID
or FWD pools. **Decided; no longer an open question.**

They were the project's single strongest measured volume metrics on a different target
(MID 0.369 and 0.371, FWD 0.341), which is why they were considered. The reason for exclusion is
structural rather than empirical: each is a **sum of components the pools already carry** —
`Duels per 90` over the defensive, aerial and offensive duel volumes, and
`Successful attacking actions per 90` over dribbles, shots and offensive duels, measured at
r 0.925–0.957 with `Dribbles per 90` (§8.4). Including a total alongside its own parts encodes
the same football fact twice and inflates the candidate pool without adding a concept, which is
what the candidate-pool philosophy of §28 exists to prevent.

They remain **documented fallback candidates only**: if the first pass shows that the component
decomposition loses signal the composite retained, re-adding exactly these two columns to MID and
FWD is the cheapest high-prior change available. That is a second-pass option, not part of the
frozen schema, and it is **not** counted in any feature total in this document.

---

## 17. Tier / competition context

### 17.1 The principle

> **Tier is context, never normalisation.** No professional statistic is rescaled by tier. There
> are no coefficients such as `Tier 1 = 1.5, Tier 2 = 1.0`.

Performance aggregation uses the actual professional metrics (§10, §11). Competitive level enters
only as explicit, interpretable context columns, so the model can learn what a given number means
at a given level rather than being told.

This is also why tier is **not** an axis of the Experiment 2 adjustment (§6): the adjustment is
within *league* × position × season, which is strictly finer than tier and carries no assumption
about the gap between the two tiers.

### 17.2 Measured prevalence — the evidence the design rests on

Eligible population, n = 2,101.

| Horizon | All Tier 1 | All Tier 2 | Mixed | 2+ universe leagues in **one** season | Intra-season tier change | T2→T1 | T1→T2 | Stable |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RS1 | 63.0% | 36.5% | 0.5% | 0.9% | **0.5%** | — | — | 100% |
| RS1–2 | 60.2% | 30.8% | 9.0% | 1.8% | 0.9% | 5.9% | 2.9% | 91.2% |
| RS1–3 | 59.0% | 25.5% | 15.5% | 3.0% | 1.3% | 9.6% | 2.9% | 87.5% |
| RS1–5 | 56.4% | 18.6% | 25.0% | 5.3% | **2.4%** | **12.8%** | 4.1% | 83.2% |

### 17.3 The final Tier block — 1 column at RS1, 2 at multi-season

| Column | RS1 | Multi | Definition |
|---|:-:|:-:|---|
| `tier1_minutes_share_horizon` | ✓ | ✓ | Minutes in a Top-Five competition ÷ all observed horizon minutes. |
| `tier_direction_horizon` | — | ✓ | Tier development, §21. |

That is the whole block. Everything else was tested and rejected below, and
`league_changed_in_horizon_h` was **removed in revision 2** (§17.5).

### 17.4 `tier1_minutes_share_horizon` — the core exposure feature

Directly answers *"how much of this performance was produced at Tier 1?"*, continuously, with no
rescaling of any metric. It is the primary competitive-context feature at every horizon.

**It also already carries the intra-season cross-tier signal.** A player who played in both tiers
inside a single Research Season has, by construction, a share strictly between 0 and 1. At RS1,
`0 < tier1_minutes_share_rs1 < 1` holds for exactly the 10 players (0.48%) who played both tiers
in RS1 — so the "played across levels" information is present without a separate column.

### 17.5 `league_changed_in_horizon_h` — **REMOVED in revision 2**

> **This column is no longer a candidate feature and is not retained as an audit column.**
> It is documented here because it was an active feature in revision 1 and the evidence that
> justified it is worth preserving — but the decision has been reversed on design grounds, not
> on new evidence.

**Why it was removed.** The competition-context block exists to describe the **competitive level
actually experienced**, not general movement between competitions. A move between two leagues
inside the same Tier is not a change of competitive Tier, and none of H1, H2 or H3 requires it:
H3's temporal adjustment operates within `league × coarse position × calendar season`, which uses
league identity as a *normalisation axis*, not as a predictor.

**League identity is not lost.** The PRE-AGG substrate (built 2026-10-06) retains league at
row level precisely because the temporal-adjustment experiment needs it. That is a separate
question from whether a league-change flag belongs in `X`. **No replacement movement or
transfer feature was created.**

**The measured evidence that had supported it** (retained for the record — it was never wrong,
it simply measured a quantity the revised design does not ask for):

| Horizon | P(league changed) | r with `tier1_minutes_share` | r with \|`tier_direction`\| | r with `prior_paid_transfers` | **League change invisible to every tier variable** |
|---|---:|---:|---:|---:|---:|
| RS1–2 | 15.6% | **+0.001** | +0.722 | +0.144 | **137 players (6.5%)** |
| RS1–3 | 28.1% | **−0.015** | +0.605 | +0.174 | **266 players (12.7%)** |
| RS1–5 | 45.1% | **−0.015** | +0.496 | +0.203 | **423 players (20.1%)** |

Three things follow. It is **orthogonal to Tier-1 exposure** (r ≈ 0.00). It is **not** a
restatement of the market-history column (r 0.14–0.20). And for **6.5% → 20.1%** of players a
league change is invisible to every tier variable in the block.

Those were the **within-tier** moves. That orthogonality is exactly why the column was retained in
revision 1; the revision-2 judgement is that a within-Tier competition change is not part of
*competitive level experienced* and is therefore out of scope for these hypotheses, however
distinct it may be. The football interpretation it carried:
*a club in the same tier of the universe acquired him* — Ligue 1 → Premier League, or
Eredivisie → Championship. That is a competitive-environment change and a market event that
Tier-1 minutes share cannot see by construction, because the share does not move.

Excluded at RS1, where it fires for 0.9% of players and is not meaningfully defined (RS1 *is* the
entry season).

### 17.6 `winter_transfer_h` — **removed as a model feature**

The earlier draft proposed a transfer-window flag derived from `transfers.csv`. **Removed**, per
the brief's §8B and on its own logic:

- The research question is not about transfer-market transaction mechanics. Whether a move was
  permanent, a loan, a loan return or a January deal is a contractual fact, not a description of
  the competitive environment the player actually played in.
- What matters is **actual observed playing exposure**, which `tier1_minutes_share_horizon` and
  `tier1_minutes_share_horizon` describes directly. (The companion
  `league_changed_in_horizon_h` named in revision 1 was itself **removed** in revision 2, §17.5.)

`transfers.csv` remains available **internally** for chronology if a future revision needs it; it
contributes no model column.

### 17.7 `last_rs_tier_movement` — **not built.** The data cannot support it

The brief's §12 asks for a compact last-Research-Season movement indicator, signed if direction is
reliably determinable and reduced to a `played_both_tiers_in_last_rs` flag if not. Measured, the
answer is **neither**, and the reason is prevalence before it is chronology.

**Prevalence.** Players who played in **both tiers** during the last Research Season of the
horizon:

| Horizon | Players with both tiers in RS *H* | Share | 2+ leagues in RS *H* |
|---|---:|---:|---:|
| RS1 | **10** | 0.48% | 19 (0.90%) |
| RS1–2 | 9 | 0.43% | 19 (0.90%) |
| RS1–3 | 9 | 0.43% | 26 (1.24%) |
| RS1–5 | **10** | 0.48% | 29 (1.38%) |

Split across four positional files, that is roughly **2–4 players per file**. A flag that fires
for 2–4 of several hundred rows is a constant, not a feature.

**Chronology, for completeness.** Direction requires matching a dated transfer's `from_club`
**and** `to_club` to the two Wyscout club labels of that season. Of the players who played both
tiers in the last RS:

| Horizon | Both tiers | Has a dated transfer in the window | One club name matched | **Both names matched** |
|---|---:|---:|---:|---:|
| RS1 | 10 | 10 | 8 | **0** |
| RS1–2 | 9 | 9 | 7 | 3 |
| RS1–3 | 9 | 9 | 9 | 1 |
| RS1–5 | 10 | 10 | 5 | 2 |

Direction is resolvable for **0–33%** of an already negligible set. This is consistent with the
project's own finding that Transfermarkt club names match Wyscout labels for only **36.4%** of
moves, which is why club-name matching was removed from the pipeline entirely.

**Conclusion.** No signed indicator, and no `played_both_tiers_in_last_rs` flag either. The
concept is **already carried** by `tier1_minutes_share_horizon` taking a value strictly between 0 and 1
(§17.4), which is the honest representation: it says the player's minutes were split across
levels, and how, without asserting an order the data cannot establish. **Do not manufacture
precision.**

### 17.8 Rejected Tier columns, with reasons

| Rejected | Reason |
|---|---|
| `tier2_minutes_share` | `= 1 − tier1_minutes_share`. Algebraically redundant. |
| `n_tier1_seasons` | Season-count restatement of the minutes share. |
| `highest_tier_reached` | `= Tier 1` whenever the share > 0. |
| `tier_last` / `current_tier` | Near-determined by the share plus `tier_direction_horizon`. |
| `n_tier_changes` | Fires for 2.4% of players at RS1–5. Noise. |
| `tier1_minutes_share_delta` | Continuous restatement of `tier_direction_horizon`, on top of a level column that already carries the share. |
| separate `tier_up` / `tier_down` binaries | Two sparse columns for one three-state ordinal. |
| `played_both_tiers_in_last_rs` | 0.43–0.48% prevalence (§17.7). |
| `winter_transfer_h` | Transaction mechanics, not competitive environment (§17.6). |
| start-of-season vs end-of-season tier | 0.5% of RS1; direction not resolvable (§17.7). |
| any tier-based weighting of performance | §17.1. |

---

## 18. Professional development

### 18.1 The form — settled

```
trend(x)  =  x in the last observed horizon season  −  mean(x in the earlier observed seasons)
```

One column per core metric. **One formula for every horizon**, with no branching. There is **no
professional trend at RS1**.

Evidence, measured across 11 core metrics on the eligible panel:

- **At RS1–2 every candidate form is the same number.** *last − previous mean*, *last − previous
  peak*, *last − first*, *late mean − early mean* and *linear slope* have all pairwise
  \|r\| = **1.000**, and identical redundancy with the level (0.05–0.07). RS1–2 admits exactly one
  trend formulation.
- At RS1–3, *last − first* ≡ *slope* exactly (\|r\| 1.000 — with three points the slope **is**
  (v₃−v₁)/2), and *A* ↔ *B* is 0.92–0.94.
- At RS1–5 the five forms still span **two** families at most: *current vs own history* (A, B) and
  *overall direction* (C, D, E), with C ↔ E at 0.92–0.94.
- **Level contamination** (mean \|r\| between the trend and the minutes-weighted level of the same
  metric): A 0.05–0.12, C 0.05–0.10, D 0.05–0.12, E 0.06–0.11, **B 0.04–0.24** — B is worst,
  because subtracting a maximum is mechanically tied to the scale.
- **Drop-one instability** (mean sd across the five leave-one-season-out variants ÷ sd across
  players; lower is more robust): C 0.41, B 0.43, **A 0.45**, D 0.48, E 0.54.

C's nominal stability advantage is an **artefact of the test**: at RS1–5 it ignores three of the
five seasons, so three of the five drop-one variants are no-ops. It is rewarded for discarding
information. Form **A** uses every observation, has the lowest level contamination, collapses to
the only possible form at RS1–2, and needs no horizon-specific rule. That is the choice.

Per the brief's §22, the five-form experiment is **not reopened**.

#### A decisive non-statistical reason for Form A: it assumes nothing about calendar spacing

Form A is a comparison of one observation against the mean of the others on the **research-season
index**, so it is indifferent to how much calendar time separates them. That matters here because
adjacent Research Seasons are frequently **not** adjacent calendar seasons — **9.1% / 14.5% /
24.7%** of eligible players have at least one calendar gap inside RS1–2 / RS1–3 / RS1–5, with
gaps up to six years (§3).

A linear slope (form E) fitted against the research-season index is therefore **not** a rate of
change per year, and interpreting it as one would be wrong for a quarter of the RS1–5 population.
Fitting it against the calendar year instead would make the feature undefined-in-meaning for the
same players, since the intervening seasons were not observed at all.

> **Terminology rule for this document and the paper.** No development feature is described as a
> slope, a rate of change, a per-year change, or a time trend. They are **differences between
> research-season observations**. The professional, role and market-value development features all
> follow this convention.

### 18.2 How many trends, and why not more

**Four professional trend metrics per position, plus one role trend.** Not a trend copy of every
column. The project already built the maximal version — 6 metrics × 10 representations = **60
trend columns per position** — and measured it at **+0.0174 to +0.0312 standalone but −0.0007 to
+0.0004 incremental**. A trend copy of everything is known in this project to be wasted.

### 18.3 Which metrics — re-selected on conceptual coverage (four per position; five for DEF)

The earlier draft inherited its metric sets from a different project target and, examined
conceptually, **over-represented some dimensions and omitted others**. All four sets are revised.
Selection was concept-first; stability and redundancy were used only to choose *between*
candidates representing the same dimension. **No target label was consulted.**

Evidence per candidate (Form A, RS1–5): `drop1` = drop-one instability, `r_lvl` = \|r\| with the
metric's own level.

#### GK — shot stopping · **outcome** · distribution · box control

| Dimension | **Selected** | drop1 | r_lvl | Rejected for this slot |
|---|---|---:|---:|---|
| Shot stopping | **`Save rate, %`** | 0.49 | 0.09 | `Prevented goals per 90` (0.52 / 0.07) — 0.65 redundant with Save rate, less stable; `Conceded goals per 90` and `xG against per 90` are 0.88 redundant with each other and team-dependent |
| **Outcome** | **`clean_sheet_rate`** | 0.48 | **0.00** | — |
| Distribution | **`Average long pass length, m`** | **0.39** | 0.08 | `Long passes per 90` (0.41 / **0.37** — more level-contaminated); `Passes per 90` (0.44 / 0.11) |
| Box control | **`Exits per 90`** | 0.46 | 0.21 | `Aerial duels won, %` (0.56 — least stable in the GK set) |

> **Answering the brief's §23 GK question directly: yes.** The earlier set was `Save rate` +
> `Prevented goals` + `Exits` + `Passes` — **two** shot-stopping trends and **no** outcome trend.
> `clean_sheet_rate` replaces the duplicate shot-stopping metric. It is the single most
> attractive trend variable in the GK set on the evidence: its trend is **perfectly orthogonal to
> its own level (r = 0.00)**, so it adds development information without restating where the
> keeper already is.

#### DEF — defending · aerial · progression · **creation**

| Dimension | **Selected** | drop1 | r_lvl | Rejected for this slot |
|---|---|---:|---:|---|
| Defending | **`PAdj Interceptions`** | 0.49 | 0.10 | `Defensive duels won, %` (0.48 / 0.03), `Defensive duels per 90` (0.48 / 0.13), `Shots blocked per 90` (0.46 / 0.04) |
| Aerial | **`Aerial duels won, %`** | 0.51 | 0.06 | — (only aerial representative; conceptually essential for centre-backs) |
| Progression | **`Progressive passes per 90`** | 0.43 | 0.07 | `Passes per 90` (0.41 / 0.13) — **0.58 redundant** with progressive passes and a weaker concept; `Progressive runs per 90` (0.45 / 0.05) |
| **Creation** | **`xA per 90`** | 0.43 | 0.11 | `Crosses per 90` (0.38 / 0.18 — most stable but 0.41 redundant with xA and a style marker); `xG per 90` (0.45 / 0.08) and `Goals per 90` (0.46 / 0.06), 0.56 redundant with each other |

> **Answering §23 DEF: yes.** The earlier set was `PAdj Interceptions` + `Aerial won %` +
> `Progressive passes` + **`Passes per 90`** — two passing-volume concepts, 0.58 redundant, and
> no attacking or creation development at all. `xA per 90` replaces the duplicate.

#### MID — progression · creation · **scoring** · **defending**

| Dimension | **Selected** | drop1 | r_lvl | Rejected for this slot |
|---|---|---:|---:|---|
| Progression | **`Progressive passes per 90`** | 0.42 | 0.25 | `Passes to penalty area per 90` (0.39 / 0.03); `Passes per 90` (0.39 / 0.00), 0.65 redundant |
| Creation | **`xA per 90`** | 0.40 | 0.04 | `Assists per 90` (0.44 / 0.07), 0.59 redundant; `Smart passes per 90` (0.40 / **0.58** — heavily level-contaminated) |
| **Scoring** | **`xG per 90`** | 0.40 | 0.04 | `Shots per 90` (0.44 / 0.11), 0.67 redundant; `Non-penalty goals per 90` (**0.52** — least stable in the MID set) |
| **Defending** | **`PAdj Interceptions`** | 0.47 | 0.06 | `Defensive duels won, %` (0.44 / 0.06), `Defensive duels per 90` (0.49 / 0.08) |

> **Answering §23 MID: yes — both.** The earlier set was `Progressive passes` + `xA` +
> `Dribbles` + `Passes` — progression, creation, carrying and involvement, with **no scoring and
> no defensive** dimension. For a group that spans holding midfielder to attacking midfielder,
> that was the weakest of the four sets. `PAdj Interceptions` is chosen over the duel metrics for
> the defensive slot partly for **cross-position comparability** with DEF, and because being
> possession-adjusted it is not a team-style artefact. `Dribbles per 90` is dropped (r_lvl 0.36).

#### FWD — scoring · box involvement · **creation** · carrying

| Dimension | **Selected** | drop1 | r_lvl | Rejected for this slot |
|---|---|---:|---:|---|
| Scoring | **`xG per 90`** | 0.46 | 0.04 | `Non-penalty goals per 90` (0.49 / 0.15), 0.58 redundant and less stable; `Shots per 90` (0.48 / 0.10), 0.72 redundant; `Shots on target, %` (0.50 — least stable) |
| Box involvement | **`Touches in box per 90`** | 0.44 | 0.10 | `Offensive duels per 90` (0.43 / 0.21) — **0.73 redundant** with the carrying slot |
| **Creation** | **`xA per 90`** | 0.46 | 0.08 | `Assists per 90` (0.49 / 0.03); `Passes to penalty area per 90` (0.45 / 0.11), 0.56 redundant with xA |
| Carrying | **`Dribbles per 90`** | 0.39 | **0.27** | `Progressive runs per 90` (0.38 / **0.38** — more level-contaminated); `Successful dribbles, %` (0.44 / 0.13) |

> **Answering §23 FWD: yes.** The earlier set was `xG` + `NPG` + `Dribbles` + `Touches in box` —
> **two** scoring metrics (0.58 redundant) and **no** creation. `xA per 90` replaces the
> duplicate.


### 18.5 The selected sets are mutually non-redundant — verified

Mutual \|r\| inside each final set of five development features, Form A at RS1–5:

| Position | n | Mean mutual \|r\| | Max mutual \|r\| | The max pair |
|---|---:|---:|---:|---|
| GK | 135 | **0.17** | 0.50 | `clean_sheet_rate` ~ `Save rate, %` |
| DEF | 737 | **0.08** | 0.22 | `Progressive passes` ~ `PAdj Interceptions` |
| MID | 416 | **0.13** | 0.28 | `Progressive passes` ~ `PAdj Interceptions` |
| FWD | 286 | **0.16** | 0.55 | `xG per 90` ~ `Touches in box per 90` |

DEF and MID are very clean. The two exceptions are both understood and accepted: a keeper whose
save rate improves tends to keep more clean sheets (0.50), and a forward getting into the box
more tends to accumulate more xG (0.55). In both cases the alternative candidate for that slot
was *more* redundant, not less (GK: `Prevented goals` ~ `Save rate` 0.65; FWD:
`Offensive duels` ~ `Dribbles` 0.73).

> **The FWD pair `trend_xg` + `trend_touches_in_box` is FINALLY RETAINED. Decided; no longer an
> open question.** At \|r\| = 0.55 it is the highest pair anywhere in the development block, and
> it is kept because the two measure **different football concepts**:
>
> - `trend_xg` — development in **scoring-opportunity generation**: the quality and quantity of
>   chances the player is getting into, which is a finishing-role and chance-creation property.
> - `trend_touches_in_box` — development in **positional and physical box involvement**: how
>   often he is present in the penalty area at all, which is a movement, role and physical
>   property that can rise while chance quality falls, and vice versa.
>
> A forward can increase box presence while his chance quality deteriorates (drifting into
> crowded areas), or sharpen his chance quality on fewer touches (a poacher's development). 0.55
> leaves ample room for both patterns, and neither alternative for the box-involvement slot was
> less redundant. Removing either would collapse two distinct developmental stories into one.

### 18.6 Level and development both stay in the pool

A player can have high current xG and be declining; another can have moderate xG and be
improving rapidly. Because every trend correlates only 0.00–0.27 with its own level in the final
sets, the two are genuinely different information and **both belong**. The trend never replaces
the level. Equally, there is only **one** trend form per metric, so the same development fact is
not encoded several ways.

---

## 19. Role development

```
minutes_share_trend_h  =  minutes_share in the last horizon season
                          −  mean(minutes_share in the earlier horizon seasons)
```

Same Form A. Retained on evidence: drop-one instability **0.43–0.47** — mid-pack, comparable to
the professional trends — and \|r\| with its own level of **0.01–0.03**, i.e. essentially
orthogonal. It is not a restatement of `minutes_share_horizon`.

It is also the most directly interpretable development variable in the schema — *is this player
gaining or losing playing importance?* — and the one a non-specialist reader understands
immediately. It is the only representative of the role-development domain.

---

## 20. Market value — level and development

### 20.1 The correction that governs this section

The earlier draft proposed `mv_pos_pctile_last_h` and `mv_pos_pctile_delta_h` — market-value
positional **percentile** level and delta, computed within `season × position`.

> **Both are removed from the RAW candidate pool.** A percentile computed inside a
> `season × position` pool *is* a temporal normalisation. Including it in Experiment 1 would give
> the RAW experiment part of the treatment H3 exists to test, and the measured benefit of the
> adjustment would be understated. This is the pre-split rule of §6 applied to its most tempting
> violation.

The percentile representation is not discarded as a *concept* — it is the natural **Experiment 2**
representation of market value, and §6 names `season × position` as the agreed MV adjustment axis.
It simply must not appear before the split.

### 20.2 RAW level — 1 column

```
mv_log_last_h  =  log(mv_end_eur of the last horizon season),  falling back to mv_start_eur
```

Self-contained: a single player's valuation, on a log scale, with no reference to any pool.
Log is required and sufficient — raw skew **3.45**, log skew **−0.25**.

**Coverage is excellent and needs no imputation decision:** **98.4%** of eligible players have a
valuation in **every** horizon season; 99.6% have one in at least one season.

Rejected level alternatives: MV mean (r 0.915 with last), MV max (0.985 with mean), best
positional rank (0.86 with the percentile mean), world rank (0.949 with positional rank), and all
percentile forms (§20.1).

### 20.3 RAW development — two self-relative concepts

**Superseded.** v1 and v2 of this document carried a single generic growth column,
`mv_log_growth_h = log(MV_last) − mean(log MV earlier)`. It is **replaced** by the two-concept
design below. The reason is interpretive rather than statistical: a single mean-based growth
number blends two questions that a scout, a club and a reader all keep separate — *what just
happened* and *where does he stand against his own best*. §20.5 reports the measurements that
justify dropping the mean form rather than keeping it as a third column.

**No MV development feature at RS1.**

#### A. Development in the most recent observed Research Season

```
mv_recent_change_h  =  log(MV_last)  −  log(MV_previous_RS)
```

> *What happened economically in the latest step of the observed career?*

Deliberately **local**. It is the most recent repricing the market applied, and at the decision
point it is the freshest economic information available.

#### B. Current value relative to the player's own prior peak

```
mv_vs_prior_peak_h  =  log(MV_last)  −  max( log(MV) over the earlier observed Research Seasons )
```

> *Is the player's current market value above, at, or below the highest level he had previously
> reached?*

Deliberately **cumulative**. A value of 0 means he is exactly at his own ceiling; a negative
value means the market has marked him down from a level he once held; a positive value means he
has set a new personal high in the latest observed season.

Both are **self-relative**: each compares the player only to his own earlier valuations, with no
reference to a season pool, a positional pool or any population statistic. Both therefore satisfy
the §6 pre-split rule and are safe in Experiment 1.

#### Why the peak comparison earns its own column

By RS1–5, **81.0%** of eligible players are at or below their own prior peak
(`mv_vs_prior_peak_h ≤ 0`), against 45.5% at RS1–3 and 36.4% at RS1–2. Market value in this
cohort peaks early and often does not recover inside the observation window. That is a
substantive finding about early football careers, and it is exactly the information a single
recent-change column cannot express: a player down 5% from last season reads very differently
depending on whether he is at his career high or 40% below it.

### 20.4 The RS1–2 collapse — one column, not two

At RS1–2 the horizon contains exactly one earlier Research Season, so:

```
previous Research Season  ==  the only earlier observation  ==  the prior peak
```

The two concepts are therefore **arithmetically identical**, not merely correlated. Verified on
the eligible panel: `mv_recent_change` and `mv_vs_prior_peak` are **element-wise equal**
(exact equality, r = 1.0000, n = 2,067).

> **Rule.** At **RS1–2**, export exactly **one** MV development column, named
> **`mv_recent_change_horizon`**, and document that it simultaneously represents current-versus-prior-peak
> because only one prior Research Season exists. At **RS1–3** and **RS1–5**, export **both**
> `mv_recent_change_horizon` and `mv_vs_prior_peak_horizon`.

Exporting two identical columns at RS1–2 would be a duplicate feature, which §22 of the
consistency checks forbids.

### 20.5 Measured correlations, and why the mean form is dropped

Eligible panel, n = 2,067 players with a valuation in every horizon season. Reported as required;
**no target label was consulted.**

| Horizon | r(recent, peak) | r(recent, mean-form) | r(peak, mean-form) | \|r\| with level: recent / peak / mean-form |
|---|---:|---:|---:|---|
| RS1–2 | **1.0000** *(identical)* | 1.0000 | 1.0000 | 0.188 / 0.188 / 0.188 |
| RS1–3 | **0.9713** | 0.8613 | 0.8954 | 0.276 / 0.313 / 0.336 |
| RS1–5 | **0.7698** | 0.7008 | 0.8831 | 0.284 / 0.495 / 0.506 |

Three readings:

1. **The old mean form is a blend of the two new concepts, and strictly worse than either.** It
   correlates 0.86–0.88 with `mv_vs_prior_peak` and 0.70–0.86 with `mv_recent_change`, so it
   carries no information the pair does not, while being the **most level-contaminated** of the
   three at every horizon (0.336 and 0.506 against 0.276–0.284 for recent change). Retaining it
   as a third column would add a near-linear combination of two columns already present. It is
   dropped, as the brief's preference for *two interpretable concepts, not three overlapping
   trajectory variants* requires.
2. **At RS1–5 the two concepts are genuinely distinct** (r = 0.770), and the distinctness comes
   from exactly the mechanism that motivates them: four earlier valuations give the maximum room
   to differ from the immediately preceding one.
3. **At RS1–3 they are highly redundant — r = 0.971 — and this is recorded as a known caveat,
   not hidden.** With only two earlier observations, `max(earlier)` differs from the later of them
   only when the valuation *fell* between RS1 and RS2, which is uncommon this early. The
   specification exports both at RS1–3 as instructed, because the pair is conceptually correct
   and architectural consistency across the three multi-season horizons has its own value (§22,
   §25). The redundancy is a property of the short window, not of the design, and it resolves on
   its own at RS1–5. If a leaner RS1–3 file is later preferred, dropping `mv_vs_prior_peak_horizon` at
   **RS1–3 only** is the change to make — a one-column edit affecting four files, recorded in
   Table D.

### 20.6 One interpretation note to carry

Unlike the professional trends (\|r\| with their own level 0.00–0.27), the MV development columns
correlate more strongly with the MV level, and increasingly so with window length —
`mv_vs_prior_peak_horizon` reaches **0.495** at RS1–5, `mv_recent_change_horizon` only 0.284. Economic rise
and economic standing are genuinely linked in a young cohort. Neither is collinear with the level
and all three columns stay, but `mv_log_last_horizon` and `mv_vs_prior_peak_horizon` should be read together
rather than as independent evidence. `mv_recent_change_horizon` is the most nearly level-independent of
the economic features and is, on that basis, the one to trust most as pure development signal.

---

## 21. Tier development

```
tier_direction_h  ∈  {−1, 0, +1}
```

```
+1   the last horizon season's main tier is Tier 1 and the first's was Tier 2   (progression)
 0   no net tier change                                                         (stable)
−1   the last horizon season's main tier is Tier 2 and the first's was Tier 1   (decline)
```

"Main tier" for a season = the tier of the league in which the player played the most minutes that
season — the existing `league_of()` primitive from `e2_features_and_comparability.py`.

**No cross-season tier trend at RS1.** One ordinal column at RS1–2, RS1–3 and RS1–5.

It covers all three states at usable prevalence (§17.2): progression **5.9% / 9.6% / 12.8%**,
decline 2.9% / 2.9% / 4.1%, stable 91.2% / 87.5% / 83.2%. And it points in the direction the whole
universe design is built around — Tier 2 → Tier 1 is the pathway the input universe exists to
observe.

Not added, per the brief's §27 and §17.8: separate up/down binaries, Tier-2 share, number of tier
changes, or any further tier-delta measure.

---

## 22. Rookie vs multi-season structure

### RS1 — level only

**Contains:** common level features (§12) · position-specific professional level features
(§13–13) · **raw** MV level (§20.2) · Tier exposure `tier1_minutes_share_rs1` (§17.4), which also
carries the within-RS1 cross-level information by taking a value strictly between 0 and 1.

**Does not contain:** professional cross-season trend · MV cross-season trend · Tier cross-season
trend · `weakest_season_minutes_share` (identical to `minutes_share` at RS1) ·
`league_changed_in_horizon` (0.9% prevalence, and RS1 *is* the entry season).

### RS1–2, RS1–3, RS1–5 — level + development

**Contains:** the same level concepts as RS1, aggregated over the horizon by §11 · four
professional development features (§18.3) — **five for DEF** since revision 3 · one role development feature (§19) · **MV
self-development per §20.3–17.4** · one Tier development feature (§21) ·
`weakest_season_minutes_share_horizon`. *(`league_changed_in_horizon_h` was **removed** in revision 2, §17.5.)*

**The architecture is identical across the three multi-season horizons with exactly one
exception**, which is arithmetic rather than a design choice:

| Horizon | MV development columns | Why |
|---|---:|---|
| RS1–2 | **1** — `mv_recent_change_horizon` | The previous Research Season *is* the prior peak, so the two concepts are element-wise identical. Exporting both would be a duplicate column (§20.4). |
| RS1–3 | **2** — `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon` | Two earlier observations; the concepts separate (r 0.971 — see the caveat in §20.5). |
| RS1–5 | **2** — `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon` | Four earlier observations; the concepts are genuinely distinct (r 0.770). |

Everything else — the professional trends (four per position, five for DEF), the role trend, the Tier trend, and every level
feature — is identical in name and formula across all three multi-season horizons. That keeps the
H1 comparison a comparison of *window length* and almost nothing else, with the one-column MV
difference documented here and in §25 rather than buried.

---

## 23. Leakage rules and exclusions

### 23.1 The governing rule

> Every feature for horizon *H* uses information observable **only** from Research Seasons
> **RS ≤ H**.

```
RS1    reads RS1 only
RS1–2  reads RS1 and RS2 only
RS1–3  reads RS1 … RS3 only
RS1–5  reads RS1 … RS5 only
```

No later market value, award, transfer, performance, role or position information may enter.

### 23.2 Confirmed leaks — permanently excluded

Four were established by prior project measurement, each by the same signature: an unusually
large gain, positive in every fold, from a feature encoding post-cutoff information.

| Risk | Status | Resolution |
|---|---|---|
| **`Contract expires`** | **Confirmed leak.** A 2026 snapshot, not an as-of-season field: median expiry year is **2025 for every season 2015–2024**, and 27.7% of rows expire >5 y after the season described. Still being under contract in 2025 means the career continued — the outcome. Spurious **+0.0808**. | Never a feature. Contract length is genuinely valuable in the literature; this column cannot deliver it without point-in-time contract history. |
| **`sofa_id`** and any mapping-presence flag | **Confirmed leak.** The SofaScore mapping was built at 2026 collection time and exists only for players SofaScore chose to cover, so a 2016 row carries the flag because of what the player later became. Worth **+0.035**; independently found to correlate **0.33** with the project's target by itself. | Excluded, along with every presence-derived flag. This is also why the tournament block is out (§23.4). |
| **Career-wide aggregates** | The pattern behind the `age_first_top3` leak: a career minimum worth **+0.078**, collapsing to +0.0001 once restricted to an expanding window. Live instances in *this* study: the frozen label's career-wide `position` (§9) and `s2d2_rebuild.py`'s career-carry `pos_family` (§10.3). | Every aggregate restricted to RS ≤ H. Nothing reads a later season. |
| **Post-horizon market value** | The project's largest measured leak: the first valuation **after** the cutoff equals the future peak **56.8%** of the time, with corr(log v_next, log peak) = 0.908. Level R² 0.8159 → **0.8811**. | MV features read only `mv_start_eur` / `mv_end_eur` of seasons RS ≤ H. **No interpolation, no bracketing, no fallback to a later observation.** |

### 23.3 Source-column traps

| Column | Issue | Resolution |
|---|---|---|
| `Team` | The club at export time, not the season's club — differs from `Team within selected timeframe` on **64.8%** of universe rows. | Use `Team within selected timeframe` everywhere. Neither becomes a feature. |
| `Competition` | A per-player registration attribute, **not the league**. `Premier League 21-22.csv` contains 30 distinct values; joining tiers on it gives 36.9% coverage vs 100.00% on the filename-derived league. | League is taken from the filename. |
| `tm_prior_*` | Cutoff is `season_start + 2 months`, i.e. **inside** the season. | Safe. Read from the last horizon season's row, never a later one. |

### 23.4 Also excluded on leakage grounds

- **Awards and honours** — `awards_and_extra_data_collection/` is the **target** substrate (TOTS,
  Ballon d'Or, FIFPRO XI, Golden Shoe, Yashin). Never joined on the input side.
- **Production-model outputs and project model predictions** — `PRODUCTION_B_TARGETS.parquet`,
  `PRODUCTION_PL.parquet`, `PL_CANON`, `pl_*`, `oof_B1/B2/B3`, `b4_*`, `b7_*`, the A*/B* vector
  blocks. Several are out-of-fold predictions; all are cohort-aligned to a different clock.
- **Club identity as a categorical** — held out by the project pending chronological validation: a
  player-grouped split lets the model learn *"this club produces risers"* from that club's
  **later** seasons and apply it backwards.
- **League and team similarity cluster files** — static 2026 snapshots applied to all cutoffs.
- **European and national-team exposure from `tournament_detail.csv` — REJECTED, removed from the
  active design.** It is **not** in the candidate pool, **not** an open decision, and **not** a
  modelling option for the primary study. The disqualifying reason is sufficient on its own: the
  data depend on `sofa_id`, present on only **88.1%** of panel rows, so a zero cannot be
  distinguished from "unmapped" — and mapping presence is **confirmed leak #4** above, worth a
  spurious +0.035 precisely because SofaScore covered the players who later became prominent.
  Supporting evidence: the project built 24 tournament features and measured incremental
  ≈ **0.0000**. *(Recorded for documentation history only: the underlying exposure was real —
  25.2% of eligible players had UCL/UEL/UECL minutes in RS1, rising to 53.1% by RS1–5. It is the
  mapping, not the football, that makes it unusable.)*
- **`pos_label_mismatch`** — audit-only (§9). It is a function of the label's career-wide
  position, which is a function of the target window.

### 23.5 Final leakage audit over the frozen column list

Every column in the frozen schema (§25.1, Tables A–C) checked individually against the §23.1
rule. **All pass.**

| Check | Columns exercising it | Verdict |
|---|---|---|
| No career-wide position on the input side | `pos_horizon` is horizon-restricted by §9; the career-wide position appears **only** inside `pos_label_mismatch` | **PASS** |
| `pos_label_mismatch` is audit-only | Listed in the keys-and-audit group, excluded from every feature count, and never passed to selection or modelling | **PASS** |
| No post-horizon market value | `mv_log_last_horizon`, `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon` all read `mv_start_eur` / `mv_end_eur` of seasons RS ≤ *H* only; the `max` in the peak feature is taken over **earlier horizon** seasons, never the full career | **PASS** |
| No season-relative MV percentile or rank in RAW | No percentile or rank column exists in the pool; all three MV columns are self-relative or absolute (§20.1) | **PASS** |
| No awards or target evidence | `awards_and_extra_data_collection/` is never joined; no `Q1` route, concept or criterion appears as an input | **PASS** |
| No production predictions or project model outputs | No `PL_CANON`, `pl_*`, `oof_*`, `b4_*`, `b7_*`, A*/B* vector block, or `PRODUCTION_*` artefact is read | **PASS** |
| No contract snapshot | `Contract expires` absent from every pool and every table | **PASS** |
| No SofaScore mapping artefact | `sofa_id` absent; the tournament block is rejected (§23.4); no presence-derived flag exists | **PASS** |
| No future fallback when a value is missing | MV falls back `mv_end_eur` → `mv_start_eur` **within the same season** only; missing MV is left null, never filled from a later season (§24). No other feature has a fallback path | **PASS** |
| No later Research Season in any aggregate | Every aggregate in §11 is bounded by RS ≤ *H*; `prior_paid_transfers_horizon` and `mv_log_last_horizon` read the last **horizon** season, not the last career season | **PASS** |
| Development features read only earlier horizon seasons | Form A's `mean(earlier)`, the MV `max(earlier)` and `tier_direction_horizon`'s first-vs-last are all computed inside the horizon window | **PASS** |
| Class label never read | No feature, threshold, cut-point or metric selection in this document was chosen against `final_class`; the label is joined after the files exist | **PASS** |

**No violations found.**

### 23.6 One item requiring verification at build time

The Experiment 2 market-value adjustment and any percentile construction must compute a horizon
season's statistic from **that season's pool only**. `mv_world_index_v2.pkl` is built per season
tag and therefore satisfies this, but it must be re-verified at build time rather than assumed.
This is a verification step, not an open decision, and it belongs to Experiment 2 — nothing in
the RAW pool uses a pool statistic at all.

---

## 24. Missingness, reliability and limitations

These are the data-quality and sample-size facts that justify several downstream modelling
decisions. They are recorded as methodology, not as caveats appended at the end.

### 24.1 How missingness is classified

Three distinct kinds appear in this corpus and must not be conflated:

| Kind | Meaning | Treatment |
|---|---|---|
| **Structural** | The quantity does not apply to this player — the goalkeeping block for an outfielder. Encoded **two different ways** in the source: null for five columns, structural **zero** for six others (§8.2). | No imputation. Position-specific pools mean the column never appears in a file where it is inapplicable. The dead-column rule must test null **or** structural zero, or it silently misses half the block. |
| **Genuine source gap** | The quantity applies but was not recorded — the set-piece columns, null on 7.0–7.5% of rows in **every** season (§8.3). | Left null. All affected columns are excluded from the pools on other grounds anyway. |
| **Recorded-as-zero** | A zero that means "nothing documented", not "nothing happened" — the injury block, 46.1% zero. | Kept, but interpreted and reported as a **lower bound** (§12.5). |

### 24.2 Input-side missingness and reliability risks

| Risk | Scale | Handling |
|---|---|---|
| **GK sample size** | **135 players** in every GK file: **10 Superstar**, 37 Elite, 88 Regular on the frozen `Q1` labels (goalkeepers are the one position whose horizon-restricted and career-wide splits coincide, so these are the verified figures). The smallest class cell in the entire study is **10**. | **The binding constraint on the whole design.** The GK pool is deliberately the smallest (11 professional + 9–11 common + 7 development ≈ 20–29 columns against 135 rows). Recorded here as a limitation and as a **modelling-stage decision that must be handled later** — stratified cross-validation design, whether GK supports the same model family as the outfield files, and whether GK results can be reported with the same confidence. **Not solved at this stage.** |
| Market value absent | 1.6% of eligible players lack a valuation in some horizon season; 0.4% in all. | **Leave null — do not impute.** The project rejected interpolation and bracketing on leakage grounds (§23.2). Carry `mv_observed_horizon` as an audit column, not a feature. |
| Injury zeros | 46.1% of rows are zero, meaning "nothing documented". | A documented **lower bound**, stated as such in the paper (§12.5). |
| Structural GK missingness in outfield rows | 92.8% of rows, encoded **two different ways** — null for five columns, structural zero for six. | §8.2. Position-specific pools mean no imputation is needed; the dead-column rule must test null **or** structural zero. |
| Set-piece columns | `Free kicks per 90`, `Direct free kicks per 90`, `Direct free kicks on target, %` null on 7.0–7.5% of rows **in every season**. | Genuine source missingness, stable over time. All three excluded from the pools. |
| Thin qualifying seasons | The qualifying bar is **450 minutes**; the project measured a reliability threshold near **900**. A 450-minute season's per-90 rates are noisy. | Rows are **not** dropped — they are exactly the young-breakout population. `minutes_share_horizon` and `weakest_season_minutes_share_horizon` let the model discount them. Explicit reliability features were tested by the project and added ≤ +0.0005 because minutes were already present. |
| Available-minutes denominator | `max(Matches played) × 90` is inflated by play-offs in the **Championship** (up to 49 matches observed against 46 league fixtures) and the **Eredivisie** (36–38 against 34), which deflates those players' shares. `minutes_share` exceeds 1.0 on a handful of rows. | Reuse the frozen convention for consistency with `mean_top5_minutes_share`; clip to [0, 1.05]; **record the bias**. A per-club exact match count exists only for the Top Five (`top5_actual_league_standings_2015_2026.csv`); the data-internal proxy reproduces it exactly for only **39.5%** of club-seasons, so a cleaner denominator would need a new source covering the three Tier-2 leagues. |
| Intra-league mid-season transfers | Structurally invisible (§10.1). | Documented limitation. No feature claims to detect them. |
| Profile coverage in recent cohorts | `Height` zero on 4.0% of 2025 rows, `Weight` on 5.6%. | Resolves to 100% / 99.6% on the eligible panel (§8.3). |

---

### 24.3 Target-side limitations that constrain the input design

These are population-side limitations (integrated from `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md`
§15). They are reproduced here because they are the reason several input-side and downstream
decisions are shaped the way they are.

| # | Limitation | Why it matters for this document |
|---|---|---|
| 1 | **Target-window length is a confounder.** Superstar rate runs 0.34% at *t* = 1 to 11.90% at *t* = 5 (ratio 35.0); Elite 5.30% → 38.36% (ratio **7.24**). **585 of 2,101 players have a one-season target window**, and both sustained `Q1` concepts require ≥ 2 Top-Five target seasons, which widens the gradient. | The single largest threat to any H1 result. A horizon comparison can be confounded by *when* a player entered, because entry year determines how much target window exists. **The input side's mitigation is `rs1_calendar_year`, carried as an audit column (§25.1), and the instruction in §6 (H1) to report the entry-year distribution of each class before interpreting Experiment 1.** The modelling stage must handle it explicitly. |
| 2 | **The target window observes a fixed part of each career, not each player's best part.** The window is RS6–10 for every player identically, so a career peaking in RS1–5 is observed in its second half. For forwards this is systematic, since breakout usually sits at ages 19–25. In the audit of the strongest 50 remaining Regulars, **26 had their peak years outside the observed window**, 16 of the strongest 20 recorded more Top-Five G+A outside it than inside, and 13 had a better market rank outside it. | This separates *population definition* from *observation scope*. **No outside-window evidence assigns any label** — every criterion in §5 is evaluated strictly inside the target window. A player who appears Regular for this reason is correctly Regular *under the stated observation scope*, which is the quantity the model is asked to predict. It does mean the task is "predict the RS6–10 window", not "predict career greatness", and the paper must say so. |
| 3 | **Right-censoring.** The corpus ends in 2025/26, so players still inside their target window are systematically under-classified, and most reference Elites the universe misses are one or two seasons short of eligibility rather than genuinely absent. | Compounds limitation 1. Nothing on the input side can repair it; it is a reporting obligation. |
| 4 | **The clean-sheet criterion is team-quality dependent.** 8 of 374 Elites satisfy `CS_ELITE` and 1 qualifies on it alone. The same dependence applies to the `DEF-A` performance form and to branch B of `ESTABLISHED_HIGH_LEVEL_PLAYER`. | Deliberate rather than a confound: those routes measure a player's contribution to a successful side, so club quality is part of the construct. On the input side this is the symmetric reason `clean_sheet_rate` is in the GK pool (§13) — it carries team outcome, which is a real dimension of goalkeeping value — and why it is **not** given to outfielders. |
| 5 | **The market criterion is age-sensitive.** Market value declines with age, so veteran players of genuine quality can fall outside both market branches. | Mirrored on the input side: `age_at_first_observed_rs` is in the common pool precisely because age moderates every market and performance feature (§12.1). |
| 6 | **Player-level clean-sheet data exists only for goalkeepers** — 1,925 non-zero GK seasons, zero for DEF/MID/FWD. | The defender clean-sheet route is necessarily a team-level approximation. This is the same structural fact the input audit finds in §8.2 and the reason the four positional feature spaces are separate (§2). |
| 7 | **Award data is secondary-sourced.** All Yashin and FIFPRO provenance is secondary (Wikipedia plus corroborating outlets); no machine-readable official ranking source was located. Two Yashin rows remain unresolved to a Wyscout id (Samir Handanović, 2019 and 2021, both 10th place) with no Top-3 or label effect. | A `Y`-side quality caveat. It does not touch the input side, which never reads award data (§23.4). |
| 8 | **95.1% Superstar / 84.4% Elite benchmark coverage, not 100%.** Four benchmark Superstars and 46 benchmark Elites fall outside the eligible population, documented individually (§3.3). | The population is a well-defined sample of high-level careers, not the complete set. Generalisation claims must be scoped to the eight-competition universe. |
| 9 | **66.8% of RS1–3 input rows come from the Top Five**, so roughly a third of the early feature matrix is Tier 2. | This is the quantitative reason the Tier-context block exists (§17) and a direct motivation for Experiment 2: a third of the input rows are measured in a different competitive environment from the rest. |

### 24.4 The normalization diagnostic that constrains Experiment 2

The population work ran an empirical translation test that the input side inherits: for players
who move from a league into the Top Five, compare their within-league-season percentile of G+A
per 90 (position-specific) in that league with their percentile in their first Top-Five season.

| League | Movers | Mean percentile shift | vs the accepted floor | Correlation |
|---|---:|---:|---:|---:|
| Eredivisie | 570 | −12.7pp | — | 0.30 |
| Primeira Liga | 381 | −13.3pp | — | 0.35 |
| **Championship** | **859** | **−17.5pp** | **−4.5pp** | 0.25 |
| *(Belgium, not selected)* | 519 | −11.8pp | +1.2pp | 0.29 |
| League One / 3. Liga / Regionalliga | 219 / 119 / 74 | −21.1 / −20.8 / −23.0 | −8.1 / −7.8 / −10.0 | — |

**Conclusion carried forward:** the Championship's −17.5pp shift is 4.5pp beyond the floor already
accepted for the Eredivisie and Primeira Liga — the same *kind* of adjustment, not a different
one. **A simple within-league-season normalization should suffice; no translation model is
required.** That conclusion would *not* hold for League One, 3. Liga or the Regionalliga, which is
one of the reasons they were excluded (§3.3).

This is the direct empirical warrant for the Experiment 2 axes agreed in §6 (H3): professional
metrics adjusted within **league × coarse position × calendar season**, which is exactly the
within-league-season percentile form this diagnostic validated. It also confirms that minutes
share and age need no normalization — they are naturally comparable — and that market value should
be handled as a positional standing rather than raw currency, which is why the percentile form is
reserved for Experiment 2 and excluded from RAW (§20.1).

---

## 25. The final 16-file schema

### 25.1 Column groups

| Group | RS1 | RS1–2 | RS1–3 | RS1–5 | Contents |
|---|---:|---:|---:|---:|---|
| Keys and audit *(not features)* | **7** | **8** | **9** | **11** | `wyscout_id` · `player` · `pos_horizon` · `pos_dominant_share` · `pos_label_mismatch` · `mv_observed_horizon` · **plus one `rsN_calendar_year` per observed Research Season** (RS1 → `rs1`; RS1–2 → `rs1,rs2`; RS1–3 → `rs1..rs3`; RS1–5 → `rs1..rs5`) |
| Profile | 2 | 2 | 2 | 2 | §12.1 — `age_at_first_observed_rs`, `height_cm` |
| Participation / role | 2 | 3 | 3 | 3 | §12.2 — minutes share, minutes per appearance, (+ weakest-season share) |
| Market-value level | 1 | 1 | 1 | 1 | §20.2 — `mv_log_last_horizon` |
| Market history | **2** | **2** | **2** | **2** | §12.4 — `prior_paid_transfers_horizon`, `prior_max_paid_transfer_fee_log_horizon` |
| Availability | 1 | 1 | 1 | 1 | §12.5 — `inj_days_out_horizon` |
| Tier / competition context | 1 | 1 | 1 | 1 | §17.3 — `tier1_minutes_share_horizon` |
| **Professional level** — position-specific | 12–23 | 12–23 | 12–23 | 12–23 | §13–16 — GK 12 · DEF 21 · MID 23 · FWD 21 |
| Professional development | — | 4–5 | 4–5 | 4–5 | §18.3 — 4 concepts per position, **5 for DEF** (revision 3) |
| Role development | — | 1 | 1 | 1 | §19 — `minutes_share_trend_horizon` |
| **Market-value development** | — | **1** | **2** | **2** | §20.3–20.4 — `mv_recent_change_horizon` at every multi-season horizon; **+ `mv_vs_prior_peak_horizon` at RS1–3 and RS1–5 only**, because the two collapse to one column at RS1–2 |
| Tier development | — | 1 | 1 | 1 | §21 — `tier_direction_horizon` |
| Target | 1 | 1 | 1 | 1 | `final_class` — **joined last**, from the frozen `Q1` label file (§5.11) |

Common level block: **9 columns at RS1, 10 at multi-season.**
Development block: **7 columns at RS1–2, 8 at RS1–3 and RS1–5** — and **one more for DEF at every multi-season horizon** (8 / 9 / 9), because of the revision-3 trend `trend_defensive_duels_won_pct`.

**Revision 2 net effect.** `foot_is_left` removed (−1 everywhere) and
`prior_max_paid_transfer_fee_log_horizon` added (+1 everywhere), so **RS1 is unchanged**;
`league_changed_in_horizon_h` removed, so **each multi-season file loses exactly one**. The audit
block grows with the horizon because of the `rsN_calendar_year` columns.

### 25.2 The 16 files

Computed, not estimated: the horizon-restricted position of §9 applied at row level over the
universe panel, joined to the frozen `Q1` artefact
`research/career_population_scope_audit/data/verify_q1_player_level.csv` (2,101 rows).

| File | Model features | Audit cols | Rows | Superstar | Elite | Regular |
|---|---:|---:|---:|---:|---:|---:|
| **GK · RS1** | **21** | 7 | 135 | 10 | 37 | 88 |
| **DEF · RS1** | **30** | 7 | 795 | 23 | 116 | 656 |
| **MID · RS1** | **32** | 7 | 681 | 25 | 116 | 540 |
| **FWD · RS1** | **30** | 7 | 490 | 16 | 105 | 369 |
| GK · RS1–2 | **29** | 8 | 135 | 10 | 37 | 88 |
| DEF · RS1–2 | **39** | 8 | 804 | 21 | 111 | 672 |
| MID · RS1–2 | **40** | 8 | 664 | 25 | 113 | 526 |
| FWD · RS1–2 | **38** | 8 | 498 | 18 | 113 | 367 |
| GK · RS1–3 | **30** | 9 | 135 | 10 | 37 | 88 |
| DEF · RS1–3 | **40** | 9 | 801 | 22 | 109 | 670 |
| MID · RS1–3 | **41** | 9 | 658 | 24 | 115 | 519 |
| FWD · RS1–3 | **39** | 9 | 507 | 18 | 113 | 376 |
| GK · RS1–5 | **30** | 11 | 135 | 10 | 37 | 88 |
| DEF · RS1–5 | **40** | 11 | 812 | 22 | 110 | 680 |
| MID · RS1–5 | **41** | 11 | 655 | 23 | 117 | 515 |
| FWD · RS1–5 | **39** | 11 | 499 | 19 | 110 | 370 |

**Total model-feature slots across the 16 files: 559** (113 + 146 + 150 + 150).
Largest file: **41 features over 655 rows.** Smallest: **21 features over 135 rows.**
Row counts and class counts are **unchanged from revision 1** — only the feature schema changed.
**Revision 3** added 13 professional level features (× 4 horizons) and one DEF trend (× 3
multi-season horizons): 504 + 52 + 3 = **559**.

**Verified for every row of this table:**

- class counts sum exactly to the row count;
- the four rows of each horizon sum to **2,101** players, **74** Superstar, **374** Elite,
  **1,653** Regular — the frozen `Q1` totals, at every horizon;
- the feature count equals `common + professional + development` for that position and horizon;
- RS1 carries **no** development column; RS1–2 carries **one** MV development column; RS1–3 and
  RS1–5 carry **two**;
- GK is identical at all four horizons (135 = 10 / 37 / 88), since no goalkeeper changes
  positional group in any horizon.

> **Two corrections to the v1/v2 version of this table, both now applied.**
>
> **1. Row totals.** DEF / MID / FWD row counts at RS1–2, RS1–3 and RS1–5 were computed from the
> *consolidated* Research Season's attribute position rather than from each club-league row's own
> position, which differs for multi-competition Research Seasons. Corrected per the implementation
> note in §9: `MID · RS1–2` 667 → **664**, `FWD · RS1–2` 495 → **498**, `DEF · RS1–3` 802 →
> **801**, `FWD · RS1–3` 506 → **507**, `MID · RS1–5` 657 → **655**, `FWD · RS1–5` 497 → **499**.
> RS1 and all GK rows were already correct.
>
> **2. Class cells.** v2 deliberately left the DEF / MID / FWD class cells unrestated rather than
> invent them. They are now computed from the frozen `Q1` artefact against the corrected
> horizon-restricted position, so every cell in this table is derived rather than carried over.
>
> Feature counts changed only by the `+1` at RS1–3 and RS1–5 from the new MV development design
> (§20.4). Nothing in this stage reads a class label, so no feature or column definition depends
> on the `Q1` figures — only the sizing columns do.

---

## 26. Where Experiment 1 and Experiment 2 diverge

```
                  Combined Data  (8 competitions, 2015/16-2025/26)
                                    |
                        Research-Season indexing            §3
                                    |
                 player x Research-Season consolidation      §10
                                    |
                 horizon-restricted position assignment      §9
                                    |
                      horizon aggregation (4 horizons)       §11
                                    |
         candidate pools: common + positional + development  §12-§21
                                    |
                  16 candidate files, RAW representation     §25
                                    |
                   [ population/target definitions freeze ]
                                    |
                         join final_class as Y
                                    |
        ========================  THE SPLIT  ========================
                    |                                    |
         EXPERIMENT 1 - RAW                  EXPERIMENT 2 - TIME-ADJUSTED
                    |                                    |
                    |                     temporal adjustment            §6
                    |                     professional metrics:
                    |                       league x coarse position x season
                    |                       -> common anchor season
                    |                     market value:
                    |                       season x coarse position
                    |                       -> common anchor season
                    |                     (tier is NOT an axis)
                    |                                    |
                    +------------------+-----------------+
                                       |
                          identical downstream pipeline,
                            run INDEPENDENTLY in each:
                                       |
                              ANOVA selection
                              correlation pruning
                              imbalance handling
                              hyperparameter tuning
                              LR / RF / XGB / MLP
                              evaluation
                              SHAP
                                       |
                     H3: does the adjustment improve prediction?
```

**Everything above the split line is shared and is what this document specifies.** The two
experiments share the candidate *concepts* and the methodological pipeline. They are **not**
required to end with the same selected features — selection runs independently after the
adjustment, which is the point of the comparison.

**The one rule that makes the comparison valid** is the §6 pre-split rule, enforced in §20.1: the
RAW pool contains no feature that already performs temporal normalisation. This is why
`mv_pos_pctile_*` was removed from the common pool, and why tier is not a normalisation axis
anywhere.

---

## 27. Downstream-only open decisions

> **The shared pre-model input design has no unresolved question.** Every input-side decision is
> frozen (see *Frozen vs open* at the end of this document). The four items below are genuinely
> downstream: three belong to Experiment 2, one to the modelling stage. None of them blocks
> generating the 16 files, and none of them changes a column definition in this specification.

| # | Open item | Belongs to | Status |
|---|---|---|---|
| 1 | **Anchor / reference season** for the temporal adjustment | Experiment 2 | Deliberately deferred by §6. Axes already agreed. |
| 2 | **Professional-stat temporal-adjustment formula** — mean-ratio, median-ratio, z-score, quantile mapping, or another method | Experiment 2 | Deliberately deferred by §6. Axes already agreed: **league × coarse position × calendar season**. Tier is **not** an axis. |
| 3 | **Market-value temporal-adjustment formula** | Experiment 2 | Deliberately deferred by §6. Axes already agreed: **calendar season × coarse position**. |
| 4 | **GK modelling and cross-validation strategy**, given n = 135 with a 10-player Superstar class | Modelling stage | Recorded as a limitation in §24 and explicitly not solved here. Covers the CV scheme, the model family, and how confidently GK results can be reported. |

### Decisions closed in this pass — no longer open

| Previously open | Resolution | Where |
|---|---|---|
| Position split key | **Frozen: horizon-restricted.** Career-wide position never assigns a file. | §9 |
| The two volume composites | **Final exclusion** from the first-pass pools; documented fallback candidates only. | §16 |
| FWD `trend_xg` ~ `trend_touches_in_box` at 0.55 | **Final keep** — two distinct concepts, scoring-opportunity generation vs box involvement. | §18.5 |
| European / national-team exposure | **Rejected and removed from the active design**; demoted to a documentation note. | §23.4 |
| Market-value development representation | **Redesigned** to two self-relative concepts, one of which is dropped at RS1–2 where they coincide. | §20 |

One **build-time verification** remains, which is not a decision: that every pool statistic in
Experiment 2 is computed from the contemporaneous season's pool only (§23.6). Nothing in the RAW
pool uses a pool statistic at all.

One **recorded caveat**, decided and not blocking: at RS1–3 the two MV development columns
correlate at r = 0.971 (§20.5). Both are exported there for architectural consistency; if a
leaner RS1–3 file is later preferred, dropping `mv_vs_prior_peak_horizon` at RS1–3 only is the change
to make.

---

## 28. Provenance of the empirical claims

Every non-obvious number in this document came from an audit run against the project data rather
than from assumption. This appendix records, for each one, **what was tested, the result, and the
conclusion drawn** — so the protocol can be defended rather than merely followed.

Audit scripts are held in the working substrate outside the project tree (they write nothing into
the project). Reused project logic and documents are cited by their real paths.

### 28.1 Input-side audits run for this specification

| Script | What was tested | Key result | Conclusion drawn | Used in |
|---|---|---|---|---|
| `u0_build.py` | Assemble the 8-competition universe panel, 2015/16–2025/26 | 47,572 rows · 14,014 players · 142 columns | The input substrate | §4.5 |
| `u1_grain.py` | Row grain: duplicates per (player, league, season); multi-league seasons; position-field semantics | 47,568 groups, only **4** duplicate rows; **1,272** two-league + 1 three-league player-seasons; the three position-% fields sum to 100 on only 10.6% of rows | The grain is already one row per player-league-season; "multi-club" reduces to "multi-league"; position-% is not a minutes split | §10.1, §8.4 |
| `u3_spells.py` | Cross-check against `production_player_seasons/PRODUCTION_SPELLS.parquet` | **47,537 of 47,539** universe spells carry exactly one club per (player, season, competition) | Wyscout pre-consolidates intra-league club changes — the structural limitation of §10.6 | §10.1, §10.6 |
| `u4_audit.py` | Per-column coverage, null fraction, zero fraction and per-position non-zero rate over the 34,664 qualifying rows | Null fraction **0.00** on every Wyscout metric; GK block null for 92.83% on five columns and structurally **zero** on six others | The dead-column rule must test null **or** structural zero | §8.1, §8.2 |
| `u5_pos.py` | Reconcile the project's two coarse-position maps | Disagreement on **5,409 of 47,572 rows (11.4%)**, entirely `AMF` / `RAMF` / `LAMF` | The population's map (→ MID) must be used, since the target's positional criteria assume it | §9 |
| `u6_rs.py` | Build the Research-Season index and validate it against the frozen label file | `n_senior_qualifying_seasons` reproduced for **2,101 of 2,101** players | The input panel and the population artefact are on the same clock | §4.6 |
| `u7_stab.py` | Season-by-season stability of suspicious columns | Set-piece columns null on **7.0–7.5%** of rows in **every** season; `Height`/`Weight` degrade only in 2024–25 | Genuine stable missingness, not a late-introduced column | §8.3 |
| `u8_minshare.py` | Validate the available-minutes denominator against the real Top-Five standings | Club-max proxy exact for only **39.5%** of club-seasons, always low | Reuse the frozen convention (`max(Matches played) × 90`) and record the play-off bias | §12.2, §24.2 |
| `u9_valid.py` | Reproduce the frozen label's `mean_top5_minutes_share`; measure tier/movement prevalence | Exact for **81.1%**, within 0.01 for 83.9%; tier prevalence table | The denominator convention is the population's; tier movement is rare | §12.2, §17.2 |
| `u10_trf.py` | Transfer events inside a Research Season from `Values_Transfers_Injuries/transfers.csv` | ≥ 1 in-season event for 59% of players at RS1; winter-window 11.9% | A transfer-derived flag was initially attractive — later removed on principle (§17.6) | §17.6 |
| `u11_panel.py` | Apply the project's Part-A/A6 consolidation at the (player × Research Season) grain | 16,369 rows · 2,101 players; families 17 ACC / 57 PER90 / 2 PADJ / 2 AVG / 24 PCT, **all 24 percentages paired** | The reused consolidation transfers cleanly to the Research-Season clock | §10.2 |
| `u12_redund.py`, `u13_spot.py` | Pairwise \|r\| among all candidate metrics, per position | 11–16 pairs at \|r\| ≥ 0.90 per position; `Aerial duels per 90.1` at **1.000**; `minutes_share` ~ raw minutes 0.94–0.95 | The duplicate-concept table of §8.4 and every pool exclusion | §8.4, §13–16 |
| `u14_trend.py`, `u15_stab_mv.py` | The five trend formulations at H = 2, 3, 5: mutual redundancy, level contamination, leave-one-season-out instability | At H=2 all five **identical** (\|r\| 1.000); at H=3 `last−first` ≡ slope; level contamination A 0.05–0.12 vs B 0.04–0.24; instability C 0.41 … E 0.54 | Form A selected, with C's stability edge identified as a test artefact | §18.1 |
| `u16_mvrank.py` | MV representation redundancy and era drift | log-mean ~ log-max 0.985; positional ~ world rank 0.949; `PAdj Interceptions` −23% and `Progressive passes per 90` −20% across 2015–2025 while `xG per 90` is flat | One MV level column; era drift is real and partly definitional — the H3 motivation | §12.3, §6 (H3), §20.2 |
| `u17_horagg.py` | Plain mean vs minutes-weighted mean vs true denominator reconstruction, across horizon seasons | r 0.938–0.997; `Save rate, %` diverges most; \|true − minutes-weighted\| 0.24–0.65pp vs \|true − plain\| 0.50–1.08pp | Minutes-weighting for rates, denominator reconstruction for percentages | §11 |
| `u18_euro.py` | European / national-team exposure coverage | UCL/UEL/UECL minutes for 25.2% at RS1 → 53.1% at RS1–5, but `sofa_id` present on only **88.1%** of panel rows | Excluded: a zero cannot be distinguished from "unmapped", which is a confirmed leak class | §23.4 |
| `u19_age.py` | Semantics of the raw `Age` column | Mean +0.63 y ahead of the season start, sd 0.33, no monotone drift | `Age` is season-aligned but imprecise — derive age from `Birthday` instead | §12.1 |
| `u20_final.py`, `w2_ties.py` | Horizon position assignment: ties, plurality, unassignable | **0 ties** at every horizon; dominant share < 0.50 for 0 / 0 / 12 / 15 players; 0 unassignable | The minutes-majority rule is effectively unambiguous | §9 |
| `v1_mv_tier.py`, `v2_tier.py` | Self-relative MV forms; last-RS cross-tier prevalence and direction resolvability; `league_changed` redundancy | Only **9–10 of 2,101** players played both tiers in the last RS, direction resolvable for 0–33% of those; `league_changed` ~ tier-1 share **r ≈ 0.00**, invisible to every tier variable for 6.5% → 20.1% of players | No last-RS movement column; `league_changed_in_horizon_h` retained in revision 1, then **removed in revision 2** (§17.5) | §17.5, §17.7 |
| `v3b.py`, `v4_confirm.py` | Trend-candidate stability, level contamination and mutual redundancy per position, over 11–17 candidates | Final sets: mean mutual \|r\| 0.08–0.17; `clean_sheet_rate` trend ~ its own level **0.00**; FWD `xG` ~ `Touches in box` 0.55 | The concept-driven re-selection of the four trends per position | §18.3, §18.5 |
| `w1_final.py` | `Q1` labels × horizon-restricted position; the two-concept MV design; Research-Season calendar gaps | Every horizon sums to 2,101 / 74 / 374 / 1,653; recent ≡ peak **exactly** at RS1–2, r 0.971 at RS1–3, **0.770** at RS1–5, with **81.0%** of players at or below their prior peak by RS1–5; calendar gaps for 9.1% / 14.5% / 24.7% | The §25 schema table, the MV two-concept design, and the chronology correction of §4.4 | §4.4, §20.3, §25.2 |

### 28.2 Reused project logic and prior measurement

Nothing in §10 or §11 was designed from scratch. These are the project artefacts the input design
reuses, and the prior measurements it relies on instead of re-testing.

| Source | What it provides | Status here |
|---|---|---|
| `C:\ml_work\mv_panel\s2d2_rebuild.py` lines 86–240 | The complete Part-A/A6 consolidation: the column-family split, the percentage volume-partner map with its five specials, the minutes-weighted per-90 rule, the volume-weighted average rule | **Reused**, with the four corrections of §10.3 |
| `feature engineering/FEATURE_ENGINEERING_PLAN.md` §A5 | Measured head-to-head of four representations for multi-row player-seasons: consolidation 0.8116 overall and **0.7581 on movers** vs 0.7476–0.7536 | **Reused** — settles §10 without re-testing |
| Same, §A5 "Rejected on measured evidence" | Signed transfer direction, `tier_delta`, fee and move timing at **+0.0000 R²**; best/worst-tier split stat lines neutral-to-negative at every tier gap and position; position-% ≤ +0.0017 and negative for MID | **Reused** as the warrant for several exclusions |
| Same, §B1.2–B1.4 | Global exclusions; the structural dead-column audit (42 dead columns for GK); the surviving raw performance sets | **Reused** as the starting schema for §13–16 |
| Same, §B2 patterns 1, 3, 4, 6 | Volume beats efficiency at every position (shots/90 0.318 vs conversion 0.007); dribbling signal **rises** in weaker leagues (0.040 → 0.091); a reliability threshold near **900 minutes**; GK distribution is ambition not accuracy (+0.048 vs +0.012) | **Reused** as football-evidence for specific pool choices |
| Same, §B3.2 | The maximal trend block — 6 metrics × 10 representations = **60 columns per position** — measured at +0.0174 to +0.0312 standalone but **−0.0007 to +0.0004 incremental** | **Reused** as the warrant for only 4 trends per position (§18.2) |
| Same, §B3.10 | 24 tournament features, incremental ≈ **0.0000** | **Reused** in the European-exposure rejection (§23.4) |
| Same, §B7 | The four confirmed leaks with magnitudes: `Contract expires` +0.0808, `sofa_id` presence +0.035, career-wide `age_first_top3` +0.078 collapsing to +0.0001 once windowed, post-cutoff MV R² 0.8159 → 0.8811 | **Reused** as the leakage register of §23.2 |
| `tiers/league_tiers.csv` | The competition → tier mapping; verified to equal the study's Tier 1 / Tier 2 across the eight competitions | **Reused** directly |
| `research/career_population_scope_audit/data/mv_world_index_v2.pkl` | Per-season world rank, positional rank and positional pool size over the full 2,041-file corpus; covers 99.4% of panel rows | **Reserved for Experiment 2** — not used in RAW (§20.1) |
| `research/career_population_scope_audit/scripts/b2_labels_fixed.py` lines 44–47 | The available-minutes convention the frozen labels use | **Reused** for `minutes_share_horizon` (§12.2) |
| `research/career_population_scope_audit/scripts/a1_build_panel.py` `role()` | The coarse position map, including `AMF` → MID | **Reused** as the authoritative mapping (§9) |
| `research/career_population_scope_audit/scripts/e2_features_and_comparability.py` `league_of()` | "Which universe league does this player belong to this season" = most minutes | **Reused** for `tier_main` and `tier_direction_horizon` |
| `research/career_population_scope_audit/scripts/VERIFY_Q1.py` | Independent verification of the frozen target: all checks pass, 0 discrepancies, 18/18 regression cases | **Cited** as the `Y`-side warrant (§5.10) |
| `research/career_population_scope_audit/data/verify_q1_player_level.csv` | The canonical 2,101-row label artefact | **The join source** for `final_class` (§5.11, §25.2) |
| `research/career_population_scope_audit/data/top5_actual_league_standings_2015_2026.csv` | 1,072 reconstructed Top-Five club-seasons with real final positions | **`Y`-side only** — used by §5.5 branch B; never an input feature |
| `research/academic_research/nba-player-career-trajectories-with-machine-learning.pdf` | The source paper (Milošević et al., *J. Sports Analytics* 12(0), 2026). Read for: position handling (one-hot in a shared space), the seasons-6–10 target window, the ≥1-primary-OR-≥2-secondary class architecture, cross-season aggregation by arithmetic mean, the exclusion of age/height/weight, the `SP` durability variable, the ANOVA-then-correlation selection procedure, the era-average scaling form and its stated justification, and the ROC AUC 0.671 rookie-season result | **Cited throughout §2**; every NBA claim in this document is taken from it rather than inferred |

### 28.3 Deliberately *not* reused

| Artefact | Why not |
|---|---|
| `feature engineering/A1-A7 Market Value Targets/Final Vector - {GK,DEF,MID,ATT}.csv` | The A1–A7 **market-value** vectors, 238 / 265 / 234 / 286 features. Block 6 is effectively every Wyscout column for every position (MID and ATT identical apart from penalties) — the kitchen-sink this stage exists to avoid. Blocks 3, 4, 7, 8, 13, 15 are cutoff-cohort and peer-fold constructions that would leak or be undefined on a Research-Season clock. Used only as a reference for *which columns exist*. |
| `production_vectors/`, `production_professional/PRODUCTION_B_TARGETS.parquet`, `PRODUCTION_PL.parquet` | Built for the project's own A/B targets and the live product: modelled quantities, cohort-aligned, several are out-of-fold predictions. |
| `awards_and_extra_data_collection/` | The **target** substrate (TOTS, Ballon d'Or, FIFPRO XI, Golden Shoe, Yashin). Never joined on the input side. |
| `Combined Data_2026-09-01/tournament_detail.csv` | `sofa_id`-gated continental and international data; 17 competitions and **no domestic league**. See §23.4. |

---

## Table A — Common features

| Feature | RS1? | Multi-season? | Definition | Aggregation | Why included |
|---|:-:|:-:|---|---|---|
| `age_at_first_observed_rs` | ✓ | ✓ | **Exact continuous** years from `Birthday` to the start of the first observed Research Season (1 July of the RS1 season) | Anchored at RS1; never averaged, never rounded; **numerically identical across all four horizons** | Age at entry spans 16–35 (mean 23.45) — the dominant career-stage confound and the control for H1. Named *first observed* because the corpus starts 2015/16 |
| `height_cm` | ✓ | ✓ | Height in cm | Highest-minutes context | 100% coverage; real meaning for GK and aerial duels |
| `minutes_share_horizon` | ✓ | ✓ | Σ minutes ÷ Σ available minutes, available = `max(Matches played) × 90` per league-season; clip [0, 1.05] | Ratio of sums | The single participation level feature. Championship plays 46 matches to Bundesliga's 34, so raw minutes are not comparable. Replaces raw minutes (r 0.94–0.95) and matches (0.85–1.00) |
| `minutes_per_appearance_horizon` | ✓ | ✓ | Σ minutes ÷ Σ matches | Ratio of sums | Only available starter-vs-substitute proxy — no `starts` field exists. Distinct for GK (r 0.21) and DEF (0.69) |
| `weakest_season_minutes_share_horizon` | — | ✓ | Min single-season `minutes_share` in the horizon | **Min** | The reliability signal for the measured ~900-minute threshold; no mean can express it. Equals `minutes_share_horizon` at RS1 |
| `mv_log_last_horizon` | ✓ | ✓ | `log(mv_end_eur)` of the last horizon season, fallback `mv_start_eur` | Latest observed | Compact self-contained RAW level. Raw skew 3.45 → log −0.25. 98.4% coverage in every horizon season |
| `prior_paid_transfers_horizon` | ✓ | ✓ | `tm_prior_paid_transfer_count` of the last horizon season | Latest cumulative | *How often* the market has paid a fee — a career-event count, distinct from the MV level. Source cutoff is inside the season |
| `prior_max_paid_transfer_fee_log_horizon` | ✓ | ✓ | `log1p(tm_prior_max_fee_eur)` of the **same** last horizon season | Latest cumulative maximum | *How much* at its peak — the count cannot distinguish a €60m move from a €200k one. Correlated with the count at only 0.775. `log1p` because raw skew is 5.12 (log1p −0.33) and `log1p(0) = 0` maps "no prior fee" to exactly zero. Verified same-cutoff, cumulative and time-valid (§12.4) |
| `inj_days_out_horizon` | ✓ | ✓ | Σ `inj_days_out` over horizon seasons | **Sum** | One column for an invisible dimension. A **lower bound** — zero means "nothing documented" (46.1% of rows) |
| `tier1_minutes_share_horizon` | ✓ | ✓ | Top-Five minutes ÷ all horizon minutes | Horizon minutes ratio | The core competitive-exposure feature. Also carries within-season cross-level play by taking a value strictly in (0, 1) |

---

## Table B — Position-specific pools

### GK — 12

| Feature | Concept / block | Aggregation | Basic / advanced | Why included |
|---|---|---|---|---|
| `Save rate, %` | Shot stopping | denominator reconstruction | basic | The raw stopping rate |
| `Prevented goals per 90` | Shot stopping | minutes-weighted | **advanced** | xG-adjusted stopping; standard pair with save rate (r 0.757) |
| `Conceded goals per 90` | Shot stopping | minutes-weighted | basic | Absolute goals-against rate |
| `xG against per 90` | Shot stopping | minutes-weighted | **advanced** | Quality of workload faced; replaces `Shots against per 90` (r 0.881) |
| `clean_sheet_rate` | **Clean-sheet outcome** | `Clean sheets` ÷ `Matches played` | basic | Team-outcome dimension, only −0.62 with conceded/90; underlies the `CS_*` target routes |
| `Passes per 90` | Distribution | minutes-weighted | basic | Involvement in build-up |
| `Accurate short / medium passes, %` | **Distribution — short build-up** | denominator reconstruction | basic | **Revision 3.** Playing out from the back under pressure — the defining change in the goalkeeper's job over the study period, and previously unrepresented. Partner volume `Short / medium passes per 90` |
| `Long passes per 90` | Distribution | minutes-weighted | basic | Distribution volume at range |
| `Average long pass length, m` | Distribution | **long-pass-volume-weighted** | **advanced** | Distribution *range*; measured top-3 GK signal. "Ambition, not accuracy" |
| `Accurate long passes, %` | Distribution | denominator reconstruction | basic | The one accuracy term, secondary by design |
| `Exits per 90` | Box control | minutes-weighted | **advanced** | Sweeper-keeper reach; replaces GK aerial volume (r 0.710) |
| `Aerial duels won, %` | Box control | denominator reconstruction | basic | Success in the air |

### DEF — 21

| Feature | Concept / block | Aggregation | Basic / advanced | Why included |
|---|---|---|---|---|
| `PAdj Interceptions` | Defending | minutes-weighted | **advanced** | Top measured DEF volume signal (0.275); possession-adjusted, so not a team-style artefact |
| `PAdj Sliding tackles` | **Defending — tackling** | minutes-weighted | **advanced** | **Revision 3.** **Tackling, previously absent from every pool.** A defensive duel is an engagement, an interception a pass cut out, a block a shot stopped — none is a tackle. Possession-adjusted to share the scale of `PAdj Interceptions` |
| `Defensive duels per 90` | Defending | minutes-weighted | basic | Engagement volume |
| `Defensive duels won, %` | Defending | denominator reconstruction | basic | Duel quality |
| `Shots blocked per 90` | Defending | minutes-weighted | basic | Last-ditch defending |
| `Aerial duels per 90` | Aerial | minutes-weighted | basic | Aerial exposure — a separate selection from success for CBs |
| `Aerial duels won, %` | Aerial | denominator reconstruction | basic | Aerial quality |
| `Passes per 90` | Passing | minutes-weighted | basic | Involvement |
| `Accurate passes, %` | Passing | denominator reconstruction | basic | Security on the ball |
| `Progressive passes per 90` | Progression | minutes-weighted | **advanced** | Ball progression; replaces forward and final-third passing (r 0.806–0.928) |
| `Accurate progressive passes, %` | **Progression — quality** | denominator reconstruction | basic | **Revision 3.** Progression was **attempt volume only**; a defender who attempts many forward passes and loses them is a liability, not a ball-player. Partner volume `Progressive passes per 90` |
| `Long passes per 90` | Progression | minutes-weighted | basic | Switch-of-play volume |
| `Accurate long passes, %` | Progression | denominator reconstruction | basic | Long-pass execution |
| `Progressive runs per 90` | Carrying | minutes-weighted | **advanced** | Ground gained carrying; replaces accelerations (r 0.707) |
| `Goals per 90` | Attacking | minutes-weighted | basic | Realised output; defenders take almost no penalties, so NPG is unnecessary |
| `xG per 90` | Attacking | minutes-weighted | **advanced** | Expected output — the stable counterpart |
| `xA per 90` | Creation | minutes-weighted | **advanced** | Creation; over `Key passes per 90` (r 0.867) |
| `Crosses per 90` | Creation | minutes-weighted | basic | The full-back service term; flank splits dropped |
| `Accurate crosses, %` | **Creation — delivery quality** | denominator reconstruction | basic | **Revision 3.** Crossing was volume-only; for the primary crossers in this corpus, delivery that does not arrive is not a contribution. Partner volume `Crosses per 90`. **8.9% null at RS1** — centre-backs who never cross |
| `Touches in box per 90` | **Attacking penetration** | minutes-weighted | basic | **Revision 3.** Box **arrival**, a different act from delivery into the box; the attacking full-back was previously only inferable from crossing volume and `xA` |
| `Yellow cards per 90` | Discipline | minutes-weighted | basic | 92.6% non-zero; card risk is a genuine defender trait |

### MID — 23

| Feature | Concept / block | Aggregation | Basic / advanced | Why included |
|---|---|---|---|---|
| `Passes per 90` | Passing | minutes-weighted | basic | Involvement |
| `Accurate passes, %` | Passing | denominator reconstruction | basic | Security |
| `Progressive passes per 90` | Progression | minutes-weighted | **advanced** | Progression through midfield |
| `Long passes per 90` | **Long distribution** | minutes-weighted | basic | **Revision 3.** **Switching play had no representation of any kind in the MID pool.** `Progressive passes per 90` counts forward progress of any length; neither it nor final delivery identifies the player who changes the side of the pitch |
| `Accurate long passes, %` | **Long distribution — quality** | denominator reconstruction | basic | **Revision 3.** Admitted with its volume because neither half is a measurement alone: volume identifies the role, a rate over unknown attempts is uninterpretable. Partner volume `Long passes per 90` |
| `Passes to penalty area per 90` | Progression | minutes-weighted | **advanced** | Progression into the box; over deep completions (r 0.791) |
| `Crosses per 90` | **Wide delivery** | minutes-weighted | basic | **Revision 3.** `RMF` / `LMF` / `RAMF` / `LAMF` sit in this pool and crossing is their primary output; `Passes to penalty area per 90` counts ground passes |
| `xA per 90` | Creation | minutes-weighted | **advanced** | Expected creation |
| `Assists per 90` | Creation | minutes-weighted | basic | Realised creation — a midfielder's signature output |
| `Smart passes per 90` | Creation | minutes-weighted | **advanced** | One line-breaking-pass metric; over through passes (r 0.764) |
| `Dribbles per 90` | Carrying | minutes-weighted | basic | 1v1 volume |
| `Successful dribbles, %` | Carrying | denominator reconstruction | basic | 1v1 success, secondary by design |
| `Progressive runs per 90` | Carrying | minutes-weighted | **advanced** | Ground gained |
| `xG per 90` | Scoring | minutes-weighted | **advanced** | Chance quality |
| `Non-penalty goals per 90` | Scoring | minutes-weighted | basic | Output without penalty duty |
| `Shots per 90` | Scoring | minutes-weighted | basic | Shot volume — the reliable half of finishing |
| `Defensive duels per 90` | Defending | minutes-weighted | basic | Separates the No. 6 from the No. 10 |
| `Defensive duels won, %` | Defending | denominator reconstruction | basic | Duel quality |
| `PAdj Interceptions` | Defending | minutes-weighted | **advanced** | Positional defending, possession-adjusted |
| `PAdj Sliding tackles` | **Defending — tackling** | minutes-weighted | **advanced** | **Revision 3.** The committed tackle is a core holding-midfield function, distinct from the engagement count and from anticipation |
| `Aerial duels per 90` | **Aerial involvement** | minutes-weighted | basic | **Revision 3.** Restores the aerial **volume** the pool lacked: a win rate gives no indication of how many duels it covers, so the destroyer and the technician can share a rate on entirely different involvement |
| `Aerial duels won, %` | Aerial | denominator reconstruction | basic | Duel strength |
| `Yellow cards per 90` | Discipline | minutes-weighted | basic | Engagement and card risk |

### FWD — 21

| Feature | Concept / block | Aggregation | Basic / advanced | Why included |
|---|---|---|---|---|
| `Non-penalty goals per 90` | Scoring | minutes-weighted | basic | Output; over `Goals per 90` (r 0.960) so penalties don't read as finishing |
| `xG per 90` | Scoring | minutes-weighted | **advanced** | Chance quality |
| `Shots per 90` | Scoring | minutes-weighted | basic | Volume — signal 0.318 vs conversion's 0.007 |
| `Shots on target, %` | Scoring | denominator reconstruction | basic | One efficiency term, secondary by design |
| `Touches in box per 90` | Box involvement | minutes-weighted | **advanced** | Where a striker operates |
| `Offensive duels per 90` | Box involvement | minutes-weighted | basic | How often he contests there |
| `xA per 90` | Creation | minutes-weighted | **advanced** | Expected creation |
| `Assists per 90` | Creation | minutes-weighted | basic | Realised creation |
| `Passes to penalty area per 90` | Creation | minutes-weighted | **advanced** | Wide-forward / false-nine service |
| `Crosses per 90` | **Wide delivery** | minutes-weighted | basic | **Revision 3.** `LW` / `RW` / `LWF` / `RWF` sit in this pool; without it the pool could not distinguish a wide forward's output from a central striker's |
| `Dribbles per 90` | Carrying / 1v1 | minutes-weighted | basic | 1v1 volume; signal rises in weaker leagues (0.040 → 0.091) |
| `Successful dribbles, %` | Carrying / 1v1 | denominator reconstruction | basic | 1v1 success |
| `Progressive runs per 90` | Carrying / 1v1 | minutes-weighted | **advanced** | Ground gained |
| `Aerial duels per 90` | Aerial | minutes-weighted | basic | Target-man exposure |
| `Aerial duels won, %` | Aerial | denominator reconstruction | basic | Aerial success |
| `Passes per 90` | Link play | minutes-weighted | basic | Build-up involvement |
| `Accurate passes, %` | Link play | denominator reconstruction | basic | Retention |
| `Defensive duels per 90` | Pressing / work rate | minutes-weighted | basic | Defensive **engagement volume** |
| `Defensive duels won, %` | **Pressing — outcome** | denominator reconstruction | basic | **Revision 3.** The pool counted engagements and nothing about the outcome, so a forward who presses constantly and wins nothing scored identically to one who presses constantly and wins the ball. Partner volume `Defensive duels per 90` |
| `PAdj Interceptions` | **Counter-pressing** | minutes-weighted | **advanced** | **Revision 3.** Reading and taking the opponent's first pass out of defence — a distinct act from contesting a ball both players can reach. Possession-adjusted, matching the DEF and MID pools |
| `Fouls suffered per 90` | Fouls drawn | minutes-weighted | basic | Drawing fouls — a distinct retention outcome (r 0.508 with offensive duels) |

---

## Table C — Development features

All use **Form A**: `last observed horizon season − mean(earlier observed horizon seasons)`.
**None exist at RS1.** `✓` = present.

| Feature | Domain | Positions | RS1–2? | RS1–3? | RS1–5? | Formula | Why included |
|---|---|---|:-:|:-:|:-:|---|---|
| `trend_save_rate` | professional — shot stopping | GK | ✓ | ✓ | ✓ | Form A on `Save rate, %` | The stopping dimension; more stable and more interpretable than `Prevented goals per 90` (0.49 vs 0.52), which is 0.65 redundant with it |
| `trend_clean_sheet_rate` | professional — **outcome** | GK | ✓ | ✓ | ✓ | Form A on `clean_sheet_rate` | **Trend \|r\| with its own level = 0.00** — pure development information. Replaces the earlier duplicate shot-stopping trend |
| `trend_avg_long_pass_length` | professional — distribution | GK | ✓ | ✓ | ✓ | Form A on `Average long pass length, m` | Most stable trend in the GK set (0.39); distribution *range*, the measured GK signal. Over `Long passes per 90` (r_lvl 0.37) |
| `trend_exits` | professional — box control | GK | ✓ | ✓ | ✓ | Form A on `Exits per 90` | The fourth distinct GK dimension |
| `trend_padj_interceptions` | professional — defending | DEF, **MID** | ✓ | ✓ | ✓ | Form A on `PAdj Interceptions` | Possession-adjusted, so not a team-style artefact; shared across DEF and MID for cross-position comparability |
| `trend_aerial_won_pct` | professional — aerial | DEF | ✓ | ✓ | ✓ | Form A on `Aerial duels won, %` | The only aerial representative; conceptually essential for centre-backs |
| `trend_defensive_duels_won_pct` | professional — **ground defending** | **DEF** | ✓ | ✓ | ✓ | Form A on `Defensive duels won, %` | **Revision 3 — the one approved new professional trend.** The DEF trend block tracked reading, aerial play, progression and creation and contained **no measure of ground defending at all**, although becoming a reliable one-on-one defender is the central developmental task of a young centre-back or full-back. `trend_padj_interceptions` tracks reading the game, a different skill; `trend_aerial_won_pct` covers only the aerial contest. Admitted on that conceptual gap alone — no ANOVA, no target, no correlation threshold. **Tackling development was considered and not added**: a rising or falling tackle rate is ambiguous in direction, since defenders often tackle *less* as they learn to hold position, so the trend would be stylistic rather than a measure of improvement |
| `trend_progressive_passes` | professional — progression | DEF, MID | ✓ | ✓ | ✓ | Form A on `Progressive passes per 90` | Over `Passes per 90`, which is 0.58 redundant with it and a weaker concept |
| `trend_xa` | professional — **creation** | DEF, MID, **FWD** | ✓ | ✓ | ✓ | Form A on `xA per 90` | **Added to all three outfield positions.** Replaces a duplicate passing-volume trend in DEF and a duplicate scoring trend in FWD |
| `trend_xg` | professional — **scoring** | MID, FWD | ✓ | ✓ | ✓ | Form A on `xG per 90` | **Added to MID**, which previously had no scoring development. More stable and less level-contaminated than NPG (0.40/0.04 vs 0.52/0.03 for MID) |
| `trend_touches_in_box` | professional — box involvement | FWD | ✓ | ✓ | ✓ | Form A on `Touches in box per 90` | Box presence; over `Offensive duels per 90`, which is 0.73 redundant with the carrying slot |
| `trend_dribbles` | professional — carrying | FWD | ✓ | ✓ | ✓ | Form A on `Dribbles per 90` | Over `Progressive runs per 90` (r_lvl 0.38 vs 0.27) |
| `minutes_share_trend_horizon` | **role** | all four | ✓ | ✓ | ✓ | Form A on `minutes_share` | *Is he gaining or losing playing importance?* \|r\| with its own level 0.01–0.03; the most directly interpretable development variable in the schema |
| `mv_recent_change_horizon` | **market value** | all four | ✓ | ✓ | ✓ | `log(MV_last) − log(MV_previous_RS)` | *What happened economically in the latest observed step?* Self-relative, pool-free, hence RAW-safe. The least level-contaminated economic feature (\|r\| with level 0.19 / 0.28 / 0.28). **At RS1–2 it also represents current-versus-prior-peak**, because only one prior Research Season exists |
| `mv_vs_prior_peak_horizon` | **market value** | all four | **—** | ✓ | ✓ | `log(MV_last) − max(log MV over earlier RS)` | *Is he above, at, or below his own highest previous level?* **Omitted at RS1–2**, where it is element-wise identical to `mv_recent_change_horizon`. Earns its column at RS1–5, where **81.0%** of players sit at or below their own prior peak and r with recent change falls to 0.770 |
| `tier_direction_horizon` | **competition tier** | all four | ✓ | ✓ | ✓ | +1 Tier 2→1, 0 stable, −1 Tier 1→2, first vs last horizon season | One ordinal column for progression (5.9/9.6/12.8%), decline (2.9/2.9/4.1%) and stability, pointing in the direction the universe design exists to observe |

**Per-position totals.** Identical for GK, MID and FWD; **DEF carries one professional trend
more** since revision 3.

| Horizon | Professional | Role | Market value | Tier | **Total development** |
|---|---:|---:|---:|---:|---:|
| RS1 | 0 | 0 | 0 | 0 | **0** |
| RS1–2 | 4 *(DEF 5)* | 1 | **1** | 1 | **7** *(DEF 8)* |
| RS1–3 | 4 *(DEF 5)* | 1 | **2** | 1 | **8** *(DEF 9)* |
| RS1–5 | 4 *(DEF 5)* | 1 | **2** | 1 | **8** *(DEF 9)* |

**Per position, the professional trends are — GK 4 · DEF 5 · MID 4 · FWD 4:**

```
GK    Save rate, %  ·  clean_sheet_rate  ·  Average long pass length, m  ·  Exits per 90
DEF   PAdj Interceptions  ·  Aerial duels won, %  ·  Progressive passes per 90  ·  xA per 90
      ·  Defensive duels won, %                                            <- revision 3
MID   Progressive passes per 90  ·  xA per 90  ·  xG per 90  ·  PAdj Interceptions
FWD   xG per 90  ·  Touches in box per 90  ·  xA per 90  ·  Dribbles per 90
```

As derived column names:

```
GK    trend_save_rate · trend_clean_sheet_rate · trend_avg_long_pass_length · trend_exits
DEF   trend_padj_interceptions · trend_aerial_won_pct · trend_progressive_passes · trend_xa
      · trend_defensive_duels_won_pct                                       <- revision 3
MID   trend_progressive_passes · trend_xa · trend_xg · trend_padj_interceptions
FWD   trend_xg · trend_touches_in_box · trend_xa · trend_dribbles
```

**Revision 3 added no trend to GK, MID or FWD.** A GK short-build-up trend, a MID
long-distribution trend and a FWD pressing trend were each proposed and **not approved**; the
four trends in those three pools are unchanged and remain exactly as listed above.

---

## Table D — Decision register

| Topic | Final recommendation | Evidence / rationale | Rejected alternatives | Still open? |
|---|---|---|---|---|
| **Universe and clock** | 8 competitions, Tier 1 = Top Five, Tier 2 = Eredivisie + Primeira Liga + Championship; Research-Season clock; ≥6 seasons | Inherited from the frozen population framework. Tier mapping verified against `tiers/league_tiers.csv`. RS index reproduces the label file's season counts for **2,101/2,101 players** | — | No |
| **Position split key** | Minutes-majority **within the horizon**; `AMF`/`RAMF`/`LAMF` → MID | Horizon-restricted is observable, deployable and leak-free; career-wide reads the target window. Project's two position maps disagree on 11.4% of rows; the label's criteria used the MID reading. **Zero ties** at any horizon | Career-wide label position; `s2d2` `POSFAM` (AMF→ATT); last-season primary position | **No — FROZEN.** The 12.1% (RS1) → 4.3% (RS1–5) disagreement with the label's career-wide position is accepted, carried as `pos_label_mismatch` for audit, and stated in the paper |
| **Same-season consolidation** | Reuse `s2d2_rebuild.py` lines 86–240 at the (player × Research Season) grain: sum accumulators, minutes-weight per-90s, reconstruct percentages, attributes from the highest-minutes context. **Correct** the long-pass-length weighting | Measured head-to-head: consolidation wins overall (0.8116) **and** on movers (0.7581 vs 0.7476–0.7536). Split stat lines fail on sample size (median 335 min in the best-tier context). Only 2.75% of universe player-seasons span two leagues | Per-row representations; highest-minutes row; best/worst-tier split stat lines; signed transfer direction and fee (+0.0000 R²) | No — settled by prior measurement |
| **Horizon aggregation** | Minutes-weighted mean for rates; denominator reconstruction for percentages; ratios-of-sums for exposure; latest for MV and market history; sum for injuries; min for the reliability column; anchored at RS1 for age. Accumulators are weights, not features | Matches the within-season rule, so one concept has one formula at both levels. Minutes-weighting matters exactly where it should (`Save rate, %` r 0.938 vs a plain mean). Reconstruction beats minutes-weighting by 0.24–0.65 pp and costs nothing | Plain mean for rates; minutes-weighted percentages; season totals as features; keeping mean+max+last+total of each concept | No |
| **Common pool** | 9 columns at RS1, 11 at multi-season (Table A) | Minutes share vs raw minutes vs matches correlate 0.85–1.00 — one concept, one column. Position-% measured at ≤ +0.0017 and negative for MID | Raw minutes and matches; MV mean/max/world rank; nationality; positional-versatility %; weight; contract length; European exposure | No |
| **GK pool** | **12** (revision 3): shot stopping 4 · clean-sheet rate 1 · distribution **5** · box control 2 | "Distribution is ambition, not accuracy" (+0.048 vs +0.012). xG against replaces shots against (0.881); exits replace GK aerial volume (0.710). Clean-sheet rate retained as its own dimension (−0.62 with conceded/90) | The full 58-column surviving GK set; accuracy as primary; GK interceptions and defensive actions — **both re-examined and again rejected in revision 3**, on the n = 135 constraint and, for `Defensive duels won, %`, on 14.8% RS1 nullity | No — but see the n = 135 constraint |
| **DEF pool** | **21** (revision 3): defending **5** · aerial 2 · passing-progression **6** · carrying 1 · attacking-creation **6** · discipline 1 | Every exclusion is an \|r\| ≥ 0.80 duplicate of something kept. Attacking and creation retained in full — modern full-back value is in the final third | The 86-column surviving set; five further passing variants; flank-split crossing; accelerations; key passes. **Revision 3 reversed three of the original exclusions** — `PAdj Sliding tackles` (tackling had no representative in any pool), `Accurate crosses, %` and `Accurate progressive passes, %` (both concepts were carried as attempt volume only) — and added `Touches in box per 90` | No |
| **MID pool** | **23** (revision 3): passing 2 · progression 2 · **long distribution 2** · creation-delivery **4** · carrying 3 · scoring 3 · defending **4** · aerial-discipline **3** | Must span DMF → AMF because `AMF` → MID. All omitted passing variants are ≥0.92 correlated with what is kept | The 87-column surviving set; `Successful attacking actions per 90`; `Duels per 90`; key passes; through passes; final-third passes; deep completions. **Revision 3 corrected two real omissions**: the pool had **no long-pass metric at all** despite `AMF`→MID and the deep-lying-playmaker range it must span, and it carried an aerial **win rate with no volume** | **No** — composites finally excluded |
| **FWD pool** | **21** (revision 3): scoring 4 · box involvement 2 · creation-delivery **4** · carrying 3 · aerial 2 · link play 2 · pressing **3** · fouls drawn 1 | Volume primary, efficiency secondary — conversion % measured at 0.007 against shots/90 at 0.318. NPG over goals (0.960) | The 89-column surviving set; goal conversion %; `Goals per 90`; penalties taken; head goals; smart passes; **`Yellow cards per 90`, proposed in revision 3 and not approved**. **Revision 3 did correct the pressing block**, which counted defensive engagements with no outcome term and no interception metric, and added the wide-delivery term `Crosses per 90` | **No** — composites finally excluded |
| **The two volume composites** | **Excluded** — `Duels per 90` and `Successful attacking actions per 90` | Each is a sum of components already in the pools; §28 asks for one strong feature over near-duplicates | Including them | **No — FINAL EXCLUSION.** Retained only as documented second-pass fallback candidates (§16); not counted in any feature total. They were the project's strongest measured volume metrics (0.371, 0.369), which is why the fallback is recorded |
| **Tier features** | `tier1_minutes_share_horizon` at every horizon; `tier_direction_horizon` at multi-season. **`league_changed_in_horizon_h` was added in revision 1 and REMOVED in revision 2** (§17.5) | Tier-1 exposure is the core context feature and also carries within-season cross-level play by taking a value in (0, 1). League change is orthogonal to tier exposure (r ≈ 0.00) and to transfer history (0.14–0.20), and is invisible to every tier variable for 6.5% → 20.1% of players — the **within-tier** moves | Tier-2 share; n Tier-1 seasons; highest tier reached; last tier; n tier changes; tier-share delta; up/down binaries; any tier weighting of performance | No |
| **`winter_transfer_h`** | **Removed as a model feature** | The research question is the competitive environment the player actually played in, not transaction mechanics (permanent / loan / loan return / January). `transfers.csv` may still serve internally for chronology | Keeping it as a feature | No |
| **Last-RS competition movement** | **Not built — neither signed nor as a flag** | Prevalence is fatal before chronology is: only **9–10 of 2,101 players (0.43–0.48%)** played both tiers in the last RS — 2–4 per positional file. Direction is additionally resolvable for only **0–33%** of those (TM club names match Wyscout labels for 36.4% of moves project-wide). The concept is **already carried** by `tier1_minutes_share_horizon` ∈ (0, 1) | Signed `last_rs_tier_movement`; `played_both_tiers_in_last_rs` | No — **do not manufacture precision** |
| **Professional trend form** | **Form A**: `last − mean(earlier)`, one column per core metric, one formula for every horizon | At RS1–2 all five candidate forms are provably identical (\|r\| 1.000), so one formula serves every horizon with no branching. A uses every observation and has the lowest level contamination (0.05–0.12 vs B's 0.24). C's apparent stability edge is an artefact of ignoring the middle seasons. The project's 60-column version measured −0.0007 to +0.0004 incremental | last − previous peak; last − first; late mean − early mean; linear slope; 10 representations × 6 metrics | No — per §22 of the brief, not reopened |
| **Which professional trends** | **Re-selected on conceptual coverage** (Table C). **Revision 3: DEF gains a fifth, `trend_defensive_duels_won_pct`** — the block had no ground-defending trend. GK, MID and FWD keep exactly four; the GK short-build-up, MID long-distribution and FWD pressing trends were proposed and **not approved**. GK gains clean-sheet outcome; DEF gains creation; MID gains scoring **and** defending; FWD gains creation | Each earlier set over-represented a dimension and omitted another. Final sets have mean mutual \|r\| of **0.08–0.17** per position. Every substitution replaced a pair that was *more* redundant (GK `Prevented goals`~`Save rate` 0.65; FWD `Offensive duels`~`Dribbles` 0.73). No target label consulted | Keeping the earlier inherited sets; trending every column | **No — FROZEN.** The FWD `xG`~`Touches in box` pair at 0.55 is finally retained as two distinct concepts: scoring-opportunity generation vs box involvement (§18.5) |
| **Role trend** | **Keep** `minutes_share_trend_horizon` as the fifth development column | \|r\| with its own level 0.01–0.03; drop-one instability 0.43–0.47, comparable to the professional trends. The only role-development representative and the most interpretable development variable in the schema | Dropping it; several role-trend variants | No |
| **MV level** | One column: `mv_log_last_horizon`, from the latest MV observation inside the horizon | Self-contained, pool-free, hence RAW-safe. Raw skew 3.45 → log −0.25. 98.4% coverage in every horizon season | MV mean (0.915); MV max (0.985); world rank (0.949); **positional percentile and season-normalised rank — temporal normalisation, excluded from RAW by the §6 pre-split rule** | No |
| **MV development** | **Two self-relative concepts**: `mv_recent_change_horizon` = `log(MV_last) − log(MV_previous_RS)` at every multi-season horizon, plus `mv_vs_prior_peak_horizon` = `log(MV_last) − max(log MV earlier)` at **RS1–3 and RS1–5 only** | Two different questions — *what just happened* vs *where does he stand against his own best*. They are **element-wise identical at RS1–2** (one prior observation), so one column there; r 0.971 at RS1–3 and **0.770** at RS1–5. By RS1–5, **81.0%** of players are at or below their own prior peak, which is exactly the spread the peak comparison exists to capture. Both pool-free, hence RAW-safe | The single mean-based growth column `log(MV_last) − mean(log MV earlier)` — **dropped**: it is a blend of the two (r 0.86–0.88 with peak, 0.70–0.86 with recent) and the most level-contaminated of the three (0.506 vs 0.284 at RS1–5); log-MV slope (r 0.983 with `last − first` — the same feature); raw ratio (wrong scale); Δ positional rank; **Δ positional percentile — temporal normalisation** | No — one caveat recorded: r 0.971 at RS1–3 (§20.5) |
| **Tier development** | One ordinal `tier_direction_horizon` ∈ {−1, 0, +1}; none at RS1 | Covers progression (up to 12.8%), decline (up to 4.1%) and stability (83%+) in the direction the universe design exists to observe | Separate up/down binaries; continuous tier-share delta; n tier changes; end-vs-start tier | No |
| **RAW vs adjusted boundary** | RAW pool contains **no** season-relative or pool-relative feature. Experiment 2 adjusts professional metrics within league × coarse position × season, and MV within season × coarse position; tier is not an axis | Era drift is large and partly definitional: `PAdj Interceptions` −23%, `Progressive passes per 90` −20% across 2015–2025, while `xG per 90` is flat. Adjusting within the contemporaneous pool absorbs both kinds of drift without separating them | Tier as a normalisation axis; leaving MV percentiles in RAW; adjusting before the split | **Downstream only** — the anchor season and the two formulas belong to Experiment 2 (§27). The boundary itself is frozen |
| **Leakage exclusions** | `Contract expires`, `sofa_id` and presence flags, career-wide aggregates, post-horizon MV, awards, production-model outputs, club identity, cluster snapshots, `pos_label_mismatch` as a feature | Four confirmed leaks with measured magnitudes: contract +0.0808, sofa presence +0.035, career-wide age-first +0.078, post-cutoff MV R² 0.8159→0.8811 | Including any of them | No |
| **GK sample size** | Documented as the binding limitation: 135 rows, 10 Superstars | Smallest class cell in the study | Merging GK into an outfield file; dropping GK | **Downstream only** — the CV scheme and model family are a modelling-stage decision (§27) |

---

## Frozen vs open

### FROZEN — the shared pre-model input design

All sixteen items below are **frozen and implementation-ready**. None depends on the class
definitions; the population side is independently frozen at `Q1`.

1. **Universe and Research-Season clock** — 8 competitions, Tier 1 / Tier 2 from
   `tiers/league_tiers.csv`, 450-minute qualifying season, ≥6 Research Seasons, horizons
   RS1 / RS1–2 / RS1–3 / RS1–5. Research seasons are consecutive in **research** time; adjacent
   Research Seasons need **not** be adjacent calendar seasons (§3).
2. **Position assignment** — `position_h` = coarse position with the largest total minutes inside
   the horizon only, computed at **row level**; `AMF`/`RAMF`/`LAMF` → MID; the tie-break ladder;
   `pos_dominant_share` and `pos_label_mismatch` as **audit-only** columns. Career-wide position
   never assigns a file (§9).
3. **Player × Research-Season consolidation** — the reused Part-A/A6 rules, plus the
   long-pass-length weighting correction and the three other corrections in §10.3.
4. **Movement context preserved through consolidation** — the seven substrate fields of §10.5, and
   the precisely-stated structural limitation of §10.6: two universe competitions in one Research
   Season are detectable, a cross-tier split is detectable and quantified, an intra-league club
   transfer is **not** reliably reconstructable. Transaction mechanics are never features.
5. **Horizon aggregation** — one rule per feature type, §11, including the decision that
   accumulators are weights and not features, and that MV development is computed only after the
   valid season-level MV observations are assembled.
6. **Common candidate pool** — **9 columns at RS1, 10 at multi-season** (Table A), after
   revision 2. No raw minutes or matches as duplicate exposure measures. `foot_is_left` is
   **removed** and not retained as an audit column.
7. **Four position-specific professional pools** — **GK 12, DEF 21, MID 23, FWD 21** (Table B), after the revision-3 expansion of 13 level features decided on football-concept grounds only (no ANOVA, no target, no correlation threshold).
8. **The two volume composites excluded** — `Duels per 90` and
   `Successful attacking actions per 90` are not in the first-pass pools and are not counted in
   any total; documented fallback candidates only (§16).
9. **Tier / context block** — `tier1_minutes_share_horizon` at every horizon and
   `tier_direction_horizon` as the sole tier development column. **`league_changed_in_horizon_h`
   was removed in revision 2** (§17.5): the block describes the competitive *level* experienced,
   and a within-Tier competition change is not a change of Tier. No Tier-2 share, no
   winter-transfer flag, no tier-change count, no up/down binaries, no last-RS movement flag,
   and no tier weighting of performance anywhere. League identity is retained at row level in the
   PRE-AGG substrate for the temporal adjustment, which is a separate concern.
10. **Development form** — `last − mean(earlier observed Research Seasons)` for the professional
    and role domains; no equal-calendar-spacing assumption; nothing described as a slope or a
    per-year rate (§18.1). None at RS1.
11. **Development metric selection** — **four professional trends per position, five for DEF** (revision 3 added `trend_defensive_duels_won_pct`), plus the role
    trend (Table C), including the final retention of the FWD `trend_xg` + `trend_touches_in_box`
    pair at \|r\| 0.55 as two distinct concepts.
12. **Market-value representation** — one RAW level `mv_log_last_horizon`; two RAW development
    concepts `mv_recent_change_horizon` and `mv_vs_prior_peak_horizon`, collapsing to one column
    at RS1–2. No percentile, rank or any season-relative representation anywhere in the RAW pool
    (§20).
13. **Prior-transaction history — exactly two columns** (§12.4): `prior_paid_transfers_horizon`
    (how often) and `prior_max_paid_transfer_fee_log_horizon` (how much, at its peak, as
    `log1p`). Both read the same last-horizon row; the source cutoff was verified, not assumed.
    No last fee, mean fee or sum of fees.
14. **Explicit `_horizon` naming** for every horizon-level column, and
    `age_at_first_observed_rs` for the RS1-anchored age — a naming convention, not a formula
    change.
15. **Audit block carries one `rsN_calendar_year` per observed Research Season**, read off the
    actual Research-Season rows so non-adjacent calendar steps survive (§25.1).
16. **Rookie vs multi-season structure** — §22, including the single documented architectural
    difference between RS1–2 and RS1–3 / RS1–5.
17. **Leakage rules and the exclusion list** — §23, with the twelve-check final audit of §23.5 all
    passing. European / national-team exposure is **rejected and removed from the active design**.
18. **The H3 pre-split rule** — the RAW pool performs no temporal normalisation — and the agreed
    adjustment **axes** (professional: league × coarse position × calendar season; MV: calendar
    season × coarse position; tier is not an axis).
19. **The expected schema** — all 16 files, §25, with every arithmetic check verified.

### STILL REQUIRES DECISION — downstream only

**No input-side question remains.** Four items are open, all genuinely downstream, none blocking
the build:

1. **Experiment 2 anchor / reference season.**
2. **Experiment 2 professional-stat temporal-adjustment formula** — axes agreed
   (league × coarse position × calendar season), method open.
3. **Experiment 2 market-value adjustment formula** — axes agreed
   (calendar season × coarse position), method open.
4. **GK modelling and cross-validation strategy** given n = 135 and a 10-player Superstar class —
   CV scheme, model family, and how confidently GK results can be reported.

Plus one **build-time verification**, not a decision: that every Experiment 2 pool statistic is
computed from the contemporaneous season's pool only (§23.6).

Plus one **recorded caveat**, decided and not blocking: the two MV development columns correlate
at r = 0.971 at RS1–3 (§20.5). Both are exported there for architectural consistency across the
multi-season horizons.

---

**Nothing in the project was modified to produce this specification outside
`research/academic_research/`. No model was trained, no feature selection was run, no dataset was
generated, and no population, class criterion or target label was altered. The only change made
to `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` across all four revisions was its status header,
corrected in v4 to state that `Q1` is the frozen authoritative definition — its methodology is
untouched.**

**The population / target definition is frozen at `Q1`. The shared pre-model input design is
frozen, internally consistent and implementation-ready. The 16 files are not built, and will not
be built until an explicit build instruction is given.**
