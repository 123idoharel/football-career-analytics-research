# NORMALIZED Experiment — Article Master

**Football career-trajectory classification · NORMALIZED (context-adjusted) representation · stages E00–E18 (+ declared H2B extension)**

| | |
|---|---|
| Representation | `NORMALIZED` (season- and position-relative robust-z representation of the professional football statistics) |
| Researcher | Sagi Horowitz |
| Scope of this document | From the 16 canonical NORMALIZED POOL files through the E18 freeze, plus the declared H2B extension, which was executed after the freeze and outside the frozen set |
| Status of the experiment | **COMPLETE AND FROZEN.** E00–E18 all PASS; H2B PASS. E19/H3 was **not executed inside this arm** — by design, since H3 is a paired comparison — and has **subsequently been executed jointly**: verdict `mixed / partial evidence`, seal root `1a88227d…2d19d41`, master `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md` |
| Current E18 root | `root_sha256 = 5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` · `n_artefacts = 168` · `results_long_rows = 19612` · `taxonomy_version = 2` · `schema_version = 1.0` · frozen 2026-10-20T08:50:28Z |
| Governing methodology | `COMPLETE_RESEARCH_PLAN.md` (sha256 `32b20e5e…4732b5`) and `EXECUTION_FROM_POOLS.md` (sha256 `41eaacdd…ab25d3`), the version in force for E10–E18 and H2B; frozen spec `e10_e18_frozen_spec.json` (sha256 `0b99a8d7…7e610`) |
| Methodological authority | Milošević et al., *From rookie to contract extension: Modeling NBA player career trajectories with machine learning*, Journal of Sports Analytics, DOI 10.1177/22150218261484000; public code `github.com/DejanMilosevic/nba-player-career-ml`, used only where the paper is silent |
| This document was produced | 2026-10-20, as a documentation-only synthesis. No model, threshold, taxonomy, result or frozen artefact was changed, and nothing was re-run. The E18 manifest was independently re-verified: 168/168 digests match and the recomputed root equals the frozen root |

**How to read the numbers.** Every number comes from a frozen or machine-readable NORMALIZED artefact. A `Source:` line under each major table names the file. Paths are relative to the project root `פרויקט גמר - מחקר/`, abbreviated as follows:

```
P07  = SAGI_NORMALIZED_E00_E07/
P09  = SAGI_NORMALIZED_E08_E09/
P18  = SAGI_NORMALIZED_E10_E18/
FRZ  = SAGI_NORMALIZED_E10_E18/e18_freeze/results/        (the frozen set)
H2B  = SAGI_NORMALIZED_E10_E18/h2b_market_valuation/       (declared extension, outside FRZ)
NORM = normalization_engine/, pre_agg_season_normalized/, pool_season_normalized/,
       and the four <POS> normalization research folders   (upstream normalization)
```

Some values are labelled **"derived"**. Each is a plain arithmetic summary of frozen values: a mean over cells, a sum of confusion matrices, a mean fold rank, or Kendall's W computed from the frozen Friedman χ². These were computed for this document only. They are descriptive, they were not used in any decision, and they are never presented as a frozen result. Everything not labelled "derived" appears verbatim in an artefact.

**Abbreviations.** TRAD = `TRADITIONAL_OUTPUT` (basic) · ADV = `ADVANCED_PERFORMANCE` · DEV = `DEVELOPMENT_TREND` · CTX = `CONTEXT_EXPOSURE` · MKT = `MARKET_VALUATION` · PHYS = `PHYSICAL_DEMOGRAPHIC` · Comp. D = H2 Component D (the 16 development features) · RZ = robust z · R/E/S = Regular/Elite/Superstar · LOGREG/RF/XGB/MLP = Logistic Regression / Random Forest / XGBoost / Multilayer Perceptron · AP = average precision · strat. = position-stratified.

---

## 1. Study objective and role of the NORMALIZED experiment

**Research question.** Can a footballer's **long-term career outcome class** (Regular / Elite / Superstar, measured in Research Seasons 6–10) be predicted from **early-career information only** (the first 1, 2, 3 or 5 qualifying seasons)? This is a direct methodological adaptation of the NBA career-trajectory study (rookie / first three / first five seasons → Rotation Player / High-Impact Starter / Elite Player).

**The paired design.** The full study runs twice, independently, on two representations of the same players:

```
Researcher A   RAW         unadjusted football statistics
Researcher B   NORMALIZED  context-adjusted football statistics   <-- this document
```

Both runs use one identical procedure: the same population, labels, player-level split, outer folds, inner splits, SMOTE plan, grids, tie-breaks, metrics, SHAP procedure, family map and interpretation rules. The only intended difference is the numeric content of the professional-statistic feature columns. This parallels the NBA study's era-adjusted versus unadjusted representations (category A). Comparing the two frozen result sets is **H3**, executed at **E19**. E19 has since been executed, validated and sealed as the joint H3 stage — verdict `mixed / partial evidence`, seal root `1a88227d…2d19d41`. **This document still makes no RAW-versus-NORMALIZED claim of its own**, and none may be read into it: every H3 statement belongs to the joint master `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md`.

**What the NORMALIZED experiment contributes on its own:** a complete NBA-parallel analysis on context-adjusted features. That covers nested-CV model selection, sealed-TEST performance for 64 position × horizon × algorithm cells, H1 (horizon effect), H2 (advanced and developmental information versus basic statistics, through SHAP), the H2B market-valuation extension, the misclassification case study and the Friedman/Holm algorithm comparison.

**Hypotheses as frozen (PLAN §15; E11–E18 instructions §6):**

- **H1:** predictive performance improves as more early-career information becomes available (RS1 → RS1–2 → RS1–3 → RS1–5). Directional; read from both co-primary metrics.
- **H2 (amended two-component form, current):** *"Advanced professional indicators, and information describing the player's development across the observed window, provide substantial explanatory value relative to traditional/basic professional statistics."* Evaluated through SHAP only. It has two components: **A** (`ADVANCED_PERFORMANCE` versus `TRADITIONAL_OUTPUT`) and **D** (the 16 development features).
- **H2B (declared extension, PLAN §23):** *"Market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory."*
- **H3 (not executed inside this arm; executed jointly at E19):** the context-adjusted representation *improves* predictive performance relative to the unadjusted representation. H3 is a paired RAW-versus-NORMALIZED comparison and therefore cannot be evaluated from one arm's results. Both arms reached E18 independently, after which E19 was executed once as a read-only comparison of the two frozen result sets. **Verdict: `mixed / partial evidence`** (PLAN §19.4). Authoritative source `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md`, sealed root `1a88227d…2d19d41`.

> **Wording note (resolved).** The amendment log of PLAN §26 (2026-10-11) quotes H2 with the ending *"…alongside traditional football statistics."* The operative statements, PLAN §15 and the governing E11–E18 execution instructions §6, both read *"…relative to traditional/basic professional statistics."* That operative wording is what E15 executed, and it appears in `FRZ/findings/H2_FINDINGS.md`. **Use the operative wording in the manuscript.** The §26 phrasing is a variant inside the amendment record and does not change the comparison structure.

**Governing decision hierarchy (PLAN §2).** (1) Where the paper specifies → follow the paper. (2) Where the paper is silent and the code resolves → follow the code. (3) Where they conflict → follow the paper and disclose. (4) Where neither specifies → make the smallest pre-registered adaptation (category **C**). Every choice carries a provenance label: **A** = paper, **B** = public implementation, **C** = football/project adaptation. **No category-C choice may be attributed to the NBA authors.**

**The five disclosed paper-versus-code discrepancies, each resolved in the paper's favour (PLAN §2):**

| # | Paper | Public code | This study |
|---|---|---|---|
| 1 | ANOVA F-test, F > 0.4 | `|Pearson r(feature, class code)| > 0.4`; `f_classif` imported but never called | ANOVA F, `f_classif`, F > 0.4 |
| 2 | imbalance handling is a tuned hyperparameter | SMOTE applied once to all of X_train outside CV | two tuned arms inside every fold, all four algorithms |
| 3 | stratified 10-fold CV with an inner validation split | one global `GridSearchCV(cv=10)`, no outer loop | the nested structure |
| 4 | per-class ROC AUC / PR performance | separate binary models with their own re-splits | per-class values from the single multiclass model |
| 5 | Friedman/Nemenyi compares algorithms, yet the conclusion cites significance for the representation question | no test code | Friedman/Nemenyi for algorithms only; H3 descriptive |

---

## 2. Population and prediction target

The population and target are **frozen upstream and identical in both representations**. Their identity is guaranteed by the three cross-representation invariants (`wyscout_id`, `pos_horizon`, `final_class`). That identity was verified before any model was fitted: the E03 invariant fingerprints matched 17/17 and the E05 assignment hashes matched 5/5 against the RAW checkpoint, confirmed 2026-10-11 and independently re-derived on a third machine. The complete definition is restated here, so the reader needs no RAW documentation.

### 2.1 Competition universe and Research-Season clock (all category C)

```
COMPETITION UNIVERSE     8 competitions, 2 tiers, study period 2015/16 - 2025/26
  Tier 1 (Top Five)      Premier League, La Liga, Serie A, Bundesliga, Ligue 1
  Tier 2                 Eredivisie, Primeira Liga, Championship
  input universe         all eight          outcome universe   Top Five only

QUALIFYING RESEARCH SEASON (RS)
  >= 450 league minutes in a senior first-team competition inside the universe
  (reserve, B, academy and youth football excluded)

ELIGIBILITY              >= 6 qualifying Research Seasons inside the universe

RESEARCH-SEASON CLOCK    RS1 = first qualifying season in the universe. The index is the
                         DENSE RANK of the qualifying calendar year: consecutive in index,
                         not necessarily in calendar time. Calendar gaps are real and are
                         NEVER filled or imputed. Left truncation at 2015/16 is documented,
                         not corrected (hence the feature name age_at_first_observed_rs).
```

Football seasons are not NBA seasons, and the two clocks are not one-to-one. The minutes threshold, the six-season rule, the dense-rank clock, the gap policy, the tiering and the Top-Five outcome universe are all **football decisions made by this project (category C)**, not NBA criteria. What carries over from the NBA design is its **shape**: early-career input horizons, a disjoint later-career outcome window, three ordered outcome classes, and a population restricted to players observable long enough for that outcome to exist.

### 2.2 The distinct time windows and the forecast origin — do not conflate them

| Concept | Definition | Seasons |
|---|---|---|
| **Predictor observation window (horizon)** | the Research Seasons whose data build X: RS1 through RS *H*, *H* ∈ {1, 2, 3, 5} | RS1 / RS1–2 / RS1–3 / RS1–5 |
| **Forecast origin** | the **end of the corresponding observation window** — the observation endpoint from which the forecast is made | end of RS1 / RS2 / RS3 / RS5 |
| **Prediction horizon** | the name of the dataset, equal to its observation window. The four horizons share one population and one target | 4 horizons |
| **Outcome window — nominal** | where `final_class` is **defined**; common to every player and every horizon | **RS6–RS10** |
| **Outcome window — realized** | RS6 → the player's **last observable qualifying Research Season, capped at RS10**. Realized follow-up is **t = 1 … 5** outcome seasons (§2.5). All class evidence is read strictly inside the realized window; short windows are retained, and the right-censoring is documented, not removed | RS6 → last observable, ≤ RS10 |

```
  Research Seasons 1 .. H              H in {1, 2, 3, 5}         NOMINAL  : RS 6 .. 10
  (H = 1, 1-2, 1-3, 1-5)               forecast origin =         REALIZED : RS 6 .. last
  predictor observation window         end of RS H, so it                   observable,
                                       MOVES LATER with H                   capped at 10
                                                                            (t = 1 .. 5)
```

The four forecast origins are the **end of RS1, RS2, RS3 and RS5** respectively.

> **The target definition and nominal outcome window remain fixed across horizons, but the observation endpoint / forecast origin moves later and closer to RS6 as more early-career history becomes available.**

> **RS1 and RS1–5 are not forecasts made at the same career time.** A model built on RS1 uses only what is available after Research Season 1; a model built on RS1–5 uses what is available after Research Season 5. The horizon varies **how much early-career history is available, observed up to a later point**, and it should **not** be described as a fixed-forecast-date axis. What is held constant is the population, the target definition and the nominal outcome window — not the forecast origin.

Inputs end at RS5 at the latest and the nominal outcome window begins at RS6, so the windows are **disjoint by construction**. That separation is structural; no filter enforces it.

**The nominal definition is identical for every player; the realized follow-up length is not.** The realized outcome-window length distribution, and its status as the steepest confounder in the shared design, are in §2.5 — a property of the shared upstream population and target, not of this representation.

### 2.3 Class definitions (frozen criteria, evaluated strictly inside RS6–RS10)

Class priority is strict: **Superstar → Elite (among non-Superstars) → Regular.**

```
Superstar  >= 1 Primary criterion  OR  >= 2 counted Secondary criteria
Elite      NOT Superstar AND ( DIRECT ACHIEVEMENT OR ESTABLISHED_HIGH_LEVEL_PLAYER
                               OR REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT )
Regular    eligible AND NOT Superstar AND NOT Elite
```

**Superstar — Primary (any one suffices):** Ballon d'Or winner (GK: Yashin Trophy winner); FIFPRO World 11; Top-Five league Team of the Season in ≥ 2 target seasons; UCL Team of the Season in ≥ 2 target seasons; Top-Five league or UCL Player of the Season; (MID/FWD) UCL top scorer in ≥ 2 target seasons; (MID/FWD) European Golden Shoe.

**Superstar — Secondary (any two counted):** ≥ 1 Top-Five/UCL Team of the Season; Ballon d'Or Top 5 (GK: Yashin Top 3); **`MV_STANDING` = market value Top 10 worldwide, or Top 3 worldwide within position**; (MID/FWD) G+A ≥ 30 in one Top-Five target season, or ≥ 25 in ≥ 2; (MID/FWD) Top-Five scoring leader in ≥ 2 seasons; (MID/FWD) Top-Five assist leader in ≥ 2 seasons; (GK/DEF) club top-2 for clean sheets in its Top-Five league with the player on ≥ 80% of league minutes, in ≥ 2 target seasons. Exactly three nested-evidence suppressions apply: two-times TOTS suppresses `TOTS_ANY`; a Ballon d'Or win suppresses Ballon d'Or Top 5; a Yashin win suppresses Yashin Top 3.

**Elite route 1 — DIRECT ACHIEVEMENT (any one of seven):** ≥ 1 Top-Five/UCL TOTS; Ballon d'Or list (GK: Yashin list); (MID/FWD) G+A ≥ 15 in ≥ 2 Top-Five target seasons, or a mean of ≥ 15; (MID/FWD) top-5 scorer in a Top-Five league or top-5 UCL scorer; (MID/FWD) top-5 assists in a Top-Five league or top-2 UCL assists; **`MV_ELITE` = best target-season positional world market-value rank ≤ 28, or mean target-season positional market-value percentile ≤ 0.60%**; (GK/DEF) club top-2 for clean sheets with ≥ 80% of minutes in ≥ 2 target seasons.

**Elite route 2 — ESTABLISHED_HIGH_LEVEL_PLAYER.** A successful club means an actual final league finish in the top 30% (finish/size ≤ 0.30). *Branch A:* ≥ 2 Top-Five target seasons AND a mean Top-Five minutes share ≥ 40% AND a **best positional world market-value rank ≤ 70**. *Branch B:* ≥ 2 Top-Five target seasons at a top-30% club with ≥ 50% of available minutes, AND either a **best positional market-value rank ≤ 100** or ≥ 70% of minutes in at least two of those seasons.

**Elite route 3 — REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT (all of):** ≥ 2 Top-Five target seasons; the position's performance concept satisfied in ≥ 2 of them; a mean Top-Five minutes share ≥ 60%; plus one support condition (a season with G+A ≥ 12; ≥ 2 top-30%-club seasons with ≥ 50% of minutes; or a mean minutes share ≥ 80%). Each concept is a conjunction of Combined Data columns percentile-normalised within league × season × position at the 75th percentile:
- **GK:** Prevented goals per 90 AND clean_sheet_rate.
- **DEF:** team clean sheets per match AND one of (Defensive duels won % / PAdj Interceptions / Aerial duels won % / Shots blocked); OR Assists AND (Key passes or xA); OR Aerial duels won % AND Aerial duels per 90.
- **MID:** Assists AND (Key passes or xA); OR Progressive passes AND Accurate passes %; OR Defensive duels won % AND PAdj Interceptions.
- **FWD:** Goals AND (Shots or xG); OR Assists AND (Key passes or xA).

**Relationship between market value and the class definition.** Market value enters the *target* through `MV_STANDING` (Superstar secondary), `MV_ELITE` (Elite route 1) and the positional market-value rank conditions of Elite route 2 (both branches). Every one of these is measured **inside RS6–10**. The predictor family `MARKET_VALUATION` uses only market values and transfer states **inside the observation window (≤ RS5)**. So there is **no temporal leakage**, but there is **partial construct overlap** between the predictor family and the outcome definition (see §19.5 and §25).

**Why this is a career-trajectory target, not a measure of current ability.** The label summarises *sustained* later-career standing across RS6–10: repeated selections, repeated seasons in Top-Five leagues, a regular role at successful clubs, awards, and market standing. It is measured in a window that begins after the input window ends. A player's early-season numbers describe what they did at RS1–RS5; the label describes where their career went over the following up to five qualifying seasons. The model therefore predicts **trajectory**, not concurrent quality.

### 2.4 Final counts (identical at every horizon)

```
N = 2,101 eligible players
  Regular     1,653   78.68 %
  Elite         374   17.80 %
  Superstar      74    3.52 %
  imbalance ratio  Superstar : Elite : Regular = 1 : 5.1 : 22.3
negative wyscout_id values: 64 (valid identifiers; sorted as signed integers)
```

Every player appears at all four horizons with the same `final_class`. The four horizon populations are therefore identical in membership and class composition. A player's **position cohort** (`pos_horizon`) is assigned **per horizon** by dominant minutes. The coarse mapping is: GK; CB/LCB/RCB/LCB3/RCB3/LB/RB/LB5/RB5/LWB/RWB → DEF; DMF/LDMF/RDMF/CMF/LCMF/RCMF/LCMF3/RCMF3/RMF/LMF/AMF/LAMF/RAMF → MID; LW/RW/LWF/RWF/CF/SS → FWD. Ties are broken by total minutes, then last-RS minutes, then GK > DEF > MID > FWD; zero ties occurred.

**Cohort sizes (each horizon partitions N = 2,101 exactly):**

| Position | RS1 | RS1_2 | RS1_3 | RS1_5 |
|---|---|---|---|---|
| GK | 135 | 135 | 135 | 135 |
| DEF | 795 | 804 | 801 | 812 |
| MID | 681 | 664 | 658 | 655 |
| FWD | 490 | 498 | 507 | 499 |

Players whose cohort differs from their RS1 cohort: **RS1_2 158 · RS1_3 175 · RS1_5 224** (288 distinct players switch at least once).

Source: `P07/e01_pool_audit/POOL_AUDIT.md`, `P07/e01_pool_audit/class_distribution.csv`, `P07/e04_split/cohort_change_by_dataset.csv`; target criteria: `pre_agg/PRE_AGG_TO_POOL_HANDOFF.md` Part I (I.1–I.8).

### 2.5 Realized outcome-window length (`t`) — a shared population property and the steepest confounder

> **Provenance, stated explicitly so this is not read as a new NORMALIZED analysis.** The values below are a property of the **shared upstream population and target**. They were **not computed, recomputed or re-derived for this document, by this representation, or by any new scientific computation**. The NORMALIZED and RAW population and labels are **hash-identical** — E03 invariant fingerprints 17/17, E05 assignment hashes 5/5, 22/22 synchronisation hashes (§2, §27) — so this distribution is by construction the same in both arms. It is restated here because §2 promises a target definition complete enough that the reader needs no RAW documentation.
>
> *Source (shared artefact, not regenerated):* `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` §1–§9; `data/verify_q1_player_level.csv`; the same table is carried in `research/academic_research/RAW_EXPERIMENT_ARTICLE_MASTER.md` §2.5.

Because the corpus ends in 2025/26, the **nominal** outcome window RS6–RS10 is not fully observable for every eligible player. The **realized** outcome window runs from RS6 to the player's last observable qualifying Research Season, capped at RS10, so **realized follow-up ranges from one to five outcome seasons**.

**By realized outcome-window length `t`:**

| realized outcome seasons `t` | Players | Superstar | Superstar % | Elite | Elite % | Regular | Regular % |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 585 | 2 | 0.34 | 31 | 5.30 | 552 | 94.36 |
| 2 | 485 | 3 | 0.62 | 55 | 11.34 | 427 | 88.04 |
| 3 | 360 | 14 | 3.89 | 63 | 17.50 | 283 | 78.61 |
| 4 | 293 | 10 | 3.41 | 80 | 27.30 | 203 | 69.28 |
| 5 | 378 | 45 | **11.90** | 145 | **38.36** | 188 | 49.74 |

- Realized follow-up ranges from **1 to 5** outcome seasons: **585 / 485 / 360 / 293 / 378** players.
- The **Superstar** rate spans **0.34 % → 11.90 %**; the `t5 : t1` Superstar-rate ratio is **35.0**.
- The **Elite** rate spans **5.30 % → 38.36 %**; the `t5 : t1` Elite-rate ratio is **7.24**.
- Class standing is therefore **strongly associated with observed outcome-window length**: the longer the window actually observed, the more opportunity there is for the repetition-based criteria of §2.3 (two TOTS selections, two scoring-leader seasons, two seasons at a top-30 % club, multi-season means) to be satisfied.

**Status of this fact.** It is an **important right-censoring / confounding limitation of the shared design**, carried as a limitation in §25. It is **not** a representation-specific result and **not** a causal statement. Short realized windows are **retained and documented** rather than discarded (§2.2, §8). Because `t` is a property of the target window and not of the NORMALIZED transformation, it acts **identically in both representations** and therefore **cannot explain any RAW-versus-NORMALIZED difference**. It **must be carried into manuscript interpretation** wherever class prevalence, minority-class performance or Superstar recall is discussed.

---

## 3. Experimental design — the exact matrix

| Factor | Levels | Count |
|---|---|---|
| Representation | NORMALIZED | 1 |
| Position (modeling space) | GK, DEF, MID, FWD | 4 |
| Horizon (predictor observation window; forecast origin = its end) | RS1, RS1_2, RS1_3, RS1_5 | 4 |
| Algorithm | LOGREG, RF, XGB, MLP | 4 |
| **Datasets** | position × horizon | **16** |
| **Cells** | dataset × algorithm | **64** |
| SHAP cells | dataset × {RF, XGB, MLP} | **48** |

**What each horizon means in football terms.** RS1 is the first qualifying (≥ 450-minute) season in the universe: a single season, so no trends exist. RS1_2 covers the first two qualifying seasons. RS1_3 covers the first three (the NBA analogue of "first three seasons"). RS1_5 covers the first five (the NBA "first five seasons"). RS1_2 has no NBA analogue (category C) but is treated **identically** to the other three in every respect. Because the RS index is a dense rank, "RS1–3" means the first three *qualifying* seasons, which may span more than three calendar years.

**What the horizon axis varies, stated precisely.** Each horizon is a predictor observation window RS1 … RS *H* with *H* ∈ {1, 2, 3, 5}, and its **forecast origin is the end of that window**: end of RS1 for RS1, end of RS2 for RS1_2, end of RS3 for RS1_3, end of RS5 for RS1_5. The forecast origin therefore **moves later as *H* increases**, coming closer to the opening of the outcome window at RS6, while the population, the target definition and the **nominal** outcome window RS6–RS10 stay fixed (§2.2). The axis is one of **how much early-career history is available, observed up to a later point** — not a fixed forecast date; **RS1 and RS1_5 are not forecasts made at the same career time**.

**Why 16 datasets.** The NBA study used one feature space and three temporal datasets. This study fits **four position-specific feature spaces** (category C) at **four horizons**: 4 × 4 = 16.

**Dataset sizes, splits and fold plans:**

| Dataset | N | Regular | Elite | Superstar | Candidates | Selected (E07) | TRAIN (R/E/S) | TEST (R/E/S) | Outer K | SMOTE k |
|---|---|---|---|---|---|---|---|---|---|---|
| GK_RS1 | 135 | 88 | 37 | 10 | 21 | 18 | 108 (70/30/8) | 27 (18/7/2) | 8 | 4 |
| GK_RS1_2 | 135 | 88 | 37 | 10 | 29 | 25 | 108 (70/30/8) | 27 (18/7/2) | 8 | 4 |
| GK_RS1_3 | 135 | 88 | 37 | 10 | 30 | 25 | 108 (70/30/8) | 27 (18/7/2) | 8 | 4 |
| GK_RS1_5 | 135 | 88 | 37 | 10 | 30 | 26 | 108 (70/30/8) | 27 (18/7/2) | 8 | 4 |
| DEF_RS1 | 795 | 656 | 116 | 23 | 30 | 26 | 635 (524/93/18) | 160 (132/23/5) | 10 | 5 |
| DEF_RS1_2 | 804 | 672 | 111 | 21 | 39 | 32 | 642 (537/88/17) | 162 (135/23/4) | 10 | 5 |
| DEF_RS1_3 | 801 | 670 | 109 | 22 | 40 | 36 | 640 (534/88/18) | 161 (136/21/4) | 10 | 5 |
| DEF_RS1_5 | 812 | 680 | 110 | 22 | 40 | 38 | 649 (542/89/18) | 163 (138/21/4) | 10 | 5 |
| MID_RS1 | 681 | 540 | 116 | 25 | 32 | 23 | 545 (432/93/20) | 136 (108/23/5) | 10 | 5 |
| MID_RS1_2 | 664 | 526 | 113 | 25 | 40 | 35 | 532 (424/88/20) | 132 (102/25/5) | 10 | 5 |
| MID_RS1_3 | 658 | 519 | 115 | 24 | 41 | 38 | 528 (420/88/20) | 130 (99/27/4) | 10 | 5 |
| MID_RS1_5 | 655 | 515 | 117 | 23 | 41 | 39 | 525 (416/90/19) | 130 (99/27/4) | 10 | 5 |
| FWD_RS1 | 490 | 369 | 105 | 16 | 30 | 29 | 392 (295/84/13) | 98 (74/21/3) | 10 | 5 |
| FWD_RS1_2 | 498 | 367 | 113 | 18 | 38 | 33 | 398 (290/94/14) | 100 (77/19/4) | 10 | 5 |
| FWD_RS1_3 | 507 | 376 | 113 | 18 | 39 | 35 | 404 (297/94/13) | 103 (79/19/5) | 10 | 5 |
| FWD_RS1_5 | 499 | 370 | 110 | 19 | 39 | 36 | 398 (293/91/14) | 101 (77/19/5) | 10 | 5 |

Source: `P07/e01_pool_audit/TABLE_A_partial.csv`, `P07/e04_split/realized_split_composition.csv`, `P07/e05_folds/cv_plan.csv`, `P07/e05_folds/smote_neighborhood.csv`, `P07/e07_feature_sets/final_feature_sets.json`.

Realized split: **TRAIN 1,680 / TEST 421** players (test fraction 0.200381). TEST class totals are Regular 332, Elite 74, Superstar 15. TEST Superstars per dataset: GK_RS1 2, GK_RS1_2 2, GK_RS1_3 2, GK_RS1_5 2, DEF_RS1 5, DEF_RS1_2 4, DEF_RS1_3 4, DEF_RS1_5 4, MID_RS1 5, MID_RS1_2 5, MID_RS1_3 4, MID_RS1_5 4, FWD_RS1 3, FWD_RS1_2 4, FWD_RS1_3 5, FWD_RS1_5 5.

---

## 4. The NORMALIZED input representation

**What NORMALIZED means here, in one sentence.** Every *professional football statistic* in the POOL is built from **season-relative, position-relative robust z-scores**: each player-league-season value is expressed relative to all same-position players with ≥ 450 minutes in the same calendar season across the eight competitions. This happens at the **season-row level, before the frozen aggregation into horizon features**. Non-professional variables (exposure/context, market value, transfer history, age, height, injuries, tier) are **left unnormalized**.

The NORMALIZED POOLs were therefore produced by:

```
Combined Data (Wyscout, build 2026-09-01)                      reference population
        │
pre_agg/RS1*_<POS>_PRE.csv  (16 PRE files; player × league × season rows, raw values)
        │   normalization_engine/apply_season_normalization.py   <-- the NORMALIZED step
        ▼
pre_agg_season_normalized/RS1*_<POS>_PRE.csv  (same schema, same rows, same missingness;
        │                                       eligible statistic VALUES replaced by z)
        │   pre_agg/build_pool_from_pre_agg.py   (the UNCHANGED frozen converter)
        ▼
pool_season_normalized/<POS>_<H>_RAW.csv  = sagi_pool/ = P07/data/pool/<POS>_<H>.csv
        (file names are hard-coded by the converter; contents are the NORMALIZED branch;
         sha256 of all 16 verified identical to the E01 staging checksums)
```

Under this representation:
- **population, rows, columns, column order, cohorts and target are identical to the RAW branch** (verified by the normalization checks: same shape, columns, ids, `final_class`);
- **changed columns** = exactly the normalized professional statistics plus the trends built from them (11–22 columns per POOL; for example DEF_RS1_5 19, MID_RS1_5 22, GK_RS1_5 15, FWD_RS1_5 19);
- **unchanged columns** = the kept-raw aggregation partners and every non-professional feature. **Market value is NOT normalized in this experiment** (`mv_start_eur`/`mv_end_eur` were permitted to change but were deliberately left raw; each position specification places "market-value normalization outside this specification").

Source: `pre_agg_season_normalized/normalization_log.txt`, `pool_season_normalized/pool_build_log.txt`, `pool_season_normalized/pool_checks.csv`, `P07/e01_pool_audit/pool_checksums.txt`.

---

## 5. Normalization methodology (reproducible specification)

### 5.1 Reference population R(p, s)

For coarse position *p* and calendar season *s* (2015/16 … 2025/26, 11 seasons):

| Element | Definition |
|---|---|
| Source | Combined Data (build 2026-09-01). League taken from the **file name** (`<league> YY-YY.csv`, 88 files) |
| Competitions | the 8 universe competitions (both tiers pooled; **no league-specific parameters**) |
| Position | row-level Wyscout `Primary position` mapped to the coarse position using the PRE files' own `primary_position_raw → pos_row_coarse` map. **Sub-positions pooled** (centre-backs + full-backs + wing-backs; all MID codes; CF + wingers; GK) |
| Minutes | ≥ 450 minutes in that league-season row (the Research-Season threshold) |
| Grain | player × league × season (a mid-season transfer gives two rows, as in PRE); 0 duplicate keys |
| Size | **GK 2,485 rows / 751 players (201–250 per season) · DEF 13,111 / 3,902 (930–1,291) · MID 10,815 / 3,829 (880–1,170) · FWD 8,253 / 3,174 (686–793)** |
| Not used | `final_class`, any outcome-window information, any pooled (all-season) statistic |

The reference is the **whole qualifying same-position population of the season**, not only the 2,101 study players. Study players make up about 27–31% of each position's reference rows (derived count below).

### 5.2 Formulas

For feature *f*, transformation *T*, and the reference rows R(p,s) where *f* is non-missing:

```
center(p,f,s) = median over R(p,s) of T(x)
scale(p,f,s)  = IQR over R(p,s) of T(x) / 1.349          (np.percentile, linear interpolation)
z             = ( T(x) - center(p,f,s) ) / scale(p,f,s)   for every PRE row of season s
```

The five transformations *T* used:

| Code | T(x) | Used for |
|---|---|---|
| `ROBUST_Z` | x | near-symmetric rates and most success percentages |
| `LOG1P_ROBUST_Z` | ln(1 + x) | right-skewed per-90 counts with zero mass (goals, assists, cards, …) |
| `SQRT_ROBUST_Z` | √x | right-skewed rates where log1p is ineffective or compresses the tail (xG, xA, …) |
| `LOGIT_ROBUST_Z` | ln(p/(1−p)), p = x/100, defined only for 0 < x < 100 (true in every row it is used for) | ceiling-bounded passing accuracy (MID, DEF) |
| `LOGIT_HALDANE_ROBUST_Z` | ln((s+0.5)/(n−s+0.5)), n = **raw** partner per-90 × minutes/90, s = x/100·n (Haldane–Anscombe empirical logit; defined at 0% and 100% with no ε) | percentages with boundary mass and small denominators (DEF crosses %, GK short/medium passes %, GK aerial duels won %) |

`PERCENTILE`, standard z, clipped logits, shrinkage, winsorising and outlier removal were all evaluated or considered and **none is used**. **No clipping or winsorisation is applied**; extreme scores are kept.

### 5.3 How the transformation was chosen (pre-registered, label-free)

For each position the candidate methods (standard z, robust z, log1p→RZ, sqrt→RZ, percentile rank; for percentages also clipped/plain/Haldane logits) were computed per season on the reference only. A documented rule (`position_family_engine.rule_based_recommendation`) used only the reference distribution's shape:
- a transform is warranted when |median RZ skew| > 0.75, or when the raw IQR ratio across seasons exceeds 1.35 and the transform cuts it by ≥ 0.15;
- prefer log1p when its |skew| ≤ 0.50;
- reject a transform whose tail-to-core ratio (P99−P90)/(P75−P25) falls below 0.70 (the normal value is 0.774), or one that detaches the zero mass (median zero-row score < −2.5 in seasons with ≥ 5% zeros);
- for percentages, use a logit only when RZ |skew| > 1 and the logit cuts it by ≥ 0.25, or when RZ compresses the tail and the logit does not.

**`final_class` was never used.** The rule reproduces every FWD per-90 decision taken under the tail criterion. Documented overrides are recorded per position, for example MID `xA per 90` sqrt kept at tail 0.68. Evidence: `<POS> normalization research/Family * distribution/`, `*_spec_validation/`.

### 5.4 Ordering of operations (critical for the paper)

```
1  season row (player x league x season) value x                  [PRE]
2  z = (T(x) - center_s)/scale_s with that season's parameters    [NORMALIZED step]
3  consolidation to player x Research Season (frozen converter):
     per-90 / PAdj : minutes-weighted mean of the row z's
     percentage    : attempt-weighted mean of the row z's, weights = RAW partner x min/90
                     (value_RS = 100*sum(z/100*den)/sum(den) = sum(z*den)/sum(den))
     event-weighted average (GK Average long pass length) : weights = RAW Long passes x min/90
     clean_sheet_rate : matches-weighted mean of the row z's
4  horizon LEVEL feature: season-minutes-weighted (per-90), sum(num)/sum(den) (percentages),
     event-weighted (AVG), matches-weighted (clean_sheet_rate) over the horizon's RS values
5  horizon TREND (Form A): last-RS value - arithmetic mean of earlier-RS values,
     computed on the per-RS NORMALIZED values (null if any RS value is missing; no trend at RS1)
```

**Multi-season aggregation therefore averages season-relative scores.** A horizon feature is a weighted mean of z-scores, each computed against its own season's reference. The same (player, league, season) row receives the **identical** normalized value in every horizon file: one parameter set per (feature, season), shared by all horizons, with 0 cross-horizon conflicts verified in every position. **Trend features measure change in season-relative standing**, not change in raw volume. The two exceptions are DEF `trend_progressive_passes` and FWD `trend_dribbles`, whose source statistic is a kept-raw partner, so those two trends are computed on raw values.

### 5.5 Why some statistics are kept raw

The converter uses some statistics as **weights or denominators** for others (the partner volume behind a percentage, the event weight behind the GK average). A z-scored partner would make 41–54% of the weights negative and would rebuild percentages as large as −2,040% or +4,311% (FWD Family B simulation). These **aggregation partners are therefore kept raw** (category C, verified per position):

| Position | Kept raw (partner role) |
|---|---|
| GK (4) | Shots against per 90 (Save rate %), Short/medium passes per 90 (Accurate short/medium %), Aerial duels per 90 (Aerial won %), Long passes per 90 (Accurate long % and the long-pass-length weight). Three of these are partner-only PRE columns, not POOL features |
| DEF (6) | Defensive duels, Aerial duels, Passes, Progressive passes, Long passes, Crosses per 90 |
| MID (5) | Passes, Long passes, Dribbles, Defensive duels, Aerial duels per 90 |
| FWD (5) | Shots, Dribbles, Aerial duels, Passes, Defensive duels per 90 |

Consequence (documented, non-blocking): these raw POOL features, and the two trends built on them, keep their raw seasonal drift. Examples: the 2024/25 provider break in dribbles and offensive duels, and declining raw long-pass and aerial volumes.

### 5.6 Method counts and parameter sets

| Position | PRE statistics | normalized | kept raw (partners) | RZ | log1p→RZ | sqrt→RZ | logit→RZ | H-logit→RZ | reference rows / season (min–max) | feature-season parameter sets |
|---|---|---|---|---|---|---|---|---|---|---|
| GK | 15 | 11 | 4 | 7 | 1 | 1 | 0 | 2 | 201–250 | 121 |
| DEF | 21 | 15 | 6 | 3 | 5 | 4 | 2 | 1 | 930–1291 | 165 |
| MID | 23 | 18 | 5 | 5 | 6 | 6 | 1 | 0 | 880–1170 | 198 |
| FWD | 21 | 16 | 5 | 6 | 8 | 2 | 0 | 0 | 686–793 | 176 |

660 parameter rows in total (feature × season × position). All 660 feature-seasons are defined: IQR > 0 on the transformed scale, no invalid log/sqrt/logit inputs, smallest transformed IQR 0.1228 (FWD xA, sqrt scale, 2025/26). Reference rows excluded from parameter estimation: DEF `Accurate crosses, %` drops 1,207 zero-attempt rows; GK `Aerial duels won, %` drops 45. In those rows 0/0 is stored as 0%, and the rows carry zero aggregation weight anyway. Validation: reference reproduction gives a per-season median ≈ 0 and IQR/1.349 ≈ 1 (|error| < 1e-9); parameters match the independent spec validators to < 1e-14; the hand recomputation of 9 POOL features for 25 players each matches the converter to ≤ 2.2e-16. **ALL CHECKS PASSED.**

Source: `pre_agg_season_normalized/normalization_parameters.csv`, `normalization_log.txt`, `normalization_file_checks.csv`; `normalization_engine/*.py`; `FWD EDA/FWD_NORMALIZATION_FINAL_SPEC.md`, `MID normalization research/MID_NORMALIZATION_FINAL_SPEC.md`, `DEF normalization research/DEF_NORMALIZATION_FINAL_SPEC.md`, `GK normalization research/GK_NORMALIZATION_FINAL_SPEC.md`.

### 5.7 Treatment by domain

| Feature/domain | RAW meaning | NORMALIZED transformation | Reference set | Leakage safeguard |
|---|---|---|---|---|
| Per-90 / PAdj output and volume (TRAD; ADV xG, xA, xGA, prevented goals, PAdj) | events per 90 minutes (PAdj: possession-adjusted) | RZ, log1p→RZ or sqrt→RZ of each season row, then minutes-weighted aggregation | R(p,s): same coarse position, same season, 8 leagues, ≥ 450 min | season-s parameters use only season-s rows; no pooled or future-season statistic; label-free |
| Success percentages (ADV) | % successful | RZ, logit→RZ or Haldane-logit→RZ of each row; attempt-weighted aggregation with **raw** partner weights | R(p,s) (Haldane: rows with ≥ 1 attempt) | as above; partners kept raw so the weights stay valid and non-negative |
| `clean_sheet_rate` (ADV, GK) | clean sheets / matches | RZ per row; matches-weighted | R(GK,s), rebuilt as Clean sheets / Matches played | as above |
| Aggregation partners | volume per 90 | **kept raw** | — | — |
| Professional trends (DEV, 12) | last-RS minus mean of earlier RS | Form A on the per-RS **normalized** values (raw for DEF progressive passes and FWD dribbles) | inherits the source's R(p,s) | built only from RS ≤ horizon end |
| Role/exposure/tier (CTX) | minutes share, minutes per appearance, weakest-season share, tier-1 share, tier direction, injury days | **none** | — | structural columns, never normalized |
| Market valuation (MKT) | log MV of last RS; log MV changes; prior paid transfers; log1p max prior fee | **none** | — | MV and transfer states are time-valid at each season (transfer cutoff = season start + 2 months) |
| Physical/demographic (PHYS) | age at 1 July of the RS1 year; height | **none** | — | anchored at RS1 |
| Missing values | — | a missing value stays missing (mask preserved); imputed later, inside each fit only | — | median imputer fitted on fit rows only (§8) |

### 5.8 Leakage control for the normalization — what was actually implemented

1. **No outcome information.** Reference statistics are label-free. `final_class` was never read by the normalization step and never used to choose a method.
2. **No future-season information.** The parameters for season *s* use only season-*s* rows, and each PRE row is a complete season that ends at or before its horizon cutoff. No pooled (all-season) median or IQR is used anywhere.
3. **Not fitted on TRAIN only — stated explicitly.** The normalization is an **unsupervised, contemporaneous, external-population standardisation applied before the split** (Stage A, upstream of the POOLs). Its reference is the season's whole same-position population in the eight leagues, so the season rows of the study's eventual TEST players are part of the reference distributions. Derived count for this document: TEST players' own-position rows make up **5.4% (GK), 6.2% (DEF), 5.8% (MID) and 5.7% (FWD)** of the reference rows. All study players together make up 27–31%. This is the mechanism actually implemented. It exposes no TEST label, no TEST outcome and no future season, and each TEST player's value depends only on that player's own season row plus contemporaneous league-wide distribution statistics computed from thousands of rows. It does mean the normalization parameters are **not training-fold-specific**. In the manuscript, report it as a label-free, season-contemporaneous reference standardisation, not as a train-only fitted transformer (see Limitations §25).
4. **All supervised and fitted preprocessing stays inside the fit scope** (median imputation, ANOVA, correlation pruning, scaling, SMOTE, class weights): §8–§11. The NORMALIZED values enter the modelling pipeline as fixed inputs, exactly as RAW values do in the RAW run.

---

## 6. Input features — the complete current taxonomy (version 2)

The family map is **identical across both representations**. It was frozen before any SHAP value was computed and assigns each of the **65 distinct candidate features** to exactly one of **six families** (taxonomy version 2, amended 2026-10-11). There is no `EFFICIENCY_RATE` family: its 11 success-rate members sit inside `ADVANCED_PERFORMANCE`. E15 validated the map at 65/65, each feature in exactly one family.

| Family | n | Conceptual role | NBA analogue |
|---|---:|---|---|
| `TRADITIONAL_OUTPUT` (**BASIC**) | **22** | direct output, volume or count-rate statistics | PTS, FG, TRB, AST, TOV |
| `ADVANCED_PERFORMANCE` (**ADVANCED**) | **17** | derived, quality, expected, adjusted, possession-adjusted, success-rate or outcome-over-expectation measures | PER, WS, BPM, VORP, FG%, FT% |
| `DEVELOPMENT_TREND` | 13 | Form-A change features (temporal development) | none (C) |
| `CONTEXT_EXPOSURE` | 6 | participation, tier and availability context | GS, MP |
| `MARKET_VALUATION` | 5 | market value and transfer history | none (C) |
| `PHYSICAL_DEMOGRAPHIC` | 2 | age and height | physical characteristics |

**All members:**

```
TRADITIONAL_OUTPUT (22)  BASIC
  Goals per 90 | Non-penalty goals per 90 | Assists per 90 | Shots per 90 | Passes per 90
  Long passes per 90 | Progressive passes per 90 | Passes to penalty area per 90
  Smart passes per 90 | Crosses per 90 | Dribbles per 90 | Progressive runs per 90
  Touches in box per 90 | Offensive duels per 90 | Defensive duels per 90
  Aerial duels per 90 | Shots blocked per 90 | Exits per 90 | Conceded goals per 90
  Yellow cards per 90 | Fouls suffered per 90 | Average long pass length, m

ADVANCED_PERFORMANCE (17)  ADVANCED
  expected/adjusted/outcome-over-expectation (6): xG per 90 | xA per 90 | xG against per 90
    | Prevented goals per 90 | PAdj Interceptions | PAdj Sliding tackles
  derived success-rate/quality ratios (11): Accurate passes, % | Accurate long passes, %
    | Accurate short / medium passes, % | Accurate progressive passes, % | Accurate crosses, %
    | Successful dribbles, % | Defensive duels won, % | Aerial duels won, % | Shots on target, %
    | Save rate, % | clean_sheet_rate
  (the two sub-groups are for readability only; they are ONE family)

DEVELOPMENT_TREND (13)
  trend_save_rate | trend_clean_sheet_rate | trend_avg_long_pass_length | trend_exits
  trend_padj_interceptions | trend_aerial_won_pct | trend_progressive_passes | trend_xa
  trend_defensive_duels_won_pct | trend_xg | trend_touches_in_box | trend_dribbles
  minutes_share_trend_horizon

CONTEXT_EXPOSURE (6)
  minutes_share_horizon | minutes_per_appearance_horizon | weakest_season_minutes_share_horizon
  tier1_minutes_share_horizon | tier_direction_horizon | inj_days_out_horizon

MARKET_VALUATION (5)
  mv_log_last_horizon | mv_recent_change_horizon | mv_vs_prior_peak_horizon
  prior_paid_transfers_horizon | prior_max_paid_transfer_fee_log_horizon

PHYSICAL_DEMOGRAPHIC (2)
  age_at_first_observed_rs | height_cm
```

### 6.1 DEVELOPMENT and H2 Component D

**Development** means **change across the observed window** (last observed Research Season minus the mean of the earlier ones). It is undefined at RS1, because a single season has no trend. H2 Component D is an **overlay** of **16 frozen development features in four sub-domains**. It does not re-partition the families: three of the 16 keep their own family labels (two MKT, one CTX).

```
professional_development (12)       the twelve trend_* features
role_development (1)                minutes_share_trend_horizon               [DEV]
market_value_development (2)        mv_recent_change_horizon, mv_vs_prior_peak_horizon   [MKT]
competition_tier_development (1)    tier_direction_horizon (+1 Tier2->1, -1 Tier1->2, 0)  [CTX]
```

Component D deliberately excludes level market value, transfer history, age, height, current minutes share, current tier-1 exposure and injury burden. Those are useful predictors, but they are not development across the window.

### 6.2 Candidate counts

**Per-position candidate pool (union over the four horizons) and family eligibility:**

| Position | Candidates (union of 4 horizons) | TRAD | ADV | DEV | CTX | MKT | PHYS | Comp. D members |
|---|---|---|---|---|---|---|---|---|
| GK | 30 | 5 | 7 | 5 | 6 | 5 | 2 | 8 |
| DEF | 40 | 11 | 10 | 6 | 6 | 5 | 2 | 9 |
| MID | 41 | 14 | 9 | 5 | 6 | 5 | 2 | 8 |
| FWD | 39 | 13 | 8 | 5 | 6 | 5 | 2 | 8 |
| All (distinct) | 65 | 22 | 17 | 13 | 6 | 5 | 2 | 16 |

**Per-dataset candidate count (the width of X):**

| Position | RS1 | RS1_2 | RS1_3 | RS1_5 |
|---|---|---|---|---|
| GK | 21 | 29 | 30 | 30 |
| DEF | 30 | 39 | 40 | 40 |
| MID | 32 | 40 | 41 | 41 |
| FWD | 30 | 38 | 39 | 39 |

The sets are monotonically nested across horizons, and all 16 per-dataset sets total **559** feature slots. Trend, multi-season and market-value-change features cannot exist at RS1: `weakest_season_minutes_share_horizon`, `tier_direction_horizon`, `minutes_share_trend_horizon` and `mv_recent_change_horizon` start at RS1_2; `mv_vs_prior_peak_horizon` exists only at RS1_3 and RS1_5. **TRAD has 2–4× as many eligible members as ADV in every position**, which is why every family statistic is per member or a rate, never a raw count.

Source: `P18/e15_h2/feature_family_map.csv`, `P18/e15_h2/component_membership.csv`, POOL headers in `P07/data/pool/`, `COMPLETE_RESEARCH_PLAN.md` §6.1, §17.4.

### 6.3 Every candidate feature: family, Component D sub-domain and NORMALIZED treatment by position

Key: RZ = robust z of the season row; log1p→RZ, sqrt→RZ, logit→RZ, H-logit→RZ = transform then robust z; "Δ of X" = Form-A trend built on per-RS values that were treated by X; "RAW (partner)" = kept raw as an aggregation partner; "none" = non-professional, unnormalized; "·" = not a candidate in that position.

| Feature | Family | Comp. D | GK | DEF | MID | FWD |
|---|---|---|---|---|---|---|
| `Aerial duels per 90` | TRAD |  | · | RAW (partner) | RAW (partner) | RAW (partner) |
| `Assists per 90` | TRAD |  | · | · | log1p→RZ | log1p→RZ |
| `Average long pass length, m` | TRAD |  | RZ | · | · | · |
| `Conceded goals per 90` | TRAD |  | RZ | · | · | · |
| `Crosses per 90` | TRAD |  | · | RAW (partner) | sqrt→RZ | log1p→RZ |
| `Defensive duels per 90` | TRAD |  | · | RAW (partner) | RAW (partner) | RAW (partner) |
| `Dribbles per 90` | TRAD |  | · | · | RAW (partner) | RAW (partner) |
| `Exits per 90` | TRAD |  | log1p→RZ | · | · | · |
| `Fouls suffered per 90` | TRAD |  | · | · | · | log1p→RZ |
| `Goals per 90` | TRAD |  | · | log1p→RZ | · | · |
| `Long passes per 90` | TRAD |  | RAW (partner) | RAW (partner) | RAW (partner) | · |
| `Non-penalty goals per 90` | TRAD |  | · | · | log1p→RZ | log1p→RZ |
| `Offensive duels per 90` | TRAD |  | · | · | · | log1p→RZ |
| `Passes per 90` | TRAD |  | sqrt→RZ | RAW (partner) | RAW (partner) | RAW (partner) |
| `Passes to penalty area per 90` | TRAD |  | · | · | log1p→RZ | log1p→RZ |
| `Progressive passes per 90` | TRAD |  | · | RAW (partner) | log1p→RZ | · |
| `Progressive runs per 90` | TRAD |  | · | log1p→RZ | log1p→RZ | log1p→RZ |
| `Shots blocked per 90` | TRAD |  | · | log1p→RZ | · | · |
| `Shots per 90` | TRAD |  | · | · | RZ | RAW (partner) |
| `Smart passes per 90` | TRAD |  | · | · | sqrt→RZ | · |
| `Touches in box per 90` | TRAD |  | · | sqrt→RZ | · | RZ |
| `Yellow cards per 90` | TRAD |  | · | log1p→RZ | log1p→RZ | · |
| `Accurate crosses, %` | ADV |  | · | H-logit→RZ | · | · |
| `Accurate long passes, %` | ADV |  | RZ | RZ | RZ | · |
| `Accurate passes, %` | ADV |  | · | logit→RZ | logit→RZ | RZ |
| `Accurate progressive passes, %` | ADV |  | · | logit→RZ | · | · |
| `Accurate short / medium passes, %` | ADV |  | H-logit→RZ | · | · | · |
| `Aerial duels won, %` | ADV |  | H-logit→RZ | RZ | RZ | RZ |
| `clean_sheet_rate` | ADV |  | RZ | · | · | · |
| `Defensive duels won, %` | ADV |  | · | RZ | RZ | RZ |
| `PAdj Interceptions` | ADV |  | · | sqrt→RZ | sqrt→RZ | log1p→RZ |
| `PAdj Sliding tackles` | ADV |  | · | log1p→RZ | sqrt→RZ | · |
| `Prevented goals per 90` | ADV |  | RZ | · | · | · |
| `Save rate, %` | ADV |  | RZ | · | · | · |
| `Shots on target, %` | ADV |  | · | · | · | RZ |
| `Successful dribbles, %` | ADV |  | · | · | RZ | RZ |
| `xA per 90` | ADV |  | · | sqrt→RZ | sqrt→RZ | sqrt→RZ |
| `xG against per 90` | ADV |  | RZ | · | · | · |
| `xG per 90` | ADV |  | · | sqrt→RZ | sqrt→RZ | sqrt→RZ |
| `minutes_share_trend_horizon` | DEV | role_development | none | none | none | none |
| `trend_aerial_won_pct` | DEV | professional_development | · | Δ of RZ | · | · |
| `trend_avg_long_pass_length` | DEV | professional_development | Δ of RZ | · | · | · |
| `trend_clean_sheet_rate` | DEV | professional_development | Δ of RZ | · | · | · |
| `trend_defensive_duels_won_pct` | DEV | professional_development | · | Δ of RZ | · | · |
| `trend_dribbles` | DEV | professional_development | · | · | · | Δ of RAW |
| `trend_exits` | DEV | professional_development | Δ of log1p→RZ | · | · | · |
| `trend_padj_interceptions` | DEV | professional_development | · | Δ of sqrt→RZ | Δ of sqrt→RZ | · |
| `trend_progressive_passes` | DEV | professional_development | · | Δ of RAW | Δ of log1p→RZ | · |
| `trend_save_rate` | DEV | professional_development | Δ of RZ | · | · | · |
| `trend_touches_in_box` | DEV | professional_development | · | · | · | Δ of RZ |
| `trend_xa` | DEV | professional_development | · | Δ of sqrt→RZ | Δ of sqrt→RZ | Δ of sqrt→RZ |
| `trend_xg` | DEV | professional_development | · | · | Δ of sqrt→RZ | Δ of sqrt→RZ |
| `inj_days_out_horizon` | CTX |  | none | none | none | none |
| `minutes_per_appearance_horizon` | CTX |  | none | none | none | none |
| `minutes_share_horizon` | CTX |  | none | none | none | none |
| `tier1_minutes_share_horizon` | CTX |  | none | none | none | none |
| `tier_direction_horizon` | CTX | competition_tier_development | none | none | none | none |
| `weakest_season_minutes_share_horizon` | CTX |  | none | none | none | none |
| `mv_log_last_horizon` | MKT |  | none | none | none | none |
| `mv_recent_change_horizon` | MKT | market_value_development | none | none | none | none |
| `mv_vs_prior_peak_horizon` | MKT | market_value_development | none | none | none | none |
| `prior_max_paid_transfer_fee_log_horizon` | MKT |  | none | none | none | none |
| `prior_paid_transfers_horizon` | MKT |  | none | none | none | none |
| `age_at_first_observed_rs` | PHYS |  | none | none | none | none |
| `height_cm` | PHYS |  | none | none | none | none |

Source: `pre_agg_season_normalized/normalization_parameters.csv` (methods), `pre_agg/build_pool_from_pre_agg.py` (TRENDS, PCT_PARTNER, AVG_WEIGHT), `P18/e15_h2/feature_family_map.csv`.

---

## 7. Feature construction (PRE → POOL, frozen converter; identical in both branches)

All construction is performed by the unchanged `pre_agg/build_pool_from_pre_agg.py`, which reads only the one PRE file it is given. The normalization of §5 changes PRE **values** before this step and nothing else.

**Step A — player × Research Season consolidation.** Per-90/PAdj: `Σ(m·minutes)/Σ(minutes)`. Percentages: `den_row = partner·minutes/90`; `value_RS = 100·Σ(pct/100·den)/Σden`; never an arithmetic mean of percentages. GK Average long pass length: event-weighted by Long passes·minutes/90. `clean_sheet_rate`: matches-weighted mean of the stored rate. Exposure is summed. Research-Season attributes (birthday, height, MV, transfer state, injuries, main tier) come from the **highest-minutes row** of the RS; no ties exist anywhere. Multi-club seasons are consolidated by these weighted rules, and their available minutes are summed across competitions.

**Step C — horizon level features.** Per-90: season-minutes-weighted mean of the RS values. Percentages: `100·Σnum_RS/Σden_RS`. AVG: weight = consolidated weight per-90 × season minutes/90. `clean_sheet_rate`: `Σnum/Σden`.

**Non-professional features (exact rules):**

| Feature | Rule | Rounding | Horizons |
|---|---|---|---|
| `minutes_share_horizon` | min(Σminutes / Σleague_season_available_minutes, 1.05); available minutes = max(Matches played)·90 for the league-season | 6 dp | all |
| `minutes_per_appearance_horizon` | Σminutes / Σmatches | 4 dp | all |
| `weakest_season_minutes_share_horizon` | min over the horizon RS of clip(season share, 0, 1.05) | 6 dp | RS1_2+ |
| `tier1_minutes_share_horizon` | Σminutes in Tier-1 rows / Σminutes | 6 dp | all |
| `tier_direction_horizon` | main tier of the first vs last RS: +1 (2→1), −1 (1→2), 0 | — | RS1_2+ |
| `inj_days_out_horizon` | Σ over RS of injury days (highest-minutes row) | — | all |
| `age_at_first_observed_rs` | (1 July of the RS1 year − birthday)/365.25 | 6 dp | all (identical across horizons) |
| `height_cm` | height on the highest-minutes row of the horizon's highest-minutes RS; null if ≤ 0 | — | all |
| `mv_log_last_horizon` | log(MV of the last RS); MV = `mv_end_eur` of the highest-minutes row, falling back to `mv_start_eur` | 6 dp | all |
| `mv_recent_change_horizon` | log MV(last RS) − log MV(previous RS); null unless both observed | — | RS1_2+ |
| `mv_vs_prior_peak_horizon` | log MV(last) − log max MV(all earlier observed RS) | — | RS1_3, RS1_5 (omitted at RS1_2, where it is identical to the recent change) |
| `prior_paid_transfers_horizon` | time-valid cumulative count of prior paid permanent transfers at the last RS cutoff | — | all |
| `prior_max_paid_transfer_fee_log_horizon` | log1p(running max prior paid fee, EUR) at the last RS cutoff | 6 dp | all |
| `minutes_share_trend_horizon` | Form A on the unrounded per-RS minutes share | — | RS1_2+ |

**Trends (Form A, all 17 professional trend columns plus minutes-share trend):** `trend(x) = x(last RS) − mean(x over all earlier RS)` (an arithmetic mean, not minutes-weighted). Null if fewer than two RS **or if any RS value is missing**, so there are no partial means. Per position: GK 4 (save rate, clean-sheet rate, average long-pass length, exits); DEF 5 (PAdj interceptions, aerial won %, progressive passes, xA, defensive duels won %); MID 4 (progressive passes, xA, xG, PAdj interceptions); FWD 4 (xG, touches in box, xA, dribbles).

**Missingness.** The normalization preserves the mask exactly; no feature is imputed upstream. The highest missing rate is `Accurate crosses, %` in DEF_RS1, at 8.93%. Across the 559 feature-dataset pairs there are 0 constant and 0 near-constant (≥ 99% modal) features. 335 pairs have a negative minimum, the expected signature of centring. Missing values are median-imputed **inside each fit scope** (§8).

**Where normalization happens relative to construction:** after the season-row values exist and **before** any RS consolidation, horizon aggregation or trend construction (see §5.4).

Source: `pre_agg/PRE_AGG_TO_POOL_HANDOFF.md` Part V (Steps A–K, V.0), `P07/e01_pool_audit/POOL_AUDIT.md`.

---

## 8. Data partitioning and leakage control

**Canonical order (E02, C).** Rows are sorted ascending by `wyscout_id` as a **signed integer** (64 ids are negative) with a stable sort. y is encoded Regular 0 / Elite 1 / Superstar 2. X holds exactly the candidate MODEL_FEATURE columns in their original POOL order. Seeded splitters consume array order, and this rule is what makes the two independent runs produce bit-identical assignments.

**Player-level holdout (E04).** `train_test_split(player_ids, test_size=0.20, random_state=42, stratify = RS1 pos_horizon + "|" + final_class)`. That gives 12 strata. The split was created **once at player level** over the 2,101 players and projected onto all 16 datasets and both representations. The values `test_size` and `random_state` come from the public code (B); the joint stratum is a football adaptation (C) that protects the tiny GK Superstar stratum and keeps the same individuals on the same side at every horizon. Result: **TRAIN 1,680 / TEST 421**; the manifest has 8,404 rows (every player at every horizon once). `H_SPLIT = f4bde017…d1e2e3`.

**Why rows and seasons of one player cannot leak.** Each dataset has one row per player, so all of a player's seasons live inside that single row. The split is by player and frozen across horizons, so no player appears on both sides of any dataset. Gates assert 0 TEST ids in any E05/E07/E08 artefact.

**Cohort logic.** Players with ≥ 6 qualifying seasons are required precisely so that the outcome window exists. No incomplete or partially observed outcome cohort is used: "latest fully observable cohort" is enforced by the six-season eligibility rule upstream, and short target windows (RS6 → last available) are retained and documented as right-censoring.

**TEST role and sealing.** The TEST set was sealed from E04 until E10 Phase B. No TEST feature value, label or statistic was used by E05–E09 or in E10 Phase A tuning. The pre-TEST gate (32 assertions, 0 failures) passed at **2026-10-20T08:01:38Z**, which is also the UTC of the first TEST read. **TEST was evaluated exactly once per (dataset, algorithm): 64 evaluations, each logged once in the write-once `test_evaluation_log.csv` (64 rows).** A second row for a cell would be a structural audit failure. After TEST: **no model was retrained, re-tuned, altered or re-evaluated.** TEST metrics are used only descriptively ("best-performing" is a post-hoc descriptive label). E11–E17 and H2B re-aggregate the frozen predictions and SHAP values; H2B read 0 TEST rows.

**How normalization respects the split.** The normalization is upstream and label-free, with season-contemporaneous parameters (§5.8). Everything fitted in the modelling pipeline is fitted only on the rows of the current fit scope.

Source: `P07/e04_split/SPLIT_README.md`, `P07/e04_split/SPLIT_MANIFEST.csv`, `P18/audit/E10_PRETEST_GATE.json`, `P18/e10_final_models/test_evaluation_log.csv`, `P18/audit/E10_POSTTEST_VERIFICATION.json`.

---

## 9. Cross-validation, preprocessing and imbalance handling

### 9.1 Nested structure (E05, E08)

| Layer | Specification | Cat. |
|---|---|---|
| Outer CV | `StratifiedKFold(n_splits=K, shuffle=True, random_state=42)` per dataset, over that dataset's TRAIN players only, stratified on `final_class`, persisted by `wyscout_id` | A (stratified 10-fold) |
| K | **10** where the minority training count allows; **GK K = 8** (minimum TRAIN class count 8: GK Superstars). No observation is duplicated to force 10 | C for the reduction |
| Inner tuning | **one stratified 80/20 split** of each outer-training portion (`random_state = 42 + fold_index`), not an inner K-fold. This follows the paper's singular "inner validation split" | A structure / C fraction |
| Final inner split | stratified 80/20 of the full 80% TRAIN (`random_state = 42`), persisted at E05 and **read, never regenerated**, at E10 | C |
| Player grouping | inherent: one row per player per dataset, split by `wyscout_id` | — |
| Shared random structure | every algorithm and both representations read the same assignments, which makes the algorithm comparisons genuinely **paired** and the Friedman blocks valid | C |

Assignment hashes: `H_OUTER 3e201d01…`, `H_INNERCV 64284fda…`, `H_INNERFINAL 7ae98adc…`, `H_PLAN 476eeb46…` (all matched the RAW run).

### 9.2 Pipelines (E06; all `imblearn.Pipeline`, so resampling happens during fit only)

| Algorithm | SMOTE arm | Weighting arm |
|---|---|---|
| LOGREG | impute → select → SMOTE → scale → LogisticRegression | impute → select → scale → LogisticRegression(class_weight='balanced') |
| RF | impute → select → SMOTE → RF | impute → select → RF(class_weight='balanced') |
| XGB | impute → select → SMOTE → XGB | impute → select → XGB + `model__sample_weight = compute_sample_weight('balanced', y_fit)` |
| MLP | impute → select → SMOTE → scale → KerasClassifier | impute → select → scale → KerasClassifier(class_weight='balanced' on the **constructor**) |

- Imputer: `SimpleImputer(strategy='median', keep_empty_features=True)`, so an all-missing column keeps its width.
- The order **SMOTE before scaling** comes from the public code (B). Trees are not scaled (B).
- Every step (imputer, selector, scaler, SMOTE, weights) is fitted only on the rows passed to `fit`: inner-train during tuning, outer-train at refit, the full 80% at the final fit.
- **Where normalization sits:** before all of this. The NORMALIZED POOL values are the fixed input to the imputer.

### 9.3 Class imbalance

Two arms only, as published (A): **SMOTE** and **inverse class-frequency weighting**, chosen as a tuned hyperparameter inside inner model selection for **all four** algorithms. There is no "none" arm.
- **SMOTE:** `SMOTE(random_state=42, k_neighbors=k_D)`. k = 5 (the default, A/B) except **GK k = 4**, reduced to the smallest inner-training minority count (5) minus 1 (C). It applies only to fit rows and never sees validation or TEST.
- **Weighting:** `w_c = n_fit / (3·n_c,fit)`, recomputed at every fit (the sklearn "balanced" convention). The routing was verified by tests WR-1…WR-6. For example, XGB weights were [0.488, 1.429, 4.0] on one fit and were recomputed when y_fit changed; flipping held-out labels left the weights unchanged; SMOTE and weighting are mutually exclusive in all 8 pipelines.
- **Why SMOTE only inside folds:** synthetic minority rows built from validation or test neighbours would leak held-out information. The public code's global SMOTE on all of X_train (discrepancy 2) is not followed.

### 9.4 Machinery validation (E06: 45/45 gates PASS)

- The leakage mutation test (perturb held-out rows and refit) leaves every recorded quantity **bit-identical** in all 8 pipelines.
- Probabilities are finite, non-negative and sum to 1 (max |row sum − 1|: LOGREG 2.2e-16, RF 1.1e-15, XGB/MLP 1.2e-07 at float32).
- MLP determinism: the same configuration fitted twice gives **max |Δ proba| = 0.0**; `enable_op_determinism` succeeded.
- XGB resolved `tree_method = auto` (`grow_quantile_histmaker`), `objective = multi:softprob`; recorded, not overridden.

**Seeds.** All 42: global, `PYTHONHASHSEED`, estimators, SMOTE, `tf.keras.utils.set_random_seed(42)` before each MLP fit, SHAP; CPU-only.

**Inherited from the NBA paper (A):** stratified 10-fold, the inner validation split, the four model families and their grid ranges, SMOTE versus inverse weighting as a tuned choice, ROC AUC and PR/AP as primary metrics, SHAP on RF/XGB/MLP, Friedman + Nemenyi at 90%. **Football-specific (C):** position-specific spaces, the RS1_2 horizon, the joint split stratum, K = 8 and k = 4 for GK, the single tuning criterion, tie-breaks, position-stratified overall metrics, the family map, H2 components and H2B.

Source: `P07/e05_folds/*`, `P07/e06_machinery/MACHINERY_REPORT.md`, `mlp_determinism_check.json`, `COMPLETE_RESEARCH_PLAN.md` §8–§11.

---

## 10. Feature-selection procedure

### 10.1 The frozen selector (`AnovaCorrSelector`, fitted only on fit-scope rows)

```
1  median imputation  SimpleImputer(median, keep_empty_features=True).fit(X_fit)
2  ANOVA screening    F, p = sklearn.feature_selection.f_classif(X_imputed, y_fit)
                      keep F > 0.4 (STRICT; paper threshold, A), F finite
                      constant -> excluded 'unscoreable_constant'; non-finite -> 'unscoreable_nonfinite'
                      p-values stored, descriptive only, never used
3  correlation prune  |Pearson r| > 0.90 (strict), pairs walked in DESCENDING |r|, recomputed
                      after each removal; for each pair: (1) concept table (EMPTY at freeze),
                      (2) keep the higher ANOVA F, (3) exact tie -> lexicographically earlier name
4  store              selected names in original POOL order + one decision-log row per removal
```

**Three scopes, never mixed (PLAN §9.4):**
- **Reported set (E07, Table B):** selector fitted once on the full 80% TRAIN. Used for **reporting and provenance only**, never as an input to tuning (AUDIT 07-A: 0 static references, 0 runtime opens).
- **Outer CV (E08):** re-selection inside every outer-training fold, starting from **all** candidates. CV figures therefore estimate the whole pipeline *including selection*.
- **Final model (E10):** tuning starts from all candidates on the final inner split. The final pipeline is refitted on the full 80%, and its selector must reproduce Table B. **AUDIT 09-A: 64/64 members match and 64/64 checksums match.**

**Where normalization affects selection.** The ANOVA F and the correlations are computed on the NORMALIZED values. Season-relative z-scores and their weighted horizon means change both between-class separation and inter-feature correlation relative to raw volumes. The rule itself is representation-invariant.

### 10.2 Realized selectivity (E07, reported sets on the full 80% TRAIN)

| Dataset | Candidates | Pass ANOVA (F>0.4) | Dropped ANOVA | Dropped |r|>0.90 | Final | F median | F range |
|---|---|---|---|---|---|---|---|
| GK_RS1 | 21 | 18 | 3 | 0 | 18 | 0.86 | 0.117–5.7 |
| GK_RS1_2 | 29 | 26 | 3 | 1 | 25 | 1.89 | 0.063–8.8 |
| GK_RS1_3 | 30 | 27 | 3 | 2 | 25 | 2.07 | 0.110–17.8 |
| GK_RS1_5 | 30 | 27 | 3 | 1 | 26 | 2.42 | 0.071–44.7 |
| DEF_RS1 | 30 | 26 | 4 | 0 | 26 | 1.35 | 0.041–35.3 |
| DEF_RS1_2 | 39 | 33 | 6 | 1 | 32 | 2.39 | 0.018–55.6 |
| DEF_RS1_3 | 40 | 37 | 3 | 1 | 36 | 2.86 | 0.154–77.0 |
| DEF_RS1_5 | 40 | 39 | 1 | 1 | 38 | 4.02 | 0.250–112.9 |
| MID_RS1 | 32 | 23 | 9 | 0 | 23 | 1.21 | 0.008–29.7 |
| MID_RS1_2 | 40 | 36 | 4 | 1 | 35 | 1.89 | 0.108–56.8 |
| MID_RS1_3 | 41 | 39 | 2 | 1 | 38 | 4.39 | 0.336–82.4 |
| MID_RS1_5 | 41 | 40 | 1 | 1 | 39 | 4.62 | 0.270–128.2 |
| FWD_RS1 | 30 | 29 | 1 | 0 | 29 | 3.54 | 0.042–33.3 |
| FWD_RS1_2 | 38 | 34 | 4 | 1 | 33 | 3.55 | 0.017–52.1 |
| FWD_RS1_3 | 39 | 36 | 3 | 1 | 35 | 4.17 | 0.086–71.5 |
| FWD_RS1_5 | 39 | 36 | 3 | 0 | 36 | 6.25 | 0.007–102.0 |

Source: `P07/e07_feature_sets/anova_selectivity_summary.csv`. Under the null, P(F > 0.4) = 0.67, so high retention was anticipated; low selectivity is a recorded finding, not a failure (PLAN §9.1, §22).

**Top-3 ANOVA features and every ANOVA removal, per dataset:**

| Dataset | Top-3 by ANOVA F (TRAIN 80%) | Removed by ANOVA (F ≤ 0.4) |
|---|---|---|
| GK_RS1 | mv_log_last_horizon (5.7); age_at_first_observed_rs (4.9); minutes_share_horizon (4.1) | Passes per 90 (0.117); Save rate, % (0.253); Average long pass length, m (0.286) |
| GK_RS1_2 | mv_log_last_horizon (8.8); Conceded goals per 90 (7.4); Save rate, % (7.3) | Average long pass length, m (0.063); prior_max_paid_transfer_fee_log_horizon (0.190); trend_exits (0.285) |
| GK_RS1_3 | mv_log_last_horizon (17.8); Conceded goals per 90 (10.3); xG against per 90 (10.0) | prior_paid_transfers_horizon (0.110); Average long pass length, m (0.125); trend_save_rate (0.129) |
| GK_RS1_5 | mv_log_last_horizon (44.7); Conceded goals per 90 (18.3); xG against per 90 (15.1) | Accurate short / medium passes, % (0.071); trend_clean_sheet_rate (0.094); prior_paid_transfers_horizon (0.297) |
| DEF_RS1 | mv_log_last_horizon (35.3); age_at_first_observed_rs (17.6); Passes per 90 (14.9) | Aerial duels won, % (0.041); Long passes per 90 (0.054); Crosses per 90 (0.102); Aerial duels per 90 (0.305) |
| DEF_RS1_2 | mv_log_last_horizon (55.6); Passes per 90 (25.8); age_at_first_observed_rs (15.9) | Shots blocked per 90 (0.018); minutes_per_appearance_horizon (0.066); trend_xa (0.097); minutes_share_trend_horizon (0.284); Aerial duels per 90 (0.297); xA per 90 (0.331) |
| DEF_RS1_3 | mv_log_last_horizon (77.0); Passes per 90 (42.8); Accurate passes, % (20.6) | minutes_per_appearance_horizon (0.154); trend_aerial_won_pct (0.185); Shots blocked per 90 (0.270) |
| DEF_RS1_5 | mv_log_last_horizon (112.9); Passes per 90 (61.5); Accurate passes, % (25.6) | Long passes per 90 (0.250) |
| MID_RS1 | mv_log_last_horizon (29.7); age_at_first_observed_rs (16.2); tier1_minutes_share_horizon (13.4) | Crosses per 90 (0.008); prior_paid_transfers_horizon (0.132); Defensive duels per 90 (0.156); Progressive passes per 90 (0.193); minutes_share_horizon (0.237); Successful dribbles, % (0.321); inj_days_out_horizon (0.356); PAdj Interceptions (0.375); Defensive duels won, % (0.398) |
| MID_RS1_2 | mv_log_last_horizon (56.8); tier1_minutes_share_horizon (15.9); age_at_first_observed_rs (14.8) | minutes_per_appearance_horizon (0.108); tier_direction_horizon (0.125); trend_padj_interceptions (0.148); Crosses per 90 (0.237) |
| MID_RS1_3 | mv_log_last_horizon (82.4); tier1_minutes_share_horizon (19.8); Assists per 90 (11.5) | inj_days_out_horizon (0.336); prior_paid_transfers_horizon (0.359) |
| MID_RS1_5 | mv_log_last_horizon (128.2); tier1_minutes_share_horizon (27.2); Assists per 90 (18.1) | tier_direction_horizon (0.270) |
| FWD_RS1 | mv_log_last_horizon (33.3); Shots per 90 (24.1); Touches in box per 90 (17.5) | Successful dribbles, % (0.042) |
| FWD_RS1_2 | mv_log_last_horizon (52.1); Touches in box per 90 (20.3); Shots per 90 (20.2) | height_cm (0.017); inj_days_out_horizon (0.036); trend_xg (0.081); Defensive duels won, % (0.390) |
| FWD_RS1_3 | mv_log_last_horizon (71.5); Touches in box per 90 (27.4); Shots per 90 (25.1) | inj_days_out_horizon (0.086); height_cm (0.087); minutes_share_trend_horizon (0.381) |
| FWD_RS1_5 | mv_log_last_horizon (102.0); Touches in box per 90 (40.0); Non-penalty goals per 90 (30.1) | inj_days_out_horizon (0.007); height_cm (0.182); Aerial duels won, % (0.305) |

Source: `P07/e07_feature_sets/anova_scores.csv`.

**Every correlation-pruning decision (all resolved by the ANOVA-higher-F rule; the concept table was empty):**

| Dataset | Retained | Removed | |r| | Rule |
|---|---|---|---|---|
| GK_RS1_2 | weakest_season_minutes_share_horizon | minutes_share_horizon | 0.930 | ANOVA_HIGHER_F |
| GK_RS1_3 | mv_recent_change_horizon | mv_vs_prior_peak_horizon | 0.979 | ANOVA_HIGHER_F |
| GK_RS1_3 | Conceded goals per 90 | xG against per 90 | 0.901 | ANOVA_HIGHER_F |
| GK_RS1_5 | Conceded goals per 90 | xG against per 90 | 0.914 | ANOVA_HIGHER_F |
| DEF_RS1_2 | minutes_share_horizon | weakest_season_minutes_share_horizon | 0.919 | ANOVA_HIGHER_F |
| DEF_RS1_3 | mv_vs_prior_peak_horizon | mv_recent_change_horizon | 0.972 | ANOVA_HIGHER_F |
| DEF_RS1_5 | xA per 90 | Crosses per 90 | 0.902 | ANOVA_HIGHER_F |
| MID_RS1_2 | minutes_share_horizon | weakest_season_minutes_share_horizon | 0.909 | ANOVA_HIGHER_F |
| MID_RS1_3 | mv_vs_prior_peak_horizon | mv_recent_change_horizon | 0.973 | ANOVA_HIGHER_F |
| MID_RS1_5 | Non-penalty goals per 90 | xG per 90 | 0.903 | ANOVA_HIGHER_F |
| FWD_RS1_2 | minutes_share_horizon | weakest_season_minutes_share_horizon | 0.915 | ANOVA_HIGHER_F |
| FWD_RS1_3 | mv_recent_change_horizon | mv_vs_prior_peak_horizon | 0.974 | ANOVA_HIGHER_F |

Source: `P07/e07_feature_sets/correlation_decisions.csv`.

**Observed patterns worth stating in the paper.**
- `mv_log_last_horizon` has the highest F in **all 16 datasets**, rising monotonically with horizon in every position (e.g. DEF 35.3 → 55.6 → 77.0 → 112.9; MID 29.7 → 128.2).
- Correlation pruning removes at most 2 features per dataset (12 removals in total). The pruned pairs are mostly structural near-duplicates: minutes share versus weakest-season share at RS1_2 (where two seasons make them near-identical); MV recent change versus MV versus prior peak at RS1_3; DEF xA versus crosses; MID xG versus non-penalty goals; GK conceded goals versus xG against.
- MID_RS1 is the least retentive dataset (23 of 32, 71.9%; 9 ANOVA removals including Progressive passes, Crosses, Successful dribbles %, Defensive duels won % and PAdj Interceptions).
- `height_cm` fails ANOVA for FWD at RS1_2, RS1_3 and RS1_5, and `inj_days_out_horizon` fails for FWD at the same three horizons.
- **Not compared with RAW here**; selected-set overlap is an E19/H3 quantity.

### 10.3 Final selected counts by family (reported set / dataset candidates)

| Dataset | Selected | TRAD | ADV | DEV | CTX | MKT | PHYS | Comp. D |
|---|---|---|---|---|---|---|---|---|
| GK_RS1 | 18 | 3/5 | 6/7 | 0/0 | 4/4 | 3/3 | 2/2 | 0/0 |
| GK_RS1_2 | 25 | 4/5 | 7/7 | 4/5 | 5/6 | 3/4 | 2/2 | 6/7 |
| GK_RS1_3 | 25 | 4/5 | 6/7 | 4/5 | 6/6 | 3/5 | 2/2 | 6/8 |
| GK_RS1_5 | 26 | 5/5 | 5/7 | 4/5 | 6/6 | 4/5 | 2/2 | 7/8 |
| DEF_RS1 | 26 | 8/11 | 9/10 | 0/0 | 4/4 | 3/3 | 2/2 | 0/0 |
| DEF_RS1_2 | 32 | 9/11 | 9/10 | 4/6 | 4/6 | 4/4 | 2/2 | 6/8 |
| DEF_RS1_3 | 36 | 10/11 | 10/10 | 5/6 | 5/6 | 4/5 | 2/2 | 7/9 |
| DEF_RS1_5 | 38 | 9/11 | 10/10 | 6/6 | 6/6 | 5/5 | 2/2 | 9/9 |
| MID_RS1 | 23 | 11/14 | 6/9 | 0/0 | 2/4 | 2/3 | 2/2 | 0/0 |
| MID_RS1_2 | 35 | 13/14 | 9/9 | 4/5 | 3/6 | 4/4 | 2/2 | 5/7 |
| MID_RS1_3 | 38 | 14/14 | 9/9 | 5/5 | 5/6 | 3/5 | 2/2 | 7/8 |
| MID_RS1_5 | 39 | 14/14 | 8/9 | 5/5 | 5/6 | 5/5 | 2/2 | 7/8 |
| FWD_RS1 | 29 | 13/13 | 7/8 | 0/0 | 4/4 | 3/3 | 2/2 | 0/0 |
| FWD_RS1_2 | 33 | 13/13 | 7/8 | 4/5 | 4/6 | 4/4 | 1/2 | 6/7 |
| FWD_RS1_3 | 35 | 13/13 | 8/8 | 4/5 | 5/6 | 4/5 | 1/2 | 6/8 |
| FWD_RS1_5 | 36 | 13/13 | 7/8 | 5/5 | 5/6 | 5/5 | 1/2 | 8/8 |

Source: derived from `P07/e07_feature_sets/final_feature_sets.json` with `P18/e15_h2/feature_family_map.csv`.

### 10.4 Selection stability across outer folds (E09, diagnostic only)

| Dataset | Candidates | K | Retained in all folds | Retained in no fold | Mean per-fold retention | Reported-set members retained in <50% of folds | Non-members retained in ≥50% of folds |
|---|---|---|---|---|---|---|---|
| GK_RS1 | 21 | 8 | 9 | 0 | 0.774 | Prevented goals per 90 (0.38) | Passes per 90 (0.50); Average long pass length, m (0.75) |
| GK_RS1_2 | 29 | 8 | 15 | 0 | 0.802 | — | trend_exits (0.50) |
| GK_RS1_3 | 30 | 8 | 18 | 0 | 0.825 | Accurate short / medium passes, % (0.38) | xG against per 90 (0.50); Average long pass length, m (0.50) |
| GK_RS1_5 | 30 | 8 | 19 | 1 | 0.829 | — | — |
| DEF_RS1 | 30 | 10 | 16 | 1 | 0.827 | — | — |
| DEF_RS1_2 | 39 | 10 | 25 | 3 | 0.833 | — | minutes_share_trend_horizon (0.50) |
| DEF_RS1_3 | 40 | 10 | 29 | 1 | 0.880 | Long passes per 90 (0.40) | — |
| DEF_RS1_5 | 40 | 10 | 33 | 0 | 0.943 | — | — |
| MID_RS1 | 32 | 10 | 18 | 1 | 0.775 | — | inj_days_out_horizon (0.50); Defensive duels won, % (0.70) |
| MID_RS1_2 | 40 | 10 | 27 | 2 | 0.857 | — | — |
| MID_RS1_3 | 41 | 10 | 33 | 1 | 0.907 | — | inj_days_out_horizon (0.50) |
| MID_RS1_5 | 41 | 10 | 35 | 1 | 0.929 | — | — |
| FWD_RS1 | 30 | 10 | 24 | 0 | 0.937 | — | — |
| FWD_RS1_2 | 38 | 10 | 26 | 3 | 0.834 | — | Defensive duels won, % (0.50) |
| FWD_RS1_3 | 39 | 10 | 29 | 1 | 0.864 | trend_xa (0.30) | — |
| FWD_RS1_5 | 39 | 10 | 33 | 1 | 0.921 | — | — |

Source: `P09/e09_cv_results/feature_selection_stability.csv` (columns `n_folds_eligible, n_survived_anova, n_survived_corr, n_retained, frac_retained, mean_F`). The ANOVA and correlation outcomes were verified identical across the four algorithms in every fold. Monotonicity n_retained ≤ n_survived_corr ≤ n_survived_anova ≤ n_folds holds with 0 violations. Mean per-fold retention rises with horizon in every position (GK 0.774 → 0.829; DEF 0.827 → 0.943; MID 0.775 → 0.929; FWD 0.937 at RS1, then 0.834 → 0.921). The reported sets are fold-stable except for a handful of members listed above, e.g. FWD_RS1_3 `trend_xa` (retained in 3 of 10 folds) and GK_RS1 `Prevented goals per 90` (3 of 8).

**Complete reported (final-model) feature sets, with family tags:**

- **GK_RS1** (18): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], Prevented goals per 90 [ADV], Conceded goals per 90 [TRAD], xG against per 90 [ADV], clean_sheet_rate [ADV], Accurate short / medium passes, % [ADV], Long passes per 90 [TRAD], Accurate long passes, % [ADV], Exits per 90 [TRAD], Aerial duels won, % [ADV]
- **GK_RS1_2** (25): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_per_appearance_horizon [CTX], weakest_season_minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], Save rate, % [ADV], Prevented goals per 90 [ADV], Conceded goals per 90 [TRAD], xG against per 90 [ADV], clean_sheet_rate [ADV], Passes per 90 [TRAD], Accurate short / medium passes, % [ADV], Long passes per 90 [TRAD], Accurate long passes, % [ADV], Exits per 90 [TRAD], Aerial duels won, % [ADV], trend_save_rate [DEV], trend_clean_sheet_rate [DEV], trend_avg_long_pass_length [DEV], minutes_share_trend_horizon [DEV], mv_recent_change_horizon [MKT], tier_direction_horizon [CTX]
- **GK_RS1_3** (25): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], weakest_season_minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], Save rate, % [ADV], Prevented goals per 90 [ADV], Conceded goals per 90 [TRAD], clean_sheet_rate [ADV], Passes per 90 [TRAD], Accurate short / medium passes, % [ADV], Long passes per 90 [TRAD], Accurate long passes, % [ADV], Exits per 90 [TRAD], Aerial duels won, % [ADV], trend_clean_sheet_rate [DEV], trend_avg_long_pass_length [DEV], trend_exits [DEV], minutes_share_trend_horizon [DEV], mv_recent_change_horizon [MKT], tier_direction_horizon [CTX]
- **GK_RS1_5** (26): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], weakest_season_minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], Save rate, % [ADV], Prevented goals per 90 [ADV], Conceded goals per 90 [TRAD], clean_sheet_rate [ADV], Passes per 90 [TRAD], Long passes per 90 [TRAD], Average long pass length, m [TRAD], Accurate long passes, % [ADV], Exits per 90 [TRAD], Aerial duels won, % [ADV], trend_save_rate [DEV], trend_avg_long_pass_length [DEV], trend_exits [DEV], minutes_share_trend_horizon [DEV], mv_recent_change_horizon [MKT], mv_vs_prior_peak_horizon [MKT], tier_direction_horizon [CTX]
- **DEF_RS1** (26): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], PAdj Interceptions [ADV], PAdj Sliding tackles [ADV], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], Shots blocked per 90 [TRAD], Passes per 90 [TRAD], Accurate passes, % [ADV], Progressive passes per 90 [TRAD], Accurate progressive passes, % [ADV], Accurate long passes, % [ADV], Progressive runs per 90 [TRAD], Goals per 90 [TRAD], xG per 90 [ADV], xA per 90 [ADV], Accurate crosses, % [ADV], Touches in box per 90 [TRAD], Yellow cards per 90 [TRAD]
- **DEF_RS1_2** (32): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], PAdj Interceptions [ADV], PAdj Sliding tackles [ADV], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], Aerial duels won, % [ADV], Passes per 90 [TRAD], Accurate passes, % [ADV], Progressive passes per 90 [TRAD], Accurate progressive passes, % [ADV], Long passes per 90 [TRAD], Accurate long passes, % [ADV], Progressive runs per 90 [TRAD], Goals per 90 [TRAD], xG per 90 [ADV], Crosses per 90 [TRAD], Accurate crosses, % [ADV], Touches in box per 90 [TRAD], Yellow cards per 90 [TRAD], trend_padj_interceptions [DEV], trend_aerial_won_pct [DEV], trend_progressive_passes [DEV], trend_defensive_duels_won_pct [DEV], mv_recent_change_horizon [MKT], tier_direction_horizon [CTX]
- **DEF_RS1_3** (36): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], weakest_season_minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], PAdj Interceptions [ADV], PAdj Sliding tackles [ADV], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], Aerial duels per 90 [TRAD], Aerial duels won, % [ADV], Passes per 90 [TRAD], Accurate passes, % [ADV], Progressive passes per 90 [TRAD], Accurate progressive passes, % [ADV], Long passes per 90 [TRAD], Accurate long passes, % [ADV], Progressive runs per 90 [TRAD], Goals per 90 [TRAD], xG per 90 [ADV], xA per 90 [ADV], Crosses per 90 [TRAD], Accurate crosses, % [ADV], Touches in box per 90 [TRAD], Yellow cards per 90 [TRAD], trend_padj_interceptions [DEV], trend_progressive_passes [DEV], trend_xa [DEV], trend_defensive_duels_won_pct [DEV], minutes_share_trend_horizon [DEV], mv_vs_prior_peak_horizon [MKT], tier_direction_horizon [CTX]
- **DEF_RS1_5** (38): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], weakest_season_minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], PAdj Interceptions [ADV], PAdj Sliding tackles [ADV], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], Shots blocked per 90 [TRAD], Aerial duels per 90 [TRAD], Aerial duels won, % [ADV], Passes per 90 [TRAD], Accurate passes, % [ADV], Progressive passes per 90 [TRAD], Accurate progressive passes, % [ADV], Accurate long passes, % [ADV], Progressive runs per 90 [TRAD], Goals per 90 [TRAD], xG per 90 [ADV], xA per 90 [ADV], Accurate crosses, % [ADV], Touches in box per 90 [TRAD], Yellow cards per 90 [TRAD], trend_padj_interceptions [DEV], trend_aerial_won_pct [DEV], trend_progressive_passes [DEV], trend_xa [DEV], trend_defensive_duels_won_pct [DEV], minutes_share_trend_horizon [DEV], mv_recent_change_horizon [MKT], mv_vs_prior_peak_horizon [MKT], tier_direction_horizon [CTX]
- **MID_RS1** (23): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_per_appearance_horizon [CTX], mv_log_last_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], tier1_minutes_share_horizon [CTX], Passes per 90 [TRAD], Accurate passes, % [ADV], Long passes per 90 [TRAD], Accurate long passes, % [ADV], Passes to penalty area per 90 [TRAD], xA per 90 [ADV], Assists per 90 [TRAD], Smart passes per 90 [TRAD], Dribbles per 90 [TRAD], Progressive runs per 90 [TRAD], xG per 90 [ADV], Non-penalty goals per 90 [TRAD], Shots per 90 [TRAD], PAdj Sliding tackles [ADV], Aerial duels per 90 [TRAD], Aerial duels won, % [ADV], Yellow cards per 90 [TRAD]
- **MID_RS1_2** (35): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], Passes per 90 [TRAD], Accurate passes, % [ADV], Progressive passes per 90 [TRAD], Long passes per 90 [TRAD], Accurate long passes, % [ADV], Passes to penalty area per 90 [TRAD], xA per 90 [ADV], Assists per 90 [TRAD], Smart passes per 90 [TRAD], Dribbles per 90 [TRAD], Successful dribbles, % [ADV], Progressive runs per 90 [TRAD], xG per 90 [ADV], Non-penalty goals per 90 [TRAD], Shots per 90 [TRAD], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], PAdj Interceptions [ADV], PAdj Sliding tackles [ADV], Aerial duels per 90 [TRAD], Aerial duels won, % [ADV], Yellow cards per 90 [TRAD], trend_progressive_passes [DEV], trend_xa [DEV], trend_xg [DEV], minutes_share_trend_horizon [DEV], mv_recent_change_horizon [MKT]
- **MID_RS1_3** (38): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], weakest_season_minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], tier1_minutes_share_horizon [CTX], Passes per 90 [TRAD], Accurate passes, % [ADV], Progressive passes per 90 [TRAD], Long passes per 90 [TRAD], Accurate long passes, % [ADV], Passes to penalty area per 90 [TRAD], Crosses per 90 [TRAD], xA per 90 [ADV], Assists per 90 [TRAD], Smart passes per 90 [TRAD], Dribbles per 90 [TRAD], Successful dribbles, % [ADV], Progressive runs per 90 [TRAD], xG per 90 [ADV], Non-penalty goals per 90 [TRAD], Shots per 90 [TRAD], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], PAdj Interceptions [ADV], PAdj Sliding tackles [ADV], Aerial duels per 90 [TRAD], Aerial duels won, % [ADV], Yellow cards per 90 [TRAD], trend_progressive_passes [DEV], trend_xa [DEV], trend_xg [DEV], trend_padj_interceptions [DEV], minutes_share_trend_horizon [DEV], mv_vs_prior_peak_horizon [MKT], tier_direction_horizon [CTX]
- **MID_RS1_5** (39): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], weakest_season_minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], Passes per 90 [TRAD], Accurate passes, % [ADV], Progressive passes per 90 [TRAD], Long passes per 90 [TRAD], Accurate long passes, % [ADV], Passes to penalty area per 90 [TRAD], Crosses per 90 [TRAD], xA per 90 [ADV], Assists per 90 [TRAD], Smart passes per 90 [TRAD], Dribbles per 90 [TRAD], Successful dribbles, % [ADV], Progressive runs per 90 [TRAD], Non-penalty goals per 90 [TRAD], Shots per 90 [TRAD], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], PAdj Interceptions [ADV], PAdj Sliding tackles [ADV], Aerial duels per 90 [TRAD], Aerial duels won, % [ADV], Yellow cards per 90 [TRAD], trend_progressive_passes [DEV], trend_xa [DEV], trend_xg [DEV], trend_padj_interceptions [DEV], minutes_share_trend_horizon [DEV], mv_recent_change_horizon [MKT], mv_vs_prior_peak_horizon [MKT]
- **FWD_RS1** (29): age_at_first_observed_rs [PHYS], height_cm [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], inj_days_out_horizon [CTX], tier1_minutes_share_horizon [CTX], Non-penalty goals per 90 [TRAD], xG per 90 [ADV], Shots per 90 [TRAD], Shots on target, % [ADV], Touches in box per 90 [TRAD], Offensive duels per 90 [TRAD], xA per 90 [ADV], Assists per 90 [TRAD], Passes to penalty area per 90 [TRAD], Crosses per 90 [TRAD], Dribbles per 90 [TRAD], Progressive runs per 90 [TRAD], Aerial duels per 90 [TRAD], Aerial duels won, % [ADV], Passes per 90 [TRAD], Accurate passes, % [ADV], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], PAdj Interceptions [ADV], Fouls suffered per 90 [TRAD]
- **FWD_RS1_2** (33): age_at_first_observed_rs [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], tier1_minutes_share_horizon [CTX], Non-penalty goals per 90 [TRAD], xG per 90 [ADV], Shots per 90 [TRAD], Shots on target, % [ADV], Touches in box per 90 [TRAD], Offensive duels per 90 [TRAD], xA per 90 [ADV], Assists per 90 [TRAD], Passes to penalty area per 90 [TRAD], Crosses per 90 [TRAD], Dribbles per 90 [TRAD], Successful dribbles, % [ADV], Progressive runs per 90 [TRAD], Aerial duels per 90 [TRAD], Aerial duels won, % [ADV], Passes per 90 [TRAD], Accurate passes, % [ADV], Defensive duels per 90 [TRAD], PAdj Interceptions [ADV], Fouls suffered per 90 [TRAD], trend_touches_in_box [DEV], trend_xa [DEV], trend_dribbles [DEV], minutes_share_trend_horizon [DEV], mv_recent_change_horizon [MKT], tier_direction_horizon [CTX]
- **FWD_RS1_3** (35): age_at_first_observed_rs [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], weakest_season_minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], tier1_minutes_share_horizon [CTX], Non-penalty goals per 90 [TRAD], xG per 90 [ADV], Shots per 90 [TRAD], Shots on target, % [ADV], Touches in box per 90 [TRAD], Offensive duels per 90 [TRAD], xA per 90 [ADV], Assists per 90 [TRAD], Passes to penalty area per 90 [TRAD], Crosses per 90 [TRAD], Dribbles per 90 [TRAD], Successful dribbles, % [ADV], Progressive runs per 90 [TRAD], Aerial duels per 90 [TRAD], Aerial duels won, % [ADV], Passes per 90 [TRAD], Accurate passes, % [ADV], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], PAdj Interceptions [ADV], Fouls suffered per 90 [TRAD], trend_xg [DEV], trend_touches_in_box [DEV], trend_xa [DEV], trend_dribbles [DEV], mv_recent_change_horizon [MKT], tier_direction_horizon [CTX]
- **FWD_RS1_5** (36): age_at_first_observed_rs [PHYS], minutes_share_horizon [CTX], minutes_per_appearance_horizon [CTX], weakest_season_minutes_share_horizon [CTX], mv_log_last_horizon [MKT], prior_paid_transfers_horizon [MKT], prior_max_paid_transfer_fee_log_horizon [MKT], tier1_minutes_share_horizon [CTX], Non-penalty goals per 90 [TRAD], xG per 90 [ADV], Shots per 90 [TRAD], Shots on target, % [ADV], Touches in box per 90 [TRAD], Offensive duels per 90 [TRAD], xA per 90 [ADV], Assists per 90 [TRAD], Passes to penalty area per 90 [TRAD], Crosses per 90 [TRAD], Dribbles per 90 [TRAD], Successful dribbles, % [ADV], Progressive runs per 90 [TRAD], Aerial duels per 90 [TRAD], Passes per 90 [TRAD], Accurate passes, % [ADV], Defensive duels per 90 [TRAD], Defensive duels won, % [ADV], PAdj Interceptions [ADV], Fouls suffered per 90 [TRAD], trend_xg [DEV], trend_touches_in_box [DEV], trend_xa [DEV], trend_dribbles [DEV], minutes_share_trend_horizon [DEV], mv_recent_change_horizon [MKT], mv_vs_prior_peak_horizon [MKT], tier_direction_horizon [CTX]

Source: `P07/e07_feature_sets/final_feature_sets.json` and `ANOVA_SELECTIVITY_REPORT.md` (sha256 checksums per set are in `feature_set_checksums.txt`, e.g. GK_RS1 `a8f19d44…`).

---

## 11. Models and hyperparameter optimisation

Exactly the four families reported in the paper (A). KNN (present in the code, absent from the paper) is excluded.

| Algorithm | Role | Grid (configs × 2 arms) | Fixed settings | Tie-break after an exact inner tie |
|---|---|---|---|---|
| **LOGREG** | interpretable linear benchmark; excluded from SHAP | `C ∈ {0.01, 0.1, 1, 10}` × {SMOTE, balanced} = **8** | l2, lbfgs, max_iter 1000, implicit multinomial, random_state 42, StandardScaler | smaller C → grid order |
| **RF** | bagged trees | `n_estimators {100,200,300,400,500}` × `max_depth {None,10,20,50}` × `min_samples_split {2,5,10}` × `min_samples_leaf {1,2,5}` × `max_leaf_nodes {10,20,25,30}` × arm = **1,440** | gini, bootstrap, max_features 'sqrt' (not a grid axis: absent from the paper's grid), random_state 42, no scaling | fewer trees → smaller max_leaf_nodes → shallower depth (None last) → larger min_samples_leaf → larger min_samples_split → grid order |
| **XGB** | gradient boosting | `n_estimators {100..500}` × `learning_rate {0.01,0.1,0.3,0.4}` × `max_depth {3,4,5,6}` × `subsample {0.8,0.9,1.0}` × arm = **480** | eval_metric mlogloss, objective inferred multi:softprob, tree_method unset (auto), random_state 42, no scaling | fewer trees → shallower depth → grid order |
| **MLP** | Keras feed-forward network | `hidden_layers {[64],[128],[300],[128,64],[300,128],[300,128,64]}` × `activation {relu, tanh}` × `batch_size {16,32,64}` × arm = **72** | Sequential; Dense layers + Dense(3, softmax); sparse categorical cross-entropy; 'adam' with Keras defaults (lr 0.001); **100 epochs; no early stopping, dropout or regularisation**; Glorot-uniform init; StandardScaler | fewer total units ([64] < [128] < [128,64] < [300] < [300,128] < [300,128,64]) → fewer layers → grid order |

**Total per dataset per tuning event: 8 + 1,440 + 480 + 72 = 2,000 configurations.** The SMOTE arm precedes the weighting arm in the fixed order (an arbitrary but frozen choice).

**Tuning criterion (one criterion for everything, C): macro ROC AUC, one-vs-rest**, on the inner-validation split. This criterion is used for tuning only. The public code used three different criteria (roc_auc_ovo for LOGREG; f1_macro for RF and XGB; no grid for the MLP), so a single pre-registered criterion is a project choice (C).

**Executed scale (verified):**
- **E08:** 608 research cells (GK 4 datasets × 4 algorithms × 8 folds + 12 × 4 × 10) × 500 configurations on average → **304,000 inner tuning fits + 608 outer refits**. 0 partial, 0 corrupt, 0 failed. Exact ties needed the tie-break in 128/608 cells. Fold winners by arm: SMOTE 225, weight 383.
- **E10:** **32,000 final tuning fits** (2,000 × 16) + **64 final refits** + **64 TEST evaluations** = 32,064 fitted models. The tie-break was applied in 11/64.
- **Grand total: 336,672 fitted models.** Every per-configuration final grid (64 files) is persisted, a hard pre-TEST condition.

**Final-configuration selection rule.** The highest inner-validation macro ROC AUC on the final inner split, with exact ties broken by the frozen order. The winner is refitted on all TRAIN rows (the selector refits there), then predicts TEST once.

Source: `COMPLETE_RESEARCH_PLAN.md` §12–§13, `P09/SAGI_E08_E09_RESULT_SUMMARY.md`, `P18/SAGI_E10_RESULT_SUMMARY.md`.

---

## 12. Final training and sealed TEST evaluation (E10)

For each of the 64 (dataset, algorithm) pairs, Phase A tuned the full grid × both arms on the persisted final inner split, starting from all candidates, and refitted the winner on all TRAIN rows. Then:

- **Pre-TEST gate: 32 assertions, 0 failures.** These included AUDIT 09-A (64/64 members and checksums), tuning-grid persistence (64/64 complete) and confirmation that the final inner split was read from E05 rather than regenerated.
- **Phase B** predicted TEST once per cell.
- **Post-TEST gate:** evaluated id set equals the manifest TEST set 64/64; every TEST row predicted exactly once 64/64; probability integrity 64/64 (max |row sum − 1|: LOGREG 2.2e-16, RF 1.1e-15, XGB 8.6e-08, MLP 1.3e-07); `classes_ == [0,1,2]` on every estimator 64/64.
- **Validator** `validate_e10.py`: 56 PASS / 0 FAIL.
- **Incidents** (non-methodological): Phase A was interrupted twice, by machine sleep at 4/64 pairs and by a host memory reap at 13/64. Partial pairs had no bundle or marker and were rerun **from the beginning**; completed pairs were re-validated from disk. Impact on results: none. **Deviations from the frozen documents: NONE.**

### 12.1 Final configurations (all 64)

| Dataset | Alg. | Arm | Hyperparameters | Inner val. macro AUC | Tied at top | Tie-break | Features |
|---|---|---|---|---|---|---|---|
| GK_RS1 | LOGREG | weight | C=10 | 0.601 | 1 | False | 18 |
| GK_RS1 | RF | weight | max_depth=10, max_leaf_nodes=20, min_samples_leaf=2, min_samples_split=5, n_estimators=300 | 0.507 | 12 | True | 18 |
| GK_RS1 | XGB | weight | learning_rate=0.01, max_depth=6, n_estimators=400, subsample=0.9 | 0.611 | 1 | False | 18 |
| GK_RS1 | MLP | smote | activation=tanh, batch_size=16, epochs=100, hidden_layers=[128, 64] | 0.630 | 1 | False | 18 |
| GK_RS1_2 | LOGREG | weight | C=10 | 0.709 | 1 | False | 25 |
| GK_RS1_2 | RF | weight | max_depth=10, max_leaf_nodes=10, min_samples_leaf=5, min_samples_split=10, n_estimators=300 | 0.608 | 48 | True | 25 |
| GK_RS1_2 | XGB | smote | learning_rate=0.1, max_depth=4, n_estimators=200, subsample=1.0 | 0.680 | 1 | False | 25 |
| GK_RS1_2 | MLP | weight | activation=tanh, batch_size=32, epochs=100, hidden_layers=[128] | 0.792 | 1 | False | 25 |
| GK_RS1_3 | LOGREG | smote | C=10 | 0.757 | 1 | False | 25 |
| GK_RS1_3 | RF | weight | max_depth=10, max_leaf_nodes=10, min_samples_leaf=1, min_samples_split=10, n_estimators=100 | 0.749 | 4 | True | 25 |
| GK_RS1_3 | XGB | weight | learning_rate=0.01, max_depth=5, n_estimators=100, subsample=0.9 | 0.815 | 1 | False | 25 |
| GK_RS1_3 | MLP | weight | activation=relu, batch_size=16, epochs=100, hidden_layers=[300, 128] | 0.845 | 1 | False | 25 |
| GK_RS1_5 | LOGREG | weight | C=10 | 0.813 | 1 | False | 26 |
| GK_RS1_5 | RF | smote | max_depth=10, max_leaf_nodes=20, min_samples_leaf=1, min_samples_split=2, n_estimators=100 | 0.857 | 4 | True | 26 |
| GK_RS1_5 | XGB | smote | learning_rate=0.01, max_depth=6, n_estimators=300, subsample=1.0 | 0.917 | 1 | False | 26 |
| GK_RS1_5 | MLP | weight | activation=tanh, batch_size=16, epochs=100, hidden_layers=[128, 64] | 0.815 | 1 | False | 26 |
| DEF_RS1 | LOGREG | smote | C=0.01 | 0.739 | 1 | False | 26 |
| DEF_RS1 | RF | smote | max_depth=10, max_leaf_nodes=30, min_samples_leaf=2, min_samples_split=10, n_estimators=200 | 0.793 | 1 | False | 26 |
| DEF_RS1 | XGB | weight | learning_rate=0.3, max_depth=3, n_estimators=100, subsample=0.8 | 0.828 | 1 | False | 26 |
| DEF_RS1 | MLP | smote | activation=relu, batch_size=32, epochs=100, hidden_layers=[300, 128, 64] | 0.804 | 1 | False | 26 |
| DEF_RS1_2 | LOGREG | smote | C=0.01 | 0.777 | 1 | False | 32 |
| DEF_RS1_2 | RF | weight | max_depth=10, max_leaf_nodes=10, min_samples_leaf=5, min_samples_split=10, n_estimators=200 | 0.819 | 12 | True | 32 |
| DEF_RS1_2 | XGB | weight | learning_rate=0.1, max_depth=3, n_estimators=400, subsample=0.9 | 0.815 | 1 | False | 32 |
| DEF_RS1_2 | MLP | weight | activation=relu, batch_size=64, epochs=100, hidden_layers=[128, 64] | 0.809 | 1 | False | 32 |
| DEF_RS1_3 | LOGREG | weight | C=0.01 | 0.850 | 1 | False | 36 |
| DEF_RS1_3 | RF | weight | max_depth=10, max_leaf_nodes=30, min_samples_leaf=5, min_samples_split=10, n_estimators=200 | 0.875 | 3 | True | 36 |
| DEF_RS1_3 | XGB | smote | learning_rate=0.01, max_depth=6, n_estimators=500, subsample=1.0 | 0.890 | 1 | False | 36 |
| DEF_RS1_3 | MLP | smote | activation=relu, batch_size=16, epochs=100, hidden_layers=[128] | 0.838 | 1 | False | 36 |
| DEF_RS1_5 | LOGREG | weight | C=0.01 | 0.881 | 1 | False | 38 |
| DEF_RS1_5 | RF | weight | max_depth=10, max_leaf_nodes=10, min_samples_leaf=2, min_samples_split=10, n_estimators=100 | 0.913 | 4 | True | 38 |
| DEF_RS1_5 | XGB | weight | learning_rate=0.3, max_depth=6, n_estimators=100, subsample=0.9 | 0.900 | 1 | False | 38 |
| DEF_RS1_5 | MLP | weight | activation=tanh, batch_size=32, epochs=100, hidden_layers=[300, 128, 64] | 0.865 | 1 | False | 38 |
| MID_RS1 | LOGREG | weight | C=1 | 0.655 | 1 | False | 23 |
| MID_RS1 | RF | weight | max_depth=10, max_leaf_nodes=30, min_samples_leaf=1, min_samples_split=2, n_estimators=200 | 0.671 | 1 | False | 23 |
| MID_RS1 | XGB | smote | learning_rate=0.3, max_depth=6, n_estimators=400, subsample=1.0 | 0.716 | 1 | False | 23 |
| MID_RS1 | MLP | weight | activation=tanh, batch_size=16, epochs=100, hidden_layers=[300, 128, 64] | 0.722 | 1 | False | 23 |
| MID_RS1_2 | LOGREG | weight | C=0.01 | 0.758 | 1 | False | 35 |
| MID_RS1_2 | RF | weight | max_depth=20, max_leaf_nodes=30, min_samples_leaf=5, min_samples_split=10, n_estimators=100 | 0.780 | 9 | True | 35 |
| MID_RS1_2 | XGB | smote | learning_rate=0.01, max_depth=3, n_estimators=200, subsample=0.9 | 0.754 | 1 | False | 35 |
| MID_RS1_2 | MLP | weight | activation=tanh, batch_size=32, epochs=100, hidden_layers=[64] | 0.743 | 1 | False | 35 |
| MID_RS1_3 | LOGREG | smote | C=0.1 | 0.825 | 1 | False | 38 |
| MID_RS1_3 | RF | weight | max_depth=20, max_leaf_nodes=25, min_samples_leaf=1, min_samples_split=2, n_estimators=200 | 0.842 | 3 | True | 38 |
| MID_RS1_3 | XGB | weight | learning_rate=0.1, max_depth=5, n_estimators=200, subsample=1.0 | 0.857 | 1 | False | 38 |
| MID_RS1_3 | MLP | weight | activation=tanh, batch_size=32, epochs=100, hidden_layers=[64] | 0.793 | 1 | False | 38 |
| MID_RS1_5 | LOGREG | weight | C=0.01 | 0.890 | 1 | False | 39 |
| MID_RS1_5 | RF | weight | max_depth=10, max_leaf_nodes=30, min_samples_leaf=2, min_samples_split=10, n_estimators=500 | 0.925 | 1 | False | 39 |
| MID_RS1_5 | XGB | weight | learning_rate=0.4, max_depth=5, n_estimators=100, subsample=0.8 | 0.912 | 1 | False | 39 |
| MID_RS1_5 | MLP | weight | activation=relu, batch_size=32, epochs=100, hidden_layers=[128, 64] | 0.909 | 1 | False | 39 |
| FWD_RS1 | LOGREG | weight | C=0.01 | 0.770 | 1 | False | 29 |
| FWD_RS1 | RF | smote | max_depth=10, max_leaf_nodes=30, min_samples_leaf=1, min_samples_split=2, n_estimators=100 | 0.797 | 1 | False | 29 |
| FWD_RS1 | XGB | smote | learning_rate=0.1, max_depth=5, n_estimators=100, subsample=1.0 | 0.803 | 1 | False | 29 |
| FWD_RS1 | MLP | weight | activation=tanh, batch_size=16, epochs=100, hidden_layers=[300, 128, 64] | 0.758 | 1 | False | 29 |
| FWD_RS1_2 | LOGREG | smote | C=0.01 | 0.773 | 1 | False | 33 |
| FWD_RS1_2 | RF | smote | max_depth=20, max_leaf_nodes=30, min_samples_leaf=5, min_samples_split=10, n_estimators=100 | 0.754 | 9 | True | 33 |
| FWD_RS1_2 | XGB | smote | learning_rate=0.01, max_depth=6, n_estimators=200, subsample=1.0 | 0.816 | 1 | False | 33 |
| FWD_RS1_2 | MLP | smote | activation=relu, batch_size=16, epochs=100, hidden_layers=[300, 128, 64] | 0.756 | 1 | False | 33 |
| FWD_RS1_3 | LOGREG | smote | C=0.01 | 0.824 | 1 | False | 35 |
| FWD_RS1_3 | RF | weight | max_depth=10, max_leaf_nodes=30, min_samples_leaf=1, min_samples_split=10, n_estimators=100 | 0.863 | 1 | False | 35 |
| FWD_RS1_3 | XGB | weight | learning_rate=0.4, max_depth=6, n_estimators=100, subsample=0.8 | 0.842 | 1 | False | 35 |
| FWD_RS1_3 | MLP | weight | activation=relu, batch_size=64, epochs=100, hidden_layers=[300, 128, 64] | 0.871 | 1 | False | 35 |
| FWD_RS1_5 | LOGREG | smote | C=10 | 0.838 | 1 | False | 36 |
| FWD_RS1_5 | RF | weight | max_depth=20, max_leaf_nodes=25, min_samples_leaf=1, min_samples_split=5, n_estimators=200 | 0.877 | 3 | True | 36 |
| FWD_RS1_5 | XGB | weight | learning_rate=0.1, max_depth=3, n_estimators=100, subsample=0.9 | 0.868 | 1 | False | 36 |
| FWD_RS1_5 | MLP | smote | activation=tanh, batch_size=16, epochs=100, hidden_layers=[128, 64] | 0.840 | 1 | False | 36 |

Source: `P18/e10_final_models/final_configurations.csv` ("Inner val. macro AUC" is the tuning score on the final inner-validation split, not a TEST value).

**Imbalance arm chosen by the final models:**

| Algorithm | smote | weight |
|---|---|---|
| LOGREG | 7 | 9 |
| RF | 4 | 12 |
| XGB | 7 | 9 |
| MLP | 5 | 11 |

**Imbalance arm chosen by the 608 outer-fold winners (E08):**

| Algorithm | smote | weight |
|---|---|---|
| LOGREG | 67 | 85 |
| RF | 36 | 116 |
| XGB | 59 | 93 |
| MLP | 63 | 89 |

The weighting arm wins more often than SMOTE for every algorithm: 41/64 final models and 383/608 fold winners.

**Hyperparameter distribution of the 16 final models per algorithm:**

| Algorithm | Hyperparameter | Final-model values (count of 16) |
|---|---|---|
| LOGREG | C | 0.01: 9; 10: 5; 1: 1; 0.1: 1 |
| RF | max_depth | 10: 12; 20: 4 |
| RF | max_leaf_nodes | 30: 8; 10: 4; 20: 2; 25: 2 |
| RF | min_samples_leaf | 1: 7; 5: 5; 2: 4 |
| RF | min_samples_split | 10: 10; 2: 4; 5: 2 |
| RF | n_estimators | 100: 7; 200: 6; 300: 2; 500: 1 |
| XGB | learning_rate | 0.01: 6; 0.1: 5; 0.3: 3; 0.4: 2 |
| XGB | max_depth | 6: 7; 5: 4; 3: 4; 4: 1 |
| XGB | n_estimators | 100: 7; 200: 4; 400: 3; 300: 1; 500: 1 |
| XGB | subsample | 1.0: 7; 0.9: 6; 0.8: 3 |
| MLP | activation | tanh: 9; relu: 7 |
| MLP | batch_size | 16: 8; 32: 6; 64: 2 |
| MLP | epochs | 100: 16 |
| MLP | hidden_layers | [300, 128, 64]: 6; [128, 64]: 5; [128]: 2; [64]: 2; [300, 128]: 1 |

Source: `P18/e10_final_models/final_configurations.csv`, `P09/e08_outer_cv/fold_winners.csv`.

---

## 13. Primary predictive results

**Metric hierarchy (PLAN §14).**
- **Co-primary:** macro ROC AUC (OvR) and macro average precision (AP), used for algorithm comparison and H1/H3.
- **Secondary:** macro F1, precision and recall, plus per-class values.
- **Descriptive only:** accuracy.
- AP is `average_precision_score`; it is the operational form of "PR AUC", with no equivalence claim.
- Per-class AUCs come from the single multiclass model.
- No calibration is applied, and no threshold search is done: predicted labels are the argmax of the probabilities.
- **Confidence intervals were not computed by the frozen protocol.** CV variability is reported as SD over outer folds; TEST values are point estimates on the 421-player holdout.

### 13.1 Cross-validation (model-selection evidence; E09) — mean ± SD over outer folds (K = 8 for GK, 10 otherwise)

| Dataset | Alg. | K | Macro ROC AUC | Macro AP | Macro F1 | Macro P | Macro R | Accuracy |
|---|---|---|---|---|---|---|---|---|
| GK_RS1 | LOGREG | 8 | 0.606 ± 0.164 | 0.533 ± 0.155 | 0.413 ± 0.194 | 0.426 ± 0.195 | 0.414 ± 0.204 | 0.562 ± 0.160 |
| GK_RS1 | RF | 8 | 0.514 ± 0.164 | 0.452 ± 0.088 | 0.370 ± 0.102 | 0.405 ± 0.136 | 0.376 ± 0.103 | 0.600 ± 0.154 |
| GK_RS1 | XGB | 8 | 0.507 ± 0.115 | 0.440 ± 0.086 | 0.369 ± 0.079 | 0.393 ± 0.101 | 0.367 ± 0.079 | 0.573 ± 0.141 |
| GK_RS1 | MLP | 8 | 0.600 ± 0.151 | 0.531 ± 0.158 | 0.434 ± 0.169 | 0.441 ± 0.164 | 0.430 ± 0.176 | 0.591 ± 0.109 |
| GK_RS1_2 | LOGREG | 8 | 0.632 ± 0.226 | 0.571 ± 0.205 | 0.436 ± 0.166 | 0.434 ± 0.161 | 0.490 ± 0.216 | 0.592 ± 0.105 |
| GK_RS1_2 | RF | 8 | 0.660 ± 0.159 | 0.572 ± 0.194 | 0.328 ± 0.083 | 0.331 ± 0.134 | 0.361 ± 0.065 | 0.621 ± 0.069 |
| GK_RS1_2 | XGB | 8 | 0.614 ± 0.154 | 0.542 ± 0.177 | 0.433 ± 0.186 | 0.444 ± 0.214 | 0.444 ± 0.174 | 0.638 ± 0.153 |
| GK_RS1_2 | MLP | 8 | 0.636 ± 0.201 | 0.572 ± 0.211 | 0.423 ± 0.212 | 0.410 ± 0.202 | 0.457 ± 0.248 | 0.613 ± 0.154 |
| GK_RS1_3 | LOGREG | 8 | 0.727 ± 0.146 | 0.630 ± 0.124 | 0.516 ± 0.093 | 0.519 ± 0.087 | 0.539 ± 0.129 | 0.724 ± 0.088 |
| GK_RS1_3 | RF | 8 | 0.728 ± 0.142 | 0.646 ± 0.155 | 0.492 ± 0.071 | 0.500 ± 0.074 | 0.505 ± 0.062 | 0.779 ± 0.065 |
| GK_RS1_3 | XGB | 8 | 0.720 ± 0.177 | 0.617 ± 0.128 | 0.460 ± 0.059 | 0.478 ± 0.051 | 0.455 ± 0.068 | 0.694 ± 0.097 |
| GK_RS1_3 | MLP | 8 | 0.754 ± 0.169 | 0.659 ± 0.158 | 0.491 ± 0.103 | 0.533 ± 0.132 | 0.497 ± 0.138 | 0.689 ± 0.148 |
| GK_RS1_5 | LOGREG | 8 | 0.838 ± 0.147 | 0.720 ± 0.200 | 0.595 ± 0.207 | 0.598 ± 0.214 | 0.636 ± 0.227 | 0.780 ± 0.141 |
| GK_RS1_5 | RF | 8 | 0.880 ± 0.095 | 0.776 ± 0.173 | 0.588 ± 0.151 | 0.580 ± 0.149 | 0.615 ± 0.167 | 0.788 ± 0.088 |
| GK_RS1_5 | XGB | 8 | 0.894 ± 0.103 | 0.780 ± 0.195 | 0.677 ± 0.212 | 0.679 ± 0.230 | 0.699 ± 0.210 | 0.808 ± 0.119 |
| GK_RS1_5 | MLP | 8 | 0.869 ± 0.174 | 0.787 ± 0.212 | 0.596 ± 0.210 | 0.599 ± 0.220 | 0.631 ± 0.231 | 0.780 ± 0.118 |
| DEF_RS1 | LOGREG | 10 | 0.733 ± 0.078 | 0.491 ± 0.105 | 0.417 ± 0.071 | 0.419 ± 0.051 | 0.512 ± 0.115 | 0.638 ± 0.054 |
| DEF_RS1 | RF | 10 | 0.726 ± 0.078 | 0.474 ± 0.067 | 0.401 ± 0.072 | 0.431 ± 0.117 | 0.405 ± 0.078 | 0.765 ± 0.076 |
| DEF_RS1 | XGB | 10 | 0.716 ± 0.080 | 0.471 ± 0.073 | 0.408 ± 0.081 | 0.445 ± 0.119 | 0.408 ± 0.086 | 0.777 ± 0.060 |
| DEF_RS1 | MLP | 10 | 0.707 ± 0.045 | 0.447 ± 0.037 | 0.386 ± 0.057 | 0.390 ± 0.064 | 0.389 ± 0.053 | 0.756 ± 0.063 |
| DEF_RS1_2 | LOGREG | 10 | 0.790 ± 0.037 | 0.516 ± 0.054 | 0.459 ± 0.056 | 0.454 ± 0.054 | 0.589 ± 0.108 | 0.681 ± 0.041 |
| DEF_RS1_2 | RF | 10 | 0.767 ± 0.097 | 0.545 ± 0.124 | 0.461 ± 0.093 | 0.472 ± 0.075 | 0.472 ± 0.126 | 0.832 ± 0.041 |
| DEF_RS1_2 | XGB | 10 | 0.789 ± 0.068 | 0.552 ± 0.122 | 0.493 ± 0.112 | 0.527 ± 0.124 | 0.488 ± 0.129 | 0.840 ± 0.031 |
| DEF_RS1_2 | MLP | 10 | 0.807 ± 0.048 | 0.579 ± 0.116 | 0.456 ± 0.136 | 0.458 ± 0.136 | 0.473 ± 0.158 | 0.802 ± 0.040 |
| DEF_RS1_3 | LOGREG | 10 | 0.805 ± 0.038 | 0.520 ± 0.055 | 0.476 ± 0.077 | 0.464 ± 0.062 | 0.551 ± 0.117 | 0.727 ± 0.050 |
| DEF_RS1_3 | RF | 10 | 0.813 ± 0.092 | 0.579 ± 0.106 | 0.441 ± 0.064 | 0.448 ± 0.061 | 0.442 ± 0.070 | 0.844 ± 0.035 |
| DEF_RS1_3 | XGB | 10 | 0.826 ± 0.074 | 0.563 ± 0.105 | 0.429 ± 0.094 | 0.460 ± 0.091 | 0.427 ± 0.099 | 0.820 ± 0.026 |
| DEF_RS1_3 | MLP | 10 | 0.786 ± 0.076 | 0.531 ± 0.088 | 0.451 ± 0.093 | 0.461 ± 0.087 | 0.465 ± 0.116 | 0.805 ± 0.048 |
| DEF_RS1_5 | LOGREG | 10 | 0.854 ± 0.048 | 0.613 ± 0.100 | 0.537 ± 0.094 | 0.507 ± 0.070 | 0.647 ± 0.162 | 0.767 ± 0.043 |
| DEF_RS1_5 | RF | 10 | 0.882 ± 0.039 | 0.666 ± 0.131 | 0.558 ± 0.128 | 0.564 ± 0.140 | 0.596 ± 0.175 | 0.838 ± 0.024 |
| DEF_RS1_5 | XGB | 10 | 0.861 ± 0.060 | 0.646 ± 0.100 | 0.575 ± 0.131 | 0.587 ± 0.146 | 0.594 ± 0.156 | 0.843 ± 0.030 |
| DEF_RS1_5 | MLP | 10 | 0.849 ± 0.069 | 0.600 ± 0.100 | 0.522 ± 0.132 | 0.523 ± 0.144 | 0.534 ± 0.149 | 0.820 ± 0.050 |
| MID_RS1 | LOGREG | 10 | 0.653 ± 0.087 | 0.451 ± 0.033 | 0.373 ± 0.051 | 0.408 ± 0.040 | 0.367 ± 0.090 | 0.589 ± 0.049 |
| MID_RS1 | RF | 10 | 0.670 ± 0.096 | 0.483 ± 0.072 | 0.393 ± 0.063 | 0.397 ± 0.072 | 0.413 ± 0.076 | 0.763 ± 0.032 |
| MID_RS1 | XGB | 10 | 0.688 ± 0.113 | 0.482 ± 0.082 | 0.407 ± 0.060 | 0.416 ± 0.070 | 0.419 ± 0.068 | 0.732 ± 0.078 |
| MID_RS1 | MLP | 10 | 0.665 ± 0.072 | 0.470 ± 0.033 | 0.422 ± 0.031 | 0.426 ± 0.026 | 0.434 ± 0.036 | 0.736 ± 0.064 |
| MID_RS1_2 | LOGREG | 10 | 0.769 ± 0.056 | 0.506 ± 0.082 | 0.439 ± 0.082 | 0.450 ± 0.067 | 0.484 ± 0.117 | 0.669 ± 0.075 |
| MID_RS1_2 | RF | 10 | 0.777 ± 0.055 | 0.521 ± 0.063 | 0.407 ± 0.057 | 0.403 ± 0.059 | 0.428 ± 0.066 | 0.744 ± 0.043 |
| MID_RS1_2 | XGB | 10 | 0.777 ± 0.058 | 0.559 ± 0.095 | 0.426 ± 0.077 | 0.432 ± 0.073 | 0.433 ± 0.082 | 0.770 ± 0.066 |
| MID_RS1_2 | MLP | 10 | 0.773 ± 0.059 | 0.525 ± 0.064 | 0.439 ± 0.075 | 0.444 ± 0.079 | 0.447 ± 0.082 | 0.759 ± 0.037 |
| MID_RS1_3 | LOGREG | 10 | 0.788 ± 0.037 | 0.521 ± 0.066 | 0.444 ± 0.058 | 0.448 ± 0.049 | 0.493 ± 0.097 | 0.697 ± 0.029 |
| MID_RS1_3 | RF | 10 | 0.806 ± 0.064 | 0.553 ± 0.062 | 0.438 ± 0.043 | 0.437 ± 0.046 | 0.451 ± 0.041 | 0.775 ± 0.056 |
| MID_RS1_3 | XGB | 10 | 0.801 ± 0.052 | 0.536 ± 0.028 | 0.454 ± 0.025 | 0.458 ± 0.034 | 0.460 ± 0.039 | 0.790 ± 0.053 |
| MID_RS1_3 | MLP | 10 | 0.781 ± 0.050 | 0.542 ± 0.071 | 0.459 ± 0.086 | 0.463 ± 0.083 | 0.461 ± 0.088 | 0.775 ± 0.063 |
| MID_RS1_5 | LOGREG | 10 | 0.856 ± 0.056 | 0.581 ± 0.120 | 0.504 ± 0.100 | 0.500 ± 0.081 | 0.546 ± 0.145 | 0.756 ± 0.078 |
| MID_RS1_5 | RF | 10 | 0.893 ± 0.048 | 0.642 ± 0.104 | 0.489 ± 0.038 | 0.485 ± 0.035 | 0.507 ± 0.056 | 0.832 ± 0.028 |
| MID_RS1_5 | XGB | 10 | 0.874 ± 0.033 | 0.610 ± 0.071 | 0.543 ± 0.110 | 0.549 ± 0.137 | 0.558 ± 0.124 | 0.821 ± 0.039 |
| MID_RS1_5 | MLP | 10 | 0.853 ± 0.059 | 0.572 ± 0.074 | 0.480 ± 0.059 | 0.480 ± 0.051 | 0.485 ± 0.071 | 0.823 ± 0.049 |
| FWD_RS1 | LOGREG | 10 | 0.715 ± 0.110 | 0.587 ± 0.141 | 0.457 ± 0.100 | 0.451 ± 0.074 | 0.525 ± 0.166 | 0.623 ± 0.070 |
| FWD_RS1 | RF | 10 | 0.742 ± 0.081 | 0.638 ± 0.141 | 0.469 ± 0.139 | 0.505 ± 0.185 | 0.474 ± 0.145 | 0.740 ± 0.027 |
| FWD_RS1 | XGB | 10 | 0.720 ± 0.089 | 0.567 ± 0.130 | 0.476 ± 0.174 | 0.496 ± 0.202 | 0.486 ± 0.176 | 0.719 ± 0.051 |
| FWD_RS1 | MLP | 10 | 0.709 ± 0.104 | 0.568 ± 0.137 | 0.504 ± 0.171 | 0.508 ± 0.171 | 0.532 ± 0.199 | 0.681 ± 0.063 |
| FWD_RS1_2 | LOGREG | 10 | 0.765 ± 0.075 | 0.620 ± 0.153 | 0.507 ± 0.089 | 0.493 ± 0.070 | 0.607 ± 0.161 | 0.661 ± 0.054 |
| FWD_RS1_2 | RF | 10 | 0.758 ± 0.104 | 0.617 ± 0.145 | 0.509 ± 0.133 | 0.503 ± 0.115 | 0.548 ± 0.182 | 0.724 ± 0.078 |
| FWD_RS1_2 | XGB | 10 | 0.728 ± 0.117 | 0.587 ± 0.123 | 0.515 ± 0.139 | 0.524 ± 0.147 | 0.532 ± 0.158 | 0.698 ± 0.082 |
| FWD_RS1_2 | MLP | 10 | 0.723 ± 0.097 | 0.573 ± 0.149 | 0.427 ± 0.096 | 0.432 ± 0.100 | 0.438 ± 0.124 | 0.653 ± 0.067 |
| FWD_RS1_3 | LOGREG | 10 | 0.770 ± 0.070 | 0.587 ± 0.122 | 0.472 ± 0.093 | 0.465 ± 0.068 | 0.555 ± 0.148 | 0.644 ± 0.063 |
| FWD_RS1_3 | RF | 10 | 0.823 ± 0.084 | 0.649 ± 0.134 | 0.508 ± 0.127 | 0.507 ± 0.119 | 0.540 ± 0.147 | 0.747 ± 0.057 |
| FWD_RS1_3 | XGB | 10 | 0.799 ± 0.079 | 0.595 ± 0.119 | 0.521 ± 0.095 | 0.520 ± 0.090 | 0.546 ± 0.120 | 0.740 ± 0.047 |
| FWD_RS1_3 | MLP | 10 | 0.748 ± 0.060 | 0.536 ± 0.098 | 0.446 ± 0.125 | 0.437 ± 0.108 | 0.470 ± 0.164 | 0.695 ± 0.069 |
| FWD_RS1_5 | LOGREG | 10 | 0.842 ± 0.049 | 0.667 ± 0.112 | 0.528 ± 0.077 | 0.512 ± 0.061 | 0.603 ± 0.136 | 0.739 ± 0.057 |
| FWD_RS1_5 | RF | 10 | 0.879 ± 0.043 | 0.713 ± 0.101 | 0.563 ± 0.098 | 0.580 ± 0.113 | 0.558 ± 0.092 | 0.832 ± 0.038 |
| FWD_RS1_5 | XGB | 10 | 0.869 ± 0.046 | 0.708 ± 0.083 | 0.557 ± 0.101 | 0.551 ± 0.092 | 0.575 ± 0.121 | 0.804 ± 0.042 |
| FWD_RS1_5 | MLP | 10 | 0.818 ± 0.068 | 0.622 ± 0.126 | 0.573 ± 0.133 | 0.564 ± 0.141 | 0.612 ± 0.151 | 0.779 ± 0.071 |

Source: `P09/e09_cv_results/TABLE_C_cv_performance.csv` (SD with ddof = 1). The undefined-metric register is empty (0 NaN folds), and the macro cross-check agrees at 1e-12 (320/320).

**CV per-class means:**

| Dataset | Alg. | AUC Reg | AUC Eli | AUC Sup | AP Reg | AP Eli | AP Sup | F1 Reg | F1 Eli | F1 Sup | Rec Sup |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GK_RS1 | LOGREG | 0.658 | 0.663 | 0.498 | 0.802 | 0.532 | 0.265 | 0.698 | 0.414 | 0.125 | 0.125 |
| GK_RS1 | RF | 0.634 | 0.555 | 0.353 | 0.775 | 0.450 | 0.132 | 0.737 | 0.373 | 0.000 | 0.000 |
| GK_RS1 | XGB | 0.572 | 0.511 | 0.438 | 0.727 | 0.441 | 0.151 | 0.722 | 0.385 | 0.000 | 0.000 |
| GK_RS1 | MLP | 0.670 | 0.635 | 0.494 | 0.799 | 0.537 | 0.257 | 0.721 | 0.456 | 0.125 | 0.125 |
| GK_RS1_2 | LOGREG | 0.735 | 0.618 | 0.542 | 0.834 | 0.490 | 0.388 | 0.735 | 0.377 | 0.196 | 0.375 |
| GK_RS1_2 | RF | 0.702 | 0.599 | 0.680 | 0.815 | 0.426 | 0.475 | 0.760 | 0.225 | 0.000 | 0.000 |
| GK_RS1_2 | XGB | 0.662 | 0.594 | 0.586 | 0.806 | 0.452 | 0.368 | 0.762 | 0.412 | 0.125 | 0.125 |
| GK_RS1_2 | MLP | 0.712 | 0.665 | 0.531 | 0.840 | 0.524 | 0.353 | 0.755 | 0.347 | 0.167 | 0.250 |
| GK_RS1_3 | LOGREG | 0.848 | 0.802 | 0.531 | 0.911 | 0.689 | 0.290 | 0.842 | 0.645 | 0.062 | 0.125 |
| GK_RS1_3 | RF | 0.862 | 0.827 | 0.494 | 0.908 | 0.693 | 0.337 | 0.877 | 0.600 | 0.000 | 0.000 |
| GK_RS1_3 | XGB | 0.856 | 0.816 | 0.488 | 0.910 | 0.709 | 0.233 | 0.854 | 0.527 | 0.000 | 0.000 |
| GK_RS1_3 | MLP | 0.828 | 0.851 | 0.582 | 0.899 | 0.764 | 0.313 | 0.808 | 0.604 | 0.062 | 0.125 |
| GK_RS1_5 | LOGREG | 0.946 | 0.820 | 0.748 | 0.975 | 0.681 | 0.504 | 0.900 | 0.615 | 0.271 | 0.375 |
| GK_RS1_5 | RF | 0.920 | 0.875 | 0.844 | 0.962 | 0.735 | 0.633 | 0.872 | 0.684 | 0.208 | 0.250 |
| GK_RS1_5 | XGB | 0.937 | 0.880 | 0.865 | 0.972 | 0.731 | 0.635 | 0.884 | 0.690 | 0.458 | 0.500 |
| GK_RS1_5 | MLP | 0.947 | 0.863 | 0.796 | 0.976 | 0.778 | 0.608 | 0.910 | 0.587 | 0.292 | 0.375 |
| DEF_RS1 | LOGREG | 0.769 | 0.657 | 0.773 | 0.937 | 0.296 | 0.239 | 0.780 | 0.294 | 0.179 | 0.450 |
| DEF_RS1 | RF | 0.764 | 0.705 | 0.709 | 0.936 | 0.376 | 0.110 | 0.870 | 0.293 | 0.040 | 0.050 |
| DEF_RS1 | XGB | 0.734 | 0.686 | 0.727 | 0.928 | 0.330 | 0.155 | 0.879 | 0.250 | 0.095 | 0.100 |
| DEF_RS1 | MLP | 0.716 | 0.675 | 0.731 | 0.913 | 0.308 | 0.122 | 0.866 | 0.293 | 0.000 | 0.000 |
| DEF_RS1_2 | LOGREG | 0.800 | 0.688 | 0.882 | 0.949 | 0.352 | 0.248 | 0.808 | 0.343 | 0.228 | 0.550 |
| DEF_RS1_2 | RF | 0.803 | 0.739 | 0.758 | 0.947 | 0.401 | 0.288 | 0.913 | 0.403 | 0.067 | 0.100 |
| DEF_RS1_2 | XGB | 0.780 | 0.739 | 0.849 | 0.939 | 0.438 | 0.279 | 0.914 | 0.380 | 0.183 | 0.200 |
| DEF_RS1_2 | MLP | 0.784 | 0.737 | 0.901 | 0.944 | 0.384 | 0.408 | 0.896 | 0.321 | 0.150 | 0.200 |
| DEF_RS1_3 | LOGREG | 0.829 | 0.737 | 0.850 | 0.959 | 0.382 | 0.218 | 0.841 | 0.415 | 0.171 | 0.300 |
| DEF_RS1_3 | RF | 0.836 | 0.801 | 0.801 | 0.961 | 0.442 | 0.335 | 0.921 | 0.401 | 0.000 | 0.000 |
| DEF_RS1_3 | XGB | 0.829 | 0.783 | 0.865 | 0.959 | 0.431 | 0.297 | 0.908 | 0.330 | 0.050 | 0.050 |
| DEF_RS1_3 | MLP | 0.774 | 0.742 | 0.841 | 0.932 | 0.395 | 0.266 | 0.896 | 0.376 | 0.080 | 0.100 |
| DEF_RS1_5 | LOGREG | 0.862 | 0.764 | 0.934 | 0.963 | 0.430 | 0.446 | 0.874 | 0.437 | 0.298 | 0.550 |
| DEF_RS1_5 | RF | 0.879 | 0.832 | 0.935 | 0.969 | 0.505 | 0.522 | 0.914 | 0.510 | 0.250 | 0.300 |
| DEF_RS1_5 | XGB | 0.857 | 0.811 | 0.916 | 0.959 | 0.521 | 0.457 | 0.919 | 0.490 | 0.317 | 0.350 |
| DEF_RS1_5 | MLP | 0.849 | 0.803 | 0.895 | 0.960 | 0.492 | 0.346 | 0.906 | 0.435 | 0.223 | 0.250 |
| MID_RS1 | LOGREG | 0.777 | 0.702 | 0.480 | 0.932 | 0.353 | 0.067 | 0.759 | 0.345 | 0.014 | 0.050 |
| MID_RS1 | RF | 0.760 | 0.726 | 0.525 | 0.925 | 0.378 | 0.145 | 0.863 | 0.316 | 0.000 | 0.000 |
| MID_RS1 | XGB | 0.741 | 0.697 | 0.627 | 0.916 | 0.384 | 0.146 | 0.846 | 0.327 | 0.047 | 0.100 |
| MID_RS1 | MLP | 0.760 | 0.736 | 0.498 | 0.919 | 0.418 | 0.074 | 0.844 | 0.424 | 0.000 | 0.000 |
| MID_RS1_2 | LOGREG | 0.819 | 0.727 | 0.762 | 0.949 | 0.378 | 0.192 | 0.810 | 0.420 | 0.087 | 0.200 |
| MID_RS1_2 | RF | 0.810 | 0.742 | 0.778 | 0.943 | 0.400 | 0.218 | 0.857 | 0.340 | 0.025 | 0.050 |
| MID_RS1_2 | XGB | 0.790 | 0.729 | 0.811 | 0.932 | 0.401 | 0.343 | 0.874 | 0.355 | 0.050 | 0.050 |
| MID_RS1_2 | MLP | 0.801 | 0.778 | 0.741 | 0.939 | 0.430 | 0.207 | 0.867 | 0.375 | 0.075 | 0.100 |
| MID_RS1_3 | LOGREG | 0.847 | 0.756 | 0.762 | 0.953 | 0.409 | 0.201 | 0.842 | 0.390 | 0.101 | 0.250 |
| MID_RS1_3 | RF | 0.861 | 0.802 | 0.755 | 0.960 | 0.502 | 0.197 | 0.879 | 0.436 | 0.000 | 0.000 |
| MID_RS1_3 | XGB | 0.844 | 0.790 | 0.770 | 0.952 | 0.475 | 0.181 | 0.896 | 0.428 | 0.040 | 0.050 |
| MID_RS1_3 | MLP | 0.829 | 0.772 | 0.743 | 0.945 | 0.467 | 0.213 | 0.885 | 0.402 | 0.090 | 0.100 |
| MID_RS1_5 | LOGREG | 0.913 | 0.813 | 0.843 | 0.977 | 0.489 | 0.277 | 0.882 | 0.501 | 0.130 | 0.250 |
| MID_RS1_5 | RF | 0.924 | 0.880 | 0.876 | 0.978 | 0.617 | 0.330 | 0.915 | 0.554 | 0.000 | 0.000 |
| MID_RS1_5 | XGB | 0.916 | 0.853 | 0.853 | 0.977 | 0.566 | 0.287 | 0.914 | 0.531 | 0.183 | 0.200 |
| MID_RS1_5 | MLP | 0.908 | 0.865 | 0.785 | 0.973 | 0.548 | 0.195 | 0.918 | 0.521 | 0.000 | 0.000 |
| FWD_RS1 | LOGREG | 0.716 | 0.634 | 0.795 | 0.881 | 0.413 | 0.467 | 0.750 | 0.407 | 0.214 | 0.400 |
| FWD_RS1 | RF | 0.722 | 0.640 | 0.864 | 0.881 | 0.421 | 0.613 | 0.850 | 0.255 | 0.300 | 0.300 |
| FWD_RS1 | XGB | 0.687 | 0.618 | 0.855 | 0.869 | 0.358 | 0.475 | 0.837 | 0.258 | 0.333 | 0.350 |
| FWD_RS1 | MLP | 0.693 | 0.601 | 0.834 | 0.876 | 0.365 | 0.462 | 0.801 | 0.328 | 0.383 | 0.450 |
| FWD_RS1_2 | LOGREG | 0.769 | 0.662 | 0.864 | 0.899 | 0.411 | 0.548 | 0.777 | 0.441 | 0.304 | 0.600 |
| FWD_RS1_2 | RF | 0.748 | 0.703 | 0.821 | 0.877 | 0.469 | 0.506 | 0.826 | 0.456 | 0.247 | 0.350 |
| FWD_RS1_2 | XGB | 0.723 | 0.655 | 0.806 | 0.866 | 0.436 | 0.458 | 0.809 | 0.436 | 0.300 | 0.350 |
| FWD_RS1_2 | MLP | 0.713 | 0.650 | 0.808 | 0.875 | 0.389 | 0.454 | 0.778 | 0.319 | 0.183 | 0.200 |
| FWD_RS1_3 | LOGREG | 0.787 | 0.680 | 0.844 | 0.915 | 0.422 | 0.423 | 0.758 | 0.424 | 0.235 | 0.450 |
| FWD_RS1_3 | RF | 0.796 | 0.735 | 0.938 | 0.914 | 0.474 | 0.559 | 0.849 | 0.458 | 0.217 | 0.300 |
| FWD_RS1_3 | XGB | 0.791 | 0.718 | 0.886 | 0.913 | 0.465 | 0.407 | 0.845 | 0.485 | 0.233 | 0.300 |
| FWD_RS1_3 | MLP | 0.752 | 0.674 | 0.818 | 0.896 | 0.401 | 0.312 | 0.822 | 0.382 | 0.133 | 0.200 |
| FWD_RS1_5 | LOGREG | 0.890 | 0.771 | 0.865 | 0.958 | 0.552 | 0.491 | 0.853 | 0.536 | 0.196 | 0.400 |
| FWD_RS1_5 | RF | 0.881 | 0.832 | 0.925 | 0.948 | 0.643 | 0.547 | 0.912 | 0.609 | 0.167 | 0.150 |
| FWD_RS1_5 | XGB | 0.871 | 0.819 | 0.916 | 0.945 | 0.645 | 0.534 | 0.897 | 0.568 | 0.207 | 0.250 |
| FWD_RS1_5 | MLP | 0.866 | 0.800 | 0.788 | 0.944 | 0.571 | 0.350 | 0.876 | 0.554 | 0.290 | 0.400 |

Source: `P09/e09_cv_results/TABLE_C_cv_performance.csv`.

**CV level summaries (derived means of the 16 cell means at each level):**

| Level | Key | Cells | Mean CV macro ROC AUC | Mean CV macro AP | Mean CV macro F1 |
|---|---|---|---|---|---|
| algorithm | LOGREG | 16 | 0.759 | 0.570 | 0.473 |
| algorithm | RF | 16 | 0.770 | 0.595 | 0.463 |
| algorithm | XGB | 16 | 0.761 | 0.578 | 0.484 |
| algorithm | MLP | 16 | 0.755 | 0.570 | 0.469 |
| position | GK | 16 | 0.699 | 0.614 | 0.476 |
| position | DEF | 16 | 0.794 | 0.550 | 0.467 |
| position | MID | 16 | 0.777 | 0.535 | 0.445 |
| position | FWD | 16 | 0.775 | 0.615 | 0.502 |
| horizon | RS1 | 16 | 0.667 | 0.505 | 0.419 |
| horizon | RS1_2 | 16 | 0.735 | 0.560 | 0.447 |
| horizon | RS1_3 | 16 | 0.780 | 0.579 | 0.469 |
| horizon | RS1_5 | 16 | 0.863 | 0.669 | 0.555 |

### 13.2 Sealed TEST performance (E10) — macro metrics, all 64 cells

| Dataset | Alg. | Macro ROC AUC | Macro AP | Macro F1 | Macro P | Macro R | Accuracy |
|---|---|---|---|---|---|---|---|
| GK_RS1 | LOGREG | 0.620 | 0.424 | 0.285 | 0.312 | 0.280 | 0.444 |
| GK_RS1 | RF | 0.752 | 0.640 | 0.610 | 0.742 | 0.558 | 0.704 |
| GK_RS1 | XGB | 0.719 | 0.602 | 0.534 | 0.638 | 0.492 | 0.630 |
| GK_RS1 | MLP | 0.638 | 0.546 | 0.425 | 0.407 | 0.455 | 0.556 |
| GK_RS1_2 | LOGREG | 0.553 | 0.408 | 0.373 | 0.366 | 0.384 | 0.593 |
| GK_RS1_2 | RF | 0.709 | 0.528 | 0.343 | 0.357 | 0.362 | 0.667 |
| GK_RS1_2 | XGB | 0.711 | 0.536 | 0.522 | 0.507 | 0.550 | 0.630 |
| GK_RS1_2 | MLP | 0.575 | 0.405 | 0.314 | 0.317 | 0.317 | 0.519 |
| GK_RS1_3 | LOGREG | 0.696 | 0.523 | 0.540 | 0.541 | 0.540 | 0.667 |
| GK_RS1_3 | RF | 0.817 | 0.592 | 0.424 | 0.410 | 0.439 | 0.704 |
| GK_RS1_3 | XGB | 0.807 | 0.641 | 0.591 | 0.596 | 0.587 | 0.704 |
| GK_RS1_3 | MLP | 0.749 | 0.532 | 0.587 | 0.587 | 0.587 | 0.704 |
| GK_RS1_5 | LOGREG | 0.757 | 0.531 | 0.437 | 0.455 | 0.421 | 0.667 |
| GK_RS1_5 | RF | 0.944 | 0.820 | 0.695 | 0.683 | 0.720 | 0.852 |
| GK_RS1_5 | XGB | 0.876 | 0.635 | 0.519 | 0.513 | 0.558 | 0.704 |
| GK_RS1_5 | MLP | 0.749 | 0.516 | 0.416 | 0.436 | 0.402 | 0.630 |
| DEF_RS1 | LOGREG | 0.760 | 0.433 | 0.436 | 0.444 | 0.572 | 0.644 |
| DEF_RS1 | RF | 0.702 | 0.422 | 0.397 | 0.400 | 0.398 | 0.719 |
| DEF_RS1 | XGB | 0.748 | 0.451 | 0.407 | 0.414 | 0.402 | 0.787 |
| DEF_RS1 | MLP | 0.754 | 0.437 | 0.431 | 0.426 | 0.439 | 0.750 |
| DEF_RS1_2 | LOGREG | 0.704 | 0.433 | 0.362 | 0.386 | 0.382 | 0.623 |
| DEF_RS1_2 | RF | 0.765 | 0.428 | 0.398 | 0.391 | 0.436 | 0.728 |
| DEF_RS1_2 | XGB | 0.730 | 0.427 | 0.407 | 0.410 | 0.405 | 0.802 |
| DEF_RS1_2 | MLP | 0.761 | 0.438 | 0.397 | 0.403 | 0.393 | 0.802 |
| DEF_RS1_3 | LOGREG | 0.791 | 0.488 | 0.489 | 0.469 | 0.678 | 0.696 |
| DEF_RS1_3 | RF | 0.822 | 0.488 | 0.408 | 0.405 | 0.410 | 0.801 |
| DEF_RS1_3 | XGB | 0.848 | 0.528 | 0.522 | 0.504 | 0.590 | 0.814 |
| DEF_RS1_3 | MLP | 0.819 | 0.556 | 0.525 | 0.500 | 0.585 | 0.801 |
| DEF_RS1_5 | LOGREG | 0.823 | 0.490 | 0.482 | 0.455 | 0.626 | 0.699 |
| DEF_RS1_5 | RF | 0.867 | 0.560 | 0.424 | 0.412 | 0.449 | 0.798 |
| DEF_RS1_5 | XGB | 0.847 | 0.520 | 0.415 | 0.426 | 0.409 | 0.834 |
| DEF_RS1_5 | MLP | 0.784 | 0.471 | 0.461 | 0.455 | 0.478 | 0.804 |
| MID_RS1 | LOGREG | 0.661 | 0.406 | 0.390 | 0.416 | 0.409 | 0.632 |
| MID_RS1 | RF | 0.647 | 0.406 | 0.364 | 0.364 | 0.369 | 0.743 |
| MID_RS1 | XGB | 0.697 | 0.416 | 0.335 | 0.342 | 0.334 | 0.713 |
| MID_RS1 | MLP | 0.727 | 0.452 | 0.385 | 0.386 | 0.386 | 0.757 |
| MID_RS1_2 | LOGREG | 0.738 | 0.443 | 0.410 | 0.406 | 0.512 | 0.629 |
| MID_RS1_2 | RF | 0.756 | 0.490 | 0.426 | 0.444 | 0.421 | 0.735 |
| MID_RS1_2 | XGB | 0.739 | 0.538 | 0.431 | 0.425 | 0.488 | 0.652 |
| MID_RS1_2 | MLP | 0.748 | 0.489 | 0.463 | 0.448 | 0.491 | 0.682 |
| MID_RS1_3 | LOGREG | 0.731 | 0.487 | 0.396 | 0.414 | 0.430 | 0.615 |
| MID_RS1_3 | RF | 0.795 | 0.460 | 0.415 | 0.409 | 0.422 | 0.738 |
| MID_RS1_3 | XGB | 0.801 | 0.475 | 0.411 | 0.418 | 0.407 | 0.746 |
| MID_RS1_3 | MLP | 0.780 | 0.562 | 0.429 | 0.426 | 0.455 | 0.692 |
| MID_RS1_5 | LOGREG | 0.882 | 0.576 | 0.601 | 0.586 | 0.730 | 0.792 |
| MID_RS1_5 | RF | 0.897 | 0.607 | 0.500 | 0.504 | 0.498 | 0.831 |
| MID_RS1_5 | XGB | 0.892 | 0.626 | 0.612 | 0.676 | 0.578 | 0.831 |
| MID_RS1_5 | MLP | 0.876 | 0.577 | 0.560 | 0.575 | 0.563 | 0.815 |
| FWD_RS1 | LOGREG | 0.790 | 0.557 | 0.489 | 0.462 | 0.686 | 0.622 |
| FWD_RS1 | RF | 0.733 | 0.485 | 0.525 | 0.497 | 0.592 | 0.704 |
| FWD_RS1 | XGB | 0.707 | 0.486 | 0.558 | 0.531 | 0.608 | 0.714 |
| FWD_RS1 | MLP | 0.759 | 0.602 | 0.454 | 0.444 | 0.477 | 0.684 |
| FWD_RS1_2 | LOGREG | 0.764 | 0.593 | 0.582 | 0.544 | 0.668 | 0.720 |
| FWD_RS1_2 | RF | 0.765 | 0.556 | 0.596 | 0.591 | 0.602 | 0.750 |
| FWD_RS1_2 | XGB | 0.829 | 0.519 | 0.410 | 0.404 | 0.417 | 0.720 |
| FWD_RS1_2 | MLP | 0.706 | 0.450 | 0.388 | 0.386 | 0.391 | 0.720 |
| FWD_RS1_3 | LOGREG | 0.809 | 0.617 | 0.548 | 0.523 | 0.593 | 0.718 |
| FWD_RS1_3 | RF | 0.847 | 0.603 | 0.568 | 0.603 | 0.547 | 0.786 |
| FWD_RS1_3 | XGB | 0.853 | 0.685 | 0.627 | 0.682 | 0.595 | 0.806 |
| FWD_RS1_3 | MLP | 0.736 | 0.477 | 0.403 | 0.403 | 0.405 | 0.748 |
| FWD_RS1_5 | LOGREG | 0.819 | 0.552 | 0.627 | 0.608 | 0.652 | 0.762 |
| FWD_RS1_5 | RF | 0.881 | 0.766 | 0.675 | 0.807 | 0.629 | 0.822 |
| FWD_RS1_5 | XGB | 0.886 | 0.801 | 0.741 | 0.735 | 0.750 | 0.812 |
| FWD_RS1_5 | MLP | 0.807 | 0.568 | 0.553 | 0.533 | 0.582 | 0.723 |

Source: `P18/e10_final_models/test_metrics_macro.csv`; also `FRZ/tables/` and `FRZ/results_long.csv` (scope = FINAL).

**TEST macro ROC AUC matrix:**

| Dataset | LOGREG | RF | XGB | MLP | Mean of 4 (derived) |
|---|---|---|---|---|---|
| GK_RS1 | 0.620 | 0.752 | 0.719 | 0.638 | 0.682 |
| GK_RS1_2 | 0.553 | 0.709 | 0.711 | 0.575 | 0.637 |
| GK_RS1_3 | 0.696 | 0.817 | 0.807 | 0.749 | 0.767 |
| GK_RS1_5 | 0.757 | 0.944 | 0.876 | 0.749 | 0.832 |
| DEF_RS1 | 0.760 | 0.702 | 0.748 | 0.754 | 0.741 |
| DEF_RS1_2 | 0.704 | 0.765 | 0.730 | 0.761 | 0.740 |
| DEF_RS1_3 | 0.791 | 0.822 | 0.848 | 0.819 | 0.820 |
| DEF_RS1_5 | 0.823 | 0.867 | 0.847 | 0.784 | 0.830 |
| MID_RS1 | 0.661 | 0.647 | 0.697 | 0.727 | 0.683 |
| MID_RS1_2 | 0.738 | 0.756 | 0.739 | 0.748 | 0.745 |
| MID_RS1_3 | 0.731 | 0.795 | 0.801 | 0.780 | 0.777 |
| MID_RS1_5 | 0.882 | 0.897 | 0.892 | 0.876 | 0.887 |
| FWD_RS1 | 0.790 | 0.733 | 0.707 | 0.759 | 0.747 |
| FWD_RS1_2 | 0.764 | 0.765 | 0.829 | 0.706 | 0.766 |
| FWD_RS1_3 | 0.809 | 0.847 | 0.853 | 0.736 | 0.811 |
| FWD_RS1_5 | 0.819 | 0.881 | 0.886 | 0.807 | 0.848 |

**TEST macro AP matrix.** The no-skill macro baseline is ≈ 0.333 for every dataset, because the macro mean of the three class prevalences is 1/3:

| Dataset | LOGREG | RF | XGB | MLP | Mean of 4 (derived) |
|---|---|---|---|---|---|
| GK_RS1 | 0.424 | 0.640 | 0.602 | 0.546 | 0.553 |
| GK_RS1_2 | 0.408 | 0.528 | 0.536 | 0.405 | 0.469 |
| GK_RS1_3 | 0.523 | 0.592 | 0.641 | 0.532 | 0.572 |
| GK_RS1_5 | 0.531 | 0.820 | 0.635 | 0.516 | 0.626 |
| DEF_RS1 | 0.433 | 0.422 | 0.451 | 0.437 | 0.436 |
| DEF_RS1_2 | 0.433 | 0.428 | 0.427 | 0.438 | 0.432 |
| DEF_RS1_3 | 0.488 | 0.488 | 0.528 | 0.556 | 0.515 |
| DEF_RS1_5 | 0.490 | 0.560 | 0.520 | 0.471 | 0.510 |
| MID_RS1 | 0.406 | 0.406 | 0.416 | 0.452 | 0.420 |
| MID_RS1_2 | 0.443 | 0.490 | 0.538 | 0.489 | 0.490 |
| MID_RS1_3 | 0.487 | 0.460 | 0.475 | 0.562 | 0.496 |
| MID_RS1_5 | 0.576 | 0.607 | 0.626 | 0.577 | 0.597 |
| FWD_RS1 | 0.557 | 0.485 | 0.486 | 0.602 | 0.533 |
| FWD_RS1_2 | 0.593 | 0.556 | 0.519 | 0.450 | 0.529 |
| FWD_RS1_3 | 0.617 | 0.603 | 0.685 | 0.477 | 0.595 |
| FWD_RS1_5 | 0.552 | 0.766 | 0.801 | 0.568 | 0.672 |

**TEST macro F1 matrix:**

| Dataset | LOGREG | RF | XGB | MLP | Mean of 4 (derived) |
|---|---|---|---|---|---|
| GK_RS1 | 0.285 | 0.610 | 0.534 | 0.425 | 0.464 |
| GK_RS1_2 | 0.373 | 0.343 | 0.522 | 0.314 | 0.388 |
| GK_RS1_3 | 0.540 | 0.424 | 0.591 | 0.587 | 0.535 |
| GK_RS1_5 | 0.437 | 0.695 | 0.519 | 0.416 | 0.517 |
| DEF_RS1 | 0.436 | 0.397 | 0.407 | 0.431 | 0.418 |
| DEF_RS1_2 | 0.362 | 0.398 | 0.407 | 0.397 | 0.391 |
| DEF_RS1_3 | 0.489 | 0.408 | 0.522 | 0.525 | 0.486 |
| DEF_RS1_5 | 0.482 | 0.424 | 0.415 | 0.461 | 0.446 |
| MID_RS1 | 0.390 | 0.364 | 0.335 | 0.385 | 0.369 |
| MID_RS1_2 | 0.410 | 0.426 | 0.431 | 0.463 | 0.432 |
| MID_RS1_3 | 0.396 | 0.415 | 0.411 | 0.429 | 0.413 |
| MID_RS1_5 | 0.601 | 0.500 | 0.612 | 0.560 | 0.568 |
| FWD_RS1 | 0.489 | 0.525 | 0.558 | 0.454 | 0.507 |
| FWD_RS1_2 | 0.582 | 0.596 | 0.410 | 0.388 | 0.494 |
| FWD_RS1_3 | 0.548 | 0.568 | 0.627 | 0.403 | 0.537 |
| FWD_RS1_5 | 0.627 | 0.675 | 0.741 | 0.553 | 0.649 |

Source: `P18/e10_final_models/test_metrics_macro.csv` (the "Mean of 4" column is derived).

**Per-class TEST summary across all 64 cells (derived means):**

| Class | Cells | Mean P | Mean R | Mean F1 | Mean ROC AUC | Mean AP | Cells with R = 0 |
|---|---|---|---|---|---|---|---|
| Regular | 64 | 0.859 | 0.830 | 0.842 | 0.789 | 0.914 | 0 |
| Elite | 64 | 0.364 | 0.368 | 0.359 | 0.690 | 0.378 | 0 |
| Superstar | 64 | 0.219 | 0.302 | 0.227 | 0.830 | 0.291 | 25 |

**Superstar class on TEST, by algorithm (derived means over 16 datasets):**

| Algorithm | Mean Superstar recall | Mean Superstar precision | Mean Superstar AUC | Mean Superstar AP | Cells with Superstar recall 0 |
|---|---|---|---|---|---|
| LOGREG | 0.459 | 0.180 | 0.787 | 0.224 | 4 |
| RF | 0.198 | 0.245 | 0.863 | 0.348 | 9 |
| XGB | 0.314 | 0.297 | 0.875 | 0.336 | 6 |
| MLP | 0.236 | 0.154 | 0.796 | 0.257 | 6 |

Source: `P18/e10_final_models/TABLE_D_test_performance.csv`. The full 192-row per-class table is in Appendix A.3, and the 64 confusion matrices are in Appendix A.4.

**Reading.**
- Ranking quality for Superstar is high (mean one-vs-rest AUC 0.830) but hard-label detection is weak (mean recall 0.302; recall 0 in 25 of 64 cells), because only 2–5 Superstars per dataset are in TEST.
- Elite is the hardest class to rank (mean AUC 0.690). Elite players are mostly predicted Regular (§21).
- LOGREG has the highest mean Superstar recall (0.459) with low precision (0.180), and it generates most of the Regular→Superstar false alarms (§21).

### 13.3 CV versus TEST (never mixed — shown side by side only for transparency)

| Dataset | Alg. | CV AUC | TEST AUC | Δ AUC (TEST−CV) | CV AP | TEST AP | Δ AP (TEST−CV) | CV F1 | TEST F1 |
|---|---|---|---|---|---|---|---|---|---|
| GK_RS1 | LOGREG | 0.606 | 0.620 | +0.014 | 0.533 | 0.424 | -0.109 | 0.413 | 0.285 |
| GK_RS1 | RF | 0.514 | 0.752 | +0.238 | 0.452 | 0.640 | +0.188 | 0.370 | 0.610 |
| GK_RS1 | XGB | 0.507 | 0.719 | +0.213 | 0.440 | 0.602 | +0.162 | 0.369 | 0.534 |
| GK_RS1 | MLP | 0.600 | 0.638 | +0.038 | 0.531 | 0.546 | +0.015 | 0.434 | 0.425 |
| GK_RS1_2 | LOGREG | 0.632 | 0.553 | -0.079 | 0.571 | 0.408 | -0.162 | 0.436 | 0.373 |
| GK_RS1_2 | RF | 0.660 | 0.709 | +0.048 | 0.572 | 0.528 | -0.044 | 0.328 | 0.343 |
| GK_RS1_2 | XGB | 0.614 | 0.711 | +0.098 | 0.542 | 0.536 | -0.006 | 0.433 | 0.522 |
| GK_RS1_2 | MLP | 0.636 | 0.575 | -0.061 | 0.572 | 0.405 | -0.167 | 0.423 | 0.314 |
| GK_RS1_3 | LOGREG | 0.727 | 0.696 | -0.031 | 0.630 | 0.523 | -0.107 | 0.516 | 0.540 |
| GK_RS1_3 | RF | 0.728 | 0.817 | +0.089 | 0.646 | 0.592 | -0.054 | 0.492 | 0.424 |
| GK_RS1_3 | XGB | 0.720 | 0.807 | +0.087 | 0.617 | 0.641 | +0.024 | 0.460 | 0.591 |
| GK_RS1_3 | MLP | 0.754 | 0.749 | -0.005 | 0.659 | 0.532 | -0.127 | 0.491 | 0.587 |
| GK_RS1_5 | LOGREG | 0.838 | 0.757 | -0.081 | 0.720 | 0.531 | -0.189 | 0.595 | 0.437 |
| GK_RS1_5 | RF | 0.880 | 0.944 | +0.065 | 0.776 | 0.820 | +0.044 | 0.588 | 0.695 |
| GK_RS1_5 | XGB | 0.894 | 0.876 | -0.018 | 0.780 | 0.635 | -0.145 | 0.677 | 0.519 |
| GK_RS1_5 | MLP | 0.869 | 0.749 | -0.119 | 0.787 | 0.516 | -0.271 | 0.596 | 0.416 |
| DEF_RS1 | LOGREG | 0.733 | 0.760 | +0.027 | 0.491 | 0.433 | -0.058 | 0.417 | 0.436 |
| DEF_RS1 | RF | 0.726 | 0.702 | -0.024 | 0.474 | 0.422 | -0.052 | 0.401 | 0.397 |
| DEF_RS1 | XGB | 0.716 | 0.748 | +0.032 | 0.471 | 0.451 | -0.020 | 0.408 | 0.407 |
| DEF_RS1 | MLP | 0.707 | 0.754 | +0.047 | 0.447 | 0.437 | -0.010 | 0.386 | 0.431 |
| DEF_RS1_2 | LOGREG | 0.790 | 0.704 | -0.086 | 0.516 | 0.433 | -0.083 | 0.459 | 0.362 |
| DEF_RS1_2 | RF | 0.767 | 0.765 | -0.002 | 0.545 | 0.428 | -0.118 | 0.461 | 0.398 |
| DEF_RS1_2 | XGB | 0.789 | 0.730 | -0.059 | 0.552 | 0.427 | -0.125 | 0.493 | 0.407 |
| DEF_RS1_2 | MLP | 0.807 | 0.761 | -0.047 | 0.579 | 0.438 | -0.141 | 0.456 | 0.397 |
| DEF_RS1_3 | LOGREG | 0.805 | 0.791 | -0.015 | 0.520 | 0.488 | -0.031 | 0.476 | 0.489 |
| DEF_RS1_3 | RF | 0.813 | 0.822 | +0.010 | 0.579 | 0.488 | -0.091 | 0.441 | 0.408 |
| DEF_RS1_3 | XGB | 0.826 | 0.848 | +0.023 | 0.563 | 0.528 | -0.035 | 0.429 | 0.522 |
| DEF_RS1_3 | MLP | 0.786 | 0.819 | +0.034 | 0.531 | 0.556 | +0.026 | 0.451 | 0.525 |
| DEF_RS1_5 | LOGREG | 0.854 | 0.823 | -0.031 | 0.613 | 0.490 | -0.123 | 0.537 | 0.482 |
| DEF_RS1_5 | RF | 0.882 | 0.867 | -0.014 | 0.666 | 0.560 | -0.106 | 0.558 | 0.424 |
| DEF_RS1_5 | XGB | 0.861 | 0.847 | -0.015 | 0.646 | 0.520 | -0.126 | 0.575 | 0.415 |
| DEF_RS1_5 | MLP | 0.849 | 0.784 | -0.065 | 0.600 | 0.471 | -0.129 | 0.522 | 0.461 |
| MID_RS1 | LOGREG | 0.653 | 0.661 | +0.009 | 0.451 | 0.406 | -0.045 | 0.373 | 0.390 |
| MID_RS1 | RF | 0.670 | 0.647 | -0.023 | 0.483 | 0.406 | -0.076 | 0.393 | 0.364 |
| MID_RS1 | XGB | 0.688 | 0.697 | +0.009 | 0.482 | 0.416 | -0.065 | 0.407 | 0.335 |
| MID_RS1 | MLP | 0.665 | 0.727 | +0.062 | 0.470 | 0.452 | -0.018 | 0.422 | 0.385 |
| MID_RS1_2 | LOGREG | 0.769 | 0.738 | -0.031 | 0.506 | 0.443 | -0.064 | 0.439 | 0.410 |
| MID_RS1_2 | RF | 0.777 | 0.756 | -0.020 | 0.521 | 0.490 | -0.031 | 0.407 | 0.426 |
| MID_RS1_2 | XGB | 0.777 | 0.739 | -0.038 | 0.559 | 0.538 | -0.021 | 0.426 | 0.431 |
| MID_RS1_2 | MLP | 0.773 | 0.748 | -0.025 | 0.525 | 0.489 | -0.036 | 0.439 | 0.463 |
| MID_RS1_3 | LOGREG | 0.788 | 0.731 | -0.057 | 0.521 | 0.487 | -0.033 | 0.444 | 0.396 |
| MID_RS1_3 | RF | 0.806 | 0.795 | -0.011 | 0.553 | 0.460 | -0.093 | 0.438 | 0.415 |
| MID_RS1_3 | XGB | 0.801 | 0.801 | -0.001 | 0.536 | 0.475 | -0.061 | 0.454 | 0.411 |
| MID_RS1_3 | MLP | 0.781 | 0.780 | -0.001 | 0.542 | 0.562 | +0.020 | 0.459 | 0.429 |
| MID_RS1_5 | LOGREG | 0.856 | 0.882 | +0.025 | 0.581 | 0.576 | -0.006 | 0.504 | 0.601 |
| MID_RS1_5 | RF | 0.893 | 0.897 | +0.004 | 0.642 | 0.607 | -0.034 | 0.489 | 0.500 |
| MID_RS1_5 | XGB | 0.874 | 0.892 | +0.018 | 0.610 | 0.626 | +0.016 | 0.543 | 0.612 |
| MID_RS1_5 | MLP | 0.853 | 0.876 | +0.023 | 0.572 | 0.577 | +0.006 | 0.480 | 0.560 |
| FWD_RS1 | LOGREG | 0.715 | 0.790 | +0.075 | 0.587 | 0.557 | -0.030 | 0.457 | 0.489 |
| FWD_RS1 | RF | 0.742 | 0.733 | -0.009 | 0.638 | 0.485 | -0.153 | 0.469 | 0.525 |
| FWD_RS1 | XGB | 0.720 | 0.707 | -0.013 | 0.567 | 0.486 | -0.082 | 0.476 | 0.558 |
| FWD_RS1 | MLP | 0.709 | 0.759 | +0.050 | 0.568 | 0.602 | +0.034 | 0.504 | 0.454 |
| FWD_RS1_2 | LOGREG | 0.765 | 0.764 | -0.001 | 0.620 | 0.593 | -0.027 | 0.507 | 0.582 |
| FWD_RS1_2 | RF | 0.758 | 0.765 | +0.008 | 0.617 | 0.556 | -0.062 | 0.509 | 0.596 |
| FWD_RS1_2 | XGB | 0.728 | 0.829 | +0.101 | 0.587 | 0.519 | -0.068 | 0.515 | 0.410 |
| FWD_RS1_2 | MLP | 0.723 | 0.706 | -0.017 | 0.573 | 0.450 | -0.123 | 0.427 | 0.388 |
| FWD_RS1_3 | LOGREG | 0.770 | 0.809 | +0.039 | 0.587 | 0.617 | +0.030 | 0.472 | 0.548 |
| FWD_RS1_3 | RF | 0.823 | 0.847 | +0.024 | 0.649 | 0.603 | -0.046 | 0.508 | 0.568 |
| FWD_RS1_3 | XGB | 0.799 | 0.853 | +0.054 | 0.595 | 0.685 | +0.090 | 0.521 | 0.627 |
| FWD_RS1_3 | MLP | 0.748 | 0.736 | -0.012 | 0.536 | 0.477 | -0.059 | 0.446 | 0.403 |
| FWD_RS1_5 | LOGREG | 0.842 | 0.819 | -0.023 | 0.667 | 0.552 | -0.115 | 0.528 | 0.627 |
| FWD_RS1_5 | RF | 0.879 | 0.881 | +0.002 | 0.713 | 0.766 | +0.053 | 0.563 | 0.675 |
| FWD_RS1_5 | XGB | 0.869 | 0.886 | +0.018 | 0.708 | 0.801 | +0.093 | 0.557 | 0.741 |
| FWD_RS1_5 | MLP | 0.818 | 0.807 | -0.011 | 0.622 | 0.568 | -0.054 | 0.573 | 0.553 |

Source: `P09/e09_cv_results/TABLE_C_cv_performance.csv` vs `P18/e10_final_models/test_metrics_macro.csv` (Δ derived).

**Summary:** TEST − CV macro ROC AUC over 64 cells: mean +0.008, median -0.001, min -0.119, max +0.238, positive in 31/64; |Δ| > 0.10 in 4/64. TEST − CV macro AP: mean -0.050, median -0.053, min -0.271, max +0.188, positive in 14/64. By position: GK: mean ΔAUC +0.031, mean ΔAP -0.059; DEF: mean ΔAUC -0.012, mean ΔAP -0.076; MID: mean ΔAUC -0.004, mean ΔAP -0.034; FWD: mean ΔAUC +0.018, mean ΔAP -0.032.

TEST AUC tracks CV AUC closely on average: the median difference is ≈ 0, and only 4 of 64 cells differ by more than 0.10. TEST macro AP sits systematically below CV AP, by a median of −0.053. This is consistent with small, noisy TEST minority supports (2–5 Superstars per dataset) on top of the selection optimism of the inner-tuned pipeline. CV estimates the whole pipeline including per-fold re-selection; TEST evaluates the single final model.

---

## 13A. Model selection and final TEST results per task (all 16 position × horizon tasks)

"Leader" is a **post-hoc descriptive label on frozen TEST results** (PLAN §13.5), not a further selection step. The protocol selects **within** each algorithm; all four algorithms are reported for every task. The column "Highest final inner-val. score" names the algorithm whose final tuning score on the inner-validation split was highest. That is training-side evidence and does not use TEST.

| Dataset | TEST AUC leader | TEST AP leader | Best F1 | Highest final inner-val. score | Its TEST AUC / AP | Range of TEST AUC (4 alg.) |
|---|---|---|---|---|---|---|
| GK_RS1 | RF (0.752) | RF (0.640) | RF (0.610) | MLP (0.630) | 0.638 / 0.546 | 0.620–0.752 |
| GK_RS1_2 | XGB (0.711) | XGB (0.536) | XGB (0.522) | MLP (0.792) | 0.575 / 0.405 | 0.553–0.711 |
| GK_RS1_3 | RF (0.817) | XGB (0.641) | XGB (0.591) | MLP (0.845) | 0.749 / 0.532 | 0.696–0.817 |
| GK_RS1_5 | RF (0.944) | RF (0.820) | RF (0.695) | XGB (0.917) | 0.876 / 0.635 | 0.749–0.944 |
| DEF_RS1 | LOGREG (0.760) | XGB (0.451) | LOGREG (0.436) | XGB (0.828) | 0.748 / 0.451 | 0.702–0.760 |
| DEF_RS1_2 | RF (0.765) | MLP (0.438) | XGB (0.407) | RF (0.819) | 0.765 / 0.428 | 0.704–0.765 |
| DEF_RS1_3 | XGB (0.848) | MLP (0.556) | MLP (0.525) | XGB (0.890) | 0.848 / 0.528 | 0.791–0.848 |
| DEF_RS1_5 | RF (0.867) | RF (0.560) | LOGREG (0.482) | RF (0.913) | 0.867 / 0.560 | 0.784–0.867 |
| MID_RS1 | MLP (0.727) | MLP (0.452) | LOGREG (0.390) | MLP (0.722) | 0.727 / 0.452 | 0.647–0.727 |
| MID_RS1_2 | RF (0.756) | XGB (0.538) | MLP (0.463) | RF (0.780) | 0.756 / 0.490 | 0.738–0.756 |
| MID_RS1_3 | XGB (0.801) | MLP (0.562) | MLP (0.429) | XGB (0.857) | 0.801 / 0.475 | 0.731–0.801 |
| MID_RS1_5 | RF (0.897) | XGB (0.626) | XGB (0.612) | RF (0.925) | 0.897 / 0.607 | 0.876–0.897 |
| FWD_RS1 | LOGREG (0.790) | MLP (0.602) | XGB (0.558) | XGB (0.803) | 0.707 / 0.486 | 0.707–0.790 |
| FWD_RS1_2 | XGB (0.829) | LOGREG (0.593) | RF (0.596) | XGB (0.816) | 0.829 / 0.519 | 0.706–0.829 |
| FWD_RS1_3 | XGB (0.853) | XGB (0.685) | XGB (0.627) | MLP (0.871) | 0.736 / 0.477 | 0.736–0.853 |
| FWD_RS1_5 | XGB (0.886) | XGB (0.801) | XGB (0.741) | RF (0.877) | 0.881 / 0.766 | 0.807–0.886 |

Source: `P18/e10_final_models/test_metrics_macro.csv`, `final_configurations.csv`, `P18/e12_algorithm_comparison/best_algorithm_grid.csv`.

The **algorithm with the highest final inner score** was RF 5, XGB 6, MLP 5 and LOGREG 0 of 16. That choice coincides with the TEST AUC leader in **8 of 16** tasks: DEF_RS1_2, DEF_RS1_3, DEF_RS1_5, all four MID tasks, and FWD_RS1_2. Selected-feature counts per task are those of §10.3 (identical for all four algorithms of a dataset by AUDIT 09-A).

**Strongest and weakest tasks (TEST, macro ROC AUC, best algorithm):** GK_RS1_5 RF **0.944** (AP 0.820), MID_RS1_5 RF 0.897, FWD_RS1_5 XGB 0.886 (AP 0.801), DEF_RS1_5 RF 0.867. The weakest are GK_RS1_2 (best 0.711; LOGREG 0.553), MID_RS1 (best 0.727) and GK_RS1 (best 0.752). GK results rest on only 27 TEST players (2 Superstars) and are the least stable.

---

## 14. Results by prediction horizon (E11, E13)

### 14.1 Overall horizon results (all 421 TEST players; each scored by its own position model)

- **Route 1 (pooled hard labels):** predicted labels concatenated over the four position models.
- **Route 2 (position-stratified ROC AUC):** per class, Σ_p w(p,c)·AUC(p,c) / Σ_p w(p,c) with w = n_pos·n_neg inside position *p*. Pairs are compared only within the same position cohort, so **no GK probability is ever ranked against a FWD probability**.
- **Route 3 (position-stratified AP):** positives-weighted, always reported beside its prevalence baseline.
- ASSERT 10-A…10-D passed 64/64: unique ids, set equal to TEST, length 421, class totals 332/74/15. The cross-position guard refused a mixed vector.

| Horizon | Alg. | Strat. macro ROC AUC | Strat. macro AP | AP baseline | Pooled macro F1 | Pooled macro P | Pooled macro R | Pooled accuracy |
|---|---|---|---|---|---|---|---|---|
| RS1 | LOGREG | 0.726 | 0.454 | 0.337 | 0.419 | 0.427 | 0.506 | 0.622 |
| RS1 | RF | 0.686 | 0.460 | 0.337 | 0.441 | 0.438 | 0.446 | 0.722 |
| RS1 | XGB | 0.720 | 0.468 | 0.337 | 0.436 | 0.438 | 0.438 | 0.736 |
| RS1 | MLP | 0.741 | 0.494 | 0.337 | 0.435 | 0.435 | 0.436 | 0.724 |
| RS1_2 | LOGREG | 0.727 | 0.479 | 0.337 | 0.433 | 0.427 | 0.498 | 0.646 |
| RS1_2 | RF | 0.760 | 0.496 | 0.337 | 0.475 | 0.497 | 0.464 | 0.732 |
| RS1_2 | XGB | 0.753 | 0.499 | 0.337 | 0.448 | 0.441 | 0.461 | 0.724 |
| RS1_2 | MLP | 0.741 | 0.458 | 0.337 | 0.423 | 0.423 | 0.423 | 0.727 |
| RS1_3 | LOGREG | 0.774 | 0.534 | 0.339 | 0.469 | 0.456 | 0.560 | 0.675 |
| RS1_3 | RF | 0.820 | 0.534 | 0.339 | 0.478 | 0.511 | 0.463 | 0.772 |
| RS1_3 | XGB | 0.833 | 0.581 | 0.339 | 0.529 | 0.524 | 0.539 | 0.784 |
| RS1_3 | MLP | 0.783 | 0.535 | 0.339 | 0.475 | 0.469 | 0.489 | 0.748 |
| RS1_5 | LOGREG | 0.840 | 0.545 | 0.339 | 0.544 | 0.516 | 0.634 | 0.741 |
| RS1_5 | RF | 0.884 | 0.677 | 0.339 | 0.566 | 0.609 | 0.553 | 0.817 |
| RS1_5 | XGB | 0.873 | 0.657 | 0.339 | 0.602 | 0.613 | 0.593 | 0.819 |
| RS1_5 | MLP | 0.822 | 0.547 | 0.339 | 0.516 | 0.509 | 0.536 | 0.777 |

Source: `P18/e11_overall_horizon/overall_horizon_metrics_macro.csv`, `TABLE_D2_overall_horizon_performance.csv`.

> **Strata caveat (mandatory beside every overall horizon table).** The held-out player population is identical across all four horizons, but a player who changes position cohort may be evaluated by a different position-specific model at a later horizon. The same individuals are compared, while the position/model strata are not necessarily fixed. Players differing from their RS1 cohort: RS1_2 158, RS1_3 175, RS1_5 224 (over the whole population).

**Overall per-class values** are in Appendix A.5.

### 14.2 Horizon deltas versus RS1 (overall; all metrics)

| Metric | Alg. | RS1_to_RS1_2 | RS1_to_RS1_3 | RS1_to_RS1_5 |
|---|---|---|---|---|
| macro_roc_auc_strat | LOGREG | +0.001 | +0.048 | +0.115 |
| macro_roc_auc_strat | RF | +0.074 | +0.134 | +0.198 |
| macro_roc_auc_strat | XGB | +0.033 | +0.113 | +0.154 |
| macro_roc_auc_strat | MLP | +0.000 | +0.042 | +0.082 |
| macro_average_precision_strat | LOGREG | +0.025 | +0.080 | +0.091 |
| macro_average_precision_strat | RF | +0.036 | +0.074 | +0.217 |
| macro_average_precision_strat | XGB | +0.031 | +0.113 | +0.189 |
| macro_average_precision_strat | MLP | -0.036 | +0.040 | +0.053 |
| pooled_f1 | LOGREG | +0.013 | +0.050 | +0.124 |
| pooled_f1 | RF | +0.034 | +0.036 | +0.125 |
| pooled_f1 | XGB | +0.012 | +0.093 | +0.166 |
| pooled_f1 | MLP | -0.012 | +0.040 | +0.082 |
| pooled_precision | LOGREG | +0.000 | +0.029 | +0.089 |
| pooled_precision | RF | +0.059 | +0.072 | +0.170 |
| pooled_precision | XGB | +0.002 | +0.086 | +0.174 |
| pooled_precision | MLP | -0.012 | +0.034 | +0.075 |
| pooled_recall | LOGREG | -0.008 | +0.054 | +0.128 |
| pooled_recall | RF | +0.018 | +0.017 | +0.107 |
| pooled_recall | XGB | +0.023 | +0.101 | +0.155 |
| pooled_recall | MLP | -0.013 | +0.052 | +0.100 |
| pooled_accuracy | LOGREG | +0.024 | +0.052 | +0.119 |
| pooled_accuracy | RF | +0.010 | +0.050 | +0.095 |
| pooled_accuracy | XGB | -0.012 | +0.048 | +0.083 |
| pooled_accuracy | MLP | +0.002 | +0.024 | +0.052 |
| roc_auc_strat_Regular | LOGREG | +0.009 | +0.040 | +0.100 |
| roc_auc_strat_Regular | RF | +0.040 | +0.085 | +0.152 |
| roc_auc_strat_Regular | XGB | +0.044 | +0.091 | +0.137 |
| roc_auc_strat_Regular | MLP | +0.031 | +0.070 | +0.096 |
| average_precision_strat_Regular | LOGREG | +0.004 | +0.020 | +0.041 |
| average_precision_strat_Regular | RF | +0.020 | +0.031 | +0.062 |
| average_precision_strat_Regular | XGB | +0.014 | +0.022 | +0.047 |
| average_precision_strat_Regular | MLP | +0.006 | +0.026 | +0.045 |
| pooled_f1_Regular | LOGREG | +0.015 | +0.030 | +0.080 |
| pooled_f1_Regular | RF | +0.008 | +0.037 | +0.067 |
| pooled_f1_Regular | XGB | -0.005 | +0.034 | +0.053 |
| pooled_f1_Regular | MLP | +0.010 | +0.022 | +0.042 |
| pooled_precision_Regular | LOGREG | -0.010 | -0.010 | +0.026 |
| pooled_precision_Regular | RF | +0.015 | +0.023 | +0.071 |
| pooled_precision_Regular | XGB | +0.030 | +0.046 | +0.057 |
| pooled_precision_Regular | MLP | +0.020 | +0.034 | +0.053 |
| pooled_recall_Regular | LOGREG | +0.030 | +0.054 | +0.114 |
| pooled_recall_Regular | RF | +0.000 | +0.051 | +0.063 |
| pooled_recall_Regular | XGB | -0.039 | +0.021 | +0.048 |
| pooled_recall_Regular | MLP | +0.000 | +0.009 | +0.030 |
| roc_auc_strat_Elite | LOGREG | +0.009 | +0.057 | +0.121 |
| roc_auc_strat_Elite | RF | +0.040 | +0.096 | +0.179 |
| roc_auc_strat_Elite | XGB | +0.021 | +0.113 | +0.165 |
| roc_auc_strat_Elite | MLP | -0.009 | +0.061 | +0.102 |
| average_precision_strat_Elite | LOGREG | +0.053 | +0.102 | +0.131 |
| average_precision_strat_Elite | RF | +0.052 | +0.090 | +0.300 |
| average_precision_strat_Elite | XGB | +0.053 | +0.134 | +0.247 |
| average_precision_strat_Elite | MLP | +0.014 | +0.070 | +0.132 |
| pooled_f1_Elite | LOGREG | -0.008 | +0.042 | +0.120 |
| pooled_f1_Elite | RF | +0.019 | +0.067 | +0.211 |
| pooled_f1_Elite | XGB | +0.067 | +0.142 | +0.213 |
| pooled_f1_Elite | MLP | +0.008 | +0.076 | +0.141 |
| pooled_precision_Elite | LOGREG | -0.020 | +0.041 | +0.108 |
| pooled_precision_Elite | RF | -0.013 | +0.067 | +0.169 |
| pooled_precision_Elite | XGB | +0.019 | +0.129 | +0.205 |
| pooled_precision_Elite | MLP | -0.012 | +0.070 | +0.147 |
| pooled_recall_Elite | LOGREG | +0.014 | +0.041 | +0.135 |
| pooled_recall_Elite | RF | +0.054 | +0.068 | +0.257 |
| pooled_recall_Elite | XGB | +0.108 | +0.149 | +0.216 |
| pooled_recall_Elite | MLP | +0.027 | +0.081 | +0.135 |
| roc_auc_strat_Superstar | LOGREG | -0.014 | +0.047 | +0.123 |
| roc_auc_strat_Superstar | RF | +0.141 | +0.221 | +0.263 |
| roc_auc_strat_Superstar | XGB | +0.035 | +0.136 | +0.159 |
| roc_auc_strat_Superstar | MLP | -0.021 | -0.004 | +0.048 |
| average_precision_strat_Superstar | LOGREG | +0.017 | +0.119 | +0.100 |
| average_precision_strat_Superstar | RF | +0.037 | +0.102 | +0.289 |
| average_precision_strat_Superstar | XGB | +0.026 | +0.183 | +0.272 |
| average_precision_strat_Superstar | MLP | -0.128 | +0.025 | -0.019 |
| pooled_f1_Superstar | LOGREG | +0.033 | +0.078 | +0.172 |
| pooled_f1_Superstar | RF | +0.074 | +0.005 | +0.096 |
| pooled_f1_Superstar | XGB | -0.028 | +0.104 | +0.232 |
| pooled_f1_Superstar | MLP | -0.054 | +0.023 | +0.062 |
| pooled_precision_Superstar | LOGREG | +0.030 | +0.057 | +0.134 |
| pooled_precision_Superstar | RF | +0.175 | +0.128 | +0.271 |
| pooled_precision_Superstar | XGB | -0.042 | +0.083 | +0.262 |
| pooled_precision_Superstar | MLP | -0.043 | -0.003 | +0.024 |
| pooled_recall_Superstar | LOGREG | -0.067 | +0.067 | +0.133 |
| pooled_recall_Superstar | RF | +0.000 | -0.067 | +0.000 |
| pooled_recall_Superstar | XGB | +0.000 | +0.133 | +0.200 |
| pooled_recall_Superstar | MLP | -0.067 | +0.067 | +0.133 |

Source: `P18/e13_h1/horizon_deltas.csv` (level = overall).

**Monotonicity (descriptive only, never required):**

| algorithm | metric | monotonic_nondecreasing | v_RS1 | v_RS1_2 | v_RS1_3 | v_RS1_5 |
|---|---|---|---|---|---|---|
| LOGREG | macro_roc_auc_strat | True | 0.726 | 0.727 | 0.774 | 0.840 |
| LOGREG | macro_average_precision_strat | True | 0.454 | 0.479 | 0.534 | 0.545 |
| LOGREG | pooled_f1 | True | 0.419 | 0.433 | 0.469 | 0.544 |
| LOGREG | pooled_precision | True | 0.427 | 0.427 | 0.456 | 0.516 |
| LOGREG | pooled_recall | False | 0.506 | 0.498 | 0.560 | 0.634 |
| LOGREG | pooled_accuracy | True | 0.622 | 0.646 | 0.675 | 0.741 |
| RF | macro_roc_auc_strat | True | 0.686 | 0.760 | 0.820 | 0.884 |
| RF | macro_average_precision_strat | True | 0.460 | 0.496 | 0.534 | 0.677 |
| RF | pooled_f1 | True | 0.441 | 0.475 | 0.478 | 0.566 |
| RF | pooled_precision | True | 0.438 | 0.497 | 0.511 | 0.609 |
| RF | pooled_recall | False | 0.446 | 0.464 | 0.463 | 0.553 |
| RF | pooled_accuracy | True | 0.722 | 0.732 | 0.772 | 0.817 |
| XGB | macro_roc_auc_strat | True | 0.720 | 0.753 | 0.833 | 0.873 |
| XGB | macro_average_precision_strat | True | 0.468 | 0.499 | 0.581 | 0.657 |
| XGB | pooled_f1 | True | 0.436 | 0.448 | 0.529 | 0.602 |
| XGB | pooled_precision | True | 0.438 | 0.441 | 0.524 | 0.613 |
| XGB | pooled_recall | True | 0.438 | 0.461 | 0.539 | 0.593 |
| XGB | pooled_accuracy | False | 0.736 | 0.724 | 0.784 | 0.819 |
| MLP | macro_roc_auc_strat | True | 0.741 | 0.741 | 0.783 | 0.822 |
| MLP | macro_average_precision_strat | False | 0.494 | 0.458 | 0.535 | 0.547 |
| MLP | pooled_f1 | False | 0.435 | 0.423 | 0.475 | 0.516 |
| MLP | pooled_precision | False | 0.435 | 0.423 | 0.469 | 0.509 |
| MLP | pooled_recall | False | 0.436 | 0.423 | 0.489 | 0.536 |
| MLP | pooled_accuracy | True | 0.724 | 0.727 | 0.748 | 0.777 |

Source: `P18/e13_h1/monotonicity_observed.csv`.

### 14.3 Per-position horizon progression (single-model metrics, route 13.1)

> **Cohort caveat:** players whose position cohort changes between horizons mean this comparison involves changing cohort composition (GK 0 changes; DEF, MID and FWD change).

**Macro ROC AUC:**

| Position | Alg. | RS1 | RS1_2 | RS1_3 | RS1_5 | Δ RS1→RS1_5 |
|---|---|---|---|---|---|---|
| GK | LOGREG | 0.620 | 0.553 | 0.696 | 0.757 | +0.137 |
| GK | RF | 0.752 | 0.709 | 0.817 | 0.944 | +0.193 |
| GK | XGB | 0.719 | 0.711 | 0.807 | 0.876 | +0.156 |
| GK | MLP | 0.638 | 0.575 | 0.749 | 0.749 | +0.111 |
| GK | mean of 4 (derived) | 0.682 | 0.637 | 0.767 | 0.832 | +0.149 |
| DEF | LOGREG | 0.760 | 0.704 | 0.791 | 0.823 | +0.062 |
| DEF | RF | 0.702 | 0.765 | 0.822 | 0.867 | +0.165 |
| DEF | XGB | 0.748 | 0.730 | 0.848 | 0.847 | +0.099 |
| DEF | MLP | 0.754 | 0.761 | 0.819 | 0.784 | +0.030 |
| DEF | mean of 4 (derived) | 0.741 | 0.740 | 0.820 | 0.830 | +0.089 |
| MID | LOGREG | 0.661 | 0.738 | 0.731 | 0.882 | +0.220 |
| MID | RF | 0.647 | 0.756 | 0.795 | 0.897 | +0.250 |
| MID | XGB | 0.697 | 0.739 | 0.801 | 0.892 | +0.195 |
| MID | MLP | 0.727 | 0.748 | 0.780 | 0.876 | +0.148 |
| MID | mean of 4 (derived) | 0.683 | 0.745 | 0.777 | 0.887 | +0.203 |
| FWD | LOGREG | 0.790 | 0.764 | 0.809 | 0.819 | +0.029 |
| FWD | RF | 0.733 | 0.765 | 0.847 | 0.881 | +0.148 |
| FWD | XGB | 0.707 | 0.829 | 0.853 | 0.886 | +0.180 |
| FWD | MLP | 0.759 | 0.706 | 0.736 | 0.807 | +0.048 |
| FWD | mean of 4 (derived) | 0.747 | 0.766 | 0.811 | 0.848 | +0.101 |

**Macro AP (with prevalence baseline):**

| Position | Alg. | RS1 | RS1_2 | RS1_3 | RS1_5 | Δ RS1→RS1_5 | Baseline RS1/RS1_5 |
|---|---|---|---|---|---|---|---|
| GK | LOGREG | 0.424 | 0.408 | 0.523 | 0.531 | +0.107 | 0.333/0.333 |
| GK | RF | 0.640 | 0.528 | 0.592 | 0.820 | +0.180 | 0.333/0.333 |
| GK | XGB | 0.602 | 0.536 | 0.641 | 0.635 | +0.033 | 0.333/0.333 |
| GK | MLP | 0.546 | 0.405 | 0.532 | 0.516 | -0.030 | 0.333/0.333 |
| GK | mean of 4 (derived) | 0.553 | 0.469 | 0.572 | 0.626 | +0.072 |  |
| DEF | LOGREG | 0.433 | 0.433 | 0.488 | 0.490 | +0.057 | 0.333/0.333 |
| DEF | RF | 0.422 | 0.428 | 0.488 | 0.560 | +0.138 | 0.333/0.333 |
| DEF | XGB | 0.451 | 0.427 | 0.528 | 0.520 | +0.069 | 0.333/0.333 |
| DEF | MLP | 0.437 | 0.438 | 0.556 | 0.471 | +0.034 | 0.333/0.333 |
| DEF | mean of 4 (derived) | 0.436 | 0.432 | 0.515 | 0.510 | +0.074 |  |
| MID | LOGREG | 0.406 | 0.443 | 0.487 | 0.576 | +0.170 | 0.333/0.333 |
| MID | RF | 0.406 | 0.490 | 0.460 | 0.607 | +0.201 | 0.333/0.333 |
| MID | XGB | 0.416 | 0.538 | 0.475 | 0.626 | +0.210 | 0.333/0.333 |
| MID | MLP | 0.452 | 0.489 | 0.562 | 0.577 | +0.125 | 0.333/0.333 |
| MID | mean of 4 (derived) | 0.420 | 0.490 | 0.496 | 0.597 | +0.176 |  |
| FWD | LOGREG | 0.557 | 0.593 | 0.617 | 0.552 | -0.006 | 0.333/0.333 |
| FWD | RF | 0.485 | 0.556 | 0.603 | 0.766 | +0.280 | 0.333/0.333 |
| FWD | XGB | 0.486 | 0.519 | 0.685 | 0.801 | +0.315 | 0.333/0.333 |
| FWD | MLP | 0.602 | 0.450 | 0.477 | 0.568 | -0.034 | 0.333/0.333 |
| FWD | mean of 4 (derived) | 0.533 | 0.529 | 0.595 | 0.672 | +0.139 |  |

**Macro F1 (secondary):**

| Position | Alg. | RS1 | RS1_2 | RS1_3 | RS1_5 | Δ RS1→RS1_5 |
|---|---|---|---|---|---|---|
| GK | LOGREG | 0.285 | 0.373 | 0.540 | 0.437 | +0.152 |
| GK | RF | 0.610 | 0.343 | 0.424 | 0.695 | +0.085 |
| GK | XGB | 0.534 | 0.522 | 0.591 | 0.519 | -0.016 |
| GK | MLP | 0.425 | 0.314 | 0.587 | 0.416 | -0.009 |
| GK | mean of 4 (derived) | 0.464 | 0.388 | 0.535 | 0.517 | +0.053 |
| DEF | LOGREG | 0.436 | 0.362 | 0.489 | 0.482 | +0.046 |
| DEF | RF | 0.397 | 0.398 | 0.408 | 0.424 | +0.027 |
| DEF | XGB | 0.407 | 0.407 | 0.522 | 0.415 | +0.008 |
| DEF | MLP | 0.431 | 0.397 | 0.525 | 0.461 | +0.030 |
| DEF | mean of 4 (derived) | 0.418 | 0.391 | 0.486 | 0.446 | +0.028 |
| MID | LOGREG | 0.390 | 0.410 | 0.396 | 0.601 | +0.210 |
| MID | RF | 0.364 | 0.426 | 0.415 | 0.500 | +0.136 |
| MID | XGB | 0.335 | 0.431 | 0.411 | 0.612 | +0.277 |
| MID | MLP | 0.385 | 0.463 | 0.429 | 0.560 | +0.174 |
| MID | mean of 4 (derived) | 0.369 | 0.432 | 0.413 | 0.568 | +0.199 |
| FWD | LOGREG | 0.489 | 0.582 | 0.548 | 0.627 | +0.138 |
| FWD | RF | 0.525 | 0.596 | 0.568 | 0.675 | +0.149 |
| FWD | XGB | 0.558 | 0.410 | 0.627 | 0.741 | +0.183 |
| FWD | MLP | 0.454 | 0.388 | 0.403 | 0.553 | +0.098 |
| FWD | mean of 4 (derived) | 0.507 | 0.494 | 0.537 | 0.649 | +0.142 |

Source: `P18/e13_h1/horizon_performance_by_position.csv` (the "mean of 4" rows are derived).

### 14.4 Horizon findings

- **Easiest horizon: RS1_5**, everywhere. It has the highest overall stratified AUC and AP for every algorithm (AUC 0.822–0.884; AP 0.545–0.677 against a baseline of 0.339) and the highest per-position mean AUC in all four positions.
- **Hardest horizon: RS1** overall (stratified AUC 0.686–0.741). For **GK** and **DEF**, RS1_2 is as hard as or harder than RS1 (GK mean AUC 0.682 → 0.637; DEF 0.741 → 0.740).
- **Monotonicity.** Overall stratified AUC is monotonic non-decreasing for all four algorithms. Overall stratified AP is monotonic for three; MLP dips at RS1_2 (0.494 → 0.458). **MID** is the only position whose mean AUC and AP improve at every step.
- **The RS1 → RS1_2 step is small and least uniform.** LOGREG +0.001 and MLP +0.0002 in overall AUC, against RF +0.074 and XGB +0.033. The largest gains come between RS1_2 and RS1_5.
- **Longer observation windows improve classification** at the overall level, robustly for the tree ensembles (RF RS1 → RS1_5 AUC +0.198, AP +0.217; XGB +0.154, +0.189) and more modestly for LOGREG (+0.115, +0.091) and MLP (+0.082, +0.053).
- **Position differences.** MID gains most (mean AUC +0.203); FWD (+0.101) and DEF (+0.089) gain less. FWD LOGREG and MLP AP end below RS1 at RS1_5.
- **Qualifications.** Per-position TEST sets are small (GK 27; DEF 160–163; MID 130–136; FWD 98–103). Per-position comparisons involve changing cohorts. No significance test is applied to horizon differences (PLAN §16.3).

---

## 15. Results by algorithm (E12, E17)

### 15.1 Per-dataset and overall-horizon rankings on both co-primary metrics (TEST)

| Level | Key | Metric | LOGREG | RF | XGB | MLP | Leader |
|---|---|---|---|---|---|---|---|
| dataset | GK_RS1 | macro_roc_auc | 0.620 (4) | 0.752 (1) | 0.719 (2) | 0.638 (3) | RF |
| dataset | GK_RS1 | macro_average_precision | 0.424 (4) | 0.640 (1) | 0.602 (2) | 0.546 (3) | RF |
| dataset | GK_RS1_2 | macro_roc_auc | 0.553 (4) | 0.709 (2) | 0.711 (1) | 0.575 (3) | XGB |
| dataset | GK_RS1_2 | macro_average_precision | 0.408 (3) | 0.528 (2) | 0.536 (1) | 0.405 (4) | XGB |
| dataset | GK_RS1_3 | macro_roc_auc | 0.696 (4) | 0.817 (1) | 0.807 (2) | 0.749 (3) | RF |
| dataset | GK_RS1_3 | macro_average_precision | 0.523 (4) | 0.592 (2) | 0.641 (1) | 0.532 (3) | XGB |
| dataset | GK_RS1_5 | macro_roc_auc | 0.757 (3) | 0.944 (1) | 0.876 (2) | 0.749 (4) | RF |
| dataset | GK_RS1_5 | macro_average_precision | 0.531 (3) | 0.820 (1) | 0.635 (2) | 0.516 (4) | RF |
| dataset | DEF_RS1 | macro_roc_auc | 0.760 (1) | 0.702 (4) | 0.748 (3) | 0.754 (2) | LOGREG |
| dataset | DEF_RS1 | macro_average_precision | 0.433 (3) | 0.422 (4) | 0.451 (1) | 0.437 (2) | XGB |
| dataset | DEF_RS1_2 | macro_roc_auc | 0.704 (4) | 0.765 (1) | 0.730 (3) | 0.761 (2) | RF |
| dataset | DEF_RS1_2 | macro_average_precision | 0.433 (2) | 0.428 (3) | 0.427 (4) | 0.438 (1) | MLP |
| dataset | DEF_RS1_3 | macro_roc_auc | 0.791 (4) | 0.822 (2) | 0.848 (1) | 0.819 (3) | XGB |
| dataset | DEF_RS1_3 | macro_average_precision | 0.488 (3) | 0.488 (4) | 0.528 (2) | 0.556 (1) | MLP |
| dataset | DEF_RS1_5 | macro_roc_auc | 0.823 (3) | 0.867 (1) | 0.847 (2) | 0.784 (4) | RF |
| dataset | DEF_RS1_5 | macro_average_precision | 0.490 (3) | 0.560 (1) | 0.520 (2) | 0.471 (4) | RF |
| dataset | MID_RS1 | macro_roc_auc | 0.661 (3) | 0.647 (4) | 0.697 (2) | 0.727 (1) | MLP |
| dataset | MID_RS1 | macro_average_precision | 0.406 (4) | 0.406 (3) | 0.416 (2) | 0.452 (1) | MLP |
| dataset | MID_RS1_2 | macro_roc_auc | 0.738 (4) | 0.756 (1) | 0.739 (3) | 0.748 (2) | RF |
| dataset | MID_RS1_2 | macro_average_precision | 0.443 (4) | 0.490 (2) | 0.538 (1) | 0.489 (3) | XGB |
| dataset | MID_RS1_3 | macro_roc_auc | 0.731 (4) | 0.795 (2) | 0.801 (1) | 0.780 (3) | XGB |
| dataset | MID_RS1_3 | macro_average_precision | 0.487 (2) | 0.460 (4) | 0.475 (3) | 0.562 (1) | MLP |
| dataset | MID_RS1_5 | macro_roc_auc | 0.882 (3) | 0.897 (1) | 0.892 (2) | 0.876 (4) | RF |
| dataset | MID_RS1_5 | macro_average_precision | 0.576 (4) | 0.607 (2) | 0.626 (1) | 0.577 (3) | XGB |
| dataset | FWD_RS1 | macro_roc_auc | 0.790 (1) | 0.733 (3) | 0.707 (4) | 0.759 (2) | LOGREG |
| dataset | FWD_RS1 | macro_average_precision | 0.557 (2) | 0.485 (4) | 0.486 (3) | 0.602 (1) | MLP |
| dataset | FWD_RS1_2 | macro_roc_auc | 0.764 (3) | 0.765 (2) | 0.829 (1) | 0.706 (4) | XGB |
| dataset | FWD_RS1_2 | macro_average_precision | 0.593 (1) | 0.556 (2) | 0.519 (3) | 0.450 (4) | LOGREG |
| dataset | FWD_RS1_3 | macro_roc_auc | 0.809 (3) | 0.847 (2) | 0.853 (1) | 0.736 (4) | XGB |
| dataset | FWD_RS1_3 | macro_average_precision | 0.617 (2) | 0.603 (3) | 0.685 (1) | 0.477 (4) | XGB |
| dataset | FWD_RS1_5 | macro_roc_auc | 0.819 (3) | 0.881 (2) | 0.886 (1) | 0.807 (4) | XGB |
| dataset | FWD_RS1_5 | macro_average_precision | 0.552 (4) | 0.766 (2) | 0.801 (1) | 0.568 (3) | XGB |
| overall_horizon | RS1 | macro_roc_auc_strat | 0.726 (2) | 0.686 (4) | 0.720 (3) | 0.741 (1) | MLP |
| overall_horizon | RS1 | macro_average_precision_strat | 0.454 (4) | 0.460 (3) | 0.468 (2) | 0.494 (1) | MLP |
| overall_horizon | RS1_2 | macro_roc_auc_strat | 0.727 (4) | 0.760 (1) | 0.753 (2) | 0.741 (3) | RF |
| overall_horizon | RS1_2 | macro_average_precision_strat | 0.479 (3) | 0.496 (2) | 0.499 (1) | 0.458 (4) | XGB |
| overall_horizon | RS1_3 | macro_roc_auc_strat | 0.774 (4) | 0.820 (2) | 0.833 (1) | 0.783 (3) | XGB |
| overall_horizon | RS1_3 | macro_average_precision_strat | 0.534 (3) | 0.534 (4) | 0.581 (1) | 0.535 (2) | XGB |
| overall_horizon | RS1_5 | macro_roc_auc_strat | 0.840 (3) | 0.884 (1) | 0.873 (2) | 0.822 (4) | RF |
| overall_horizon | RS1_5 | macro_average_precision_strat | 0.545 (4) | 0.677 (1) | 0.657 (2) | 0.547 (3) | RF |

Source: `P18/e12_algorithm_comparison/TABLE_E1_algorithm_comparison.csv` (value (rank); rank 1 = best). E12 rankings reproduce Tables D and D2 exactly, and routes are never mixed.

**Datasets led per algorithm (a shared first place counts for each):**

| Algorithm | Led ROC AUC | Led AP | Led both | By position (AUC/AP) | By horizon (AUC/AP) |
|---|---|---|---|---|---|
| LOGREG | 2 | 1 | 0 | GK 0/0; DEF 1/0; MID 0/0; FWD 1/1 | RS1 2/0; RS1_2 0/1; RS1_3 0/0; RS1_5 0/0 |
| RF | 7 | 3 | 3 | GK 3/2; DEF 2/1; MID 2/0; FWD 0/0 | RS1 1/1; RS1_2 2/0; RS1_3 1/0; RS1_5 3/2 |
| XGB | 6 | 7 | 3 | GK 1/2; DEF 1/1; MID 1/2; FWD 3/2 | RS1 0/1; RS1_2 2/2; RS1_3 3/2; RS1_5 1/2 |
| MLP | 1 | 5 | 1 | GK 0/0; DEF 0/2; MID 1/2; FWD 0/1 | RS1 1/2; RS1_2 0/1; RS1_3 0/2; RS1_5 0/0 |

**Mean TEST rank per algorithm across the 16 datasets:**

| Metric (TEST, per dataset) | LOGREG | RF | XGB | MLP |
|---|---|---|---|---|
| macro_roc_auc | 3.19 | 1.88 | 1.94 | 3.00 |
| macro_average_precision | 3.00 | 2.50 | 1.88 | 2.62 |
| macro_f1 | 2.69 | 2.56 | 2.00 | 2.75 |

**Mean TEST and CV performance per algorithm (derived):**

| Algorithm | Mean TEST macro AUC (16) | Mean TEST macro AP (16) | Mean TEST macro F1 (16) | Min–max TEST AUC | Mean CV macro AUC (16) |
|---|---|---|---|---|---|
| LOGREG | 0.744 | 0.498 | 0.465 | 0.553–0.882 | 0.759 |
| RF | 0.794 | 0.553 | 0.486 | 0.647–0.944 | 0.770 |
| XGB | 0.793 | 0.555 | 0.503 | 0.697–0.892 | 0.761 |
| MLP | 0.748 | 0.505 | 0.449 | 0.575–0.876 | 0.755 |

Source: `P18/e12_algorithm_comparison/win_summary.csv`, `algorithm_ranking_by_dataset.csv`; means derived from `test_metrics_macro.csv` and `TABLE_C_cv_performance.csv`.

### 15.2 Algorithm conclusions

- **No algorithm dominates.**
  - On TEST AUC: RF leads 7 datasets, XGB 6, LOGREG 2, MLP 1.
  - On TEST AP: XGB 7, MLP 5, RF 3, LOGREG 1.
  - The AUC and AP leaders agree in 7 of 16 datasets.
- **The tree ensembles are the strongest on average.**
  - Mean TEST macro AUC: RF 0.794, XGB 0.793, MLP 0.748, LOGREG 0.744.
  - Mean TEST AP: XGB 0.555, RF 0.553, MLP 0.505, LOGREG 0.498.
  - Mean TEST AUC rank: RF 1.88, XGB 1.94, MLP 3.00, LOGREG 3.19.
- **The ensemble advantage grows with horizon.**
  - At RS1 the overall stratified AUC leader is MLP (0.741), with LOGREG second (0.726) and RF last (0.686).
  - At RS1_5, RF (0.884) and XGB (0.873) lead clearly over LOGREG (0.840) and MLP (0.822).
- **Simpler models remain competitive.**
  - LOGREG leads TEST AUC at DEF_RS1 (0.760) and FWD_RS1 (0.790) and TEST AP at FWD_RS1_2 (0.593).
  - LOGREG's mean CV AUC (0.759) is within 0.011 of the best (RF 0.770).
- **The algorithm effect depends on position and horizon.**
  - In GK the trees lead every horizon on AUC.
  - MLP leads MID_RS1 on both metrics.
  - LOGREG is weakest on GK (TEST AUC 0.553–0.757).
- **Statistically, no algorithm difference is significant** after Holm correction in any dataset, for either metric family (§22). The CV fold-level mean ranks are close (macro ROC AUC: LOGREG 2.69, RF 2.22, XGB 2.45, MLP 2.63; derived from the E17 inputs).

---

## 16. H1

**Exact wording (PLAN §15):** *H1 — predictive performance improves as more early-career information becomes available.* Directional; sequence RS1 → RS1–2 → RS1–3 → RS1–5.

**Method (PLAN §16.3).**
- Read descriptively from **both** co-primary metrics in their overall position-stratified forms, per algorithm.
- Always reported: Δ from RS1 to each later horizon; the direction of each Δ; monotonicity (descriptive only); every ROC/AP disagreement; secondary metrics; the strata caveat.
- No significance test and no numerical threshold.
- Labels: *consistent evidence supporting H1* (both metrics show a broadly consistent improvement at later horizons across algorithms) / *mixed evidence* (the metrics or algorithms materially disagree) / *no evidence supporting H1*.

**Numerical evidence (overall, position-stratified):**

| Algorithm | Strat. macro ROC AUC RS1 / RS1_2 / RS1_3 / RS1_5 | Δ vs RS1 (RS1_2, RS1_3, RS1_5) | Strat. macro AP RS1 / RS1_2 / RS1_3 / RS1_5 | Δ vs RS1 |
|---|---|---|---|---|
| LOGREG | 0.7256 / 0.7267 / 0.7737 / 0.8404 | +0.0010, +0.0480, +0.1148 | 0.4538 / 0.4785 / 0.5343 / 0.5446 | +0.0247, +0.0805, +0.0907 |
| RF | 0.6862 / 0.7598 / 0.8201 / 0.8841 | +0.0736, +0.1339, +0.1980 | 0.4597 / 0.4962 / 0.5341 / 0.6769 | +0.0364, +0.0744, +0.2172 |
| XGB | 0.7197 / 0.7530 / 0.8329 / 0.8734 | +0.0333, +0.1132, +0.1536 | 0.4679 / 0.4993 / 0.5812 / 0.6568 | +0.0314, +0.1133, +0.1889 |
| MLP | 0.7405 / 0.7408 / 0.7826 / 0.8224 | +0.0002, +0.0421, +0.0819 | 0.4943 / 0.4585 / 0.5346 / 0.5469 | **−0.0358**, +0.0403, +0.0526 |

AP baseline (positives-weighted mean prevalence): 0.3373 / 0.3374 / 0.3391 / 0.3394.

- **Direction consistency across algorithms:** AUC 4/4 positive for all three contrasts. AP 3/4 at RS1_2 (MLP negative) and 4/4 at RS1_3 and RS1_5.
- **Co-primary disagreement:** overall 1 of 12 (MLP, RS1→RS1_2); per position 7 of 48:

| level | position | algorithm | contrast | dir AUC | dir AP | disagree |
|---|---|---|---|---|---|---|
| position | DEF | LOGREG | RS1_to_RS1_2 | - | + | True |
| position | FWD | LOGREG | RS1_to_RS1_2 | - | + | True |
| position | FWD | LOGREG | RS1_to_RS1_5 | + | - | True |
| position | GK | RF | RS1_to_RS1_3 | + | - | True |
| overall |  | MLP | RS1_to_RS1_2 | + | - | True |
| position | GK | MLP | RS1_to_RS1_3 | + | - | True |
| position | GK | MLP | RS1_to_RS1_5 | + | - | True |
| position | FWD | MLP | RS1_to_RS1_5 | + | - | True |

- **Per-position directions (RS1_2 / RS1_3 / RS1_5 vs RS1):**
  - GK declines at RS1_2 on both metrics for all four algorithms, then rises on AUC for every algorithm (MLP AP is −/−/−).
  - DEF: RF and MLP are +/+/+ on both metrics; LOGREG and XGB dip on AUC at RS1_2.
  - MID: +/+/+ on both metrics for all four algorithms.
  - FWD: RF and XGB are +/+/+ on both; LOGREG AP −0.006 at RS1_5; MLP declines on AUC at RS1_2 and RS1_3 and on AP at all three.

**Final formal verdict: `consistent evidence supporting H1`** (frozen in `FRZ/findings/H1_FINDINGS.md`; label decision recorded in `P18/findings_labels/H1.json`).

**Nuanced interpretation.**
- At the overall level both co-primary metrics improve at later horizons for all four algorithms: 12/12 AUC contrasts and 11/12 AP contrasts are positive.
- 7 of 8 co-primary series are monotonic.
- The one exception (MLP AP at RS1_2) does not amount to material disagreement.
- The improvement is concentrated after RS1_2. The first added season adds little for LOGREG and MLP.
- The position-level picture is less uniform: GK declines at RS1_2, and FWD shows some late declines for LOGREG and MLP. These are qualifications reported beside the verdict, not reversals of it, and they carry the cohort and small-sample caveats.

**Trend-feature availability, and why it does not weaken H1.** Trend / development features are **absent at RS1**, which is a single qualifying season (§3, §25); they are **already available at RS1_2**; and they **remain available at RS1_3 and RS1_5**.

> The continued performance changes across RS1_2 → RS1_3 → RS1_5 therefore **cannot be attributed merely to the initial appearance of trend features**, because trend features already exist at all three multi-season horizons.

**Scope of the H1 claim — interpretation only; every number and the verdict above are unchanged.** H1 concerns the **predictive value of having a longer early-career history available as a whole**. Additional history may help through more performance observations, richer context, or more informative / more stable developmental estimates. Distinguishing the relative contribution of those mechanisms would require an **ablation**, which is excluded by design and was never part of H1, so **that decomposition is not required for the H1 conclusion**. The wording to use is "a longer available early-career history improves classification within this experimental design". The results establish **no causal mechanism**; they carry **no inferential H1 test** (PLAN §16.3 pre-specifies a descriptive reading and none may be added); and they license **no claim about a different or later outcome window**, nor about deployment outside the RS1–RS5 observation range, since the forecast origin itself moves with the horizon (§2.2, §3).

Source: `P18/e13_h1/findings/H1_FINDINGS.md`, `horizon_deltas.csv`, `direction_consistency.csv`, `coprimary_disagreement.csv`, `monotonicity_observed.csv`.

---

## 17. SHAP / model explainability (E14)

**Methodology (PLAN §17.1–17.3, §17.7).**
- **Models explained:** the final RF, XGB and MLP estimators of all 16 datasets, **48 models**. **Logistic Regression is excluded** from the SHAP comparison, as in the NBA study, where it is the benchmark (A).
- **Input space:** the TRAIN and TEST candidate matrices pass through the already-fitted imputer → selector (→ scaler for the MLP), **skipping SMOTE**, which is never applied at transform time. The fitted classifier itself (`named_steps['model']`) is explained in its exact final feature space, so nothing is preprocessed twice. **AUDIT 13-A** (names, order and checksum equal to Table B) passed 48/48. **AUDIT 13-B** (the hard additivity gate) passed 48/48. Of 64 legal pipeline slices, 53 validated against the helper; 11 illegal arms (RF/XGB SMOTE arms, whose slice ends in the sampler) were checked by helper only.
- **Explainer:** `shap.Explainer(final_estimator.predict_proba, X_train_finalspace)`, the model-agnostic auto-explainer (B), **not** TreeExplainer. Background: the full 80% TRAIN in final space, subsampled by SHAP's Independent masker to 100 rows. Explained rows: the TEST rows. Every masker has more than 10 features, so the resolved class was **PermutationExplainer in all 48** (Exact 0).
- **Additivity:** resolved explainer class PermutationExplainer in 48/48; masker width (selected features) 18–39; background rows 100; max_evals 500; npermutations 6–13. Additivity: hard gate passed 48/48, diagnostic band passed 48/48; largest |reconstructed − predict_proba| = 1.28e-09 (MID_RS1_2 MLP). The hard gate is `np.allclose(reconstructed, predict_proba, atol=1e-2, rtol=1e-2)`, SHAP's own tolerance; the diagnostic band is atol 1e-6, rtol 1e-5. There were **0 diagnostic-band breaches**.
- **Multiclass handling:** per-class `mean|SHAP|` (features × 3) is preserved. **Feature importance = the sum over the three classes of mean|SHAP|** (rank-equivalent to the mean; C). There is no signed-SHAP aggregate analysis; signed per-player SHAP drivers appear only in the misclassification case files.
- **Within-cell ranking:** rank 1 = largest importance; ties are broken by the full-precision sum, then by name. **Rank percentile = 1 − (rank − 1)/(n_cell − 1)**, defined as 1.0 when n_cell = 1. 1.0 means most important and 0.5 is the scale's midpoint.
- **Cross-cell logic:** all aggregation uses percentiles, never raw ranks. A feature is ranked only where it is **eligible**, meaning it is in the position's pool **and** in that cell's final set. **Non-selected features receive NA (no rank), never zero or worst-case importance.** No column-level quantity is averaged across positions; cross-position statements go through the family map.
- **Perspectives:** P1 averages a feature's percentile over the eligible horizons within a position, per algorithm. P2 averages over the three algorithms within a dataset.
- **Runtime:** E14 took 2,694 s with 4 workers.
- **Prohibition:** SHAP never informed feature or model selection. No ablation is performed anywhere.

Per-model registry (explainer, masker width, permutations, additivity): Appendix A.6.

Source: `P18/e14_shap/shap_explainer_registry.csv`, `shap_additivity_audit.csv`, `shap_feature_name_audit.csv`, `shap_importance.csv`, `transform_preprocessing_validation.log`.

### 17.1 Top-5 per cell (all 48 SHAP cells)

| Cell | n | Top-5 (rank: feature [family]) |
|---|---|---|
| GK RS1 RF | 18 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. Aerial duels won, % [ADV]; 4. minutes_share_horizon [CTX]; 5. xG against per 90 [ADV] |
| GK RS1 XGB | 18 | 1. age_at_first_observed_rs [PHYS]; 2. minutes_share_horizon [CTX]; 3. mv_log_last_horizon [MKT]; 4. Aerial duels won, % [ADV]; 5. Accurate long passes, % [ADV] |
| GK RS1 MLP | 18 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. tier1_minutes_share_horizon [CTX]; 4. xG against per 90 [ADV]; 5. prior_max_paid_transfer_fee_log_horizon [MKT] |
| GK RS1_2 RF | 25 | 1. mv_log_last_horizon [MKT]; 2. minutes_per_appearance_horizon [CTX]; 3. age_at_first_observed_rs [PHYS]; 4. xG against per 90 [ADV]; 5. Aerial duels won, % [ADV] |
| GK RS1_2 XGB | 25 | 1. xG against per 90 [ADV]; 2. tier1_minutes_share_horizon [CTX]; 3. age_at_first_observed_rs [PHYS]; 4. mv_log_last_horizon [MKT]; 5. trend_clean_sheet_rate [DEV] |
| GK RS1_2 MLP | 25 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. trend_clean_sheet_rate [DEV]; 4. inj_days_out_horizon [CTX]; 5. tier1_minutes_share_horizon [CTX] |
| GK RS1_3 RF | 25 | 1. mv_log_last_horizon [MKT]; 2. tier1_minutes_share_horizon [CTX]; 3. Conceded goals per 90 [TRAD]; 4. mv_recent_change_horizon [MKT]; 5. age_at_first_observed_rs [PHYS] |
| GK RS1_3 XGB | 25 | 1. mv_log_last_horizon [MKT]; 2. trend_avg_long_pass_length [DEV]; 3. tier1_minutes_share_horizon [CTX]; 4. trend_clean_sheet_rate [DEV]; 5. Accurate long passes, % [ADV] |
| GK RS1_3 MLP | 25 | 1. Conceded goals per 90 [TRAD]; 2. mv_log_last_horizon [MKT]; 3. tier1_minutes_share_horizon [CTX]; 4. minutes_per_appearance_horizon [CTX]; 5. Aerial duels won, % [ADV] |
| GK RS1_5 RF | 26 | 1. mv_log_last_horizon [MKT]; 2. Conceded goals per 90 [TRAD]; 3. mv_vs_prior_peak_horizon [MKT]; 4. tier1_minutes_share_horizon [CTX]; 5. clean_sheet_rate [ADV] |
| GK RS1_5 XGB | 26 | 1. mv_log_last_horizon [MKT]; 2. tier1_minutes_share_horizon [CTX]; 3. minutes_per_appearance_horizon [CTX]; 4. Conceded goals per 90 [TRAD]; 5. mv_vs_prior_peak_horizon [MKT] |
| GK RS1_5 MLP | 26 | 1. Conceded goals per 90 [TRAD]; 2. tier1_minutes_share_horizon [CTX]; 3. mv_log_last_horizon [MKT]; 4. age_at_first_observed_rs [PHYS]; 5. minutes_per_appearance_horizon [CTX] |
| DEF RS1 RF | 26 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. tier1_minutes_share_horizon [CTX]; 4. Goals per 90 [TRAD]; 5. prior_max_paid_transfer_fee_log_horizon [MKT] |
| DEF RS1 XGB | 26 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. PAdj Sliding tackles [ADV]; 4. xG per 90 [ADV]; 5. Accurate long passes, % [ADV] |
| DEF RS1 MLP | 26 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. tier1_minutes_share_horizon [CTX]; 4. PAdj Sliding tackles [ADV]; 5. PAdj Interceptions [ADV] |
| DEF RS1_2 RF | 32 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. mv_recent_change_horizon [MKT]; 4. prior_max_paid_transfer_fee_log_horizon [MKT]; 5. Progressive passes per 90 [TRAD] |
| DEF RS1_2 XGB | 32 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. Progressive passes per 90 [TRAD]; 4. Crosses per 90 [TRAD]; 5. minutes_share_horizon [CTX] |
| DEF RS1_2 MLP | 32 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. minutes_share_horizon [CTX]; 4. tier1_minutes_share_horizon [CTX]; 5. Progressive passes per 90 [TRAD] |
| DEF RS1_3 RF | 36 | 1. mv_log_last_horizon [MKT]; 2. Passes per 90 [TRAD]; 3. age_at_first_observed_rs [PHYS]; 4. prior_max_paid_transfer_fee_log_horizon [MKT]; 5. Accurate progressive passes, % [ADV] |
| DEF RS1_3 XGB | 36 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. Accurate long passes, % [ADV]; 4. inj_days_out_horizon [CTX]; 5. Passes per 90 [TRAD] |
| DEF RS1_3 MLP | 36 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. minutes_share_horizon [CTX]; 4. xA per 90 [ADV]; 5. Accurate passes, % [ADV] |
| DEF RS1_5 RF | 38 | 1. mv_log_last_horizon [MKT]; 2. prior_max_paid_transfer_fee_log_horizon [MKT]; 3. Passes per 90 [TRAD]; 4. tier1_minutes_share_horizon [CTX]; 5. age_at_first_observed_rs [PHYS] |
| DEF RS1_5 XGB | 38 | 1. mv_log_last_horizon [MKT]; 2. Progressive passes per 90 [TRAD]; 3. Passes per 90 [TRAD]; 4. minutes_share_horizon [CTX]; 5. age_at_first_observed_rs [PHYS] |
| DEF RS1_5 MLP | 38 | 1. minutes_share_horizon [CTX]; 2. Accurate passes, % [ADV]; 3. mv_log_last_horizon [MKT]; 4. Progressive passes per 90 [TRAD]; 5. age_at_first_observed_rs [PHYS] |
| MID RS1 RF | 23 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. tier1_minutes_share_horizon [CTX]; 4. Yellow cards per 90 [TRAD]; 5. Smart passes per 90 [TRAD] |
| MID RS1 XGB | 23 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. tier1_minutes_share_horizon [CTX]; 4. Aerial duels per 90 [TRAD]; 5. minutes_per_appearance_horizon [CTX] |
| MID RS1 MLP | 23 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. Long passes per 90 [TRAD]; 4. Aerial duels per 90 [TRAD]; 5. tier1_minutes_share_horizon [CTX] |
| MID RS1_2 RF | 35 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. tier1_minutes_share_horizon [CTX]; 4. prior_max_paid_transfer_fee_log_horizon [MKT]; 5. trend_progressive_passes [DEV] |
| MID RS1_2 XGB | 35 | 1. mv_log_last_horizon [MKT]; 2. tier1_minutes_share_horizon [CTX]; 3. trend_progressive_passes [DEV]; 4. age_at_first_observed_rs [PHYS]; 5. prior_paid_transfers_horizon [MKT] |
| MID RS1_2 MLP | 35 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. minutes_share_horizon [CTX]; 4. tier1_minutes_share_horizon [CTX]; 5. Progressive runs per 90 [TRAD] |
| MID RS1_3 RF | 38 | 1. mv_log_last_horizon [MKT]; 2. mv_vs_prior_peak_horizon [MKT]; 3. tier1_minutes_share_horizon [CTX]; 4. age_at_first_observed_rs [PHYS]; 5. prior_max_paid_transfer_fee_log_horizon [MKT] |
| MID RS1_3 XGB | 38 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. trend_progressive_passes [DEV]; 4. trend_xg [DEV]; 5. Defensive duels won, % [ADV] |
| MID RS1_3 MLP | 38 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. tier1_minutes_share_horizon [CTX]; 4. Shots per 90 [TRAD]; 5. Assists per 90 [TRAD] |
| MID RS1_5 RF | 39 | 1. mv_log_last_horizon [MKT]; 2. tier1_minutes_share_horizon [CTX]; 3. mv_vs_prior_peak_horizon [MKT]; 4. prior_max_paid_transfer_fee_log_horizon [MKT]; 5. Accurate long passes, % [ADV] |
| MID RS1_5 XGB | 39 | 1. mv_log_last_horizon [MKT]; 2. tier1_minutes_share_horizon [CTX]; 3. Defensive duels won, % [ADV]; 4. Assists per 90 [TRAD]; 5. age_at_first_observed_rs [PHYS] |
| MID RS1_5 MLP | 39 | 1. mv_log_last_horizon [MKT]; 2. tier1_minutes_share_horizon [CTX]; 3. minutes_per_appearance_horizon [CTX]; 4. Assists per 90 [TRAD]; 5. prior_paid_transfers_horizon [MKT] |
| FWD RS1 RF | 29 | 1. mv_log_last_horizon [MKT]; 2. Shots per 90 [TRAD]; 3. tier1_minutes_share_horizon [CTX]; 4. age_at_first_observed_rs [PHYS]; 5. inj_days_out_horizon [CTX] |
| FWD RS1 XGB | 29 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. Shots per 90 [TRAD]; 4. Defensive duels per 90 [TRAD]; 5. Assists per 90 [TRAD] |
| FWD RS1 MLP | 29 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. Shots per 90 [TRAD]; 4. Assists per 90 [TRAD]; 5. prior_max_paid_transfer_fee_log_horizon [MKT] |
| FWD RS1_2 RF | 33 | 1. mv_log_last_horizon [MKT]; 2. xA per 90 [ADV]; 3. Progressive runs per 90 [TRAD]; 4. minutes_share_horizon [CTX]; 5. Shots per 90 [TRAD] |
| FWD RS1_2 XGB | 33 | 1. mv_log_last_horizon [MKT]; 2. Progressive runs per 90 [TRAD]; 3. Aerial duels won, % [ADV]; 4. xA per 90 [ADV]; 5. Shots per 90 [TRAD] |
| FWD RS1_2 MLP | 33 | 1. age_at_first_observed_rs [PHYS]; 2. mv_log_last_horizon [MKT]; 3. Assists per 90 [TRAD]; 4. Shots per 90 [TRAD]; 5. Crosses per 90 [TRAD] |
| FWD RS1_3 RF | 35 | 1. mv_log_last_horizon [MKT]; 2. Progressive runs per 90 [TRAD]; 3. age_at_first_observed_rs [PHYS]; 4. Shots per 90 [TRAD]; 5. prior_max_paid_transfer_fee_log_horizon [MKT] |
| FWD RS1_3 XGB | 35 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. Passes per 90 [TRAD]; 4. Shots per 90 [TRAD]; 5. Crosses per 90 [TRAD] |
| FWD RS1_3 MLP | 35 | 1. mv_log_last_horizon [MKT]; 2. age_at_first_observed_rs [PHYS]; 3. Shots per 90 [TRAD]; 4. Crosses per 90 [TRAD]; 5. tier1_minutes_share_horizon [CTX] |
| FWD RS1_5 RF | 36 | 1. mv_log_last_horizon [MKT]; 2. prior_max_paid_transfer_fee_log_horizon [MKT]; 3. minutes_share_horizon [CTX]; 4. xA per 90 [ADV]; 5. tier1_minutes_share_horizon [CTX] |
| FWD RS1_5 XGB | 36 | 1. mv_log_last_horizon [MKT]; 2. tier1_minutes_share_horizon [CTX]; 3. trend_xg [DEV]; 4. Aerial duels per 90 [TRAD]; 5. trend_dribbles [DEV] |
| FWD RS1_5 MLP | 36 | 1. mv_log_last_horizon [MKT]; 2. mv_vs_prior_peak_horizon [MKT]; 3. Crosses per 90 [TRAD]; 4. tier1_minutes_share_horizon [CTX]; 5. Non-penalty goals per 90 [TRAD] |

Source: `P18/e15_h2/shap_rank_within_cell.csv` / `TABLE_G_shap_ranking.csv`.

### 17.2 Perspective 1 — across horizons within a position, per algorithm

| Position | Alg. | Top-8 by mean percentile across eligible horizons (n eligible cells) |
|---|---|---|
| GK | RF | mv_log_last_horizon 0.99 (4); mv_vs_prior_peak_horizon 0.92 (1); age_at_first_observed_rs 0.87 (4); xG against per 90 0.82 (2); minutes_per_appearance_horizon 0.77 (4); Conceded goals per 90 0.77 (4); trend_clean_sheet_rate 0.69 (2); tier1_minutes_share_horizon 0.68 (4) |
| GK | XGB | mv_log_last_horizon 0.94 (4); trend_clean_sheet_rate 0.85 (2); mv_vs_prior_peak_horizon 0.84 (1); tier1_minutes_share_horizon 0.78 (4); age_at_first_observed_rs 0.78 (4); minutes_per_appearance_horizon 0.74 (4); Aerial duels won, % 0.72 (4); trend_exits 0.71 (2) |
| GK | MLP | mv_log_last_horizon 0.95 (4); age_at_first_observed_rs 0.91 (4); tier1_minutes_share_horizon 0.90 (4); xG against per 90 0.77 (2); prior_max_paid_transfer_fee_log_horizon 0.74 (3); trend_clean_sheet_rate 0.73 (2); Conceded goals per 90 0.73 (4); minutes_per_appearance_horizon 0.68 (4) |
| DEF | RF | mv_log_last_horizon 0.99 (4); age_at_first_observed_rs 0.95 (4); prior_max_paid_transfer_fee_log_horizon 0.91 (4); tier1_minutes_share_horizon 0.86 (4); Passes per 90 0.84 (4); mv_vs_prior_peak_horizon 0.82 (2); minutes_share_trend_horizon 0.73 (2); PAdj Sliding tackles 0.71 (4) |
| DEF | XGB | mv_log_last_horizon 0.99 (4); age_at_first_observed_rs 0.96 (4); Progressive passes per 90 0.84 (4); Long passes per 90 0.80 (2); PAdj Sliding tackles 0.76 (4); tier1_minutes_share_horizon 0.72 (4); minutes_share_trend_horizon 0.68 (2); minutes_share_horizon 0.66 (4) |
| DEF | MLP | age_at_first_observed_rs 0.97 (4); mv_log_last_horizon 0.96 (4); tier1_minutes_share_horizon 0.87 (4); minutes_share_horizon 0.82 (4); Accurate passes, % 0.79 (4); weakest_season_minutes_share_horizon 0.77 (2); xA per 90 0.72 (3); trend_aerial_won_pct 0.68 (2) |
| MID | RF | mv_log_last_horizon 1.00 (4); mv_vs_prior_peak_horizon 0.96 (2); tier1_minutes_share_horizon 0.94 (4); age_at_first_observed_rs 0.91 (4); prior_max_paid_transfer_fee_log_horizon 0.85 (4); Progressive runs per 90 0.77 (4); mv_recent_change_horizon 0.75 (2); minutes_share_horizon 0.75 (3) |
| MID | XGB | mv_log_last_horizon 0.99 (4); age_at_first_observed_rs 0.94 (4); tier1_minutes_share_horizon 0.92 (4); prior_paid_transfers_horizon 0.88 (2); trend_progressive_passes 0.87 (3); trend_padj_interceptions 0.81 (2); Defensive duels won, % 0.81 (3); trend_xg 0.74 (3) |
| MID | MLP | mv_log_last_horizon 0.99 (4); age_at_first_observed_rs 0.95 (4); tier1_minutes_share_horizon 0.91 (4); Shots per 90 0.80 (4); trend_padj_interceptions 0.76 (2); Long passes per 90 0.66 (4); Assists per 90 0.66 (4); Progressive passes per 90 0.65 (3) |
| FWD | RF | mv_log_last_horizon 1.00 (4); inj_days_out_horizon 0.86 (1); mv_vs_prior_peak_horizon 0.86 (1); Progressive runs per 90 0.84 (4); Shots per 90 0.84 (4); xA per 90 0.82 (4); tier1_minutes_share_horizon 0.80 (4); Non-penalty goals per 90 0.77 (4) |
| FWD | XGB | mv_log_last_horizon 1.00 (4); Aerial duels won, % 0.83 (3); Shots per 90 0.81 (4); age_at_first_observed_rs 0.80 (4); trend_dribbles 0.78 (3); mv_vs_prior_peak_horizon 0.77 (1); inj_days_out_horizon 0.71 (1); Offensive duels per 90 0.68 (4) |
| FWD | MLP | mv_log_last_horizon 0.98 (4); mv_vs_prior_peak_horizon 0.97 (1); age_at_first_observed_rs 0.83 (4); Crosses per 90 0.75 (4); Passes to penalty area per 90 0.73 (4); Shots per 90 0.72 (4); tier1_minutes_share_horizon 0.69 (4); Assists per 90 0.67 (4) |

Source: `P18/e15_h2/shap_rank_within_position.csv`.

### 17.3 Perspective 2 — across algorithms within a dataset

| Dataset | Top-6 by mean percentile over RF/XGB/MLP |
|---|---|
| GK_RS1 | age_at_first_observed_rs 1.00; mv_log_last_horizon 0.92; Aerial duels won, % 0.75; minutes_share_horizon 0.75; xG against per 90 0.65; prior_max_paid_transfer_fee_log_horizon 0.57 |
| GK_RS1_2 | mv_log_last_horizon 0.96; age_at_first_observed_rs 0.93; xG against per 90 0.86; tier1_minutes_share_horizon 0.85; minutes_per_appearance_horizon 0.83; trend_clean_sheet_rate 0.82 |
| GK_RS1_3 | mv_log_last_horizon 0.99; tier1_minutes_share_horizon 0.93; Conceded goals per 90 0.85; trend_avg_long_pass_length 0.83; minutes_per_appearance_horizon 0.81; age_at_first_observed_rs 0.76 |
| GK_RS1_5 | mv_log_last_horizon 0.97; Conceded goals per 90 0.95; tier1_minutes_share_horizon 0.93; minutes_per_appearance_horizon 0.85; mv_vs_prior_peak_horizon 0.80; age_at_first_observed_rs 0.71 |
| DEF_RS1 | age_at_first_observed_rs 1.00; mv_log_last_horizon 0.96; PAdj Sliding tackles 0.85; tier1_minutes_share_horizon 0.77; xG per 90 0.71; Defensive duels won, % 0.69 |
| DEF_RS1_2 | mv_log_last_horizon 0.99; age_at_first_observed_rs 0.98; Progressive passes per 90 0.89; tier1_minutes_share_horizon 0.83; minutes_share_horizon 0.78; xG per 90 0.74 |
| DEF_RS1_3 | mv_log_last_horizon 0.99; age_at_first_observed_rs 0.97; Passes per 90 0.84; tier1_minutes_share_horizon 0.82; inj_days_out_horizon 0.74; PAdj Sliding tackles 0.72 |
| DEF_RS1_5 | mv_log_last_horizon 0.98; Passes per 90 0.91; age_at_first_observed_rs 0.89; Progressive passes per 90 0.88; minutes_share_horizon 0.85; tier1_minutes_share_horizon 0.85 |
| MID_RS1 | age_at_first_observed_rs 0.98; mv_log_last_horizon 0.97; tier1_minutes_share_horizon 0.88; Yellow cards per 90 0.77; Long passes per 90 0.73; Non-penalty goals per 90 0.68 |
| MID_RS1_2 | mv_log_last_horizon 1.00; age_at_first_observed_rs 0.95; tier1_minutes_share_horizon 0.94; trend_progressive_passes 0.85; Shots per 90 0.74; trend_xg 0.73 |
| MID_RS1_3 | mv_log_last_horizon 1.00; age_at_first_observed_rs 0.95; tier1_minutes_share_horizon 0.90; Defensive duels won, % 0.83; Accurate passes, % 0.77; minutes_share_horizon 0.75 |
| MID_RS1_5 | mv_log_last_horizon 1.00; tier1_minutes_share_horizon 0.97; Assists per 90 0.87; age_at_first_observed_rs 0.84; minutes_per_appearance_horizon 0.81; Defensive duels won, % 0.79 |
| FWD_RS1 | mv_log_last_horizon 0.99; age_at_first_observed_rs 0.95; Shots per 90 0.94; Assists per 90 0.75; Dribbles per 90 0.75; inj_days_out_horizon 0.70 |
| FWD_RS1_2 | mv_log_last_horizon 0.99; Shots per 90 0.89; Progressive runs per 90 0.86; age_at_first_observed_rs 0.76; xA per 90 0.72; Passes per 90 0.71 |
| FWD_RS1_3 | mv_log_last_horizon 1.00; age_at_first_observed_rs 0.96; Shots per 90 0.92; Passes per 90 0.88; Progressive runs per 90 0.85; Passes to penalty area per 90 0.79 |
| FWD_RS1_5 | mv_log_last_horizon 1.00; tier1_minutes_share_horizon 0.92; minutes_share_horizon 0.89; mv_vs_prior_peak_horizon 0.87; trend_xg 0.78; Non-penalty goals per 90 0.77 |

Source: `P18/e15_h2/shap_rank_within_dataset.csv`.

**SHAP headline.**
- `mv_log_last_horizon` is the single most important feature overall. Its mean percentile is 0.982; it is in the Top-3 in 47/48 cells and the Top-5 in 48/48, and it ranks 1st in its position's within-position ranking for every algorithm except DEF MLP (2nd).
- `age_at_first_observed_rs` follows (0.880; Top-3 in 28/48), then `tier1_minutes_share_horizon` (0.804; Top-3 in 20/48).
- The strongest professional statistics are `Shots per 90` (0.716, MID/FWD), `Conceded goals per 90` (0.715, GK), `xG against per 90` (0.754, GK, 6 cells) and `trend_clean_sheet_rate` (0.757, GK, 6 cells).

---

## 18. H2 — Advanced, Traditional and Development (E15)

### 18.1 Wording, structure and rule

**Exact H2 (current, operative):** *Advanced professional indicators, and information describing the player's development across the observed window, provide substantial explanatory value relative to traditional/basic professional statistics.* The reading is comparative SHAP prominence; it is not an ablation or incremental-value test.

**Comparison structure (taxonomy v2):**
- **Component A:** `ADVANCED_PERFORMANCE` (17) against `TRADITIONAL_OUTPUT` (22).
- **Component D:** the 16 development features, in 4 sub-domains, against `TRADITIONAL_OUTPUT` where both are eligible (RS1_2+).

**The five pre-specified summaries per component:**
1. Top-3/Top-5 frequency (cells, and the rate per eligible member).
2. The rank-percentile distribution.
3. The contrast, computed per cell as the difference of family mean percentiles, only where both families have ≥ 1 eligible member, then aggregated by cell, position, horizon, algorithm and overall.
4. Sign consistency within each position across algorithms and horizons.
5. Selection frequency.

"Prominent" means at or above the 0.5 midpoint, a property of the scale rather than a chosen cut-point.

**Integration (a frozen conjunction):** both components consistent → *consistent evidence supporting H2*; neither component prominent → *no evidence*; anything else → *mixed evidence*.

### 18.2 Family-level landscape (per member; eligible cells only)

| Family | GK | DEF | MID | FWD | ALL (mean / median; members) |
|---|---|---|---|---|---|
| TRAD | 0.378 | 0.454 | 0.479 | 0.535 | 0.482 / 0.482; 22 |
| ADV | 0.491 | 0.503 | 0.373 | 0.369 | 0.435 / 0.429; 17 |
| DEV | 0.530 | 0.417 | 0.528 | 0.381 | 0.462 / 0.474; 13 |
| CTX | 0.503 | 0.545 | 0.588 | 0.522 | 0.536 / 0.581; 6 |
| MKT | 0.600 | 0.600 | 0.665 | 0.640 | 0.626 / 0.686; 5 |
| PHYS | 0.556 | 0.541 | 0.643 | 0.673 | 0.596 / 0.706; 2 |

Pooled family order: **MKT 0.626 > PHYS 0.596 > CTX 0.536 > TRAD 0.482 > DEV 0.462 > ADV 0.435**. IQRs and medians are in `family_rank_percentile_summary.csv`; for example ADV ALL q25–q75 = 0.211–0.645 and TRAD 0.235–0.727.

**By horizon and by algorithm (derived, member-observation means):**

| Family | RS1 | RS1_2 | RS1_3 | RS1_5 | RF | XGB | MLP |
|---|---|---|---|---|---|---|---|
| TRAD | 0.475 | 0.500 | 0.489 | 0.462 | 0.492 | 0.475 | 0.478 |
| ADV | 0.422 | 0.439 | 0.429 | 0.450 | 0.440 | 0.436 | 0.429 |
| DEV | — | 0.437 | 0.499 | 0.450 | 0.417 | 0.543 | 0.427 |
| CTX | 0.550 | 0.560 | 0.478 | 0.566 | 0.514 | 0.512 | 0.583 |
| MKT | 0.612 | 0.589 | 0.670 | 0.632 | 0.679 | 0.589 | 0.611 |
| PHYS | 0.641 | 0.598 | 0.628 | 0.512 | 0.553 | 0.614 | 0.621 |

**Top-3 / Top-5: cells with a member / eligible cells (rate per eligible member):**

| Family | k | GK | DEF | MID | FWD | ALL |
|---|---|---|---|---|---|---|
| TRAD | 3 | 4/12 (0.083) | 4/12 (0.046) | 1/12 (0.006) | 10/12 (0.064) | 19/48 (0.043) |
| TRAD | 5 | 5/12 (0.104) | 9/12 (0.102) | 7/12 (0.064) | 11/12 (0.147) | 32/48 (0.105) |
| ADV | 3 | 2/12 (0.028) | 3/12 (0.026) | 1/12 (0.010) | 2/12 (0.023) | 8/48 (0.022) |
| ADV | 5 | 8/12 (0.153) | 6/12 (0.088) | 3/12 (0.031) | 3/12 (0.046) | 20/48 (0.076) |
| DEV | 3 | 2/9 (0.056) | 0/9 (0.000) | 2/9 (0.048) | 1/9 (0.026) | 5/36 (0.031) |
| DEV | 5 | 3/9 (0.111) | 0/9 (0.000) | 3/9 (0.095) | 1/9 (0.051) | 7/36 (0.062) |
| CTX | 3 | 9/12 (0.159) | 5/12 (0.088) | 10/12 (0.244) | 3/12 (0.056) | 27/48 (0.132) |
| CTX | 5 | 12/12 (0.254) | 9/12 (0.175) | 11/12 (0.311) | 6/12 (0.148) | 38/48 (0.219) |
| MKT | 3 | 11/12 (0.308) | 12/12 (0.292) | 12/12 (0.333) | 12/12 (0.292) | 47/48 (0.305) |
| MKT | 5 | 12/12 (0.410) | 12/12 (0.354) | 12/12 (0.452) | 12/12 (0.333) | 48/48 (0.384) |
| PHYS | 3 | 6/12 (0.250) | 9/12 (0.375) | 7/12 (0.292) | 6/12 (0.400) | 28/48 (0.322) |
| PHYS | 5 | 8/12 (0.333) | 12/12 (0.500) | 10/12 (0.417) | 7/12 (0.467) | 37/48 (0.425) |

**Selection frequency: fraction of eligible candidates retained across the 16 reported sets / E09 per-fold retention:**

| Family | GK | DEF | MID | FWD | ALL |
|---|---|---|---|---|---|
| TRAD | 0.800 / 0.750 | 0.818 / 0.809 | 0.929 / 0.923 | 1.000 / 0.996 | 0.907 / 0.899 |
| ADV | 0.857 / 0.763 | 0.950 / 0.925 | 0.889 / 0.861 | 0.906 / 0.875 | 0.904 / 0.867 |
| DEV | 0.800 / 0.833 | 0.833 / 0.861 | 0.933 / 0.940 | 0.867 / 0.780 | 0.857 / 0.855 |
| CTX | 0.955 / 0.943 | 0.864 / 0.845 | 0.682 / 0.705 | 0.818 / 0.809 | 0.830 / 0.819 |
| MKT | 0.765 / 0.706 | 0.941 / 0.935 | 0.824 / 0.841 | 0.941 / 0.888 | 0.868 / 0.850 |
| PHYS | 1.000 / 0.938 | 1.000 / 0.950 | 1.000 / 0.975 | 0.625 / 0.625 | 0.906 / 0.868 |

Source: `P18/e15_h2/family_rank_percentile_summary.csv`, `family_topk_frequency.csv`, `family_selection_frequency.csv`; horizon and algorithm columns derived from `shap_rank_within_cell.csv`.

No family is systematically dropped before SHAP: retention is 0.83–0.91 pooled. The lowest are CTX in MID (0.682) and PHYS in FWD (0.625, because `height_cm` fails ANOVA at three FWD horizons).

### 18.3 Component A — ADVANCED vs TRADITIONAL contrast (ADV − TRAD mean percentile)

| Level | Key | mean diff | median diff | sign | cells |
|---|---|---|---|---|---|
| position | GK | +0.1158 | +0.1062 | + | 12 |
| position | DEF | +0.0512 | +0.0390 | + | 12 |
| position | MID | −0.1150 | −0.1251 | − | 12 |
| position | FWD | −0.1666 | −0.1634 | − | 12 |
| horizon | RS1 | −0.0354 | −0.0217 | − | 12 |
| horizon | RS1_2 | −0.0442 | −0.0894 | − | 12 |
| horizon | RS1_3 | −0.0311 | −0.0029 | − | 12 |
| horizon | RS1_5 | −0.0039 | −0.0303 | − | 12 |
| algorithm | RF | −0.0328 | −0.0459 | − | 16 |
| algorithm | XGB | −0.0231 | −0.0553 | − | 16 |
| algorithm | MLP | −0.0301 | −0.0222 | − | 16 |
| **overall** | ALL | **−0.0287** | **−0.0401** | − | 48 |

**Position × horizon (mean diff over the 3 algorithms; derived):**

| Position | RS1 | RS1_2 | RS1_3 | RS1_5 |
|---|---|---|---|---|
| GK | +0.131 | +0.114 | +0.106 | +0.112 |
| DEF | +0.148 | +0.029 | +0.038 | -0.010 |
| MID | -0.227 | -0.137 | -0.035 | -0.061 |
| FWD | -0.193 | -0.183 | -0.234 | -0.057 |

**Position × algorithm (mean diff over the 4 horizons; derived):**

| Position | RF | XGB | MLP |
|---|---|---|---|
| GK | +0.151 | +0.181 | +0.015 |
| DEF | +0.067 | -0.029 | +0.116 |
| MID | -0.136 | -0.091 | -0.117 |
| FWD | -0.213 | -0.153 | -0.134 |

**Cell-level signs (ADV − TRAD):**

| Position | RS1 | RS1_2 | RS1_3 | RS1_5 |
|---|---|---|---|---|
| GK | RF:+0.00 XGB:+0.24 MLP:+0.16 | RF:+0.21 XGB:+0.23 MLP:-0.10 | RF:+0.06 XGB:+0.21 MLP:+0.05 | RF:+0.34 XGB:+0.05 MLP:-0.05 |
| DEF | RF:-0.01 XGB:+0.12 MLP:+0.33 | RF:+0.03 XGB:-0.03 MLP:+0.09 | RF:+0.12 XGB:-0.05 MLP:+0.05 | RF:+0.13 XGB:-0.16 MLP:-0.00 |
| MID | RF:-0.23 XGB:-0.30 MLP:-0.15 | RF:-0.12 XGB:-0.13 MLP:-0.16 | RF:-0.08 XGB:+0.12 MLP:-0.14 | RF:-0.11 XGB:-0.06 MLP:-0.01 |
| FWD | RF:-0.24 XGB:-0.30 MLP:-0.03 | RF:-0.19 XGB:-0.08 MLP:-0.28 | RF:-0.28 XGB:-0.14 MLP:-0.28 | RF:-0.14 XGB:-0.09 MLP:+0.06 |

Cell-level ADV − TRAD mean-percentile differences: 18 positive, 29 negative, 1 zero (of 48).

**Consistency (sign within position):** GK is uniform + across algorithms (3/3) and horizons (4/4). DEF is **not** uniform (algorithms +2/−1, because XGB is negative; horizons +3/−1, because RS1_5 is negative). MID and FWD are uniform − across algorithms and horizons. In total, 6 of 8 position × dimension groups are uniform in sign.

Source: `P18/e15_h2/advanced_vs_traditional_contrast.csv`, `contrast_consistency.csv`.

### 18.4 Every ADVANCED indicator individually (17)

Columns: eligible cells; pooled mean and median percentile; per-position mean (eligible cells); Top-3/Top-5 cell counts; best rank; horizons in which the feature is in the reported set (summed over positions); E09 per-fold retention; strongest position.

| Feature | Family | Cand. positions | Elig. cells | Pooled mean pct | Pooled median | GK | DEF | MID | FWD | Top-3 / Top-5 cells | Best rank | Horizons in final set | E09 fold retention | Strongest pos. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| xG against per 90 | ADV | GK | 6 | 0.754 | 0.794 | 0.754 (6) | · | · | · | 1 / 4 | 1 | 2/4 | 0.562 | GK |
| Accurate long passes, % | ADV | GK,DEF,MID | 36 | 0.506 | 0.493 | 0.534 (12) | 0.519 (12) | 0.466 (12) | · | 1 / 5 | 3 | 12/12 | 0.946 | GK |
| PAdj Sliding tackles | ADV | DEF,MID | 24 | 0.503 | 0.568 | · | 0.705 (12) | 0.301 (12) | · | 1 / 2 | 3 | 8/8 | 1.000 | DEF |
| Prevented goals per 90 | ADV | GK | 12 | 0.497 | 0.562 | 0.497 (12) | · | · | · | 0 / 0 | 6 | 4/4 | 0.844 | GK |
| Defensive duels won, % | ADV | DEF,MID,FWD | 30 | 0.497 | 0.580 | · | 0.499 (12) | 0.683 (9) | 0.307 (9) | 1 / 2 | 3 | 10/12 | 0.858 | MID |
| Aerial duels won, % | ADV | GK,DEF,MID,FWD | 42 | 0.486 | 0.485 | 0.659 (12) | 0.466 (9) | 0.297 (12) | 0.529 (9) | 2 / 5 | 3 | 14/16 | 0.776 | GK |
| Accurate passes, % | ADV | DEF,MID,FWD | 36 | 0.471 | 0.480 | · | 0.587 (12) | 0.562 (12) | 0.265 (12) | 1 / 2 | 2 | 12/12 | 1.000 | DEF |
| xA per 90 | ADV | DEF,MID,FWD | 33 | 0.452 | 0.405 | · | 0.488 (9) | 0.227 (12) | 0.649 (12) | 1 / 4 | 2 | 11/12 | 0.900 | FWD |
| Save rate, % | ADV | GK | 9 | 0.442 | 0.500 | 0.442 (9) | · | · | · | 0 / 0 | 9 | 3/4 | 0.812 | GK |
| Accurate progressive passes, % | ADV | DEF | 12 | 0.416 | 0.329 | · | 0.416 (12) | · | · | 0 / 1 | 5 | 4/4 | 1.000 | DEF |
| clean_sheet_rate | ADV | GK | 12 | 0.414 | 0.458 | 0.414 (12) | · | · | · | 0 / 1 | 5 | 4/4 | 0.875 | GK |
| xG per 90 | ADV | DEF,MID,FWD | 33 | 0.400 | 0.438 | · | 0.600 (12) | 0.201 (9) | 0.349 (12) | 0 / 1 | 4 | 11/12 | 0.900 | DEF |
| PAdj Interceptions | ADV | DEF,MID,FWD | 33 | 0.356 | 0.257 | · | 0.464 (12) | 0.284 (9) | 0.301 (12) | 0 / 1 | 5 | 11/12 | 0.892 | DEF |
| Successful dribbles, % | ADV | MID,FWD | 18 | 0.333 | 0.239 | · | · | 0.335 (9) | 0.332 (9) | 0 / 0 | 8 | 6/8 | 0.725 | MID |
| Accurate crosses, % | ADV | DEF | 12 | 0.274 | 0.264 | · | 0.274 (12) | · | · | 0 / 0 | 14 | 4/4 | 0.800 | DEF |
| Shots on target, % | ADV | FWD | 12 | 0.236 | 0.257 | · | · | · | 0.236 (12) | 0 / 0 | 18 | 4/4 | 1.000 | FWD |
| Accurate short / medium passes, % | ADV | GK | 9 | 0.177 | 0.125 | 0.177 (9) | · | · | · | 0 / 0 | 11 | 3/4 | 0.375 | GK |

**ADVANCED indicators by horizon and algorithm** (mean percentile; eligible cells in parentheses; "≥0.5 obs." = observations at or above the midpoint):

| Feature | RS1 | RS1_2 | RS1_3 | RS1_5 | RF | XGB | MLP | ≥0.5 obs. |
|---|---|---|---|---|---|---|---|---|
| xG against per 90 | 0.647 (3) | 0.861 (3) | — | — | 0.820 | 0.676 | 0.766 | 5/6 |
| Accurate long passes, % | 0.462 (9) | 0.480 (9) | 0.540 (9) | 0.542 (9) | 0.482 | 0.580 | 0.457 | 18/36 |
| PAdj Sliding tackles | 0.631 (6) | 0.465 (6) | 0.578 (6) | 0.337 (6) | 0.534 | 0.565 | 0.409 | 14/24 |
| Prevented goals per 90 | 0.373 (3) | 0.514 (3) | 0.500 (3) | 0.600 (3) | 0.632 | 0.569 | 0.288 | 7/12 |
| Defensive duels won, % | 0.555 (6) | 0.441 (6) | 0.514 (9) | 0.477 (9) | 0.452 | 0.593 | 0.445 | 16/30 |
| Aerial duels won, % | 0.540 (9) | 0.536 (12) | 0.425 (12) | 0.448 (9) | 0.468 | 0.527 | 0.464 | 21/42 |
| Accurate passes, % | 0.366 (9) | 0.487 (9) | 0.588 (9) | 0.444 (9) | 0.520 | 0.270 | 0.624 | 17/36 |
| xA per 90 | 0.330 (9) | 0.462 (6) | 0.485 (9) | 0.533 (9) | 0.488 | 0.392 | 0.474 | 13/33 |
| Save rate, % | — | 0.472 (3) | 0.333 (3) | 0.520 (3) | 0.492 | 0.437 | 0.397 | 5/9 |
| Accurate progressive passes, % | 0.440 (3) | 0.301 (3) | 0.390 (3) | 0.532 (3) | 0.627 | 0.324 | 0.296 | 5/12 |
| clean_sheet_rate | 0.314 (3) | 0.556 (3) | 0.361 (3) | 0.427 (3) | 0.557 | 0.400 | 0.286 | 3/12 |
| xG per 90 | 0.434 (9) | 0.417 (9) | 0.375 (9) | 0.361 (6) | 0.484 | 0.322 | 0.394 | 14/33 |
| PAdj Interceptions | 0.417 (6) | 0.273 (9) | 0.293 (9) | 0.461 (9) | 0.233 | 0.363 | 0.470 | 10/33 |
| Successful dribbles, % | — | 0.366 (6) | 0.324 (6) | 0.309 (6) | 0.216 | 0.414 | 0.369 | 5/18 |
| Accurate crosses, % | 0.080 (3) | 0.258 (3) | 0.333 (3) | 0.423 (3) | 0.150 | 0.386 | 0.285 | 1/12 |
| Shots on target, % | 0.060 (3) | 0.333 (3) | 0.275 (3) | 0.276 (3) | 0.208 | 0.308 | 0.192 | 0/12 |
| Accurate short / medium passes, % | 0.294 (3) | 0.153 (3) | 0.083 (3) | — | 0.131 | 0.207 | 0.193 | 0/9 |

Source: derived from `P18/e15_h2/shap_rank_within_cell.csv`, `P07/e07_feature_sets/final_feature_sets.json`, `P09/e09_cv_results/feature_selection_stability.csv`.

**Reading.**
- Only `xG against per 90` (GK, 0.754), `Accurate long passes, %` (0.506) and `PAdj Sliding tackles` (0.503; DEF 0.705, MID 0.301) sit at or above the midpoint pooled. `Prevented goals per 90` (0.497) and `Defensive duels won, %` (0.497; MID 0.683) are at it.
- Strongest positions: GK (xGA, Aerial duels won % 0.659, Accurate long passes % 0.534); DEF (PAdj Sliding tackles 0.705, xG 0.600, Accurate passes % 0.587); MID (Defensive duels won % 0.683, Accurate passes % 0.562); FWD (xA 0.649).
- The weakest are `Accurate short / medium passes, %` (GK 0.177), `Shots on target, %` (FWD 0.236) and `Accurate crosses, %` (DEF 0.274). All three are percentages with high binomial noise (§25).

### 18.5 Every BASIC / TRADITIONAL indicator individually (22), for the comparator

| Feature | Family | Cand. positions | Elig. cells | Pooled mean pct | Pooled median | GK | DEF | MID | FWD | Top-3 / Top-5 cells | Best rank | Horizons in final set | E09 fold retention | Strongest pos. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Shots per 90 | TRAD | MID,FWD | 24 | 0.716 | 0.798 | · | · | 0.643 (12) | 0.789 (12) | 4 / 10 | 2 | 8/8 | 1.000 | FWD |
| Conceded goals per 90 | TRAD | GK | 12 | 0.715 | 0.719 | 0.715 (12) | · | · | · | 4 / 5 | 1 | 4/4 | 0.969 | GK |
| Offensive duels per 90 | TRAD | FWD | 12 | 0.595 | 0.643 | · | · | · | 0.595 (12) | 0 / 0 | 7 | 4/4 | 1.000 | FWD |
| Assists per 90 | TRAD | MID,FWD | 24 | 0.571 | 0.612 | · | · | 0.578 (12) | 0.564 (12) | 1 / 6 | 3 | 8/8 | 0.950 | MID |
| Non-penalty goals per 90 | TRAD | MID,FWD | 24 | 0.565 | 0.679 | · | · | 0.545 (12) | 0.585 (12) | 0 / 1 | 5 | 8/8 | 1.000 | FWD |
| Progressive passes per 90 | TRAD | DEF,MID | 21 | 0.558 | 0.640 | · | 0.684 (12) | 0.389 (9) | · | 2 / 5 | 2 | 7/8 | 0.912 | DEF |
| Progressive runs per 90 | TRAD | DEF,MID,FWD | 36 | 0.551 | 0.566 | · | 0.417 (12) | 0.568 (12) | 0.668 (12) | 3 / 4 | 2 | 12/12 | 0.983 | FWD |
| Passes per 90 | TRAD | GK,DEF,MID,FWD | 45 | 0.527 | 0.500 | 0.350 (9) | 0.616 (12) | 0.513 (12) | 0.583 (12) | 4 / 5 | 2 | 15/16 | 0.921 | DEF |
| Passes to penalty area per 90 | TRAD | MID,FWD | 24 | 0.509 | 0.555 | · | · | 0.372 (12) | 0.646 (12) | 0 / 0 | 7 | 8/8 | 1.000 | FWD |
| Smart passes per 90 | TRAD | MID | 12 | 0.463 | 0.529 | · | · | 0.463 (12) | · | 0 / 1 | 5 | 4/4 | 1.000 | MID |
| Dribbles per 90 | TRAD | MID,FWD | 24 | 0.453 | 0.438 | · | · | 0.455 (12) | 0.452 (12) | 0 / 0 | 7 | 8/8 | 1.000 | MID |
| Touches in box per 90 | TRAD | DEF,FWD | 24 | 0.451 | 0.477 | · | 0.392 (12) | · | 0.510 (12) | 0 / 0 | 6 | 8/8 | 0.975 | FWD |
| Yellow cards per 90 | TRAD | DEF,MID | 24 | 0.444 | 0.416 | · | 0.362 (12) | 0.525 (12) | · | 0 / 1 | 4 | 8/8 | 0.975 | MID |
| Goals per 90 | TRAD | DEF | 12 | 0.436 | 0.355 | · | 0.436 (12) | · | · | 0 / 1 | 4 | 4/4 | 1.000 | DEF |
| Shots blocked per 90 | TRAD | DEF | 6 | 0.420 | 0.489 | · | 0.420 (6) | · | · | 0 / 0 | 10 | 2/4 | 0.575 | DEF |
| Crosses per 90 | TRAD | DEF,MID,FWD | 24 | 0.418 | 0.317 | · | 0.500 (6) | 0.138 (6) | 0.517 (12) | 1 / 5 | 3 | 8/12 | 0.708 | FWD |
| Long passes per 90 | TRAD | GK,DEF,MID | 30 | 0.417 | 0.389 | 0.365 (12) | 0.557 (6) | 0.399 (12) | · | 1 / 1 | 3 | 10/12 | 0.661 | DEF |
| Aerial duels per 90 | TRAD | DEF,MID,FWD | 30 | 0.394 | 0.333 | · | 0.156 (6) | 0.512 (12) | 0.395 (12) | 0 / 3 | 4 | 10/12 | 0.867 | MID |
| Defensive duels per 90 | TRAD | DEF,MID,FWD | 33 | 0.367 | 0.351 | · | 0.360 (12) | 0.392 (9) | 0.354 (12) | 0 / 1 | 4 | 11/12 | 0.908 | MID |
| Fouls suffered per 90 | TRAD | FWD | 12 | 0.298 | 0.211 | · | · | · | 0.298 (12) | 0 / 0 | 8 | 4/4 | 0.950 | FWD |
| Average long pass length, m | TRAD | GK | 3 | 0.200 | 0.200 | 0.200 (3) | · | · | · | 0 / 0 | 19 | 1/4 | 0.562 | GK |
| Exits per 90 | TRAD | GK | 12 | 0.118 | 0.083 | 0.118 (12) | · | · | · | 0 / 0 | 15 | 4/4 | 0.812 | GK |

**By horizon and algorithm:**

| Feature | RS1 | RS1_2 | RS1_3 | RS1_5 | RF | XGB | MLP | ≥0.5 obs. |
|---|---|---|---|---|---|---|---|---|
| Shots per 90 | 0.758 (6) | 0.810 (6) | 0.749 (6) | 0.547 (6) | 0.752 | 0.641 | 0.756 | 21/24 |
| Conceded goals per 90 | 0.471 (3) | 0.597 (3) | 0.847 (3) | 0.947 (3) | 0.766 | 0.653 | 0.727 | 10/12 |
| Offensive duels per 90 | 0.464 (3) | 0.573 (3) | 0.667 (3) | 0.676 (3) | 0.611 | 0.675 | 0.499 | 9/12 |
| Assists per 90 | 0.557 (6) | 0.508 (6) | 0.613 (6) | 0.606 (6) | 0.487 | 0.562 | 0.663 | 15/24 |
| Non-penalty goals per 90 | 0.597 (6) | 0.509 (6) | 0.445 (6) | 0.710 (6) | 0.731 | 0.469 | 0.496 | 16/24 |
| Progressive passes per 90 | 0.400 (3) | 0.662 (6) | 0.412 (6) | 0.678 (6) | 0.497 | 0.582 | 0.594 | 11/21 |
| Progressive runs per 90 | 0.498 (9) | 0.607 (9) | 0.677 (9) | 0.422 (9) | 0.633 | 0.524 | 0.497 | 21/36 |
| Passes per 90 | 0.365 (9) | 0.546 (12) | 0.567 (12) | 0.588 (12) | 0.604 | 0.540 | 0.437 | 23/45 |
| Passes to penalty area per 90 | 0.374 (6) | 0.538 (6) | 0.600 (6) | 0.525 (6) | 0.526 | 0.503 | 0.498 | 15/24 |
| Smart passes per 90 | 0.485 (3) | 0.324 (3) | 0.586 (3) | 0.456 (3) | 0.718 | 0.286 | 0.384 | 7/12 |
| Dribbles per 90 | 0.549 (6) | 0.466 (6) | 0.411 (6) | 0.387 (6) | 0.527 | 0.467 | 0.366 | 10/24 |
| Touches in box per 90 | 0.321 (6) | 0.406 (6) | 0.633 (6) | 0.444 (6) | 0.547 | 0.443 | 0.363 | 11/24 |
| Yellow cards per 90 | 0.646 (6) | 0.462 (6) | 0.341 (6) | 0.326 (6) | 0.526 | 0.447 | 0.358 | 9/24 |
| Goals per 90 | 0.360 (3) | 0.323 (3) | 0.505 (3) | 0.559 (3) | 0.600 | 0.385 | 0.324 | 4/12 |
| Shots blocked per 90 | 0.453 (3) | — | — | 0.387 (3) | 0.249 | 0.368 | 0.644 | 3/6 |
| Crosses per 90 | 0.345 (3) | 0.594 (6) | 0.392 (9) | 0.317 (6) | 0.267 | 0.394 | 0.593 | 6/24 |
| Long passes per 90 | 0.628 (6) | 0.368 (9) | 0.376 (9) | 0.342 (6) | 0.243 | 0.424 | 0.584 | 13/30 |
| Aerial duels per 90 | 0.333 (6) | 0.408 (6) | 0.415 (9) | 0.405 (9) | 0.271 | 0.408 | 0.503 | 13/30 |
| Defensive duels per 90 | 0.516 (6) | 0.432 (9) | 0.227 (9) | 0.342 (9) | 0.338 | 0.443 | 0.320 | 9/33 |
| Fouls suffered per 90 | 0.440 (3) | 0.323 (3) | 0.392 (3) | 0.038 (3) | 0.150 | 0.446 | 0.299 | 3/12 |
| Average long pass length, m | — | — | — | 0.200 (3) | 0.200 | 0.120 | 0.280 | 0/3 |
| Exits per 90 | 0.059 (3) | 0.236 (3) | 0.111 (3) | 0.067 (3) | 0.190 | 0.115 | 0.050 | 0/12 |

### 18.6 Component D — every development indicator individually (16)

| Feature | Sub-domain | Family | Cand. positions | Elig. cells | Mean pct | Median | GK | DEF | MID | FWD | RS1_2 | RS1_3 | RS1_5 | Top-3/Top-5 | Horizons in final set | E09 retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| trend_clean_sheet_rate | professional_development | DEV | GK | 6 | 0.757 | 0.771 | 0.757 (6) | · | · | · | 0.819 (3) | 0.694 (3) | — | 1 / 3 | 2/3 | 0.667 |
| trend_dribbles | professional_development | DEV | FWD | 9 | 0.585 | 0.594 | · | · | · | 0.585 (9) | 0.531 (3) | 0.520 (3) | 0.705 (3) | 0 / 1 | 3/3 | 1.000 |
| trend_xg | professional_development | DEV | MID,FWD | 15 | 0.561 | 0.622 | · | · | 0.616 (9) | 0.479 (6) | 0.725 (3) | 0.413 (6) | 0.627 (6) | 1 / 2 | 5/6 | 0.783 |
| trend_save_rate | professional_development | DEV | GK | 6 | 0.528 | 0.458 | 0.528 (6) | · | · | · | 0.403 (3) | — | 0.653 (3) | 0 / 0 | 2/3 | 0.708 |
| trend_progressive_passes | professional_development | DEV | DEF,MID | 18 | 0.522 | 0.593 | · | 0.338 (9) | 0.706 (9) | · | 0.722 (6) | 0.512 (6) | 0.331 (6) | 2 / 3 | 6/6 | 0.933 |
| trend_exits | professional_development | DEV | GK | 6 | 0.497 | 0.458 | 0.497 (6) | · | · | · | — | 0.542 (3) | 0.453 (3) | 0 / 0 | 2/3 | 0.792 |
| trend_padj_interceptions | professional_development | DEV | DEF,MID | 15 | 0.495 | 0.514 | · | 0.358 (9) | 0.702 (6) | · | 0.290 (3) | 0.581 (6) | 0.513 (6) | 0 / 0 | 5/6 | 0.867 |
| trend_avg_long_pass_length | professional_development | DEV | GK | 9 | 0.492 | 0.560 | 0.492 (9) | · | · | · | 0.097 (3) | 0.833 (3) | 0.547 (3) | 1 / 1 | 3/3 | 1.000 |
| trend_aerial_won_pct | professional_development | DEV | DEF | 6 | 0.491 | 0.554 | · | 0.491 (6) | · | · | 0.505 (3) | — | 0.477 (3) | 0 / 0 | 2/3 | 0.733 |
| trend_xa | professional_development | DEV | DEF,MID,FWD | 24 | 0.354 | 0.313 | · | 0.492 (6) | 0.360 (9) | 0.257 (9) | 0.348 (6) | 0.397 (9) | 0.315 (9) | 0 / 0 | 8/9 | 0.822 |
| trend_touches_in_box | professional_development | DEV | FWD | 9 | 0.332 | 0.314 | · | · | · | 0.332 (9) | 0.448 (3) | 0.225 (3) | 0.324 (3) | 0 / 0 | 3/3 | 1.000 |
| trend_defensive_duels_won_pct | professional_development | DEV | DEF | 9 | 0.296 | 0.297 | · | 0.296 (9) | · | · | 0.215 (3) | 0.467 (3) | 0.207 (3) | 0 / 0 | 3/3 | 0.967 |
| minutes_share_trend_horizon | role_development | DEV | GK,DEF,MID,FWD | 30 | 0.405 | 0.385 | 0.440 (9) | 0.659 (6) | 0.314 (9) | 0.237 (6) | 0.270 (9) | 0.499 (9) | 0.437 (12) | 0 / 0 | 10/12 | 0.851 |
| mv_vs_prior_peak_horizon | market_value_development | MKT | GK,DEF,MID,FWD | 18 | 0.654 | 0.751 | 0.800 (3) | 0.555 (6) | 0.574 (6) | 0.867 (3) | — | 0.569 (6) | 0.697 (12) | 4 / 5 | 6/8 | 0.842 |
| mv_recent_change_horizon | market_value_development | MKT | GK,DEF,MID,FWD | 30 | 0.507 | 0.536 | 0.395 (9) | 0.565 (6) | 0.586 (6) | 0.526 (9) | 0.516 (12) | 0.627 (6) | 0.437 (12) | 1 / 2 | 10/12 | 0.728 |
| tier_direction_horizon | competition_tier_development | CTX | GK,DEF,MID,FWD | 30 | 0.165 | 0.014 | 0.173 (9) | 0.196 (9) | 0.009 (3) | 0.178 (9) | 0.041 (9) | 0.196 (12) | 0.248 (9) | 0 / 0 | 10/12 | 0.789 |

**Component D aggregates (E15):**

| Dimension | Observed |
|---|---|
| strength (pooled) | mean 0.445, median 0.464 over **240** member-observations: below the midpoint |
| breadth | **7 of 16** members prominent (≥ 0.5): trend_clean_sheet_rate, trend_dribbles, trend_xg, trend_save_rate, trend_progressive_passes, mv_recent_change_horizon, mv_vs_prior_peak_horizon. 0 members never eligible |
| persistence | RS1_2 mean 0.399 (14 members) · RS1_3 0.468 (14) · RS1_5 0.461 (15). RS1 is structurally absent |
| by position | GK 0.467 · DEF 0.413 · **MID 0.511** · FWD 0.397 |
| by algorithm | RF 0.419 · XGB 0.480 · MLP 0.435 (1 of 7 scopes at or above the midpoint) |
| sub-domains | professional 12 members / 36 cells, mean 0.475 (median 0.486) · role 1 / 30, **0.405** (0.385) · **market-value 2 / 36, 0.562** (0.569) · competition-tier 1 / 30, **0.165** (0.014) |
| contrast vs TRAD (D − TRAD) | overall **−0.0213** (36 cells) · GK **+0.0860** · DEF −0.0572 · MID **+0.0407** · FWD −0.1546 · RS1_2 −0.0811 · RS1_3 +0.0094 · RS1_5 +0.0078 · RF −0.0466 · XGB **+0.0299** · MLP −0.0471 |

**Cell-level D − TRAD signs:**

| Position | RS1_2 | RS1_3 | RS1_5 |
|---|---|---|---|
| GK | RF:-0.12 XGB:-0.10 MLP:-0.01 | RF:+0.26 XGB:+0.40 MLP:+0.21 | RF:+0.15 XGB:+0.02 MLP:-0.02 |
| DEF | RF:-0.07 XGB:-0.10 MLP:-0.08 | RF:+0.03 XGB:+0.00 MLP:+0.02 | RF:-0.07 XGB:-0.23 MLP:-0.02 |
| MID | RF:+0.08 XGB:+0.09 MLP:-0.15 | RF:+0.08 XGB:+0.36 MLP:-0.29 | RF:+0.05 XGB:+0.18 MLP:-0.04 |
| FWD | RF:-0.44 XGB:-0.03 MLP:-0.03 | RF:-0.41 XGB:-0.22 MLP:-0.33 | RF:-0.10 XGB:-0.01 MLP:+0.18 |

Cell-level Component D − TRAD differences: 15 positive, 21 negative, 0 zero (of 36).

**DEVELOPMENT_TREND family members by horizon and algorithm** (the 13 family members; the two MKT and one CTX Component D members are in §19 and §18.8):

| Feature | RS1 | RS1_2 | RS1_3 | RS1_5 | RF | XGB | MLP | ≥0.5 obs. |
|---|---|---|---|---|---|---|---|---|
| trend_clean_sheet_rate | — | 0.819 (3) | 0.694 (3) | — | 0.688 | 0.854 | 0.729 | 6/6 |
| trend_dribbles | — | 0.531 (3) | 0.520 (3) | 0.705 (3) | 0.396 | 0.777 | 0.582 | 5/9 |
| trend_xg | — | 0.725 (3) | 0.413 (6) | 0.627 (6) | 0.555 | 0.689 | 0.438 | 10/15 |
| trend_save_rate | — | 0.403 (3) | — | 0.653 (3) | 0.450 | 0.588 | 0.546 | 3/6 |
| trend_progressive_passes | — | 0.722 (6) | 0.512 (6) | 0.331 (6) | 0.492 | 0.601 | 0.472 | 11/18 |
| trend_exits | — | — | 0.542 (3) | 0.453 (3) | 0.390 | 0.714 | 0.388 | 3/6 |
| trend_padj_interceptions | — | 0.290 (3) | 0.581 (6) | 0.513 (6) | 0.382 | 0.596 | 0.509 | 8/15 |
| trend_avg_long_pass_length | — | 0.097 (3) | 0.833 (3) | 0.547 (3) | 0.519 | 0.493 | 0.464 | 5/9 |
| trend_aerial_won_pct | — | 0.505 (3) | — | 0.477 (3) | 0.227 | 0.563 | 0.684 | 4/6 |
| minutes_share_trend_horizon | — | 0.270 (9) | 0.499 (9) | 0.437 (12) | 0.388 | 0.450 | 0.379 | 13/30 |
| trend_xa | — | 0.348 (6) | 0.397 (9) | 0.315 (9) | 0.325 | 0.462 | 0.275 | 7/24 |
| trend_touches_in_box | — | 0.448 (3) | 0.225 (3) | 0.324 (3) | 0.216 | 0.325 | 0.456 | 2/9 |
| trend_defensive_duels_won_pct | — | 0.215 (3) | 0.467 (3) | 0.207 (3) | 0.497 | 0.286 | 0.105 | 1/9 |

Source: `P18/e15_h2/component_d_members.csv`, `component_d_by_horizon.csv`, `component_d_by_scope.csv`, `component_d_subdomain_summary.csv`, `component_d_vs_traditional_contrast.csv`; per-position, horizon and Top-k columns derived from `shap_rank_within_cell.csv`.

**Development highlights.**
- GK: `trend_clean_sheet_rate` (0.757) is the strongest GK professional indicator alongside xG against.
- MID: `trend_progressive_passes` (0.706) and `trend_padj_interceptions` (0.702) are the strongest MID professional features; `trend_xg` reaches 0.616 in MID.
- FWD: `trend_dribbles` (0.585) is the strongest FWD development feature, although it is built on raw dribbles (§5.5).
- Weak members: `tier_direction_horizon` (median 0.014; ranked last in 15 of its 30 eligible cells and below the 0.10 percentile in 18), `trend_defensive_duels_won_pct` (0.296), `trend_touches_in_box` (0.332), `trend_xa` (0.354).
- `minutes_share_trend_horizon` is prominent only in DEF (0.659).

### 18.7 Position-specific H2 interpretation

- **GK:** advanced indicators are favoured over basic ones (A +0.116, uniform across algorithms and horizons), and development also beats basic (D +0.086). Both of H2's directions hold for goalkeepers. Basic GK statistics are weak except `Conceded goals per 90`.
- **DEF:** advanced beats basic on aggregate (+0.051), but not uniformly (XGB −0.029; RS1_5 −0.010). Development is below basic (−0.057), and the DEF development family is the lowest of the six DEF families (0.417).
- **MID:** basic beats advanced (−0.115, uniform), but **development beats basic (+0.041)** and is at the midpoint (0.511). For midfielders, trend information carries more signal than advanced current quality.
- **FWD:** basic output dominates (A −0.167, D −0.155, both uniform). `Shots per 90`, progressive runs and penalty-area passes outrank expected and success-rate metrics.

### 18.8 Formal verdict (frozen)

```
Component A   mixed evidence
Component D   mixed evidence
INTEGRATED H2 mixed evidence        (frozen conjunction: neither component consistent,
                                     neither 'not prominent')
```

**Rationale A (frozen).** ADV is not prominent pooled (0.435 versus TRAD 0.482; contrast −0.029). The direction, however, varies materially by position: it is + for GK and DEF and − for MID and FWD, each uniform in sign. That matches the pre-specified *mixed* case. *No evidence* was not chosen because the contrast consistently favours advanced indicators in 2 of 4 positions.

**Rationale D (frozen).** Development is not prominent pooled (0.445; contrast −0.021) but is partly prominent: 7/16 members are prominent, the market-value-development sub-domain is at 0.562, professional development is at 0.475 and MID is at 0.511. The contrast changes sign by position (GK +, MID +, DEF −, FWD −).

Source: `FRZ/findings/H2_FINDINGS.md`, `P18/e15_h2/findings/H2_labels.json`, `P18/findings_labels/H2.json`.

### 18.9 Manuscript interpretation (defensible, NORMALIZED-only)

1. In the NORMALIZED models, **professional statistics as a whole are less prominent than market, demographic and exposure information** (MKT, PHYS and CTX rank 1–3 pooled). That is the context in which the A and D contrasts must be read.
2. **Whether "advanced" beats "basic" depends on position.** It does for goalkeepers and, more weakly, defenders. It does not for midfielders and forwards, where volume and output rates (shots, progressive runs, assists) are the more prominent professional signals.
3. **Development information matters selectively.** It matters in its market-value sub-domain and for MID and GK (trend of progressive passes, PAdj interceptions, clean-sheet rate). It does not matter for competition-tier change or for FWD.
4. The verdict is a **SHAP-prominence** statement about these trained models. It is not an incremental-value claim (no ablation), and it is not causal.
5. The results are reported as they are; no symmetry with RAW is implied, and H3 is not performed here.

---

## 19. H2B — Market valuation (declared extension)

### 19.1 Wording and status

**H2B (verbatim):** *Market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory.*
- **Status:** a declared extension (PLAN §23). It lives outside `e18_freeze/results/`; the E18 root was unchanged before and after (168 artefacts both times, root `5b236cb6…` both times, 0 H2B files inside the frozen set).
- `MARKET_VALUATION` is a category-C feature family with **no NBA analogue**, so no H2B claim is attributed to the source study.
- **Method:** E15's rules, unchanged, pointed at the focal family. Nothing was refitted, re-predicted or re-explained; 0 TEST rows were read; no p-values or intervals were computed.
- **Comparators:** the focal contrast is MKT vs TRAD. The secondary contrast is MKT vs ADV (17-member, taxonomy v2); it asks a different question and is not a necessary condition for the label.
- **Framework identity check against E15:** 30 shared cells, 0 mismatches (tolerance 1e-9). Assertion ledger 31/31; self-audit 10/10 CONFIRMED; `validate_h2b.py` 93 PASS / 0 FAIL.

### 19.2 The prominence package (5 components)

| Component | Consistent | Evidence |
|---|---|---|
| 1 standing among all 6 families | yes | pooled rank **1 of 6**; GK 1, DEF 1, MID 1, FWD **2** (PHYS first in FWD); top three pooled MKT, PHYS, CTX |
| 2 rank-percentile level | yes | **mean_observation_weighted 0.6263** (177 member-observations); **mean_cell_weighted 0.6287** (48 cells); median 0.6857; q25 0.3750; q75 0.9545; 114/177 at or above 0.5; GK 0.598, DEF 0.602, MID 0.678, FWD 0.636 |
| 3 Top-3 prominence | yes | a member in the Top-3 in **47/48 cells** (rate per eligible member 0.305); GK 11/12 (0.308), DEF 12/12 (0.292), MID 12/12 (0.333), FWD 12/12 (0.292); Top-5 48/48 (0.384) |
| 4 selection frequency and stability | yes | fraction of horizons retained (member mean): GK 0.650, DEF 0.800, MID 0.700, FWD 0.800; E09 per-fold retention GK 0.710, DEF 0.928, MID 0.848, FWD 0.858 |
| 5 focal contrast vs TRAD | yes | overall mean **+0.1678**, median +0.1909 (48 cells); GK +0.224, DEF +0.149, MID +0.197, FWD +0.101 |

Two different weightings are named, and neither is "the overall mean": `mean_observation_weighted` and `mean_cell_weighted`.

**Per-level mean percentile of the family (cell-weighted):** overall 0.629 · GK 0.598 · DEF 0.602 · MID 0.678 · FWD 0.636 · RS1 0.620 · RS1_2 0.583 · RS1_3 0.680 · RS1_5 0.631 · RF 0.682 · XGB 0.585 · MLP 0.620.

### 19.3 Contrasts

| Level | Key | MKT − TRAD mean (median) | MKT − ADV mean (median) |
|---|---|---|---|
| position | GK | +0.2241 (+0.2357) | +0.1083 (+0.1488) |
| position | DEF | +0.1491 (+0.1849) | +0.0979 (+0.0883) |
| position | MID | +0.1971 (+0.2274) | +0.3121 (+0.3299) |
| position | FWD | +0.1010 (+0.0551) | +0.2677 (+0.2632) |
| horizon | RS1 | +0.1742 (+0.2167) | +0.2096 (+0.2517) |
| horizon | RS1_2 | +0.0990 (+0.0874) | +0.1432 (+0.1507) |
| horizon | RS1_3 | +0.2238 (+0.1807) | +0.2549 (+0.2243) |
| horizon | RS1_5 | +0.1742 (+0.2028) | +0.1782 (+0.1874) |
| algorithm | RF | +0.2100 (+0.2198) | +0.2428 (+0.2496) |
| algorithm | XGB | +0.1273 (+0.0551) | +0.1504 (+0.1775) |
| algorithm | MLP | +0.1661 (+0.1849) | +0.1962 (+0.1925) |
| **overall** | 48 cells | **+0.1678 (+0.1909)**; negative cells 9/48 | **+0.1965 (+0.1925)**; positive cells 41/48 |

**Consistency, kept separate.**
- `agg_all_positive` = **True**: every aggregate focal contrast is positive.
- `strict_subgroup_uniform` = **False**. The single focal subgroup exception is **DEF algorithm = XGB (−)**. For the secondary contrast, GK is not uniform (2+/1− across algorithms; 3+/1− across horizons).

Source: `H2B/data/h2b_mkt_vs_traditional_contrast.csv`, `h2b_mkt_vs_advanced_contrast.csv`, `h2b_contrast_consistency.csv`, `h2b_mkt_percentile_by_level.csv`, `h2b_family_landscape.csv`, `h2b_mkt_topk_prominence.csv`, `h2b_mkt_selection_frequency.csv`, `H2B_FINDINGS.md`.

### 19.4 All five Market indicators individually

| Member | Elig. cells | Mean pct (median; q25–q75) | GK / DEF / MID / FWD (cells) | RS1 / RS1_2 / RS1_3 / RS1_5 | RF / XGB / MLP | Top-3 / Top-5 cells | Best rank | Retention: horizons in final set; E09 folds | Leave-one-out shift of family mean |
|---|---|---|---|---|---|---|---|---|---|
| `mv_log_last_horizon` | 48 | **0.982** (1.000; 0.963–1.000) | 0.960 (12) / 0.980 (12) / 0.992 (12) / 0.994 (12) | 0.960 / 0.984 / 0.994 / 0.989 | 0.994 / 0.979 / 0.972 | **47 / 48** | 1 | 16/16; 1.000 | **+0.132** (family mean without it 0.494) |
| `mv_vs_prior_peak_horizon` | 18 | 0.654 (0.751; 0.504–0.863) | 0.800 (3) / 0.555 (6) / 0.574 (6) / 0.867 (3) | — / — / 0.569 / 0.697 | 0.889 / 0.586 / 0.487 | 4 / 5 | 2 | 6/8; 0.842 | +0.003 |
| `prior_max_paid_transfer_fee_log_horizon` | 45 | 0.558 (0.545; 0.357–0.811) | 0.535 (9) / 0.624 (12) / 0.532 (12) / 0.537 (12) | 0.497 / 0.548 / 0.599 / 0.587 | 0.760 / 0.454 / 0.461 | 2 / 11 | 2 | 15/16; 0.921 | −0.023 |
| `mv_recent_change_horizon` | 30 | 0.507 (0.536; 0.424–0.674) | 0.395 (9) / 0.565 (6) / 0.586 (6) / 0.526 (9) | — / 0.516 / 0.627 / 0.437 | 0.565 / 0.441 / 0.514 | 1 / 2 | 3 | 10/12; 0.728 | −0.024 |
| `prior_paid_transfers_horizon` | 36 | **0.323** (0.251; 0.032–0.534) | 0.184 (6) / 0.236 (12) / 0.445 (6) / 0.418 (12) | 0.303 / 0.296 / 0.309 / 0.388 | 0.147 / 0.360 / 0.461 | 0 / 2 | 5 | 12/16; 0.724 | −0.077 |

The within-position rank of `mv_log_last_horizon` among all features of the position (frozen E15 P1 ranking) is **1st for RF, XGB and MLP in GK, MID and FWD, and 1st/1st/2nd (RF/XGB/MLP) in DEF**. Every member was eligible in every position at position level; per dataset, 3 members exist at RS1 and 4 at RS1_2, because the two change features cannot exist in one season.

Source: `H2B/data/h2b_mkt_member_drivers.csv`, `h2b_mkt_member_by_position.csv`, `h2b_mkt_selection_frequency.csv`, `TABLE_H2B3_member_drivers.csv`.

**`mv_log_last_horizon` remains the dominant member.** It accounts for 27.1% of the family's eligible observations but lifts the family mean from 0.494 to 0.626. Without it (an arithmetic leave-one-out, not an ablation), the remaining four members average **0.494**, just below the midpoint. The H2B prominence is therefore carried largely by the **level** of market value at the end of the window. Peak-relative MV change and the maximum prior fee are moderately prominent. Recent MV change is at the midpoint. The count of prior paid transfers is weak.

### 19.5 Verdict and the target-overlap limitation (mandatory, beside the verdict)

**H2B verdict (frozen, 5 of 5 components consistent): `consistent evidence supporting H2B`.**

**Target-overlap limitation.**
- The target definition contains market-value criteria: Superstar secondary `MV_STANDING`; Elite route 1 `MV_ELITE`; and the positional market-value rank conditions of Elite route 2 (§2.3).
- There is therefore **partial construct overlap** between the MARKET_VALUATION predictors and the outcome.
- This is **not temporal leakage**. Predictor market values are taken inside RS1–RS5; outcome criteria are inside RS6–10. No future information enters X.
- It does mean that H2B is **not independent evidence** that market value predicts football ability or development. Part of the prominence reflects the overlap.
- A second caution: market value is partly a **market-consensus forecast** of the same outcome the model predicts, and `mv_log_last_horizon` is the last observed logged value inside the input window.
- H2B is a statement about **prominence**, not superiority over ADVANCED, and it is **not causal**.

Source: `H2B/H2B_FINDINGS.md`, `H2B/H2B_MARKET_VALUATION_ANALYSIS.md`, `P18/findings_labels/H2B.json`, `P18/SAGI_H2B_RESULT_SUMMARY.md`.

---

## 20. Position-specific complete summaries

**Strongest features per position:** the mean within-cell percentile over the position's 12 SHAP cells, with the number of eligible cells in parentheses. The **professional-only view** filters TRAD, ADV and DEV features out of the same frozen percentiles. It involves no re-ranking.

**GK** — all features, top 8 by mean within-cell percentile over its 12 cells (n eligible cells): mv_log_last_horizon [MKT] 0.96 (12); age_at_first_observed_rs [PHYS] 0.85 (12); mv_vs_prior_peak_horizon [MKT] 0.80 (3); tier1_minutes_share_horizon [CTX] 0.79 (12); trend_clean_sheet_rate [DEV] 0.76 (6); xG against per 90 [ADV] 0.75 (6); minutes_per_appearance_horizon [CTX] 0.73 (12); Conceded goals per 90 [TRAD] 0.72 (12)
  - TRAD top: Conceded goals per 90 0.72 (12); Long passes per 90 0.36 (12); Passes per 90 0.35 (9); Average long pass length, m 0.20 (3)
  - ADV top: xG against per 90 0.75 (6); Aerial duels won, % 0.66 (12); Accurate long passes, % 0.53 (12); Prevented goals per 90 0.50 (12)
  - DEV top: trend_clean_sheet_rate 0.76 (6); trend_save_rate 0.53 (6); trend_exits 0.50 (6); trend_avg_long_pass_length 0.49 (9)
  - Professional-only view (TRAD+ADV+DEV filtered from the same frozen percentiles; no re-ranking): trend_clean_sheet_rate [DEV] 0.76; xG against per 90 [ADV] 0.75; Conceded goals per 90 [TRAD] 0.72; Aerial duels won, % [ADV] 0.66; Accurate long passes, % [ADV] 0.53; trend_save_rate [DEV] 0.53; trend_exits [DEV] 0.50; Prevented goals per 90 [ADV] 0.50
**DEF** — all features, top 8 by mean within-cell percentile over its 12 cells (n eligible cells): mv_log_last_horizon [MKT] 0.98 (12); age_at_first_observed_rs [PHYS] 0.96 (12); tier1_minutes_share_horizon [CTX] 0.82 (12); PAdj Sliding tackles [ADV] 0.70 (12); Progressive passes per 90 [TRAD] 0.68 (12); minutes_share_horizon [CTX] 0.67 (12); minutes_share_trend_horizon [DEV] 0.66 (6); prior_max_paid_transfer_fee_log_horizon [MKT] 0.62 (12)
  - TRAD top: Progressive passes per 90 0.68 (12); Passes per 90 0.62 (12); Long passes per 90 0.56 (6); Crosses per 90 0.50 (6)
  - ADV top: PAdj Sliding tackles 0.70 (12); xG per 90 0.60 (12); Accurate passes, % 0.59 (12); Accurate long passes, % 0.52 (12)
  - DEV top: minutes_share_trend_horizon 0.66 (6); trend_xa 0.49 (6); trend_aerial_won_pct 0.49 (6); trend_padj_interceptions 0.36 (9)
  - Professional-only view (TRAD+ADV+DEV filtered from the same frozen percentiles; no re-ranking): PAdj Sliding tackles [ADV] 0.70; Progressive passes per 90 [TRAD] 0.68; minutes_share_trend_horizon [DEV] 0.66; Passes per 90 [TRAD] 0.62; xG per 90 [ADV] 0.60; Accurate passes, % [ADV] 0.59; Long passes per 90 [TRAD] 0.56; Accurate long passes, % [ADV] 0.52
**MID** — all features, top 8 by mean within-cell percentile over its 12 cells (n eligible cells): mv_log_last_horizon [MKT] 0.99 (12); age_at_first_observed_rs [PHYS] 0.93 (12); tier1_minutes_share_horizon [CTX] 0.92 (12); trend_progressive_passes [DEV] 0.71 (9); trend_padj_interceptions [DEV] 0.70 (6); Defensive duels won, % [ADV] 0.68 (9); minutes_share_horizon [CTX] 0.65 (9); Shots per 90 [TRAD] 0.64 (12)
  - TRAD top: Shots per 90 0.64 (12); Assists per 90 0.58 (12); Progressive runs per 90 0.57 (12); Non-penalty goals per 90 0.55 (12)
  - ADV top: Defensive duels won, % 0.68 (9); Accurate passes, % 0.56 (12); Accurate long passes, % 0.47 (12); Successful dribbles, % 0.33 (9)
  - DEV top: trend_progressive_passes 0.71 (9); trend_padj_interceptions 0.70 (6); trend_xg 0.62 (9); trend_xa 0.36 (9)
  - Professional-only view (TRAD+ADV+DEV filtered from the same frozen percentiles; no re-ranking): trend_progressive_passes [DEV] 0.71; trend_padj_interceptions [DEV] 0.70; Defensive duels won, % [ADV] 0.68; Shots per 90 [TRAD] 0.64; trend_xg [DEV] 0.62; Assists per 90 [TRAD] 0.58; Progressive runs per 90 [TRAD] 0.57; Accurate passes, % [ADV] 0.56
**FWD** — all features, top 8 by mean within-cell percentile over its 12 cells (n eligible cells): mv_log_last_horizon [MKT] 0.99 (12); mv_vs_prior_peak_horizon [MKT] 0.87 (3); Shots per 90 [TRAD] 0.79 (12); age_at_first_observed_rs [PHYS] 0.78 (12); inj_days_out_horizon [CTX] 0.70 (3); tier1_minutes_share_horizon [CTX] 0.69 (12); Progressive runs per 90 [TRAD] 0.67 (12); xA per 90 [ADV] 0.65 (12)
  - TRAD top: Shots per 90 0.79 (12); Progressive runs per 90 0.67 (12); Passes to penalty area per 90 0.65 (12); Offensive duels per 90 0.60 (12)
  - ADV top: xA per 90 0.65 (12); Aerial duels won, % 0.53 (9); xG per 90 0.35 (12); Successful dribbles, % 0.33 (9)
  - DEV top: trend_dribbles 0.59 (9); trend_xg 0.48 (6); trend_touches_in_box 0.33 (9); trend_xa 0.26 (9)
  - Professional-only view (TRAD+ADV+DEV filtered from the same frozen percentiles; no re-ranking): Shots per 90 [TRAD] 0.79; Progressive runs per 90 [TRAD] 0.67; xA per 90 [ADV] 0.65; Passes to penalty area per 90 [TRAD] 0.65; Offensive duels per 90 [TRAD] 0.60; Non-penalty goals per 90 [TRAD] 0.59; trend_dribbles [DEV] 0.59; Passes per 90 [TRAD] 0.58

Source: derived from `P18/e15_h2/shap_rank_within_cell.csv`.

### 20.1 GK — goalkeepers

- **Sample:** N = 135 at every horizon (R/E/S 88/37/10). No cohort changes. TRAIN 108 (70/30/8), TEST 27 (18/7/2). K = 8, SMOTE k = 4. Candidates 21/29/30/30; reported sets 18/25/25/26.
- **Performance (TEST, macro AUC / AP of the best algorithm):** RS1 RF 0.752/0.640 · RS1_2 XGB 0.711/0.536 · RS1_3 RF 0.817 (XGB AP 0.641) · RS1_5 **RF 0.944/0.820**, the best task in the experiment. Mean CV AUC 0.699, the lowest position. TEST − CV AUC is +0.031 on average.
- **Horizon:** mean AUC 0.682 → **0.637** → 0.767 → 0.832, so RS1_2 is worse than RS1 for all four algorithms on both metrics.
- **Algorithms:** the trees lead every horizon (RF 3, XGB 1 on AUC). LOGREG is weakest (0.553–0.757). MLP AP never exceeds its RS1 value.
- **Strongest overall:** `mv_log_last_horizon` 0.96, age 0.85, `mv_vs_prior_peak` 0.80 (3 cells), tier-1 share 0.79.
- **Strongest BASIC:** `Conceded goals per 90` (0.72).
- **Strongest ADVANCED:** `xG against per 90` (0.75; 6 cells), `Aerial duels won, %` (0.66).
- **Strongest DEVELOPMENT:** `trend_clean_sheet_rate` (0.76).
- **H2:** A +0.116 (uniform), D +0.086. **MKT:** family rank 1 (0.600); MKT − TRAD +0.224, the largest of any position.
- **Misclassification:** A 5 / B 3 / C 23 case-rows. True Superstars are mostly predicted Elite (56.2% of true-Superstar cases, summed over cells). Elite→Superstar is relatively frequent (22 of 112 true-Elite cases). Recurring missed Superstars: T. Courtois (15 case-rows), M. Maignan (13).
- **Interpretation (all-feature):** goalkeeper trajectories are signalled by end-of-window market value, age at entry and Top-Five exposure. Long windows (RS1_5) separate classes very well, but on 27 TEST players.
- **Interpretation (professional-only):** shot-stopping-against and clean-sheet indicators (xG against, conceded goals, clean-sheet trend, aerial duels won %) lead. Passing volume and exits are weak. This is the one position where advanced and development information clearly beat basic volume.

### 20.2 DEF — defenders

- **Sample:** N 795/804/801/812. Superstars 23/21/22/22. TEST 160–163 with 4–5 Superstars. K = 10. Candidates 30/39/40/40; reported sets 26/32/36/38.
- **Performance (best, TEST):** RS1 LOGREG AUC 0.760 (XGB AP 0.451) · RS1_2 RF 0.765 (MLP AP 0.438) · RS1_3 XGB 0.848 (MLP AP 0.556) · RS1_5 **RF 0.867 / 0.560**. Mean CV AUC is the highest of any position (0.794), but mean CV AP is low (0.550). Mean TEST AP is the lowest of any position (cell range 0.42–0.56). TEST − CV AP averages −0.076.
- **Horizon:** mean AUC 0.741 → 0.740 → 0.820 → 0.830. Flat to RS1_2, then up.
- **Algorithms:** leadership is spread (LOGREG, RF ×2, XGB on AUC). LOGREG leads RS1.
- **Strongest overall:** `mv_log_last_horizon` 0.98, age 0.96, tier-1 share 0.82.
- **Strongest BASIC:** `Progressive passes per 90` 0.68 (kept raw as an aggregation partner in DEF), `Passes per 90` 0.62 (also raw).
- **Strongest ADVANCED:** `PAdj Sliding tackles` 0.70, `xG per 90` 0.60, `Accurate passes, %` 0.59.
- **Strongest DEVELOPMENT:** `minutes_share_trend_horizon` 0.66. The DEV family is the lowest of DEF's six families (0.417).
- **H2:** A +0.051, not uniform (XGB −; RS1_5 −). D −0.057. **MKT:** rank 1 (0.600). The only H2B focal subgroup exception is **DEF XGB (MKT − TRAD negative)**.
- **Misclassification:** B (Regular→Superstar) = **88** case-rows, the most of any position, 50 of them LOGREG. True Superstars are mostly predicted Elite (63.2% of true-Superstar cases). Recurring false alarms: D. Zagadou (9), A. Diallo (7), D. Rugani (7), Alex Sandro (6), M. Bard (6). Recurring missed Superstars: Rúben Dias (16), João Cancelo (16), D. Rice (16, DEF/MID), M. de Ligt (14), D. Alaba (13).
- **Interpretation (all-feature):** defender outcomes are well ranked overall, but the Superstar and Elite classes are poorly separated from Regular: high AUC, low AP.
- **Interpretation (professional-only):** defensive-action quality (sliding tackles PAdj) and build-up volume and quality (progressive passes, passes, accurate passes %) lead. Defender development trends add little.

### 20.3 MID — midfielders

- **Sample:** N 681/664/658/655. Superstars 25/25/24/23. TEST 130–136 with 4–5 Superstars. K = 10. Candidates 32/40/41/41; reported sets 23/35/38/39. MID_RS1 is the least retentive dataset.
- **Performance (best, TEST):** RS1 MLP 0.727/0.452 · RS1_2 RF 0.756 (XGB AP 0.538) · RS1_3 XGB 0.801 (MLP AP 0.562) · RS1_5 **RF 0.897** (XGB AP 0.626).
- **Horizon:** mean AUC 0.683 → 0.745 → 0.777 → 0.887. The **largest horizon gain (+0.203)**, and the only position improving at every step for all algorithms on both co-primary metrics.
- **Algorithms:** MLP leads at RS1. The trees lead later. The inner-score choice matched the TEST AUC leader in all four MID tasks.
- **Strongest overall:** `mv_log_last_horizon` 0.99, age 0.93, tier-1 share 0.92.
- **Strongest BASIC:** `Shots per 90` 0.64, `Assists per 90` 0.58, `Progressive runs per 90` 0.57.
- **Strongest ADVANCED:** `Defensive duels won, %` 0.68, `Accurate passes, %` 0.56.
- **Strongest DEVELOPMENT:** `trend_progressive_passes` 0.71, `trend_padj_interceptions` 0.70, `trend_xg` 0.62.
- **H2:** A **−0.115** (uniform), D **+0.041**, and the Component D scope mean is at the midpoint (0.511). **MKT:** rank 1 (0.665); MKT − ADV +0.312, the largest of any position.
- **Misclassification:** A (Superstar→Regular) = **21**, the most of any position. B = 70. Recurring missed Superstars: M. Ødegaard (26 case-rows, MID/FWD), Bruno Fernandes (20), G. Xhaka (20), F. Valverde (13). Recurring false alarms: Antony, R. Nainggolan, A. Golovin, D. Praet.
- **Interpretation (all-feature):** midfield trajectories become much more predictable with longer windows.
- **Interpretation (professional-only):** the change in progressive passing and interceptions across the window, together with attacking output (shots, assists, progressive runs), outrank current success-rate quality. For midfielders, development information beats advanced quality.

### 20.4 FWD — forwards

- **Sample:** N 490/498/507/499. Superstars 16/18/18/19. TEST 98–103 with 3–5 Superstars. K = 10. Candidates 30/38/39/39; reported sets 29/33/35/36.
- **Performance (best, TEST):** RS1 LOGREG AUC 0.790 (MLP AP 0.602) · RS1_2 XGB 0.829 (LOGREG AP 0.593) · RS1_3 XGB 0.853/0.685 · RS1_5 **XGB 0.886/0.801**. Mean CV AUC 0.775 and AP 0.615, the highest CV AP of any position.
- **Horizon:** mean AUC 0.747 → 0.766 → 0.811 → 0.848. XGB and RF improve steadily (AP +0.315 and +0.280 from RS1 to RS1_5), while LOGREG and MLP AP end below RS1.
- **Algorithms:** XGB leads AUC at RS1_2, RS1_3 and RS1_5. Friedman p_raw < 0.05 at FWD_RS1_3 for both metric families (MLP ranks last), but none survives Holm.
- **Strongest overall:** `mv_log_last_horizon` 0.99, `mv_vs_prior_peak` 0.87 (3 cells), `Shots per 90` 0.79, age 0.78. PHYS is FWD's top family (0.673) and MKT second (0.640).
- **Strongest BASIC:** `Shots per 90` 0.79, `Progressive runs per 90` 0.67, `Passes to penalty area per 90` 0.65.
- **Strongest ADVANCED:** `xA per 90` 0.65. `Shots on target, %` is weak (0.24).
- **Strongest DEVELOPMENT:** `trend_dribbles` 0.59 (computed on raw dribbles).
- **H2:** A **−0.167**, D **−0.155** (both uniform). **MKT:** rank 2.
- **Misclassification:** the highest Superstar hit rate (47.1% of true-Superstar cases correctly classified, summed over cells). A 13 / B 23 / C 36. Recurring missed Superstars: Neymar (10), Mohamed Salah (9), S. Mané (11, FWD/MID), L. Messi (5).
- **Interpretation (all-feature):** forward careers are the most predictable at RS1, and long windows give the strongest Superstar detection.
- **Interpretation (professional-only):** volume and output of attacking actions (shots, progressive runs, penalty-area passes, offensive duels, non-penalty goals) dominate. Expected and success-rate metrics and development trends add comparatively little.

---

## 21. Misclassification analysis (E16)

**Method (PLAN §18.1).** This follows the paper's extreme-error investigation (A). Three exported shapes:

```
A  true Superstar -> predicted Regular        (highest class predicted as lowest)
B  true Regular   -> predicted Superstar      (lowest predicted as highest)
C  true Superstar -> predicted anything else  (missed Superstar; overlaps A by construction)
```

- All four algorithms are covered, including LOGREG.
- Every case stores id, player, position, horizon, algorithm, true and predicted class, p_Regular, p_Elite, p_Superstar, every final-set feature value, and `shap_drivers`. The drivers are the top-3 features by absolute SHAP value for the player's **true** class, from the frozen E14 explanation. **LOGREG rows carry the literal string `SHAP = N/A`** (141/141).
- **Every case traces to an E10 prediction row.** 401 case-rows were exported (A 49, B 184, C 168), forming 352 distinct player × dataset × algorithm case files.
- The analysis is descriptive only and strictly post-hoc: nothing was refitted or re-selected. It is a case-study section, not a statistical one, because TEST has only 2–5 Superstars per dataset.

### 21.1 Counts and rates by cell

| Dataset | Alg. | n TEST | A Sup→Reg | B Reg→Sup | C Sup→not Sup |
|---|---|---|---|---|---|
| GK_RS1 | LOGREG | 27 | 0 (0.0%) | 0 (0.0%) | 2 (7.4%) |
| GK_RS1 | RF | 27 | 1 (3.7%) | 0 (0.0%) | 1 (3.7%) |
| GK_RS1 | XGB | 27 | 0 (0.0%) | 0 (0.0%) | 1 (3.7%) |
| GK_RS1 | MLP | 27 | 1 (3.7%) | 0 (0.0%) | 1 (3.7%) |
| GK_RS1_2 | LOGREG | 27 | 1 (3.7%) | 0 (0.0%) | 2 (7.4%) |
| GK_RS1_2 | RF | 27 | 1 (3.7%) | 0 (0.0%) | 2 (7.4%) |
| GK_RS1_2 | XGB | 27 | 0 (0.0%) | 1 (3.7%) | 1 (3.7%) |
| GK_RS1_2 | MLP | 27 | 0 (0.0%) | 0 (0.0%) | 2 (7.4%) |
| GK_RS1_3 | LOGREG | 27 | 0 (0.0%) | 0 (0.0%) | 1 (3.7%) |
| GK_RS1_3 | RF | 27 | 0 (0.0%) | 0 (0.0%) | 2 (7.4%) |
| GK_RS1_3 | XGB | 27 | 1 (3.7%) | 0 (0.0%) | 1 (3.7%) |
| GK_RS1_3 | MLP | 27 | 0 (0.0%) | 0 (0.0%) | 1 (3.7%) |
| GK_RS1_5 | LOGREG | 27 | 0 (0.0%) | 1 (3.7%) | 2 (7.4%) |
| GK_RS1_5 | RF | 27 | 0 (0.0%) | 0 (0.0%) | 1 (3.7%) |
| GK_RS1_5 | XGB | 27 | 0 (0.0%) | 0 (0.0%) | 1 (3.7%) |
| GK_RS1_5 | MLP | 27 | 0 (0.0%) | 1 (3.7%) | 2 (7.4%) |
| DEF_RS1 | LOGREG | 160 | 0 (0.0%) | 19 (11.9%) | 2 (1.2%) |
| DEF_RS1 | RF | 160 | 2 (1.2%) | 9 (5.6%) | 5 (3.1%) |
| DEF_RS1 | XGB | 160 | 2 (1.2%) | 4 (2.5%) | 5 (3.1%) |
| DEF_RS1 | MLP | 160 | 2 (1.2%) | 5 (3.1%) | 4 (2.5%) |
| DEF_RS1_2 | LOGREG | 162 | 0 (0.0%) | 12 (7.4%) | 4 (2.5%) |
| DEF_RS1_2 | RF | 162 | 0 (0.0%) | 0 (0.0%) | 4 (2.5%) |
| DEF_RS1_2 | XGB | 162 | 2 (1.2%) | 1 (0.6%) | 4 (2.5%) |
| DEF_RS1_2 | MLP | 162 | 0 (0.0%) | 2 (1.2%) | 4 (2.5%) |
| DEF_RS1_3 | LOGREG | 161 | 0 (0.0%) | 14 (8.7%) | 1 (0.6%) |
| DEF_RS1_3 | RF | 161 | 0 (0.0%) | 3 (1.9%) | 4 (2.5%) |
| DEF_RS1_3 | XGB | 161 | 0 (0.0%) | 5 (3.1%) | 2 (1.2%) |
| DEF_RS1_3 | MLP | 161 | 0 (0.0%) | 5 (3.1%) | 2 (1.2%) |
| DEF_RS1_5 | LOGREG | 163 | 0 (0.0%) | 5 (3.1%) | 1 (0.6%) |
| DEF_RS1_5 | RF | 163 | 0 (0.0%) | 0 (0.0%) | 4 (2.5%) |
| DEF_RS1_5 | XGB | 163 | 1 (0.6%) | 1 (0.6%) | 4 (2.5%) |
| DEF_RS1_5 | MLP | 163 | 1 (0.6%) | 3 (1.8%) | 3 (1.8%) |
| MID_RS1 | LOGREG | 136 | 0 (0.0%) | 18 (13.2%) | 4 (2.9%) |
| MID_RS1 | RF | 136 | 4 (2.9%) | 0 (0.0%) | 5 (3.7%) |
| MID_RS1 | XGB | 136 | 3 (2.2%) | 4 (2.9%) | 5 (3.7%) |
| MID_RS1 | MLP | 136 | 2 (1.5%) | 1 (0.7%) | 5 (3.7%) |
| MID_RS1_2 | LOGREG | 132 | 0 (0.0%) | 8 (6.1%) | 2 (1.5%) |
| MID_RS1_2 | RF | 132 | 3 (2.3%) | 0 (0.0%) | 4 (3.0%) |
| MID_RS1_2 | XGB | 132 | 2 (1.5%) | 7 (5.3%) | 3 (2.3%) |
| MID_RS1_2 | MLP | 132 | 0 (0.0%) | 3 (2.3%) | 3 (2.3%) |
| MID_RS1_3 | LOGREG | 130 | 0 (0.0%) | 14 (10.8%) | 3 (2.3%) |
| MID_RS1_3 | RF | 130 | 1 (0.8%) | 0 (0.0%) | 4 (3.1%) |
| MID_RS1_3 | XGB | 130 | 1 (0.8%) | 1 (0.8%) | 4 (3.1%) |
| MID_RS1_3 | MLP | 130 | 0 (0.0%) | 5 (3.8%) | 3 (2.3%) |
| MID_RS1_5 | LOGREG | 130 | 0 (0.0%) | 6 (4.6%) | 1 (0.8%) |
| MID_RS1_5 | RF | 130 | 1 (0.8%) | 0 (0.0%) | 4 (3.1%) |
| MID_RS1_5 | XGB | 130 | 2 (1.5%) | 0 (0.0%) | 3 (2.3%) |
| MID_RS1_5 | MLP | 130 | 2 (1.5%) | 3 (2.3%) | 3 (2.3%) |
| FWD_RS1 | LOGREG | 98 | 0 (0.0%) | 6 (6.1%) | 0 (0.0%) |
| FWD_RS1 | RF | 98 | 0 (0.0%) | 2 (2.0%) | 1 (1.0%) |
| FWD_RS1 | XGB | 98 | 0 (0.0%) | 2 (2.0%) | 1 (1.0%) |
| FWD_RS1 | MLP | 98 | 1 (1.0%) | 3 (3.1%) | 2 (2.0%) |
| FWD_RS1_2 | LOGREG | 100 | 0 (0.0%) | 3 (3.0%) | 1 (1.0%) |
| FWD_RS1_2 | RF | 100 | 1 (1.0%) | 1 (1.0%) | 2 (2.0%) |
| FWD_RS1_2 | XGB | 100 | 2 (2.0%) | 0 (0.0%) | 4 (4.0%) |
| FWD_RS1_2 | MLP | 100 | 2 (2.0%) | 1 (1.0%) | 4 (4.0%) |
| FWD_RS1_3 | LOGREG | 103 | 0 (0.0%) | 2 (1.9%) | 2 (1.9%) |
| FWD_RS1_3 | RF | 103 | 1 (1.0%) | 1 (1.0%) | 3 (2.9%) |
| FWD_RS1_3 | XGB | 103 | 1 (1.0%) | 0 (0.0%) | 3 (2.9%) |
| FWD_RS1_3 | MLP | 103 | 3 (2.9%) | 0 (0.0%) | 5 (4.9%) |
| FWD_RS1_5 | LOGREG | 101 | 1 (1.0%) | 1 (1.0%) | 2 (2.0%) |
| FWD_RS1_5 | RF | 101 | 0 (0.0%) | 0 (0.0%) | 3 (3.0%) |
| FWD_RS1_5 | XGB | 101 | 0 (0.0%) | 0 (0.0%) | 1 (1.0%) |
| FWD_RS1_5 | MLP | 101 | 1 (1.0%) | 1 (1.0%) | 2 (2.0%) |

Source: `P18/e16_misclassification/TABLE_H_misclassification.csv`, `error_rates.csv` (percentages of the realized TEST size).

**By position, horizon and algorithm (case-rows; "TEST rows scored" = Σ n_test over the 16 cells of the level):**

| Level | Key | A | B | C | TEST rows scored |
|---|---|---|---|---|---|
| position | GK | 5 | 3 | 23 | 432 |
| position | DEF | 10 | 88 | 53 | 2584 |
| position | MID | 21 | 70 | 56 | 2112 |
| position | FWD | 13 | 23 | 36 | 1608 |
| horizon | RS1 | 18 | 73 | 44 | 1684 |
| horizon | RS1_2 | 14 | 39 | 46 | 1684 |
| horizon | RS1_3 | 8 | 50 | 41 | 1684 |
| horizon | RS1_5 | 9 | 22 | 37 | 1684 |
| algorithm | LOGREG | 2 | 109 | 30 | 1684 |
| algorithm | RF | 15 | 16 | 49 | 1684 |
| algorithm | XGB | 17 | 26 | 43 | 1684 |
| algorithm | MLP | 15 | 33 | 46 | 1684 |

### 21.2 Confusion patterns on TEST (all classes; summed over cells, derived)

| Scope | Reg→Reg/Eli/Sup | Eli→Reg/Eli/Sup | Sup→Reg/Eli/Sup | Reg correct % | Eli correct % | Sup correct % | Eli→Reg % | Reg→Eli % | Sup→Eli % |
|---|---|---|---|---|---|---|---|---|---|
| GK | 232/53/3 | 51/39/22 | 5/18/9 | 80.6 | 34.8 | 28.1 | 45.5 | 18.4 | 56.2 |
| DEF | 1807/269/88 | 178/133/41 | 10/43/15 | 83.5 | 37.8 | 22.1 | 50.6 | 12.4 | 63.2 |
| MID | 1373/189/70 | 205/142/61 | 21/35/16 | 84.1 | 34.8 | 22.2 | 50.2 | 11.6 | 48.6 |
| FWD | 1031/174/23 | 159/125/28 | 13/23/32 | 84.0 | 40.1 | 47.1 | 51.0 | 14.2 | 33.8 |
| ALL | 4443/685/184 | 593/439/152 | 49/119/72 | 83.6 | 37.1 | 30.0 | 50.1 | 12.9 | 49.6 |

Source: derived from `P18/e10_final_models/confusion_matrices/*.csv`.

- **The most frequent confusion is Elite → Regular: 50.1% of Elite cases.** Elite players are as likely to be called Regular as Elite (37.1%).
- **Missed Superstars go mostly to Elite (49.6%), not Regular (20.4%).** The model usually places a future Superstar in an adjacent class rather than at the extreme. This is consistent with the ordinal structure of the target (no ordinal model is used; see §25).
- Regular → Elite (12.9%) and Regular → Superstar (3.5%) are the main false-positive routes.
- **Every one of the 15 TEST Superstars is a shape-C case in at least one cell** (C covers 15 distinct players). In shape A, 12 distinct Superstars were predicted Regular at least once.

### 21.3 Probability behaviour (descriptive)

| Shape | Case rows | Distinct players | Mean p_Regular | Mean p_Elite | Mean p_Superstar | Median p_Superstar | C rows predicted Elite |
|---|---|---|---|---|---|---|---|
| A | 49 | 12 | 0.683 | 0.226 | 0.091 | 0.045 |  |
| B | 184 | 74 | 0.173 | 0.201 | 0.626 | 0.609 |  |
| C | 168 | 15 | 0.319 | 0.559 | 0.122 | 0.083 | 119 |

Source: derived from `P18/e16_misclassification/extreme_errors.csv`.

- Shape-A errors are confident: mean p_Regular 0.683, median p_Superstar 0.045.
- Shape-B false alarms carry high Superstar probability (mean 0.626).
- Shape-C errors are mostly Elite predictions (119 of 168) with a low Superstar probability (median 0.083).

### 21.4 Error profile by algorithm, horizon and position

- **LOGREG produces most B errors (109 of 184)** and the fewest A errors (2). It over-predicts Superstar, which is consistent with its high Superstar recall (0.459) and low precision (0.180).
- The trees and MLP produce more A and C errors (RF A 15, C 49).
- **Errors fall with horizon:** A 18 → 14 → 8 → 9; B 73 → 39 → 50 → 22; C 44 → 46 → 41 → 37.
- **DEF has the most false alarms (B 88); MID has the most Superstar→Regular errors (A 21).**

### 21.5 Recurring hard cases (descriptive only)

**Missed Superstars (true Superstar; case-rows across cells):**

| Player | Position(s) | Case rows | Shapes | Datasets | Algorithms |
|---|---|---|---|---|---|
| M. Ødegaard | FWD,MID | 26 | AC | 4 | LOGREG,MLP,RF,XGB |
| Bruno Fernandes | MID | 20 | AC | 4 | LOGREG,MLP,RF,XGB |
| G. Xhaka | MID | 20 | AC | 4 | LOGREG,MLP,RF,XGB |
| Rúben Dias | DEF | 16 | C | 4 | LOGREG,MLP,RF,XGB |
| D. Rice | DEF,MID | 16 | AC | 4 | LOGREG,MLP,RF,XGB |
| João Cancelo | DEF | 16 | AC | 4 | LOGREG,MLP,RF,XGB |
| T. Courtois | GK | 15 | AC | 4 | LOGREG,MLP,RF,XGB |
| M. de Ligt | DEF | 14 | AC | 4 | LOGREG,MLP,RF,XGB |
| M. Maignan | GK | 13 | AC | 4 | LOGREG,MLP,RF,XGB |
| F. Valverde | MID | 13 | AC | 4 | LOGREG,MLP,RF,XGB |
| D. Alaba | DEF | 13 | C | 4 | LOGREG,MLP,RF,XGB |
| S. Mané | FWD,MID | 11 | AC | 3 | LOGREG,MLP,RF,XGB |
| Neymar | FWD | 10 | AC | 4 | LOGREG,MLP,RF,XGB |
| Mohamed Salah | FWD | 9 | C | 3 | MLP,RF,XGB |
| L. Messi | FWD | 5 | AC | 2 | MLP,XGB |

**Recurring false alarms (true Regular predicted Superstar):**

| Player | Position(s) | Case rows | Shapes | Datasets | Algorithms |
|---|---|---|---|---|---|
| D. Zagadou | DEF | 9 | B | 3 | LOGREG,MLP,RF,XGB |
| A. Diallo | DEF | 7 | B | 3 | LOGREG,MLP,XGB |
| D. Rugani | DEF | 7 | B | 3 | LOGREG,MLP,RF,XGB |
| Alex Sandro | DEF | 6 | B | 2 | LOGREG,MLP,RF,XGB |
| João Félix | FWD | 6 | B | 2 | LOGREG,MLP,RF,XGB |
| M. Bard | DEF | 6 | B | 3 | LOGREG,MLP,XGB |
| D. Sidibé | DEF | 5 | B | 3 | LOGREG,MLP,RF,XGB |
| L. Kurzawa | DEF | 5 | B | 3 | LOGREG,MLP,RF |
| Antony | MID | 5 | B | 2 | LOGREG,MLP,XGB |
| R. Nainggolan | MID | 4 | B | 3 | LOGREG,MLP |
| A. Golovin | MID | 4 | B | 3 | LOGREG,XGB |
| D. Praet | MID | 4 | B | 2 | LOGREG,XGB |

**Most frequent SHAP drivers in case files (RF/XGB/MLP; true-class attribution):**

- Shape A: mv_log_last_horizon (31); prior_max_paid_transfer_fee_log_horizon (11); Progressive runs per 90 (10); age_at_first_observed_rs (9); Passes per 90 (8); PAdj Sliding tackles (5); Defensive duels won, % (5); tier1_minutes_share_horizon (4)
- Shape B: mv_log_last_horizon (57); age_at_first_observed_rs (30); tier1_minutes_share_horizon (18); Shots per 90 (10); Progressive runs per 90 (9); PAdj Sliding tackles (6); Passes per 90 (6); Accurate passes, % (6)
- Shape C: mv_log_last_horizon (101); prior_max_paid_transfer_fee_log_horizon (35); age_at_first_observed_rs (23); Passes per 90 (20); Progressive runs per 90 (15); PAdj Sliding tackles (13); trend_progressive_passes (12); Defensive duels per 90 (11)

Source: `P18/e16_misclassification/extreme_errors.csv`, `error_case_files/` (352 Markdown case files).

**Profile observations (descriptive; not causal).**
- `mv_log_last_horizon` is the most common driver in all three shapes. Market valuation inside the window pushes both directions of error: high-value Regulars and modestly valued future Superstars.
- Several missed Superstars entered the observation window late or with a delayed rise in value. L. Messi's first observed RS is at age 28 because of the 2015/16 left truncation (§2.1), and age at entry is a strong feature.
- Some false alarms are high-profile early-career players whose RS6–10 standing fell short of the target criteria (e.g. D. Zagadou, D. Rugani, João Félix).
- These readings match the pre-specified qualitative themes: late development, early strength followed by decline, atypical market-value development and left truncation. They are illustrations, not findings with inferential weight.

---

## 22. Statistical analysis (E17)

**The only inferential tests in the NORMALIZED experiment are the Friedman tests of the algorithm question** (PLAN §18.2). H1, H2, H2B and H3 are descriptive by design; no test exists for them.

| Item | Specification |
|---|---|
| Question | do the four algorithms differ in performance within a dataset? |
| Test | Friedman χ² (`scipy.stats.friedmanchisquare`), separately for **Macro F1** and **Macro ROC AUC** (A) |
| Unit / blocks | the persisted, shared **outer validation folds** of the dataset (K = 8 GK, 10 otherwise); columns = LOGREG, RF, XGB, MLP. These are **CV fold metrics, not TEST** |
| H0 / H1 | H0: the four algorithms' fold-level performance distributions are identical (exchangeable ranks within blocks). H1: at least one differs |
| Correction | **Holm** across the 16 omnibus tests **within each metric family**; the two families are corrected separately (C) |
| α | 0.05 on the Holm-adjusted p. Nemenyi post-hoc at α = 0.10 (the paper's 90%) only for significant datasets |
| Computable | 16/16 per family; 0 rows dropped for NaN |
| Effect size | none in the frozen protocol. **Kendall's W = χ²/(n(k−1))** is added below as a *derived* descriptive effect size |

| Metric | Dataset | Blocks (K) | χ²_F | p raw | p Holm | Sig. 0.05 | Kendall W (derived) | Mean fold rank L/RF/X/M (derived, 1=best) |
|---|---|---|---|---|---|---|---|---|
| Macro F1 | GK_RS1 | 8 | 1.654 | 0.6472 | 1.0000 | False | 0.069 | 2.69/2.62/2.69/2.00 |
| Macro F1 | GK_RS1_2 | 8 | 3.316 | 0.3455 | 1.0000 | False | 0.138 | 2.50/3.00/1.88/2.62 |
| Macro F1 | GK_RS1_3 | 8 | 2.221 | 0.5279 | 1.0000 | False | 0.093 | 1.94/2.62/2.81/2.62 |
| Macro F1 | GK_RS1_5 | 8 | 2.680 | 0.4436 | 1.0000 | False | 0.112 | 2.62/2.94/1.94/2.50 |
| Macro F1 | DEF_RS1 | 10 | 0.840 | 0.8399 | 1.0000 | False | 0.028 | 2.20/2.50/2.60/2.70 |
| Macro F1 | DEF_RS1_2 | 10 | 1.200 | 0.7530 | 1.0000 | False | 0.040 | 2.40/2.60/2.20/2.80 |
| Macro F1 | DEF_RS1_3 | 10 | 5.545 | 0.1359 | 1.0000 | False | 0.185 | 1.80/2.55/3.15/2.50 |
| Macro F1 | DEF_RS1_5 | 10 | 3.240 | 0.3561 | 1.0000 | False | 0.108 | 2.80/2.30/2.00/2.90 |
| Macro F1 | MID_RS1 | 10 | 3.840 | 0.2793 | 1.0000 | False | 0.128 | 2.90/2.90/2.10/2.10 |
| Macro F1 | MID_RS1_2 | 10 | 0.600 | 0.8964 | 1.0000 | False | 0.020 | 2.40/2.60/2.70/2.30 |
| Macro F1 | MID_RS1_3 | 10 | 1.000 | 0.8013 | 1.0000 | False | 0.033 | 2.60/2.75/2.45/2.20 |
| Macro F1 | MID_RS1_5 | 10 | 1.440 | 0.6962 | 1.0000 | False | 0.048 | 2.50/2.30/2.30/2.90 |
| Macro F1 | FWD_RS1 | 10 | 1.440 | 0.6962 | 1.0000 | False | 0.048 | 2.70/2.10/2.70/2.50 |
| Macro F1 | FWD_RS1_2 | 10 | 6.600 | 0.0858 | 1.0000 | False | 0.220 | 2.20/2.10/2.30/3.40 |
| Macro F1 | FWD_RS1_3 | 10 | 10.576 | 0.0143 | 0.2281 | False | 0.353 | 2.65/2.10/1.75/3.50 |
| Macro F1 | FWD_RS1_5 | 10 | 2.400 | 0.4936 | 1.0000 | False | 0.080 | 2.90/2.10/2.30/2.70 |
| Macro ROC AUC | GK_RS1 | 8 | 9.450 | 0.0239 | 0.3580 | False | 0.394 | 2.00/3.12/3.25/1.62 |
| Macro ROC AUC | GK_RS1_2 | 8 | 1.050 | 0.7892 | 1.0000 | False | 0.044 | 2.38/2.25/2.88/2.50 |
| Macro ROC AUC | GK_RS1_3 | 8 | 3.150 | 0.3691 | 1.0000 | False | 0.131 | 3.12/2.38/2.50/2.00 |
| Macro ROC AUC | GK_RS1_5 | 8 | 3.076 | 0.3801 | 1.0000 | False | 0.128 | 3.19/2.25/2.25/2.31 |
| Macro ROC AUC | DEF_RS1 | 10 | 1.560 | 0.6685 | 1.0000 | False | 0.052 | 2.50/2.10/2.80/2.60 |
| Macro ROC AUC | DEF_RS1_2 | 10 | 5.640 | 0.1305 | 1.0000 | False | 0.188 | 3.00/2.90/2.30/1.80 |
| Macro ROC AUC | DEF_RS1_3 | 10 | 2.400 | 0.4936 | 1.0000 | False | 0.080 | 2.70/2.30/2.10/2.90 |
| Macro ROC AUC | DEF_RS1_5 | 10 | 4.560 | 0.2070 | 1.0000 | False | 0.152 | 3.00/1.80/2.60/2.60 |
| Macro ROC AUC | MID_RS1 | 10 | 5.160 | 0.1604 | 1.0000 | False | 0.172 | 3.00/2.20/1.90/2.90 |
| Macro ROC AUC | MID_RS1_2 | 10 | 1.200 | 0.7530 | 1.0000 | False | 0.040 | 2.60/2.40/2.20/2.80 |
| Macro ROC AUC | MID_RS1_3 | 10 | 2.520 | 0.4717 | 1.0000 | False | 0.084 | 2.50/2.10/2.40/3.00 |
| Macro ROC AUC | MID_RS1_5 | 10 | 2.160 | 0.5399 | 1.0000 | False | 0.072 | 2.80/2.20/2.20/2.80 |
| Macro ROC AUC | FWD_RS1 | 10 | 1.920 | 0.5892 | 1.0000 | False | 0.064 | 2.50/2.10/2.90/2.50 |
| Macro ROC AUC | FWD_RS1_2 | 10 | 7.200 | 0.0658 | 0.9210 | False | 0.240 | 1.90/2.10/2.70/3.30 |
| Macro ROC AUC | FWD_RS1_3 | 10 | 10.200 | 0.0169 | 0.2710 | False | 0.340 | 2.90/1.60/2.20/3.30 |
| Macro ROC AUC | FWD_RS1_5 | 10 | 4.440 | 0.2177 | 1.0000 | False | 0.148 | 3.00/1.90/2.30/2.80 |

Source: `P18/e17_statistics/friedman_results.csv`, `TABLE_I_statistical_comparison.csv`, `friedman_input/` (W and mean ranks derived).

| Metric | Tests | min p raw | raw p < 0.05 | min p Holm | Holm p < 0.05 |
|---|---|---|---|---|---|
| Macro F1 | 16 | 0.0143 (FWD_RS1_3) | 1 | 0.2281 | 0 |
| Macro ROC AUC | 16 | 0.0169 (FWD_RS1_3) | 2 | 0.2710 | 0 |

**Pooled mean fold ranks over all 152 outer folds (derived; 1 = best):**

| Metric | Blocks (all folds of 16 datasets) | LOGREG | RF | XGB | MLP |
|---|---|---|---|---|---|
| Macro F1 | 152 | 2.49 | 2.49 | 2.37 | 2.65 |
| Macro ROC AUC | 152 | 2.69 | 2.22 | 2.45 | 2.63 |

**Conclusion.**
- **No dataset shows a significant algorithm difference after Holm correction (0/16 Macro F1, 0/16 Macro ROC AUC).** Nemenyi post-hoc tests and critical-difference diagrams were therefore not triggered; `I_friedman_summary.png` is the only E17 figure.
- Uncorrected, FWD_RS1_3 reaches p < 0.05 in both families (F1 p = 0.014; AUC p = 0.017), as does GK_RS1 AUC (p = 0.024). These are not significant after correction.
- **Statistical versus practical significance.** The absence of significance reflects small fold-level differences relative to fold-to-fold variance, with only 8–10 blocks per test (W ≤ 0.39). TEST differences between algorithms within a task can still be practically large: GK_RS1_2 AUC ranges from 0.553 to 0.711, GK_RS1_5 from 0.749 to 0.944, FWD_RS1_3 from 0.736 to 0.853. These are single-holdout point estimates with no inferential claim attached.
- No inferential test was applied to horizons, families or representations.

---

## 23. Robustness and consistency findings (within NORMALIZED)

- **Reproducibility of the machinery.** The leakage mutation test is bit-identical. MLP refit determinism Δ = 0. E08 re-execution of 4 cells gave 84 comparisons and 0 mismatches. The independent E09 reconciliation gave 504 comparisons and 0 mismatches. The SHAP additivity worst case is 1.3e-09.
- **Selection.** The reported sets are fold-stable: mean per-fold retention is 0.77–0.94, and few members are retained in < 50% of folds. AUDIT 09-A shows the final pipelines used exactly the reported sets.
- **CV ↔ TEST agreement.** Median TEST − CV AUC is ≈ 0, with |Δ| > 0.10 in 4/64 cells. AP is systematically lower on TEST (median −0.053).
- **H1 consistency.** Overall AUC is positive in 12/12 contrasts and AP in 11/12. Per position, 7/48 co-primary disagreements. GK at RS1_2 is the recurrent exception.
- **H2 consistency.** The Component A sign is uniform within GK, MID and FWD; DEF is mixed. The Component D sign varies by position and algorithm.
- **H2B consistency.** All 12 aggregate contrasts are positive. One subgroup exception (DEF XGB); 9/48 negative cells.
- **SHAP stability across algorithms.** `mv_log_last_horizon` and `age_at_first_observed_rs` are top-ranked under all three explained algorithms. By algorithm (§18.2), MKT is the top family for RF (0.679). For XGB (PHYS 0.614 vs MKT 0.589) and MLP (PHYS 0.621 vs MKT 0.611), PHYS edges ahead of MKT.
- **Not tested here:** sensitivity to the normalization reference, an alternative (stricter) ANOVA threshold, calibration, ordinal models. All are excluded from the primary study (PLAN §23).

---

## 24. Main NORMALIZED findings (manuscript-ready)

1. **Strong long-window prediction.** With five early-career seasons, sealed-TEST macro ROC AUC reaches 0.944 (GK, RF), 0.897 (MID, RF), 0.886 (FWD, XGB) and 0.867 (DEF, RF). Overall position-stratified AUC at RS1_5 is 0.822–0.884 across algorithms.
2. **Single-season prediction is already above chance but modest.** Overall stratified AUC at RS1 is 0.686–0.741 and AP 0.454–0.494 (baseline 0.337).
3. **H1: consistent evidence supporting H1.** Overall stratified AUC rises from RS1 to every later horizon for all four algorithms (12/12; RS1→RS1_5 +0.082 to +0.198). AP rises in 11/12 (RS1→RS1_5 +0.053 to +0.217). The only exception is MLP AP at RS1_2 (−0.036).
4. **The gain is back-loaded.** RS1→RS1_2 adds ≈ 0 for LOGREG and MLP (AUC +0.001 / +0.0002), and goalkeepers lose performance at RS1_2. Most of the improvement arrives by RS1_3 and RS1_5.
5. **Midfield benefits most from longer windows** (mean AUC +0.203, RS1→RS1_5, monotonic for every algorithm). Forwards are the most predictable at RS1 (mean AUC 0.747).
6. **Tree ensembles are best on average, but no algorithm dominates.** Mean TEST AUC: RF 0.794, XGB 0.793, MLP 0.748, LOGREG 0.744. RF leads 7 datasets and XGB 6 on AUC; XGB leads 7 on AP. LOGREG leads two RS1 tasks.
7. **No significant algorithm difference.** Friedman tests on CV folds give 0/16 (Macro F1) and 0/16 (Macro ROC AUC) significant after Holm correction.
8. **The rare classes remain hard.** Superstar is well ranked (mean one-vs-rest AUC 0.830) but rarely detected by hard labels (mean recall 0.302; zero in 25/64 cells). Elite is the hardest class to rank (mean AUC 0.690), and half of Elite players are predicted Regular.
9. **Errors are mostly "adjacent".** Missed Superstars are predicted Elite about 2.4× as often as Regular (119 vs 49 case-rows; 49.6% vs 20.4% of Superstar cases summed over cells). Every TEST Superstar is missed by at least one model.
10. **LOGREG trades precision for Superstar recall.** It has the highest Superstar recall (0.459) and produces 109 of 184 Regular→Superstar false alarms.
11. **SHAP: market value at the end of the window dominates.** `mv_log_last_horizon` has mean percentile 0.982 and is Top-3 in 47/48 cells, followed by age at first observed season (0.880) and Top-Five minutes share (0.804).
12. **H2: mixed evidence (Component A mixed, Component D mixed).** Advanced indicators are less prominent than basic ones pooled (0.435 vs 0.482; contrast −0.029). By position the contrast favours advanced indicators for GK (+0.116) and DEF (+0.051) and basic ones for MID (−0.115) and FWD (−0.167).
13. **Development information is selectively prominent.** 7 of 16 development features sit at or above the midpoint. The market-value-development sub-domain is at 0.562, but competition-tier development is at 0.165. Development beats basic statistics for GK (+0.086) and MID (+0.041). The strongest trends are clean-sheet rate (GK 0.757), progressive passes (MID 0.706) and PAdj interceptions (MID 0.702).
14. **H2B: consistent evidence supporting H2B (5/5 components).** MARKET_VALUATION is the top family pooled (observation-weighted mean 0.626) and in three of four positions, and exceeds TRAD in every position (overall +0.168). The result is driven by `mv_log_last_horizon`: the other four members average 0.494. It is bounded by partial target overlap.
15. **Position-specific feature landscapes.** Goalkeeper models rely on shot-against and clean-sheet quality, defender models on defensive-action and build-up quality, midfielder models on progressive and defensive trends, forward models on shooting and attacking volume.
16. **Feature selection is permissive, as anticipated.** ANOVA F > 0.4 retains 72–98% of candidates and correlation pruning removes ≤ 2 per dataset. The reported sets have 18–39 features, with mean per-fold retention 0.77–0.94.

---

## 25. Limitations (supported by the NORMALIZED experiment)

**Data**
- **Severe class imbalance** (1 : 5.1 : 22.3). TEST holds only 15 Superstars in total (2–5 per dataset; 2 per GK dataset), so per-cell TEST minority metrics are noisy. GK has 27 TEST players.
- **Coarse positions.** Centre-backs, full-backs and wing-backs are pooled in DEF; wingers and centre-forwards in FWD. Both the normalization reference and the models pool sub-roles.
- **Cohort switching** (158–224 players differ from their RS1 cohort) means per-position horizon comparisons involve changing cohorts. Other-position rows inside a position's PRE file (FWD 418, MID 472, DEF 152, GK 0 distinct rows) were normalized against the file position's reference.
- **League/season coverage.** Eight competitions from 2015/16. Left truncation means some players' "RS1" is not their true debut (e.g. Messi's RS1 at age 28). Right-censored target windows (RS6 to the last available season) are retained.
- **Realized outcome-window length (`t`) is the steepest confounder in the shared design (§2.5).** Realized follow-up ranges from **1 to 5** outcome seasons (**585 / 485 / 360 / 293 / 378** players). The **Superstar** rate rises from **0.34 % at `t = 1` to 11.90 % at `t = 5`** (`t5:t1` ratio **35.0**) and the **Elite** rate from **5.30 % to 38.36 %** (ratio **7.24**), so class standing is **strongly associated with observed outcome-window length**. This is a property of the **shared upstream population and target**, which is hash-identical in both arms — not a NORMALIZED result and not a causal statement — so it acts identically in both representations and **cannot explain any RAW-versus-NORMALIZED difference**. It **must be carried into manuscript interpretation** wherever class prevalence, minority-class performance or Superstar recall is discussed.
- **Trends require ≥ 2 seasons** and are null if any RS value is missing. Component D cannot exist at RS1. Trend features are therefore **absent at RS1 but already present at RS1_2, and still present at RS1_3 and RS1_5**, so the changes observed across RS1_2 → RS1_3 → RS1_5 cannot be attributed merely to trends first appearing (§16).
- **Noisy percentages.** Single-season success percentages are largely binomial noise in several features: FWD shots on target % (85%), DEF accurate crosses % (92%), GK save rate % (74%), GK aerial duels won % (no detectable per-season signal). No shrinkage was applied.

**Methodological**
- **Normalization assumptions.**
  - Season- and position-relative robust z assumes that same-season, same-position peers are the right reference.
  - All eight leagues and both tiers are pooled in one reference, so league strength is not adjusted beyond the season.
  - Results depend on that reference distribution and on the pre-registered transform choices.
- **The normalization parameters are not train-fold-specific.** They come from an external, label-free, season-contemporaneous reference that includes the TEST players' own season rows (≈ 5–6% of reference rows, §5.8). No labels or future seasons are involved, but the representation is fixed before the split.
- **Kept-raw partners and two raw trends.** Raw drift and provider breaks remain in these features. Examples: DEF progressive passes and its trend, FWD dribbles and `trend_dribbles` (the 2024/25 break), MID smart passes (a probable recording change, absorbed per season but possibly not measuring the same thing in 2015/16 and 2025/26).
- **Market value is not normalized** in this representation, so MV inflation across seasons is not adjusted.
- **Permissive ANOVA rule (F > 0.4)** retains features that are close to noise. Pruning is limited to |r| > 0.90, so correlated predictors (e.g. passes and accurate passes %, MV level and MV change) coexist in the models.
- **SHAP attribution under correlation.** The permutation explainer with an independent masker can split or shift credit among correlated features. Rank percentiles are model-specific, and within-cell widths differ.
- **Position-specific pools** make family eligibility unequal: TRAD has 2–4× as many eligible members as ADV. Statistics are per member.
- **The fixed preprocessing order** (SMOTE before scaling, from the source) lets high-variance features dominate SMOTE neighbourhoods.
- **Noisy inner selection.** Single 80/20 inner splits with tiny minority support make inner selection noisy: tie-breaks were needed in 128/608 fold cells and 11/64 final cells.
- **No calibration, no threshold optimisation, no ordinal model**, although the classes are ordered. No confidence intervals are reported for TEST metrics.

**Interpretation**
- **Observational design**; no causal interpretation of any feature's importance.
- **Market-value target overlap** (§19.5): partial construct overlap, not temporal leakage. MV is also a market forecast of the outcome.
- SHAP prominence is not incremental predictive value (no ablation).
- **The H1 gain is not decomposed into mechanisms** — more performance observations, richer context, or more informative / more stable developmental estimates. That decomposition would require an ablation and is **not required for the H1 conclusion** (§16). The horizon axis varies how much early-career history is available, and with it the **forecast origin**, against a fixed target definition and nominal outcome window (§2.2), so nothing here speaks to a different or later outcome window, or to deployment outside the RS1–RS5 observation range.
- NORMALIZED-only findings **cannot establish superiority, equivalence or inferiority relative to RAW**.
- **H3 is not tested in this document.**

---

## 26. What can and cannot yet be claimed

| Can be claimed (NORMALIZED, frozen) | Cannot be claimed yet |
|---|---|
| sealed-TEST performance of all 64 cells and the 16 overall-horizon results | that NORMALIZED improves on (or matches) RAW: that is H3 / E19 |
| H1: consistent evidence (overall), with the stated position-level qualifications | that normalization caused any change in performance, selection or SHAP |
| no significant algorithm difference after Holm (CV folds) | statistical significance for horizon, family or representation effects (no such tests exist) |
| H2: mixed evidence (A mixed, D mixed), with position-specific directions | that advanced or development features add incremental predictive value (no ablation) |
| H2B: consistent evidence of market-valuation prominence | that market value is independent evidence of football ability or development (target overlap) |
| position-specific SHAP landscapes and recurring error cases | causal or individual-level claims about why a player succeeded or failed |
| the NORMALIZED feature-selection and stability behaviour | that selected sets differ from RAW in any particular way (an E19 comparison level) |

**H3 / E19 is the subsequent representation-comparison stage and remains outside the scope of this E00–E18 NORMALIZED master document.** E19 **has since been executed**, validated and sealed as the joint stage (`EXECUTION_STATE.json: "e19_run": true`): verdict **`mixed / partial evidence`**, seal root `1a88227d…2d19d41` over 97 artefacts, 38 pre-execution gates PASS and 20 validation gates PASS. Nothing inside this arm's freeze was changed by it, and no H1, H2 or H2B verdict here is affected. The right-hand column above stands exactly as written **for this document**: those are claims the NORMALIZED master cannot make from its own arm, and each of them is addressed in `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md`.

---

## 27. E18 freeze and reproducibility

| Item | Value |
|---|---|
| What E18 freezes | the complete NORMALIZED result set: `RUN_IDENTITY.json`, `environment_lock.json`, `results_long.csv` (19,612 rows, canonical 16-column schema), `tables/` (Tables A, B, B2, C, D, D2, E1, G, H, I), `figures/` (22 figures), `predictions/` (64 per-cell + 16 pooled), `shap/`, `feature_sets/`, `configurations/` (final configs, fold winners, split, folds, inner splits, K plan, SMOTE plan), `audit/` (assert 10A–10D, audit 09-A, SHAP name and additivity audits, macro cross-check, undefined-metric registers, leakage and weight-routing logs, test evaluation log, E03 fingerprints, E05 hashes), `findings/` (H1, H2, EXPERIMENT_SUMMARY) |
| `n_artefacts` | **168** (plus `ARTEFACT_MANIFEST.csv` and `FROZEN.txt`). By producing step: E10 70, E11 18, E15 18, E14 17, E07 8, E13 7, E05 6, E09 6, E12 3, E00/E03/E06/E08/E16/E17/E18 2 each, E04 1 |
| `root_sha256` | **`5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f`** = sha256 over the manifest lines `path\0size\0sha256\n` |
| Frozen at | 2026-10-20T08:50:28Z; `FROZEN.txt` written last |
| `taxonomy_version` | **2** (ADVANCED_PERFORMANCE 17; no EFFICIENCY_RATE) |
| Amendments in force | PLAN §17.6 two-component H2 (2026-10-11); taxonomy v2 (2026-10-11). Both were applied **before** the NORMALIZED E15 ran |
| Supersedes chain | **none**: the NORMALIZED set was frozen once, directly under taxonomy v2, and `FROZEN.txt` carries no `supersedes_root`. No pre-amendment NORMALIZED Advanced result exists |
| E19 self-sufficiency | PASS: all 11 required inputs present; 64 matched cells and 16 overall-horizon keys; staleness checks E11–E16 true |
| Validators | E00–E07: 744 gates, 0 STOP (synchronisation confirmed 22/22 hashes) · E06 45/45 · E08–E09 `validate_e08_e09.py` 102 PASS / 0 FAIL / 7 RECORDED · E10 56/0 · E11–E18 `validate_e11_e18.py` **109 PASS / 0 FAIL / 0 SKIPPED** · H2B `validate_h2b.py` **93 PASS / 0 FAIL** |
| TEST status | opened once at E10 Phase B (first read 2026-10-20T08:01:38Z); 64 evaluations, one per cell; never re-opened (E11–E18 and H2B read the frozen predictions; H2B read 0 TEST rows) |
| H2B relation | outside `results/`. Before/after: 168/168 artefacts, root unchanged, 0 H2B files inside `results/` |
| Independent re-verification (this document, 2026-10-20) | all 168 manifest digests and sizes recomputed: **0 mismatches**; recomputed root = frozen root; files on disk = manifest + `ARTEFACT_MANIFEST.csv` + `FROZEN.txt` |
| Environment (recorded, not matched) | Python 3.10.11 · numpy 2.2.6 · pandas 2.3.3 · scikit-learn 1.7.2 · scipy 1.15.3 · imbalanced-learn 0.14.2 · xgboost 3.2.0 · tensorflow 2.21.0 · keras 3.12.4 · scikeras 0.13.0 · joblib 1.6.0 · shap 0.49.1 · scikit-posthocs 0.17.1 · matplotlib 3.10.9; Windows 10.0.26200; Intel i7-1165G7 (4C/8T), 15.7 GB RAM; seeds 42; TF op determinism success; CPU-only |
| Deviations from frozen documents | **NONE** (E08–E09, E10, E11–E18, H2B). Implementation-only notes are listed in `P18/SAGI_E11_E18_RESULT_SUMMARY.md` |

**`results_long.csv` composition — documentation of the frozen file, which is itself unchanged.** The frozen `results_long.csv` carries **19,612 rows** in the canonical **16-column schema in fixed order** described above. Rows by producing step:

| step | rows |
|---|---:|
| E09 | 15,456 |
| E10 | 1,344 |
| E11 | 448 |
| E12 | 1,440 |
| E13 | 828 |
| E17 | 96 |
| **TOTAL** | **19,612** |

These six counts **sum exactly to 19,612**, the `results_long_rows` value recorded in `FROZEN.txt` and in §1. This is a read-only description of the existing frozen artefact: no row was added, removed, reordered, recomputed or re-serialized, and the schema and vocabulary description above is unchanged.

**What can still change without invalidating the NORMALIZED experiment:** manuscript text, figure styling made from frozen numbers, derived descriptive summaries clearly labelled as such (like those in this document), and the E19 comparison, which reads the frozen set without altering it.

**What would require an earlier-stage rerun:**
- any change to the POOL values or the normalization: from Stage A, then E00 onward;
- any change to the population, labels, split or folds: E00 onward;
- the selection rule, grids, tie-breaks, tuning criterion or pipelines: E06/E07 onward, with TEST already opened, so this would compromise the seal;
- the metric definitions: E09 onward;
- the SHAP procedure: E14 onward;
- the family map or H2 interpretation rule: E15 and H2B only, plus a re-freeze of E18, as on the RAW side.

Source: `FRZ/FROZEN.txt`, `FRZ/ARTEFACT_MANIFEST.csv`, `P18/audit/E18_SELF_SUFFICIENCY.json`, `P18/VALIDATION_*.json`, `P18/EXECUTION_STATE.json`, `H2B/audit/H2B_FROZEN_SET_UNTOUCHED.json`, `P18/environment_lock.json`.

---

## 28. Manuscript-ready results inventory

### 28.1 Candidate manuscript tables

| # | Suggested title | Columns | Data in this document | Source artefact |
|---|---|---|---|---|
| 1 | Population and class distribution by position and horizon | dataset, N, R/E/S, TRAIN/TEST (R/E/S), K, SMOTE k | §3 | `FRZ/tables/TABLE_A.csv`, `P07/e04_split/realized_split_composition.csv` |
| 1a | Realized outcome-window length and class rates (shared population property; **not** a NORMALIZED result) | `t`, players, Superstar n/%, Elite n/%, Regular n/% | §2.5 | shared upstream artefacts `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` §1–§9, `data/verify_q1_player_level.csv` |
| 2 | Experimental matrix | factor, levels, count | §3 | PLAN §3, §5 |
| 3 | NORMALIZED transformation by position | position, statistics, normalized, kept raw, method counts, reference rows | §5.6, §6.3 | `pre_agg_season_normalized/normalization_parameters.csv` |
| 4 | Feature families (taxonomy v2) and eligibility | family, n, role, eligible per position | §6, §6.2 | `P18/e15_h2/feature_family_map.csv` |
| 5 | Feature-selection selectivity | dataset, candidates, ANOVA pass, pruned, final | §10.2, §10.3 | `FRZ/feature_sets/anova_selectivity_summary.csv` |
| 6 | Final predictive performance (TEST) | dataset × algorithm, macro AUC, AP, F1 | §13.2 | `FRZ/tables/TABLE_D_test_performance.csv` |
| 7 | Best model / configuration per task | dataset, leaders, configuration | §12.1, §13A | `final_configurations.csv`, `TABLE_E1` |
| 8 | Overall horizon performance (H1) | horizon × algorithm, strat. AUC, AP (+ baseline), pooled F1 | §14.1, §16 | `FRZ/tables/TABLE_D2_overall_horizon_performance.csv` |
| 9 | Per-position horizon progression | position × algorithm × horizon | §14.3 | `P18/e13_h1/horizon_performance_by_position.csv` |
| 10 | Algorithm comparison | per dataset and overall ranks, wins | §15 | `FRZ/tables/TABLE_E1_algorithm_comparison.csv`, `win_summary.csv` |
| 11 | Friedman / Holm | metric, dataset, χ², p raw, p Holm | §22 | `FRZ/tables/TABLE_I_statistical_comparison.csv` |
| 12 | H2 family landscape and ADV − TRAD contrast | family × position; contrast by level | §18.2, §18.3 | `family_rank_percentile_summary.csv`, `advanced_vs_traditional_contrast.csv` |
| 13 | H2 individual Advanced and Development indicators | member, cells, percentile, per position, Top-k | §18.4, §18.6 | `shap_rank_within_cell.csv`, `component_d_members.csv` |
| 14 | H2B prominence package and member drivers | component, consistent, evidence; member table | §19 | `H2B/tables/TABLE_H2B1–3` |
| 15 | Position-specific strongest features | position, overall / BASIC / ADV / DEV top features | §20 | `shap_rank_within_position.csv` |
| 16 | Extreme misclassification | dataset × algorithm, A/B/C counts and % | §21.1 | `FRZ/tables/TABLE_H_misclassification.csv` |
| 17 | CV performance (supplementary) | dataset × algorithm, mean ± SD | §13.1 | `FRZ/tables/TABLE_C_cv_performance.csv` |
| 18 | Selection stability (supplementary) | dataset × feature retention | §10.4 | `FRZ/tables/TABLE_B2_selection_stability.csv` |

### 28.2 Figures already produced (no new figures were generated)

| Path | What it shows | Manuscript section | Suitability |
|---|---|---|---|
| `P18/e13_h1/figures/E2_overall_h1_roc_auc.png`, `E2_overall_h1_ap.png` (frozen copies in `FRZ/figures/`) | Figure E2: overall position-stratified macro ROC AUC and macro AP (with baseline) across horizons, per algorithm | Results, H1 | publication |
| `P18/e13_h1/figures/E2_overall_h1_f1.png` | pooled macro F1 across horizons (secondary panel) | Results, H1 | publication (secondary) |
| `P18/e13_h1/figures/E3_position_h1_MACRO_ROC_AUC.png`, `…_MACRO_AVERAGE_PRECISION.png`, `…_MACRO_F1.png` | Figure E3: per-position horizon curves with the cohort caveat | Results, horizons | publication |
| `P18/e12_algorithm_comparison/figures/algo_comparison_roc_auc.png`, `algo_comparison_ap.png` | per-dataset TEST AUC and AP by algorithm | Results, algorithms | publication |
| `P18/e14_shap/figures/F_shap_top3_{RF,XGB,MLP}_{GK,DEF,MID,FWD}.png` (12) | Figure F: Top-3 SHAP stacked bars per dataset, panelled by horizon | Results, SHAP/H2 | publication (select or panel) |
| `P18/e16_misclassification/figures/H2_error_counts.png` | Figure H2: extreme-error counts per algorithm × dataset | Results, misclassification | publication / supplementary |
| `P18/e17_statistics/figures/I_friedman_summary.png` | Friedman raw/Holm p by dataset (no CD diagrams: nothing significant) | Results, statistics | supplementary |
| `H2B/figures/H2B_F1_family_landscape.png` | six-family percentile landscape by position | Extension, H2B | publication (extension) |
| `H2B/figures/H2B_F2_contrasts.png` | MKT − TRAD and MKT − ADV contrasts | Extension, H2B | publication (extension) |
| `H2B/figures/H2B_F3_member_drivers.png` | the five MKT members' percentiles | Extension, H2B | publication (extension) |
| `P09/e09_cv_results/figures/cv_roc_auc_by_dataset.png`, `cv_average_precision_by_dataset.png`, `cv_f1_by_dataset.png` | CV performance by dataset and algorithm | Methods/Supplement | supplementary |
| `P09/e09_cv_results/figures/cv_stability_{GK,DEF,MID,FWD}.png` | per-feature fold-retention heatmaps | Supplement, selection | diagnostic |
| `P07/e07_feature_sets/figures/f_distribution_<DATASET>.png` (16) | ANOVA F distributions with the 0.4 threshold | Supplement, selection | diagnostic |
| `P07/e07_feature_sets/figures/corr_heatmap_<DATASET>.png` (16) | correlation heatmaps of the retained features | Supplement, selection | diagnostic |
| `<POS> normalization research/Family */family_*_visualizations/` | season-by-season reference distributions and transform comparisons | Methods, normalization (supplement) | diagnostic (upstream) |

No stale figure reference was found. Every figure listed exists on disk.

---

## Appendix A — Complete numerical tables

### A.1 CV per-class means (E09)

See §13.1, the second table (all 64 cells).

### A.2 TEST macro metrics (E10)

See §13.2 (all 64 cells).

### A.3 TEST per-class metrics (all 192 rows)

| Dataset | Alg. | Class | n | P | R | F1 | ROC AUC | AP |
|---|---|---|---|---|---|---|---|---|
| GK_RS1 | LOGREG | Regular | 18 | 0.769 | 0.556 | 0.645 | 0.660 | 0.838 |
| GK_RS1 | LOGREG | Elite | 7 | 0.167 | 0.286 | 0.211 | 0.479 | 0.259 |
| GK_RS1 | LOGREG | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.720 | 0.174 |
| GK_RS1 | RF | Regular | 18 | 0.727 | 0.889 | 0.800 | 0.710 | 0.826 |
| GK_RS1 | RF | Elite | 7 | 0.500 | 0.286 | 0.364 | 0.586 | 0.345 |
| GK_RS1 | RF | Superstar | 2 | 1.000 | 0.500 | 0.667 | 0.960 | 0.750 |
| GK_RS1 | XGB | Regular | 18 | 0.714 | 0.833 | 0.769 | 0.722 | 0.851 |
| GK_RS1 | XGB | Elite | 7 | 0.200 | 0.143 | 0.167 | 0.536 | 0.313 |
| GK_RS1 | XGB | Superstar | 2 | 1.000 | 0.500 | 0.667 | 0.900 | 0.643 |
| GK_RS1 | MLP | Regular | 18 | 0.722 | 0.722 | 0.722 | 0.599 | 0.775 |
| GK_RS1 | MLP | Elite | 7 | 0.167 | 0.143 | 0.154 | 0.536 | 0.287 |
| GK_RS1 | MLP | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.780 | 0.577 |
| GK_RS1_2 | LOGREG | Regular | 18 | 0.765 | 0.722 | 0.743 | 0.679 | 0.843 |
| GK_RS1_2 | LOGREG | Elite | 7 | 0.333 | 0.429 | 0.375 | 0.500 | 0.276 |
| GK_RS1_2 | LOGREG | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.480 | 0.106 |
| GK_RS1_2 | RF | Regular | 18 | 0.739 | 0.944 | 0.829 | 0.741 | 0.831 |
| GK_RS1_2 | RF | Elite | 7 | 0.333 | 0.143 | 0.200 | 0.586 | 0.412 |
| GK_RS1_2 | RF | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.800 | 0.341 |
| GK_RS1_2 | XGB | Regular | 18 | 0.812 | 0.722 | 0.765 | 0.790 | 0.897 |
| GK_RS1_2 | XGB | Elite | 7 | 0.375 | 0.429 | 0.400 | 0.664 | 0.481 |
| GK_RS1_2 | XGB | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.680 | 0.229 |
| GK_RS1_2 | MLP | Regular | 18 | 0.750 | 0.667 | 0.706 | 0.636 | 0.810 |
| GK_RS1_2 | MLP | Elite | 7 | 0.200 | 0.286 | 0.235 | 0.529 | 0.288 |
| GK_RS1_2 | MLP | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.560 | 0.117 |
| GK_RS1_3 | LOGREG | Regular | 18 | 0.789 | 0.833 | 0.811 | 0.852 | 0.926 |
| GK_RS1_3 | LOGREG | Elite | 7 | 0.333 | 0.286 | 0.308 | 0.557 | 0.334 |
| GK_RS1_3 | LOGREG | Superstar | 2 | 0.500 | 0.500 | 0.500 | 0.680 | 0.309 |
| GK_RS1_3 | RF | Regular | 18 | 0.800 | 0.889 | 0.842 | 0.840 | 0.864 |
| GK_RS1_3 | RF | Elite | 7 | 0.429 | 0.429 | 0.429 | 0.671 | 0.412 |
| GK_RS1_3 | RF | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.940 | 0.500 |
| GK_RS1_3 | XGB | Regular | 18 | 0.789 | 0.833 | 0.811 | 0.802 | 0.822 |
| GK_RS1_3 | XGB | Elite | 7 | 0.500 | 0.429 | 0.462 | 0.679 | 0.602 |
| GK_RS1_3 | XGB | Superstar | 2 | 0.500 | 0.500 | 0.500 | 0.940 | 0.500 |
| GK_RS1_3 | MLP | Regular | 18 | 0.833 | 0.833 | 0.833 | 0.799 | 0.830 |
| GK_RS1_3 | MLP | Elite | 7 | 0.429 | 0.429 | 0.429 | 0.607 | 0.405 |
| GK_RS1_3 | MLP | Superstar | 2 | 0.500 | 0.500 | 0.500 | 0.840 | 0.361 |
| GK_RS1_5 | LOGREG | Regular | 18 | 0.938 | 0.833 | 0.882 | 0.938 | 0.966 |
| GK_RS1_5 | LOGREG | Elite | 7 | 0.429 | 0.429 | 0.429 | 0.693 | 0.465 |
| GK_RS1_5 | LOGREG | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.640 | 0.163 |
| GK_RS1_5 | RF | Regular | 18 | 1.000 | 0.944 | 0.971 | 0.988 | 0.994 |
| GK_RS1_5 | RF | Elite | 7 | 0.714 | 0.714 | 0.714 | 0.886 | 0.716 |
| GK_RS1_5 | RF | Superstar | 2 | 0.333 | 0.500 | 0.400 | 0.960 | 0.750 |
| GK_RS1_5 | XGB | Regular | 18 | 0.889 | 0.889 | 0.889 | 0.926 | 0.972 |
| GK_RS1_5 | XGB | Elite | 7 | 0.400 | 0.286 | 0.333 | 0.821 | 0.599 |
| GK_RS1_5 | XGB | Superstar | 2 | 0.250 | 0.500 | 0.333 | 0.880 | 0.333 |
| GK_RS1_5 | MLP | Regular | 18 | 0.933 | 0.778 | 0.848 | 0.907 | 0.953 |
| GK_RS1_5 | MLP | Elite | 7 | 0.375 | 0.429 | 0.400 | 0.700 | 0.446 |
| GK_RS1_5 | MLP | Superstar | 2 | 0.000 | 0.000 | 0.000 | 0.640 | 0.150 |
| DEF_RS1 | LOGREG | Regular | 132 | 0.947 | 0.682 | 0.793 | 0.775 | 0.940 |
| DEF_RS1 | LOGREG | Elite | 23 | 0.286 | 0.435 | 0.345 | 0.662 | 0.224 |
| DEF_RS1 | LOGREG | Superstar | 5 | 0.100 | 0.600 | 0.171 | 0.844 | 0.135 |
| DEF_RS1 | RF | Regular | 132 | 0.891 | 0.803 | 0.845 | 0.756 | 0.934 |
| DEF_RS1 | RF | Elite | 23 | 0.310 | 0.391 | 0.346 | 0.709 | 0.271 |
| DEF_RS1 | RF | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.641 | 0.060 |
| DEF_RS1 | XGB | Regular | 132 | 0.875 | 0.902 | 0.888 | 0.748 | 0.935 |
| DEF_RS1 | XGB | Elite | 23 | 0.368 | 0.304 | 0.333 | 0.706 | 0.331 |
| DEF_RS1 | XGB | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.790 | 0.086 |
| DEF_RS1 | MLP | Regular | 132 | 0.863 | 0.856 | 0.859 | 0.732 | 0.915 |
| DEF_RS1 | MLP | Elite | 23 | 0.273 | 0.261 | 0.267 | 0.715 | 0.293 |
| DEF_RS1 | MLP | Superstar | 5 | 0.143 | 0.200 | 0.167 | 0.815 | 0.102 |
| DEF_RS1_2 | LOGREG | Regular | 135 | 0.928 | 0.667 | 0.776 | 0.761 | 0.941 |
| DEF_RS1_2 | LOGREG | Elite | 23 | 0.229 | 0.478 | 0.310 | 0.655 | 0.313 |
| DEF_RS1_2 | LOGREG | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.696 | 0.047 |
| DEF_RS1_2 | RF | Regular | 135 | 0.906 | 0.785 | 0.841 | 0.743 | 0.928 |
| DEF_RS1_2 | RF | Elite | 23 | 0.267 | 0.522 | 0.353 | 0.685 | 0.248 |
| DEF_RS1_2 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.867 | 0.108 |
| DEF_RS1_2 | XGB | Regular | 135 | 0.879 | 0.911 | 0.895 | 0.715 | 0.900 |
| DEF_RS1_2 | XGB | Elite | 23 | 0.350 | 0.304 | 0.326 | 0.656 | 0.279 |
| DEF_RS1_2 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.820 | 0.102 |
| DEF_RS1_2 | MLP | Regular | 135 | 0.892 | 0.919 | 0.905 | 0.789 | 0.935 |
| DEF_RS1_2 | MLP | Elite | 23 | 0.316 | 0.261 | 0.286 | 0.710 | 0.315 |
| DEF_RS1_2 | MLP | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.783 | 0.064 |
| DEF_RS1_3 | LOGREG | Regular | 136 | 0.942 | 0.713 | 0.812 | 0.786 | 0.951 |
| DEF_RS1_3 | LOGREG | Elite | 21 | 0.316 | 0.571 | 0.407 | 0.686 | 0.330 |
| DEF_RS1_3 | LOGREG | Superstar | 4 | 0.150 | 0.750 | 0.250 | 0.900 | 0.184 |
| DEF_RS1_3 | RF | Regular | 136 | 0.897 | 0.897 | 0.897 | 0.791 | 0.946 |
| DEF_RS1_3 | RF | Elite | 21 | 0.318 | 0.333 | 0.326 | 0.760 | 0.348 |
| DEF_RS1_3 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.916 | 0.171 |
| DEF_RS1_3 | XGB | Regular | 136 | 0.931 | 0.890 | 0.910 | 0.817 | 0.953 |
| DEF_RS1_3 | XGB | Elite | 21 | 0.400 | 0.381 | 0.390 | 0.784 | 0.398 |
| DEF_RS1_3 | XGB | Superstar | 4 | 0.182 | 0.500 | 0.267 | 0.944 | 0.233 |
| DEF_RS1_3 | MLP | Regular | 136 | 0.915 | 0.875 | 0.895 | 0.810 | 0.949 |
| DEF_RS1_3 | MLP | Elite | 21 | 0.364 | 0.381 | 0.372 | 0.746 | 0.317 |
| DEF_RS1_3 | MLP | Superstar | 4 | 0.222 | 0.500 | 0.308 | 0.901 | 0.403 |
| DEF_RS1_5 | LOGREG | Regular | 138 | 0.928 | 0.746 | 0.827 | 0.830 | 0.961 |
| DEF_RS1_5 | LOGREG | Elite | 21 | 0.205 | 0.381 | 0.267 | 0.692 | 0.227 |
| DEF_RS1_5 | LOGREG | Superstar | 4 | 0.231 | 0.750 | 0.353 | 0.945 | 0.283 |
| DEF_RS1_5 | RF | Regular | 138 | 0.923 | 0.870 | 0.896 | 0.839 | 0.965 |
| DEF_RS1_5 | RF | Elite | 21 | 0.312 | 0.476 | 0.377 | 0.797 | 0.353 |
| DEF_RS1_5 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.965 | 0.361 |
| DEF_RS1_5 | XGB | Regular | 138 | 0.903 | 0.942 | 0.922 | 0.813 | 0.944 |
| DEF_RS1_5 | XGB | Elite | 21 | 0.375 | 0.286 | 0.324 | 0.760 | 0.308 |
| DEF_RS1_5 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.967 | 0.308 |
| DEF_RS1_5 | MLP | Regular | 138 | 0.905 | 0.899 | 0.902 | 0.768 | 0.938 |
| DEF_RS1_5 | MLP | Elite | 21 | 0.316 | 0.286 | 0.300 | 0.715 | 0.283 |
| DEF_RS1_5 | MLP | Superstar | 4 | 0.143 | 0.250 | 0.182 | 0.869 | 0.191 |
| MID_RS1 | LOGREG | Regular | 108 | 0.907 | 0.722 | 0.804 | 0.762 | 0.918 |
| MID_RS1 | LOGREG | Elite | 23 | 0.304 | 0.304 | 0.304 | 0.573 | 0.234 |
| MID_RS1 | LOGREG | Superstar | 5 | 0.037 | 0.200 | 0.062 | 0.649 | 0.066 |
| MID_RS1 | RF | Regular | 108 | 0.814 | 0.889 | 0.850 | 0.705 | 0.904 |
| MID_RS1 | RF | Elite | 23 | 0.278 | 0.217 | 0.244 | 0.646 | 0.257 |
| MID_RS1 | RF | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.591 | 0.057 |
| MID_RS1 | XGB | Regular | 108 | 0.825 | 0.870 | 0.847 | 0.701 | 0.898 |
| MID_RS1 | XGB | Elite | 23 | 0.200 | 0.130 | 0.158 | 0.633 | 0.244 |
| MID_RS1 | XGB | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.757 | 0.107 |
| MID_RS1 | MLP | Regular | 108 | 0.843 | 0.898 | 0.870 | 0.756 | 0.913 |
| MID_RS1 | MLP | Elite | 23 | 0.316 | 0.261 | 0.286 | 0.679 | 0.309 |
| MID_RS1 | MLP | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.747 | 0.135 |
| MID_RS1_2 | LOGREG | Regular | 102 | 0.882 | 0.735 | 0.802 | 0.789 | 0.927 |
| MID_RS1_2 | LOGREG | Elite | 25 | 0.192 | 0.200 | 0.196 | 0.597 | 0.247 |
| MID_RS1_2 | LOGREG | Superstar | 5 | 0.143 | 0.600 | 0.231 | 0.828 | 0.153 |
| MID_RS1_2 | RF | Regular | 102 | 0.814 | 0.902 | 0.856 | 0.776 | 0.916 |
| MID_RS1_2 | RF | Elite | 25 | 0.267 | 0.160 | 0.200 | 0.698 | 0.320 |
| MID_RS1_2 | RF | Superstar | 5 | 0.250 | 0.200 | 0.222 | 0.795 | 0.234 |
| MID_RS1_2 | XGB | Regular | 102 | 0.864 | 0.745 | 0.800 | 0.774 | 0.919 |
| MID_RS1_2 | XGB | Elite | 25 | 0.286 | 0.320 | 0.302 | 0.643 | 0.328 |
| MID_RS1_2 | XGB | Superstar | 5 | 0.125 | 0.400 | 0.190 | 0.800 | 0.366 |
| MID_RS1_2 | MLP | Regular | 102 | 0.844 | 0.794 | 0.818 | 0.745 | 0.906 |
| MID_RS1_2 | MLP | Elite | 25 | 0.250 | 0.280 | 0.264 | 0.635 | 0.323 |
| MID_RS1_2 | MLP | Superstar | 5 | 0.250 | 0.400 | 0.308 | 0.863 | 0.239 |
| MID_RS1_3 | LOGREG | Regular | 99 | 0.864 | 0.707 | 0.778 | 0.796 | 0.922 |
| MID_RS1_3 | LOGREG | Elite | 27 | 0.333 | 0.333 | 0.333 | 0.676 | 0.371 |
| MID_RS1_3 | LOGREG | Superstar | 4 | 0.045 | 0.250 | 0.077 | 0.720 | 0.170 |
| MID_RS1_3 | RF | Regular | 99 | 0.833 | 0.859 | 0.846 | 0.802 | 0.912 |
| MID_RS1_3 | RF | Elite | 27 | 0.393 | 0.407 | 0.400 | 0.744 | 0.363 |
| MID_RS1_3 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.839 | 0.106 |
| MID_RS1_3 | XGB | Regular | 99 | 0.846 | 0.889 | 0.867 | 0.792 | 0.901 |
| MID_RS1_3 | XGB | Elite | 27 | 0.409 | 0.333 | 0.367 | 0.733 | 0.391 |
| MID_RS1_3 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.877 | 0.134 |
| MID_RS1_3 | MLP | Regular | 99 | 0.844 | 0.818 | 0.831 | 0.797 | 0.922 |
| MID_RS1_3 | MLP | Elite | 27 | 0.333 | 0.296 | 0.314 | 0.746 | 0.444 |
| MID_RS1_3 | MLP | Superstar | 4 | 0.100 | 0.250 | 0.143 | 0.798 | 0.320 |
| MID_RS1_5 | LOGREG | Regular | 99 | 0.955 | 0.848 | 0.898 | 0.924 | 0.975 |
| MID_RS1_5 | LOGREG | Elite | 27 | 0.615 | 0.593 | 0.604 | 0.810 | 0.569 |
| MID_RS1_5 | LOGREG | Superstar | 4 | 0.188 | 0.750 | 0.300 | 0.911 | 0.183 |
| MID_RS1_5 | RF | Regular | 99 | 0.886 | 0.939 | 0.912 | 0.909 | 0.962 |
| MID_RS1_5 | RF | Elite | 27 | 0.625 | 0.556 | 0.588 | 0.886 | 0.706 |
| MID_RS1_5 | RF | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.897 | 0.154 |
| MID_RS1_5 | XGB | Regular | 99 | 0.876 | 0.929 | 0.902 | 0.893 | 0.955 |
| MID_RS1_5 | XGB | Elite | 27 | 0.652 | 0.556 | 0.600 | 0.864 | 0.657 |
| MID_RS1_5 | XGB | Superstar | 4 | 0.500 | 0.250 | 0.333 | 0.921 | 0.266 |
| MID_RS1_5 | MLP | Regular | 99 | 0.883 | 0.919 | 0.901 | 0.895 | 0.958 |
| MID_RS1_5 | MLP | Elite | 27 | 0.700 | 0.519 | 0.596 | 0.891 | 0.655 |
| MID_RS1_5 | MLP | Superstar | 4 | 0.143 | 0.250 | 0.182 | 0.841 | 0.119 |
| FWD_RS1 | LOGREG | Regular | 74 | 0.847 | 0.676 | 0.752 | 0.764 | 0.908 |
| FWD_RS1 | LOGREG | Elite | 21 | 0.308 | 0.381 | 0.340 | 0.646 | 0.375 |
| FWD_RS1 | LOGREG | Superstar | 3 | 0.231 | 1.000 | 0.375 | 0.961 | 0.389 |
| FWD_RS1 | RF | Regular | 74 | 0.824 | 0.824 | 0.824 | 0.680 | 0.842 |
| FWD_RS1 | RF | Elite | 21 | 0.333 | 0.286 | 0.308 | 0.575 | 0.269 |
| FWD_RS1 | RF | Superstar | 3 | 0.333 | 0.667 | 0.444 | 0.944 | 0.344 |
| FWD_RS1 | XGB | Regular | 74 | 0.824 | 0.824 | 0.824 | 0.685 | 0.866 |
| FWD_RS1 | XGB | Elite | 21 | 0.368 | 0.333 | 0.350 | 0.566 | 0.286 |
| FWD_RS1 | XGB | Superstar | 3 | 0.400 | 0.667 | 0.500 | 0.870 | 0.306 |
| FWD_RS1 | MLP | Regular | 74 | 0.800 | 0.811 | 0.805 | 0.678 | 0.878 |
| FWD_RS1 | MLP | Elite | 21 | 0.333 | 0.286 | 0.308 | 0.627 | 0.341 |
| FWD_RS1 | MLP | Superstar | 3 | 0.200 | 0.333 | 0.250 | 0.972 | 0.587 |
| FWD_RS1_2 | LOGREG | Regular | 77 | 0.882 | 0.779 | 0.828 | 0.788 | 0.910 |
| FWD_RS1_2 | LOGREG | Elite | 19 | 0.375 | 0.474 | 0.419 | 0.660 | 0.465 |
| FWD_RS1_2 | LOGREG | Superstar | 4 | 0.375 | 0.750 | 0.500 | 0.844 | 0.403 |
| FWD_RS1_2 | RF | Regular | 77 | 0.865 | 0.831 | 0.848 | 0.777 | 0.924 |
| FWD_RS1_2 | RF | Elite | 19 | 0.409 | 0.474 | 0.439 | 0.725 | 0.396 |
| FWD_RS1_2 | RF | Superstar | 4 | 0.500 | 0.500 | 0.500 | 0.794 | 0.346 |
| FWD_RS1_2 | XGB | Regular | 77 | 0.865 | 0.831 | 0.848 | 0.837 | 0.950 |
| FWD_RS1_2 | XGB | Elite | 19 | 0.348 | 0.421 | 0.381 | 0.737 | 0.389 |
| FWD_RS1_2 | XGB | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.911 | 0.216 |
| FWD_RS1_2 | MLP | Regular | 77 | 0.825 | 0.857 | 0.841 | 0.727 | 0.874 |
| FWD_RS1_2 | MLP | Elite | 19 | 0.333 | 0.316 | 0.324 | 0.667 | 0.354 |
| FWD_RS1_2 | MLP | Superstar | 4 | 0.000 | 0.000 | 0.000 | 0.724 | 0.122 |
| FWD_RS1_3 | LOGREG | Regular | 79 | 0.877 | 0.810 | 0.842 | 0.854 | 0.951 |
| FWD_RS1_3 | LOGREG | Elite | 19 | 0.318 | 0.368 | 0.341 | 0.690 | 0.448 |
| FWD_RS1_3 | LOGREG | Superstar | 5 | 0.375 | 0.600 | 0.462 | 0.884 | 0.453 |
| FWD_RS1_3 | RF | Regular | 79 | 0.849 | 0.924 | 0.885 | 0.838 | 0.939 |
| FWD_RS1_3 | RF | Elite | 19 | 0.462 | 0.316 | 0.375 | 0.758 | 0.362 |
| FWD_RS1_3 | RF | Superstar | 5 | 0.500 | 0.400 | 0.444 | 0.945 | 0.507 |
| FWD_RS1_3 | XGB | Regular | 79 | 0.878 | 0.911 | 0.894 | 0.826 | 0.932 |
| FWD_RS1_3 | XGB | Elite | 19 | 0.500 | 0.474 | 0.486 | 0.769 | 0.433 |
| FWD_RS1_3 | XGB | Superstar | 5 | 0.667 | 0.400 | 0.500 | 0.963 | 0.690 |
| FWD_RS1_3 | MLP | Regular | 79 | 0.835 | 0.899 | 0.866 | 0.771 | 0.904 |
| FWD_RS1_3 | MLP | Elite | 19 | 0.375 | 0.316 | 0.343 | 0.737 | 0.354 |
| FWD_RS1_3 | MLP | Superstar | 5 | 0.000 | 0.000 | 0.000 | 0.702 | 0.174 |
| FWD_RS1_5 | LOGREG | Regular | 77 | 0.889 | 0.831 | 0.859 | 0.831 | 0.945 |
| FWD_RS1_5 | LOGREG | Elite | 19 | 0.435 | 0.526 | 0.476 | 0.737 | 0.345 |
| FWD_RS1_5 | LOGREG | Superstar | 5 | 0.500 | 0.600 | 0.545 | 0.890 | 0.365 |
| FWD_RS1_5 | RF | Regular | 77 | 0.897 | 0.909 | 0.903 | 0.870 | 0.943 |
| FWD_RS1_5 | RF | Elite | 19 | 0.524 | 0.579 | 0.550 | 0.813 | 0.576 |
| FWD_RS1_5 | RF | Superstar | 5 | 1.000 | 0.400 | 0.571 | 0.960 | 0.779 |
| FWD_RS1_5 | XGB | Regular | 77 | 0.905 | 0.870 | 0.887 | 0.865 | 0.950 |
| FWD_RS1_5 | XGB | Elite | 19 | 0.500 | 0.579 | 0.537 | 0.820 | 0.594 |
| FWD_RS1_5 | XGB | Superstar | 5 | 0.800 | 0.800 | 0.800 | 0.975 | 0.859 |
| FWD_RS1_5 | MLP | Regular | 77 | 0.853 | 0.831 | 0.842 | 0.799 | 0.931 |
| FWD_RS1_5 | MLP | Elite | 19 | 0.316 | 0.316 | 0.316 | 0.723 | 0.316 |
| FWD_RS1_5 | MLP | Superstar | 5 | 0.429 | 0.600 | 0.500 | 0.898 | 0.456 |

Source: `P18/e10_final_models/TABLE_D_test_performance.csv`.

### A.4 TEST confusion matrices (64; rows = true class; entries = predicted Regular/Elite/Superstar)

| Dataset | Alg. | true Reg → R/E/S | true Eli → R/E/S | true Sup → R/E/S |
|---|---|---|---|---|
| GK_RS1 | LOGREG | 10/8/0 | 3/2/2 | 0/2/0 |
| GK_RS1 | RF | 16/2/0 | 5/2/0 | 1/0/1 |
| GK_RS1 | XGB | 15/3/0 | 6/1/0 | 0/1/1 |
| GK_RS1 | MLP | 13/5/0 | 4/1/2 | 1/0/1 |
| GK_RS1_2 | LOGREG | 13/5/0 | 3/3/1 | 1/1/0 |
| GK_RS1_2 | RF | 17/1/0 | 5/1/1 | 1/1/0 |
| GK_RS1_2 | XGB | 13/4/1 | 3/3/1 | 0/1/1 |
| GK_RS1_2 | MLP | 12/6/0 | 4/2/1 | 0/2/0 |
| GK_RS1_3 | LOGREG | 15/3/0 | 4/2/1 | 0/1/1 |
| GK_RS1_3 | RF | 16/2/0 | 4/3/0 | 0/2/0 |
| GK_RS1_3 | XGB | 15/3/0 | 3/3/1 | 1/0/1 |
| GK_RS1_3 | MLP | 15/3/0 | 3/3/1 | 0/1/1 |
| GK_RS1_5 | LOGREG | 15/2/1 | 1/3/3 | 0/2/0 |
| GK_RS1_5 | RF | 17/1/0 | 0/5/2 | 0/1/1 |
| GK_RS1_5 | XGB | 16/2/0 | 2/2/3 | 0/1/1 |
| GK_RS1_5 | MLP | 14/3/1 | 1/3/3 | 0/2/0 |
| DEF_RS1 | LOGREG | 90/23/19 | 5/10/8 | 0/2/3 |
| DEF_RS1 | RF | 106/17/9 | 11/9/3 | 2/3/0 |
| DEF_RS1 | XGB | 119/9/4 | 15/7/1 | 2/3/0 |
| DEF_RS1 | MLP | 113/14/5 | 16/6/1 | 2/2/1 |
| DEF_RS1_2 | LOGREG | 90/33/12 | 7/11/5 | 0/4/0 |
| DEF_RS1_2 | RF | 106/29/0 | 11/12/0 | 0/4/0 |
| DEF_RS1_2 | XGB | 123/11/1 | 15/7/1 | 2/2/0 |
| DEF_RS1_2 | MLP | 124/9/2 | 15/6/2 | 0/4/0 |
| DEF_RS1_3 | LOGREG | 97/25/14 | 6/12/3 | 0/1/3 |
| DEF_RS1_3 | RF | 122/11/3 | 14/7/0 | 0/4/0 |
| DEF_RS1_3 | XGB | 121/10/5 | 9/8/4 | 0/2/2 |
| DEF_RS1_3 | MLP | 119/12/5 | 11/8/2 | 0/2/2 |
| DEF_RS1_5 | LOGREG | 103/30/5 | 8/8/5 | 0/1/3 |
| DEF_RS1_5 | RF | 120/18/0 | 10/10/1 | 0/4/0 |
| DEF_RS1_5 | XGB | 130/7/1 | 13/6/2 | 1/3/0 |
| DEF_RS1_5 | MLP | 124/11/3 | 12/6/3 | 1/2/1 |
| MID_RS1 | LOGREG | 78/12/18 | 8/7/8 | 0/4/1 |
| MID_RS1 | RF | 96/12/0 | 18/5/0 | 4/1/0 |
| MID_RS1 | XGB | 94/10/4 | 17/3/3 | 3/2/0 |
| MID_RS1 | MLP | 97/10/1 | 16/6/1 | 2/3/0 |
| MID_RS1_2 | LOGREG | 75/19/8 | 10/5/10 | 0/2/3 |
| MID_RS1_2 | RF | 92/10/0 | 18/4/3 | 3/1/1 |
| MID_RS1_2 | XGB | 76/19/7 | 10/8/7 | 2/1/2 |
| MID_RS1_2 | MLP | 81/18/3 | 15/7/3 | 0/3/2 |
| MID_RS1_3 | LOGREG | 70/15/14 | 11/9/7 | 0/3/1 |
| MID_RS1_3 | RF | 85/14/0 | 16/11/0 | 1/3/0 |
| MID_RS1_3 | XGB | 88/10/1 | 15/9/3 | 1/3/0 |
| MID_RS1_3 | MLP | 81/13/5 | 15/8/4 | 0/3/1 |
| MID_RS1_5 | LOGREG | 84/9/6 | 4/16/7 | 0/1/3 |
| MID_RS1_5 | RF | 93/6/0 | 11/15/1 | 1/3/0 |
| MID_RS1_5 | XGB | 92/7/0 | 11/15/1 | 2/1/1 |
| MID_RS1_5 | MLP | 91/5/3 | 10/14/3 | 2/1/1 |
| FWD_RS1 | LOGREG | 50/18/6 | 9/8/4 | 0/0/3 |
| FWD_RS1 | RF | 61/11/2 | 13/6/2 | 0/1/2 |
| FWD_RS1 | XGB | 61/11/2 | 13/7/1 | 0/1/2 |
| FWD_RS1 | MLP | 60/11/3 | 14/6/1 | 1/1/1 |
| FWD_RS1_2 | LOGREG | 60/14/3 | 8/9/2 | 0/1/3 |
| FWD_RS1_2 | RF | 64/12/1 | 9/9/1 | 1/1/2 |
| FWD_RS1_2 | XGB | 64/13/0 | 8/8/3 | 2/2/0 |
| FWD_RS1_2 | MLP | 66/10/1 | 12/6/1 | 2/2/0 |
| FWD_RS1_3 | LOGREG | 64/13/2 | 9/7/3 | 0/2/3 |
| FWD_RS1_3 | RF | 73/5/1 | 12/6/1 | 1/2/2 |
| FWD_RS1_3 | XGB | 72/7/0 | 9/9/1 | 1/2/2 |
| FWD_RS1_3 | MLP | 71/8/0 | 11/6/2 | 3/2/0 |
| FWD_RS1_5 | LOGREG | 64/12/1 | 7/10/2 | 1/1/3 |
| FWD_RS1_5 | RF | 70/7/0 | 8/11/0 | 0/3/2 |
| FWD_RS1_5 | XGB | 67/10/0 | 7/11/1 | 0/1/4 |
| FWD_RS1_5 | MLP | 64/12/1 | 10/6/3 | 1/1/3 |

Source: `P18/e10_final_models/confusion_matrices/<DATASET>__<ALGO>.csv`.

### A.5 Overall horizon results per class (route 1 pooled / routes 2–3 stratified)

| Horizon | Alg. | Class | n | Pooled P | Pooled R | Pooled F1 | Strat. AUC | Strat. AP | Baseline | Lift (descr.) |
|---|---|---|---|---|---|---|---|---|---|---|
| RS1 | LOGREG | Regular | 332 | 0.901 | 0.687 | 0.779 | 0.766 | 0.920 | 0.791 | 1.16 |
| RS1 | LOGREG | Elite | 74 | 0.281 | 0.365 | 0.318 | 0.624 | 0.273 | 0.183 | 1.50 |
| RS1 | LOGREG | Superstar | 15 | 0.097 | 0.467 | 0.161 | 0.787 | 0.168 | 0.039 | 4.34 |
| RS1 | LOGREG | macro | 421 | 0.427 | 0.506 | 0.419 | 0.726 | 0.454 | 0.337 | 1.35 |
| RS1 | RF | Regular | 332 | 0.838 | 0.840 | 0.839 | 0.722 | 0.898 | 0.791 | 1.14 |
| RS1 | RF | Elite | 74 | 0.319 | 0.297 | 0.308 | 0.656 | 0.273 | 0.183 | 1.50 |
| RS1 | RF | Superstar | 15 | 0.158 | 0.200 | 0.176 | 0.680 | 0.208 | 0.039 | 5.38 |
| RS1 | RF | macro | 421 | 0.438 | 0.446 | 0.441 | 0.686 | 0.460 | 0.337 | 1.36 |
| RS1 | XGB | Regular | 332 | 0.838 | 0.870 | 0.854 | 0.718 | 0.903 | 0.791 | 1.14 |
| RS1 | XGB | Elite | 74 | 0.310 | 0.243 | 0.273 | 0.647 | 0.289 | 0.183 | 1.59 |
| RS1 | XGB | Superstar | 15 | 0.167 | 0.200 | 0.182 | 0.794 | 0.211 | 0.039 | 5.46 |
| RS1 | XGB | macro | 421 | 0.438 | 0.438 | 0.436 | 0.720 | 0.468 | 0.337 | 1.39 |
| RS1 | MLP | Regular | 332 | 0.835 | 0.852 | 0.844 | 0.727 | 0.899 | 0.791 | 1.14 |
| RS1 | MLP | Elite | 74 | 0.292 | 0.257 | 0.273 | 0.680 | 0.311 | 0.183 | 1.70 |
| RS1 | MLP | Superstar | 15 | 0.176 | 0.200 | 0.188 | 0.814 | 0.273 | 0.039 | 7.07 |
| RS1 | MLP | macro | 421 | 0.435 | 0.436 | 0.435 | 0.741 | 0.494 | 0.337 | 1.47 |
| RS1_2 | LOGREG | Regular | 332 | 0.891 | 0.717 | 0.795 | 0.775 | 0.924 | 0.791 | 1.17 |
| RS1_2 | LOGREG | Elite | 74 | 0.262 | 0.378 | 0.309 | 0.633 | 0.326 | 0.181 | 1.80 |
| RS1_2 | LOGREG | Superstar | 15 | 0.128 | 0.400 | 0.194 | 0.772 | 0.185 | 0.040 | 4.66 |
| RS1_2 | LOGREG | macro | 421 | 0.427 | 0.498 | 0.433 | 0.727 | 0.479 | 0.337 | 1.42 |
| RS1_2 | RF | Regular | 332 | 0.853 | 0.840 | 0.847 | 0.762 | 0.918 | 0.791 | 1.16 |
| RS1_2 | RF | Elite | 74 | 0.306 | 0.351 | 0.327 | 0.696 | 0.326 | 0.181 | 1.80 |
| RS1_2 | RF | Superstar | 15 | 0.333 | 0.200 | 0.250 | 0.822 | 0.245 | 0.040 | 6.15 |
| RS1_2 | RF | macro | 421 | 0.497 | 0.464 | 0.475 | 0.760 | 0.496 | 0.337 | 1.47 |
| RS1_2 | XGB | Regular | 332 | 0.868 | 0.831 | 0.849 | 0.762 | 0.917 | 0.791 | 1.16 |
| RS1_2 | XGB | Elite | 74 | 0.329 | 0.351 | 0.340 | 0.668 | 0.343 | 0.181 | 1.89 |
| RS1_2 | XGB | Superstar | 15 | 0.125 | 0.200 | 0.154 | 0.829 | 0.237 | 0.040 | 5.97 |
| RS1_2 | XGB | macro | 421 | 0.441 | 0.461 | 0.448 | 0.753 | 0.499 | 0.337 | 1.48 |
| RS1_2 | MLP | Regular | 332 | 0.855 | 0.852 | 0.854 | 0.758 | 0.905 | 0.791 | 1.14 |
| RS1_2 | MLP | Elite | 74 | 0.280 | 0.284 | 0.282 | 0.671 | 0.325 | 0.181 | 1.79 |
| RS1_2 | MLP | Superstar | 15 | 0.133 | 0.133 | 0.133 | 0.793 | 0.145 | 0.040 | 3.65 |
| RS1_2 | MLP | macro | 421 | 0.423 | 0.423 | 0.423 | 0.741 | 0.458 | 0.337 | 1.36 |
| RS1_3 | LOGREG | Regular | 332 | 0.891 | 0.741 | 0.809 | 0.806 | 0.941 | 0.792 | 1.19 |
| RS1_3 | LOGREG | Elite | 74 | 0.323 | 0.405 | 0.359 | 0.681 | 0.376 | 0.185 | 2.03 |
| RS1_3 | LOGREG | Superstar | 15 | 0.154 | 0.533 | 0.239 | 0.834 | 0.286 | 0.041 | 7.01 |
| RS1_3 | LOGREG | macro | 421 | 0.456 | 0.560 | 0.469 | 0.774 | 0.534 | 0.339 | 1.58 |
| RS1_3 | RF | Regular | 332 | 0.860 | 0.892 | 0.876 | 0.806 | 0.929 | 0.792 | 1.17 |
| RS1_3 | RF | Elite | 74 | 0.386 | 0.365 | 0.375 | 0.752 | 0.363 | 0.185 | 1.97 |
| RS1_3 | RF | Superstar | 15 | 0.286 | 0.133 | 0.182 | 0.902 | 0.310 | 0.041 | 7.57 |
| RS1_3 | RF | macro | 421 | 0.511 | 0.463 | 0.478 | 0.820 | 0.534 | 0.339 | 1.58 |
| RS1_3 | XGB | Regular | 332 | 0.884 | 0.892 | 0.888 | 0.810 | 0.925 | 0.792 | 1.17 |
| RS1_3 | XGB | Elite | 74 | 0.439 | 0.392 | 0.414 | 0.760 | 0.424 | 0.185 | 2.30 |
| RS1_3 | XGB | Superstar | 15 | 0.250 | 0.333 | 0.286 | 0.929 | 0.394 | 0.041 | 9.64 |
| RS1_3 | XGB | macro | 421 | 0.524 | 0.539 | 0.529 | 0.833 | 0.581 | 0.339 | 1.71 |
| RS1_3 | MLP | Regular | 332 | 0.869 | 0.861 | 0.865 | 0.797 | 0.924 | 0.792 | 1.17 |
| RS1_3 | MLP | Elite | 74 | 0.362 | 0.338 | 0.350 | 0.741 | 0.381 | 0.185 | 2.06 |
| RS1_3 | MLP | Superstar | 15 | 0.174 | 0.267 | 0.211 | 0.810 | 0.299 | 0.041 | 7.31 |
| RS1_3 | MLP | macro | 421 | 0.469 | 0.489 | 0.475 | 0.783 | 0.535 | 0.339 | 1.58 |
| RS1_5 | LOGREG | Regular | 332 | 0.927 | 0.801 | 0.859 | 0.866 | 0.962 | 0.792 | 1.21 |
| RS1_5 | LOGREG | Elite | 74 | 0.389 | 0.500 | 0.438 | 0.745 | 0.404 | 0.185 | 2.18 |
| RS1_5 | LOGREG | Superstar | 15 | 0.231 | 0.600 | 0.333 | 0.910 | 0.268 | 0.041 | 6.51 |
| RS1_5 | LOGREG | macro | 421 | 0.516 | 0.634 | 0.544 | 0.840 | 0.545 | 0.339 | 1.60 |
| RS1_5 | RF | Regular | 332 | 0.909 | 0.904 | 0.906 | 0.874 | 0.960 | 0.792 | 1.21 |
| RS1_5 | RF | Elite | 74 | 0.488 | 0.554 | 0.519 | 0.835 | 0.574 | 0.185 | 3.10 |
| RS1_5 | RF | Superstar | 15 | 0.429 | 0.200 | 0.273 | 0.943 | 0.497 | 0.041 | 12.08 |
| RS1_5 | RF | macro | 421 | 0.609 | 0.553 | 0.566 | 0.884 | 0.677 | 0.339 | 1.99 |
| RS1_5 | XGB | Regular | 332 | 0.894 | 0.919 | 0.906 | 0.855 | 0.950 | 0.792 | 1.20 |
| RS1_5 | XGB | Elite | 74 | 0.515 | 0.459 | 0.486 | 0.812 | 0.536 | 0.185 | 2.90 |
| RS1_5 | XGB | Superstar | 15 | 0.429 | 0.400 | 0.414 | 0.953 | 0.484 | 0.041 | 11.76 |
| RS1_5 | XGB | macro | 421 | 0.613 | 0.593 | 0.602 | 0.873 | 0.657 | 0.339 | 1.93 |
| RS1_5 | MLP | Regular | 332 | 0.888 | 0.883 | 0.885 | 0.823 | 0.944 | 0.792 | 1.19 |
| RS1_5 | MLP | Elite | 74 | 0.439 | 0.392 | 0.414 | 0.782 | 0.443 | 0.185 | 2.39 |
| RS1_5 | MLP | Superstar | 15 | 0.200 | 0.333 | 0.250 | 0.862 | 0.255 | 0.041 | 6.19 |
| RS1_5 | MLP | macro | 421 | 0.509 | 0.536 | 0.516 | 0.822 | 0.547 | 0.339 | 1.61 |

**Pooled overall confusion matrices (421 players):**

| Horizon | Alg. | true Reg → R/E/S | true Eli → R/E/S | true Sup → R/E/S |
|---|---|---|---|---|
| RS1 | LOGREG | 228/61/43 | 25/27/22 | 0/8/7 |
| RS1 | RF | 279/42/11 | 47/22/5 | 7/5/3 |
| RS1 | XGB | 289/33/10 | 51/18/5 | 5/7/3 |
| RS1 | MLP | 283/40/9 | 50/19/5 | 6/6/3 |
| RS1_2 | LOGREG | 238/71/23 | 28/28/18 | 1/8/6 |
| RS1_2 | RF | 279/52/1 | 43/26/5 | 5/7/3 |
| RS1_2 | XGB | 276/47/9 | 36/26/12 | 6/6/3 |
| RS1_2 | MLP | 283/43/6 | 46/21/7 | 2/11/2 |
| RS1_3 | LOGREG | 246/56/30 | 30/30/14 | 0/7/8 |
| RS1_3 | RF | 296/32/4 | 46/27/1 | 2/11/2 |
| RS1_3 | XGB | 296/30/6 | 36/29/9 | 3/7/5 |
| RS1_3 | MLP | 286/36/10 | 40/25/9 | 3/8/4 |
| RS1_5 | LOGREG | 266/53/13 | 20/37/17 | 1/5/9 |
| RS1_5 | RF | 300/32/0 | 29/41/4 | 1/11/3 |
| RS1_5 | XGB | 305/26/1 | 33/34/7 | 3/6/6 |
| RS1_5 | MLP | 293/31/8 | 33/29/12 | 4/6/5 |

Source: `P18/e11_overall_horizon/TABLE_D2_overall_horizon_performance.csv`, `overall_confusion_matrices/`.

### A.6 SHAP explainer registry and additivity audit (48 models)

| Dataset | Alg. | Explainer | Masker | npermutations | max |diff| | Hard gate | Diag. band |
|---|---|---|---|---|---|---|---|
| GK_RS1 | RF | PermutationExplainer | 100x18 | 13 | 1.6e-15 | True | True |
| GK_RS1 | XGB | PermutationExplainer | 100x18 | 13 | 1.1e-16 | True | True |
| GK_RS1 | MLP | PermutationExplainer | 100x18 | 13 | 2.2e-16 | True | True |
| GK_RS1_2 | RF | PermutationExplainer | 100x25 | 9 | 1.8e-15 | True | True |
| GK_RS1_2 | XGB | PermutationExplainer | 100x25 | 9 | 2.2e-16 | True | True |
| GK_RS1_2 | MLP | PermutationExplainer | 100x25 | 9 | 3.3e-16 | True | True |
| GK_RS1_3 | RF | PermutationExplainer | 100x25 | 9 | 1.7e-15 | True | True |
| GK_RS1_3 | XGB | PermutationExplainer | 100x25 | 9 | 5.6e-17 | True | True |
| GK_RS1_3 | MLP | PermutationExplainer | 100x25 | 9 | 3.3e-16 | True | True |
| GK_RS1_5 | RF | PermutationExplainer | 100x26 | 9 | 2.2e-15 | True | True |
| GK_RS1_5 | XGB | PermutationExplainer | 100x26 | 9 | 3.3e-16 | True | True |
| GK_RS1_5 | MLP | PermutationExplainer | 100x26 | 9 | 4.4e-16 | True | True |
| DEF_RS1 | RF | PermutationExplainer | 100x26 | 9 | 1.8e-15 | True | True |
| DEF_RS1 | XGB | PermutationExplainer | 100x26 | 9 | 3.3e-16 | True | True |
| DEF_RS1 | MLP | PermutationExplainer | 100x26 | 9 | 3.3e-16 | True | True |
| DEF_RS1_2 | RF | PermutationExplainer | 100x32 | 7 | 1.7e-15 | True | True |
| DEF_RS1_2 | XGB | PermutationExplainer | 100x32 | 7 | 4.4e-16 | True | True |
| DEF_RS1_2 | MLP | PermutationExplainer | 100x32 | 7 | 3.3e-16 | True | True |
| DEF_RS1_3 | RF | PermutationExplainer | 100x36 | 6 | 2.2e-15 | True | True |
| DEF_RS1_3 | XGB | PermutationExplainer | 100x36 | 6 | 3.3e-16 | True | True |
| DEF_RS1_3 | MLP | PermutationExplainer | 100x36 | 6 | 3.3e-16 | True | True |
| DEF_RS1_5 | RF | PermutationExplainer | 100x38 | 6 | 2.0e-15 | True | True |
| DEF_RS1_5 | XGB | PermutationExplainer | 100x38 | 6 | 4.4e-16 | True | True |
| DEF_RS1_5 | MLP | PermutationExplainer | 100x38 | 6 | 4.4e-16 | True | True |
| MID_RS1 | RF | PermutationExplainer | 100x23 | 10 | 2.1e-15 | True | True |
| MID_RS1 | XGB | PermutationExplainer | 100x23 | 10 | 3.3e-16 | True | True |
| MID_RS1 | MLP | PermutationExplainer | 100x23 | 10 | 2.2e-16 | True | True |
| MID_RS1_2 | RF | PermutationExplainer | 100x35 | 7 | 2.2e-15 | True | True |
| MID_RS1_2 | XGB | PermutationExplainer | 100x35 | 7 | 2.2e-16 | True | True |
| MID_RS1_2 | MLP | PermutationExplainer | 100x35 | 7 | 1.3e-09 | True | True |
| MID_RS1_3 | RF | PermutationExplainer | 100x38 | 6 | 2.3e-15 | True | True |
| MID_RS1_3 | XGB | PermutationExplainer | 100x38 | 6 | 3.3e-16 | True | True |
| MID_RS1_3 | MLP | PermutationExplainer | 100x38 | 6 | 2.2e-16 | True | True |
| MID_RS1_5 | RF | PermutationExplainer | 100x39 | 6 | 2.1e-15 | True | True |
| MID_RS1_5 | XGB | PermutationExplainer | 100x39 | 6 | 4.4e-16 | True | True |
| MID_RS1_5 | MLP | PermutationExplainer | 100x39 | 6 | 4.4e-16 | True | True |
| FWD_RS1 | RF | PermutationExplainer | 100x29 | 8 | 1.8e-15 | True | True |
| FWD_RS1 | XGB | PermutationExplainer | 100x29 | 8 | 2.2e-16 | True | True |
| FWD_RS1 | MLP | PermutationExplainer | 100x29 | 8 | 3.3e-16 | True | True |
| FWD_RS1_2 | RF | PermutationExplainer | 100x33 | 7 | 2.0e-15 | True | True |
| FWD_RS1_2 | XGB | PermutationExplainer | 100x33 | 7 | 2.2e-16 | True | True |
| FWD_RS1_2 | MLP | PermutationExplainer | 100x33 | 7 | 2.2e-16 | True | True |
| FWD_RS1_3 | RF | PermutationExplainer | 100x35 | 7 | 2.1e-15 | True | True |
| FWD_RS1_3 | XGB | PermutationExplainer | 100x35 | 7 | 3.3e-16 | True | True |
| FWD_RS1_3 | MLP | PermutationExplainer | 100x35 | 7 | 4.4e-16 | True | True |
| FWD_RS1_5 | RF | PermutationExplainer | 100x36 | 6 | 2.3e-15 | True | True |
| FWD_RS1_5 | XGB | PermutationExplainer | 100x36 | 6 | 3.3e-16 | True | True |
| FWD_RS1_5 | MLP | PermutationExplainer | 100x36 | 6 | 5.6e-16 | True | True |

Source: `P18/e14_shap/shap_explainer_registry.csv`, `shap_additivity_audit.csv`.

### A.7 Other family members, individually

**CONTEXT_EXPOSURE (6):**

| Feature | Family | Cand. positions | Elig. cells | Pooled mean pct | Pooled median | GK | DEF | MID | FWD | Top-3 / Top-5 cells | Best rank | Horizons in final set | E09 fold retention | Strongest pos. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tier1_minutes_share_horizon | CTX | GK,DEF,MID,FWD | 48 | 0.804 | 0.884 | 0.786 (12) | 0.817 (12) | 0.924 (12) | 0.690 (12) | 20 / 29 | 2 | 16/16 | 1.000 | MID |
| minutes_share_horizon | CTX | GK,DEF,MID,FWD | 42 | 0.580 | 0.591 | 0.434 (9) | 0.669 (12) | 0.650 (9) | 0.548 (12) | 6 / 10 | 1 | 14/16 | 0.901 | DEF |
| minutes_per_appearance_horizon | CTX | GK,DEF,MID,FWD | 39 | 0.568 | 0.588 | 0.731 (12) | 0.314 (6) | 0.515 (9) | 0.571 (12) | 3 / 6 | 2 | 13/16 | 0.783 | GK |
| inj_days_out_horizon | CTX | GK,DEF,MID,FWD | 33 | 0.518 | 0.568 | 0.457 (12) | 0.583 (12) | 0.418 (6) | 0.702 (3) | 0 / 3 | 4 | 11/16 | 0.704 | FWD |
| weakest_season_minutes_share_horizon | CTX | GK,DEF,MID,FWD | 27 | 0.382 | 0.289 | 0.284 (9) | 0.432 (6) | 0.396 (6) | 0.467 (6) | 0 / 0 | 7 | 9/12 | 0.702 | FWD |
| tier_direction_horizon | CTX | GK,DEF,MID,FWD | 30 | 0.165 | 0.014 | 0.173 (9) | 0.196 (9) | 0.009 (3) | 0.178 (9) | 0 / 0 | 8 | 10/12 | 0.789 | DEF |

| Feature | RS1 | RS1_2 | RS1_3 | RS1_5 | RF | XGB | MLP | ≥0.5 obs. |
|---|---|---|---|---|---|---|---|---|
| tier1_minutes_share_horizon | 0.676 (12) | 0.782 (12) | 0.839 (12) | 0.919 (12) | 0.820 | 0.749 | 0.843 | 43/48 |
| minutes_share_horizon | 0.532 (9) | 0.703 (9) | 0.460 (12) | 0.644 (12) | 0.611 | 0.564 | 0.566 | 25/42 |
| minutes_per_appearance_horizon | 0.444 (12) | 0.760 (6) | 0.526 (9) | 0.626 (12) | 0.522 | 0.596 | 0.585 | 22/39 |
| inj_days_out_horizon | 0.542 (9) | 0.583 (9) | 0.538 (6) | 0.415 (9) | 0.489 | 0.471 | 0.594 | 21/33 |
| weakest_season_minutes_share_horizon | — | 0.333 (3) | 0.349 (12) | 0.428 (12) | 0.404 | 0.379 | 0.364 | 10/27 |
| tier_direction_horizon | — | 0.041 (9) | 0.196 (12) | 0.248 (9) | 0.006 | 0.118 | 0.371 | 6/30 |

**MARKET_VALUATION (5):**

| Feature | Family | Cand. positions | Elig. cells | Pooled mean pct | Pooled median | GK | DEF | MID | FWD | Top-3 / Top-5 cells | Best rank | Horizons in final set | E09 fold retention | Strongest pos. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mv_log_last_horizon | MKT | GK,DEF,MID,FWD | 48 | 0.982 | 1.000 | 0.960 (12) | 0.980 (12) | 0.992 (12) | 0.994 (12) | 47 / 48 | 1 | 16/16 | 1.000 | FWD |
| mv_vs_prior_peak_horizon | MKT | GK,DEF,MID,FWD | 18 | 0.654 | 0.751 | 0.800 (3) | 0.555 (6) | 0.574 (6) | 0.867 (3) | 4 / 5 | 2 | 6/8 | 0.842 | FWD |
| prior_max_paid_transfer_fee_log_horizon | MKT | GK,DEF,MID,FWD | 45 | 0.558 | 0.545 | 0.535 (9) | 0.624 (12) | 0.532 (12) | 0.537 (12) | 2 / 11 | 2 | 15/16 | 0.921 | DEF |
| mv_recent_change_horizon | MKT | GK,DEF,MID,FWD | 30 | 0.507 | 0.536 | 0.395 (9) | 0.565 (6) | 0.586 (6) | 0.526 (9) | 1 / 2 | 3 | 10/12 | 0.728 | MID |
| prior_paid_transfers_horizon | MKT | GK,DEF,MID,FWD | 36 | 0.323 | 0.251 | 0.184 (6) | 0.236 (12) | 0.445 (6) | 0.418 (12) | 0 / 2 | 5 | 12/16 | 0.724 | MID |

| Feature | RS1 | RS1_2 | RS1_3 | RS1_5 | RF | XGB | MLP | ≥0.5 obs. |
|---|---|---|---|---|---|---|---|---|
| mv_log_last_horizon | 0.960 (12) | 0.984 (12) | 0.994 (12) | 0.989 (12) | 0.994 | 0.979 | 0.972 | 48/48 |
| mv_vs_prior_peak_horizon | — | — | 0.569 (6) | 0.697 (12) | 0.889 | 0.586 | 0.487 | 14/18 |
| prior_max_paid_transfer_fee_log_horizon | 0.497 (12) | 0.548 (9) | 0.599 (12) | 0.587 (12) | 0.760 | 0.454 | 0.461 | 25/45 |
| mv_recent_change_horizon | — | 0.516 (12) | 0.627 (6) | 0.437 (12) | 0.565 | 0.441 | 0.514 | 16/30 |
| prior_paid_transfers_horizon | 0.303 (9) | 0.296 (12) | 0.309 (6) | 0.388 (9) | 0.147 | 0.360 | 0.461 | 11/36 |

**PHYSICAL_DEMOGRAPHIC (2):**

| Feature | Family | Cand. positions | Elig. cells | Pooled mean pct | Pooled median | GK | DEF | MID | FWD | Top-3 / Top-5 cells | Best rank | Horizons in final set | E09 fold retention | Strongest pos. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| age_at_first_observed_rs | PHYS | GK,DEF,MID,FWD | 48 | 0.880 | 0.949 | 0.850 (12) | 0.960 (12) | 0.933 (12) | 0.776 (12) | 28 / 37 | 1 | 16/16 | 1.000 | DEF |
| height_cm | PHYS | GK,DEF,MID,FWD | 39 | 0.247 | 0.167 | 0.263 (12) | 0.122 (12) | 0.353 (12) | 0.262 (3) | 0 / 0 | 6 | 13/16 | 0.737 | MID |

| Feature | RS1 | RS1_2 | RS1_3 | RS1_5 | RF | XGB | MLP | ≥0.5 obs. |
|---|---|---|---|---|---|---|---|---|
| age_at_first_observed_rs | 0.984 (12) | 0.905 (12) | 0.913 (12) | 0.717 (12) | 0.856 | 0.870 | 0.914 | 45/48 |
| height_cm | 0.297 (12) | 0.189 (9) | 0.248 (9) | 0.237 (9) | 0.181 | 0.300 | 0.261 | 6/39 |

**DEVELOPMENT_TREND (13):**

| Feature | Family | Cand. positions | Elig. cells | Pooled mean pct | Pooled median | GK | DEF | MID | FWD | Top-3 / Top-5 cells | Best rank | Horizons in final set | E09 fold retention | Strongest pos. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| trend_clean_sheet_rate | DEV | GK | 6 | 0.757 | 0.771 | 0.757 (6) | · | · | · | 1 / 3 | 3 | 2/3 | 0.667 | GK |
| trend_dribbles | DEV | FWD | 9 | 0.585 | 0.594 | · | · | · | 0.585 (9) | 0 / 1 | 5 | 3/3 | 1.000 | FWD |
| trend_xg | DEV | MID,FWD | 15 | 0.561 | 0.622 | · | · | 0.616 (9) | 0.479 (6) | 1 / 2 | 3 | 5/6 | 0.783 | MID |
| trend_save_rate | DEV | GK | 6 | 0.528 | 0.458 | 0.528 (6) | · | · | · | 0 / 0 | 6 | 2/3 | 0.708 | GK |
| trend_progressive_passes | DEV | DEF,MID | 18 | 0.522 | 0.593 | · | 0.338 (9) | 0.706 (9) | · | 2 / 3 | 3 | 6/6 | 0.933 | MID |
| trend_exits | DEV | GK | 6 | 0.497 | 0.458 | 0.497 (6) | · | · | · | 0 / 0 | 8 | 2/3 | 0.792 | GK |
| trend_padj_interceptions | DEV | DEF,MID | 15 | 0.495 | 0.514 | · | 0.358 (9) | 0.702 (6) | · | 0 / 0 | 7 | 5/6 | 0.867 | MID |
| trend_avg_long_pass_length | DEV | GK | 9 | 0.492 | 0.560 | 0.492 (9) | · | · | · | 1 / 1 | 2 | 3/3 | 1.000 | GK |
| trend_aerial_won_pct | DEV | DEF | 6 | 0.491 | 0.554 | · | 0.491 (6) | · | · | 0 / 0 | 8 | 2/3 | 0.733 | DEF |
| minutes_share_trend_horizon | DEV | GK,DEF,MID,FWD | 30 | 0.405 | 0.385 | 0.440 (9) | 0.659 (6) | 0.314 (9) | 0.237 (6) | 0 / 0 | 7 | 10/12 | 0.851 | DEF |
| trend_xa | DEV | DEF,MID,FWD | 24 | 0.354 | 0.313 | · | 0.492 (6) | 0.360 (9) | 0.257 (9) | 0 / 0 | 10 | 8/9 | 0.822 | DEF |
| trend_touches_in_box | DEV | FWD | 9 | 0.332 | 0.314 | · | · | · | 0.332 (9) | 0 / 0 | 12 | 3/3 | 1.000 | FWD |
| trend_defensive_duels_won_pct | DEV | DEF | 9 | 0.296 | 0.297 | · | 0.296 (9) | · | · | 0 / 0 | 10 | 3/3 | 0.967 | DEF |

Source: derived from `P18/e15_h2/shap_rank_within_cell.csv`, `P07/e07_feature_sets/final_feature_sets.json`, `P09/e09_cv_results/feature_selection_stability.csv`.

---

## Appendix B — E00–E18 provenance map (NORMALIZED)

| Stage | Purpose | Inputs | Main outputs | Main scientific result | Authoritative source |
|---|---|---|---|---|---|
| Stage A (upstream) | season-relative normalization of PRE values | 16 raw PRE files, Combined Data, 4 position specs | 16 normalized PRE files, 660 parameter rows | 60 statistics normalized (GK 11, DEF 15, MID 18, FWD 16), 20 kept raw; all checks passed | `normalization_engine/`, `pre_agg_season_normalized/normalization_log.txt` |
| Stage B (upstream) | PRE → POOL with the unchanged converter | normalized PRE | 16 NORMALIZED POOLs (559 feature slots) | identical schema/ids/target to RAW; changed columns = normalized + trends | `pool_season_normalized/pool_build_log.txt` |
| E00 | declare the representation, lock the environment | — | `RUN_IDENTITY.json`, `environment_lock.json` | representation NORMALIZED | `P07/logs/E00_gates.log` |
| E01 | stage and audit the 16 POOLs | NORMALIZED POOLs | `POOL_AUDIT.md`, checksums, descriptives, missingness | N 2,101 (1,653/374/74); 0 constant features; max missing 8.93% | `P07/e01_pool_audit/` |
| E02 | canonical order; X / y / keys | POOLs | `e02_modeling_data/` | signed-integer id order; label encoding 0/1/2 | `P07/e02_modeling_data/` |
| E03 | invariant fingerprints | keys, y | 17 fingerprints | **17/17 identical to RAW** | `P07/e03_fingerprints/`, E08–E09 instructions §0 |
| E04 | player-level split | 2,101 players | `SPLIT_MANIFEST.csv` | TRAIN 1,680 / TEST 421; TEST sealed | `P07/e04_split/` |
| E05 | K, outer folds, inner splits, SMOTE plan | TRAIN | `OUTER_FOLDS`, `INNER_SPLITS_CV`, `INNER_SPLIT_FINAL`, `cv_plan`, `smote_neighborhood` | K 8 (GK)/10; k 4 (GK)/5; **5/5 hashes identical to RAW** | `P07/e05_folds/` |
| E06 | build and validate the 8 pipelines | E05 | `MACHINERY_REPORT.md`, leakage/weight/determinism logs | 45/45 PASS; mutation test bit-identical; MLP Δ = 0 | `P07/e06_machinery/` |
| E07 | reported feature sets (full 80%) | TRAIN | Table B, ANOVA scores, correlation decisions, checksums | 18–39 features; 72–98% pass ANOVA; ≤ 2 pruned | `P07/e07_feature_sets/` |
| E08 | outer CV with inner tuning | E05, POOLs | fold winners, fold predictions and metrics, 608 tuning grids | 304,000 tuning fits + 608 refits; 0 failed; AUDIT 07-A PASS | `P09/e08_outer_cv/` |
| E09 | CV aggregation and stability | E08 | Table C, Table B2, stability | CV macro AUC mean 0.667 (RS1) → 0.863 (RS1_5) | `P09/e09_cv_results/` |
| E10 | final tuning, refit, sealed TEST | TRAIN, E05 final split, TEST | final configurations, models, predictions, Table D | 32,000 tuning fits; AUDIT 09-A 64/64; TEST once per cell; best AUC 0.944 | `P18/e10_final_models/`, `SAGI_E10_RESULT_SUMMARY.md` |
| E11 | overall horizon results | E10 predictions | Table D2, stratified AUC/AP, pooled metrics | strat. AUC 0.686–0.741 (RS1) → 0.822–0.884 (RS1_5) | `P18/e11_overall_horizon/` |
| E12 | algorithm comparison | Tables D, D2 | Table E1, win grid | no dominant algorithm; RF/XGB best on average | `P18/e12_algorithm_comparison/` |
| E13 | H1 | E11 | horizon deltas, monotonicity, findings | **H1: consistent evidence supporting H1** | `P18/e13_h1/findings/H1_FINDINGS.md` |
| E14 | SHAP | 48 final RF/XGB/MLP models | SHAP values, importance, registry, audits | 48/48 permutation; additivity ≤ 1.3e-09 | `P18/e14_shap/` |
| E15 | H2 (two components, taxonomy v2) | E14, E07, E09, family map | Table G, family summaries, contrasts, Component D | **A mixed, D mixed → H2 mixed evidence** | `P18/e15_h2/findings/H2_FINDINGS.md` |
| E16 | misclassification | E10 predictions, E14 | Table H, 352 case files | A 49 / B 184 / C 168 case-rows | `P18/e16_misclassification/` |
| E17 | Friedman / Holm / Nemenyi | E08 fold metrics | Table I | 0/16 + 0/16 significant after Holm | `P18/e17_statistics/` |
| E18 | freeze | E01–E17 | `results/` (168 artefacts), `FROZEN.txt` | root `5b236cb6…e10f`, taxonomy v2 | `FRZ/FROZEN.txt` |
| H2B (extension, post-freeze) | market-valuation prominence | E14, E15, E09, E07 | H2B tables, data, figures, findings | **consistent evidence supporting H2B** (5/5), with target-overlap limitation | `H2B/H2B_FINDINGS.md` |
| E19 / H3 | representation comparison | both frozen sets | Table J (61 levels), 45 detail tables, 10 figures, `E19_ARTICLE_MASTER.md` | **executed, validated and sealed** — `mixed / partial evidence`, seal root `1a88227d…2d19d41` | `research/academic_research/E19_RAW_VS_NORMALIZED/` |

---

## Appendix C — Cross-representation metric nomenclature (pointer to the validated harmonization package)

**Why this appendix exists.** The joint comparison (H3 / E19), since executed, had to join RAW and NORMALIZED results that were produced independently and do not always use the same metric names. That reconciliation **has already been carried out and validated**, outside this document and outside both freezes. This appendix is a **pointer plus the verified summary**, so a reader of the NORMALIZED arm knows the joint keying problem is solved and where the authoritative artefacts are. The full crosswalk is deliberately **not** duplicated here.

**Authoritative package:** `research/academic_research/E19_PREPARATION/`

| File | Role |
|---|---|
| `METRIC_HARMONIZATION_CROSSWALK.csv` | all 33 RAW ↔ NORMALIZED mappings; the canonical source of truth |
| `METRIC_HARMONIZATION.md` | full methodology and evidence |
| `VALIDATION_RESULTS.txt` | the read-only validator's output and verdict |
| `E19_READINESS.md` | readiness statement for the joint stage |

**Verified summary (recorded here, not recomputed):**

| Item | Value |
|---|---|
| RAW ↔ NORMALIZED mappings | **33** |
| by stage | **E11 7 · E12 12 · E13 8 · E17 6** |
| exact semantic equivalents | **25** |
| equivalent after explicit coordinate transformation | **8**, all in **E13** |
| ambiguous mappings | **0** |
| unmatched governed RAW rows | **0** |
| harmonization validator | **40 PASS / 0 FAIL** |
| verified against | the **current** RAW freeze root `01075d51…60b4a5` and the current NORMALIZED freeze root `5b236cb6…071e10f` |

**What a canonical metric identity means.**

> A canonical metric identity means the RAW and NORMALIZED quantities **answer the same scientific question and may therefore be compared**. It does **not** mean their numerical values should be equal — differing values between the two representations are expected, and are precisely what the joint stage exists to examine.

**A metric name alone is not a key.** On the RAW side some metric names are **route-dependent**: the same name occurs under more than one measurement route. Scientific identity is therefore established using the **structural coordinates** — `representation_id`, `step`, `dataset_id`, `position`, `horizon`, `algorithm`, `scope`, `class`, `metric_route` — and never by the metric-name string alone. NORMALIZED's own metric names are self-disambiguating, which is why this arm can name a metric without its route coordinates while the joint key cannot.

**Boundary, stated unambiguously.**

> This harmonization is **preparation for E19. It is not E19.** It contains **no RAW-versus-NORMALIZED result**, no delta, no Table J and **no H3 verdict** — and that remains true now that E19 has been executed (§26; `P18/EXECUTION_STATE.json: "e19_run": true`). The E19 results live in `research/academic_research/E19_RAW_VS_NORMALIZED/`, not in this package, and nothing in this appendix is an E19 output.

---

## Stale-content audit (performed for this document)

| Check | Current value used here | Status |
|---|---|---|
| taxonomy | version 2: six families over 65 candidates | current; no 7-family / EFFICIENCY_RATE result presented |
| BASIC (TRAD) count | 22 | current |
| ADVANCED count | 17 | current; no 6-member pre-amendment Advanced result exists for NORMALIZED (frozen once, under v2) |
| family count | 6 | current |
| H2 wording | "…relative to traditional/basic professional statistics" (PLAN §15, E11–E18 instructions) | current; the §26 variant is noted in §1 |
| H2 structure | two components (A, D), conjunction rule | current |
| H2B comparators | focal TRAD; secondary ADV (17-member) | current |
| E18 root | `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` | current; re-verified 2026-10-20 |
| verdicts | H1 consistent · H2 mixed (A mixed, D mixed) · H2B consistent | current (frozen labels) |
| governing docs | PLAN `32b20e5e…`, EXEC `41eaacdd…`. E08–E09 ran under the earlier distribution copy (`baa20c8d…` / `112bc7b4…`, now in `_superseded_docs_before_E10/`). Every methodological contract for E08/E09 was confirmed unchanged by the 2026-10-10/11 reconciliations | consistent |
| E19 | **executed jointly after both freezes** — verdict `mixed / partial evidence`, seal root `1a88227d…2d19d41`, authoritative set `research/academic_research/E19_RAW_VS_NORMALIZED/` | current |

---

## Final self-audit checklist

- [x] Population complete (universe, RS clock, eligibility, counts, cohorts)
- [x] Target complete (all Superstar and Elite criteria, priority, window, MV involvement, trajectory rationale)
- [x] Experimental matrix complete (4 × 4 × 4; 16 datasets; 64 cells; 48 SHAP cells; per-dataset sizes)
- [x] NORMALIZED methodology fully documented (reference, formulas, transforms, selection rule, ordering, partners, missingness, validation, leakage logic incl. the non-train-only fact)
- [x] All E00–E18 stages represented, plus the upstream Stages A/B and H2B (Appendix B)
- [x] All 16 position × horizon tasks represented (§3, §13.2, §13A, §20)
- [x] Exact CV results present (§13.1, 64 cells, mean ± SD, per class)
- [x] Exact TEST results present (§13.2, A.3, A.4; 64 cells, macro and per class, confusion matrices)
- [x] Horizon results present (§14, §16)
- [x] Algorithm results present (§15, §22)
- [x] H1 present (wording, method, numbers, verdict, nuance)
- [x] SHAP methodology present (§17)
- [x] H2 complete (wording, structure, family, position, horizon, algorithm, cell signs, verdict, interpretation)
- [x] All 17 current Advanced members individually present (§18.4)
- [x] All 16 Development (Component D) members individually present (§18.6), plus the 13 DEV family members (A.7)
- [x] H2B complete (§19)
- [x] All 5 Market members individually present (§19.4, A.7)
- [x] Four position summaries present (§20)
- [x] Misclassification analysis present (§21)
- [x] Statistical analysis present (§22)
- [x] E18 current freeze present (§27)
- [x] Limitations present (§25)
- [x] Manuscript-ready findings present (§24)
- [x] Candidate tables and figure inventory present (§28)
- [x] Provenance or source path for every major table
- [x] No stale taxonomy or result (audit above)
- [x] Realized outcome-window length (`t`) distribution, class rates and confounder status present, with shared-population provenance (§2.5, §25, §28.1 row 1a)
- [x] Forecast origin and the nominal / realized outcome-window distinction explicit (§2.2, §3, §16, §25)
- [x] H1 interpretation boundary closed: trends absent at RS1 but present at RS1_2/RS1_3/RS1_5; mechanism decomposition not required for the H1 conclusion (§16, §25)
- [x] `results_long.csv` per-stage row breakdown documented and summing to 19,612 (§27)
- [x] Cross-representation metric-harmonization package referenced with its verified summary and its "preparation, not E19" boundary (Appendix C)
- [x] Joint E19/H3 status current: executed, validated and sealed outside this arm; verdict `mixed / partial evidence`; seal root `1a88227d…2d19d41`; pointer to `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md` (§1, §26, Appendix C, §28 provenance table)
