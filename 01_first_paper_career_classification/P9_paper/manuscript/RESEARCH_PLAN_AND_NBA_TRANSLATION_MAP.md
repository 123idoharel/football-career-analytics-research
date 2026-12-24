# Research Plan and NBA Translation Map

**How every part of the source NBA essay became this football study — the complete research plan, as executed.**

| | |
|:---|:---|
| Purpose | Read this document **beside the source essay**. For each part of the essay it states what the NBA authors did, what we did instead, whether the choice was theirs or ours, and where the executed result now lives. |
| Source essay | Milošević P., Milošević D., Milenković I., Dragović I., Rakićević A., Zukanović M., *From rookie to contract extension: Modeling NBA player career trajectories with machine learning*, **Journal of Sports Analytics** 12(0): 1–21, © 2026. DOI `10.1177/22150218261484000`. Local copy: `research/academic_research/nba-player-career-trajectories-with-machine-learning.pdf` (21 pages) |
| Secondary source | The authors' public implementation, `github.com/DejanMilosevic/nba-player-career-ml` (7 notebooks, `utils.py`, 4 data CSVs). Consulted **only** where the paper is silent |
| Authoritative plan | `research/academic_research/COMPLETE_RESEARCH_PLAN.md` (§3 NBA correspondence, §24 provenance master table) and `research/academic_research/EXECUTION_FROM_POOLS.md` |
| Status of the study | **Scientific execution complete through E19/H3.** H1, H2, H2B and H3 all resolved. No E20 exists |
| Status of this document | A **writing-package document**, authored for this directory on **2026-10-22**. It is a navigational map over the three article masters beside it; it introduces **no new analysis, no new number and no new claim**. Every value below is reproduced from the authoritative masters named in the right-hand columns |
| Document position | If this map and an authoritative master ever disagree, **the master prevails** |

---

## 0. How to read this document

### 0.1 The provenance vocabulary — the single most important convention

Every methodological choice in this study carries one of three labels, and the labels must survive into the manuscript:

```
A   directly specified by the published NBA paper
B   resolved from that study's public implementation where the paper is silent
C   a necessary football or project adaptation made by us
```

> **The manuscript never attributes a category-C choice to the NBA authors.**

This is why the translation map exists. The parallel is close enough that an unlabelled sentence could easily read as though the NBA authors had chosen a football rule they never saw.

### 0.2 The decision hierarchy that produced those labels

Fixed before execution, in this order (PLAN §2):

1. If the published paper explicitly specifies it → **follow the paper**, even where the public implementation differs.
2. If the paper is silent and the implementation clearly resolves it → **follow the implementation**, and record the code location.
3. If paper and implementation conflict → **document the discrepancy and follow the paper**. Never silently substitute the code's behaviour for a published method.
4. If neither specifies it → make the **smallest necessary pre-registered adaptation**, justify it, and label it **C**.

Priority among competing concerns: faithful correspondence with the published methodology → leakage-free statistical validity → transparent, minimal football adaptation → computational convenience **last**. No procedure was shortened, no grid trimmed, no architecture dropped and no fold removed for runtime reasons.

### 0.3 The naming trap — read this before comparing any class name

The two studies use three-class ordered targets whose **names collide misleadingly**:

| Rank | NBA essay | This study |
|:---|:---|:---|
| highest | **Elite Player** | **Superstar** |
| middle | **High-Impact Starter** | **Elite** |
| lowest | **Rotation Player** | **Regular** |

> **The essay's "Elite Player" is our "Superstar", not our "Elite".** Our "Elite" is their "High-Impact Starter". Any sentence comparing an "Elite" result across the two studies must state which study's vocabulary it is using.

### 0.4 The two studies at a glance

| | NBA essay | This study |
|:---|:---|:---|
| Sport / population | NBA players, 1946–2024/25 corpus | footballers, 8 European competitions, 2015/16–2025/26 |
| Players analysed | **942** | **2,101** |
| Candidate attributes | **60** | **65** |
| Datasets | **3** (rookie / first three / first five seasons) | **16** (4 positions × 4 horizons) |
| Feature spaces | **one**, common to all players | **four**, one per coarse position |
| Algorithms | 4 (LogReg benchmark + RF, XGB, MLP) | 4 (identical set) |
| Model cells | 3 datasets × 4 algorithms = **12** | 16 datasets × 4 algorithms = **64** |
| Representations | unadjusted and **era-adjusted** | **RAW** and **NORMALIZED** (context-adjusted) |
| Class balance | 46.60 / 39.81 / 13.59 % | **78.68 / 17.80 / 3.52 %** |
| Hypotheses | H1, H2, H3 | H1, H2 (two components), **H2B** (ours), H3 |
| Statistical testing | Friedman + Nemenyi on algorithms | identical, and **nothing else** |

**The single most consequential structural difference** is the class balance. Our Superstar class is 3.52 % of the population against their Elite Player class at 13.59 %, so every minority-class figure in this study rests on far thinner support. That consequence was disclosed in advance (PLAN §8.5) rather than discovered afterwards, and it drives several category-C decisions below: the reduced fold count for goalkeepers, the deterministic tie-breaks, and the mandatory prevalence baseline beside every average-precision figure.

---

## 1. Section-by-section translation of the essay

The subsection numbering below follows the **essay's** own order, so the two documents can be read side by side.

### 1.1 Title and Abstract

| Essay element | What the essay says | What we did | Cat. | Where |
|:---|:---|:---|:--:|:---|
| Framing | "From rookie to contract extension" — prediction tied to the NBA contract lifecycle | prediction tied to the **football development pathway**: from a player's first qualifying season at the level to his later-career standing. There is no football equivalent of the rookie-contract clock | **C** | RAW §1.1, §3.2 |
| Task | predict Elite Player / High-Impact Starter / Rotation Player from the first 1, 3 and 5 NBA seasons | predict **Superstar / Elite / Regular** from the first **1, 2, 3 and 5** qualifying Research Seasons | **A** + **C** (the 2-season horizon) | RAW §2.5–2.8, §3.2 |
| Corpus claim | "942 players, described by 60 attributes" | **2,101 players, 65 candidate features** | **C** | RAW §2.5, §4.2 |
| Model set | MLP, Random Forest, XGBoost, with Logistic Regression as benchmark | the identical four, with Logistic Regression in the identical benchmark role | **A** | RAW §9.1 |
| Two experiments | one accounting for the NBA era, one neglecting it | **two representations**: NORMALIZED (context-adjusted) and RAW (unadjusted), executed independently by two researchers and compared once at E19 | **A** (that there are two) + **C** (what the adjustment is) | NORM §4–§5, E19 §3 |
| Headline result | RF best after the rookie season (ROC AUC 0.671), rising to 0.793 at three and 0.859 at five seasons | sealed-TEST macro ROC AUC spans **0.5291 to 0.9257** across 64 cells; mean position-stratified macro ROC AUC rises **0.7285 → 0.8535** from RS1 to RS1_5 | — | RAW §12.2, §16.3 |
| Headline feature | "PER is identified as the most important performance indicator" | **no single feature dominates in the same way.** The most prominent *family* is `MARKET_VALUATION` (rank 1 of 6, mean rank percentile 0.6241), driven by `mv_log_last_horizon`. Our strongest *professional* indicator is traditional, not advanced: GK `Conceded goals per 90` at 0.8061 | — | RAW §18.6, §19.3, §19.6 |

### 1.2 Introduction — the research gap and the hypotheses

| Essay element | What the essay says | What we did | Cat. | Where |
|:---|:---|:---|:--:|:---|
| Research gap | no unified framework combining (i) prediction across early-career horizons, (ii) systematic evaluation of how prediction *timing* affects performance, (iii) explainable ML giving feature-level interpretation | the same three-part framework, transposed to football, **plus** a paired representation comparison treated as a first-class stage rather than a second experiment | **A** | RAW §1.1, E19 §1 |
| **H1** | "Early-career performance data contain sufficient information to predict long-term NBA career trajectories, with prediction accuracy increasing when using data from later career stages (one, three, and five seasons)" | *predictive performance improves as more early-career information becomes available* (RS1 → RS1_2 → RS1_3 → RS1_5). Directional, read descriptively from both co-primary metrics | **A** | PLAN §15–§16, RAW §16 |
| **H2** | "Advanced efficiency metrics provide substantial explanatory value for career trajectory prediction when compared with traditional box-score statistics" | *advanced professional indicators,* **and information describing the player's development across the observed window,** *provide substantial explanatory value relative to traditional/basic professional statistics.* Two components: **A** (advanced vs basic, the essay's own question) and **D** (development, which has **no NBA analogue**) | **A** (component A) + **C** (component D) | PLAN §17.6 + §26 amendment, RAW §18 |
| **H2B** | — no analogue | *market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory.* A **declared extension**, labelled as ours everywhere it appears | **C** | PLAN §23, RAW §19 |
| **H3** | "Considering changes in playing style across NBA eras improves the performance of career trajectory prediction models" | *the context-adjusted representation improves predictive performance relative to the unadjusted one.* Deliberately kept **directional**, matching the essay, rather than softened to "affects" | **A** | PLAN §19, E19 §14 |
| Declared contribution | (a) a structured dataset, (b) a benchmark across three algorithm families, (c) SHAP-based insight | the same three, **plus** a fully sealed two-arm paired design with reproducible freeze manifests and root hashes | **A** + **C** | RAW §27, E19 §20 |
| Declared main limitation | players with fewer than six NBA seasons are excluded, with acknowledged survivorship bias | the identical structural choice (**≥ 6 qualifying Research Seasons**) and the identical acknowledged bias | **C** (the football threshold) | RAW §2.4, §23.2 |

**There is no H4 and no hypothesis after H3** in either study. The hypothesis set is closed.

### 1.3 Theoretical background and Literature review

| Essay element | What the essay says | What we did | Cat. |
|:---|:---|:---|:--:|
| ML background | formal background on bagging (Random Forest), boosting (XGBoost) and neural networks (MLP), with the equations | **not reproduced.** Our masters document the four algorithms operationally — grids, defaults, resolved library behaviour — rather than re-deriving them. The manuscript's background section is the natural place to follow the essay's structure | **C** (presentation only) |
| XAI background | SHAP as Shapley values over features; approximate explainers for complex models; the explicit warning that SHAP reflects association, not causation | adopted **including the warning**, which we hardened into a standing prohibition: no SHAP result anywhere in this study may be read causally | **A** |
| Literature review | four research directions (player-level prediction, explainability, game/standings prediction, fantasy/roster), with a dedicated review of the first two | the football manuscript needs its **own** review of football career-trajectory and valuation literature. The essay's structure is a usable template; its citations are not transferable | **C** |
| Era literature | eras taken from Rocha da Silva and Rodrigues (2021): Classic 1980–1994, Transitional 1995–2013, Modern since 2013 | **no football equivalent of a named era partition was adopted.** We adjust against the **calendar season** and the **position**, not against a discretised era — see §1.5.5 | **C** |

### 1.4 "Dataset modeling" → our population and prediction target

#### 1.4.1 Data collection

| Essay element | NBA | This study | Cat. | Where |
|:---|:---|:---|:--:|:---|
| Source | Basketball Reference; one row per player-season; 1946 → 2024/25 | **Wyscout** (Combined Data, build 2026-09-01); one row per player × league × season; 2015/16 → 2025/26; 2,044 league-season files, 533,198 qualifying senior season-rows, 150,238 players, 217 senior leagues | **C** | RAW §2.4 |
| Attribute blocks collected | biographical; cumulative (G, GS, triple-doubles); per-game; per-game percentages; advanced (PER, USG%, TS%, OWS/DWS, OBPM/DBPM); honours (MVP, All-Star, All-NBA) | the same **blocks**, football instruments: biographical/physical; participation and availability; per-90 volume; success percentages; advanced/expected/possession-adjusted measures; honours and awards; **plus** market value and transfer history, which have no NBA analogue | **A** (the block structure) + **C** (the instruments) | RAW §4.2–§4.8 |
| Honours available | MVP, All-Star, All-NBA — league-internal, long-running, machine-readable | Ballon d'Or, Yashin Trophy, FIFPRO World 11, league and UCL Team/Player of the Season, European Golden Shoe. **Secondary-sourced** (Wikipedia plus corroborating outlets); no machine-readable official ranking source was located. Two Yashin rows remain unresolved to an id, both 10th place, with no Top-3 or label effect | **C** | RAW §2.11 |

#### 1.4.2 Data selection → eligibility

This is the part of the essay where the correspondence is **deliberately not one-to-one**, and PLAN §3.1 exists to say so.

| Dimension | NBA | This study | Cat. |
|:---|:---|:---|:--:|
| Season unit | an NBA regular season | a **Research Season (RS)** — a season meeting our minutes threshold inside our competition universe | **C** |
| What makes a season count | appearance, and ≥ **500 minutes** | **≥ 450 league minutes** in a senior first-team competition inside the 8-competition universe; reserve, B, academy and youth football excluded by regex on both club and league name | **C** |
| Career-length requirement | careers shorter than six seasons excluded (3,133 players removed) | **≥ 6 qualifying Research Seasons** inside the universe | **C** |
| Season indexing | NBA seasons are naturally consecutive in calendar time | the RS index is the **dense rank of the qualifying calendar year** — consecutive in the *index*, not necessarily in calendar time | **C** |
| Gap handling | not an issue in the source structure | **calendar gaps are real and are never filled, interpolated or imputed.** A sub-threshold or out-of-universe season simply produces no Research Season | **C** |
| Additional continuity filters | debut at age ≤ 25; ≥ 5 seasons by age 29; no interruption longer than one season; players appearing only before 1981/82 excluded | **not adopted.** Our continuity requirement is the Research-Season clock itself; no age-at-debut or age-by-29 filter exists | **C** |
| Left truncation | not applicable | the corpus begins at 2015/16, so a player active earlier has RS1 observed at our window boundary rather than at his true career start. **Documented, not corrected** — hence the feature name `age_at_first_observed_rs` | **C** |
| Competition scope | one league | **8 competitions in 2 tiers** for inputs; **Top Five only** for domestic outcome evidence | **C** |

> **Every row of that table is category C.** The minutes threshold, the six-season rule, the dense-rank clock, the gap policy, the tiering and the outcome universe are football decisions of ours, frozen upstream in `PRE_MODEL_RESEARCH_DESIGN.md`. **None is a published NBA criterion, and no numeric NBA threshold is asserted anywhere in our study.**

What *is* preserved is the **shape** of the design, and that is what makes the parallel legitimate: early-career input horizons, a disjoint later-career outcome window, three ordered outcome classes, and a population restricted to players observable long enough for the outcome to exist.

**One football-specific structure with no NBA counterpart: the two-tier universe.**

```
Tier 1 — Top Five            Premier League, La Liga, Serie A, Bundesliga, Ligue 1
Tier 2 — development path    Eredivisie, Primeira Liga, Championship

inputs  = all 8 competitions        domestic outcome evidence = Tier 1 only
```

The input universe is deliberately **broader** than the outcome universe, so that reaching Elite or Superstar requires a developmental transition rather than merely a level, and so that the same competition never supplies both the predictor and the evidence that the prediction was right. The NBA study had one league and therefore no such distinction to make.

#### 1.4.3 Feature engineering

| Essay element | NBA | This study | Cat. | Where |
|:---|:---|:---|:--:|:---|
| Engineered durability feature | **Seasons Played (SP)** — seasons with > 500 minutes | the analogous role is carried by the `CONTEXT_EXPOSURE` family (participation, tier and availability context, 6 members) | **C** | RAW §4.6 |
| Position encoding | one-hot into five binary indicators (PG, SG, SF, PF, C), explicitly to avoid imposing structure on a single shared feature space | **we do not encode position as a feature at all.** Position *partitions the study* into four separate models with four separate candidate pools. A goalkeeper and a forward do not share a feature space: `Save rate, %` is undefined for a forward and `Shots per 90` is meaningless for a goalkeeper | **C** | RAW §3.1, §4.9 |
| Awards as features | MVP / AS / NBA1 / NBA2 as binary input indicators | **no award is ever an input feature.** Awards appear only in the *target* definition. This is forced by our design: our outcome criteria are award-based, so an award predictor would be outcome evidence | **C** | RAW §2.6–§2.7 |
| Missingness | only `3%` missing (no attempts); imputed with zero | **no imputation at build time.** Missing means not observed, and stays missing through to the modelling stage; median imputation happens only inside the fold, immediately before ANOVA screening | **C** | RAW §5.9, §8.1 |
| Percentage rescaling | all 0–100 percentage statistics linearly rescaled to [0, 1] | **deliberately not applied.** Percentages remain on their native scale; the only distributional transform in RAW is `log1p` on the two monetary features | **C** | RAW §4.1, §5.6 |
| Trend / change features | none | **16 development indicators** in four sub-domains, built as Form-A slopes on the **Research-Season index** (never on calendar time, because gaps are real). These are H2's component D | **C** | RAW §4.5, §5.4 |

#### 1.4.4 "Datasets construction: modeling inputs" → the horizons

| Horizon | Input window | NBA counterpart | Cat. |
|:---|:---|:---|:--:|
| **RS1** | Research Season 1 only | the **Rookie season dataset** | **A** |
| **RS1_2** | Research Seasons 1–2 | **none** — our addition, a full and equal horizon rather than an appendix, because the one-to-two-season step is where the earliest developmental information appears | **C** |
| **RS1_3** | Research Seasons 1–3 | the **Three seasons dataset** | **A** |
| **RS1_5** | Research Seasons 1–5 | the **Five seasons dataset** | **A** |

| Essay element | NBA | This study | Cat. |
|:---|:---|:---|:--:|
| Why those horizons | aligned to the NBA contract lifecycle: rookie assessment, the team-option checkpoint in year three, the end of the rookie contract at five | aligned to **football development**: first season at the level, first observable development, first three seasons, and the complete early-career picture immediately before the outcome window opens | **C** |
| Aggregation rule | arithmetic means for numerical indicators; cumulative totals for counts; most-frequent position within the window | the same two-step grain (consolidate to player × Research Season, then aggregate over the horizon) with per-family consolidation rules; position recomputed **per horizon** from row-level minutes inside that horizon only | **A** (the rule shape) + **C** (per-family detail) |
| Excluded from modelling | team affiliation, season identifiers, **age, height and weight** | age and height are **retained** as the `PHYSICAL_DEMOGRAPHIC` family (2 members). This is a visible divergence: the essay drops physical attributes at the modelling step, we keep two of them | **C** |
| Candidate-count consequence | fixed 60 attributes for all three datasets | candidate counts **grow with the horizon**, because `trend_*` features do not exist at RS1: GK 21 → 30, DEF 30 → 40, MID 32 → 41, FWD 30 → 39 | **C** |

> **The horizon is an availability axis, and the forecast origin moves with it.** RS1 and RS1_5 are **not** forecasts made at the same career time: the observation endpoint moves from the end of RS1 to the end of RS5, closer to the outcome window opening at RS6, while the target definition stays fixed. The essay's three datasets carry exactly the same property; our masters state it explicitly because it bounds what H1 may be read to mean.

#### 1.4.5 "Datasets construction: modeling player classes" → the target

| Essay element | NBA | This study | Cat. | Where |
|:---|:---|:---|:--:|:---|
| Outcome window | aggregated statistics for **seasons 6 through 10**; for shorter careers, season 6 to the final active season | **nominal** Research Seasons **6–10**, common to every player and horizon; **realized** RS6 → last observable qualifying Research Season, capped at RS10, giving realized follow-up **t = 1 … 5** | **A** (the structure) + **C** (the realized-window treatment) | RAW §2.1 |
| Who defines the classes | expert-based rules developed with **five basketball professionals**; thresholds chosen to reflect sustained contribution, explicitly *not* to optimise model performance | expert-defined football criteria under the identical principle, frozen upstream before any model existed | **A** (the principle) + **C** (every criterion) | RAW §2.6–§2.8 |
| Top-class rule | **Elite Player** if ≥ 1 primary criterion (MVP, All-NBA First, ≥ 3 All-Star appearances) **or** ≥ 2 of seven secondary criteria | **Superstar** if ≥ 1 primary (Ballon d'Or / Yashin win, FIFPRO XI, 2× Top-Five TOTS, 2× UCL TOTS, Top-Five or UCL POTS, 2× UCL top scorer, Golden Shoe) **or** ≥ 2 counted secondary (TOTS once, major-award ranking, `MV_STANDING`, high G+A production, 2× scoring leader, 2× assist leader, GK/DEF clean-sheet standing) | **A** (the primary-or-two-secondary architecture) + **C** (all criteria) | RAW §2.6 |
| Middle-class rule | **High-Impact Starter** if non-Elite and ≥ 2 of seven sustained-performance conditions | **Elite** if non-Superstar and any of **three concepts**: `DIRECT_ACHIEVEMENT`, `ESTABLISHED_HIGH_LEVEL_PLAYER`, `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` — a concept-disjunction rather than a count of conditions | **C** | RAW §2.7 |
| Bottom class | **Rotation Player** — the residual | **Regular** — the residual. Both are residual, not positively defined, and both are therefore heterogeneous | **A** | RAW §2.8 |
| Double counting | not addressed | **nested-evidence suppression, exactly three rules**, so containment is never counted twice: two TOTS suppress "any TOTS"; a Ballon d'Or **win** suppresses Ballon d'Or Top 5; a Yashin **win** suppresses Yashin Top 3 | **C** | RAW §2.6 |
| Class priority | implied by the "non-Elite" wording | explicit and strict: **Superstar → Elite → Regular** | **C** | RAW §2.4 |
| Realized distribution | 46.60 / 39.81 / 13.59 % | **78.68 / 17.80 / 3.52 %** (1,653 / 374 / 74 of 2,101); class ratio **1 : 5.1 : 22.3** | — | RAW §2.5 |
| Ordinal treatment | "formulated as an ordinal multi-class classification problem", but modelled nominally; ordinality flagged as a discussion point | identical: the ordering `Regular < Elite < Superstar` is **noted as a limitation, never encoded**. No ordinal classifier was fitted | **A** | RAW §2.10, §23.1 |

**One target property the essay does not have, and which we must disclose.** Market value is **part of our target construction** — `MV_STANDING` in the Superstar criteria, `MV_ELITE` and both `ESTABLISHED_HIGH_LEVEL_PLAYER` branches in the Elite criteria. Market-valuation *predictors* therefore share a construct with the *outcome*. This is **partial construct overlap, not temporal leakage**: predictors read market value only inside the input window (RS ≤ H) and every class criterion is evaluated strictly inside RS6–10. It is the standing qualification on H2B and travels with every H2B statement (RAW §2.9, §19.8).

#### 1.4.6 The leakage claim

| Essay element | NBA | This study | Cat. |
|:---|:---|:---|:--:|
| The claim | "no data leakage occurs, as all input features are computed exclusively from the one-, three-, or five-season observation window, whereas the class labels are determined solely by player performance during seasons six to 10" | the identical claim, stated **more precisely** and then verified mechanically: every predictor is observed at or before Research Season H; every piece of class evidence at or after Research Season 6; and H ≤ 5 | **A** (the claim) + **C** (the precision and the verification) |
| Verification | asserted in prose | **mechanically asserted at four points**: at build time (608 E08 assertions), at selection time (`AUDIT 07-A`, `AUDIT 09-A`), at SHAP time (`13-A`, `13-B`) and at freeze time (27 assertions plus an independently reproduced root hash). All 608 E08 and all 64 E10 leakage assertions passed | **C** |
| What we corrected in our own wording | — | an earlier draft of ours claimed `final_class` is "never used in selection or tuning". That was **wrong and was corrected**: `y` *is* used in stratification, ANOVA, tuning and fitting. What makes the pipeline leakage-free is *which rows'* labels are read, not whether labels are read at all | **C** |

### 1.5 "Experiment setup" → our experimental design

#### 1.5.1 The experimental matrix

```
NBA                                        THIS STUDY
3 datasets  x 4 algorithms  = 12 cells     16 datasets x 4 algorithms = 64 cells
                                           (4 positions x 4 horizons = 16 datasets)
SHAP on RF / XGB / MLP = 9 cells           SHAP on RF / XGB / MLP     = 48 cells
```

The number 16 is **forced by the design**, not chosen: four positions (because the candidate pools are disjoint) times four horizons (because those are the H1 information levels).

#### 1.5.2 Cross-validation, splitting and the shared random structure

| Essay element | NBA paper | NBA public code | This study | Cat. | Where |
|:---|:---|:---|:---|:--:|:---|
| Outer structure | stratified **10-fold** cross-validation, with hyperparameter tuning on an **inner validation split** drawn from the training portion | one global `GridSearchCV(cv=10)` on the whole 80 %, **no outer loop**, consuming a hardcoded feature list | **the paper's nested structure** — documented discrepancy **#3**, resolved in the paper's favour | **A** | RAW §10 |
| Train/test split | not stated in the paper | `test_size=0.20`, `random_state=42`, stratified | 80/20 **player-level** split — **1,680 TRAIN / 421 TEST** — stratified on `RS1 pos_horizon × final_class` and **frozen across all horizons and both representations** | **B** (the ratio and seed) + **C** (the stratum and the freezing) | RAW §6.1 |
| Fold count | 10 | 10 | **10, reduced to K = 8 for goalkeepers only**, derived from realized minority support rather than asserted in advance | **A** + **C** (the reduction) | RAW §10.1 |
| Inner split | "an inner validation split" | — | **80/20** inner validation split | **C** | RAW §10.2 |
| Shared randomness | not applicable (one arm, one feature space) | — | outer folds and inner splits are **shared across all four algorithms and both representations**, persisted by `wyscout_id`. This is what makes the algorithm comparison paired, the Friedman blocks valid, and H3 a genuinely paired comparison | **C** | RAW §6, NORM §9.1 |
| Reproducibility device | "random seeds were fixed for all frameworks" | `random_state=42` | the same, **plus a canonical row-ordering rule** so that every seeded operation is reproducible regardless of file order (step E02), and TensorFlow determinism settings with a recorded determinism measurement | **B** + **C** | RAW §27 |
| Cross-arm synchronisation | not applicable | — | the two researchers never shared a software package: each regenerated the random structure deterministically from his own POOLs, and the two were checked by comparing **E03 invariant fingerprints (17/17)** and **E05 assignment hashes (5/5)** before any model was fitted | **C** | NORM §2 |

#### 1.5.3 Dimensionality reduction

| Essay element | NBA paper | NBA public code | This study | Cat. |
|:---|:---|:---|:---|:--:|
| Screening | univariate **ANOVA F-test**, retaining attributes scoring **above 0.4**, computed on training data only | `abs(Pearson r(feature, ordinal class code)) > 0.4`; `f_classif` is imported in four notebooks but **never called** | **the paper's ANOVA F-test**, `f_classif`, `F > 0.4` strict — documented discrepancy **#1**, resolved in the paper's favour, with the 31×–191× selectivity gap between the two rules quantified | **A** |
| Implementation choice | "ANOVA F-test" (no implementation named) | — | `f_classif` named as the one implementation, with **median imputation before ANOVA** and an explicit exclusion-and-logging rule for constant and non-finite-F features | **C** |
| Correlation pruning | pairwise correlations inspected via scatter plots; features with correlation **above 0.9** identified; one of each pair removed, **"prioritizing more interpretable or aggregate measures"** | — | the identical `|r| > 0.90` criterion and the identical interpretability preference, applied as **13 recorded decisions** study-wide, each published with its correlation value and the retained member | **A** |
| Where selection happens | "based exclusively on the training data" | a hardcoded final list reused everywhere | **three distinct scopes, enforced by audit**: the reported set from the full 80 % (reporting only), per-fold re-selection inside CV, and the final model re-selecting from all candidates. `AUDIT 07-A` and `AUDIT 09-A` enforce the boundary | **A** + **C** |
| Reported outcome | a single final set of **15 features**: SP, GS, MP, FG, FT, TRB, TOV, PTS, PER, USG%, DWS, WS, WS/48, BPM, AS | — | **16 final feature sets**, one per dataset, of 17–39 features. Retention is high (e.g. GK_RS1 17 of 21; DEF_RS1_5 39 of 40), which was **anticipated in advance**: PLAN §9.2 predicted that correlation pruning, not ANOVA, would do the real reducing — as it did in the source study, which went from 59 candidates to 15 | **C** |
| Low selectivity | treated as unremarkable | — | pre-registered as **"a recorded finding, never a failure, and never a reason to change the threshold"** | **C** |
| Stability reporting | not reported | — | a per-fold **selection-stability diagnostic** (559 feature-dataset rows), diagnostic only and never used to alter a selection | **C** |
| Acknowledged weakness | the authors call their reduction "relatively basic" and note that residual dependencies may remain and may affect importance estimates | we inherit the method **and the acknowledgement**, unchanged, and disclose it as a limitation rather than silently improving it | **A** |

#### 1.5.4 Class imbalance

| Essay element | NBA paper | NBA public code | This study | Cat. |
|:---|:---|:---|:---|:--:|
| The two approaches | SMOTE oversampling **and** cost-sensitive inverse class-frequency weighting | both appear, unevenly | the identical two arms, and **only** those two | **A** |
| How the choice is made | "can be treated as a model hyperparameter and was selected via cross-validation" | SMOTE applied once to all of `X_train` **outside any CV**; an imbalance axis only for LogReg and RF; none for XGBoost; no grid at all for the MLP | **imbalance as a tuned grid axis, inside the fold, for all four algorithms** — documented discrepancy **#2**, resolved in the paper's favour | **A** |
| Ordering | not stated | SMOTE before scaling | SMOTE **then** scale, inside an `imblearn.Pipeline` so resampling happens during `fit` only | **B** |
| Neighbour count | not stated | SMOTE default `k_neighbors=5` | the default, **reduced where realized minority support requires it** (k = 4 for GK) | **B** + **C** |
| Routing | not stated | `class_weight` kwargs | the weighting arm is routed per library: **XGB** via `model__sample_weight`, **MLP** via `class_weight` on the `KerasClassifier` **constructor**, both verified against the pinned library sources | **C** |

#### 1.5.5 The second experiment: era adjustment → context normalization

This is **H3's machinery**, and it is the single place where we follow the essay's *intent* with a materially different instrument.

| Essay element | NBA | This study | Cat. |
|:---|:---|:---|:--:|
| Why a second representation exists | NBA basketball has drifted — three-point emphasis, efficiency, assist rates — so raw statistics are not comparable across eras | football statistics are not comparable across **competitive contexts**: 66.8 % of our RS1–3 input rows come from the Top Five, so roughly a third of the early feature matrix is from a different competitive context. In RAW, a Championship goal counts the same as a Premier League goal | **A** (that the problem exists and deserves a second arm) |
| The adjustment axis | **era** — a three-way temporal partition (Classic 1980–1994, Transitional 1995–2013, Modern since 2013) | **calendar season × coarse position** — eleven seasons, four positions. No era discretisation; and a **positional** axis that the single-feature-space NBA design could not have | **C** |
| The adjustment operation | each data point **scaled using the era average** for each statistic. The authors chose scaling over within-era standardization because distributions are highly skewed, robustness matters, and the target is ordinal | **season- and position-relative robust z-scores**: `z = (T(x) − median(R)) / (IQR(R)/1.349)`, where five transformations `T` (identity, log1p, sqrt, logit, Haldane–Anscombe empirical logit) were selected per feature by a pre-registered, **label-free** rule on reference-distribution shape only. No clipping, no winsorising, no shrinkage, no percentile transform | **C** |
| The reference population | the era's players | **`R(p, s)`** — for coarse position `p` and calendar season `s`: all qualifying **same-position** player-league-season rows of that season with ≥ 450 minutes, **pooled across the eight universe competitions**. Sizes: GK 2,485 rows / 751 players · DEF 13,111 / 3,902 · MID 10,815 / 3,829 · FWD 8,253 / 3,174. The study's own 2,101 players are only ~27–31 % of each reference | **C** |
| **No per-league parameters** | — | **there are no league-specific normalization parameters.** Both tiers are pooled inside each (position, season) reference. A statement that the adjustment is "per league-season" would be wrong | **C** |
| Where the adjustment sits | on the assembled dataset | at the **season-row level, before** the frozen aggregation into horizon features, so the unchanged converter builds the horizon features from already-adjusted season rows | **C** |
| What is left unadjusted | all statistics scaled | **non-professional variables are left raw**: exposure/context, market value, transfer history, age, height, injuries, tier. Market value was explicitly permitted to be normalized and deliberately was not. 11–22 columns change per POOL | **C** |
| Invariants across arms | the two NBA experiments share players and labels implicitly | **exactly three columns** must be byte-identical across RAW and NORMALIZED: `wyscout_id`, `pos_horizon`, `final_class`. Nothing else is asserted identical, and every performance difference is a **result**, not a defect | **C** |

#### 1.5.6 Models and hyperparameter grids

| | NBA paper's stated grid | This study | Cat. |
|:---|:---|:---|:--:|
| **Logistic Regression** | regularization `C` in [0.01, 10], plus class-imbalance handling; reported best `C = 10` with the balanced setting | **8 configurations** — the paper's `C` interval instantiated on a discrete grid × the two imbalance arms; `penalty`, `solver` and `max_iter` taken from the public code | **A** + **B** |
| **Random Forest** | `n_estimators` 100–500; `max_depth` unrestricted / 10 / 20 / 50; `min_samples_split` 2 / 5 / 10; `min_samples_leaf` 1 / 2 / 5; `max_leaf_nodes` 10–30. Reported best: 200 estimators, unrestricted depth, 25 leaf nodes, min leaf 2 | **1,440 configurations** over the paper's five axes. **`max_features` is deliberately not a grid axis** — it is absent from the paper's grid, and the paper governs | **A** + **B** |
| **XGBoost** | boosting rounds 100–500; learning rate [0.01, 0.4]; `max_depth` 3–6; subsample 0.8–1.0. Reported best: low learning rate, most estimators, depth 3, subsample 0.9 | **480 configurations** over the paper's four axes; `eval_metric` from the code, `objective` and `num_class` inferred, **`tree_method` not set** and the library's resolved behaviour captured verbatim via `booster.save_config()` | **A** + **B** |
| **MLP** | architectures [64], [128], [300], [128,64], [300,128], [300,128,64]; activations ReLU and tanh; batch sizes 16–64; Adam; 100 epochs, no early stopping. Reported best: one hidden layer, tanh, Adam | **72 configurations** over the paper's six architectures × two activations × three batch sizes. Full construction from the code: three-unit softmax output, sparse categorical cross-entropy, `'adam'` with Keras defaults, no dropout, no regularization, Glorot-uniform initialization, 100 epochs, no callbacks | **A** + **B** |
| **Total** | — | **2,000 configurations per dataset**, scored under the nested structure | — |
| Tuning objective | not stated as a single criterion | **macro ROC AUC (OvR), one criterion for all four algorithms.** This could **not** be lifted from the source: the public code uses `roc_auc_ovo` for LogReg and KNN, `f1_macro` for RF and XGBoost, and no grid search at all for the MLP. Tuning competing algorithms against different objectives would invalidate the algorithm comparison | **C** |
| Tie-breaks | not addressed | **deterministic tie-break orders**, applied only to exact inner-score ties — because up to 1,440 configurations scored on a small minority class makes near-ties common. Made *reproducible rather than resolved* | **C** |
| Scaling | not stated | absent for tree-based models, per the public code | **B** |
| Calibration | **none** | **none** — deliberately, matching the source. This is precisely why probabilities are never pooled across our four position models | **A** |

#### 1.5.7 Evaluation metrics

| Essay element | NBA | This study | Cat. |
|:---|:---|:---|:--:|
| Metrics computed | precision, recall, F1, **ROC AUC under One-vs-Rest**, and **PR AUC** | the identical set | **A** |
| Primary metrics | "we selected **ROC AUC and PR AUC** as the primary metrics for evaluating and comparing the machine learning algorithms" | a **co-primary pair**: macro ROC AUC and macro **average precision**, used for the algorithm comparison, H1 and H3 | **A** |
| PR AUC operationalisation | "PR AUC" | **Average Precision via `average_precision_score`**, explicitly flagged as the operational quantity, with **no equivalence claim** to a trapezoidal PR area | **C** |
| Per-class metrics | per-class ROC AUC and PR values; the public code built **separate binary one-vs-rest models with their own re-splits per class** | per-class values read from the **single multiclass model's** probabilities — documented discrepancy **#4**, resolved in the paper's favour | **A** |
| Cross-dataset aggregation | macro averages across the three classes of one shared model | **a three-route split that the NBA design never needed**, because we fit four independent position models with no calibration step: **route 13.1** single-model metrics; **route 13.2.1** pooled **hard labels** only; **routes 13.2.2 / 13.2.3** position-**stratified** ROC AUC (pair-count-weighted) and average precision (positives-weighted). **Pooling probabilities across position models is forbidden** | **C** |
| AP baseline | not reported | a **mandatory prevalence baseline** beside every stratified AP figure (0.3373 / 0.3374 / 0.3391 / 0.3394 by horizon); AP lift is optional and descriptive only | **C** |
| Tuning vs evaluation | one implicit objective | the **single tuning objective is kept separate from the co-primary evaluation pair**, by design | **C** |
| Confidence intervals | reported as mean ± SD across CV folds | CV figures carry fold SDs; **no confidence interval is attached to any sealed-TEST metric, and none may be added** | **C** |

### 1.6 "Results and discussion" → our results

#### 1.6.1 Classification results

| Essay element | NBA result | This study's result | Where |
|:---|:---|:---|:---|
| CV stability | "high model stability, minimal variance across the validation folds" | fold SDs published for all 64 cells; CV and sealed-TEST evidence **never mixed in the same estimator**, only shown side by side | RAW §12.1, Appendix A.3 |
| Headline test performance | RF 0.671 (rookie) → 0.793 (three) → 0.859 (five) macro ROC AUC | macro ROC AUC spans **0.5291 to 0.9257** across 64 cells. Best cells: GK_RS1_5 RF **0.9257**, FWD_RS1_5 RF 0.9071, MID_RS1_5 RF 0.9012; best macro AP FWD_RS1_5 XGB **0.8374** against a 0.339 baseline | RAW §12.2 |
| Which class is easiest | "Elite Players are the easiest to predict, while High-Impact Starters has the lowest performance… consistent with the structure of the ordinal classification problem" | **the same shape, in our vocabulary**: ranking performance on the extreme class is strong where hard-label classification of it is not — e.g. DEF_RS1_5 RF Superstar ROC AUC **0.9670 with F1 0.000** — which must always be reported together with the fact that **no decision-threshold search was performed** | RAW §12.3, §25 (findings 19–20) |
| Horizon effect | metrics increase with the number of seasons | the same, and quantified: RS1→RS1_5 is positive for **all four algorithms on both co-primary metrics**, +0.085 to +0.166 stratified ROC AUC and +0.061 to +0.204 stratified AP; **11 of 12** overall contrasts positive on each metric | RAW §16.3 |
| A non-monotonicity the essay could not see | three horizons, no intermediate step | our extra horizon exposes **where the gain fails**: the only two negative overall contrasts are at **RS1→RS1_2** (−0.0071 LOGREG ROC AUC, −0.0028 MLP AP), and in DEF **all four algorithms** are negative at that step on ROC AUC | RAW §14.3, §16.3 |

#### 1.6.2 Comparative analysis across algorithms

| Essay element | NBA result | This study's result |
|:---|:---|:---|
| Best algorithm | RF best on the rookie dataset; RF/MLP comparable at three seasons; at five seasons differences "become less pronounced" and MLP is declared best on PR AUC | **algorithm choice matters far less than horizon choice.** RF leads macro ROC AUC in **11 of 16** datasets but leads **both** co-primary metrics in only **6 of 16**, and the CV leader differs from the TEST leader in **11 of 16** |
| The benchmark | LogReg "consistent with" RF on the rookie dataset; LogReg achieves the **highest** performance on the era-adjusted three- and five-season datasets | **the linear benchmark remains competitive**: LogReg leads FWD_RS1 on both co-primary metrics (0.7931 / 0.6274), leads AP at FWD_RS1_2, posts the highest macro F1 at MID_RS1_5 (0.6088 vs RF 0.5046), and records Superstar recall 1.000 at FWD_RS1 |
| "Best algorithm" status | declared per dataset | declared **per dataset per metric**, never as a study-wide winner |

#### 1.6.3 SHAP and explainability

| Essay element | NBA | This study | Cat. |
|:---|:---|:---|:--:|
| Which models are explained | SHAP on RF, XGBoost and MLP; **not** the Logistic Regression benchmark | the identical rule — 48 SHAP cells, with `SHAP = N/A` recorded for LogReg wherever a table has a SHAP column | **A** |
| Explainer | approximate SHAP for complex models | the **model-agnostic** `shap.Explainer` on `predict_proba`, applied to the **final estimator in its final feature space**; the feature-count-dependent Exact/Permutation dispatch is **recorded, never overridden** | **B** + **C** |
| Background / explained data | not stated | training data as background with SHAP's own 100-row auto-subsample; **held-out test data** as the explained observations | **B** |
| Importance quantity | `mean(|SHAP|)` per class, presented as **Top-3** | `mean(|SHAP|)` per class, then **summed across the three classes** for the global ranking; Top-3 and Top-5 presentation | **B** + **C** |
| The two rank perspectives | (1) average ranks per attribute **across datasets** for each algorithm; (2) average ranks per attribute **across algorithms** for each dataset | **both perspectives preserved, and made eligibility-aware**, because our four positions have different candidate pools where the NBA had one | **A** + **C** |
| Cross-position aggregation | not applicable | **raw ranks are never averaged across positions.** We use **rank percentiles**, `percentile = 1 − (rank−1)/(n_cell−1)`, so 1.0 is the most important feature of its cell; cross-position statements are made only through the frozen family map | **C** |
| Non-selection | not addressed | **non-selection is never treated as low importance.** A feature not selected in a cell gets **no value** in that cell — never a zero. This single rule is what makes every H2 and H2B number honest | **C** |
| Additivity checking | not reported | a **two-level SHAP additivity audit** with the public code's tolerances (`atol=1e-2, rtol=1e-2`), plus a per-model record of the resolved explainer class | **B** + **C** |
| Headline finding | **PER** has the highest average SHAP attribution in **all nine** model-dataset combinations; WS the only other consistent Top-5 member | **no single feature dominates comparably among professional statistics.** The most prominent *family* is `MARKET_VALUATION`; the most prominent *professional* feature is **traditional**, not advanced — GK `Conceded goals per 90` at 0.8061, the only professional feature to reach rank 1 of its cell | — |
| Causal warning | SHAP "should not be interpreted as evidence of causality" | adopted verbatim as a standing prohibition across all three masters | **A** |

#### 1.6.4 Misclassification analysis

| Essay element | NBA | This study | Cat. |
|:---|:---|:---|:--:|
| Why it is done | the extreme classes are "clear edge cases that are of the greatest importance" in an ordinal task | identical motivation | **A** |
| What is exported | extreme misclassifications between the top and bottom classes, with named players | **three error shapes** over all four algorithms (the essay covers three): A (true top predicted bottom), B (true bottom predicted top), C | **A** + **C** |
| Scale of the finding | Elite→Rotation errors occur **only** in the rookie dataset: MLP 8 (4.23 %), XGB 6 (3.17 %), RF 4 (2.12 %); none at three or five seasons | **380 RAW extreme cases in total**, strongly asymmetric: **174 false-Superstar against 38 missed-Superstar**; and the total falls **121 → 107 → 87 → 65** across RS1 / RS1_2 / RS1_3 / RS1_5 — a **46 % reduction**, which is independent error-side corroboration of H1 | — |
| Interpretation of the errors | errors concentrate among players with low initial exposure and atypical development — European players (6 of 18), low draft picks (6 of 18), undrafted (2 of 18) | errors concentrate analogously; recurring hard cases are published per player, and in the joint comparison **7 players are misclassified in all sixteen cells by both representations** | — |
| Ordinal structure in the errors | the pattern is read as consistent with the ordinal problem | the same, quantified: across all 16 pooled confusion matrices a true Superstar is most often misplaced into **Elite** rather than Regular — **the models reproduce the target's ordinal structure without being told it exists** | — |

#### 1.6.5 The era-adjusted experiment and the statistical tests

| Essay element | NBA | This study | Cat. |
|:---|:---|:---|:--:|
| Second-experiment reporting | era-adjusted CV and test tables presented beside the originals; "a key finding… is the divergence between evaluation metrics" | our two arms are reported in **two independent masters**, then compared once in a **third**, with the paired deltas published individually rather than as two tables the reader must difference | **C** |
| Metric divergence | highest ROC AUC on Elite Players, highest PR AUC on Rotation Players — read as a key finding | the identical phenomenon, **pre-registered**: PLAN §22.2 registers co-primary metric disagreement in advance as a finding to "record and continue", not a defect to repair. It is reported at every level: **17 of 64** matched cells and **7 of 16** overall-horizon cells disagree | **C** |
| Era effect on the hierarchy | "they do not fundamentally alter the relative performance hierarchy of the models… data drift affects the magnitude of predictive performance rather than the relative effectiveness of ML models" | the closest analogue in our results: the **family prominence ordering does not change — 0 of 6 families change rank** between arms, and **42 of 48** SHAP cells keep the same rank-1 feature | — |
| Friedman test | Friedman on **F1 and ROC AUC**; significant for the three-season dataset on ROC AUC and the five-season dataset on F1 | Friedman on the identical two metric families, **32 tests per arm**, with **Holm correction across the 16 omnibus tests per metric family** — a correction the source does not apply | **A** + **C** |
| Nemenyi post-hoc | at the **0.90** confidence level; one significant pair (MLP vs LogReg, three-season era-adjusted dataset) | the identical 0.90 level. **RAW: 1 of 32 survives Holm** — FWD_RS1_3 macro ROC AUC, χ² = 17.1600, p_raw 0.00065516, **p_Holm = 0.01048256**, with Nemenyi separating RF vs LOGREG (0.001570) and RF vs MLP (0.002989) but not RF vs XGB (0.2257). **NORMALIZED: 0 of 32.** Across the 32 paired tests: 31 significant in neither, 1 in RAW only | — |
| What the tests are allowed to say | the conclusion cites significant differences while calling **H3** partially supported | **the tests answer the algorithm question only.** They are never combined into a representation-level test — documented discrepancy **#5** | **A** |

#### 1.6.6 What the comparison of the two arms actually produced

The essay reports its era-adjusted experiment as a second set of tables. Our E19 stage computes the **paired difference** instead, with the direction fixed in advance as `Δ = NORMALIZED − RAW`.

| Comparison level | Evidence |
|:---|:---|
| Co-primary, overall horizon (16 cells) | ROC AUC mean Δ **−0.0020** (9 positive / 7 negative) · AP mean Δ **+0.0023** (8 / 8) |
| Co-primary, matched cells (64 cells) | ROC AUC mean Δ **−0.0026** (33 / 31) · AP mean Δ **+0.0034** (32 / 32) |
| Metric agreement | matched cells: 24 both favour NORMALIZED, 23 both favour RAW, **17 disagree**. Overall horizon: 5 / 4 / **7 disagree** |
| Algorithm sign agreement | **0 of 8** horizon × metric combinations show all four algorithms agreeing |
| Position signs | ROC AUC: GK − DEF + MID − FWD − · AP: GK + DEF + MID + FWD − |
| Algorithm signs | ROC AUC: LOGREG + RF − XGB + MLP − · AP: LOGREG − RF − XGB + MLP + |
| CV versus sealed TEST | CV leans **positive** on both metrics (+0.0036 / +0.0034) where TEST does not; the two estimators agree on the sign in only **22 of 64** cells for ROC AUC and **26 of 64** for AP |
| Feature selection | mean Jaccard of final sets **0.9627**; 8 of 16 datasets select an identical set; 3 RAW-only and 13 NORMALIZED-only selections; 3 of 14 correlation-pruning decisions differ |
| Explainability | **0 of 6** families change rank; 42 of 48 cells share a rank-1 feature; mean Spearman ρ 0.774; mean Top-3 overlap 2.29 of 3 |
| Errors | extreme cases 380 → 401; at player level 266 fixed and 301 broken, **net −35** of 6,736 paired predictions |

**Direction, stated once:** `Δ = NORMALIZED − RAW`, fixed before execution, so a positive delta always favours the context-adjusted representation. All **1,152 paired deltas** remain published individually.

### 1.7 Conclusion

| Essay element | NBA conclusion | This study's conclusion | Where |
|:---|:---|:---|:---|
| H1 | **supported** | **`consistent evidence supporting H1`** in **both** arms | RAW §16.2, NORM §16 |
| H2 | **supported** (PER and WS consistently dominant) | **`mixed evidence`** in **both** arms — component A mixed, component D mixed, integrated mixed. Position-dependent and indicator-dependent, not a single pooled result | RAW §18.3, NORM §18.8 |
| H2B | — | **`consistent evidence supporting H2B`** in both arms (5 of 5 prominence components), with the construct-overlap qualification attached | RAW §19.2, NORM §19.5 |
| H3 | **partially supported** | **`mixed / partial evidence`** — one of exactly three pre-specified PLAN §19.4 labels | E19 §14 |
| Best algorithm | RF early, MLP at five seasons | no study-wide winner; algorithm effects are largely not statistically detectable after correction | RAW §15 |
| Most important feature | **PER**, in all nine combinations | no professional analogue of PER; the prominent family is market valuation, and the prominent professional indicators are position-specific | RAW §18, §19 |

**The H3 convergence is worth stating precisely, because it is a genuine finding and not a coincidence of wording.** The essay reached "partially supported" by a different route — significant algorithm differences that nonetheless left the algorithm ranking unchanged. We reached `mixed / partial evidence` from pre-specified descriptive criteria: the two co-primary metrics carry **opposite mean signs at both levels**, they disagree in 17 of 64 and 7 of 16 comparisons, **0 of 8** horizon × metric combinations show four-way algorithm agreement, and positions split. A positive effect **is** present in identifiable places — AP positive on average at both levels, defenders positive on both metrics, XGBoost positive on both, cross-validation leaning positive — which is exactly why the label is *mixed/partial* rather than *no evidence*.

**Where we land on the essay's own H2 claim.** The essay found advanced efficiency metrics (PER, WS) dominant; we found **`mixed evidence`** in both arms, with the advanced-versus-basic contrast **negative overall** (RAW −0.0301, NORMALIZED −0.0287) and the direction flipping by position: positive for defenders (RAW +0.1192, sign-uniform across 3 of 3 algorithms and 4 of 4 horizons) and negative for midfielders (−0.1289) and forwards (−0.1175). This divergence from the source study is a **result**, and it survived an audit that confirmed it is attribution and not coverage: none of the 17 MID / 13 FWD probed metrics failed to enter any model, and all 24 MID/FWD SHAP combinations reconstruct exactly.

### 1.8 Future work and limitations

| Essay element | NBA | This study | Cat. |
|:---|:---|:---|:--:|
| Expand with trend-based indicators | named as future work | **already in the primary study** as `DEVELOPMENT_TREND` and H2 component D — 16 indicators across four sub-domains | **C** |
| Pace-adjusted indicators | named as future work | the closest analogue is in the primary study as possession-adjusted measures inside `ADVANCED_PERFORMANCE` (e.g. `PAdj Interceptions`, `PAdj Sliding tackles`) | **C** |
| More advanced feature selection | named as future work | **deliberately not done.** We reproduce the source's ANOVA-plus-correlation method and inherit its acknowledged weakness, so that the comparison stays faithful | **A** |
| Rolling / forward-chaining evaluation | named as future work | **not done.** Our horizon axis moves the forecast origin but is not a forward-chaining scheme; the limitation is disclosed rather than repaired | **C** |
| Web decision-support tool | named as future work | out of scope | — |
| Quantifying survivorship bias | named as an important limitation, discussed qualitatively but **not quantified** | the identical position: our ≥ 6-Research-Season rule creates the same bias, it is **documented and not quantified**, and we additionally publish the coverage shortfall — **95.1 %** of benchmark Superstars and **84.4 %** of benchmark Elites fall inside the eligible population, with the four and 46 misses documented individually | **C** |
| Right-censoring | not discussed | **disclosed as the steepest confounder**: the corpus ends in 2025/26, so realized follow-up is **t = 1 … 5** outcome seasons rather than always five. It applies **identically to both arms**, so it cannot explain any RAW-versus-NORMALIZED difference | **C** |
| Residual collinearity | acknowledged as possibly affecting importance estimates | acknowledged identically; our correlation-pruning decisions are all published, and the three decisions that differ between arms are named individually | **A** |
| Ordinality unused | flagged as a discussion point | flagged identically; **no ordinal classifier was fitted** | **A** |
| A limitation the essay does not have | — | the NORMALIZED reference population is **not fold-specific**: season rows belonging to sealed-TEST players contribute to the reference distributions, an estimated ≈5–6 % of the season-row mass. Described exactly as implemented, and **not** labelled supervised leakage — the reference never reads `final_class` or any outcome-window information (E19 limitation L4) | **C** |

---

## 2. The five documented paper-versus-code discrepancies

Each was resolved **in the paper's favour** and must be disclosed in the manuscript limitations. This table is the compact form of PLAN §2; the masters carry it too (RAW §1.3, NORM §1).

| # | The paper says | The public code does | We do | Plan § |
|:--:|:---|:---|:---|:--|
| 1 | ANOVA F-test, `F > 0.4` | `abs(Pearson r(feature, ordinal class code)) > 0.4`; `f_classif` imported in four notebooks but never called | the paper's **ANOVA F-test** | §9.1 |
| 2 | imbalance handling is a tuned hyperparameter | SMOTE applied once to all of `X_train` outside any CV; an imbalance axis only for LogReg and RF; none for XGBoost; no grid at all for the MLP | the paper — **imbalance as a tuned axis, inside the fold, for all four algorithms** | §11 |
| 3 | stratified 10-fold CV with an inner validation split for tuning | one global `GridSearchCV(cv=10)` on the whole 80 %, no outer loop, consuming a hardcoded feature list | the paper's **nested structure** | §8.3 |
| 4 | per-class ROC AUC and PR performance | separate binary one-vs-rest models with their own re-splits per class | per-class values from the **single multiclass model's** probabilities | §14.2 |
| 5 | Friedman/Nemenyi compares **algorithms**; the conclusion nonetheless cites significance while calling H3 partially supported, though no representation-level test is specified | no statistical-test code is exposed | reproduce Friedman/Nemenyi **for the algorithm question only**; evaluate H3 **descriptively**; add **no** inferential H3 test | §19.5 |

**Discrepancy #5 deserves a sentence of its own in the Discussion.** It is a documented ambiguity *in the source study*, recorded as a property of that design — **not an error we silently corrected**. PLAN §19.4 registers no inferential H3 test and states: *"No inferential H3 test will be added after the results are seen."* None was.

---

## 3. What this study adds that the essay does not have

Each item is category **C** and must be presented as ours.

| Addition | Why it exists | Where |
|:---|:---|:---|
| **Four position-specific feature spaces** | a goalkeeper and a forward do not share a candidate pool; one shared space would require either a mostly-missing matrix or a lowest-common-denominator feature set | RAW §3.1, §4.9 |
| **The RS1–2 horizon** | a full and equal fourth horizon, because the one-to-two-season step is where developmental information first exists — and, as it turned out, where the H1 gain fails | RAW §3.2, §14.3 |
| **H2 component D** (development) | restored from the frozen upstream design `PRE_MODEL_RESEARCH_DESIGN.md` §6, which had always posed H2 in two parts. The downstream operationalisation had narrowed it to the NBA paper's single contrast without recording the narrowing as a scope change; PLAN §26 (2026-10-11) restored it. **This restored an earlier research question; it did not introduce a post-result hypothesis** — the developmental features were built, selected and SHAP-ranked throughout; only the H2 *test* had lost them | PLAN §26, RAW §18.7 |
| **H2B** (market valuation) | football has a continuously observed market-value signal with no NBA analogue. Declared as an extension under PLAN §23 and reported with its target-overlap qualification | RAW §19 |
| **The three-route metric split** | forced by fitting four independent position models with no calibration step: pooling probabilities across them would be meaningless | RAW §11.4 |
| **The mandatory AP prevalence baseline** | our minority class is 3.52 %, so an average-precision figure without its no-skill baseline is uninterpretable | RAW §11.3 |
| **Holm correction across the omnibus tests** | 32 Friedman tests per arm instead of the source's handful | RAW §22 |
| **The two-tier competition universe** | inputs broader than outcomes, so that the outcome is a developmental transition and the predictor never doubles as outcome evidence | RAW §2.3 |
| **Freeze and seal integrity** | each arm's results are frozen under an `ARTEFACT_MANIFEST.csv` and a root hash; E19 is sealed likewise, with an amendment register and a `supersedes_root` lineage | RAW §27, E19 §20 |
| **A paired E19 stage with 33 metric mappings** | the two arms were executed by two researchers in separate trees, so a metric-name harmonization crosswalk had to be built and validated before any delta could be computed | E19 §4, RAW Appendix E |
| **A selection-stability diagnostic** | 559 feature-dataset rows, diagnostic only | RAW §8.7 |

---

## 4. What the essay has that we deliberately did **not** do

This is PLAN §23, the exclusion boundary. **These are limitations of the frozen study, not pending work.** None may be promoted into a required analysis, and none may be folded into the primary results.

- No calibration study.
- No advanced-feature **ablation** — therefore **no incremental-value claim is admissible anywhere**: not "advanced features add X % performance", not "development information improves the model", not "market value contributes N points of AUC".
- No additional model families. **KNN exists in the NBA repository but not in the paper, and is excluded.**
- No ordinal classifier.
- No alternative target definition.
- No post-hoc decision-threshold search.
- No feature engineering beyond what is frozen, and no change to the candidate pools.
- No resampling scheme beyond the two published arms.
- No player removed on the basis of model performance.
- No change to the population, the position cohorts, the horizons or the class definitions.
- **No inferential H3 test.**
- No additional primary family of Friedman tests.

> PLAN §23 closes: *"Any of these, if wanted later, is a clearly labelled **extension**, executed and reported **after** this NBA-parallel study is frozen, and never folded into the primary results."*

---

## 5. The executed stage ladder

The essay has two experiments. We have one procedure, executed twice independently, then compared once. Stage identifiers are the project's own `E`-numbering (`EXECUTION_FROM_POOLS.md` §0).

| Stage | What it does | Essay counterpart |
|:---|:---|:---|
| **E00–E02** | stage the 16 POOL files under neutral working names; declare representation identity once in `RUN_IDENTITY.json`; apply the canonical row-ordering rule that makes every seeded operation reproducible | "Data collection" / "Data selection" |
| **E03** | verify the three cross-representation invariants and publish the invariant fingerprints | — |
| **E04–E06** | generate the shared random structure — the player-level split, the outer folds, the inner splits — deterministically, and validate the pipeline machinery | "stratified 10-fold cross-validation… inner validation split" |
| **E07** | the reported feature sets on the full 80 % TRAIN (reporting only), under `AUDIT 07-A` | "Dimensionality reduction" |
| **E08–E09** | nested cross-validation with per-fold re-selection and per-fold tuning, under `AUDIT 09-A` | "Hyperparameter optimization was conducted using a grid search procedure" |
| **E10** | final fitting and the **single** sealed-TEST evaluation of the 64 models on 421 held-out players, written once to the evaluation log | Tables 3–6 |
| **E11–E13** | overall-horizon results, the algorithm comparison, the H1 horizon deltas → **H1** | "Classification results" plus the horizon reading of H1 |
| **E14–E15** | SHAP, the rank perspectives, the family landscape → **H2** | "Top-3 attributes ranked by SHAP importance" plus H2 |
| **H2B** | the declared market-valuation extension, executed after the freeze and **outside** the frozen set | — |
| **E16** | the extreme-misclassification analysis, all four algorithms | "Discussion" (the misclassified-players case study) |
| **E17** | Friedman / Holm / Nemenyi on the **algorithm** question | "we applied the Friedman test… followed by a Nemenyi post-hoc test" |
| **E18** | the freeze: `ARTEFACT_MANIFEST.csv`, `FROZEN.txt`, root hash, independent re-verification | — |
| **E19** | the **joint** read-only comparison of the two frozen result sets → **H3**, Table J, and the H3 verdict | "Classification results with era-adjusted dataset" |
| **after E19** | **nothing.** `EXECUTION_FROM_POOLS.md` records for E19, under **Next**: *"None. The study is complete."* | "Conclusion" |

---

## 6. Final status of the executed study

| Branch | Stage coverage | Root | Status |
|:---|:---|:---|:---|
| **RAW** | E00–E18 + H1 / H2 / H2B | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` (249 artefacts) | **frozen, verified** |
| **NORMALIZED** | E00–E18 + H1 / H2 / H2B | `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f` (168 artefacts) | **frozen, verified** |
| **JOINT (E19 / H3)** | E19 | `1a88227d3c1448276a398bb9e2e034fbc4eaa0549b894d084590c9b662d19d41` (97 artefacts) | **sealed, verified** |

| Hypothesis | Source | RAW | NORMALIZED | Joint |
|:---|:---|:---|:---|:---|
| **H1** | **A** | `consistent evidence supporting H1` | `consistent evidence supporting H1` | — |
| **H2** | **A** + **C** | `mixed evidence` | `mixed evidence` | explanation patterns compared, **verdicts untouched** |
| **H2B** | **C** | `consistent evidence supporting H2B` | `consistent evidence supporting H2B` | boundary handled in E19 §17.3 |
| **H3** | **A** | not an output of one arm | not an output of one arm | **`mixed / partial evidence`** |

**Pre-execution gates 38 PASS / 0 FAIL / 2 NOTE · E19 validation gates 20 PASS / 0 FAIL · harmonization validator 40 PASS / 0 FAIL.**

> **Scientific execution is complete through E19/H3. There is no E20, no H4, and no remaining computation. The work that remains is manuscript preparation.**

---

## 7. Which of our documents to write each essay section from

| Essay section | Write from | Also consult |
|:---|:---|:---|
| Abstract | all three masters | this map, §6 |
| Introduction | this map §1.2 for the hypothesis derivation | `COMPLETE_RESEARCH_PLAN.md` §1–§3 |
| Theoretical background | the essay's own structure | our masters' algorithm sections for what we actually ran |
| Literature review | **not transferable** — a football-specific review is required | the essay's four-direction taxonomy as a template |
| Methods — shared pipeline | **RAW master** §2–§11 | this map §1.4–§1.5 |
| Methods — normalization | **NORMALIZED master** §4–§5 | this map §1.5.5 |
| Methods — paired comparison | **E19 master** §3–§5 | RAW Appendix E (the 33 mappings) |
| Results — per arm | **RAW** §12–§22 · **NORMALIZED** §13–§22 | — |
| Results — H3 | **E19 master** §6–§13 | Table J and the long comparison file |
| Discussion | **E19 master** §17.4 (findings stable across both representations) and §17.5 (representation-sensitive findings) | each arm's H1 / H2 / H2B interpretation sections |
| Limitations | **E19 master** §15 (L1–L8) plus each arm's limitations section | this map §4 and §1.8 |
| Provenance / reproducibility | **RAW** §27 · **E19** §20 | `E19_DELIVERABLE_CROSSWALK.md` |

---

## 8. Standing prohibitions carried from the plan into the manuscript

1. **No category-C choice may be attributed to the NBA authors.** The full A/B/C register is PLAN §24 and RAW Appendix B.3.
2. **No causal claim.** The design is observational, and SHAP measures association — the essay says so itself, and we inherit the warning.
3. **No incremental-value claim**, in either arm, for any feature family. No ablation was run.
4. **No representation-level statistical significance.** None was registered, none was computed, none may be added.
5. **No claim that market value predicts football-development ability independently of the target construction.**
6. **No claim of overall NORMALIZED superiority over RAW.** The verdict is `mixed / partial evidence`.
7. **No claim that one algorithm is significantly best.** One of 64 tests across both arms survives correction.
8. **No confidence interval on any sealed-TEST metric.**
9. **No claim about a different or later outcome window**, or about deployment outside the RS1–RS5 observation range — the forecast origin moves with the horizon.
10. **No numeric NBA threshold may be asserted.** Where this document describes the NBA side of a population rule, it describes the structure that design implies, not a quoted eligibility criterion.

---

**This document is a map, not evidence.** Every number in it is reproduced from `RAW_EXPERIMENT_ARTICLE_MASTER.md`, `SAGI_NORMALIZED_EXPERIMENT_ARTICLE_MASTER.md` or `E19_ARTICLE_MASTER.md` in this same directory, which remain the citable sources. If a provenance or integrity question arises, the authoritative project locations and their freeze/seal manifests prevail.
