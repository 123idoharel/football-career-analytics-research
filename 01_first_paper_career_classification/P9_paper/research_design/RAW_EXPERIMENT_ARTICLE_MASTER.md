# RAW Experiment — Article Master

**Single self-contained source for writing the RAW experiment Methods, Results and evidence-based Discussion.**

| | |
|---|---|
| Representation | **RAW** (unadjusted) |
| Scope | the complete RAW experimental path, from the 16 canonical POOL datasets through to the E18 freeze |
| Status | **E00–E18 complete, audited and frozen.** E19 / H3 **subsequently completed jointly** — executed, validated and sealed outside this arm; see the joint stage row below |
| Current frozen root | `root_sha256 = 01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` (freeze **version 2**; see §27.6) |
| Superseded root | `59d366a55effe077fc9441e9a3496d74609354ea195ca740006a2aa2919bcbf7` (version 1, retained in `supersedes_root`) |
| Taxonomy version | **2** (six families; BASIC/TRADITIONAL 22, ADVANCED 17) |
| Artefacts in the freeze | 249 (plus `FROZEN.txt` and `ARTEFACT_MANIFEST.csv`, both excluded from the root hash) |
| Cross-representation nomenclature | Appendix E — the 33 RAW ↔ NORMALIZED metric mappings |
| E19 / H3 (joint stage) | **EXECUTED, VALIDATED AND SEALED** — verdict `mixed / partial evidence`. Authoritative set `research/academic_research/E19_RAW_VS_NORMALIZED/`, seal root `1a88227d…2d19d41`; master `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md` |
| Researcher | Ido Harel |
| Document compiled | 2026-10-20 |

---

## 0. How to use this document

This document is written so that the RAW Methods, Results and Discussion sections can be drafted from it **alone**. Every headline number appears here as a number, not as a pointer. Source paths are given underneath tables purely so any value can be re-verified; they are never a substitute for the result.

**Four reading rules that apply throughout.**

1. **CV evidence and sealed-TEST evidence are never mixed.** Cross-validation figures (§10, §12.1, Appendix A.3) estimate the whole pipeline *including* per-fold feature selection; sealed-TEST figures (§11, §12.2) are the single evaluation of the 64 final models on 421 held-out players. Every table states which it is.
2. **Three metric routes are kept apart.** Route 13.1 is a single-model result (per position × horizon × algorithm). Route 13.2.1 is pooled hard labels across positions. Routes 13.2.2 / 13.2.3 are position-stratified ROC AUC and average precision. Probabilities are **never** pooled across position models. Every cross-position number in this document carries its route.
3. **SHAP quantities are rank percentiles, not raw ranks.** `percentile = 1 − (rank − 1)/(n_cell − 1)`, so 1.0 is the most important feature of its cell. Raw ranks are never averaged across positions, because the four positions have different candidate pools.
4. **Non-selection is never treated as low importance.** A feature not selected in a cell receives no value in that cell — never a zero.

**Resolution of conflicts between older project documents.** Where two project documents disagree, this document carries the value recomputed from the frozen machine-readable artefact under the **current** methodology (taxonomy version 2, amended H2). Every such conflict is listed explicitly in **Appendix C**, with the stale text, its location and the correct current value, so nothing is silently overwritten and the older documents remain auditable.

---

## 1. Study objective and the role of the RAW experiment

### 1.1 The research question

Can a player's **long-term career trajectory** be predicted from **early-career information only**, and which kinds of early-career information carry the explanatory weight?

The outcome is a three-level ordered career-trajectory class — **Regular**, **Elite**, **Superstar** — assigned from a *later*, disjoint window of the same career. The predictors are drawn exclusively from an *earlier* window. The study is therefore a forward-looking, observational, multiclass classification problem, not a description of current ability.

### 1.2 The published parallel

The design is a football analogue of a published study of NBA career trajectories, which predicted three career-outcome classes (Rotation Player / High-Impact Starter / Elite Player) from early-career data using Logistic Regression, Random Forest, XGBoost and a Multilayer Perceptron, with ANOVA screening, correlation pruning, SMOTE-versus-weighting, SHAP interpretation, extreme-misclassification export and Friedman/Nemenyi algorithm comparison.

Three provenance labels are used throughout and must survive into the manuscript:

```
A   directly specified by the published NBA paper
B   resolved from that study's public implementation where the paper is silent
C   a necessary football or project adaptation made by us
```

**The manuscript must never attribute a category-C choice to the NBA authors.** The full A/B/C register is Appendix B.3.

The governing decision order was fixed before execution: (1) the published paper, even where the public code differs; (2) the public implementation where the paper is silent, with the code location recorded; (3) where paper and code conflict, document the discrepancy and **follow the paper**; (4) where neither specifies, make the smallest pre-registered adaptation and label it **C**.

### 1.3 The five documented paper-versus-code discrepancies

All five are resolved in the paper's favour and must be disclosed in the manuscript limitations.

| # | The paper says | The public code does | What we did |
|---|---|---|---|
| 1 | ANOVA F-test, `F > 0.4` | `abs(Pearson r(feature, ordinal class code)) > 0.4`; `f_classif` is imported in four notebooks but never called | the paper's ANOVA F-test |
| 2 | imbalance handling is a tuned hyperparameter | SMOTE applied once to all of `X_train` outside any CV; an imbalance axis for LogReg and RF only; none for XGBoost; no grid at all for the MLP | the paper — imbalance as a tuned axis, inside the fold, for all four algorithms |
| 3 | stratified 10-fold CV with an inner validation split for tuning | one global `GridSearchCV(cv=10)` on the whole 80%, no outer loop, consuming a hardcoded feature list | the paper's nested structure |
| 4 | per-class ROC AUC and PR performance | separate binary one-vs-rest models with their own re-splits per class | per-class values from the single multiclass model's probabilities |
| 5 | Friedman/Nemenyi compares **algorithms**, yet the conclusion cites significance while calling H3 partially supported, with no representation-level test specified | no statistical-test code is exposed | reproduce Friedman/Nemenyi for the algorithm question only; evaluate H3 descriptively; add **no** inferential H3 test |

### 1.4 What the RAW experiment is for

The study runs two **representations** of the same 65 candidate features over the same players, folds and splits:

- **RAW** — the unadjusted representation. The subject of this document.
- **NORMALIZED** — a league- and era-adjusted representation, executed independently by the second researcher.

RAW is therefore both (a) a complete, self-contained predictive and explanatory study in its own right, carrying H1, H2 and the H2B extension; and (b) one of the two arms that H3 will later compare.

### 1.5 The three hypotheses, and which are answered here

| | Hypothesis | Status in RAW |
|---|---|---|
| **H1** | More early-career information improves prediction of long-term career trajectory | **answered** — §16 |
| **H2** | Advanced professional indicators, and information describing the player's development across the observed window, provide substantial explanatory value relative to traditional/basic professional statistics | **answered** — §18 |
| **H2B** | *(declared extension, not part of the NBA parallel)* Market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory | **answered** — §19 |
| **H3** | The adjusted representation improves prediction relative to the unadjusted one | **answered jointly at E19** — `mixed / partial evidence`. H3 is a paired comparison and is not an output of this arm: both representations reached E18 independently, after which E19 was executed once over the two frozen result sets. See `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md` |

### 1.6 Three things the RAW experiment deliberately does not do

- **No ablation.** H2 and H2B are evaluated from SHAP prominence only. No model is refitted with a family removed, so **no "adds X% performance" claim may be made anywhere** in the manuscript.
- **No calibration.** The NBA study has no calibration step and neither does this one. This is precisely why probabilities are never pooled across position models.
- **No inferential test on H1, H2, H2B or H3.** Those verdicts are qualitative readings of published descriptive evidence under rules frozen before any result existed. The only inferential procedure in the whole study is the Friedman/Holm/Nemenyi **algorithm** comparison of §22.

---

## 2. Population and prediction target

This section states the final definitions in full. Nothing here requires another document.

### 2.1 The three distinct windows — the single most important structural point

A reader must not confuse these. They are disjoint by construction.

```
  PREDICTOR OBSERVATION WINDOW          PREDICTION HORIZON              OUTCOME WINDOW
  the seasons features are built from   which of the four input         the seasons the
                                        windows a given model uses      class label is read from

  Research Seasons 1 .. H               H in {1, 2, 3, 5}               NOMINAL  : RS 6 .. 10
  (H = 1, 1-2, 1-3, 1-5)                forecast origin = end of RS H   REALIZED : RS 6 .. last
                                        so it MOVES LATER with H                  observable, capped
                                                                                  at 10 (t = 1 .. 5)
  ---------------------------------------------------------->|<----------------------------------
                                   no overlap, no fallback, no imputation across the boundary
```

- **Predictor observation window.** Everything the model sees. For horizon `RS1_3`, that is Research Seasons 1, 2 and 3 and nothing else.
- **Prediction horizon.** The *label* of the input window: `RS1`, `RS1_2`, `RS1_3`, `RS1_5`. A longer horizon means **more of the player's early-career history is available**, and its **forecast origin — the observation endpoint — therefore moves later**, from the end of RS1 to the end of RS5, coming closer to the opening of the outcome window at RS6. What stays fixed across the four horizons is the **target definition and the nominal outcome window**, not the forecast origin. This is exactly what H1 tests.
- **Outcome window — nominal.** Research Seasons **6–10**. The nominal window, and the class definition evaluated inside it, are **common to every player and every horizon**.
- **Outcome window — realized.** Research Season 6 through the player's **last observable qualifying Research Season, capped at RS10**. Because the corpus ends in 2025/26, realized follow-up ranges from **one to five** outcome seasons — the `t = 1 … 5` distribution of §2.5. **The nominal definition is identical for every player; the realized follow-up length is not.** All class evidence is read strictly inside the realized window, and short windows are retained rather than discarded (§2.4, §6.4).

**The claim this structure licenses.** Every predictor is observed at or before Research Season H; every piece of class evidence is observed at or after Research Season 6; and `H <= 5`. There is therefore no temporal overlap between predictor and outcome for any player at any horizon.

### 2.2 The Research-Season clock

The career clock is **not** calendar time and **not** the player's whole senior career.

```
Research Season 1        = the player's FIRST qualifying season inside the Competition Universe
Research Season 2, 3 ... = that player's subsequent qualifying seasons inside that universe
```

A *qualifying* season is **>= 450 league minutes in a senior first-team competition** inside the universe. Seasons outside the eight competitions are ignored entirely — for season numbering, for the eligibility test, for feature construction and for outcome numbering.

Worked example: a player with one season in Argentina, then the Championship, then three Premier League seasons has **RS1 = the Championship season**; the Argentine season does not exist for this study.

**This is conceptually the NBA analogue of defining a career from entry into the NBA environment** rather than from every professional competition played beforehand. Category **C**.

Two consequences that must be stated in the manuscript:

- **Research Seasons are consecutive in the index, not necessarily in calendar time.** A season below 450 minutes, or outside the universe, simply produces no Research Season; the next qualifying year becomes the next index. **Calendar gaps are real and are never filled, interpolated or imputed.** No development feature uses a calendar slope — all use Form A on the Research-Season index (§5.4).
- **Because the index is dense by construction, no input vector contains a gap.**

**Left truncation.** The corpus begins at 2015/16, so a player active before then has RS1 observed at the window boundary rather than at their true career start. Documented, not corrected — which is why the age feature is named `age_at_first_observed_rs`.

### 2.3 The competition universe

Eight competitions define research time and all input features:

| Tier | Competitions |
|---|---|
| **Tier 1 — Top Five** | Premier League (England), La Liga (Spain), Serie A (Italy), Bundesliga (Germany), Ligue 1 (France) |
| **Tier 2 — development / pathway** | Eredivisie (Netherlands), Primeira Liga (Portugal), Championship (England) |

**The input universe is deliberately broader than the outcome universe.** Inputs come from all eight; **domestic** outcome evidence is **Top Five only**.

```
Broader developmental environment   ->   Narrower high-level outcome
```

So an Eredivisie Team of the Season is not a Top-Five TOTS; a Primeira Liga Player of the Season is not a Top-Five POTS; a Championship scoring rank is not Top-Five scoring evidence; Championship clean sheets are not Top-Five clean-sheet evidence; and Dutch, Portuguese or Championship goals-plus-assists do not satisfy a criterion requiring Top-Five production.

Global and European evidence stays valid regardless of domestic league: Ballon d'Or, Yashin Trophy, FIFPRO World 11, Champions League, European Golden Shoe, and worldwide market-value ranking.

**Why.** Equating an Eredivisie TOTS with a Premier League TOTS would weaken what the outcome class means, and would introduce circularity — the same competition supplying both the predictor and the evidence that the prediction was right. Keeping them separate enforces `Predictor != OutcomeEvidence`.

### 2.4 Eligibility

| Component | Decision |
|---|---|
| Qualifying season | **>= 450 league minutes** in a senior first-team competition |
| Senior-team rule | reserve, B, academy and youth football excluded, by regex on **both** club and league name with a verified whitelist |
| Competition universe | the 8 competitions above |
| Eligibility | **>= 6 qualifying Research Seasons** inside the universe |
| Input horizons | RS1, RS1–2, RS1–3, RS1–5 |
| Outcome window — **nominal** | Research Seasons **6–10**, common to every player and every horizon |
| Outcome window — **realized** | RS6 → the player's **last observable qualifying Research Season, capped at RS10**; realized follow-up **t = 1 … 5** seasons (§2.5) |
| Outcome domestic universe | **Top Five only** |
| Class priority | **Superstar → Elite → Regular**, strict |

The senior-team exclusion removed 77,836 player-seasons across 1,197 (league, club) pairs, overwhelmingly genuine youth competitions. One false positive was found and must stay resolved: the pattern matching reserve sides also matched **Willem II**, a genuine senior Eredivisie club, silently removing 8 eligible players. It was detected programmatically (a true reserve team's parent club name also appears in the corpus, so a match whose stripped name is absent is a false-positive candidate) and was the only such case reaching the eight competitions.

**Five target seasons are not required.** Short outcome windows are retained and the resulting right-censoring is reported as a limitation (§23) rather than removed by discarding young players.

**Study period and corpus.** 2015/16 – 2025/26; 2,044 league-season files, 533,198 qualifying senior season-rows, 150,238 players, 217 senior leagues, of which the 8-competition universe and the Q1 eligibility rule select the study population.

### 2.5 The eligible population

| | N | % |
|---|---:|---:|
| **Eligible** | **2,101** | 100 |
| Superstar | **74** | **3.52** |
| Elite | **374** | **17.80** |
| Regular | **1,653** | **78.68** |
| High-level (Superstar + Elite) | 448 | 21.32 |

Class ratio **1 : 5.1 : 22.3** (Superstar : Elite : Regular). The population artefact is `data/verify_q1_player_level.csv`, 2,101 rows, one per eligible player with full concept provenance, independently verified by `scripts/VERIFY_Q1.py` (all checks pass, 0 discrepancies, 18/18 regression cases).

**By position** (career-wide position, as used by the population definition):

| Position | Eligible | Superstar | % | Elite | % | Regular | % |
|---|---:|---:|---:|---:|---:|---:|---:|
| GK | 135 | 10 | 7.41 | 37 | 27.41 | 88 | 65.19 |
| DEF | 823 | 21 | 2.55 | 114 | 13.85 | 688 | 83.60 |
| MID | 664 | 24 | 3.61 | 125 | 18.83 | 515 | 77.56 |
| FWD | 479 | 19 | 3.97 | 98 | 20.46 | 362 | 75.57 |

> **Important distinction, needed for §3.4.** The position counts above are the *career-wide* position. The modelling cohorts are assigned **per horizon** from horizon-restricted minutes, so the per-horizon cohort sizes differ (e.g. DEF is 795 at RS1 and 812 at RS1–5). Both facts are correct; they answer different questions. The modelling counts are in §3.4.

**By outcome-window length `t`** — the single steepest confounder in the design:

| t (outcome seasons) | Players | Superstar | % | Elite | % | Regular | % |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 585 | 2 | 0.34 | 31 | 5.30 | 552 | 94.36 |
| 2 | 485 | 3 | 0.62 | 55 | 11.34 | 427 | 88.04 |
| 3 | 360 | 14 | 3.89 | 63 | 17.50 | 283 | 78.61 |
| 4 | 293 | 10 | 3.41 | 80 | 27.30 | 203 | 69.28 |
| 5 | 378 | 45 | **11.90** | 145 | **38.36** | 188 | 49.74 |

Superstar rate spans 11.56 percentage points (t5:t1 ratio **35.0**); Elite spans 33.06 points (ratio **7.24**). The progression is monotonically non-decreasing in `t` (verified). **Any model trained on this population must treat outcome-window length as an explicit confounder** — see §23.

*Source: `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` §1–§9; `data/verify_q1_player_level.csv`.*

### 2.6 The Superstar class

A player is **Superstar** if, **inside the outcome window**, he satisfies **>= 1 Primary** criterion **OR >= 2 counted Secondary** criteria.

**Primary — any one is sufficient**

| Criterion | Definition |
|---|---|
| `BDOR_OR_YASHIN_WIN` | Ballon d'Or winner; goalkeeper: Yashin Trophy winner |
| `FIFPRO_XI` | FIFPRO World 11 selection |
| `T5_TOTS_2X` | Top-Five league Team of the Season in >= 2 outcome seasons |
| `UCL_TOTS_2X` | Champions League Team of the Season in >= 2 outcome seasons |
| `POTS_T5_OR_UCL` | Top-Five league Player of the Season, or UCL Player of the Season |
| `UCL_SCORE_LEADER_2X` | MID/FWD: UCL top scorer in >= 2 outcome seasons |
| `GOLDEN_SHOE` | MID/FWD: European Golden Shoe winner |

**Secondary — any two counted are sufficient**

| Criterion | Definition |
|---|---|
| `TOTS_ANY` | >= 1 Top-Five or UCL Team of the Season |
| `MAJOR_AWARD_RANK` | Ballon d'Or Top 5; GK: Yashin Trophy Top 3 |
| `MV_STANDING` | **market value Top 10 worldwide, or Top 3 worldwide within position** |
| `GA_HIGH_PRODUCTION` | MID/FWD: G+A >= 30 in one Top-Five outcome season, or G+A >= 25 in >= 2 |
| `T5_SCORE_LEADER_2X` | MID/FWD: Top-Five scoring leader in >= 2 outcome seasons |
| `T5_ASSIST_LEADER_2X` | MID/FWD: Top-Five assist leader in >= 2 outcome seasons |
| `CS_TOP2_TWICE` | GK/DEF: club top 2 in its Top-Five league for clean sheets, player >= 80% of available league minutes, in >= 2 outcome seasons |

**Nested-evidence suppression — exactly three rules**, so that containment is never double-counted: two TOTS selections suppress `TOTS_ANY`; a Ballon d'Or **win** suppresses Ballon d'Or Top 5; a Yashin **win** suppresses Yashin Top 3. *Not* suppressed: TOTS plus a Ballon d'Or ranking, and TOTS plus a Yashin ranking — different electorates, different candidate pools, independent evidence.

### 2.7 The Elite class

A player who is eligible and **not** Superstar is **Elite** if he satisfies at least one of three concepts:

```
Elite = NOT Superstar AND ( DIRECT_ACHIEVEMENT
                         OR ESTABLISHED_HIGH_LEVEL_PLAYER
                         OR REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT )
```

*A non-Superstar is Elite if he either demonstrates direct high-level achievement or recognition, or shows sustained high impact through a combination of playing importance and independent evidence of quality.*

**(a) `DIRECT_ACHIEVEMENT` — any one of seven, each with no participation condition**

| # | Criterion | Definition |
|---|---|---|
| 1 | `TOTS_ANY` | >= 1 Top-Five or UCL Team of the Season |
| 2 | `BDOR_YASHIN_LIST` | Ballon d'Or list; GK: Yashin Trophy list |
| 3 | `GA_ELITE` | MID/FWD: G+A >= 15 in >= 2 Top-Five outcome seasons, **or** mean Top-Five outcome-season G+A >= 15 |
| 4 | `SCORE_TOP5_ANY` | MID/FWD: top-5 scorer in a Top-Five league, or top-5 UCL scorer |
| 5 | `ASSIST_TOP_ANY` | MID/FWD: top-5 assists in a Top-Five league, or top-2 UCL assists |
| 6 | **`MV_ELITE`** | best outcome-season positional world market-value rank **<= 28**, **or** mean outcome-season positional market-value percentile **<= 0.60%** |
| 7 | `CS_ELITE` | GK/DEF: club top 2 in Top-Five clean sheets, player >= 80% of minutes, >= 2 outcome seasons |

On `MV_ELITE`: the peak branch is an absolute rank and the sustained branch a percentile of that season's positional population. A fixed rank is right for the peak branch — rank 28 is the top 0.84% of goalkeepers but the top 0.17% of defenders, so a percentile would make goalkeepers far harder — and a percentile is right for the sustained branch, which is relative by intent.

**(b) `ESTABLISHED_HIGH_LEVEL_PLAYER` — either branch suffices**

Team success is measured from **validated real final domestic league standings** (1,072 Top-Five club-seasons reconstructed from match results and checked against published tables, 100% club-name reconciliation). It is **not** measured from squad market value. A *successful club* means an actual final league finish in the top 30% of its league (`position <= 6 of 20`, `<= 5 of 18`).

```
Branch A - strong market standing
    >= 2 Top-Five outcome seasons
    AND mean Top-Five outcome minutes share >= 40%
    AND best positional world market-value rank <= 70

Branch B - established at a successful club
    >= 2 Top-Five outcome seasons in which
          the club finished in the actual top 30% of its league
      AND the player played >= 50% of available league minutes
    AND either  best positional world market-value rank <= 100
           or   >= 70% of available league minutes in at least two of those seasons
```

**(c) `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT` — all of:**

```
>= 2 Top-Five outcome seasons
AND the position-level performance concept satisfied in >= 2 Top-Five outcome seasons
AND mean Top-Five outcome minutes share >= 60%
AND at least one support condition:
      a Top-Five outcome season with G+A >= 12
  OR  >= 2 Top-Five outcome seasons at a top-30% club with >= 50% of available minutes
  OR  mean Top-Five outcome minutes share >= 80%
```

The repeat requirement applies to the **concept**, not to the same underlying metric form twice.

**The four position-level performance concepts** — nine underlying metric forms, each a conjunction of named original data columns, percentile-normalised **within league x season x position** at the **75th percentile**. No composite score, no weighting:

| Concept | Form | Columns |
|---|---|---|
| **GK — GOALKEEPING** | GK-1 | `Prevented goals per 90` **AND** `clean_sheet_rate` |
| **DEF — DEFENDER IMPACT** | DEF-A | team clean sheets per match **AND** (`Defensive duels won, %` OR `PAdj Interceptions` OR `Aerial duels won, %` OR `Shots blocked per 90`) |
| | DEF-B | `Assists per 90` **AND** (`Key passes per 90` OR `xA per 90`) |
| | DEF-D | `Aerial duels won, %` **AND** `Aerial duels per 90` |
| **MID — MIDFIELD PLAY** | MID-A | `Assists per 90` **AND** (`Key passes per 90` OR `xA per 90`) |
| | MID-B | `Progressive passes per 90` **AND** `Accurate passes, %` |
| | MID-C | `Defensive duels won, %` **AND** `PAdj Interceptions` |
| **FWD — ATTACKING OUTPUT** | FWD-A | `Goals per 90` **AND** (`Shots per 90` OR `xG per 90`) |
| | FWD-B | `Assists per 90` **AND** (`Key passes per 90` OR `xA per 90`) |

The goalkeeper concept is a **conjunction** of shot-stopping and clean-sheet evidence, so clean sheets alone can never qualify a goalkeeper. A high-participation defender never needs goals or assists: DEF-A and DEF-D are purely defensive. Player-level clean-sheet data exists **only** for goalkeepers (1,925 non-zero GK seasons, zero for DEF/MID/FWD), which is exactly why defender clean-sheet evidence must be the club's.

**Multi-league outcome seasons.** A player may appear in two Top-Five leagues in one outcome season after a mid-season transfer. Percentiles are then taken from the league in which he played the most minutes that season, with the league name as a stable tie-break. This affects **41 of 2,101** players and **no class label**; the rule is fixed so the artefact is bit-for-bit reproducible.

**Route composition of the 374 Elites.** 237 satisfy >= 1 `DIRECT_ACHIEVEMENT` criterion, 253 satisfy `ESTABLISHED_HIGH_LEVEL_PLAYER`, 148 satisfy `REPEATED_POSITIONAL_PERFORMANCE_WITH_SUPPORT`. The three overlap and their union is exactly the 374-player set (verified). **153 Elites qualify on exactly one route.**

### 2.8 The Regular class

```
Regular = Eligible AND NOT Superstar AND NOT Elite
```

Regular is the residual class, not a positively defined one. It therefore contains both genuinely ordinary careers and careers whose strongest period fell outside the observed outcome window (§23.2).

### 2.9 The relationship between market value and the class definition — state this prominently

Market value is **part of the target construction**, in both upper classes:

- **Superstar**, Secondary criterion `MV_STANDING`: market value Top 10 worldwide, or Top 3 worldwide within position.
- **Elite**, `DIRECT_ACHIEVEMENT` criterion 6 `MV_ELITE`: best outcome-season positional world market-value rank <= 28, or mean positional percentile <= 0.60%.
- **Elite**, both branches of `ESTABLISHED_HIGH_LEVEL_PLAYER`: positional world market-value rank <= 70 (branch A) and <= 100 (branch B).

Among the 12 Elites with no qualifying Top-Five season, `MV_ELITE` accounts for 9, and eight of the twelve are goalkeepers or defenders — market standing being their main available route.

**Consequence, which governs §19.** Market-valuation *predictors* and the *outcome* draw on the same underlying construct. This is **partial construct overlap**, not temporal leakage: predictors read market value only inside the input window (RS <= H) and all class evidence is read inside RS6–10. It means H2B must not be read as independent evidence that market value predicts pure football-development ability. Full treatment in §19.6.

### 2.10 Why this is a career-trajectory target and not a measure of current ability

Four properties make it a trajectory target:

1. **Temporal disjointness.** Predictors end at RS <= 5; all outcome evidence starts at RS 6. The model is asked what a player *became*, not what he was.
2. **The outcome is sustained achievement, not a single season.** Most criteria require repetition (two TOTS selections, two scoring-leader seasons, two outcome seasons at a successful club, a mean minutes share across seasons). One good season rarely qualifies.
3. **The outcome is multi-domain.** Awards and recognition, continental competition, production, team-level success, participation, and market standing — not a single performance metric extrapolated forward.
4. **The outcome universe is narrower than the input universe.** Reaching Elite or Superstar requires arriving at and performing in the Top Five, which is a developmental transition rather than a level.

What the target is **not**: it is not a measure of the player's peak (§23.2), it is not an ordinal model (the ordering `Regular < Elite < Superstar` is noted as a limitation, not encoded), and it is not causal.

### 2.11 Important exclusions and coverage

- **Not 100% coverage of real-world benchmarks:** 95.1% of benchmark Superstars and 84.4% of benchmark Elites fall inside the eligible population. Four benchmark Superstars and 46 benchmark Elites are outside it, documented individually. The majority of missed reference Elites are one or two seasons short of the >= 6 Research-Season eligibility rule rather than genuinely absent.
- **Right-censoring.** The corpus ends in 2025/26, so players still inside their outcome window are systematically under-classified.
- **Award data is secondary-sourced** (Wikipedia plus corroborating outlets for Yashin and FIFPRO provenance); no machine-readable official ranking source was located. Two Yashin rows remain unresolved to an id (both 10th place; no Top-3 or label effect).
- **No outside-window evidence is used to assign any label.** Every criterion is evaluated strictly inside the outcome window.


---

## 3. Experimental design

### 3.1 The complete experimental matrix

```
representation   RAW                                               1
positions        GK, DEF, MID, FWD                                 4
horizons         RS1, RS1_2, RS1_3, RS1_5                          4
                 ----------------------------------------------------
datasets         4 positions x 4 horizons                       =  16
algorithms       Logistic Regression, Random Forest,
                 XGBoost, Multilayer Perceptron                     4
                 ----------------------------------------------------
cells            16 datasets x 4 algorithms                     =  64
SHAP cells       16 datasets x RF/XGB/MLP (LogReg excluded)     =  48
```

**Why exactly 16 datasets.** The 4 positions are modelled **separately**, each with its own feature space, its own model and its own class prevalence — a category-**C** football adaptation, since the NBA study had one common feature space. The 4 horizons are the H1 information levels. The product is 16, and the number is forced by the design rather than chosen.

**Why the position split is not cosmetic.** A goalkeeper and a forward do not share a candidate pool: `Save rate, %` is undefined for a forward and `Shots per 90` is meaningless for a goalkeeper. Fitting one model would require either a mostly-missing matrix or a lowest-common-denominator feature set. The split is also what makes the two-route metric rule of §12 necessary: four independently fitted models with no calibration step produce four probability scales that must never be ranked against each other.

### 3.2 What each horizon means in football terms

| Horizon | Input window | In football terms | Trend features available? |
|---|---|---|---|
| **RS1** | Research Season 1 only | the player's first season at the level — a single-season snapshot, the analogue of the NBA rookie season (**A**) | **No.** A change feature needs >= 2 observations |
| **RS1_2** | Research Seasons 1–2 | first two seasons; the earliest point at which development is observable at all | Yes, first availability |
| **RS1_3** | Research Seasons 1–3 | the first three seasons — the NBA study's second dataset (**A**) | Yes |
| **RS1_5** | Research Seasons 1–5 | the first five seasons; the complete early-career picture immediately before the outcome window opens (**A**) | Yes, longest baseline |

`RS1_2` is a **full and equal horizon, not an appendix** — a category-**C** addition to the NBA study's three, included because the one-to-two-season step is where the earliest developmental information appears.

**The horizon is an availability axis: more early-career history, observed up to a later point.** The four horizons use progressively longer early-career observation windows **ending at RS1, RS2, RS3 and RS5** respectively. The **target definition and the nominal outcome window (RS6–10) remain the same** across all four, and the same 2,101 players are classified. What changes, besides the quantity of information, is the **forecast origin**: a model built on RS1 uses only what is available after Research Season 1, whereas a model built on RS1–5 uses what is available after Research Season 5, so the observation endpoint **moves later and closer to the opening of the outcome window at RS6**.

> **RS1 and RS1–5 are therefore NOT forecasts made at the same career time.** H1 evaluates whether prediction improves when progressively more of a player's early-career history is available.

### 3.3 Position-cohort assignment, and why it changes with the horizon

Position is computed **per horizon, at row level**: each club-league-season row contributes its own coarsened primary position and its own minutes, and the position with the largest total **inside that horizon** wins. `AMF` / `RAMF` / `LAMF` map to **MID**. Career-wide position, the consolidated attribute row, and any post-horizon observation are **never** used.

| Horizon | Exact ties | Dominant share < 0.50 | Median dominant share | differs from the career-wide position |
|---|---:|---:|---:|---:|
| RS1 | 0 | 0 | 1.00 | 254 (12.1%) |
| RS1–2 | 0 | 0 | 1.00 | 210 (10.0%) |
| RS1–3 | 0 | 12 | 1.00 | 166 (7.9%) |
| RS1–5 | 0 | 15 | 1.00 | 90 (4.3%) |

The tie-break branch never fired. The mismatch rate falls from 12.1% to 4.3% as the window lengthens, exactly as the design predicted; the mismatch flag is **audit-only** and is never a predictor.

**This is a property of the design, not a defect** — and it carries the one standing caveat on H1 (§16.4): the held-out *player* population is identical at all four horizons, but a player who changes cohort may be evaluated by a different position model at a later horizon. **557 players** differ from their RS1 cohort across the 16 datasets.

### 3.4 Dataset and sample counts — all 16

Rows are the full dataset (TRAIN + TEST). `n_candidates` is the number of candidate model features at that position and horizon; `n_selected` is the size of the reported final feature set.

| dataset_id | Position | Horizon | n | Regular | Elite | Superstar | % Reg | % Eli | % Sup | candidates | selected |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GK_RS1 | GK | RS1 | 135 | 88 | 37 | 10 | 65.19 | 27.41 | 7.41 | 21 | 17 |
| GK_RS1_2 | GK | RS1_2 | 135 | 88 | 37 | 10 | 65.19 | 27.41 | 7.41 | 29 | 22 |
| GK_RS1_3 | GK | RS1_3 | 135 | 88 | 37 | 10 | 65.19 | 27.41 | 7.41 | 30 | 23 |
| GK_RS1_5 | GK | RS1_5 | 135 | 88 | 37 | 10 | 65.19 | 27.41 | 7.41 | 30 | 25 |
| DEF_RS1 | DEF | RS1 | 795 | 656 | 116 | 23 | 82.52 | 14.59 | 2.89 | 30 | 26 |
| DEF_RS1_2 | DEF | RS1_2 | 804 | 672 | 111 | 21 | 83.58 | 13.81 | 2.61 | 39 | 30 |
| DEF_RS1_3 | DEF | RS1_3 | 801 | 670 | 109 | 22 | 83.65 | 13.61 | 2.75 | 40 | 36 |
| DEF_RS1_5 | DEF | RS1_5 | 812 | 680 | 110 | 22 | 83.74 | 13.55 | 2.71 | 40 | 39 |
| MID_RS1 | MID | RS1 | 681 | 540 | 116 | 25 | 79.30 | 17.03 | 3.67 | 32 | 23 |
| MID_RS1_2 | MID | RS1_2 | 664 | 526 | 113 | 25 | 79.22 | 17.02 | 3.77 | 40 | 35 |
| MID_RS1_3 | MID | RS1_3 | 658 | 519 | 115 | 24 | 78.88 | 17.48 | 3.65 | 41 | 38 |
| MID_RS1_5 | MID | RS1_5 | 655 | 515 | 117 | 23 | 78.63 | 17.86 | 3.51 | 41 | 38 |
| FWD_RS1 | FWD | RS1 | 490 | 369 | 105 | 16 | 75.31 | 21.43 | 3.27 | 30 | 29 |
| FWD_RS1_2 | FWD | RS1_2 | 498 | 367 | 113 | 18 | 73.69 | 22.69 | 3.61 | 38 | 33 |
| FWD_RS1_3 | FWD | RS1_3 | 507 | 376 | 113 | 18 | 74.16 | 22.29 | 3.55 | 39 | 35 |
| FWD_RS1_5 | FWD | RS1_5 | 499 | 370 | 110 | 19 | 74.15 | 22.04 | 3.81 | 39 | 35 |

Every horizon totals exactly **2,101** players: RS1 135+795+681+490; RS1–2 135+804+664+498; RS1–3 135+801+658+507; RS1–5 135+812+655+499.

*Source: `e18_freeze/results/tables/TABLE_A.csv`.*

Three facts to carry into the manuscript:

- **The GK datasets are the binding constraint.** 135 rows with 10 Superstars at every horizon — the smallest class cell in the study. It is why `K` had to be reduced for GK (§10.1) and why GK results carry the widest variance.
- **Candidate counts grow with the horizon** because the `trend_*` features do not exist at RS1 (GK 21 → 30, DEF 30 → 40, MID 32 → 41, FWD 30 → 39).
- **Class proportions are near-constant within a position across horizons**, because the label is a property of the player and the only movement is cohort reassignment.

---

## 4. Input representation and features

### 4.1 What RAW means

**RAW is the unadjusted representation**: every feature is the player's own observed value, consolidated to the player x Research-Season grain and aggregated over the horizon, with **no league adjustment, no era adjustment and no percentile transform**. The only transformation applied to any value for distributional reasons is `log1p` on the two monetary features (§5.6).

The forthcoming **NORMALIZED** representation re-expresses the same 65 candidates relative to league and season context. Both representations share, by construction, the same players, the same TRAIN/TEST split, the same outer folds and the same inner splits, which is what will make H3 a genuinely paired comparison.

**The three cross-representation invariants — exactly three columns** that must be byte-identical across RAW and NORMALIZED: `wyscout_id`, `pos_horizon`, `final_class`. Nothing else is asserted identical, and performance differences are results rather than defects.

Relevance to RAW on its own: a substantial part of the early feature matrix comes from outside the Top Five (**66.8% of RS1–3 input rows are Top-Five**, so roughly a third are not), which is the empirical reason the NORMALIZED arm exists. In RAW, a Championship goal counts the same as a Premier League goal. **This is a stated limitation of the RAW arm** (§23.1) and it is exactly what H3 is designed to test — so it must not be presented as a RAW finding.

### 4.2 The current feature taxonomy — six families over 65 candidates

**Taxonomy version 2**, finalised 2026-10-11 (PLAN §26). Created before any SHAP value existed, so no feature can have been classified after its rank was known. Identical across both representations.

| Family | n | Conceptual role | Professional? | NBA analogue |
|---|---:|---|---|---|
| `TRADITIONAL_OUTPUT` — **BASIC** | **22** | direct output, volume or count-rate statistics | **yes** | PTS, FG, TRB, AST, TOV (**A**) |
| `ADVANCED_PERFORMANCE` — **ADVANCED** | **17** | derived, quality, expected, adjusted, possession-adjusted, success-rate or outcome-over-expectation measures | **yes** | PER, WS, BPM, VORP, FG%, FT% (**A**) |
| `DEVELOPMENT_TREND` | 13 | Form-A change features — the professional and role half of the H2 development component | temporal | no analogue (**C**) |
| `CONTEXT_EXPOSURE` | 6 | participation, tier and availability context | no | GS, MP |
| `MARKET_VALUATION` | 5 | market value and transfer history — the H2B family | no | no analogue (**C**) |
| `PHYSICAL_DEMOGRAPHIC` | 2 | age and height | no | physical characteristics |
| **Total** | **65** | | | |

**There are exactly TWO professional-statistics families: BASIC (22) and ADVANCED (17).** There is **no** `EFFICIENCY_RATE` family in the current taxonomy. Its 11 success-rate members are advanced professional information and sit inside `ADVANCED_PERFORMANCE`.

**Version history, stated once and only for auditability.** Version 1, in force until 2026-10-11, had seven families with `ADVANCED_PERFORMANCE` = 6 and a separate `EFFICIENCY_RATE` = 11. The version-1 partition survives in `family_map.py` as `V1_ADVANCED_CORE_6` and `V1_EFFICIENCY_RATE_11`, needed **only** to read pre-amendment artefacts. **No feature was added, dropped or re-valued**: the 65 candidates and every SHAP value are bit-for-bit unchanged; only the family label of those 11 features moved, and it moved as a declared conceptual class **before** the re-aggregated numbers were read. The change was satisfiable by re-running **E15 and H2B only**, because family membership enters the pipeline nowhere except as an E15 interpretation construct — selection screens on ANOVA F and correlation, never on family, and SHAP is computed per feature. Any older text referring to seven families, or to a 6-member ADVANCED, is superseded; see Appendix C.

### 4.3 BASIC / `TRADITIONAL_OUTPUT` — all 22 members

Direct output, volume or count-rate statistics.

| # | Feature | Eligible positions |
|---:|---|---|
| 1 | `Aerial duels per 90` | DEF, FWD, MID |
| 2 | `Assists per 90` | FWD, MID |
| 3 | `Average long pass length, m` | GK |
| 4 | `Conceded goals per 90` | GK |
| 5 | `Crosses per 90` | DEF, FWD, MID |
| 6 | `Defensive duels per 90` | DEF, FWD, MID |
| 7 | `Dribbles per 90` | FWD, MID |
| 8 | `Exits per 90` | GK |
| 9 | `Fouls suffered per 90` | FWD |
| 10 | `Goals per 90` | DEF |
| 11 | `Long passes per 90` | DEF, GK, MID |
| 12 | `Non-penalty goals per 90` | FWD, MID |
| 13 | `Offensive duels per 90` | FWD |
| 14 | `Passes per 90` | DEF, FWD, GK, MID |
| 15 | `Passes to penalty area per 90` | FWD, MID |
| 16 | `Progressive passes per 90` | DEF, MID |
| 17 | `Progressive runs per 90` | DEF, FWD, MID |
| 18 | `Shots blocked per 90` | DEF |
| 19 | `Shots per 90` | FWD, MID |
| 20 | `Smart passes per 90` | MID |
| 21 | `Touches in box per 90` | DEF, FWD |
| 22 | `Yellow cards per 90` | DEF, MID |

### 4.4 ADVANCED / `ADVANCED_PERFORMANCE` — all 17 members

Derived, quality, expected, adjusted, possession-adjusted, success-rate or outcome-over-expectation measures. The two readability subgroups below are **one family** for every current analysis; they are shown only because readers find the distinction useful.

**Derived / expected / adjusted (6)**

| # | Feature | Eligible positions |
|---:|---|---|
| 1 | `PAdj Interceptions` | DEF, FWD, MID |
| 2 | `PAdj Sliding tackles` | DEF, MID |
| 3 | `Prevented goals per 90` | GK |
| 4 | `xA per 90` | DEF, FWD, MID |
| 5 | `xG against per 90` | GK |
| 6 | `xG per 90` | DEF, FWD, MID |

**Success-rate / quality ratios (11)**

| # | Feature | Eligible positions |
|---:|---|---|
| 7 | `Accurate crosses, %` | DEF |
| 8 | `Accurate long passes, %` | DEF, GK, MID |
| 9 | `Accurate passes, %` | DEF, FWD, MID |
| 10 | `Accurate progressive passes, %` | DEF |
| 11 | `Accurate short / medium passes, %` | *(candidate but never selected in any cell)* |
| 12 | `Aerial duels won, %` | DEF, FWD, GK, MID |
| 13 | `Defensive duels won, %` | DEF, FWD, MID |
| 14 | `Save rate, %` | GK |
| 15 | `Shots on target, %` | FWD |
| 16 | `Successful dribbles, %` | FWD, MID |
| 17 | `clean_sheet_rate` | GK |

### 4.5 The H2 development component — 16 indicators in four sub-domains

**The development concept is a property of the upstream design, not of the family map.** It was fixed in `PRE_MODEL_RESEARCH_DESIGN.md` §18–§21 before any value was read, and it spans **three** families — which is why it is defined as a component rather than read off one family.

| Sub-domain | n | Members | Current family |
|---|---:|---|---|
| **D.1 Professional-performance development** | 12 | `trend_aerial_won_pct`, `trend_avg_long_pass_length`, `trend_clean_sheet_rate`, `trend_defensive_duels_won_pct`, `trend_dribbles`, `trend_exits`, `trend_padj_interceptions`, `trend_progressive_passes`, `trend_save_rate`, `trend_touches_in_box`, `trend_xa`, `trend_xg` | `DEVELOPMENT_TREND` |
| **D.2 Role development** | 1 | `minutes_share_trend_horizon` | `DEVELOPMENT_TREND` |
| **D.3 Market-value development** | 2 | `mv_recent_change_horizon`, `mv_vs_prior_peak_horizon` | `MARKET_VALUATION` |
| **D.4 Competition-tier development** | 1 | `tier_direction_horizon` | `CONTEXT_EXPOSURE` |
| **Total** | **16** | | |

**What the development component deliberately excludes**, even though these are useful predictors: level market value (`mv_log_last_horizon`), transfer history (`prior_paid_transfers_horizon`, `prior_max_paid_transfer_fee_log_horizon`), age, height, current minutes share, current tier-1 exposure, and injury burden. **They are not development across the window**, and treating them as developmental evidence would make H2 unfalsifiable. They remain in the broader landscape (§18.6) and in H2B (§19).

Note the arithmetic: `DEVELOPMENT_TREND` has **13** members but the development component has **16**. The 13 are the 12 D.1 members plus `minutes_share_trend_horizon`; the other 3 live in `MARKET_VALUATION` (2) and `CONTEXT_EXPOSURE` (1).

### 4.6 `CONTEXT_EXPOSURE` — 6 members

| # | Feature | Meaning |
|---:|---|---|
| 1 | `minutes_share_horizon` | share of available league minutes played across the horizon |
| 2 | `weakest_season_minutes_share_horizon` | the minimum of that share over the horizon's seasons — a floor on participation |
| 3 | `minutes_per_appearance_horizon` | minutes per appearance — starter versus substitute role |
| 4 | `tier1_minutes_share_horizon` | share of horizon minutes played in the Top Five |
| 5 | `tier_direction_horizon` | direction of competition-tier movement across the horizon (**development sub-domain D.4**) |
| 6 | `inj_days_out_horizon` | documented days out injured across the horizon |

All six are candidates at **every** position and horizon.

### 4.7 `MARKET_VALUATION` — 5 members

| # | Feature | Meaning | Development? |
|---:|---|---|---|
| 1 | `mv_log_last_horizon` | `log1p` of the last market valuation inside the horizon | no — a level |
| 2 | `mv_recent_change_horizon` | recent change in market value inside the horizon | **yes, D.3** |
| 3 | `mv_vs_prior_peak_horizon` | current value against the prior peak inside the horizon | **yes, D.3** |
| 4 | `prior_paid_transfers_horizon` | count of prior fee-paying permanent transfers | no — history |
| 5 | `prior_max_paid_transfer_fee_log_horizon` | `log1p` of the largest prior transfer fee | no — history |

All five are candidates at every position and horizon. **Provider note:** market value and transfer history come from **Transfermarkt**, not from the match-event provider. `mv_vs_prior_peak_horizon` is correctly **absent at RS1 and RS1–2** — at RS1 there is no prior observation, and at RS1–2 it would be element-wise identical to `mv_recent_change_horizon`.

### 4.8 `PHYSICAL_DEMOGRAPHIC` — 2 members

| # | Feature | Meaning |
|---:|---|---|
| 1 | `age_at_first_observed_rs` | age at the first observed Research Season. Named this way because of left truncation (§2.2): it is age at entry into the observed universe, not necessarily at career start. **Verified identical for all 2,101 players across all four horizons** |
| 2 | `height_cm` | height in centimetres |

### 4.9 Position-specific candidate pools

Every feature is a candidate only where it is meaningful. Per-position candidate counts, and the family breakdown of each:

| Family | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| `ADVANCED_PERFORMANCE` | 7 | 10 | 9 | 8 |
| `TRADITIONAL_OUTPUT` | 5 | 11 | 14 | 13 |
| `DEVELOPMENT_TREND` | 5 | 6 | 5 | 5 |
| `CONTEXT_EXPOSURE` | 6 | 6 | 6 | 6 |
| `MARKET_VALUATION` | 5 | 5 | 5 | 5 |
| `PHYSICAL_DEMOGRAPHIC` | 2 | 2 | 2 | 2 |
| **candidates, all horizons pooled** | **30** | **40** | **41** | **39** |

At a single horizon the count is smaller because `trend_*` features do not exist at RS1: see §3.4 for the per-dataset candidate counts (GK 21/29/30/30, DEF 30/39/40/40, MID 32/40/41/41, FWD 30/38/39/39).

**Three consequences the manuscript must state.**

1. **`TRADITIONAL_OUTPUT` has 2–4x as many eligible members as `ADVANCED_PERFORMANCE` in every position.** Any raw count of Top-k appearances would therefore favour the larger family by construction. Every H2 statistic in §18 is consequently a **mean or median rank percentile, or a rate per eligible member** — never a raw count.
2. **Only one advanced member is a candidate at all four positions** (`Aerial duels won, %`), so "the ADVANCED family" is not a single construct measured everywhere.
3. **No cross-position raw-rank ordering is valid**, because the pools differ. §18 and §20 therefore rank within a position and present positions side by side rather than averaged.

### 4.10 Level features versus developmental features — keep these apart

| | Level / current feature | Developmental / trend feature |
|---|---|---|
| What it measures | the player's value **over** the horizon | how that value **changed across** the horizon |
| Availability | every horizon, including RS1 | **RS1–2, RS1–3, RS1–5 only** |
| Examples | `xG per 90`, `Save rate, %`, `mv_log_last_horizon`, `minutes_share_horizon` | `trend_xg`, `trend_save_rate`, `mv_recent_change_horizon`, `minutes_share_trend_horizon` |
| Count | 49 of 65 | 16 of 65 (the development component) |

This distinction has a direct methodological consequence: **a trend feature can never have 4-of-4 horizon coverage**, because it is a candidate in only three horizons. The coverage classes of §18.7 therefore use each feature's **own** candidate-horizon count as the denominator, not a flat 4.

---

## 5. Feature construction

Enough detail to write a reproducible Methods section. All of it is the frozen build; nothing here is inferred.

### 5.1 The two-step grain

```
step 1   raw league-season rows      ->  player x Research Season        (consolidation)
step 2   player x Research Season    ->  player x horizon               (horizon aggregation)
```

For the Q1 population: 16,544 qualifying universe rows consolidate to **16,369** player x Research-Season rows. **175** Research Seasons were built from more than one league-season row, and **64** span both competition tiers.

### 5.2 Consolidation rules, by metric family

A player can produce several league-season rows for one Research Season (a mid-season move, or two universe competitions in one year). Each metric type is consolidated by the rule appropriate to it — **never** by a plain arithmetic mean.

| Metric family | n columns | Rule |
|---|---:|---|
| Accumulators | 17 | **sum** |
| Per-90 and possession-adjusted | 59 | **minutes-weighted**: `sum(x * min) / sum(min where x observed)` |
| Percentages | 24 | **numerator/denominator reconstruction** from the volume partner, then recompute the ratio |
| Volume-weighted averages | 2 | event-volume weighted: `Average long pass length, m` by **long-pass** volume; `Average pass length, m` by total pass volume |
| Profile attributes | — | taken from the highest-minutes context |

**All 24 percentages had a reconstructable volume partner; none is averaged directly, and no per-90 metric is arithmetic-averaged across rows.** This matters: averaging a success percentage over two rows with very different volumes is simply the wrong quantity, and the reconstruction avoids it.

### 5.3 Per-90 and percentage construction

- **Per-90 features** are per-90-minutes rates throughout. The denominator is the player's **own minutes played**, consolidated as in §5.2 — not matches, not available minutes. All `* per 90` features and the possession-adjusted `PAdj *` features are of this type.
- **Percentage features** (`... , %`) are success rates recomputed from reconstructed numerator and denominator volumes, expressed on the source scale (0–100), not refitted or rescaled. The source study's percentage rescaling was **deliberately not applied** (category **C**).
- **Possession-adjusted features** (`PAdj Interceptions`, `PAdj Sliding tackles`) arrive possession-adjusted from the provider and are consolidated with the per-90 rule.

### 5.4 Trend construction — Form A, on the Research-Season index

Every one of the 13 `DEVELOPMENT_TREND` features uses one formula:

```
Form A :   trend(x)  =  x(last Research Season of the horizon)  -  mean( x over the earlier
                                                                        Research Seasons of
                                                                        the horizon )
```

Three properties to state in the manuscript:

- **The index, not the calendar.** Form A runs on the Research-Season index. **No development feature assumes equal calendar spacing and none uses a calendar slope**, because Research Seasons are consecutive in the index but not necessarily in calendar time (§2.2).
- **Needs >= 2 observations**, so no trend feature exists at RS1. This is a structural absence, not missingness.
- **Last-minus-mean-of-earlier, not a regression slope.** It is robust at two observations (where a slope is degenerate) and it directly expresses "where the player ended up relative to where he had been".

The trend features and their level counterparts: `trend_aerial_won_pct`, `trend_avg_long_pass_length`, `trend_clean_sheet_rate`, `trend_defensive_duels_won_pct`, `trend_dribbles`, `trend_exits`, `trend_padj_interceptions`, `trend_progressive_passes`, `trend_save_rate`, `trend_touches_in_box`, `trend_xa`, `trend_xg`, plus the role trend `minutes_share_trend_horizon`.

### 5.5 Playing-time, tier and injury features

A movement and context substrate is retained per Research Season — `n_universe_leagues`, `n_tiers`, `tier1_minutes_share`, `tier_main`, `season_minutes`, `season_avail_minutes`, `on_loan_any` — of which only the approved subset becomes a model column.

| Feature | Construction |
|---|---|
| `minutes_share_horizon` | horizon minutes played / horizon available minutes. Available minutes are `max(Matches played) * 90` per league-season; **clipped to [0, 1.05]** |
| `weakest_season_minutes_share_horizon` | the minimum of the per-season share over the horizon |
| `minutes_per_appearance_horizon` | horizon minutes / horizon appearances |
| `tier1_minutes_share_horizon` | horizon minutes in the Top Five / total horizon minutes. Takes a value strictly between 0 and 1 for a season split across tiers |
| `tier_direction_horizon` | direction of tier movement across the horizon |
| `inj_days_out_horizon` | documented days out injured across the horizon |

Two documented limitations carried forward into §23:

- **The available-minutes denominator is inflated by play-offs** in the Championship and the Eredivisie, which slightly deflates those players' minutes shares. The convention is reused deliberately for consistency with the population artefact.
- **Injury days are a lower bound.** A zero means *nothing documented*, not *never injured*.

### 5.6 Market-value and transfer features

| Feature | Construction |
|---|---|
| `mv_log_last_horizon` | `log1p` of the last market valuation observed **inside** the horizon |
| `mv_recent_change_horizon` | recent change in valuation inside the horizon |
| `mv_vs_prior_peak_horizon` | current valuation against the prior peak inside the horizon |
| `prior_paid_transfers_horizon` | count of prior permanent fee-paying transfers at the horizon cutoff |
| `prior_max_paid_transfer_fee_log_horizon` | `log1p(tm_prior_max_fee_eur)`, read off the **last Research Season of the horizon** — the same row and the same instant as the transfer count |

**Market value reads only `RS <= H`. There is no future fallback.** The only fallback is `mv_end_eur -> mv_start_eur` **within the same Research Season**. No season-relative market-value percentile or rank column exists in RAW at all.

**Transfer-fee provenance, verified rather than assumed.** `tm_prior_max_fee_eur` is built from the full Transfermarkt transfer history, filtered to permanent transfers with a positive fee, dated at or before each row's `transfer_history_cutoff = season_start + 2 months` — the same cutoff as the transfer count. Checks: 0 nulls in 47,572 universe rows; `max_fee == 0` **exactly** when `paid_count == 0` (18,968 rows each, symmetric difference 0); the value never decreases for any of 14,014 players when ordered by cutoff, i.e. it is a cumulative running maximum; every fee date is at or before its row cutoff (**0 violations in 28,604 dated rows**); and recomputation from source matched **400 of 400** sampled rows exactly for both the max fee and the count.

**Why `log1p` and not raw euros.** The raw field spans EUR 0 to 222,000,000 with skew **5.12**; `log1p` brings that to skew **-0.33** on the universe rows (**-0.710** on the 16 generated files). `log1p(0) = 0` exactly, so a player with no prior fee-paying transfer maps to a clean zero with no special-case encoding. On the generated files: 8,404 pooled rows, **0 missing**, 2,640 (31.4%) exactly zero, range 0.000–19.218, and correlation with the transfer count **0.745** — related but not a restatement, since a count cannot distinguish a EUR 60m move from a EUR 200k one.

### 5.7 Demographic features

`age_at_first_observed_rs` is the age at the first observed Research Season, **verified identical for 2,101 of 2,101 players across all four horizons** (0 inconsistent). `height_cm` is height in centimetres. Both are constant within a player.

`foot_is_left` and all `league_changed_in_horizon` variants are **absent** from every one of the 16 files, every pool and every audit block — confirmed.

### 5.8 Multi-club seasons

Playing in two universe competitions in the same Research Season **is** observable: the player produces two league-season rows, and cross-tier exposure is observable through actual minutes, so `tier1_minutes_share_horizon` takes an intermediate value for a split season.

**An intra-league club transfer is generally not recoverable**, because the data provider already consolidates it into a single row labelled with one club. **The build makes no claim of complete club-transfer reconstruction.** This is a stated data limitation (§23.2), not a modelling choice. No professional stat line is split by club or tier, and no transfer fee, timing or direction feature exists.

### 5.9 Missing values — no imputation at build time

**No imputation was performed during feature construction.** The specification defines no deterministic fill, so missing values are left missing for the modelling stage to handle inside each fit. Imputation therefore happens exactly once, **inside the pipeline, fitted only on the rows being fitted** (§7.1) — which is what makes the leakage argument airtight.

Observed missingness across the 16 files:

| Column | Files affected | Total missing | Worst file % | Why |
|---|---:|---:|---:|---|
| `Accurate crosses, %` | 4 | 98 | 8.93% | structural — zero denominator for that player over the horizon |
| `mv_log_last_horizon` | 12 | 58 | 1.76% | source gap — no valuation inside the horizon; never imputed |
| `mv_recent_change_horizon` | 9 | 52 | 2.01% | source gap |
| `mv_vs_prior_peak_horizon` | 6 | 16 | 0.61% | source gap |
| `Aerial duels won, %` | 2 | 3 | 1.48% | structural — zero denominator |

**Zero handling.** A zero is a real observed zero, never a fill: `log1p(0) = 0` for a player with no prior fee-paying transfer, and `inj_days_out_horizon = 0` means nothing documented. Structural absences — trend features at RS1, `mv_vs_prior_peak_horizon` at RS1 and RS1–2 — are column absences, not zeros or NaNs.

### 5.10 The build leakage audit

Run against the **actual final columns** of all 16 files, not against the specification:

| Check | Result |
|---|---|
| Career-wide input position | **absent** — the position feature is horizon-restricted |
| Post-horizon market value | **absent** — market value reads only `RS <= H`, no future fallback |
| Season-relative market-value percentile or rank in RAW | **absent** — no such column exists |
| Awards / outcome evidence | **absent** — no award, TOTS, Ballon d'Or, Yashin, FIFPRO or Golden Shoe field |
| Contract snapshot | **absent** — never read |
| Future Research Seasons | **absent** — every horizon slice asserts `rs <= H` **and** `len == H` |
| Target influence on features | **none** — the label join happens only after the full feature matrix is built |
| Mismatch flag used as a predictor | **no** — marked not-a-model-feature |

Duplicate and exact-copy checks: no duplicate column names, no byte-identical model-feature columns, no audit field used as a feature, no development feature present at RS1. These target implementation mistakes and exact duplication only — statistical correlation pruning happens later, inside each fold (§8.2).

*Source: `data/pre_model_raw/BUILD_AUDIT.md` §1–§13; `PRE_MODEL_RESEARCH_DESIGN.md` §10, §17–§21.*


---

## 6. Data partitioning and leakage control

This section must be paper-quality; it is the part a reviewer will attack first.

### 6.1 The player-level split

```
train_test_split( player_ids,
                  test_size    = 0.20,
                  random_state = 42,
                  stratify     = joint_stratum )

joint_stratum = RS1_pos_horizon + "|" + final_class          ->  4 x 3 = 12 strata
```

| Property | Decision |
|---|---|
| Unit of splitting | the **player**, never the row |
| Stratification | the **12 joint strata** of RS1 position cohort x final class |
| Fraction | `test_size = 0.20` (**B**) |
| Seed | `random_state = 42` (**B**) |
| Created | **once**, at the player level, then projected onto all four horizons **and both representations** |
| Realized | **TRAIN 1,680 / TEST 421** of 2,101 (realized fraction 0.2004) |

**Why the split is at player level and created once.** A player contributes at most one row per dataset, but he appears in all four horizon datasets. If the split were redrawn per dataset, a player could be TRAIN at RS1 and TEST at RS1–5, and the H1 horizon comparison would be confounded by set membership. Fixing it once at the player level makes the four horizons a genuinely paired comparison on the same held-out people, and makes the future RAW-versus-NORMALIZED H3 comparison paired as well.

**Why stratify on RS1 position x class.** One stratification must serve four position-specific datasets. Stratifying on class alone could leave a position cohort with too few held-out Superstars to evaluate; the joint stratum guarantees proportional representation of each class *within* each RS1 position cohort. RS1 is the anchor because it is the only cohort assignment every player has.

### 6.2 How cohorts are formed, and the one honest caveat

Position cohorts are assigned **per horizon** from horizon-restricted minutes (§3.3). The TRAIN/TEST partition of players is fixed; the **cohort a player belongs to can change** between horizons.

- A player is TRAIN at every horizon, or TEST at every horizon. **No player is ever TRAIN in one dataset and TEST in another.**
- But a held-out player who moved from MID to FWD between RS1 and RS1–5 is evaluated by the MID model at RS1 and by the FWD model at RS1–5. **557 players** differ from their RS1 cohort somewhere across the 16 datasets.

This caveat is attached mechanically as a column on **all 768** per-position H1 rows and drawn onto every per-position figure canvas, so it cannot be dropped from a figure that is later lifted into the manuscript.

### 6.3 Why leakage between rows and seasons of the same player cannot occur

Four independent mechanisms, which the manuscript should present as a chain:

1. **One row per player per dataset.** Multi-season information is already aggregated into that row (§5.1), so there is no repeated-measures structure inside a dataset to leak across.
2. **The split is at the player level.** A player's RS1 row and his RS1–5 row are both on the same side of the TRAIN/TEST line, always.
3. **Outer folds are built from players and persisted by `wyscout_id`** (§10.1), so the same guarantee holds fold by fold.
4. **Every fitted step is fitted only on the rows being fitted.** Imputation, feature selection, SMOTE and scaling are all **inside** the pipeline (§7.1), so a validation or test row never influences any statistic used to transform it.

### 6.4 Why the latest fully observable cohort, and why incomplete cohorts were avoided

The population requires **>= 6 qualifying Research Seasons** (§2.4) so that an outcome window exists at all: a player with four Research Seasons has no RS6, hence no outcome evidence, hence no label. Including such players would mean inventing a label or treating absence of evidence as Regular.

The design nevertheless keeps players whose outcome window is **short** (t = 1 to 4, 1,723 of 2,101 players; §2.5) rather than requiring the full five outcome seasons. That choice is deliberate and has a cost: it preserves sample size and avoids a survivorship filter that would retain only older players, but it makes outcome-window length a confounder, which is reported as a limitation rather than concealed (§23.1). **The alternative — demanding t = 5 — would have left 378 players, far too few for a 3-class problem with a 3.5% minority.**

### 6.5 The sealed TEST set — role, and the exact audit trail

| Property | Fact |
|---|---|
| Size | **421 players** (one row per player per dataset) |
| Class composition | **332 Regular / 74 Elite / 15 Superstar** at **every** horizon |
| Sealed through | E00–E09 — the entire exploratory, tuning and cross-validation phase |
| First opened | **E10**, once |
| Times opened and evaluated | **exactly once**, at **2026-10-10T20:56:28Z** |
| Precondition | a **30-assertion pre-TEST gate** returning **30 / 30 PASS** |
| Evaluation log | write-once, **64 rows, 0 duplicates** |
| Artefacts changed after the log | **0** models, **0** grids, **0** bundles |

**Per-position TEST class support** (Regular/Elite/Superstar; varies with cohort reassignment, totals invariant):

| Position | RS1 | RS1_2 | RS1_3 | RS1_5 |
|---|---|---|---|---|
| GK | 18/7/2 = 27 | 18/7/2 = 27 | 18/7/2 = 27 | 18/7/2 = 27 |
| DEF | 132/23/5 = 160 | 135/23/4 = 162 | 136/21/4 = 161 | 138/21/4 = 163 |
| MID | 108/23/5 = 136 | 102/25/5 = 132 | 99/27/4 = 130 | 99/27/4 = 130 |
| FWD | 74/21/3 = 98 | 77/19/4 = 100 | 79/19/5 = 103 | 77/19/5 = 101 |
| **Total** | **332/74/15 = 421** | **332/74/15 = 421** | **332/74/15 = 421** | **332/74/15 = 421** |

**What was allowed before TEST:** all exploratory work, all feature selection, all hyperparameter tuning, all cross-validation, all model selection, all audits. **What was allowed after TEST:** reporting, aggregation, SHAP explanation of the already-final models, misclassification export, the Friedman tests on the **pre-TEST outer folds**, and the freeze. **What was forbidden after TEST, and did not happen:** retraining, retuning, reselecting features, re-evaluating, choosing a different winner, or adding a model.

**Two independent mechanical guards, not a promise.** (1) The 30-assertion gate can no longer pass, because one of its assertions requires the write-once log to be empty; `e10_test.py` therefore refuses to run. (2) The final bundles, grids and models carry content digests recorded before the log was written, and 0 of them changed afterwards.

**Honest record of the pre-TEST gate count.** The gate that ran on 2026-10-10 contained **30** assertions and returned 30/30 PASS. A 31st assertion was added **afterwards**, during a later hardening pass. This document reports **30**, because that is what actually guarded the TEST opening; describing the later-added assertion as having passed pre-TEST would be false.

**Two things the TEST set is not.** It is not a model-selection instrument — every selection decision was made from inner splits (§10.2). And it is not an input to the statistical tests of §22, which use the **E08 outer validation folds** only.

---

## 7. Preprocessing and imbalance handling

### 7.1 The eight pipelines

Every fit at every scope — inner tuning, outer validation, final refit — goes through an `imblearn.Pipeline` object. There are exactly eight, one per algorithm x imbalance arm:

| Algorithm | SMOTE arm | Weighting arm |
|---|---|---|
| **LogReg** | `impute -> select -> SMOTE -> scale -> LogisticRegression()` | `impute -> select -> scale -> LogisticRegression(class_weight='balanced')` |
| **RF** | `impute -> select -> SMOTE -> RandomForestClassifier()` | `impute -> select -> RandomForestClassifier(class_weight='balanced')` |
| **XGBoost** | `impute -> select -> SMOTE -> XGBClassifier()` | `impute -> select -> XGBClassifier()` **+** `sample_weight` passed at fit |
| **MLP** | `impute -> select -> SMOTE -> scale -> KerasClassifier()` | `impute -> select -> scale -> KerasClassifier()` **+** `class_weight='balanced'` |

Four properties:

- **Resampling applies during `fit` only.** `imblearn.Pipeline` does not resample at `transform` or `predict`, so no synthetic row is ever scored.
- **Tree models are not scaled.** Scaling is in the LogReg and MLP pipelines only (**B**).
- **Imputation is inside the pipeline**, so the median is computed from the rows being fitted and never from validation or test rows. This is where the §5.9 decision not to impute at build time pays off.
- **One fit entry point.** A single helper `fit_pipeline(pipe, X_fit, y_fit, cfg)` is used at all three fit scopes, so the inner tuning fit, the outer validation fit and the final refit cannot diverge. SMOTE arms never receive weights, under any circumstances.

### 7.2 Preprocessing order: SMOTE then scale

Resolved from the public implementation (**B**). The recorded caveat, which belongs in the manuscript: SMOTE is distance-based, so interpolating **before** scaling lets high-variance features dominate neighbour selection. The order is the source's and is applied identically in both representations, so it cannot differentially advantage RAW or NORMALIZED.

### 7.3 Imbalance handling — two arms, treated as a tuned hyperparameter

**Exactly two arms, and no third `none` arm** (**A** — the paper treats imbalance handling as a tuned choice between these two):

```
arm 1   SMOTE( random_state = 42, k_neighbors = k_D )
arm 2   inverse class-frequency weighting,  weight_c = n_fit / (3 * n_c_fit)
```

- `k_neighbors = 5` wherever valid, **reduced only where the realized inner-training minority count makes 5 impossible** — a necessary adaptation (**C**) for the GK datasets in particular.
- The weight formula is exactly sklearn's `'balanced'`, **recomputed at every fit** from the rows being fitted, never from the whole TRAIN set.
- Routing differs by library and is recorded precisely: LogReg and RF take `class_weight='balanced'` on the estimator; the MLP takes `class_weight='balanced'` on the **`KerasClassifier` constructor**, which SciKeras internally re-expresses as `sample_weight *= compute_sample_weight(...)`; XGBoost takes an explicit `pipe.fit(X_fit, y_fit, model__sample_weight=compute_sample_weight('balanced', y_fit))`.

**The imbalance arm is a grid axis, not a preprocessing decision.** Each of the 2,000 configurations per dataset per tuning event names one arm, so the choice is made by inner-split macro ROC AUC exactly like `C` or `max_depth`. This is discrepancy #2 of §1.3 resolved in the paper's favour: the public code applies SMOTE once outside any CV and offers an imbalance axis only for LogReg and RF.

### 7.4 What was inherited and what is ours

| Element | Provenance |
|---|---|
| SMOTE versus inverse class-frequency weighting as the two arms | **A** |
| Imbalance treatment as a tuned hyperparameter | **A** |
| `SMOTE` default `k_neighbors = 5`; **SMOTE applied before scaling**; no scaling for tree models | **B** |
| Imbalance as a grid axis **inside the fold for all four algorithms** | **C** |
| Reduced `k_neighbors` where realized minority support requires it | **C** |
| Median imputation inside the pipeline, and median imputation before ANOVA | **C** |
| Non-application of the source's percentage rescaling | **C** |

---

## 8. Feature-selection procedure

Selection is a **two-stage screen** — univariate ANOVA, then pairwise correlation pruning — refitted independently inside every fold.

### 8.1 Stage 1 — ANOVA F screening

```
X_imputed = SimpleImputer(strategy='median', keep_empty_features=True).fit_transform(X)
F, p      = sklearn.feature_selection.f_classif(X_imputed, y)
keep      iff   F > 0.4            (strict)
```

| Element | Decision | Cat. |
|---|---|:-:|
| Method | one-way ANOVA F-test | **A** |
| Threshold | **`F > 0.4`**, strict | **A** |
| Implementation | `f_classif` — the one named implementation | **C** |
| Imputation | median imputation **first**, then `f_classif` | **C** |
| p-values | computed and stored, **never used to select** | **A** |
| Constant column | excluded, reason `unscoreable_constant` | **C** |
| Non-finite F | excluded, reason `unscoreable_nonfinite` | **C** |

`keep_empty_features=True` is **required**: without it an all-missing column would be silently dropped by the imputer, changing the matrix width and breaking the one-to-one correspondence between selector input columns and candidate features.

**`unscoreable_features.csv` is empty (header only) — 0 unscoreable features anywhere in the study.**

**The threshold is permissive, and this must be disclosed.** `F > 0.4` corresponds to an explained-variance share of about 0.10% at DEF-sized n, rising to about 0.60% at GK-sized n. Under the null, `P(F > 0.4) = 0.67`. It is therefore a **noise filter, not a selection criterion** — which is exactly its role in the source design, where the model and the correlation screen do the real reduction.

**Discrepancy #1 of §1.3, quantified.** The public implementation uses `abs(Pearson r(feature, ordinal class code)) > 0.4` and never calls `f_classif`. We follow the paper. The two rules are not close: `abs(r) > 0.4` demands an explained-variance share of at least 16%, i.e. `F > 76.4` at DEF-sized n, 63.0 at MID, 47.2 at FWD and 12.6 at GK — between **31x and 191x** stricter than `F > 0.4`. Treating a Pearson correlation against an ordinal class code as "an ANOVA F-test" would also have imposed a linear-ordinal assumption the paper never states.

### 8.2 Stage 2 — correlation pruning

```
while  max abs(Pearson r) over surviving pairs  >  0.90 :
        take the pair with the largest abs(r)
        remove exactly one member by the resolution order below
        recompute and re-check
```

| Element | Decision | Cat. |
|---|---|:-:|
| Statistic | absolute Pearson correlation | **A** |
| Threshold | **`abs(r) > 0.90`**, strict | **A** |
| Order | pairs walked in **descending abs(r)**, recompute-and-recheck after each removal | **A** |
| Resolution 1 | **CONCEPT** — a pre-registered preference table | **A** |
| Resolution 2 | **ANOVA** — keep the member with the higher F | **C** |
| Resolution 3 | **TIE** — keep the lexicographically earlier name | **C** |

**The concept-preference table is EMPTY at freeze.** This is the single most important thing to say about selection in the manuscript: the paper's "prioritize the more interpretable or aggregate measure" preference is honoured by declaring that **no football assumption is encoded**. Not "xG over shots or goals", not "market-value level over market-value trend", and no automatic preference of a level over its own trend. Every one of the 13 removals was therefore decided by **measured ANOVA F**, with reason code `anova_higher_F` in all 13 cases — not by the researcher's football intuition.

### 8.3 All 13 correlation-pruning decisions, study-wide

Complete; every reason code is `anova_higher_F`.

| Dataset | Step | Feature A | Feature B | abs r | F(A) | F(B) | **Removed** |
|---|---:|---|---|---:|---:|---:|---|
| GK_RS1_2 | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.93048 | 2.7359 | 2.9942 | **A** |
| GK_RS1_2 | 2 | `Conceded goals per 90` | `xG against per 90` | 0.90119 | 8.1187 | 8.0496 | **B** |
| GK_RS1_3 | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.97909 | 5.8312 | 5.7069 | **B** |
| GK_RS1_3 | 2 | `Conceded goals per 90` | `xG against per 90` | 0.90613 | 10.6412 | 10.4459 | **B** |
| GK_RS1_5 | 1 | `Conceded goals per 90` | `xG against per 90` | 0.91579 | 17.9777 | 15.3533 | **B** |
| DEF_RS1_2 | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.91926 | 3.5314 | 2.3862 | **B** |
| DEF_RS1_3 | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.97203 | 5.5159 | 6.4012 | **A** |
| MID_RS1_2 | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.90944 | 1.9029 | 1.1133 | **B** |
| MID_RS1_3 | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.97330 | 7.7083 | 9.0078 | **A** |
| **MID_RS1_5** | 1 | **`xG per 90`** | `Non-penalty goals per 90` | 0.92285 | 13.5407 | 14.1504 | **`xG per 90`** |
| FWD_RS1_2 | 1 | `minutes_share_horizon` | `weakest_season_minutes_share_horizon` | 0.91505 | 9.8855 | 8.3041 | **B** |
| FWD_RS1_3 | 1 | `mv_recent_change_horizon` | `mv_vs_prior_peak_horizon` | 0.97355 | 3.6683 | 3.5780 | **B** |
| **FWD_RS1_5** | 1 | `Non-penalty goals per 90` | **`xG per 90`** | 0.90282 | 33.8549 | 21.8109 | **`xG per 90`** |

*Source: `e18_freeze/results/feature_sets/correlation_decisions.csv`.*

**Four pruning cases that must appear in the manuscript.**

1. **`xG per 90` versus `Non-penalty goals per 90`** — the headline case. At RS1–5 the two are correlated at 0.92 (MID) and 0.90 (FWD), and the empty concept table means the higher-F member wins: **non-penalty goals, not expected goals, in both positions**. An a-priori "prefer the advanced metric" rule would have reversed both. The interpretive consequence is in §18.9: `xG per 90` is removed from FWD_RS1_5 **for redundancy, not for weakness** — it passed the ANOVA screen in 10 of 10 folds with mean F 19.80.
2. **`Conceded goals per 90` versus `xG against per 90`** — three removals, all GK, all keeping the traditional metric. This is why `xG against per 90` is a LIMITED 1-of-4 feature in §18.7 despite a high percentile where it does survive.
3. **`mv_recent_change_horizon` versus `mv_vs_prior_peak_horizon`** — four removals at RS1–3, where the two market-development features correlate at 0.972–0.979. The winner differs by position (recent change in GK and FWD, prior-peak in DEF and MID), decided purely by F.
4. **`minutes_share_horizon` versus `weakest_season_minutes_share_horizon`** — four removals at RS1–2, where a two-season floor and a two-season mean are near-identical by construction.

**What `xA per 90` versus `Assists per 90` shows by its absence.** These never reach `abs(r) > 0.90`, so **both survive in DEF, MID and FWD**, and §18 can compare them directly. The same is true of `Shots per 90` versus `xG per 90` outside RS1–5.

### 8.4 Where selection happens — the three scopes

| Scope | Selector fitted on | Used for | Feeds tuning? |
|---|---|---|---|
| **Reported** (Table B) | the full 80% TRAIN | the 16 published final feature sets | **never** |
| **Outer CV** (E08) | each outer fold's training portion, from **all** candidate columns | the cross-validated performance estimate | yes, within the fold |
| **Final model** (E10) | the full 80% TRAIN, starting from **all** candidate columns | the 64 final fitted models | yes |

**Selection is never fitted on TEST, never fitted on a validation fold, and never reused across folds.** Two mechanical audits enforce this:

- **AUDIT 07-A** — E08 imports nothing from E07: an import-graph check plus a path scan proving the reported feature sets are not readable by the tuning stage.
- **AUDIT 09-A** — **64 hard checks**, run **before TEST was touched**: for each of the 64 cells, `final_pipe.named_steps['select'].selected_` equals the published final set for that dataset, **and** the SHA-256 of the sorted selected names equals the published checksum. All 64 passed; they are part of the 30-assertion gate of §6.5.

### 8.5 ANOVA selectivity — all 16 datasets

| dataset_id | n_train | candidates | passed ANOVA | % | removed by corr. | **selected** | % retained | F min | F median | F max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GK_RS1 | 108 | 21 | 17 | 80.95 | 0 | **17** | 80.95 | 0.10493 | 0.86299 | 5.7462 |
| GK_RS1_2 | 108 | 29 | 24 | 82.76 | 2 | **22** | 75.86 | 0.18090 | 1.59635 | 8.7554 |
| GK_RS1_3 | 108 | 30 | 25 | 83.33 | 2 | **23** | 76.67 | 0.02498 | 2.06922 | 17.790 |
| GK_RS1_5 | 108 | 30 | 26 | 86.67 | 1 | **25** | 83.33 | 0.00115 | 2.19086 | 44.700 |
| DEF_RS1 | 635 | 30 | 26 | 86.67 | 0 | **26** | 86.67 | 0.05127 | 1.61846 | 35.303 |
| DEF_RS1_2 | 642 | 39 | 31 | 79.49 | 1 | **30** | 76.92 | 0.02088 | 2.53591 | 55.563 |
| DEF_RS1_3 | 640 | 40 | 37 | 92.50 | 1 | **36** | 90.00 | 0.15357 | 2.43275 | 77.005 |
| DEF_RS1_5 | 649 | 40 | 39 | 97.50 | 0 | **39** | 97.50 | 0.25018 | 4.25766 | 112.93 |
| MID_RS1 | 545 | 32 | 23 | 71.88 | 0 | **23** | 71.88 | 0.04098 | 1.08780 | 29.706 |
| MID_RS1_2 | 532 | 40 | 36 | 90.00 | 1 | **35** | 87.50 | 0.08653 | 1.94965 | 56.807 |
| MID_RS1_3 | 528 | 41 | 39 | 95.12 | 1 | **38** | 92.68 | 0.33555 | 3.89377 | 82.450 |
| MID_RS1_5 | 525 | 41 | 39 | 95.12 | 1 | **38** | 92.68 | 0.27045 | 4.02420 | 128.18 |
| FWD_RS1 | 392 | 30 | 29 | 96.67 | 0 | **29** | 96.67 | 0.08665 | 3.54183 | 33.254 |
| FWD_RS1_2 | 398 | 38 | 34 | 89.47 | 1 | **33** | 86.84 | 0.01671 | 3.57711 | 52.119 |
| FWD_RS1_3 | 404 | 39 | 36 | 92.31 | 1 | **35** | 89.74 | 0.08576 | 3.66834 | 71.485 |
| FWD_RS1_5 | 398 | 39 | 36 | 92.31 | 1 | **35** | 89.74 | 0.00713 | 5.70532 | 101.99 |

*Source: `e18_freeze/results/feature_sets/anova_selectivity_summary.csv`.*

Three readings for the manuscript: the screen retains **71.88% to 97.50%** of candidates, confirming it is a noise filter; the retained share and `F_max` both **rise with the horizon in every position** (DEF 86.67 → 97.50 with F_max 35.3 → 112.9; MID 71.88 → 92.68 with 29.7 → 128.2; FWD F_max 33.3 → 102.0; GK 80.95 → 83.33 with 5.75 → 44.70), which is independent univariate corroboration of H1 computed **before any model was fitted**; and correlation pruning removes at most **2** features in any dataset.

### 8.6 The 16 final feature sets

`TABLE_B_final_feature_sets.csv` holds the complete membership of all 16 sets, each with `n_selected` and a `checksum_sha256` over the sorted names (e.g. GK_RS1, 17 features, `8e14d615…52b9`). Sizes are in §3.4 and §8.5. Those checksums are what AUDIT 09-A verifies against the fitted pipelines.

### 8.7 Selection stability across the outer folds

Per-fold retention frequency over 559 (dataset x candidate) rows — a diagnostic, never a filter.

| dataset_id | mean per-fold retention | candidates | retained in **all** folds | retained in **no** fold |
|---|---:|---:|---:|---:|
| GK_RS1 | 0.7381 | 21 | 9 | 0 |
| GK_RS1_2 | 0.7845 | 29 | 13 | 0 |
| GK_RS1_3 | 0.8000 | 30 | 17 | 0 |
| GK_RS1_5 | 0.8042 | 30 | 19 | 3 |
| DEF_RS1 | 0.8167 | 30 | 17 | 1 |
| DEF_RS1_2 | 0.8077 | 39 | 26 | 4 |
| DEF_RS1_3 | 0.8750 | 40 | 29 | 1 |
| DEF_RS1_5 | **0.9600** | 40 | 33 | 0 |
| MID_RS1 | 0.7531 | 32 | 16 | 0 |
| MID_RS1_2 | 0.8425 | 40 | 26 | 3 |
| MID_RS1_3 | 0.9000 | 41 | 30 | 1 |
| MID_RS1_5 | 0.9171 | 41 | 33 | 0 |
| FWD_RS1 | 0.9300 | 30 | 23 | 0 |
| FWD_RS1_2 | 0.8421 | 38 | 26 | 3 |
| FWD_RS1_3 | 0.8897 | 39 | 30 | 1 |
| FWD_RS1_5 | 0.8923 | 39 | 30 | 1 |
| **Overall** | **0.8542** | **559 rows** | | |

*Source: `e18_freeze/results/tables/TABLE_B2_selection_stability.csv`.*

Selection is **stable but not deterministic**: mean retention 0.8542, and in 13 of 16 datasets at least 40% of candidates are retained in every single fold. Retention rises with the horizon in DEF (0.8167 → 0.9600) and MID (0.7531 → 0.9171). The 18 "retained in no fold" entries across 6 datasets are features the screen consistently rejects — including the advanced member `Accurate short / medium passes, %`, which reaches **no** final set anywhere (per-fold retention 0.2812) and is therefore published as **eligible-nowhere** in §18.5 rather than quietly dropped.

---

## 9. Models and hyperparameter optimisation

### 9.1 The four algorithms and their roles

| Algorithm | Role | Scaled? | Configurations |
|---|---|---|---:|
| **Logistic Regression** | the interpretable linear benchmark (**A** — the paper's benchmark; excluded from SHAP for exactly this reason) | yes | **8** |
| **Random Forest** | bagged non-linear ensemble | no | **1,440** |
| **XGBoost** | boosted non-linear ensemble | no | **480** |
| **MLP** | neural benchmark, Keras / SciKeras / TensorFlow | yes | **72** |
| | | | **2,000** |

**k-Nearest Neighbours is excluded.** `knn.ipynb` exists in the public repository, but no KNN result appears in the published paper, and the paper governs.

### 9.2 Logistic Regression — 8 configurations

```
C             in {0.01, 0.1, 1, 10}                (A - the paper's interval)
imbalance arm in {SMOTE, class_weight='balanced'}
                                                   = 8
```

Fixed (**B**): `penalty='l2'`, `solver='lbfgs'`, `max_iter=1000`, `random_state=42`, `StandardScaler` in the pipeline.

**Multinomial handling (C).** The source sets `multi_class='multinomial'`, an argument since removed from scikit-learn. Rather than pin an old version, the remaining lbfgs behaviour was **verified** to be multinomial: `predict_proba` equals `softmax(decision_function)` exactly. The argument is omitted and the equivalence recorded.

### 9.3 Random Forest — 1,440 configurations

```
n_estimators      in {100, 200, 300, 400, 500}
max_depth         in {None, 10, 20, 50}
min_samples_split in {2, 5, 10}
min_samples_leaf  in {1, 2, 5}
max_leaf_nodes    in {10, 20, 25, 30}
imbalance arm     in {SMOTE, balanced}
                                               5*4*3*3*4*2 = 1,440
```

Fixed (**B**): `criterion='gini'`, `bootstrap=True`, `max_features='sqrt'`, `random_state=42`, `n_jobs=-1`, no scaling.

**`max_features` is deliberately not a grid axis.** It is tuned in the public code but absent from the paper's stated grid; the paper governs, and the code's *value* is adopted as the fixed setting. This is the five-axis grid the paper specifies, not a reduced version of the code's six.

### 9.4 XGBoost — 480 configurations

```
n_estimators  in {100, 200, 300, 400, 500}
learning_rate in {0.01, 0.1, 0.3, 0.4}
max_depth     in {3, 4, 5, 6}
subsample     in {0.8, 0.9, 1.0}
imbalance arm in {SMOTE, sample_weight}
                                           5*4*4*3*2 = 480
```

Fixed (**B**): `eval_metric='mlogloss'`, `random_state=42`, `n_jobs=-1`, no scaling. `objective` is **not set**, so the library infers `multi:softprob`; `num_class` is **not set**; `tree_method` is **not set**, and the resolved behaviour is recorded verbatim from `booster.save_config()` rather than assumed. `use_label_encoder` is omitted (removed from the library).

### 9.5 MLP — 72 configurations, with the exact architecture search

```
hidden_layers in { [64], [128], [300], [128,64], [300,128], [300,128,64] }
activation    in { relu, tanh }
batch_size    in { 16, 32, 64 }
imbalance arm in { SMOTE, class_weight }
                                           6*2*3*2 = 72
```

**No architecture was dropped, no batch size fixed, and no reduction made for runtime.** All six architectures — three single-layer, two two-layer, one three-layer — were searched at both activations and all three batch sizes.

Architecture, fixed verbatim from the source's `create_model` (**B**):

```
Sequential
  Dense(hidden_layers[0], input_dim=n_features, activation=activation)
  Dense(units, activation=activation)        for each further layer
  Dense(3, activation='softmax')
loss       = sparse_categorical_crossentropy
optimizer  = 'adam'  AS A STRING  -> Keras defaults apply
             (lr=0.001, beta_1=0.9, beta_2=0.999, epsilon=1e-7)
metrics    = ['accuracy']        monitoring only, never a selection criterion
epochs     = 100
verbose    = 0
init       = glorot_uniform kernel, zeros bias
```

`Adam` is imported in the source notebook but **never instantiated**, so passing the string is the faithful reading. **No dropout, no regularization, no early stopping and no callbacks** — all four verified absent from the source, so this is faithfulness and not an omission. 100 epochs with no early stopping is category **A**.

**Determinism.** Before each fit: `PYTHONHASHSEED=42`, `random.seed(42)`, `np.random.seed(42)`, `tf.keras.utils.set_random_seed(42)`; `enable_op_determinism()` is attempted and its success recorded rather than assumed; execution is CPU-only.

### 9.6 The single tuning criterion

| Element | Decision |
|---|---|
| Objective | **Macro ROC AUC (One-vs-Rest)** — one criterion for all four algorithms, at every tuning event |
| Provenance | **C** |
| Winner rule | `min` over `(-score, tie_break_key, grid_position)` |
| `grid_position` | **0-based** |
| `config_id` | `"{ALGO}:{grid_position:05d}"` |

**Why one criterion, labelled C.** The public code uses three different answers — `roc_auc_ovo` for LogReg, `f1_macro` for RF and XGBoost, and no grid search at all for the MLP. A single criterion is required for the algorithm comparison of §15 and §22 to be meaningful: four algorithms tuned on three different objectives are not comparable. Macro ROC AUC OvR is chosen because the paper names ROC AUC as a primary metric and OvR matches the paper's own per-class framing.

**The tuning objective is deliberately not the evaluation pair.** Tuning optimises macro ROC AUC; evaluation reports **two** co-primary metrics, macro ROC AUC and macro average precision (§12.1). Keeping them separate means average precision is a genuinely independent read on every selected model.

### 9.7 Tie-break orders — applied only to exact inner-score ties

Never informed by outer or test performance.

| Algorithm | Order |
|---|---|
| **LogReg** | smaller `C` → grid order |
| **RF** | fewer `n_estimators` → smaller `max_leaf_nodes` → shallower `max_depth` (`None` ranks last) → larger `min_samples_leaf` → larger `min_samples_split` → grid order |
| **XGBoost** | fewer `n_estimators` → shallower `max_depth` → grid order for `learning_rate` and `subsample` |
| **MLP** | fewer total hidden units (`[64] < [128] < [128,64] < [300] < [300,128] < [300,128,64]`) → fewer layers → grid order |
| Imbalance arm | fixed order, SMOTE before weighting — **documented as arbitrary-but-frozen** |

Every order prefers the **simpler** model, which is the defensible direction when scores are exactly equal. For XGBoost's `learning_rate` and `subsample`, **no defensible complexity ordering exists and none is invented** — grid order is used and the arbitrariness is declared.

**Ties were common and are recorded, not hidden.** Each final configuration carries `n_tied_at_top` and `tie_break_applied`; GK_RS1 RF had **48** configurations tied at the top.

### 9.8 Disclosed consequence of the grid size

With up to 1,440 configurations scored on a single small inner split whose minority class may hold only a handful of players, **inner selection is noisy and exact or near ties are common**. This is accepted under the governing hierarchy, disclosed in the limitations (§23.1), and made **reproducible** by the frozen tie-break orders rather than resolved by them. It is the main reason §15 reports all four algorithms for every cell and §22 finds them largely statistically indistinguishable.

### 9.9 Total fitting scale — the recorded numbers

```
per dataset per tuning event      8 + 1,440 + 480 + 72            =      2,000 configurations

E08  outer cross-validation
     152 outer folds x 4 algorithms x 2,000 configurations        =    304,000 tuning fits
     + 608 outer-fold refits of the winner                        =        608
                                                                        -------
                                                                       304,608 models

E10  final models
     16 datasets x 4 algorithms x 500 average configurations      =     32,000 configurations
     + 64 final refits                                            =         64
                                                                        -------
                                                                        32,064 models
```

**E08 completed 608 of 608 cells and 304,000 of 304,000 fits**: 0 partial, 0 corrupt, 0 failed, and `leakage_all_true = True` in all 608 cells. **E10 completed 64 of 64 cells and persisted all 32,000 configuration grids**: 0 failed, 0 duplicate evaluations.

`SUM(K) = 152` because K is 8 for the four GK datasets and 10 for the other twelve (§10.1).

**One disclosed persistence gap (incident INC-09).** E08 persisted, for each of its 608 cells, the winning configuration and every configuration tied at the top with it — but **not** the full per-configuration inner-score grid. No downstream stage consumes those per-configuration scores (E09 aggregates outer-fold metrics; E17 uses outer-fold metrics; nothing reads inner scores), so the gap affects no result, and E08 was **not** re-run. The requirement was tightened for E10, where complete persistence of every `final_tuning_grid/<DATASET_ID>_<ALGO>_grid_results.csv` was made a **hard pre-TEST PASS condition** — and all 32,000 configuration rows are present.

---

## 10. Cross-validation and model-selection protocol

### 10.1 Outer cross-validation

```
StratifiedKFold( n_splits = K, shuffle = True, random_state = 42 )
        over that dataset's TRAIN players only
        stratified on  final_class
        persisted by   wyscout_id

K = min( 10, smallest TRAIN class count )
```

| Dataset group | K | Why |
|---|---:|---|
| the four GK datasets | **8** | the smallest TRAIN class count is 8 (Superstars among 108 GK TRAIN players) |
| the other twelve | **10** | the paper's stratified 10-fold (**A**) |
| | **SUM(K) = 152** | |

**No observation is ever duplicated to force K = 10.** Where realized minority support cannot support ten folds, K is reduced and the reduction is recorded (**C**). Duplicating a player to fill a fold would put the same person in both the fold's training and validation halves.

**Folds are shared across all four algorithms and both representations, and persisted by `wyscout_id`.** This is what makes §22's Friedman test genuinely paired: the four algorithms are compared on *the same* fold partition, so a fold is a legitimate statistical block.

### 10.2 Inner validation for tuning

```
a single stratified 80/20 split of the outer-training portion
       NOT an inner K-fold
CV inner splits    random_state = 42 + fold_index
final inner split  random_state = 42
```

The paper's phrasing is singular — an inner validation **split**, not an inner cross-validation — so a single stratified split is the faithful reading. The 0.20 inner fraction is **C** (the paper does not state it; 0.20 mirrors the outer TEST fraction).

### 10.3 The nested structure, end to end

```
TRAIN (80% of players, 1,680)
  |
  +-- outer fold k = 1..K            <- performance estimation (E08)
  |     |
  |     +-- outer-training portion
  |     |     |
  |     |     +-- inner 80%  -> fit each of 2,000 configurations
  |     |     +-- inner 20%  -> score each, macro ROC AUC OvR
  |     |            |
  |     |            +-- WINNER (tie-breaks of §9.7)
  |     |                  |
  |     |                  +-- refit on the FULL outer-training portion
  |     |                          |
  |     +-- outer-validation portion <- scored once  => the CV result
  |
  +-- final model (E10)
        |
        +-- inner 80/20 split of the FULL TRAIN, random_state = 42
        |     -> fit and score all 2,000 configurations -> WINNER
        |
        +-- refit the winner on the COMPLETE TRAIN (all 1,680 of that cohort)
              |
              +-- TEST (421 players) <- scored EXACTLY ONCE  => the TEST result
```

Three properties of this structure matter for the manuscript:

1. **The CV estimate includes feature selection.** The selector is refitted inside each outer fold from all candidate columns, so the cross-validated number estimates the whole pipeline and not just the classifier.
2. **The CV estimate and the final model are produced by the same procedure at different scopes.** The inner split, the grid, the objective, the tie-breaks and the fit entry point are identical; only the data scope differs.
3. **The final model's tuning is independent of the CV results.** E10 re-ran the full inner search on the frozen final inner split rather than inheriting any E09 winner, so no CV aggregate influenced a final configuration.

### 10.4 Model selection — what "selection" does and does not mean

| Decision | Made from | Never made from |
|---|---|---|
| which hyperparameter configuration (including the imbalance arm) | the **inner validation split** | outer folds, CV aggregates, TEST |
| which features | ANOVA F and correlation on the **fitting rows only** | the target in TEST, or any family label |
| which algorithm "wins" a cell | **nothing** — all four are reported for every cell | — |

**There is no algorithm-selection step.** All four algorithms are fitted, tuned, cross-validated and TEST-evaluated for every one of the 16 datasets, and all 64 results are published. The phrase "best-performing model" in §13 and §15 is a **post-hoc descriptive label applied to already-frozen TEST results**, not a further selection stage. No algorithm is dropped anywhere in the study.

### 10.5 What E09 produced

E09 aggregated the 608 E08 cells into **1,344 summary rows**, **320 macro cross-checks**, **559 selection-stability rows** and 7 figures, with **0 undefined fold metrics**. The macro cross-checks recompute each macro value from its per-class components and require exact agreement, so no macro figure in Appendix A.3 is an independent calculation that could drift from its parts.

---

## 11. Final training and sealed test evaluation

### 11.1 Final fitting

For each of the 64 cells: the full 2,000-configuration inner search on the frozen final inner split (`random_state = 42`), then a **refit of the winning configuration on the complete TRAIN cohort** for that dataset — 108 players for every GK dataset, 635/642/640/649 for DEF, 545/532/528/525 for MID, 392/398/404/398 for FWD.

The final feature selector is refitted at this scope too, starting from **all** candidate columns, and **AUDIT 09-A** then verified for all 64 cells that the fitted selector's output equals the published final feature set, by membership, by order and by SHA-256 (§8.4). That audit ran **before** TEST was opened.

### 11.2 The single TEST evaluation

All 64 final models were applied to the 421 held-out players **once**, on 2026-10-10 at 20:56:28Z, after the 30-assertion pre-TEST gate returned 30/30 PASS. The write-once evaluation log holds exactly **64 rows with 0 duplicates**; **0** models, grids or bundles were modified afterwards. See §6.5 for the full audit trail and the two mechanical guards.

### 11.3 Metrics — the frozen specification

**Co-primary metrics (A), both reported everywhere, neither promoted over the other:**

```
Macro ROC AUC  (One-vs-Rest)
Macro Average Precision
```

| Element | Decision |
|---|---|
| Class order | **frozen**: Regular = 0, Elite = 1, Superstar = 2 |
| "Macro" | the unweighted mean over exactly those three classes |
| Secondary metrics | Macro F1, Precision, Recall; the class-specific values of each |
| Accuracy | reported, **descriptive only**, never a selection or verdict input |
| PR terminology | operationalised as **Average Precision** via `average_precision_score`, matching the source's `utils.py` |
| Undefined values | `zero_division=0`; a mathematically undefined metric is `NaN`, counted in an undefined-metric register, excluded from the mean with the effective n printed, and footnoted |
| Probability integrity | checked to `tol = max(1e-9, 10 * eps)`; probabilities are **NEVER renormalized** |

**On "PR AUC".** This study makes **no claim** that average precision and a numerically integrated area under a precision-recall curve are identical estimators. The paper says "PR AUC"; the source computes `average_precision_score`; this study computes average precision and says so. The manuscript should use "average precision" and note the correspondence.

**No fold is ever silently dropped.** Where a metric is undefined, the register records which cell, which class and why.

**H2 and H2B are not evaluated from these metrics at all.** They are read from SHAP rank percentiles (§17). This separation is deliberate: a hypothesis about *which information matters* is not answerable by a model-performance number without an ablation, and no ablation was run.

> **Cross-representation nomenclature.** The metric *definitions* above are
> among the §19.1 invariants and are byte-for-byte identical in the NORMALIZED
> run; only some serialized **field names** differ. Appendix E gives all 33
> mappings. At the matched-cell level (E10) and for the CV aggregates (E09) the
> two representations already use the **same** names, so no mapping is needed
> there — the differences begin at the derived stages E11–E17.

### 11.4 The three cross-position routes

> **Cross-representation nomenclature.** The route label is part of each
> metric's identity, not decoration: it is what distinguishes two RAW metrics
> that share a name. The NORMALIZED equivalent of every route-labelled metric
> in this document is given in **Appendix E.5**, keyed by route.

Cross-position reporting needs care because the four position models are fitted independently and **no calibration step exists** (§1.6). Three routes are defined, each labelled on every number it produces (**C**):

| Route | What it does | Weighting | Why it is valid |
|---|---|---|---|
| **13.1** | single-dataset metrics, per position x horizon x algorithm | — | the natural unit; no pooling |
| **13.2.1** | pooled **hard labels** across the four position cohorts | — | labels are categorical, so pooling compares **no scores** |
| **13.2.2** | position-stratified **macro ROC AUC** | `w(p,c) = n_pos(p,c) * n_neg(p,c)` | by the Mann-Whitney identity this equals total concordant pairs / total comparable pairs, where a pair is comparable **only within a position cohort** |
| **13.2.3** | position-stratified **macro average precision** | `n_pos(p,c)`, with a **mandatory** positives-weighted no-skill baseline | average precision has no pair identity, so the baseline is required for the value to be interpretable |

**No goalkeeper probability is ever compared with a forward probability.** This prohibition is **mechanical, not advisory**: every route-13.2.2 and 13.2.3 computation passes through a helper `single_position_scores`, which raises `CrossPositionViolation` if handed a probability vector spanning two position models. E11 ran a **synthetic refusal test first**, confirming that such a vector is rejected, before computing any real result.

An optional descriptive `lift_strat(c) = AP_strat(c) / baseline_strat(c)` exists and is **never** primary.

---

## 12. Primary predictive results

> **Read §12.1 and §12.2 as separate evidence.** §12.1 is the cross-validated estimate of the whole pipeline on TRAIN folds. §12.2 is the single sealed-TEST evaluation. They answer different questions and must never be merged into one table in the manuscript.

### 12.1 Cross-validated performance — the 10 best and 10 worst cells

Macro values, mean ± SD over the K outer folds. **The complete 64-row table is Appendix A.3.**

Strongest ten by macro ROC AUC:

| dataset_id | Algorithm | K | Macro ROC AUC | Macro AP | Macro F1 | Accuracy |
|---|---|---:|---|---|---|---|
| MID_RS1_5 | XGB | 10 | **0.8989 ± 0.0363** | 0.6686 ± 0.0988 | 0.5551 ± 0.1427 | 0.8247 ± 0.0360 |
| MID_RS1_5 | RF | 10 | 0.8957 ± 0.0420 | 0.6705 ± 0.1073 | 0.4842 ± 0.0725 | 0.8209 ± 0.0487 |
| GK_RS1_5 | XGB | 8 | 0.8920 ± 0.0933 | 0.7822 ± 0.1574 | 0.6263 ± 0.1353 | 0.7885 ± 0.1086 |
| GK_RS1_5 | RF | 8 | 0.8895 ± 0.0776 | 0.7761 ± 0.1535 | 0.5353 ± 0.0956 | 0.7685 ± 0.0964 |
| DEF_RS1_5 | RF | 10 | 0.8815 ± 0.0401 | 0.6435 ± 0.1020 | 0.5079 ± 0.0937 | 0.8352 ± 0.0345 |
| FWD_RS1_5 | RF | 10 | 0.8754 ± 0.0475 | 0.7044 ± 0.0833 | 0.5565 ± 0.1096 | 0.8195 ± 0.0516 |
| DEF_RS1_5 | XGB | 10 | 0.8626 ± 0.0466 | 0.6427 ± 0.0971 | 0.5442 ± 0.0837 | 0.8259 ± 0.0409 |
| FWD_RS1_5 | XGB | 10 | 0.8634 ± 0.0515 | 0.6982 ± 0.0956 | 0.5841 ± 0.1133 | 0.7945 ± 0.0645 |
| DEF_RS1_5 | LOGREG | 10 | 0.8581 ± 0.0502 | 0.5824 ± 0.0833 | 0.5112 ± 0.0821 | 0.7505 ± 0.0481 |
| FWD_RS1_5 | MLP | 10 | 0.8511 ± 0.0446 | 0.6675 ± 0.1172 | 0.5749 ± 0.1160 | 0.7815 ± 0.0522 |

Weakest ten by macro ROC AUC:

| dataset_id | Algorithm | K | Macro ROC AUC | Macro AP | Macro F1 | Accuracy |
|---|---|---:|---|---|---|---|
| GK_RS1 | XGB | 8 | **0.4745 ± 0.1515** | 0.4384 ± 0.1233 | 0.3351 ± 0.0847 | 0.5103 ± 0.0561 |
| GK_RS1 | RF | 8 | 0.5218 ± 0.1835 | 0.4693 ± 0.1169 | 0.3819 ± 0.0874 | 0.6209 ± 0.1028 |
| GK_RS1_2 | RF | 8 | 0.5806 ± 0.2085 | 0.5180 ± 0.1917 | 0.3422 ± 0.0805 | 0.6016 ± 0.1052 |
| GK_RS1_2 | LOGREG | 8 | 0.5922 ± 0.2129 | 0.5479 ± 0.1954 | 0.4163 ± 0.1466 | 0.5549 ± 0.0898 |
| GK_RS1 | MLP | 8 | 0.5971 ± 0.1643 | 0.5625 ± 0.1953 | 0.4161 ± 0.1672 | 0.5350 ± 0.1183 |
| GK_RS1 | LOGREG | 8 | 0.6005 ± 0.1858 | 0.5505 ± 0.1901 | 0.4572 ± 0.1549 | 0.5907 ± 0.1121 |
| GK_RS1_2 | MLP | 8 | 0.6101 ± 0.1846 | 0.5495 ± 0.2176 | 0.4579 ± 0.2205 | 0.6126 ± 0.1414 |
| MID_RS1 | RF | 10 | 0.6476 ± 0.0938 | 0.4564 ± 0.0537 | 0.3836 ± 0.0442 | 0.7234 ± 0.0745 |
| MID_RS1 | LOGREG | 10 | 0.6503 ± 0.0813 | 0.4566 ± 0.0526 | 0.3730 ± 0.0601 | 0.5763 ± 0.0631 |
| GK_RS1_2 | XGB | 8 | 0.6542 ± 0.1450 | 0.5498 ± 0.1275 | 0.3991 ± 0.1162 | 0.6099 ± 0.0457 |

*Source: `e18_freeze/results/tables/TABLE_C_cv_performance.csv` (64 rows). Complete table in Appendix A.3.*

Three observations: **every one of the ten strongest cells is an RS1–5 cell**, while **all ten of the weakest are GK or MID cells — six of them at RS1 and the other four GK at RS1–2**; GK standard deviations at the short horizons are enormous (up to ±0.2129 on 8 folds of 108 players), so GK short-horizon point estimates must be reported with their SD; and macro F1 is far lower than macro ROC AUC everywhere, which is the expected signature of a 3.5% minority class under threshold-based metrics.

### 12.2 Sealed-TEST performance — macro, all 64 cells

**This is the single evaluation on the 421 held-out players.** Complete; the per-class breakdown is Appendix A.4.

| dataset_id | Algorithm | Macro ROC AUC | Macro AP | Macro F1 | Macro Precision | Macro Recall |
|---|---|---:|---:|---:|---:|---:|
| GK_RS1 | LOGREG | 0.5291 | 0.4108 | 0.3611 | 0.3766 | 0.3651 |
| GK_RS1 | **RF** | **0.7438** | **0.5944** | 0.5409 | 0.5500 | 0.5397 |
| GK_RS1 | XGB | 0.7127 | 0.5010 | 0.5137 | 0.5000 | 0.5397 |
| GK_RS1 | MLP | 0.6770 | 0.4538 | 0.2698 | 0.2698 | 0.2698 |
| GK_RS1_2 | LOGREG | 0.5984 | 0.4442 | 0.3725 | 0.3708 | 0.3836 |
| GK_RS1_2 | **RF** | **0.7318** | **0.5487** | 0.3846 | 0.3873 | 0.3915 |
| GK_RS1_2 | XGB | 0.7291 | 0.5349 | 0.4813 | 0.4975 | 0.5423 |
| GK_RS1_2 | MLP | 0.6195 | 0.4240 | 0.4021 | 0.4021 | 0.4021 |
| GK_RS1_3 | LOGREG | 0.6527 | 0.4755 | 0.4994 | 0.4886 | 0.5397 |
| GK_RS1_3 | **RF** | **0.7950** | **0.6146** | 0.3144 | 0.3056 | 0.3254 |
| GK_RS1_3 | XGB | 0.7910 | 0.6061 | 0.5412 | 0.5278 | 0.5688 |
| GK_RS1_3 | MLP | 0.7347 | 0.5177 | 0.5650 | 0.5556 | 0.5873 |
| GK_RS1_5 | LOGREG | 0.8162 | 0.5741 | 0.6052 | 0.5903 | 0.6349 |
| GK_RS1_5 | **RF** | **0.9257** | **0.7568** | **0.8024** | 0.7778 | 0.8862 |
| GK_RS1_5 | XGB | 0.8659 | 0.6257 | 0.4476 | 0.4566 | 0.4392 |
| GK_RS1_5 | MLP | 0.7839 | 0.5425 | 0.5415 | 0.5481 | 0.5979 |
| DEF_RS1 | LOGREG | 0.7569 | 0.4432 | 0.3975 | 0.4062 | 0.4791 |
| DEF_RS1 | RF | 0.7542 | 0.4301 | 0.3762 | 0.3680 | 0.3868 |
| DEF_RS1 | **XGB** | **0.7571** | **0.4444** | 0.4217 | 0.4179 | 0.4321 |
| DEF_RS1 | MLP | 0.7499 | 0.4436 | 0.4487 | 0.4580 | 0.4585 |
| DEF_RS1_2 | LOGREG | 0.6907 | 0.4244 | 0.3360 | 0.3636 | 0.3382 |
| DEF_RS1_2 | **RF** | **0.7404** | 0.4178 | 0.3904 | 0.3847 | 0.4211 |
| DEF_RS1_2 | XGB | 0.7031 | 0.4049 | 0.3657 | 0.3724 | 0.3641 |
| DEF_RS1_2 | **MLP** | 0.7332 | **0.4617** | 0.4205 | 0.4223 | 0.4193 |
| DEF_RS1_3 | LOGREG | 0.7838 | 0.4648 | 0.4591 | 0.4440 | 0.6331 |
| DEF_RS1_3 | **RF** | **0.8218** | 0.4943 | 0.3936 | 0.3883 | 0.3992 |
| DEF_RS1_3 | XGB | 0.8025 | 0.4673 | 0.3874 | 0.3902 | 0.3857 |
| DEF_RS1_3 | **MLP** | 0.8159 | **0.5133** | 0.4685 | 0.4630 | 0.4886 |
| DEF_RS1_5 | LOGREG | 0.8064 | 0.4526 | 0.4262 | 0.4180 | 0.5266 |
| DEF_RS1_5 | **RF** | **0.8575** | **0.5456** | 0.4787 | 0.4810 | 0.4776 |
| DEF_RS1_5 | XGB | 0.8411 | 0.5096 | 0.4249 | 0.4278 | 0.4227 |
| DEF_RS1_5 | MLP | 0.8088 | 0.4477 | 0.4283 | 0.4197 | 0.4550 |
| MID_RS1 | LOGREG | 0.6848 | 0.4007 | 0.3793 | 0.4055 | 0.3975 |
| MID_RS1 | RF | 0.6772 | 0.4063 | 0.3146 | 0.3089 | 0.3253 |
| MID_RS1 | XGB | 0.6937 | 0.4297 | 0.3404 | 0.3486 | 0.3429 |
| MID_RS1 | **MLP** | **0.7209** | **0.4401** | 0.3939 | 0.3938 | 0.3947 |
| MID_RS1_2 | LOGREG | 0.7431 | 0.4513 | 0.4100 | 0.4024 | 0.5085 |
| MID_RS1_2 | RF | 0.7337 | 0.5006 | 0.4124 | 0.4065 | 0.4685 |
| MID_RS1_2 | **XGB** | **0.8011** | **0.5624** | 0.4953 | 0.5225 | 0.4805 |
| MID_RS1_2 | MLP | 0.7619 | 0.4861 | 0.4366 | 0.4516 | 0.4340 |
| MID_RS1_3 | LOGREG | 0.7675 | 0.4995 | 0.4588 | 0.4788 | 0.4952 |
| MID_RS1_3 | RF | 0.7734 | 0.4486 | 0.3964 | 0.3992 | 0.3984 |
| MID_RS1_3 | XGB | 0.8069 | 0.4888 | 0.4490 | 0.4448 | 0.4534 |
| MID_RS1_3 | **MLP** | **0.8199** | **0.5411** | 0.4962 | 0.5177 | 0.4952 |
| MID_RS1_5 | LOGREG | 0.8864 | 0.5841 | **0.6088** | 0.5871 | 0.7393 |
| MID_RS1_5 | **RF** | **0.9012** | **0.6001** | 0.5046 | 0.4902 | 0.5219 |
| MID_RS1_5 | XGB | 0.8817 | 0.5752 | 0.5208 | 0.5189 | 0.5230 |
| MID_RS1_5 | MLP | 0.8345 | 0.5079 | 0.4581 | 0.4752 | 0.4444 |
| FWD_RS1 | **LOGREG** | **0.7931** | **0.6274** | 0.4860 | 0.4579 | 0.6787 |
| FWD_RS1 | RF | 0.7424 | 0.5549 | 0.6139 | 0.6125 | 0.6351 |
| FWD_RS1 | XGB | 0.7330 | 0.4884 | 0.5739 | 0.5513 | 0.6216 |
| FWD_RS1 | MLP | 0.7534 | 0.5812 | 0.5197 | 0.4994 | 0.5854 |
| FWD_RS1_2 | **LOGREG** | 0.7609 | **0.6090** | 0.5606 | 0.5240 | 0.6590 |
| FWD_RS1_2 | **RF** | **0.7988** | 0.5582 | 0.4215 | 0.4133 | 0.4304 |
| FWD_RS1_2 | XGB | 0.7438 | 0.5047 | 0.4092 | 0.4046 | 0.4308 |
| FWD_RS1_2 | MLP | 0.7394 | 0.4584 | 0.4277 | 0.4195 | 0.4440 |
| FWD_RS1_3 | LOGREG | 0.8093 | 0.6523 | 0.5879 | 0.5558 | 0.6546 |
| FWD_RS1_3 | **RF** | **0.8628** | 0.6279 | 0.6750 | 0.7098 | 0.6484 |
| FWD_RS1_3 | **XGB** | 0.8451 | **0.6554** | 0.6736 | 0.6996 | 0.6533 |
| FWD_RS1_3 | MLP | 0.7932 | 0.4963 | 0.4440 | 0.4322 | 0.4575 |
| FWD_RS1_5 | LOGREG | 0.8073 | 0.5712 | 0.6515 | 0.6140 | 0.7148 |
| FWD_RS1_5 | **RF** | **0.9071** | 0.8160 | 0.7613 | 0.7312 | 0.8023 |
| FWD_RS1_5 | **XGB** | 0.9009 | **0.8374** | 0.6723 | 0.6922 | 0.6612 |
| FWD_RS1_5 | MLP | 0.8182 | 0.6092 | 0.6749 | 0.6717 | 0.6797 |

*Source: `e18_freeze/results/tables/TABLE_D_test_performance.csv` (256 rows = 64 cells x {Regular, Elite, Superstar, macro}). Bold marks the within-dataset leader on each co-primary metric.*

**Range of sealed-TEST macro ROC AUC: 0.5291 (GK_RS1 LOGREG) to 0.9257 (GK_RS1_5 RF).** The best macro average precision in the study is 0.8374 (FWD_RS1_5 XGB).

### 12.3 Per-class performance — what the macro numbers hide

The complete per-class table is **Appendix A.4**. Four patterns that must reach the manuscript:

**(a) Regular is predicted well everywhere; Superstar is not.** At the strongest cell, GK_RS1_5 RF: Regular precision 1.000 / recall 0.944 / F1 0.971 / ROC AUC 0.982, Elite 0.833 / 0.714 / 0.769 / 0.836, Superstar 0.500 / 1.000 / 0.667 / 0.960 — on **2** held-out goalkeeping Superstars.

**(b) Many cells have Superstar F1 = 0.000** despite a respectable Superstar ROC AUC. Examples: DEF_RS1_5 RF has Superstar ROC AUC **0.9670** and AP 0.3254 but F1 **0.000**; MID_RS1_5 RF has Superstar ROC AUC 0.9048 and F1 0.000; GK_RS1_3 RF has Superstar ROC AUC 0.9600 and F1 0.000. **The ranking is informative while the `argmax` decision rule never selects the class.** With 4–5 Superstars in a 160-player held-out cohort, the top posterior is almost always Regular or Elite. This is the single most important interpretive point in §12 and belongs in the manuscript alongside the explicit note that **no decision-threshold search was performed** (§23.1).

**(c) The best Superstar discrimination in the study is in forwards.** FWD_RS1_5 XGB: Superstar ROC AUC **0.9958**, AP **0.9267**, precision 0.750, recall 0.600 on 5 held-out Superstars. FWD_RS1_5 RF: 0.9771 / 0.8625 / 0.667 / 0.800. FWD_RS1_5 MLP reaches Superstar F1 **0.8000** (0.800 / 0.800). FWD_RS1 LOGREG achieves Superstar **recall 1.000** at precision 0.231 and ROC AUC 0.9719 — it flags all three held-out Superstars at the cost of ten false positives.

**(d) Elite is the hardest class in the middle.** Elite F1 is frequently in the 0.20–0.40 band even where macro ROC AUC exceeds 0.80 (DEF_RS1_5 RF Elite F1 0.500; DEF_RS1_2 LOGREG Elite F1 0.239; MID_RS1 RF Elite F1 0.105). Elite sits between a large well-modelled majority and a tiny extreme class, and is the class the misclassification analysis of §21 finds most often confused in both directions.

### 12.4 Confidence intervals

**No confidence intervals were computed for the sealed-TEST metrics**, and none may be reported. The dispersion evidence that exists is: the **cross-validation standard deviations** across outer folds (§12.1 and Appendix A.3), and the Friedman/Nemenyi inferential comparison of algorithms on those folds (§22). Reporting a bootstrap interval on the single TEST evaluation would be a new analysis of sealed data, which the protocol forbids.

---

## 13. The 16 final RAW tasks

Each of the 16 datasets has four final models — one per algorithm, all reported. This section gives, for every task, the selected configuration, its CV evidence and its sealed-TEST evidence, so the manuscript's model table can be written directly from here.

### 13.1 All 64 final configurations

`imbalance` is the winning arm; `inner score` is the macro ROC AUC OvR on the final inner validation split; `tied` is `n_tied_at_top`.

| dataset_id | Algo | config_id | imbalance | inner score | hyperparameters | n_sel | n_train | tied | SMOTE k |
|---|---|---|---|---:|---|---:|---:|---:|---:|
| GK_RS1 | LOGREG | LOGREG:00007 | weight | 0.5749 | `C=10` | 17 | 108 | 1 | 4 |
| GK_RS1 | RF | RF:00137 | weight | 0.4557 | `max_depth=10, max_leaf_nodes=10, min_samples_leaf=5, min_samples_split=10, n_estimators=100` | 17 | 108 | **48** | 4 |
| GK_RS1 | XGB | XGB:00119 | weight | 0.6672 | `learning_rate=0.01, max_depth=6, n_estimators=200, subsample=1.0` | 17 | 108 | 1 | 4 |
| GK_RS1 | MLP | MLP:00054 | smote | 0.6482 | `activation=tanh, batch_size=16, hidden_layers=[300,128], epochs=100` | 17 | 108 | 1 | 4 |
| GK_RS1_2 | LOGREG | LOGREG:00007 | weight | 0.7124 | `C=10` | 22 | 108 | 1 | 4 |
| GK_RS1_2 | RF | RF:01289 | weight | 0.5336 | `max_depth=10, max_leaf_nodes=10, min_samples_leaf=5, min_samples_split=10, n_estimators=500` | 22 | 108 | **48** | 4 |
| GK_RS1_2 | XGB | XGB:00118 | smote | 0.6092 | `learning_rate=0.01, max_depth=6, n_estimators=200, subsample=1.0` | 22 | 108 | 1 | 4 |
| GK_RS1_2 | MLP | MLP:00045 | weight | 0.8266 | `activation=tanh, batch_size=32, hidden_layers=[128,64], epochs=100` | 22 | 108 | 1 | 4 |
| GK_RS1_3 | LOGREG | LOGREG:00005 | weight | 0.7678 | `C=1` | 23 | 108 | 1 | 4 |
| GK_RS1_3 | RF | RF:01251 | weight | 0.7513 | `max_depth=10, max_leaf_nodes=20, min_samples_leaf=1, min_samples_split=5, n_estimators=500` | 23 | 108 | 12 | 4 |
| GK_RS1_3 | XGB | XGB:00092 | smote | 0.7476 | `learning_rate=0.4, max_depth=6, n_estimators=100, subsample=0.9` | 23 | 108 | 5 | 4 |
| GK_RS1_3 | MLP | MLP:00061 | weight | 0.8718 | `activation=relu, batch_size=16, hidden_layers=[300,128,64], epochs=100` | 23 | 108 | 1 | 4 |
| GK_RS1_5 | LOGREG | LOGREG:00007 | weight | 0.7878 | `C=10` | 25 | 108 | 1 | 4 |
| GK_RS1_5 | RF | RF:00394 | smote | 0.8462 | `max_depth=10, max_leaf_nodes=20, min_samples_leaf=2, min_samples_split=5, n_estimators=200` | 25 | 108 | 4 | 4 |
| GK_RS1_5 | XGB | XGB:00400 | smote | 0.8939 | `learning_rate=0.01, max_depth=5, n_estimators=500, subsample=1.0` | 25 | 108 | 1 | 4 |
| GK_RS1_5 | MLP | MLP:00047 | weight | 0.7974 | `activation=tanh, batch_size=64, hidden_layers=[128,64], epochs=100` | 25 | 108 | 1 | 4 |
| DEF_RS1 | LOGREG | LOGREG:00000 | smote | 0.7615 | `C=0.01` | 26 | 635 | 1 | 5 |
| DEF_RS1 | RF | RF:00101 | weight | 0.7883 | `max_depth=10, max_leaf_nodes=25, min_samples_leaf=1, min_samples_split=5, n_estimators=100` | 26 | 635 | 1 | 5 |
| DEF_RS1 | XGB | XGB:00052 | smote | 0.8515 | `learning_rate=0.3, max_depth=3, n_estimators=100, subsample=1.0` | 26 | 635 | 1 | 5 |
| DEF_RS1 | MLP | MLP:00048 | smote | 0.8096 | `activation=relu, batch_size=16, hidden_layers=[300,128], epochs=100` | 26 | 635 | 1 | 5 |
| DEF_RS1_2 | LOGREG | LOGREG:00000 | smote | 0.7840 | `C=0.01` | 30 | 642 | 1 | 5 |
| DEF_RS1_2 | RF | RF:00129 | weight | 0.8531 | `max_depth=10, max_leaf_nodes=10, min_samples_leaf=2, min_samples_split=10, n_estimators=100` | 30 | 642 | 4 | 5 |
| DEF_RS1_2 | XGB | XGB:00085 | weight | 0.8164 | `learning_rate=0.4, max_depth=5, n_estimators=100, subsample=0.8` | 30 | 642 | 1 | 5 |
| DEF_RS1_2 | MLP | MLP:00043 | weight | 0.8035 | `activation=tanh, batch_size=16, hidden_layers=[128,64], epochs=100` | 30 | 642 | 1 | 5 |
| DEF_RS1_3 | LOGREG | LOGREG:00001 | weight | 0.8319 | `C=0.01` | 36 | 640 | 1 | 5 |
| DEF_RS1_3 | RF | RF:00375 | weight | 0.8640 | `max_depth=10, max_leaf_nodes=30, min_samples_leaf=2, min_samples_split=2, n_estimators=200` | 36 | 640 | 1 | 5 |
| DEF_RS1_3 | XGB | XGB:00439 | weight | 0.8881 | `learning_rate=0.3, max_depth=4, n_estimators=500, subsample=0.8` | 36 | 640 | 1 | 5 |
| DEF_RS1_3 | MLP | MLP:00043 | weight | 0.8215 | `activation=tanh, batch_size=16, hidden_layers=[128,64], epochs=100` | 36 | 640 | 1 | 5 |
| DEF_RS1_5 | LOGREG | LOGREG:00001 | weight | 0.8821 | `C=0.01` | 39 | 649 | 1 | 5 |
| DEF_RS1_5 | RF | RF:00391 | weight | 0.9019 | `max_depth=10, max_leaf_nodes=30, min_samples_leaf=1, min_samples_split=5, n_estimators=200` | 39 | 649 | 1 | 5 |
| DEF_RS1_5 | XGB | XGB:00045 | weight | 0.9051 | `learning_rate=0.1, max_depth=6, n_estimators=100, subsample=0.9` | 39 | 649 | 1 | 5 |
| DEF_RS1_5 | MLP | MLP:00021 | weight | 0.8774 | `activation=tanh, batch_size=32, hidden_layers=[128], epochs=100` | 39 | 649 | 1 | 5 |
| MID_RS1 | LOGREG | LOGREG:00007 | weight | 0.6442 | `C=10` | 23 | 545 | 1 | 5 |
| MID_RS1 | RF | RF:00463 | weight | 0.6734 | `max_depth=20, max_leaf_nodes=30, min_samples_leaf=1, min_samples_split=5, n_estimators=200` | 23 | 545 | 3 | 5 |
| MID_RS1 | XGB | XGB:00094 | smote | 0.7160 | `learning_rate=0.4, max_depth=6, n_estimators=100, subsample=1.0` | 23 | 545 | 1 | 5 |
| MID_RS1 | MLP | MLP:00055 | weight | 0.6655 | `activation=tanh, batch_size=16, hidden_layers=[300,128], epochs=100` | 23 | 545 | 1 | 5 |
| MID_RS1_2 | LOGREG | LOGREG:00001 | weight | 0.7507 | `C=0.01` | 35 | 532 | 1 | 5 |
| MID_RS1_2 | RF | RF:00704 | smote | 0.7510 | `max_depth=10, max_leaf_nodes=10, min_samples_leaf=2, min_samples_split=10, n_estimators=300` | 35 | 532 | 8 | 5 |
| MID_RS1_2 | XGB | XGB:00083 | weight | 0.7762 | `learning_rate=0.4, max_depth=4, n_estimators=100, subsample=1.0` | 35 | 532 | 1 | 5 |
| MID_RS1_2 | MLP | MLP:00039 | weight | 0.7429 | `activation=relu, batch_size=32, hidden_layers=[128,64], epochs=100` | 35 | 532 | 1 | 5 |
| MID_RS1_3 | LOGREG | LOGREG:00000 | smote | 0.7989 | `C=0.01` | 38 | 528 | 1 | 5 |
| MID_RS1_3 | RF | RF:00135 | weight | 0.8461 | `max_depth=10, max_leaf_nodes=30, min_samples_leaf=2, min_samples_split=10, n_estimators=100` | 38 | 528 | 1 | 5 |
| MID_RS1_3 | XGB | XGB:00405 | weight | 0.8428 | `learning_rate=0.01, max_depth=6, n_estimators=500, subsample=0.9` | 38 | 528 | 1 | 5 |
| MID_RS1_3 | MLP | MLP:00031 | weight | 0.7574 | `activation=tanh, batch_size=16, hidden_layers=[300], epochs=100` | 38 | 528 | 1 | 5 |
| MID_RS1_5 | LOGREG | LOGREG:00001 | weight | 0.8891 | `C=0.01` | 38 | 525 | 1 | 5 |
| MID_RS1_5 | RF | RF:01347 | weight | 0.9190 | `max_depth=20, max_leaf_nodes=20, min_samples_leaf=1, min_samples_split=10, n_estimators=500` | 38 | 525 | 3 | 5 |
| MID_RS1_5 | XGB | XGB:00057 | weight | 0.9131 | `learning_rate=0.3, max_depth=4, n_estimators=100, subsample=0.9` | 38 | 525 | 1 | 5 |
| MID_RS1_5 | MLP | MLP:00000 | smote | 0.9057 | `activation=relu, batch_size=16, hidden_layers=[64], epochs=100` | 38 | 525 | 1 | 5 |
| FWD_RS1 | LOGREG | LOGREG:00001 | weight | 0.7373 | `C=0.01` | 29 | 392 | 1 | 5 |
| FWD_RS1 | RF | RF:01238 | smote | 0.7937 | `max_depth=10, max_leaf_nodes=30, min_samples_leaf=2, min_samples_split=2, n_estimators=500` | 29 | 392 | 1 | 5 |
| FWD_RS1 | XGB | XGB:00392 | smote | 0.8098 | `learning_rate=0.01, max_depth=4, n_estimators=500, subsample=0.9` | 29 | 392 | 1 | 5 |
| FWD_RS1 | MLP | MLP:00067 | weight | 0.7480 | `activation=tanh, batch_size=16, hidden_layers=[300,128,64], epochs=100` | 29 | 392 | 1 | 5 |
| FWD_RS1_2 | LOGREG | LOGREG:00000 | smote | 0.7793 | `C=0.01` | 33 | 398 | 1 | 5 |
| FWD_RS1_2 | RF | RF:00655 | weight | 0.7609 | `max_depth=10, max_leaf_nodes=30, min_samples_leaf=1, min_samples_split=2, n_estimators=300` | 33 | 398 | 1 | 5 |
| FWD_RS1_2 | XGB | XGB:00002 | smote | 0.7651 | `learning_rate=0.01, max_depth=3, n_estimators=100, subsample=0.9` | 33 | 398 | 1 | 5 |
| FWD_RS1_2 | MLP | MLP:00030 | smote | 0.7474 | `activation=tanh, batch_size=16, hidden_layers=[300], epochs=100` | 33 | 398 | 1 | 5 |
| FWD_RS1_3 | LOGREG | LOGREG:00001 | weight | 0.8184 | `C=0.01` | 35 | 404 | 1 | 5 |
| FWD_RS1_3 | RF | RF:00503 | weight | 0.8712 | `max_depth=20, max_leaf_nodes=30, min_samples_leaf=5, min_samples_split=10, n_estimators=200` | 35 | 404 | 9 | 5 |
| FWD_RS1_3 | XGB | XGB:00025 | weight | 0.8431 | `learning_rate=0.1, max_depth=3, n_estimators=100, subsample=0.8` | 35 | 404 | 1 | 5 |
| FWD_RS1_3 | MLP | MLP:00011 | weight | 0.8124 | `activation=tanh, batch_size=64, hidden_layers=[64], epochs=100` | 35 | 404 | 1 | 5 |
| FWD_RS1_5 | LOGREG | LOGREG:00006 | smote | 0.8392 | `C=10` | 35 | 398 | 1 | 5 |
| FWD_RS1_5 | RF | RF:00942 | smote | 0.8876 | `max_depth=10, max_leaf_nodes=30, min_samples_leaf=1, min_samples_split=2, n_estimators=400` | 35 | 398 | 1 | 5 |
| FWD_RS1_5 | XGB | XGB:00388 | smote | 0.8870 | `learning_rate=0.01, max_depth=3, n_estimators=500, subsample=1.0` | 35 | 398 | 1 | 5 |
| FWD_RS1_5 | MLP | MLP:00054 | smote | 0.8489 | `activation=tanh, batch_size=16, hidden_layers=[300,128], epochs=100` | 35 | 398 | 1 | 5 |

*Source: `e18_freeze/results/configurations/final_configurations.csv`.*

Patterns worth a sentence in the manuscript: the **weighting arm won 42 of 64** final configurations and SMOTE 22, so neither arm dominates and the decision to tune it was not cosmetic; **`max_depth = 10` won in 13 of 16 RF cells** (the other three chose 20) and `max_leaf_nodes` is always at or below 30, i.e. the search consistently chose shallow, heavily constrained forests on these sample sizes; `C = 0.01` won in **10 of 16** LogReg cells (strong regularisation) while GK — the smallest cohort — went the other way with `C = 10` in three of four horizons; and the MLP search used **all six architectures** across the 16 cells, including the single-layer `[64]` (MID_RS1_5, FWD_RS1_3) and the three-layer `[300,128,64]` (GK_RS1_3, FWD_RS1).

### 13.2 Per-task leader table — CV versus TEST, and where they disagree

"CV best" is the algorithm with the highest cross-validated macro ROC AUC; "TEST best" the highest sealed-TEST macro ROC AUC and macro AP.

| dataset_id | CV best (macro ROC AUC) | TEST best — ROC AUC | TEST best — AP | Co-primary agree? | CV→TEST leader changes? |
|---|---|---|---|:-:|:-:|
| GK_RS1 | LOGREG 0.6005 | **RF 0.7438** | **RF 0.5944** | yes | **yes** |
| GK_RS1_2 | XGB 0.6542 | **RF 0.7318** | **RF 0.5487** | yes | **yes** |
| GK_RS1_3 | MLP 0.7562 | **RF 0.7950** | **RF 0.6146** | yes | **yes** |
| GK_RS1_5 | XGB 0.8920 | **RF 0.9257** | **RF 0.7568** | yes | **yes** |
| DEF_RS1 | LOGREG 0.7338 | **XGB 0.7571** | **XGB 0.4444** | yes | **yes** |
| DEF_RS1_2 | XGB 0.8170 | **RF 0.7404** | MLP 0.4617 | no | **yes** |
| DEF_RS1_3 | RF 0.8272 | **RF 0.8218** | MLP 0.5133 | no | no |
| DEF_RS1_5 | RF 0.8815 | **RF 0.8575** | **RF 0.5456** | yes | no |
| MID_RS1 | XGB 0.6832 | **MLP 0.7209** | **MLP 0.4401** | yes | **yes** |
| MID_RS1_2 | RF 0.7905 | **XGB 0.8011** | **XGB 0.5624** | yes | **yes** |
| MID_RS1_3 | RF 0.8173 | **MLP 0.8199** | **MLP 0.5411** | yes | **yes** |
| MID_RS1_5 | XGB 0.8989 | **RF 0.9012** | **RF 0.6001** | yes | **yes** |
| FWD_RS1 | RF 0.7404 | **LOGREG 0.7931** | **LOGREG 0.6274** | yes | **yes** |
| FWD_RS1_2 | XGB 0.7521 | **RF 0.7988** | LOGREG 0.6090 | no | **yes** |
| FWD_RS1_3 | RF 0.8280 | **RF 0.8628** | XGB 0.6554 | no | no |
| FWD_RS1_5 | RF 0.8754 | **RF 0.9071** | XGB 0.8374 | no | no |

**Three findings from this table.**

1. **The CV leader and the TEST leader differ in 11 of 16 datasets.** This is expected at these sample sizes and is exactly why no algorithm-selection step exists: had the study picked a single algorithm per cell from CV, it would have picked a different one from the TEST-optimal in two thirds of cells. Reported honestly, it is evidence about the **instability of algorithm ranking**, not about any algorithm being better.
2. **The two co-primary metrics agree on the TEST leader in 11 of 16 datasets.** Where they disagree, **both are reported and neither is promoted** (§15.2).
3. **No "winner" claim is made.** Every cell publishes all four algorithms in §12.2.

---

## 14. Results by prediction horizon

E11 pools the 16 per-cell TEST evaluations into four horizon-level results, one per horizon, under routes 13.2.1–13.2.3. **It pools the same 421 held-out players at every horizon**, so the four horizon results are directly comparable.

### 14.1 Integrity of the pooling, verified before any number was read

Four assertion families were run per horizon x algorithm (**64 assertions, 0 failures**): ASSERT 10-A player ids unique; 10-B the pooled id set equals the manifest TEST set exactly; 10-C the row count equals the unique TEST player count; 10-D the pooled class totals equal the manifest totals. Every horizon pooled to exactly **421 players with 332 / 74 / 15**.

The cross-position guard ran **first**, including a synthetic refusal test (§11.4). **No undefined metric occurred anywhere**: every (position, class) component had at least one positive and one negative case, and the undefined-metric register was written as an **empty** file rather than omitted.

### 14.2 Overall horizon performance — the complete 16-row result

> **NORMALIZED identities for this table (Appendix E.5, E11 block).** Columns
> left to right: position-stratified macro ROC AUC = `macro_roc_auc_strat`
> (**E11-05**, route 13.2.2, **co-primary**); position-stratified macro AP =
> `macro_average_precision_strat` (**E11-06**, 13.2.3, **co-primary**); AP
> no-skill baseline = `macro_average_precision_baseline_strat` (**E11-07**,
> 13.2.3, mandatory companion); pooled macro F1 = `pooled_f1` (**E11-03**,
> 13.2.1, secondary); pooled accuracy = `pooled_accuracy` (**E11-04**,
> 13.2.1). All five are **exact semantic equivalences** — the RAW names are
> retained here; the values are RAW results and are not comparable to
> NORMALIZED values except through E19.

| Horizon | Algorithm | Position-stratified macro ROC AUC (13.2.2) | Position-stratified macro AP (13.2.3) | AP no-skill baseline | Pooled macro F1 (13.2.1) | Pooled accuracy (13.2.1) |
|---|---|---:|---:|---:|---:|---:|
| RS1 | LOGREG | 0.730724 | 0.466801 | 0.337346 | 0.407690 | 0.627078 |
| RS1 | RF | 0.721048 | 0.472207 | 0.337346 | 0.466455 | 0.741093 |
| RS1 | XGB | 0.726179 | 0.457472 | 0.337346 | 0.450913 | 0.743468 |
| RS1 | **MLP** | **0.736243** | **0.472666** | 0.337346 | 0.437043 | 0.731591 |
| RS1_2 | LOGREG | 0.723583 | 0.486562 | 0.337388 | 0.417557 | 0.631829 |
| RS1_2 | **RF** | **0.750747** | **0.498148** | 0.337388 | 0.423799 | 0.695962 |
| RS1_2 | XGB | 0.746066 | 0.496586 | 0.337388 | 0.450461 | 0.748219 |
| RS1_2 | MLP | 0.744862 | 0.469898 | 0.337388 | 0.427506 | 0.729216 |
| RS1_3 | LOGREG | 0.782923 | 0.538493 | 0.339112 | 0.486817 | 0.691211 |
| RS1_3 | **RF** | **0.816133** | 0.541502 | 0.339112 | 0.504114 | 0.776722 |
| RS1_3 | **XGB** | 0.813817 | **0.553644** | 0.339112 | 0.530229 | 0.783848 |
| RS1_3 | MLP | 0.808483 | 0.520247 | 0.339112 | 0.490073 | 0.781473 |
| RS1_5 | LOGREG | 0.834015 | 0.547868 | 0.339417 | 0.553782 | 0.741093 |
| RS1_5 | **RF** | **0.886946** | **0.676004** | 0.339417 | **0.669301** | **0.850356** |
| RS1_5 | XGB | 0.871533 | 0.648492 | 0.339417 | 0.546319 | 0.817102 |
| RS1_5 | MLP | 0.821352 | 0.533413 | 0.339417 | 0.517280 | 0.760095 |

*Source: `e18_freeze/results/tables/TABLE_D2_overall_horizon_performance.csv`. Pooled macro precision/recall are in the same artefact (e.g. RS1_5 RF 0.701496 / 0.651269).*

**Mean position-stratified macro ROC AUC over the four algorithms:**

```
RS1    0.7285
RS1_2  0.7413    (+0.0128)
RS1_3  0.8053    (+0.0640)
RS1_5  0.8535    (+0.0482)
```

**Best per horizon:** RS1 → MLP on both metrics (0.7362 / 0.4727); RS1_2 → RF on both (0.7507 / 0.4981); RS1_3 → RF on ROC AUC (0.8161) and XGB on AP (0.5536); RS1_5 → RF on both (0.8869 / 0.6760).

**The AP baseline is essential context.** The positives-weighted no-skill baseline sits at 0.337–0.339 at every horizon, so RS1's macro AP of about 0.47 is roughly 1.4x no-skill while RS1_5's 0.676 is about 2.0x. Average precision must never be reported without this baseline.

### 14.3 Easiest and hardest horizon

| | Horizon | Evidence |
|---|---|---|
| **Easiest / most informative** | **RS1_5** | highest on both co-primary metrics for every algorithm; best single value 0.886946 ROC AUC / 0.676004 AP (RF); best pooled accuracy 0.850356 and pooled macro F1 0.669301 |
| **Hardest / least informative** | **RS1** | lowest mean stratified ROC AUC (0.7285); its best algorithm (MLP, 0.7362) is below RS1_2's worst-but-one; macro AP barely above 1.4x the no-skill baseline |

**RS1_2 is the one genuinely ambiguous step.** Relative to RS1 it improves ROC AUC for RF (+0.0297), XGB (+0.0199) and MLP (+0.0086) but **decreases** it for LOGREG (−0.0071); and it decreases AP for MLP (−0.0028). Those are the only two negative overall contrasts in the whole of H1 (§16.2), both at the shortest step, both under 0.01 in magnitude.

### 14.4 Monotonicity

**Overall series:** monotonic non-decreasing in **6 of 8** (4 algorithms x 2 co-primary metrics). The two exceptions are LOGREG ROC AUC (the RS1→RS1_2 dip) and MLP AP (the same step).

**Per-position series:** monotonic non-decreasing in **13 of 32** series. Monotonicity is reported as a **description, never as a filter or a verdict input** — a non-monotone series with a large positive full-span gain is still evidence of improvement.

### 14.5 Position-specific horizon patterns

Per-position sealed-TEST values are route-13.1 single-dataset metrics (the §12.2 table read by position). Direction counts are from the 24 per-position contrasts available to each position (2 co-primary metrics x 4 algorithms x 3 contrasts):

| Position | Positive contrasts | Character of the horizon effect |
|---|---:|---|
| **MID** | **24 / 24** | the cleanest H1 result in the study: every algorithm, both metrics, every contrast improves. Largest single gain RF ROC AUC +0.2240 |
| **GK** | 20 / 24 | strong but noisy. LOGREG ROC AUC gains **+0.2871** across the full span — the largest single contrast in the study — while RF and MLP dip at RS1→RS1_2 |
| **FWD** | 18 / 24 | strong on ROC AUC (10/12) and mixed on AP (8/12). XGB AP gains **+0.3490** full-span, the largest AP gain anywhere; LOGREG AP **falls** −0.0562 full-span and MLP AP is negative at the two shorter contrasts |
| **DEF** | 17 / 24 | weakest and most structured. **Every algorithm is negative at the RS1→RS1_2 step on ROC AUC** (LOGREG −0.0662, XGB −0.0540, RF −0.0138, MLP −0.0167), then recovers. Full-span gains are the smallest of the four positions (+0.0495 to +0.1033 ROC AUC; LOGREG AP only +0.0094) |

The complete 32-series delta table is **Appendix A.5**.

### 14.6 Does a longer observation window improve classification?

**Yes, substantially, with two qualifications that must be stated.**

The supporting evidence: the full-span RS1→RS1_5 contrast is **positive for all four algorithms on both co-primary metrics**, with gains of **+0.085 to +0.166** on stratified ROC AUC and **+0.061 to +0.204** on stratified AP; **11 of 12** overall contrasts are positive on each metric; mean stratified ROC AUC rises 0.7285 → 0.8535; and the univariate ANOVA screen (§8.5), computed **before any model was fitted**, shows the same direction (F_max rising from 5.75 to 44.70 in GK, 35.3 to 112.9 in DEF, 29.7 to 128.2 in MID, 33.3 to 102.0 in FWD).

**Qualification 1 — it is not uniformly incremental.** The RS1→RS1_2 step is where the exceptions live. In DEF it is negative on ROC AUC for all four algorithms. The gain is concentrated at RS1_3 and RS1_5.

**Qualification 2 — the gain is not decomposed into mechanisms, and H1 does not require it to be.** A longer window supplies more performance observations, richer context, and developmental information that is either newly observable or more reliably estimated. **Each of those is part of the informational benefit of having more early-career history, which is exactly what H1 concerns**, so the absence of a mechanism decomposition does not make the H1 conclusion ambiguous. Distinguishing the relative contribution of each channel would require an ablation, which was excluded by design (§1.6).

One boundary is worth stating precisely. Trend features do not exist at RS1 but **do** exist at RS1–2, RS1–3 and RS1–5 (§4.10). **The continued gains across RS1_2 → RS1_3 → RS1_5 therefore cannot be attributed to the initial appearance of trend features**, since trends are already present at all three. The manuscript should say "a longer available early-career history improves classification within this design" and should not attribute the improvement to any single feature type.

**What cannot be inferred.** The horizon axis varies **how much early-career history is available**, and with it the forecast origin, against a **fixed target definition and nominal outcome window** (§3.2). These results therefore say nothing about predicting a *different* or *later* outcome window, they establish no causal mechanism, and they do not license a claim about a model deployed outside the RS1–RS5 observation range studied here.

---

## 15. Results by algorithm

E12 compares the four algorithms on the sealed-TEST results already frozen in §12.2, on both co-primary metrics, per dataset (route 13.1) and per overall horizon (routes 13.2.2 / 13.2.3).

### 15.1 Leadership counts

| Algorithm | Leads macro ROC AUC (of 16 datasets) | Leads macro AP (of 16) | Leads **both** (of 16) | Leads an overall horizon (of 4) |
|---|---:|---:|---:|---:|
| **Random Forest** | **11** | **6** | **6** | **3** |
| XGBoost | 2 | 4 | 2 | 0 |
| MLP | 2 | 4 | 2 | 1 |
| Logistic Regression | 1 | 2 | 1 | 0 |
| | 16 | 16 | 11 | 4 |

*Source: `e18_freeze/results/tables/TABLE_E1_algorithm_comparison.csv` (20 rows).*

Per-position ROC AUC leadership (of 4 horizons each):

| Algorithm | GK | DEF | MID | FWD |
|---|---:|---:|---:|---:|
| Random Forest | **4** | 3 | 1 | 3 |
| XGBoost | 0 | 1 | 1 | 0 |
| MLP | 0 | 0 | **2** | 0 |
| Logistic Regression | 0 | 0 | 0 | 1 |

### 15.2 Does one algorithm dominate?

> **NORMALIZED identities for the E12 ranks (Appendix E.5, E12 block).** All
> twelve are **exact semantic equivalences**: rank 1 = largest, exact ties
> share the mean rank, on both sides. Per-dataset ranks (scope FINAL, route
> 13.1) map via **E12-01…E12-06**; overall-horizon ranks via **E12-07**
> (13.2.2), **E12-08** (13.2.3) and **E12-09…E12-12** (13.2.1).
>
> **Disambiguation — important.** RAW uses the single name `roc_auc_rank` for
> **two different estimands**: the per-dataset rank (**E12-05**, FINAL/13.1)
> and the overall-horizon stratified rank (**E12-07**, OVERALL/13.2.2). The
> same holds for `average_precision_rank` (**E12-06** vs **E12-08**). They are
> separated only by scope and route, never by name — see Appendix E.4.

**Random Forest is the most frequent leader but does not dominate, and the claim must be stated at exactly that strength.**

For Random Forest: it leads macro ROC AUC in 11 of 16 datasets, is the only algorithm leading in **all four** GK datasets, and leads 3 of the 4 overall horizons. It achieves the study's best macro ROC AUC (0.9257, GK_RS1_5) and the best pooled accuracy (0.850356, RS1_5).

Against dominance: it leads macro **AP** in only 6 of 16, so the two co-primary metrics **disagree in 5 of 16 datasets**; it leads **both** metrics in only 6 of 16; XGBoost holds the study's best macro AP (0.8374, FWD_RS1_5) and the best Superstar discrimination (ROC AUC 0.9958, FWD_RS1_5); MLP leads MID at two of four horizons and leads the RS1 overall horizon on both metrics; Logistic Regression leads FWD_RS1 on both metrics; and **in 11 of 16 datasets the CV leader is a different algorithm from the TEST leader** (§13.2).

**Where the two co-primary metrics disagree, both are reported and neither is promoted.** Exact ties occurred and are recorded through shared mean ranks and an `n_tied` column; **no tie was silently broken**.

### 15.3 Position and horizon dependence

- **GK**: Random Forest leads at all four horizons on both metrics — the only clean sweep in the study. Plausibly the small-sample regime (108 TRAIN players) where a heavily constrained bagged ensemble is most robust; the final GK RF configurations are all `max_depth=10` with `max_leaf_nodes` of 10 or 20 (§13.1).
- **MID**: the most algorithm-dependent position — MLP leads twice, XGBoost once, RF once.
- **DEF**: RF leads 3 of 4 on ROC AUC, but **MLP leads AP at two horizons** (RS1_2 0.4617, RS1_3 0.5133).
- **FWD**: RF leads 3 of 4 on ROC AUC while **XGBoost leads AP at the two longest horizons** (0.6554, 0.8374) — the sharpest metric disagreement in the study, and it concerns exactly the cells with the best Superstar detection.
- **By horizon**: MLP leads RS1, RF leads RS1_2 and RS1_5, and RS1_3 splits (RF on ROC AUC, XGB on AP).

### 15.4 Do simpler models remain competitive?

**Yes — and this is a reportable finding.**

Logistic Regression, the 8-configuration linear benchmark, leads **FWD_RS1 on both co-primary metrics** (0.7931 / 0.6274) and leads FWD_RS1_2 on AP (0.6090). It achieves the study's highest **pooled macro F1 among MID_RS1_5 models** (0.6088 against RF's 0.5046) and the highest macro recall in several cells (MID_RS1_5 0.7393, FWD_RS1 0.6787), because the weighting arm with strong regularisation produces a far more liberal minority-class decision rule. It also records Superstar **recall 1.000** at FWD_RS1.

Where it is clearly weaker: GK at the short horizons (GK_RS1 macro ROC AUC 0.5291, the worst cell in the study) and DEF_RS1_2 (0.6907).

**The honest summary for the manuscript:** on these sample sizes, with a 3.5% minority class, the linear benchmark is competitive in several cells and the ensemble advantage is real but modest — which §22 then confirms inferentially, finding **only 1 of 32 omnibus tests significant after Holm correction**.

### 15.5 Statistical evidence actually computed

The only inferential algorithm evidence is §22: Friedman omnibus tests on the shared E08 outer folds, Holm-corrected within each of two metric families, with Nemenyi post-hoc where warranted. **1 of 32 tests is significant after correction** (roc_auc, FWD_RS1_3). Everything in §15.1–§15.4 is **descriptive leadership counting on a single sealed-TEST evaluation** and must be presented as such.

**One recorded implementation correction** (provenance **A**, no result changed): the ranking values were first written at 12 significant digits, which failed the exact-equality check against Table D on 374 of 384 values. **The gate was not loosened** — the artefact was rewritten at round-trip-exact precision and the check then passed.

---

## 16. H1 — does more early-career information improve prediction?

### 16.1 Hypothesis, test and verdict rule

> **H1 — More early-career information improves prediction of long-term career trajectory.**

**Test.** The four horizons are the information levels. The same 421 held-out players are evaluated at each. The contrast set was frozen before any result existed: `RS1 → RS1_2`, `RS1 → RS1_3`, `RS1 → RS1_5`, at overall level (routes 13.2.2 / 13.2.3) and per position (route 13.1), for each of the four algorithms and **both** co-primary metrics.

**Verdict rule (PLAN §16.3).** Exactly three labels, read from **both** co-primary metrics together, with **no counting threshold and no significance test**:

```
consistent evidence supporting H1
mixed evidence
no evidence supporting H1
```

### 16.2 Verdict

> ## **`consistent evidence supporting H1`**

### 16.3 The numerical evidence, in full

> **NORMALIZED identities for the E13 deltas (Appendix E.5, E13 block).** These
> eight mappings are **equivalent after an explicit coordinate transformation**,
> the only such case in the document. **RAW encodes the horizon contrast inside
> the metric name** — `roc_auc_delta_RS1_to_RS1_2` — and leaves `dataset_id`
> and `horizon` empty. **NORMALIZED carries the contrast in a separate
> coordinate**: metric `delta_vs_RS1__macro_roc_auc` with `horizon = RS1_2` and
> `dataset_id = <position>_RS1_2`. The estimand is identical —
> `Δ = v(contrast) − v(RS1)`, same subtraction order, same RS1 reference — and
> the transformation is deterministic and information-preserving. Overall
> deltas map via **E13-02** (13.2.2) and **E13-04** (13.2.3); the pooled
> contrasts of §A.5.3 via **E13-05…E13-08** (13.2.1); the per-position deltas
> via **E13-01** (13.1) and **E13-03** (13.1).

**Overall deltas** (position-stratified, routes 13.2.2 / 13.2.3):

| Algorithm | Metric | RS1 | RS1_2 | RS1_3 | RS1_5 | Δ→RS1_2 | Δ→RS1_3 | Δ→RS1_5 | Monotone? |
|---|---|---:|---:|---:|---:|---:|---:|---:|:-:|
| LOGREG | ROC AUC | 0.7307 | 0.7236 | 0.7829 | 0.8340 | **−0.0071** | +0.0522 | +0.1033 | no |
| LOGREG | AP | 0.4668 | 0.4866 | 0.5385 | 0.5479 | +0.0198 | +0.0717 | +0.0811 | yes |
| RF | ROC AUC | 0.7210 | 0.7507 | 0.8161 | 0.8869 | +0.0297 | +0.0951 | **+0.1659** | yes |
| RF | AP | 0.4722 | 0.4981 | 0.5415 | 0.6760 | +0.0259 | +0.0693 | **+0.2038** | yes |
| XGB | ROC AUC | 0.7262 | 0.7461 | 0.8138 | 0.8715 | +0.0199 | +0.0876 | +0.1454 | yes |
| XGB | AP | 0.4575 | 0.4966 | 0.5536 | 0.6485 | +0.0391 | +0.0962 | +0.1910 | yes |
| MLP | ROC AUC | 0.7362 | 0.7449 | 0.8085 | 0.8214 | +0.0086 | +0.0722 | +0.0851 | yes |
| MLP | AP | 0.4727 | 0.4699 | 0.5202 | 0.5334 | **−0.0028** | +0.0476 | +0.0607 | no |

*Source: `e13_h1/horizon_deltas.csv`; levels `overall` and `per_position`, 168 rows.*

**The counts behind the verdict:**

| Quantity | ROC AUC | AP |
|---|---|---|
| Positive overall deltas | **11 of 12** | **11 of 12** |
| Full-span RS1→RS1_5 contrast positive | **4 of 4 algorithms** | **4 of 4 algorithms** |
| Full-span gain range | **+0.085 to +0.166** | **+0.061 to +0.204** |
| Monotonic non-decreasing overall series | 3 of 4 | 3 of 4 |
| Co-primary direction disagreement | **2 of 12 overall**, **3 of 48 per-position** | |

**Why `consistent` and not `mixed` — the materiality argument, stated in magnitude terms rather than by counting.** The only two negative overall contrasts are **−0.0071** (LOGREG, ROC AUC) and **−0.0028** (MLP, AP). Both occur at the **shortest** contrast, RS1→RS1_2. The **smallest** full-span gain anywhere is **+0.0607** — an order of magnitude larger than the largest negative. The direction of the effect is therefore not in doubt on either co-primary metric, and the exceptions are confined to the step where the smallest information increment occurs.

**Pooled hard-label corroboration (route 13.2.1), which the verdict does not depend on:** full-span pooled macro F1 gains +0.0802 to +0.2028 across the four algorithms, and pooled accuracy +0.0285 to +0.1140 — same direction, every algorithm.

**Recorded methodological correction (provenance A).** The first implementation derived the verdict from a **counting rule** (`positive deltas >= 10 of 12` AND zero co-primary disagreement), which returned `mixed evidence` — and PLAN §16.3 explicitly forbids a counting threshold. The accompanying audit assertion claiming no threshold had been used was therefore false. Both were corrected: the verdict is now read as the plan specifies, and materiality is assessed in magnitude terms. **This correction must be disclosed if the verdict is reported**, because the pre-registered rule and the first implementation disagreed.

### 16.4 Per-position and per-horizon findings

Positive contrasts out of 24 per position: **MID 24/24, GK 20/24, FWD 18/24, DEF 17/24**. Full per-position detail is §14.5 and Appendix A.5.

Two standing caveats (PLAN §16.2) are attached as a column to **all 768** per-position rows and drawn onto every per-position figure canvas:

1. The held-out player population is identical across horizons, **but a player who changes position cohort may be evaluated by a different position model**, so the per-position strata are not fixed. **Cohort-change total 557** players across the 16 datasets.
2. Per-position panels therefore involve changing cohort composition, and a per-position horizon curve is not a within-subjects curve in the strict sense.

### 16.5 Nuanced interpretation for the Discussion

**What H1 supports.** Within this population and design, prediction of long-term career trajectory improves materially as the early-career observation window lengthens from one season to five, on both co-primary metrics, for all four algorithms, at overall level and in every position.

**Why the mechanism question does not weaken the conclusion.** The results **provide consistent evidence that access to a longer early-career history improves prediction within this experimental design**. The benefit may operate through several mechanisms, including additional performance observations, richer context, and more informative or more stable developmental estimates. Distinguishing their relative contributions would require an ablation and was **not part of H1**, because H1 concerns the predictive value of additional early-career history **as a whole** rather than the isolated contribution of any one feature type. And because trend features are already available at RS1–2, RS1–3 and RS1–5, **the continued gains across those multi-season horizons cannot be attributed solely to the initial appearance of trend features** (§14.6).

**What H1 does not support.** It does not support an incremental per-season claim (the RS1→RS1_2 step is where the exceptions are, and in DEF it is negative on ROC AUC for all four algorithms). It does not identify **which** mechanism produces the gain, and it was never intended to (§14.6). It does not establish a causal relationship — the wording throughout is "demonstrates within this experimental design" and "provides consistent evidence", never "causes". It carries no p-value — PLAN §16.3 pre-specifies a descriptive reading, and **no inferential test of H1 exists or may be added**.

---

## 17. SHAP methodology and model explainability

E14 is the explanatory layer and the sole evidential basis of H2 (§18) and H2B (§19).

### 17.1 Which models receive SHAP, and why Logistic Regression does not

**48 SHAP instances = {RF, XGBoost, MLP} x 4 positions x 4 horizons.**

**Logistic Regression is excluded (PLAN §17.2, provenance A).** The published study computes SHAP for Random Forest, XGBoost and the neural network but not for its interpretable benchmark, whose coefficients are already directly interpretable. The exclusion was fixed in the plan before execution and **was not revisited later to populate the misclassification analysis** — which is why E16 records the literal string `SHAP = N/A` for its 137 Logistic Regression case rows rather than back-filling an explainer (§21.2).

**The explained objects are the 64 final fitted models of §13.1** — specifically their 48 RF/XGB/MLP members. No model was refitted for SHAP.

### 17.2 Explainer construction

```
shap.Explainer( final_estimator.predict_proba , X_train_finalspace )
```

| Element | Decision | Cat. |
|---|---|:-:|
| Explained object | the **classifier itself, never the pipeline** | **B** |
| Explainer family | the **model-agnostic** `shap.Explainer` on `predict_proba` — **not `TreeExplainer`**, even for RF and XGBoost | **B** |
| Resolved explainer | **`PermutationExplainer` in all 48 cells**, with an `Independent` masker of shape (100, n_features) | recorded |
| Background data | SHAP's own 100-row auto-subsample of the 80% training rows (`max_samples=100`) | **B** |
| Explained observations | that dataset's **TEST** rows | **B** |

**Why not `TreeExplainer`.** The source study calls the model-agnostic explainer on `predict_proba` (`utils.py` line 88) and `TreeExplainer` appears nowhere in its code. Using the exact tree explainer would have been faster and lower-variance but would have made RF/XGB attributions a different estimator from the MLP's — and the paper's cross-algorithm SHAP comparison requires one estimator. The **resolved** explainer class is **recorded per cell, not forced**: `shap.Explainer` with a callable dispatches on feature count, and every cell has more than 10 features (17–41), so none received `ExactExplainer`.

### 17.3 Getting the final feature space right — the one real implementation trap

SHAP must be computed in the model's **final feature space** (after imputation, selection and any scaling), and a resampler must never be applied.

A helper `transform_preprocessing(final_pipe, X)` applies the **already-fitted** deterministic steps in fitted order, **skipping every resampler** (detected by `hasattr(step, 'fit_resample')`) and stopping before the estimator. Observed applied-step sets: `('impute','select')` and `('impute','select','scale')`.

**Why the obvious one-liner is wrong.** `final_pipe[:-1].transform` is **illegal in exactly the cells where the slice ends in the sampler**: **12 of 48 cells**, precisely the `RF|smote` and `XGB|smote` shapes. In the other **36** cells it is legal, and the helper returned **bit-identical** values in all 36 — so the helper is verified against the naive approach wherever the naive approach is valid.

> **The defect is a property of the pipeline *shape*, not of "the SMOTE arms" as a group.** `MLP|smote` slices legally, because a scaler follows the sampler. **17 of 48** cells had a sampler to skip.

### 17.4 The two hard audits

| Audit | What it checks | Result |
|---|---|---|
| **AUDIT 13-A** | the final-space column list equals that dataset's published final feature set in **members and order**, plus matching SHA-256 of the sorted names — enforced inside the per-cell worker **before any output is written** | **48 / 48 PASS** |
| **AUDIT 13-B** | additivity: `base_values + sum(shap_values)` against `predict_proba` | **48 / 48 PASS** at the hard gate `atol = rtol = 1e-2`, worst `max_abs_diff` **3.783e-04** |

The additivity check has a **second, diagnostic band** at `atol=1e-6, rtol=1e-5`: **45 of 48** cells are inside it, and **3 warn-only breaches** are recorded, all XGBoost — DEF_RS1_3 (2.910e-05 / 3.855e-04), MID_RS1_2 (3.783e-04 / 3.287e-03), MID_RS1_3 (1.053e-05 / 5.090e-04). PLAN §22.2 makes a diagnostic-band breach **warn-and-record, not stop**, and all three are two to four orders of magnitude inside the hard gate. The manuscript should mention the two-level audit and that three XGBoost cells sit in the diagnostic band.

### 17.5 Defining feature importance

```
importance(feature, cell) = SUM over the 3 classes of  mean( |SHAP(feature, class)| )
```

| Element | Decision |
|---|---|
| Aggregation across classes | the **cross-class sum** of per-class mean absolute SHAP |
| Within-cell ranking | rank 1 = largest importance; ties broken by the cross-class sum at full precision, then lexicographically by name |
| `n_cell` | the number of **selected** features in that cell (17–41) |
| **Rank percentile** | `percentile = 1 − (rank − 1)/(n_cell − 1)`, defined as **1.0 when `n_cell == 1`** |
| Cross-cell aggregation | **always the percentile, never the raw rank** |

**Why percentiles, not raw ranks.** The 64 cells have different feature counts, because candidate pools are position-specific and selection is per-dataset. Rank 5 of 17 (GK_RS1) and rank 5 of 41 (MID_RS1_3) are not the same standing. The percentile puts every cell on [0, 1] with 1.0 = most important in its cell and 0.0 = least, which is the only cross-cell-comparable quantity available. **A raw-rank mean across positions would be an invalid ordering and is never computed.**

**The global ranking rule is category C** because the source's two notebooks disagree: `utils.py` sorts by the class columns while `nnet.ipynb` sorts by the cross-class sum. The cross-class sum was chosen and declared.

### 17.6 Eligibility — the rule that makes every H2 and H2B number honest

```
A feature is ELIGIBLE in a cell  iff
      it is in that position's candidate pool
  AND it survived selection into that cell's final feature set
```

> **A feature is never assigned a rank, a percentile or a worst-case value in a cell where it was not eligible. NON-ELIGIBILITY IS NEVER TREATED AS LOW IMPORTANCE. Non-selected features are NOT assigned an artificial zero SHAP importance.**

This is the single most important methodological statement in §17–§19. Assigning zero to a non-selected feature would conflate three genuinely different findings, which §18 and §19 keep apart:

```
(1) the feature never entered the model                -> a SELECTION finding
(2) the feature entered inconsistently                 -> a PERSISTENCE finding
(3) the feature entered consistently and ranked low    -> an ATTRIBUTION finding
```

Two consequences: **eligible-cell counts differ between features**, and every table in §18–§19 therefore prints `n_eligible_cells` beside each mean; and a feature eligible nowhere is **published as eligible-nowhere** rather than dropped — `Accurate short / medium passes, %` is reported with that status in §18.5.

### 17.7 The two rank perspectives, and the cross-position prohibition

| Perspective | Aggregation |
|---|---|
| **Perspective 1** | across horizons within a position, per algorithm |
| **Perspective 2** | across algorithms within a dataset |

> **No column-level quantity is ever aggregated across positions.**

This revises the NBA study's two rank perspectives for position-specific feature spaces (**C**). It is why §20 presents four position subsections side by side rather than one global feature ranking, and why §18 reports the ADVANCED-vs-BASIC contrast per position as well as pooled.

### 17.8 The five pre-specified family summaries

Fixed in PLAN §17.5 **before any SHAP value existed**:

1. **Top-3 / Top-5 appearance frequency** and the per-eligible-member rate.
2. **Rank-percentile distribution** — mean, median, interquartile range.
3. **The ADVANCED vs TRADITIONAL contrast**, computed **only over cells where both families have at least one eligible feature** — per position, per horizon, per algorithm, and overall.
4. **Consistency of that contrast's sign** across algorithms and across horizons within each position.
5. **Selection frequency by family**, plus per-fold retention.

**Summary 3's "both families eligible" restriction is why two different ADVANCED-minus-BASIC numbers appear in §18 and are named distinctly**: the cell-paired contrast (**−0.0301**) and the difference of pooled family means (**−0.0343**). They are different estimands, not a discrepancy.

### 17.9 Signed SHAP and direction

Importance as defined above is unsigned. A separate **signed-SHAP** analysis (§18.10, §20) reads the direction in which a feature pushes each class, used only descriptively — to check coherence and to detect sign instability among collinear features. It found, for instance, that `age_at_first_observed_rs` pushes unanimously toward Regular and away from Elite, that market value and tier-1 minutes share are unanimous in the opposite direction, and that **`xG per 90` flips sign between algorithms** — the most collinear feature in the pool. **No causal claim is made from any sign.**

### 17.10 Scale and outputs

**1,452 importance rows** (one per cell x selected feature), **48 retained raw `.npz` arrays**, **240 Top-5 rows** (5 per cell), **12 Figure-F panels** (RF/XGB/MLP x four positions, each panel covering all four horizons), **161 files** in total. Compute: **11,423 seconds** across the 48 cells, executed over 4 cost-balanced shards (cost proportional to `n_test x n_features x` an algorithm factor, balanced to within **0.4%**).

---

## 18. H2 — Advanced, Basic/Traditional and Development

### 18.1 The hypothesis as currently authoritative

> ## **H2 — Advanced professional indicators, and information describing the player's development across the observed window, provide substantial explanatory value relative to traditional/basic professional statistics.**

*(Current authoritative wording; restored by a dated amendment on 2026-10-11 and registered in PLAN §15 and §26, PROTOCOL §13 and `EXECUTION_FROM_POOLS.md`.)*

**Three things the wording does and does not mean.**

1. **The reading is COMPARATIVE, analogous in spirit to the NBA study. It is NOT an incremental-value or ablation hypothesis.** The manuscript must **not** write that Advanced or Development "adds predictive value", "adds X% performance", or "improves the model" — **no ablation was performed** (§1.6, PLAN §23 "no advanced-feature ablation"). The claim is about comparative explanatory prominence in the fitted models.
2. **H2 has two components, evaluated separately and then jointly.** Component **A** = advanced professional information (17 members). Component **D** = information describing development across the observed window (16 members, four sub-domains; §4.5). Both are compared against the same baseline, **BASIC / `TRADITIONAL_OUTPUT` (22 members)**.
3. **H2 is an input-side hypothesis about information domains**, declared in `PRE_MODEL_RESEARCH_DESIGN.md` §6 before the modelling design existed, where the candidate pool is defined over six information domains and development is explicitly retained in four of them (§18, §19, §20, §21 of that document). The amendment of 2026-10-11 **restored** that original scope: the downstream operationalisation had narrowed H2 to the advanced-current component only. **This is a restoration of the earlier research question, not a new post-result hypothesis** — the narrow operational wording, the broad original wording and the date of the amendment are all preserved in the provenance record (Appendix C.1).

**Evidence base.** SHAP rank percentiles from the 48 E14 cells, under the eligibility rule of §17.6. Never model performance, never an ablation, and **no inferential significance test** (PLAN §23: "no inferential H3 test"; §17.6 specifies a descriptive reading for H2).

### 18.2 The comparison structure

```
Component A   ADVANCED_PERFORMANCE      17 members    (16 eligible somewhere)
Component D   development component     16 members    (across 3 families, 4 sub-domains)
Baseline      TRADITIONAL_OUTPUT        22 members    BASIC professional statistics
```

Two distinct quantities are computed and are **named distinctly throughout**, because they are different estimands (§17.8):

| Quantity | Value | Definition |
|---|---:|---|
| **Cell-paired contrast**, ADVANCED − BASIC | **−0.0301** | mean difference computed **only over cells where both families have >= 1 eligible member** (the PLAN §17.5 summary-3 rule) |
| **Difference of pooled family means**, ADVANCED − BASIC | **−0.0343** | 0.4442 − 0.4785 |
| **Difference of pooled family means**, DEVELOPMENT − BASIC | **−0.0482** | 0.4303 − 0.4785 |

**The interpretation rule, stated before the summary was regenerated.** H2 is read on five axes, at family level **and** individual-indicator level simultaneously:

```
strength / prominence   where does the information sit on the rank-percentile scale?
breadth                 how many individual members are prominent, not just the family mean?
persistence             does a member appear across horizons, or only in one?
consistency             does the direction hold across algorithms and horizons within a position?
comparison              how does it stand against BASIC where conceptually applicable?
```

"Prominent" means **at or above the midpoint of the rank-percentile scale itself (0.5)**. That is a property of the scale — the midpoint between most and least important in a cell — and **not an after-the-fact numerical threshold chosen to produce a verdict.** No threshold of the form "mean percentile > X = supported" exists anywhere in this study.

> **H2 must NOT be judged only by a family mean.** A finding such as *"the Advanced family as a whole is not dominant, but specific advanced indicators are repeatedly among the strongest explanatory features in particular positions"* is a **legitimate H2 finding and must not be averaged away.**

### 18.3 The formal verdict

| | Verdict |
|---|---|
| **Component A** (advanced professional) | `mixed evidence` |
| **Component D** (development across the window) | `mixed evidence` |
| **Integrated H2** | > ## **`mixed evidence`** |

**The integration rule** (registered in PLAN §17.6 as amended, before the summary was regenerated) is a stated conjunction: both components consistent → `consistent evidence supporting H2`; neither component prominent → `no evidence supporting H2`; **anything else → `mixed evidence`**.

**One methodological point stated openly.** The three-label vocabulary was written for a single-component hypothesis. Accommodating a restored **two**-component hypothesis required stating the conjunction explicitly rather than inventing a new rule — which is why **both components are published separately before the integrated label**, and why §18.11 gives the three defensible manuscript wordings with the numerical basis for each. No arbitrary new rule was introduced.

> **This master document does not decide a new verdict.** Its purpose is to preserve the complete evidence. The formal verdict above is the current frozen one.

### 18.4 Component A — family-level result

**Cell-paired ADVANCED − BASIC contrast:**

| Scope | Contrast | Note |
|---|---:|---|
| **Overall** | **−0.0301** | |
| GK | **+0.0067** | positive, but the narrowest of the four |
| DEF | **+0.1192** | **the clearest pro-advanced result in the study** |
| MID | **−0.1289** | |
| FWD | **−0.1175** | |
| RF | −0.0344 | |
| XGB | −0.0066 | |
| MLP | −0.0494 | |
| RS1 | −0.0699 | |
| RS1_2 | −0.0127 | |
| RS1_3 | −0.0384 | |
| RS1_5 | **+0.0004** | effectively zero at the longest horizon |

**Cell-level sign: positive in 20 of 48 cells, negative in 28.**

**Direction uniformity:** across positions **FALSE**; across algorithms **TRUE**; across horizons **FALSE**.

Per-position detail with eligible-member counts and medians:

| Position | eligible ADV | eligible TRAD | mean Δ | median Δ |
|---|---:|---:|---:|---:|
| GK | 7 | 5 | +0.0067 | +0.0855 |
| DEF | 10 | 11 | **+0.1192** | **+0.1905** |
| MID | 9 | 14 | −0.1289 | −0.1802 |
| FWD | 8 | 13 | −0.1175 | −0.1760 |

*Source: `e15_h2/advanced_vs_traditional_contrast.csv`, `e15_h2/contrast_consistency.csv`, `tables/TABLE_G_shap_ranking.csv` section `summary3_advanced_vs_traditional`.*

> **`TRADITIONAL_OUTPUT` has 2–4x as many eligible members as `ADVANCED_PERFORMANCE` in every position**, so any raw count of Top-k appearances would favour the larger family by construction. Every figure above is a mean or median rank percentile.

**Component A summary statistics** (`h2_amended_component_evidence`):

| Quantity | Component A |
|---|---|
| Pooled mean rank percentile | **0.4442** |
| Members above the 0.5 midpoint | **3 of 16 eligible** |
| Shift if the strongest member is excluded | **−0.0025** (arithmetic leave-one-out, **not** a model ablation) |
| Horizon persistence (position x feature pairs) | **20 PERSISTENT / 11 BROAD / 2 LIMITED / 1 ABSENT** over 34 pairs |
| By algorithm | RF 0.4421 / XGB 0.4628 / MLP 0.4277 — spread **0.0351** |
| By position | GK 0.4551 / DEF **0.5444** / MID 0.3558 / FWD 0.3986 |
| Versus BASIC (pooled family means) | **−0.0343** |

**Advanced family breadth per position:**

| Position | eligible members | mean | strongest | weakest | spread | above midpoint | mean excl. strongest (shift) |
|---|---:|---:|---|---|---:|---:|---|
| GK | 6 | 0.4551 | `xG against per 90` 0.7292 | `clean_sheet_rate` 0.2929 | 0.4363 | **3 of 6** | 0.4399 (−0.0152) |
| DEF | 10 | **0.5444** | `Accurate progressive passes, %` 0.6930 | `Accurate crosses, %` 0.3274 | 0.3655 | **5 of 10** | 0.5269 (−0.0175) |
| MID | 9 | 0.3558 | `Defensive duels won, %` 0.5809 | `xA per 90` 0.2302 | 0.3507 | **2 of 9** | 0.3403 (−0.0155) |
| FWD | 8 | 0.3986 | `Aerial duels won, %` 0.6031 | `Defensive duels won, %` 0.2829 | 0.3201 | **2 of 8** | 0.3741 (−0.0245) |
| **POOLED** | **16** | **0.4442** | | | | **3** | 0.4417 (−0.0025) |

*Source: `e15_h2/advanced_family_breadth.csv`.*

**Where advanced indicators rank among ALL features within each position:**

| Position | n features | best ADVANCED | its rank | best BASIC | its rank | ADV ahead of best BASIC? | ADV at rank 1 | ADV in Top-3 |
|---|---:|---|---:|---|---:|:-:|---|---|
| GK | 29 | `xG against per 90` 0.7292 | **#8** | `Conceded goals per 90` 0.8061 | #2 | no | 0 of 12 cells | 1 of 12 |
| DEF | 40 | `Accurate progressive passes, %` 0.6930 | **#4** | `Progressive passes per 90` 0.6605 | #8 | **YES** | 0 of 12 | 3 of 12 |
| MID | 41 | `Defensive duels won, %` 0.5809 | **#9** | `Shots per 90` 0.6589 | #6 | no | 0 of 12 | 0 of 12 |
| FWD | 39 | `Aerial duels won, %` 0.6031 | **#10** | `Shots per 90` 0.7333 | #5 | no | 0 of 12 | 2 of 12 |

> **An advanced feature is the single most important feature of its cell in 0 of the 48 cells.**

### 18.5 All 17 Advanced indicators, individually — complete

Pooled across every cell in which each is eligible. **No Advanced feature is omitted, including the weak and contrary ones.** Ordered by mean rank percentile.

| # | Feature | Eligible positions | cells | **mean pct** | median | best rank | Top-3 | Top-5 | above midpoint |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `xG against per 90` | GK | 3 | **0.7292** | 0.6875 | 4 | 0 | 1 | **3 / 3** |
| 2 | `Accurate progressive passes, %` | DEF | 12 | **0.6930** | 0.6565 | **3** | 1 | 2 | **11 / 12** |
| 3 | `Prevented goals per 90` | GK | 9 | **0.5752** | 0.6667 | 6 | 0 | 0 | **7 / 9** |
| 4 | `Aerial duels won, %` | DEF, FWD, GK, MID | 39 | 0.4667 | 0.5000 | 4 | 0 | 4 | 19 / 39 |
| 5 | `xG per 90` | DEF, FWD, MID | 30 | 0.4663 | 0.5282 | **3** | 1 | 2 | 16 / 30 |
| 6 | `Defensive duels won, %` | DEF, FWD, MID | 27 | 0.4649 | 0.4118 | 5 | 0 | 1 | 12 / 27 |
| 7 | `Accurate long passes, %` | DEF, GK, MID | 36 | 0.4618 | 0.4846 | **3** | 1 | 3 | 15 / 36 |
| 8 | `PAdj Sliding tackles` | DEF, MID | 24 | 0.4564 | 0.5071 | 7 | 0 | 0 | 12 / 24 |
| 9 | `PAdj Interceptions` | DEF, FWD, MID | 33 | 0.4555 | 0.4828 | **3** | 1 | 3 | 15 / 33 |
| 10 | `xA per 90` | DEF, FWD, MID | 36 | 0.4415 | 0.4650 | **3** | 2 | 3 | 15 / 36 |
| 11 | `Accurate passes, %` | DEF, FWD, MID | 36 | 0.4341 | 0.3938 | 4 | 0 | 1 | 15 / 36 |
| 12 | `Save rate, %` | GK | 12 | 0.3620 | 0.2708 | 6 | 0 | 0 | 4 / 12 |
| 13 | `Accurate crosses, %` | DEF | 9 | 0.3274 | 0.2286 | 11 | 0 | 0 | 2 / 9 |
| 14 | `Shots on target, %` | FWD | 12 | 0.3083 | 0.3778 | 17 | 0 | 0 | 1 / 12 |
| 15 | `Successful dribbles, %` | FWD, MID | 18 | 0.3071 | 0.2656 | 5 | 0 | 1 | 4 / 18 |
| 16 | `clean_sheet_rate` | GK | 12 | 0.2929 | 0.3019 | 5 | 0 | 1 | 1 / 12 |
| 17 | **`Accurate short / medium passes, %`** | **eligible nowhere** | **0** | **NA** | NA | NA | 0 | 0 | NA |

*Source: `e15_h2/individual_feature_stats.csv` (629 rows = 65 features x 4 scopes).*

**On entry 17.** `Accurate short / medium passes, %` is a candidate but **reached no final feature set in any of the 16 datasets** (E09 mean per-fold retention 0.2812). It is published as **eligible-nowhere rather than dropped**, because that is a *selection* finding and not a low-importance finding (§17.6). The manuscript must report it as such.

**Structural facts about Component A that belong in the Discussion.** Only **3 of the 16 eligible** members clear the 0.5 midpoint. The family spans **0.7292 down to 0.2929** — a 0.44 range, wider than the gap between any two family means. And only **1 of the 17** (`Aerial duels won, %`) is a candidate at all four positions, so "the ADVANCED family" is not one construct measured everywhere.

### 18.6 Pooled family ordering — the context Component A sits in

| Rank | Family | members | **mean pct** | median | IQR |
|---:|---|---:|---:|---:|---|
| 1 | `MARKET_VALUATION` | 5 | **0.6241** | 0.7143 | 0.3235 – 0.9545 |
| 2 | `PHYSICAL_DEMOGRAPHIC` | 2 | 0.5902 | 0.7273 | 0.2248 – 0.9451 |
| 3 | `CONTEXT_EXPOSURE` | 6 | 0.5326 | 0.5676 | 0.2764 – 0.8256 |
| 4 | **`TRADITIONAL_OUTPUT`** | **22** | **0.4785** | 0.4706 | 0.2500 – 0.7230 |
| 5 | `DEVELOPMENT_TREND` | 13 | 0.4527 | 0.4350 | 0.2394 – 0.6535 |
| 6 | **`ADVANCED_PERFORMANCE`** | **17** (16 eligible) | **0.4442** | 0.4583 | 0.2133 – 0.6601 |

*Source: `tables/TABLE_G_shap_ranking.csv` section `lens3_family_pooled_ordering`. Six families — there is no current seventh family.*

**Family concentration — arithmetic leave-one-out, NOT a model ablation:**

| Family | members | mean | strongest member | weakest member | above midpoint | mean excl. strongest | **shift** |
|---|---:|---:|---|---|---:|---:|---:|
| MARKET | 5 | 0.6241 | `mv_log_last_horizon` 0.9820 | `prior_paid_transfers_horizon` 0.3322 | 3 / 5 | 0.4910 | **−0.1332** |
| PHYSICAL | 2 | 0.5902 | `age_at_first_observed_rs` 0.8539 | `height_cm` 0.2655 | 1 / 2 | 0.2655 | **−0.3246** |
| CONTEXT | 6 | 0.5326 | `tier1_minutes_share_horizon` 0.7981 | `tier_direction_horizon` 0.1640 | 3 / 6 | 0.4580 | −0.0745 |
| TRADITIONAL | 22 | 0.4785 | — | — | 8 / 22 | 0.4697 | −0.0088 |
| DEVELOPMENT | 13 | 0.4527 | — | — | 5 / 13 | 0.4399 | −0.0128 |
| ADVANCED | 16 | 0.4442 | `xG against per 90` 0.7292 | `clean_sheet_rate` 0.2929 | 3 / 16 | 0.4417 | **−0.0025** |

**The reading:** the two families above BASIC are **concentrated** — removing one member costs MARKET 0.1332 and PHYSICAL 0.3246 — whereas BASIC, DEVELOPMENT and ADVANCED are **diffuse**, moving by only 0.0025 to 0.0128. Note that excluding `mv_log_last_horizon` leaves MARKET at **0.4910**, which is **above** `TRADITIONAL_OUTPUT` 0.4785 and ranks it **4 of 6**, not below BASIC.

**Strongest individual BASIC competitors**, needed for a fair comparison:

| Feature | Eligible positions | cells | mean pct | best rank | Top-3 |
|---|---|---:|---:|---:|---:|
| **`Conceded goals per 90`** | GK | 12 | **0.8061** | **1** | **5** |
| `Shots per 90` | FWD, MID | 24 | **0.6961** | 2 | 4 |
| `Non-penalty goals per 90` | FWD, MID | 24 | 0.6231 | — | — |
| `Offensive duels per 90` | FWD | 12 | 0.6030 | — | — |
| `Assists per 90` | FWD, MID | 24 | 0.5825 | — | — |
| `Progressive passes per 90` | DEF, MID | 21 | 0.5760 | — | — |
| `Passes per 90` | DEF, FWD, GK, MID | 39 | 0.5549 | — | **9** |
| `Passes to penalty area per 90` | FWD, MID | 24 | 0.5242 | — | — |
| … | | | | | |
| `Fouls suffered per 90` (weakest of 22) | FWD | 12 | 0.2162 | — | — |

> **The single strongest individual feature in either professional family is `Conceded goals per 90` at 0.8061 — a traditional metric.** It is also the only professional feature to reach rank 1 of its cell, and it does so in GK.

### 18.7 Component D — development across the observed window

**Component D summary statistics:**

| Quantity | Component D |
|---|---|
| Members | **16** across 4 sub-domains and 3 families |
| Pooled mean rank percentile | **0.4303** (median 0.4305) |
| Members above the 0.5 midpoint | **6 of 16** |
| Shift if the strongest member is excluded | **−0.0091** |
| Horizon persistence (position x feature pairs) | **19 PERSISTENT / 13 BROAD / 1 LIMITED** over 33 pairs |
| By algorithm | RF 0.4310 / XGB 0.4398 / MLP 0.4202 — spread **0.0196** |
| By position | GK 0.4740 / DEF 0.3749 / MID **0.4904** / FWD 0.3925 |
| By horizon | RS1 **NA** / RS1_2 0.3854 / RS1_3 0.4359 / RS1_5 **0.4588** |
| Top-3 appearances | 11 member-cells |
| Top-5 appearances | 22 member-cells |
| Strongest member | `trend_clean_sheet_rate` **0.7857** |
| Selection stability | mean per-fold retention **0.8339** over 95 fold observations |
| Versus BASIC (pooled family means) | **−0.0482** |

**Two findings in that table deserve manuscript sentences.** First, **the horizon profile strengthens monotonically** — NA at RS1 (structurally absent), then 0.3854 → 0.4359 → **0.4588**. Development information becomes more prominent the longer the window over which it is measured, which is exactly what the construct predicts and is independent corroboration of the H1 result in §16. Second, **DEF development is the weakest of the four positions** (0.3749) while MID is the strongest (0.4904) — the mirror image of Component A, where DEF is strongest and MID weakest.

**The four sub-domains, kept distinct:**

| Sub-domain | members | pooled mean | median | above midpoint | strongest | weakest |
|---|---:|---:|---:|---:|---|---|
| **D.1 Professional-performance development** | 12 | **0.4743** | 0.4447 | **5 / 12** | `trend_clean_sheet_rate` 0.7857 | `trend_touches_in_box` 0.2692 |
| **D.2 Role development** | 1 | 0.3575 | — | 0 / 1 | `minutes_share_trend_horizon` 0.3575 | — |
| **D.3 Market-value development** | 2 | **0.5213** | — | 1 / 2 | `mv_vs_prior_peak_horizon` 0.6335 | `mv_recent_change_horizon` 0.4540 |
| **D.4 Competition-tier development** | 1 | **0.1640** | — | 0 / 1 | `tier_direction_horizon` 0.1640 | — |

> **Development is internally uneven.** Professional-performance and market-value development carry it (0.4743 and 0.5213); role development (0.3575) and competition-tier development (0.1640) contribute almost nothing. `tier_direction_horizon` at **0.1640 is the weakest of the 64 features eligible anywhere in the study.** This must be reported, not averaged away.

### 18.8 All 16 Development indicators, individually — complete

**No weak or contrary indicator is omitted.** Ordered by mean rank percentile.

| # | Sub-dom. | Feature | Eligible positions | cells | **mean pct** | median | Top-3 | Top-5 | above midpoint | best rank | E09 retention |
|---:|:-:|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| 1 | D.1 | `trend_clean_sheet_rate` | GK | 6 | **0.7857** | 0.8604 | 2 | 4 | **5 / 6** | **2** | 0.666 |
| 2 | D.3 | `mv_vs_prior_peak_horizon` | all 4 | 18 | **0.6335** | 0.7782 | 3 | 5 | **12 / 18** | **3** | 0.834 |
| 3 | D.1 | `trend_save_rate` | GK | 6 | **0.6032** | 0.5923 | 1 | 1 | 3 / 6 | **3** | 0.708 |
| 4 | D.1 | `trend_dribbles` | FWD | 9 | **0.5533** | 0.4375 | 0 | 0 | 4 / 9 | 7 | **1.000** |
| 5 | D.1 | `trend_xg` | FWD, MID | 15 | **0.5515** | 0.5294 | 2 | 2 | 8 / 15 | **2** | 0.833 |
| 6 | D.1 | `trend_padj_interceptions` | DEF, MID | 15 | **0.5473** | 0.5714 | 1 | 3 | 8 / 15 | **3** | 0.833 |
| 7 | D.1 | `trend_avg_long_pass_length` | GK | 9 | 0.4784 | 0.4583 | 1 | 2 | 3 / 9 | **2** | 0.958 |
| 8 | D.1 | `trend_aerial_won_pct` | DEF | 6 | 0.4687 | 0.5005 | 0 | 0 | 3 / 6 | 11 | 0.733 |
| 9 | D.1 | `trend_exits` | GK | 6 | 0.4628 | 0.3920 | 0 | 0 | 2 / 6 | 8 | 0.791 |
| 10 | D.3 | `mv_recent_change_horizon` | all 4 | 30 | 0.4540 | 0.4773 | 0 | 2 | 13 / 30 | 5 | 0.733 |
| 11 | D.1 | `trend_progressive_passes` | DEF, MID | 18 | 0.4252 | 0.4035 | 1 | 3 | 6 / 18 | **3** | 0.933 |
| 12 | D.1 | `trend_xa` | DEF, FWD, MID | 24 | 0.3991 | 0.4267 | 0 | 0 | 9 / 24 | 8 | 0.888 |
| 13 | D.1 | `trend_defensive_duels_won_pct` | DEF | 9 | 0.3629 | 0.4138 | 0 | 0 | 2 / 9 | 10 | 0.933 |
| 14 | **D.2** | `minutes_share_trend_horizon` | all 4 | 30 | **0.3575** | 0.3780 | 0 | 0 | 6 / 30 | 11 | 0.858 |
| 15 | D.1 | **`trend_touches_in_box`** | FWD | 9 | **0.2692** | 0.2500 | 0 | 0 | 1 / 9 | 17 | 0.966 |
| 16 | **D.4** | **`tier_direction_horizon`** | all 4 | 30 | **0.1640** | 0.0274 | 0 | 0 | 5 / 30 | 6 | 0.797 |

*Source: `e15_h2/individual_feature_stats.csv`; `tables/TABLE_G_shap_ranking.csv` section `h2_amended_development_members`.*

**The three weakest and most contrary development indicators, reported explicitly.** `tier_direction_horizon` (0.1640, median 0.0274 — it is near the bottom of its cell in most cells, despite being retained in 79.7% of folds and being a candidate at all four positions): **tier movement across the early window carries almost no explanatory weight once current tier-1 exposure is in the model.** `minutes_share_trend_horizon` (0.3575, 0 Top-3 and 0 Top-5 appearances in 30 eligible cells): **the direction of change in playing time is far less informative than the level of playing time** (`minutes_share_horizon` 0.5326-family context; see §20). `trend_touches_in_box` (0.2692, 1 of 9 cells above midpoint, best rank 17): the weakest professional-development indicator, in forwards, where it would be most expected to matter.

**The named strong development findings, each interpreted individually and not hidden by the pooled mean:**

| Finding | Value | Coverage | Standing |
|---|---:|---|---|
| **MID `trend_padj_interceptions`** | **0.8153** (within MID) | BROAD 2/3 — present at RS1_3 (0.7837) and RS1_5 (0.8468) | **#1 of 28 MID professional features, #4 of all 41** |
| MID `trend_progressive_passes` | 0.5693 | PERSISTENT 3/3 | #7 of 28 professional |
| MID `trend_xg` | 0.5564 | PERSISTENT 3/3 | #8 of 28 professional |
| FWD `trend_xg` | 0.5441 | BROAD 2/3 | #10 of 26 professional |
| FWD `trend_dribbles` | 0.5533 | PERSISTENT 3/3, retention 1.000 | #9 of 26 professional |
| **GK `trend_clean_sheet_rate`** | **0.7857** | BROAD 2/3 (RS1_2 0.9048, RS1_3 0.6667) | **#2 of 16 GK professional features, #5 of all 29** |
| GK `trend_save_rate` | 0.6032 | BROAD 2/3 | #4 of 16 professional |

**Strongest development feature per position:**

| Position | Feature | Sub-dom. | Coverage | within-position mean | rank among ALL features | rank among professional |
|---|---|:-:|---|---:|---|---|
| GK | `mv_vs_prior_peak_horizon` | D.3 | BROAD 1/2 | **0.7917** | **#4 of 29** | NA (market family) |
| DEF | `minutes_share_trend_horizon` | D.2 | BROAD 2/3 | 0.5322 | #13 of 40 | #8 of 27 |
| MID | `trend_padj_interceptions` | D.1 | BROAD 2/3 | **0.8153** | **#4 of 41** | **#1 of 28** |
| FWD | `mv_vs_prior_peak_horizon` | D.3 | BROAD 1/2 | **0.8235** | **#3 of 39** | NA (market family) |

### 18.9 Horizon coverage classes — distinguishing importance from persistence

Two different questions must never be collapsed:

```
importance WHEN SELECTED      how high does the feature rank in the cells where it is eligible?
persistence ACROSS HORIZONS   in how many of its candidate horizons is it eligible at all?
```

Coverage classes, with each feature's **own** candidate-horizon count as the denominator (a `trend_*` feature is a candidate at only three horizons, so 3/3 is PERSISTENT for it):

```
PERSISTENT   present in every candidate horizon
BROAD        present in all but one
LIMITED      present in a minority
ABSENT       present in none
```

| Position | candidates | PERSISTENT | BROAD | LIMITED | ABSENT |
|---|---:|---:|---:|---:|---:|
| GK | 30 | 17 | 8 | 4 | 1 |
| DEF | 40 | 26 | 10 | 4 | 0 |
| MID | 41 | 26 | 10 | 5 | 0 |
| FWD | 39 | 29 | 8 | 2 | 0 |

> **The primary football interpretation by position must prioritise PERSISTENT and BROAD signals. A feature that is extremely strong in only one horizon must NOT be described as one of the generally most important features of that position without an explicit `LIMITED 1/4` warning.** Non-selection is never reinterpreted as low SHAP importance.

Two worked warnings, both carried into §20:

- **GK `xG against per 90`** — mean **0.7292** and #8 of 29, but **LIMITED 1/4**. It survives selection at RS1 only; in the other three horizons it **loses the correlation pruning to `Conceded goals per 90`** at |r| 0.901–0.916 (§8.3). So it is a strong but **horizon-limited** signal, and it is removed for **redundancy, not weakness**.
- **FWD `inj_days_out_horizon`** — mean **0.8333** and #2 of 39, but **LIMITED 1/4**, on **3 cells**. Full read-only diagnosis in §18.15. *This is not equivalent to saying injury burden is the second most important feature for forwards across the study.*

### 18.10 Professional-only descriptive lens

A re-ranking over the professional and temporal families only — `TRADITIONAL_OUTPUT`, `ADVANCED_PERFORMANCE`, `DEVELOPMENT_TREND` — so that advanced and basic indicators can be compared without market value, age, height and context dominating the table.

> **This is a reporting lens, not a model.** Market, age, height and context were **NOT removed from any trained model**, and **no SHAP value was recomputed**. There is no current `EFFICIENCY_RATE` professional category.

Top rows per position (`cond.` is the conditional-on-selection mean percentile; rank is within the professional set):

**GK — 16 professional features**

| # | Feature | Family | Coverage | cond. |
|---:|---|---|---|---:|
| 1 | `Conceded goals per 90` | BASIC | PERSISTENT 4/4 | **0.8061** |
| 2 | `trend_clean_sheet_rate` | DEVELOPMENT | BROAD 2/3 | **0.7857** |
| 3 | `xG against per 90` | **ADVANCED** | **LIMITED 1/4 ⚠** | 0.7292 |
| 4 | `trend_save_rate` | DEVELOPMENT | BROAD 2/3 | 0.6032 |
| 5 | `Aerial duels won, %` | **ADVANCED** | BROAD 3/4 | 0.5798 |
| 6 | `Prevented goals per 90` | **ADVANCED** | BROAD 3/4 | 0.5752 |
| 7 | `trend_avg_long_pass_length` | DEVELOPMENT | PERSISTENT 3/3 | 0.4784 |
| 8 | `trend_exits` | DEVELOPMENT | BROAD 2/3 | 0.4628 |
| 9 | `Accurate long passes, %` | **ADVANCED** | PERSISTENT 4/4 | 0.4585 |
| 10 | `Average long pass length, m` | BASIC | LIMITED 1/4 | 0.4306 |
| 11 | `Passes per 90` | BASIC | LIMITED 1/4 | 0.4167 |
| 12 | `minutes_share_trend_horizon` | DEVELOPMENT | PERSISTENT 3/3 | 0.4149 |
| 13 | `Save rate, %` | **ADVANCED** | PERSISTENT 4/4 | 0.3620 |
| 14 | `clean_sheet_rate` | **ADVANCED** | PERSISTENT 4/4 | 0.2929 |

**DEF — 27 professional features**

| # | Feature | Family | cond. |
|---:|---|---|---:|
| 1 | `Accurate progressive passes, %` | **ADVANCED** | **0.6930** (#4 of all 40) |
| 2 | `PAdj Interceptions` | **ADVANCED** | 0.6746 |
| 3 | `Progressive passes per 90` | BASIC | 0.6605 |
| 4 | `xG per 90` | **ADVANCED** | 0.6224 |
| 5 | `PAdj Sliding tackles` | **ADVANCED** | 0.5967 |
| 6 | `Defensive duels won, %` | **ADVANCED** | 0.5434 |
| 7 | `Passes per 90` | BASIC | 0.5418 |
| 8 | `minutes_share_trend_horizon` | DEVELOPMENT (BROAD 2/3) | 0.5322 |
| 9 | `xA per 90` | **ADVANCED** | 0.4998 |
| 10 | `Accurate passes, %` | **ADVANCED** | 0.4939 |
| 11 | `Aerial duels won, %` | **ADVANCED** (BROAD 3/4) | 0.4706 |
| 12 | `trend_aerial_won_pct` | DEVELOPMENT (BROAD 2/3) | 0.4687 |
| 13 | `Yellow cards per 90` | BASIC | 0.4686 |
| 14 | `Accurate long passes, %` | **ADVANCED** | 0.4497 |
| … | | | |
| 24 | `Accurate crosses, %` | **ADVANCED** | 0.3274 (contrary evidence) |

> **Five of the six strongest professional features in DEF are advanced.** This is the strongest individual-level pro-H2 result in the study, and the 17-member definition strengthens it relative to the earlier 6-member one.

**MID — 28 professional features**

| # | Feature | Family | cond. |
|---:|---|---|---:|
| 1 | `trend_padj_interceptions` | **DEVELOPMENT** (BROAD 2/3) | **0.8153** (#4 of all 41) |
| 2 | `Shots per 90` | BASIC | 0.6589 |
| 3 | `Non-penalty goals per 90` | BASIC | 0.6331 |
| 4 | `Defensive duels won, %` | **ADVANCED** (LIMITED 2/4) | 0.5809 |
| 5 | `Aerial duels per 90` | BASIC | 0.5758 |
| 6 | `Assists per 90` | BASIC | 0.5715 |
| 7 | `trend_progressive_passes` | DEVELOPMENT (PERSISTENT 3/3) | 0.5693 |
| 8 | `trend_xg` | DEVELOPMENT (PERSISTENT 3/3) | 0.5564 |
| 9 | `Accurate passes, %` | **ADVANCED** | 0.5205 |
| 10 | `Long passes per 90` | BASIC | 0.4851 |
| 11 | `Accurate long passes, %` | **ADVANCED** | 0.4771 |
| 12 | `Yellow cards per 90` | BASIC | 0.4737 |
| 13 | `trend_xa` | DEVELOPMENT (PERSISTENT 3/3) | 0.4699 |
| 14 | `Passes per 90` | BASIC | 0.4667 |

**FWD — 26 professional features**

| # | Feature | Family | cond. |
|---:|---|---|---:|
| 1 | `Shots per 90` | BASIC | **0.7333** (#5 of all 39) |
| 2 | `Passes per 90` | BASIC | 0.6907 |
| 3 | `Passes to penalty area per 90` | BASIC | 0.6630 |
| 4 | `Non-penalty goals per 90` | BASIC | 0.6132 |
| 5 | `Aerial duels won, %` | **ADVANCED** (BROAD 3/4) | 0.6031 |
| 6 | `Offensive duels per 90` | BASIC | 0.6030 |
| 7 | `xA per 90` | **ADVANCED** (PERSISTENT 4/4) | 0.5946 |
| 8 | `Assists per 90` | BASIC | 0.5934 |
| 9 | `trend_dribbles` | DEVELOPMENT (PERSISTENT 3/3) | 0.5533 |
| 10 | `trend_xg` | DEVELOPMENT (BROAD 2/3) | 0.5441 |
| 11 | `Dribbles per 90` | BASIC | 0.5427 |
| 12 | `Progressive runs per 90` | BASIC | 0.5171 |
| 13 | `Touches in box per 90` | BASIC | 0.5085 |
| 14 | `xG per 90` | **ADVANCED** (BROAD 3/4) | 0.4378 |

*Source: `e15_h2/individual_feature_rank_within_position.csv` (150 rows x 28 columns — the single source of truth for every position-level quantity in §18 and §20).*

### 18.11 The three defensible manuscript wordings, each with its numerical basis

All three are supportable from the same frozen evidence. The manuscript may use any of them provided it carries the stated basis.

**(1) `mixed evidence` — the formal verdict.**
Basis: the cell-paired ADVANCED-minus-BASIC contrast is **−0.0301**; the differences of pooled family means are **−0.0343** (Advanced) and **−0.0482** (Development) against `TRADITIONAL_OUTPUT` 0.4785; only **3 of 16** advanced and **6 of 16** development members clear the midpoint; the cell-level sign is positive in only **20 of 48** cells; and an advanced feature is the top feature of its cell in **0 of 48** cells.
*Sources: §18.4, §18.5, §18.7, §18.8; `advanced_vs_traditional_contrast.csv`, `individual_feature_stats.csv`.*

**(2) `partial support`.**
Basis: **DEF +0.1192**, sign-uniform across **all 3 algorithms and all 4 horizons**; GK **+0.0067**; **five of the six strongest DEF professional features are advanced**; and specific indicators are highly prominent irrespective of their family mean — `Accurate progressive passes, %` **0.6930** and above the midpoint in **11 of 12** cells; `xG against per 90` **0.7292** and above midpoint in **3 of 3**; `Prevented goals per 90` **0.5752** in **7 of 9**; MID `trend_padj_interceptions` **0.8153** (#1 of 28 professional); GK `trend_clean_sheet_rate` **0.7857** (#2 of 16 professional).
*Sources: §18.4, §18.5, §18.8, §18.10; `contrast_consistency.csv`, `individual_feature_rank_within_position.csv`.*

**(3) `position-dependent support`.**
Basis: the **sign of the contrast is itself a function of position**, and uniformly so **inside** each position — GK +0.0067 and DEF +0.1192 against MID −0.1289 and FWD −0.1175, with MID negative in 0 of 3 algorithms and 0 of 4 horizons and DEF positive in 3 of 3 and 4 of 4. Component D mirrors it: MID 0.4904 and GK 0.4740 against DEF 0.3749 and FWD 0.3925.
*Sources: §18.4, §18.7, §20; `contrast_consistency.csv`.*

### 18.12 Why the verdict is mixed — in substantive terms

**Not because "the mean is below 0.5".** The substantive reasons, which the manuscript should give:

1. **The direction reverses by position, and does so cleanly.** DEF is pro-advanced with sign uniformity in every algorithm and every horizon; MID is anti-advanced with the same uniformity in the opposite direction. A single pooled verdict cannot represent two internally consistent opposite results.
2. **Breadth is limited within Component A.** 3 of 16 eligible members above the midpoint, a 0.44 spread, and an advanced feature at rank 1 in 0 of 48 cells. The family is diffuse (leave-one-out shift only −0.0025), so the low mean is not caused by one weak member.
3. **Component D is internally uneven.** Professional-performance and market-value development carry it (0.4743, 0.5213) while role (0.3575) and tier (0.1640) development contribute almost nothing.
4. **The strongest single professional indicator is traditional.** `Conceded goals per 90` at 0.8061, the only professional feature to reach rank 1 of its cell.
5. **But the pro-H2 evidence is real where it exists**, and strengthened by the corrected 17-versus-22 taxonomy: widening ADVANCED from 6 to 17 members raised DEF to **0.5444** pooled (above the midpoint) and made five of DEF's six strongest professional features advanced. **This is reported honestly as a strengthening, not as a change of verdict.**

> **So evidence for H2 exists, but it is uniform neither across positions nor across indicators.**

**Also honest:** `mixed` is not a failure of the study. PLAN §22.2 states explicitly that a non-supporting or mixed result is a valid research outcome, and the three-label rule was frozen before any SHAP value existed.

### 18.13 The read-only MID / FWD audit — verified, no defect found

The MID and FWD anti-advanced results were audited against the frozen pipeline and data rather than explained after the fact. **No defect was found and no stage is invalid.** The audit is read-only: no sealed TEST prediction was re-evaluated to investigate surprise.

| Area | Finding |
|---|---|
| **5A Feature construction** | correct: per-90 denominators are the player's own consolidated minutes; no missingness in the probed MID/FWD metrics; **no swapped source columns** — `xG per 90` ↔ `Non-penalty goals per 90` correlate +0.70…+0.92 and `xA per 90` ↔ `Assists per 90` +0.65…+0.90 as expected, while the FWD cross-pairs (xG↔Assists, xA↔NPG) sit at +0.088 and −0.014 |
| **5B Position composition** | sub-positions (DMF / CMF / AMF / wide) are **not present in any frozen artefact**, so the frozen coarse-position definition was **not changed**; heterogeneity was instead quantified by in-group dispersion — MID `Non-penalty goals per 90` CV **0.803** and `Crosses per 90` 0.816 against `Passes per 90` 0.256 and `Progressive passes per 90` 0.308; MID NPG dispersion 0.803 against FWD 0.451; and **36.9% of MID players** have `pos_dominant_share` below 1.0 |
| **5C Feature selection** | **none of the 17 MID / 13 FWD probed metrics failed to enter any model.** The low ranks are therefore an **attribution** finding, not a selection finding (§17.6 taxonomy (3), not (1) or (2)) |
| **5D Correlation / redundancy** | the named near-duplicate pairs are those of §8.3; `mv_log_last_horizon` correlates only **+0.08 to +0.41** with MID/FWD performance metrics, so **there is no collinearity-suppression story** |
| **5E SHAP verification** | **all 24 MID/FWD (cell x algorithm) combinations reconstruct exactly**: E07 feature set and order match, additivity PASS, `importance_sum` reproduces to 1e-9, ranks are a permutation of 1..n, and percentiles are reproducible from the ranks |
| **5F Signed SHAP** | coherent: age unanimous (+Regular / −Elite); market value and tier-1 minutes share unanimous in the opposite direction; MID `Shots per 90`, `Non-penalty goals per 90`, `Progressive passes per 90` and FWD `Assists per 90`, `trend_xg` all coherent. **`xG per 90` flips sign between algorithms** — the most collinear feature in the pool |

> **No causal suppression is claimed, and no causal mediation is claimed.** The audit rules out a data or implementation defect; it does not convert a SHAP attribution into a causal statement.

**Interpretation of the MID and FWD results, supported by that audit.** `xG per 90` in MID loses the correlation screen to `Non-penalty goals per 90` at RS1_5 (|r| 0.92285) and ranks 0.2867 where it survives; MID advanced members are selected throughout and simply rank low, so **this is not a coverage artefact**. In FWD, `xA per 90` is **PERSISTENT 4/4 and rising across the window** (0.4286, 0.6458, 0.6569, 0.6471) and `xG per 90` is **BROAD 3/4 and also rising** (0.3452, 0.4583, 0.5098) before being pruned at RS1_5 against `Non-penalty goals per 90` at |r| 0.90282 — **removed for redundancy, not weakness: it passed the ANOVA screen in 10 of 10 folds with mean F 19.80.** At RS1_5 the xG *trend* outranks the xG *level*, which by then is pruned entirely. And `Conceded goals per 90` in GK **strengthens monotonically across the window** (0.6666, 0.7460, 0.9090, 0.9027).

### 18.14 Separating career-trajectory importance from football-performance intuition

A feature can be central to football performance and still rank low here, for reasons the audit supports rather than invents:

- **The target is a career-trajectory class read from a later window**, not current ability. Features that discriminate *within* a cohort of already-selected professionals need not discriminate *between* eventual trajectory classes.
- **Correlation pruning removes redundancy, not importance.** `xG per 90` at RS1_5 is the clearest case: high F, retained in 10 of 10 ANOVA folds, removed only because `Non-penalty goals per 90` carries nearly the same variance.
- **SHAP distributes attribution among correlated survivors.** Where two near-duplicates both survive, each receives a share; the sign instability of `xG per 90` across algorithms is the signature of exactly this.
- **Position cohorts are heterogeneous.** MID pools defensive midfielders with attacking midfielders (in-group dispersion 0.803 on non-penalty goals), so an attacking metric is informative for part of the cohort and noise for the rest.
- **The within-position candidate pool differs.** MID has 14 eligible BASIC members against 9 ADVANCED, so the comparison is between differently sized and differently specialised sets.

**None of these is used as an automatic excuse.** Each is tied to a specific verified audit finding in §18.13.

### 18.15 Read-only diagnosis — FWD `inj_days_out_horizon`

The single most counter-intuitive individual result in the study, audited read-only from frozen TRAIN and stage artefacts. **No upstream stage is invalid and no defect was found.**

| Question | Answer |
|---|---|
| Where is it eligible? | **FWD_RS1 only** — RF rank 3, XGB rank 4, MLP rank 10 of 29; mean rank percentile **0.8333**, which makes it **#2 of 39** FWD features on conditional-on-selection mean |
| Coverage class | **LIMITED 1/4** |
| Why absent at the other three horizons? | removed by the **ANOVA screen**, not by correlation pruning and not by missingness. F falls from **2.754** at RS1 to **0.104 / 0.152 / 0.106** at RS1_2 / RS1_3 / RS1_5 — far below `F > 0.4`. In every row, `survived ANOVA` = `survived corr` = `retained` |
| Missingness | **none at any horizon** |
| What changes across horizons? | the **zero rate falls 54.3% → 28.9% → 20.5% → 8.5%**, and the class means converge to 149.4 / 151.1 / 148.1 days at RS1_5. At RS1 the variable separates "has any documented injury" from "has none"; by RS1_5 almost everyone has some documented absence and the variable stops discriminating |
| Direction (signed SHAP) | **unanimous across all three algorithms**: more documented injury days pushes **away from Regular and toward Elite** (correlations −0.708 / −0.687 / −0.821 with the Regular channel and +0.733 / +0.689 / +0.885 with the Elite channel). The Superstar channel is unstable, on 3 true held-out Superstars |
| Is it a proxy? | **substantially, yes.** At RS1 it correlates **+0.220** with `Shots per 90`, **+0.215** with `xG per 90` and **+0.189** with `mv_log_last_horizon` — a documentation/prominence channel: a more prominent player at a bigger club has his absences recorded. By RS1_5 it correlates **−0.372** with `minutes_share_horizon` |
| Verdict | a **limited-horizon finding with a substantial proxy component**. Not missingness, not a construction error, not a selection bug |

> **This must therefore NOT be written as "injury burden is the second most important feature for forwards".** The defensible statement is: *in the single-season horizon only, documented injury days are among the strongest features for forwards, and the signed attribution together with its correlations with shot volume, expected goals and market value indicates it operates substantially as a proxy for player prominence rather than as an injury-burden effect.* Recall also §5.5: **injury days are a documented lower bound** — a zero means nothing documented.

---

## 19. H2B — market-valuation information

### 19.1 Status, hypothesis and methodological reading

> ## **H2B — Market-valuation information is a consistently prominent explanatory signal for predicting long-term football career trajectory.**

| Property | Statement |
|---|---|
| Status | a **declared EXTENSION** under PLAN §23 |
| Part of the NBA parallel? | **no** — market valuation has no NBA analogue (category **C**) |
| A primary result? | **no**. It is reported separately and is folded into nothing — not into H1, not into H2, not into the primary results |
| Verdict vocabulary | the same three labels, with **no counting threshold and no significance test** |
| Evidence base | the same frozen E14 SHAP rank percentiles, same eligibility rule (§17.6). **No model rerun and no SHAP recomputation** |

**The methodological reading matters.** H2B is a claim about **prominence**: that market-valuation information is **consistently prominent**. It is **not** a claim of superiority over any other family, and it is **not** an incremental-value claim. An earlier draft of the analysis rested on uniform superiority over `ADVANCED_PERFORMANCE`; that does not follow from the wording and was rejected. The verdict rests instead on a **five-component prominence package**, stated before the result was read.

### 19.2 Verdict

> ## **`consistent evidence supporting H2B`**

Resting on **5 of 5** components of the prominence package being consistent:

| # | Component | Result | Consistent? |
|---:|---|---|:-:|
| 1 | standing among the six families | **rank 1 of 6** pooled | **yes** |
| 2 | rank-percentile level | **0.6241** observation-weighted, median 0.7143 | **yes** |
| 3 | Top-3 prominence | Top-3 in **47 of 48 cells** (Top-5 also 47 of 48) | **yes** |
| 4 | selection frequency and stability | present in all 16 final sets via `mv_log_last_horizon`; family per-fold retention high (§19.5) | **yes** |
| 5 | focal contrast vs `TRADITIONAL_OUTPUT` | **+0.1578** overall, positive in 4/4 positions, 4/4 horizons, 3/3 algorithms | **yes** |

### 19.3 Family-level standing

| Quantity | Value |
|---|---|
| Pooled family rank | **1 of 6** |
| Per-position family rank | **GK 1, DEF 1, MID 2, FWD 2** — `PHYSICAL_DEMOGRAPHIC` leads MID and FWD |
| Mean rank percentile, **observation-weighted** (177 member-observations) | **0.624146** |
| Mean rank percentile, **cell-weighted** (48 cells) | **0.626283** |
| Median of member-observations | 0.7143 |
| Interquartile range | 0.3235 – 0.9545 |
| Top-3 presence | **47 of 48 cells** |
| Top-5 presence | **47 of 48 cells** |

**The two means are labelled distinctly and are not a discrepancy:** 0.624146 averages over the 177 (feature, cell) member-observations; 0.626283 averages the per-cell family mean over the 48 cells. Different estimands, both published.

### 19.4 Contrasts

**Focal contrast — Market vs BASIC / `TRADITIONAL_OUTPUT`: +0.1578 overall.**

| Scope | Market − BASIC |
|---|---:|
| **Overall** | **+0.1578** |
| GK | +0.1526 |
| DEF | +0.1570 |
| MID | **+0.1951** |
| FWD | +0.1264 |
| RF | **+0.1993** |
| XGB | +0.1037 |
| MLP | +0.1703 |
| RS1 | +0.1485 |
| RS1_2 | **+0.0782** |
| RS1_3 | +0.1943 |
| RS1_5 | **+0.2102** |

**Every aggregate is positive — 4 of 4 positions, 4 of 4 horizons, 3 of 3 algorithms — and the cell-level sign is positive in 39 of 48 cells.** The 9 negative cells are GK 2, DEF 2, MID 2, FWD 3.

**Strict within-position subgroup uniformity is FALSE.** 7 of 8 subgroup checks agree; the exception is FWD x horizon (3 positive, 1 negative), driven by **FWD x RS1_2 = −0.0136**.

**Secondary contrast — Market vs ADVANCED (the full 17-member family): +0.1879 overall, and positive in all four positions.**

| Scope | Market − ADVANCED |
|---|---:|
| Overall | **+0.1879** |
| GK | +0.1459 |
| DEF | **+0.0379** |
| MID | +0.3240 |
| FWD | +0.2439 |
| cell-level sign | positive in **40 of 48** cells |

> **This secondary contrast is NOT a necessary condition for H2B.** It is reported because it is informative, and with one important provenance note: under the superseded **version-1 six-member** advanced definition this contrast was **negative in GK and DEF**. Widening the comparator to the full 17-member advanced family removed both negatives. **So this particular qualification is weaker than it was, and the change is in the comparator rather than in any market-valuation quantity.** The 17-member comparator is the current authoritative one; old position-specific H2B statements based on the 6-member comparator are superseded (Appendix C.2).

### 19.5 All five Market indicators, individually — complete

| # | Feature | cells | **mean pct** | median | Top-3 | Top-5 | above midpoint | in final sets | per-fold retention | family mean **excluding** it | **shift** |
|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 1 | **`mv_log_last_horizon`** | **48** | **0.9820** | **1.0000** | **47** | **47** | **48 / 48** | **16 / 16** | **1.0000** | 0.4910 | **−0.1332** |
| 2 | `mv_vs_prior_peak_horizon` | 18 | **0.6335** | 0.7782 | 3 | 5 | 12 / 18 | 6 / 16 | 0.8344 | 0.6231 | −0.0011 |
| 3 | `prior_max_paid_transfer_fee_log_horizon` | 45 | **0.5857** | 0.6364 | 4 | 8 | 31 / 45 | 15 / 16 | 0.9094 | 0.6373 | **+0.0131** |
| 4 | `mv_recent_change_horizon` | 30 | 0.4540 | 0.4773 | 0 | 2 | 13 / 30 | 10 / 16 | 0.7333 | 0.6589 | **+0.0347** |
| 5 | **`prior_paid_transfers_horizon`** | 36 | **0.3322** | 0.2367 | 0 | 2 | 10 / 36 | 12 / 16 | 0.7047 | 0.6987 | **+0.0745** |

**Per position, all five members** (mean rank percentile, with within-position rank among all features):

| Feature | GK (of 29) | DEF (of 40) | MID (of 41) | FWD (of 39) |
|---|---|---|---|---|
| `mv_log_last_horizon` | **0.9533 (#1)** | **0.9883 (#1)** | **0.9924 (#1)** | **0.9940 (#1)** |
| `mv_vs_prior_peak_horizon` | 0.7917 (#4) | 0.4939 (#18) | 0.5991 (#8) | 0.8235 (#3) |
| `prior_max_paid_transfer_fee_log_horizon` | 0.5556 (#12) | 0.6696 (#7) | 0.5683 (#13) | 0.5417 (#17) |
| `mv_recent_change_horizon` | 0.4425 (#16) | 0.4378 (#25) | 0.5121 (#17) | 0.4375 (#25) |
| `prior_paid_transfers_horizon` | **0.1553 (#29 — last)** | 0.2237 (#38) | 0.3949 (#29) | 0.4977 (#23) |

*Source: `h2b/tables/TABLE_H2B3_member_drivers.csv` (60 rows = 5 members x {pooled, 4 positions, 4 horizons, 3 algorithms}); `h2b/tables/TABLE_H2B1_market_valuation_prominence.csv`; `h2b/tables/TABLE_H2B2_market_valuation_contrasts.csv`.*

### 19.6 The dominance of `mv_log_last_horizon` — state this very clearly

> ## **H2B is strongly supported, but the result is driven predominantly by `mv_log_last_horizon`.**

The evidence for that statement:

```
rank 1 of its cell                      in ALL FOUR positions
mean rank percentile                    0.9820  (median 1.0000)
Top-3 presence                          47 of 48 cells
Top-5 presence                          47 of 48 cells
above the 0.5 midpoint                  48 of 48 cells
reached the final feature set           16 of 16 datasets
E09 per-fold retention                  1.0000  -  every candidate fold, every dataset
per-position mean                       GK 0.9533, DEF 0.9883, MID 0.9924, FWD 0.9940
family mean WITH it                     0.6241  (rank 1 of 6)
family mean WITHOUT it                  0.4910  (rank 4 of 6)
shift                                   -0.1332
```

**It is the most horizon-stable and algorithm-stable feature in the entire study**: retained in every fold of every dataset, selected into every final set, and at or near rank 1 in every cell regardless of position, horizon or algorithm.

> **H2B is predominantly evidence about last-observed market value, not uniform strength of all market-information variables.**

**Removing it drops the family to 0.4910 — still above `TRADITIONAL_OUTPUT` (0.4785) and fourth of six, not below BASIC.** That is a meaningful fact in both directions and must be reported as stated: the family does not collapse, but it ceases to lead.

### 19.7 The five published qualifications that weaken H2B

1. **It is not first in every position.** `PHYSICAL_DEMOGRAPHIC` leads MID and FWD.
2. **The family-level result is prominent, but not every member is.** Two of five members sit below the midpoint on average (`mv_recent_change_horizon` 0.4540, `prior_paid_transfers_horizon` 0.3322), and `prior_paid_transfers_horizon` is the **last of 29** GK features.
3. **The comparison against ADVANCED is position-dependent** (+0.0379 in DEF against +0.3240 in MID), and under the superseded 6-member comparator it was negative in GK and DEF (§19.4).
4. **A quarter of member observations fall below percentile 0.3235** (the lower quartile), so prominence is far from universal within the family.
5. **Partial construct overlap with the target definition** — §19.8, the most consequential qualification.

### 19.8 The target-overlap limitation — do not bury this

> **The target definition itself contains market-value criteria.** `MV_ELITE` is one of the seven `DIRECT_ACHIEVEMENT` routes to Elite (best outcome-season positional world market-value rank <= 28, or mean positional percentile <= 0.60%); worldwide market standing is a Secondary Superstar criterion (`MV_STANDING`: Top 10 worldwide or Top 3 worldwide within position); and positional market-value rank appears in **both** branches of `ESTABLISHED_HIGH_LEVEL_PLAYER` (<= 70 and <= 100). The upstream design states explicitly that the Elite tier "deliberately includes league-independent market standing". Among the 12 Elites with no qualifying Top-Five season, `MV_ELITE` accounts for **9**, and **eight of the twelve are goalkeepers or defenders**, market standing being their main available route.

**What this is NOT: temporal leakage.** Predictors read market value only inside the input window (`RS <= H`, no future fallback, verified in the build leakage audit of §5.10); all class evidence is read inside RS6–10; **all 608 E08 leakage assertions and all 64 E10 leakage assertions passed.** A market valuation observed in Research Season 2 is not a market valuation observed in Research Season 8.

**What this IS: partial construct overlap.** The predictor and the outcome draw on the same underlying construct — market assessment of the player — measured at two different times. Early market value is informative about later market value partly because market valuation is persistent, and later market value is one route into the outcome classes.

**The consequences for the manuscript, stated exactly:**

- The verdict is **retained, not downgraded**, because H2B is a statement about **SHAP prominence in the fitted models**, which is exactly what was measured.
- **H2B must not be read as independent evidence that market value predicts pure football-development ability**, nor as independent causal evidence about football ability or development.
- The honest framing is: *market-valuation information, and in particular last-observed market value, is by far the most prominent explanatory signal in these models; part of that prominence reflects partial construct overlap with the outcome definition rather than independent predictive insight.*

**The H2B question itself does not change** under the taxonomy correction. Only the quantities that depend on the comparator were recalculated (§19.4), and **no model was rerun and no SHAP value recomputed.**

### 19.9 H2B artefact set

30 files: `scripts/` 4 (`h2b_analysis.py`, `h2b_self_audit.py`, `h2b_verify_md.py`, `h2b_write_md.py`); `data/` 14; `tables/` 3 (`TABLE_H2B1_market_valuation_prominence.csv`, `TABLE_H2B2_market_valuation_contrasts.csv`, `TABLE_H2B3_member_drivers.csv`); `figures/` 3 (`H2B_F1_family_landscape.png`, `H2B_F2_contrasts.png`, `H2B_F3_member_drivers.png`); `audit/` 4; and 2 findings documents (`H2B_MARKET_VALUATION_ANALYSIS.md`, `H2B_FINDINGS.md`).

The H2B self-audit recomputes the six-family landscape independently from the frozen SHAP importance rows and requires agreement with E15's own family summaries to **1e-9 on all 30 shared scopes** (6 families x 5 scopes). **The H2B figures sit outside the E18 frozen set**, because H2B is a declared extension (§27.4).

---

## 20. Position-specific findings

One subsection per position, each self-contained for the Discussion. All feature values are conditional-on-selection mean rank percentiles within that position, with coverage classes attached. **No cross-position raw-rank ordering is implied or valid.**

### 20.1 Goalkeepers (GK)

| | |
|---|---|
| **Sample** | 135 players at every horizon (88 R / 37 E / 10 S); **TRAIN 108, TEST 27** (18 / 7 / 2) |
| **Candidates** | 30 pooled; 21 / 29 / 30 / 30 by horizon. Selected 17 / 22 / 23 / 25 |
| **K** | **8** — the only reduced K in the study |
| **Final models** | RS1 RF:00137 weight; RS1_2 MLP:00045 weight (inner 0.8266); RS1_3 MLP:00061 weight (0.8718); RS1_5 XGB:00400 smote (0.8939) |
| **Best sealed TEST** | **RS1_5 RF — macro ROC AUC 0.9257, macro AP 0.7568, macro F1 0.8024** (Regular 1.000/0.944/0.971; Elite 0.833/0.714/0.769; Superstar 0.500/1.000/0.667, ROC AUC 0.960) |
| **Worst sealed TEST** | RS1 LOGREG — macro ROC AUC 0.5291, the lowest cell in the study |
| **Horizon pattern** | 20 of 24 contrasts positive. **LOGREG gains +0.2871 ROC AUC full-span — the largest single contrast in the study.** RF and MLP dip at RS1→RS1_2 |
| **Algorithm pattern** | **Random Forest leads all four horizons on both co-primary metrics — the only clean sweep.** Consistent with the small-sample regime: every final GK RF model is `max_depth=10` with `max_leaf_nodes` 10 or 20 |

**Strongest overall features (top 8 of 29):**

| # | Feature | Family | cells | mean | Coverage |
|---:|---|---|---:|---:|---|
| 1 | `mv_log_last_horizon` | MARKET | 12 | **0.9533** | PERSISTENT 4/4 |
| 2 | `Conceded goals per 90` | **BASIC** | 12 | **0.8061** | PERSISTENT 4/4 |
| 3 | `tier1_minutes_share_horizon` | CONTEXT | 12 | 0.8014 | PERSISTENT 4/4 |
| 4 | `mv_vs_prior_peak_horizon` | MARKET (D.3) | 3 | 0.7917 | BROAD 1/2 |
| 5 | `trend_clean_sheet_rate` | **DEVELOPMENT** | 6 | **0.7857** | BROAD 2/3 |
| 6 | `age_at_first_observed_rs` | PHYSICAL | 12 | 0.7836 | PERSISTENT 4/4 |
| 7 | `minutes_per_appearance_horizon` | CONTEXT | 12 | 0.7394 | PERSISTENT 4/4 |
| 8 | `xG against per 90` | **ADVANCED** | 3 | 0.7292 | **LIMITED 1/4 ⚠** |

- **Strongest BASIC:** `Conceded goals per 90` **0.8061**, #2 of 29, best rank **1**, Top-3 in 5 cells. It **strengthens monotonically across the window**: 0.6666 (RS1), 0.7460, 0.9090, 0.9027. The strongest professional feature in either family anywhere in the study.
- **Strongest ADVANCED:** `xG against per 90` **0.7292** (3/3 cells above midpoint) — but **LIMITED 1/4**, because it loses correlation pruning to `Conceded goals per 90` at |r| 0.901–0.916 at the other three horizons (§8.3). Next: `Aerial duels won, %` 0.5798 (BROAD 3/4) and `Prevented goals per 90` 0.5752 (BROAD 3/4, 7/9 above midpoint). **Weakest advanced:** `clean_sheet_rate` 0.2929 (1 of 12 cells above midpoint) and `Save rate, %` 0.3620 — both PERSISTENT 4/4, so these are genuine attribution findings, not coverage artefacts.
- **Strongest DEVELOPMENT:** `trend_clean_sheet_rate` **0.7857** (#2 of 16 professional, RS1_2 0.9048, RS1_3 0.6667) and `trend_save_rate` 0.6032 (RS1_2 0.4286, RS1_5 0.7778), both BROAD 2/3. GK development pooled **0.4740**, second-highest of the four positions.
- **Market result:** family rank **1 of 6** in GK; `mv_log_last_horizon` #1 of 29 at 0.9533; `mv_vs_prior_peak_horizon` #4 at 0.7917; but `prior_paid_transfers_horizon` is **last of 29** at 0.1553.
- **Misclassification:** 31 of 380 case rows — shape C 22, shape A 5, shape B 4. The **lowest** shape-B count of the four positions.
- **H2 contrast:** **+0.0067**, the narrowest of the four positions, and **not sign-uniform** (2 of 3 algorithms positive, 2 of 4 horizons).

> **Manuscript interpretation.** In goalkeepers, the traditional outcome metric (`Conceded goals per 90`) and **development** carry the professional signal; the advanced analogue (`xG against per 90`) is strong where it survives but is pruned as redundant at three of four horizons, and the two advanced rate metrics (`Save rate, %`, `clean_sheet_rate`) are consistently weak despite 4-of-4 coverage. **Development is the real goalkeeping story**: two of the four strongest professional features are trends. Everything here rests on 135 players and 27 held-out cases, including 2 Superstars — the smallest evidence base in the study.

### 20.2 Defenders (DEF)

| | |
|---|---|
| **Sample** | 795 / 804 / 801 / 812 by horizon; **TRAIN 635–649, TEST 160–163** |
| **Candidates** | 40 pooled; 30 / 39 / 40 / 40. Selected 26 / 30 / 36 / 39 |
| **Final models** | RS1 XGB:00052 smote (inner 0.8515); RS1_2 RF:00129 weight (0.8531); RS1_3 XGB:00439 weight (0.8881); RS1_5 XGB:00045 weight (0.9051) |
| **Best sealed TEST** | **RS1_5 RF — macro ROC AUC 0.8575, macro AP 0.5456** |
| **Horizon pattern** | 17 of 24 positive — the **weakest** of the four. **All four algorithms are negative at RS1→RS1_2 on ROC AUC** (LOGREG −0.0662, XGB −0.0540, MLP −0.0167, RF −0.0138), then recover. Smallest full-span gains (+0.0495 to +0.1033 ROC AUC; LOGREG AP only +0.0094) |
| **Algorithm pattern** | RF leads 3 of 4 on ROC AUC, but **MLP leads AP at RS1_2 (0.4617) and RS1_3 (0.5133)** |

**Strongest overall features (top 8 of 40), all PERSISTENT 4/4:**

| # | Feature | Family | mean |
|---:|---|---|---:|
| 1 | `mv_log_last_horizon` | MARKET | **0.9883** |
| 2 | `age_at_first_observed_rs` | PHYSICAL | **0.9551** |
| 3 | `tier1_minutes_share_horizon` | CONTEXT | 0.8057 |
| 4 | `Accurate progressive passes, %` | **ADVANCED** | **0.6930** |
| 5 | `minutes_share_horizon` | CONTEXT | 0.6912 |
| 6 | `PAdj Interceptions` | **ADVANCED** | 0.6746 |
| 7 | `prior_max_paid_transfer_fee_log_horizon` | MARKET | 0.6696 |
| 8 | `Progressive passes per 90` | **BASIC** | 0.6605 |

- **Strongest ADVANCED:** `Accurate progressive passes, %` **0.6930** — **#1 of 27 DEF professional features and #4 of all 40**, PERSISTENT 4/4, above midpoint in **11 of 12** cells, rising across the window (0.6933, 0.5747, 0.7143, 0.7895). Then `PAdj Interceptions` 0.6746, `xG per 90` 0.6224, `PAdj Sliding tackles` 0.5967, `Defensive duels won, %` 0.5434.
- **Strongest BASIC:** `Progressive passes per 90` 0.6605 (#3 professional), `Passes per 90` 0.5418, `Yellow cards per 90` 0.4686.
- **Contrary advanced evidence, published:** `Accurate crosses, %` **0.3274**, **#24 of 27** professional features, 2 of 9 cells above midpoint, best rank 11 — and the only DEF feature with structural missingness (§5.9).
- **Strongest DEVELOPMENT:** `minutes_share_trend_horizon` **0.5322** (BROAD 2/3, #8 professional), `trend_aerial_won_pct` 0.4687, `trend_xa` 0.4331. DEF development pooled **0.3749 — the weakest of the four positions.** `tier_direction_horizon` is **#39 of 40** at 0.1602, and `trend_progressive_passes` only 0.2812 (#36 of 40).
- **Market result:** family rank **1 of 6**; `mv_log_last_horizon` #1 at 0.9883; `prior_max_paid_transfer_fee_log_horizon` #7 at 0.6696 — its best position.
- **Misclassification:** **148 of 380 case rows, the most of any position** — shape B 79 (true Regular predicted Superstar), shape C 57, shape A 12. Peak rates: DEF_RS1 LOGREG shape B 15 of 160 (9.375%), DEF_RS1_3 LOGREG 14 of 161 (8.70%).
- **Per-class note:** DEF_RS1_5 RF reaches Superstar ROC AUC **0.9670** with Superstar **F1 = 0.000** — the clearest instance of the §12.3(b) pattern.
- **H2 contrast:** **+0.1192, positive and sign-uniform in every algorithm (3 of 3) and every horizon (4 of 4).**

> **Manuscript interpretation.** Defenders give the **clearest pro-H2 result in the study**. The contrast is positive and uniform in every subgroup; the pooled advanced family mean reaches **0.5444**, above the scale midpoint and the only position where it does; **five of the six strongest professional features are advanced** (progressive-pass accuracy, possession-adjusted interceptions, expected goals, possession-adjusted tackles, defensive-duel success); and the 17-member taxonomy strengthens this rather than weakening it. The counterweight is that DEF **development** is the weakest of the four positions, so defenders support Component A and not Component D — and that DEF carries the largest number of extreme misclassifications.

### 20.3 Midfielders (MID)

| | |
|---|---|
| **Sample** | 681 / 664 / 658 / 655; **TRAIN 545–525, TEST 130–136** |
| **Candidates** | 41 pooled; 32 / 40 / 41 / 41. Selected 23 / 35 / 38 / 38 |
| **Final models** | RS1 XGB:00094 smote (inner 0.7160); RS1_2 XGB:00083 weight (0.7762); RS1_3 RF:00135 weight (0.8461); RS1_5 RF:01347 weight (0.9190) |
| **Best sealed TEST** | **RS1_5 RF — macro ROC AUC 0.9012, macro AP 0.6001.** LOGREG at RS1_5 has the higher macro F1 (0.6088 vs 0.5046) and macro recall (0.7393) |
| **Horizon pattern** | **24 of 24 positive — the cleanest H1 result in the study.** Largest gain RF ROC AUC +0.2240 full-span; XGB +0.1073 even at the shortest step |
| **Algorithm pattern** | the most algorithm-dependent position: **MLP leads RS1 and RS1_3, XGB leads RS1_2, RF leads RS1_5** |

**Strongest overall features (top 8 of 41):**

| # | Feature | Family | cells | mean | Coverage |
|---:|---|---|---:|---:|---|
| 1 | `mv_log_last_horizon` | MARKET | 12 | **0.9924** | PERSISTENT 4/4 |
| 2 | `age_at_first_observed_rs` | PHYSICAL | 12 | **0.9412** | PERSISTENT 4/4 |
| 3 | `tier1_minutes_share_horizon` | CONTEXT | 12 | 0.9192 | PERSISTENT 4/4 |
| 4 | `trend_padj_interceptions` | **DEVELOPMENT** | 6 | **0.8153** | BROAD 2/3 |
| 5 | `minutes_share_horizon` | CONTEXT | 9 | 0.7482 | BROAD 3/4 |
| 6 | `Shots per 90` | **BASIC** | 12 | 0.6589 | PERSISTENT 4/4 |
| 7 | `Non-penalty goals per 90` | **BASIC** | 12 | 0.6331 | PERSISTENT 4/4 |
| 8 | `mv_vs_prior_peak_horizon` | MARKET (D.3) | 6 | 0.5991 | PERSISTENT 2/2 |

- **Strongest DEVELOPMENT and the position's headline professional feature:** `trend_padj_interceptions` **0.8153** — **#1 of 28 MID professional features and #4 of all 41**, present only at RS1_3 (0.7837) and RS1_5 (0.8468), **BROAD 2/3**. A genuine **late-window** signal: the *change* in possession-adjusted interceptions across the early career outranks every current-performance metric in midfielders. Then `trend_progressive_passes` 0.5693 (PERSISTENT 3/3, RS1_2 0.8431) and `trend_xg` 0.5564 (PERSISTENT 3/3). MID development pooled **0.4904 — the strongest of the four positions.**
- **Strongest BASIC:** `Shots per 90` 0.6589 (#2 professional, #6 of 41), `Non-penalty goals per 90` 0.6331, `Aerial duels per 90` 0.5758, `Assists per 90` 0.5715.
- **Strongest ADVANCED:** `Defensive duels won, %` **0.5809** (#4 professional, #9 of 41) — but **LIMITED 2/4** (RS1_2 0.4412, RS1_3 0.7207). Then `Accurate passes, %` 0.5205 (PERSISTENT 4/4) and `Accurate long passes, %` 0.4771. **2 of 9** advanced members above the midpoint.
- **Contrary advanced evidence, published:** `xA per 90` **0.2302** (#38 of 41, PERSISTENT 4/4 — selected everywhere and ranks near the bottom), `Successful dribbles, %` 0.2422, `Aerial duels won, %` 0.2768 (PERSISTENT 4/4, remarkably stable at 0.2613–0.2941), `xG per 90` 0.2867 (BROAD 3/4; pruned at RS1_5 against `Non-penalty goals per 90` at |r| 0.92285), `PAdj Sliding tackles` 0.3160, `PAdj Interceptions` 0.3334 — note the **level** of possession-adjusted interceptions ranks #33 of 41 while its **trend** ranks #4.
- **Market result:** family rank **2 of 6** (behind `PHYSICAL_DEMOGRAPHIC`); `mv_log_last_horizon` #1 at **0.9924**; the Market-vs-BASIC contrast is **largest here, +0.1951**, and Market-vs-ADVANCED is largest here too, **+0.3240**.
- **Misclassification:** 141 of 380 case rows — shape B 67, shape C 59, shape A 15. Highest single rate in the study: MID_RS1_3 LOGREG shape B **16 of 130 = 12.31%**, and MID_RS1 LOGREG 16 of 136 = 11.76%.
- **H2 contrast:** **−0.1289, negative and sign-uniform in every algorithm (0 of 3 positive) and every horizon (0 of 4).**

> **Manuscript interpretation.** Midfielders invert the defender result, and the audit (§18.13) establishes that **this is not a coverage artefact**: the advanced members are selected throughout — several are PERSISTENT 4/4 — and simply rank low. The live H2 signal in midfielders is **developmental, not advanced-current**: the single strongest professional feature in the position is a trend, and three of the eight strongest professional features are trends. **In midfielders the developmental component carries H2, not the advanced-current one.** The position is also the one where the level-versus-trend distinction matters most — possession-adjusted interceptions rank #33 as a level and #4 as a trend.

### 20.4 Forwards (FWD)

| | |
|---|---|
| **Sample** | 490 / 498 / 507 / 499; **TRAIN 392–404, TEST 98–103** |
| **Candidates** | 39 pooled; 30 / 38 / 39 / 39. Selected 29 / 33 / 35 / 35 |
| **Final models** | RS1 XGB:00392 smote (inner 0.8098); RS1_2 LOGREG:00000 smote (0.7793); RS1_3 RF:00503 weight (0.8712); RS1_5 RF:00942 smote (0.8876) |
| **Best sealed TEST** | **RS1_5 RF — macro ROC AUC 0.9071, macro F1 0.7613**; and **RS1_5 XGB — macro AP 0.8374, the best average precision in the study**, with Superstar ROC AUC **0.9958** and Superstar AP **0.9267** |
| **Horizon pattern** | 18 of 24 positive: strong on ROC AUC (10/12), mixed on AP (8/12). **XGB AP gains +0.3490 full-span — the largest AP gain anywhere.** LOGREG AP **falls** −0.0562 full-span and MLP AP is negative at both shorter contrasts (−0.1228, −0.0849) |
| **Algorithm pattern** | RF leads 3 of 4 on ROC AUC; **XGB leads AP at the two longest horizons**; **LOGREG leads FWD_RS1 on both metrics** (0.7931 / 0.6274) and leads AP at RS1_2 — the only position a simple linear model leads |

**Strongest overall features (top 8 of 39):**

| # | Feature | Family | cells | mean | Coverage |
|---:|---|---|---:|---:|---|
| 1 | `mv_log_last_horizon` | MARKET | 12 | **0.9940** | PERSISTENT 4/4 |
| 2 | `inj_days_out_horizon` | CONTEXT | 3 | **0.8333** | **LIMITED 1/4 ⚠** |
| 3 | `mv_vs_prior_peak_horizon` | MARKET (D.3) | 3 | **0.8235** | BROAD 1/2 |
| 4 | `age_at_first_observed_rs` | PHYSICAL | 12 | 0.7358 | PERSISTENT 4/4 |
| 5 | `Shots per 90` | **BASIC** | 12 | **0.7333** | PERSISTENT 4/4 |
| 6 | `Passes per 90` | **BASIC** | 12 | 0.6907 | PERSISTENT 4/4 |
| 7 | `tier1_minutes_share_horizon` | CONTEXT | 12 | 0.6662 | PERSISTENT 4/4 |
| 8 | `Passes to penalty area per 90` | **BASIC** | 12 | 0.6630 | PERSISTENT 4/4 |

- **Strongest BASIC, and the strongest professional feature in the position:** `Shots per 90` **0.7333**, #1 of 26 professional features and **#5 of all 39**, PERSISTENT 4/4. Then `Passes per 90` 0.6907, `Passes to penalty area per 90` 0.6630, `Non-penalty goals per 90` 0.6132, `Offensive duels per 90` 0.6030, `Assists per 90` 0.5934.
- **Strongest ADVANCED:** `Aerial duels won, %` **0.6031** (#5 professional, BROAD 3/4) and `xA per 90` **0.5946** (#7 professional, **PERSISTENT 4/4 and rising across the window**: 0.4286, 0.6458, 0.6569, 0.6471).
- **`xG per 90` in forwards — the case that needs careful wording.** Mean **0.4378**, #14 of 26 professional, **BROAD 3/4** and **rising** (0.3452, 0.4583, 0.5098). It is **pruned at RS1_5 against `Non-penalty goals per 90`** at |r| 0.90282 — **removed for redundancy, not weakness: it passed the ANOVA screen in 10 of 10 folds with mean F 19.80.** At RS1_5 the xG **trend** (`trend_xg` 0.7843 at that horizon) outranks the xG **level**, which by then is pruned entirely.
- **`xA per 90` versus `Assists per 90` in forwards** — a fair head-to-head, since the pair never reaches |r| 0.90 and both survive: advanced 0.5946 (PERSISTENT 4/4) against basic 0.5934. **Effectively tied**, with the advanced version marginally ahead.
- **Contrary advanced evidence, published:** `Defensive duels won, %` 0.2829 (#23 of 26 professional, BROAD 3/4, and as low as 0.0882 at RS1_5), `Accurate passes, %` 0.2879 (PERSISTENT 4/4), `Shots on target, %` 0.3083 (PERSISTENT 4/4, 1 of 12 cells above midpoint, 0.0119 at RS1), `PAdj Interceptions` 0.3279, `Successful dribbles, %` 0.3719. **2 of 8** advanced members above the midpoint.
- **Strongest DEVELOPMENT:** `mv_vs_prior_peak_horizon` **0.8235** (#3 of 39, BROAD 1/2), `trend_dribbles` 0.5533 (PERSISTENT 3/3, retention 1.000), `trend_xg` 0.5441 (BROAD 2/3, 0.7843 at RS1_5). FWD development pooled **0.3925**. Weakest: `trend_touches_in_box` 0.2692 (#36 of 39) and `trend_xa` 0.3056 (#32).
- **Market result:** family rank **2 of 6**; `mv_log_last_horizon` #1 at **0.9940, its highest value in any position**; `mv_vs_prior_peak_horizon` #3 at 0.8235. But the Market-vs-BASIC contrast is **smallest here, +0.1264**, and FWD x RS1_2 is the one negative subgroup (**−0.0136**).
- **Injury result:** `inj_days_out_horizon` is #2 of 39 on conditional mean — **but LIMITED 1/4, on 3 cells, with a substantial proxy component.** Full diagnosis in §18.15; the required wording is there.
- **Misclassification:** 60 of 380 case rows, the second-lowest — shape C 30, shape B 24, shape A 6.
- **Per-class note:** forwards contain the **best Superstar detection in the study** (RS1_5 XGB Superstar ROC AUC 0.9958, AP 0.9267; RS1_5 MLP Superstar F1 0.8000) **and** the most extreme liberal behaviour (RS1 LOGREG Superstar recall 1.000 at precision 0.231).
- **H2 contrast:** **−0.1175, negative in all four horizons, though only 2 of 3 algorithms.**

> **Manuscript interpretation.** In forwards the traditional volume metrics lead — shot volume, pass volume, passes into the box and non-penalty goals — while the advanced analogues sit mid-table, with two important nuances. First, the expected-assist metric is **effectively tied with assists** and is PERSISTENT and rising, so "traditional beats advanced" overstates the case at the individual level. Second, `xG per 90` is **not weak**: it rises across the window and is removed at the longest horizon for redundancy against non-penalty goals, by a pre-registered rule with an empty concept table — and at that horizon the xG **trend** is what carries the signal. Forwards also show the study's strongest Superstar discrimination and its sharpest co-primary metric disagreement, both at RS1_5.

---

## 21. Misclassification analysis

### 21.1 Methodology and the three error shapes

E16 exports the **extreme** errors — those that cross the full span of the ordered target — for **all four algorithms** in all 64 cells. Three shapes are defined, each evaluated **independently** per test row:

| Shape | Definition | Cases |
|:-:|---|---:|
| **A** | true **Superstar** predicted **Regular** | **38** |
| **B** | true **Regular** predicted **Superstar** | **174** |
| **C** | true **Superstar** predicted **not Superstar** | **168** |
| | **Total case rows** | **380** |

**Shape C overlaps shape A by construction and was deliberately NOT de-duplicated** — verified: every shape-A case also appears as a shape-C case. This mirrors the source study's three export files, so the three shapes must be reported as three views and **their counts must never be summed into a single "error count"**.

**What each case row contains:** `wyscout_id`, player name, position, horizon, algorithm, true class, predicted class, **all three class probabilities**, the player's value for **every feature in that dataset's final feature set**, and `shap_drivers`.

`shap_drivers` holds, for RF / XGB / MLP, the **top 3 features by absolute SHAP for the true class**, rendered `feature(signed_shap)` in descending order — **243 rows**. For Logistic Regression it holds the literal string **`SHAP = N/A`** — **137 rows** — because LogReg is excluded from SHAP by PLAN §17.2 and was **not** back-filled to populate E16 (§17.1).

Row ordering is deterministic: dataset, algorithm, shape A-B-C, then ascending signed-integer `wyscout_id`. Percentages use the **realized** test size of that dataset (range **27–163**).

> **Honest framing required by PLAN §18.1: because the realized per-dataset held-out minority counts are small (2–5 Superstars per cell), this is a CASE-STUDY section, not a statistical one.** It must not be reported as an error-rate analysis.

### 21.2 Which errors dominate, and the asymmetry

**Shape B (174) outnumbers shape A (38) by 4.6 to 1.** The models are far more willing to call a Regular a Superstar than to call a Superstar a Regular — a direct consequence of imbalance handling: both arms (SMOTE and inverse class-frequency weighting) deliberately inflate the minority classes, which raises minority recall at the cost of minority precision. The §12.3 per-class table shows the same thing from the other side (Superstar precision as low as 0.231 with recall 1.000).

**By algorithm — this is the sharpest pattern in E16:**

| Algorithm | Shape A | Shape B | Shape C | Total |
|---|---:|---:|---:|---:|
| **Logistic Regression** | **1** | **107** | 29 | **137** |
| MLP | 16 | 40 | 46 | 102 |
| XGBoost | 10 | 17 | 47 | 74 |
| Random Forest | 11 | 10 | 46 | 67 |

> **Logistic Regression produces 107 of the 174 shape-B errors (61%) but only 1 of the 38 shape-A errors.** With strong regularisation and class weighting it is the most liberal classifier in the study — it almost never misses a Superstar completely, and it pays for that with by far the most false Superstar calls. Random Forest is the mirror image: 10 shape-B errors, the fewest of any algorithm. **This is a decision-rule finding, not a ranking finding** — §22 shows the four algorithms are largely statistically indistinguishable on fold-level ranking metrics.

### 21.3 Distribution by position and horizon

| Position | Shape A | Shape B | Shape C | Total |
|---|---:|---:|---:|---:|
| **DEF** | 12 | **79** | 57 | **148** |
| MID | 15 | 67 | 59 | 141 |
| FWD | 6 | 24 | 30 | 60 |
| GK | 5 | 4 | 22 | 31 |

| Horizon | Shape A | Shape B | Shape C | Total |
|---|---:|---:|---:|---:|
| **RS1** | **18** | **59** | 44 | **121** |
| RS1_2 | 11 | 48 | 48 | 107 |
| RS1_3 | 3 | 43 | 41 | 87 |
| RS1_5 | 6 | 24 | 35 | 65 |

**Extreme errors fall monotonically as the observation window lengthens: 121 → 107 → 87 → 65, a 46% reduction from RS1 to RS1–5.** Shape A falls from 18 to 6 and shape B from 59 to 24. This is **independent corroboration of H1 from the error side**, on a quantity that is not one of the co-primary metrics.

**Position differences.** DEF and MID account for **289 of 380** case rows (76%), consistent with their being the two largest cohorts with the largest absolute Regular populations available to be mislabelled. GK has the fewest (31) and the lowest shape-B count (4) — but on only 27 held-out players, so the GK rate is not low.

### 21.4 The highest per-cell rates

| dataset_id | Algorithm | Shape | Cases / test size | % of realized test |
|---|---|:-:|---|---:|
| MID_RS1_3 | LOGREG | B | 16 / 130 | **12.31** |
| MID_RS1 | LOGREG | B | 16 / 136 | **11.76** |
| DEF_RS1 | LOGREG | B | 15 / 160 | 9.38 |
| DEF_RS1_3 | LOGREG | B | 14 / 161 | 8.70 |
| DEF_RS1_2 | LOGREG | B | 13 / 162 | 8.02 |
| GK_RS1 | LOGREG | C | 2 / 27 | 7.41 |
| GK_RS1 | MLP | A | 2 / 27 | 7.41 |
| GK_RS1 | MLP | C | 2 / 27 | 7.41 |
| GK_RS1_2 | LOGREG | C | 2 / 27 | 7.41 |
| GK_RS1_2 | RF | C | 2 / 27 | 7.41 |
| GK_RS1_2 | MLP | C | 2 / 27 | 7.41 |
| GK_RS1_3 | RF | C | 2 / 27 | 7.41 |
| GK_RS1_5 | XGB | C | 2 / 27 | 7.41 |
| FWD_RS1 | LOGREG | B | 6 / 98 | 6.12 |

*Source: `e18_freeze/results/tables/TABLE_H_misclassification.csv` (192 rows = 64 cells x 3 shapes). Complete table in Appendix A.8.*

The five highest rates are all **Logistic Regression shape B**, in MID and DEF. The GK entries at 7.41% are all **2 of 27**, which is the granularity of a 27-player held-out cohort with 2 Superstars — a single case moves the rate by 3.7 points.

### 21.5 Recurring hard cases

The ten players appearing most often across the 380 case rows (a player can recur across horizons, algorithms and shapes, so the maximum possible is 48):

| `wyscout_id` | Player | Appearances |
|---|---|---:|
| 334861 | M. Ødegaard | **25** |
| 161784 | João Cancelo | 20 |
| 276371 | Bruno Fernandes | 19 |
| 77294 | T. Courtois | 18 |
| 290253 | Rúben Dias | 18 |
| 102647 | G. Xhaka | 16 |
| 399768 | M. de Ligt | 15 |
| 35795 | D. Alaba | 14 |
| 408158 | D. Rice | 14 |
| 397869 | F. Valverde | 14 |

**Reading these as case studies, not as statistics.** Every one of these ten is a genuinely high-achieving career, so these are overwhelmingly **shape A and C** cases — true Superstars the models failed to identify from early-career data, recurring across several horizons and algorithms. Two recognisable profiles appear: **players whose early career was spent outside the Top Five or at a lower-profile club** before a major move, where the early feature vector looks like a solid Tier-2 or mid-table professional; and **defenders and goalkeepers**, whose route to the Superstar class runs through awards and market standing rather than production, and whose early professional metrics separate them least from the Regular cohort. The high-profile attacking midfielders in the list (Ødegaard, Bruno Fernandes) are exactly the left-truncation profile of §2.2 — observed from their entry into the universe, not from their true career start.

### 21.6 Confidence and probability characteristics

Each case row carries **all three class probabilities**, so the confidence of every extreme error is recoverable from the artefact. The structural facts that govern it are in §12.3: the `argmax` rule rarely selects Superstar (many cells have Superstar F1 = 0.000 at Superstar ROC AUC above 0.90), so shape-A and shape-C errors are typically **low-confidence Superstar predictions that lost to a higher Regular or Elite posterior**, rather than confident Regular predictions. **No aggregate probability statistic was computed over the case rows**, and none may be reported as if it had been.

### 21.7 The pooled confusion matrices

All 16 pooled 3x3 matrices (route 13.2.1 — pooled **hard labels**, which is legitimate because labels are categorical; §11.4). Rows are true classes, columns predicted, order Regular / Elite / Superstar. Every matrix totals 421 with row sums 332 / 74 / 15.

| Horizon | Algorithm | Matrix (R/E/S x R/E/S) |
|---|---|---|
| RS1 | LOGREG | [[234, 61, 37], [27, 24, 23], [0, 9, 6]] |
| RS1 | RF | [[291, 40, 1], [54, 18, 2], [7, 5, 3]] |
| RS1 | XGB | [[292, 32, 8], [49, 17, 8], [4, 7, 4]] |
| RS1 | MLP | [[285, 34, 13], [48, 20, 6], [7, 5, 3]] |
| RS1_2 | LOGREG | [[235, 73, 24], [31, 25, 18], [0, 9, 6]] |
| RS1_2 | RF | [[263, 61, 8], [38, 28, 8], [2, 11, 2]] |
| RS1_2 | XGB | [[287, 40, 5], [41, 26, 7], [4, 9, 2]] |
| RS1_2 | MLP | [[282, 39, 11], [43, 23, 8], [5, 8, 2]] |
| RS1_3 | LOGREG | [[251, 49, 32], [27, 31, 16], [0, 6, 9]] |
| RS1_3 | RF | [[301, 31, 0], [49, 23, 2], [1, 11, 3]] |
| RS1_3 | XGB | [[296, 33, 3], [39, 30, 5], [1, 10, 4]] |
| RS1_3 | MLP | [[299, 25, 8], [41, 27, 6], [1, 11, 3]] |
| RS1_5 | LOGREG | [[264, 54, 14], [19, 38, 17], [1, 4, 10]] |
| **RS1_5** | **RF** | **[[305, 26, 1], [24, 47, 3], [1, 8, 6]]** |
| RS1_5 | XGB | [[304, 27, 1], [30, 37, 7], [1, 11, 3]] |
| RS1_5 | MLP | [[285, 39, 8], [32, 29, 13], [3, 6, 6]] |

*Source: `e11_overall_horizon/overall_confusion_matrices/<HORIZON>_<ALGO>.csv`.*

**Four patterns worth a manuscript paragraph.**

1. **Elite recall improves most with the horizon.** Correct Elite predictions rise from 18 (RS1 RF) to **47** (RS1_5 RF) of 74 — from 24% to 64%. Superstar correct rises from 3 to 6 of 15.
2. **Logistic Regression is structurally different.** At RS1 it correctly places only 234 of 332 Regulars but **misses zero Superstars into Regular** (`[0, 9, 6]`), and it does this at every horizon. The §21.2 asymmetry is visible directly in the matrices.
3. **Superstars are most often misplaced into Elite, not Regular.** Across all 16 matrices the Superstar row's middle cell is usually the largest off-diagonal (e.g. RS1_3 RF `[1, 11, 3]`; RS1_5 XGB `[1, 11, 3]`). **The ordinal structure of the target is respected by the models even though it is never encoded** — which is a genuine finding and also the strongest argument for the ordinal-classifier future-work item (§23.3).
4. **The Elite row is the most diffuse at every horizon**, confirming §12.3(d) that Elite is the hardest class.

---

## 22. Statistical analysis

> **This is the only inferential analysis in the entire RAW study.** It tests one question — do the four algorithms differ? — and nothing else. There is no inferential test of H1, H2, H2B or H3, by design (PLAN §23).

### 22.1 Design

| Element | Decision |
|---|---|
| Question | within a dataset, do the four algorithms differ in performance across the cross-validation folds? |
| Test | **Friedman** omnibus (**A**), one per dataset per metric family |
| Metric families | **two, independent**: Macro F1 and Macro ROC AUC, each Holm-corrected **separately** (**A** — the paper's two families) |
| Blocks | the persisted **E08 outer validation folds**, rows ascending by `fold_index`, columns LOGREG / RF / XGB / MLP in frozen order |
| Blocks per test | **K = 8** for the four GK datasets, **K = 10** elsewhere |
| Inputs | `outer_fold_metrics.csv` and `cv_plan.csv` **only** |
| **TEST data** | **never used** |
| Multiple comparison | **Holm** across the 16 omnibus tests within each metric family (**C**) |
| Post-hoc | **Nemenyi** (`scikit_posthocs.posthoc_nemenyi_friedman`), only where the Holm-adjusted p < 0.05, at **α = 0.10** — the paper's 90% confidence level (**A**) |
| NaN rule (frozen) | any block row with a NaN in any column is dropped and counted; a dataset that cannot reach 3 usable rows is reported *not computable* with its reason |

**Why the blocks are genuinely paired.** All four algorithms were cross-validated on **one shared fold assignment** per dataset, persisted by `wyscout_id` (§10.1). Fold *k* is therefore the same set of players for all four algorithms, which is exactly the blocked structure the Friedman test requires. Using the sealed TEST results instead would give one observation per algorithm and no test at all.

**Holm implemented explicitly, not delegated:** sort ascending by `(p, dataset_order_index)`; `raw_i = min((m − i + 1) * p_(i), 1)`; then a running maximum to enforce monotonicity. **Both raw and adjusted p are reported.**

**Data quality: 0 rows dropped, and all 32 tests computable.**

### 22.2 Complete results — all 32 omnibus tests

> **NORMALIZED identities for this table (Appendix E.5, E17 block).** The
> `f1` family is **Macro F1** — the E08 input is filtered to
> `class == 'macro'`. Friedman χ² = `friedman_statistic__macro_f1` /
> `__macro_roc_auc` (**E17-01**, **E17-04**); p raw = `friedman_p_raw__…`
> (**E17-02**, **E17-05**); p Holm = `friedman_p_holm_adjusted__…`
> (**E17-03**, **E17-06**). All six are **exact semantic equivalences**, and
> Holm is corrected **within each metric family separately** on both sides.
> These tests answer the **algorithm**-comparison question and are **not** an
> E19 input (Appendix E.8).

| Metric | dataset_id | blocks | rows dropped | Friedman χ² | p raw | **p Holm** | sig. at 0.05 | Nemenyi run |
|---|---|---:|---:|---:|---:|---:|:-:|:-:|
| **roc_auc** | **FWD_RS1_3** | 10 | 0 | **17.1600** | **0.00065516** | **0.01048256** | **TRUE** | **TRUE** |
| roc_auc | MID_RS1_3 | 10 | 0 | 12.3600 | 0.00624640 | 0.09369601 | FALSE | FALSE |
| roc_auc | MID_RS1_5 | 10 | 0 | 8.8800 | 0.03092964 | 0.43301495 | FALSE | FALSE |
| roc_auc | DEF_RS1_3 | 10 | 0 | 7.3200 | 0.06236834 | 0.81078842 | FALSE | FALSE |
| roc_auc | MID_RS1 | 10 | 0 | 5.8800 | 0.11759670 | 1.0 | FALSE | FALSE |
| roc_auc | GK_RS1 | 8 | 0 | 5.5063 | 0.13826056 | 1.0 | FALSE | FALSE |
| roc_auc | DEF_RS1_5 | 10 | 0 | 5.4000 | 0.14474358 | 1.0 | FALSE | FALSE |
| roc_auc | MID_RS1_2 | 10 | 0 | 5.2800 | 0.15240544 | 1.0 | FALSE | FALSE |
| roc_auc | GK_RS1_3 | 8 | 0 | 4.1392 | 0.24681590 | 1.0 | FALSE | FALSE |
| roc_auc | DEF_RS1_2 | 10 | 0 | 3.0000 | 0.39162518 | 1.0 | FALSE | FALSE |
| roc_auc | FWD_RS1_5 | 10 | 0 | 3.3600 | 0.33937869 | 1.0 | FALSE | FALSE |
| roc_auc | FWD_RS1 | 10 | 0 | 3.2400 | 0.35608121 | 1.0 | FALSE | FALSE |
| roc_auc | FWD_RS1_2 | 10 | 0 | 1.8000 | 0.61493494 | 1.0 | FALSE | FALSE |
| roc_auc | GK_RS1_2 | 8 | 0 | 1.5000 | 0.68227033 | 1.0 | FALSE | FALSE |
| roc_auc | GK_RS1_5 | 8 | 0 | 0.4500 | 0.92973057 | 1.0 | FALSE | FALSE |
| roc_auc | DEF_RS1 | 10 | 0 | 0.3600 | 0.94837576 | 1.0 | FALSE | FALSE |
| f1 | MID_RS1 | 10 | 0 | 7.5600 | 0.05603667 | 0.78451341 | FALSE | FALSE |
| f1 | FWD_RS1 | 10 | 0 | 8.4000 | 0.03842932 | 0.61486910 | FALSE | FALSE |
| f1 | FWD_RS1_2 | 10 | 0 | 8.1600 | 0.04281817 | 0.64227259 | FALSE | FALSE |
| f1 | GK_RS1 | 8 | 0 | 5.8101 | 0.12122240 | 1.0 | FALSE | FALSE |
| f1 | DEF_RS1 | 10 | 0 | 5.2800 | 0.15240544 | 1.0 | FALSE | FALSE |
| f1 | GK_RS1_3 | 8 | 0 | 5.0921 | 0.16517566 | 1.0 | FALSE | FALSE |
| f1 | FWD_RS1_5 | 10 | 0 | 4.9200 | 0.17774974 | 1.0 | FALSE | FALSE |
| f1 | DEF_RS1_2 | 10 | 0 | 4.3200 | 0.22891886 | 1.0 | FALSE | FALSE |
| f1 | DEF_RS1_3 | 10 | 0 | 3.7200 | 0.29332961 | 1.0 | FALSE | FALSE |
| f1 | MID_RS1_2 | 10 | 0 | 2.2800 | 0.51636320 | 1.0 | FALSE | FALSE |
| f1 | MID_RS1_3 | 10 | 0 | 2.1122 | 0.54943951 | 1.0 | FALSE | FALSE |
| f1 | GK_RS1_5 | 8 | 0 | 2.1081 | 0.55027418 | 1.0 | FALSE | FALSE |
| f1 | GK_RS1_2 | 8 | 0 | 1.8846 | 0.59669698 | 1.0 | FALSE | FALSE |
| f1 | MID_RS1_5 | 10 | 0 | 1.5600 | 0.66849317 | 1.0 | FALSE | FALSE |
| f1 | FWD_RS1_3 | 10 | 0 | 1.0102 | 0.79878289 | 1.0 | FALSE | FALSE |
| f1 | DEF_RS1_5 | 10 | 0 | 0.9600 | 0.81092947 | 1.0 | FALSE | FALSE |

*Source: `e18_freeze/results/tables/TABLE_I_statistical_comparison.csv` (32 rows).*

### 22.3 The one significant result, in full

| | |
|---|---|
| **Question** | do the four algorithms differ in **Macro ROC AUC** on the FWD_RS1_3 outer folds? |
| **Test** | Friedman, 4 related samples |
| **Unit of analysis** | the **outer validation fold** (K = 10, shared across algorithms) |
| **H0** | the four algorithms have the same distribution of fold-level macro ROC AUC in this dataset |
| **H1** | at least one differs |
| **Statistic** | **χ² = 17.1600**, df = 3 |
| **p raw** | **0.00065516** |
| **Multiple-comparison correction** | Holm across the 16 roc_auc omnibus tests |
| **p Holm-adjusted** | **0.01048256** |
| **Conclusion at α = 0.05** | **reject H0** |
| **Effect size / confidence interval** | **not computed.** No effect-size statistic and no confidence interval was produced for any test in E17, and none may be reported |

**Mean fold ranks (1 = best) and mean fold ROC AUC, FWD_RS1_3:**

| Algorithm | mean rank | mean fold macro ROC AUC |
|---|---:|---:|
| **Random Forest** | **1.2** | **0.8280** |
| XGBoost | 2.3 | 0.7891 |
| MLP | 3.2 | 0.7124 |
| Logistic Regression | 3.3 | 0.7615 |

**Nemenyi post-hoc, α = 0.10 — run exactly once in the whole study** (pairwise p):

| | LOGREG | RF | XGB | MLP |
|---|---:|---:|---:|---:|
| **LOGREG** | — | **0.001570** | 0.306950 | 0.998155 |
| **RF** | **0.001570** | — | 0.225741 | **0.002989** |
| **XGB** | 0.306950 | 0.225741 | — | 0.402376 |
| **MLP** | 0.998155 | **0.002989** | 0.402376 | — |

**Two pairs separate: RF vs LOGREG (p = 0.001570) and RF vs MLP (p = 0.002989).** RF vs XGB does not (p = 0.225741). The reading: in FWD_RS1_3, Random Forest ranks better than the linear benchmark and the neural network on the shared folds, and is **not** distinguishable from XGBoost. The critical-difference diagram is `figures/I_critical_difference_roc_auc_FWD_RS1_3.png` — the only CD diagram in the study.

### 22.4 Statistical significance versus practical importance

| | |
|---|---|
| **Macro F1 family** | 16 of 16 computable, **0 significant after Holm** |
| **Macro ROC AUC family** | 16 of 16 computable, **1 significant after Holm** |
| **Overall** | **1 of 32 omnibus tests survives Holm correction** |

The next-smallest adjusted values show how close nothing else comes: roc_auc MID_RS1_3 `p_holm = 0.0937`, roc_auc MID_RS1_5 `0.4330`, roc_auc DEF_RS1_3 `0.8108`, f1 FWD_RS1 `0.6149`, f1 FWD_RS1_2 `0.6423`, f1 MID_RS1 `0.7845`. Nine of the 32 tests have an adjusted p of exactly 1.0.

> **This is a finding, not a failure.** PLAN §22.2 states explicitly that no significant difference anywhere is a valid research result. **The honest reading: on the shared outer folds, the four algorithms are largely statistically indistinguishable within datasets even where their point estimates differ.**

**How this must be squared with §15.** §15 shows Random Forest leading macro ROC AUC in 11 of 16 datasets on the sealed TEST. §22 shows that, fold by fold, that advantage is formally detectable in exactly **1 of 16** datasets. Both are true and they are not in conflict: 8–10 folds of 400–650 training players give very little power to separate four well-tuned algorithms. **The manuscript must therefore present algorithm leadership as a descriptive pattern and must not claim that Random Forest is significantly better overall.** The practical corollary is the one in §15.4: on this problem, algorithm choice matters far less than horizon choice, and the simple linear benchmark remains competitive.

---

## 23. Limitations

Only limitations actually established during the RAW experiment are listed. Each is grouped by type and carries its supporting evidence.

### 23.1 Methodological limitations

| # | Limitation | Evidence |
|---:|---|---|
| 1 | **Class imbalance is severe.** 3.52% Superstar, 17.80% Elite, 78.68% Regular; class ratio 1 : 5.1 : 22.3. Handled by SMOTE and inverse class-frequency weighting, but it dominates every threshold-based metric | §2.5, §12.3 |
| 2 | **Many cells have Superstar F1 = 0.000 at Superstar ROC AUC above 0.90.** The ranking is informative while the `argmax` rule never selects the class | §12.3(b): DEF_RS1_5 RF Superstar ROC AUC 0.9670, F1 0.000 |
| 3 | **No decision-threshold search was performed** (PLAN §23: "no post-hoc decision-threshold search"), so all hard-label metrics reflect the default `argmax` rule | §11.3, §12.3 |
| 4 | **No calibration study**, so probabilities are not calibrated and are never pooled across position models | §1.6, §11.4 |
| 5 | **No ablation.** H2 and H2B are comparative prominence results only. **No incremental-value or "adds X% performance" claim is admissible** | §1.6, §18.1 |
| 6 | **Inner model selection is noisy.** Up to 1,440 configurations are scored on a single small inner validation split; exact and near ties were common (GK_RS1 RF had 48 configurations tied at the top) and are resolved by frozen, partly arbitrary tie-break orders | §9.7, §9.8, §13.1 |
| 7 | **The CV leader and the TEST leader differ in 11 of 16 datasets**, so per-cell algorithm ranking is unstable at these sample sizes | §13.2 |
| 8 | **The ANOVA threshold `F > 0.4` is very permissive** — about 0.10% explained variance at DEF-sized n, with `P(F > 0.4) = 0.67` under the null. It is a noise filter, not a selection criterion | §8.1 |
| 9 | **Correlation pruning at `|r| > 0.90` removes redundancy, not importance**, and with an empty concept table the higher-F member always wins. `xG per 90` is removed from MID_RS1_5 and FWD_RS1_5 despite passing the ANOVA screen in 10 of 10 folds with mean F 19.80 | §8.2, §8.3, §18.9 |
| 10 | **SHAP distributes attribution among correlated survivors**, so a feature's percentile is not a clean measure of its standalone information. `xG per 90` flips sign between algorithms — the signature of exactly this | §17.9, §18.13 |
| 11 | **Candidate pools are position-specific**, so no cross-position raw-rank ordering is valid and "the ADVANCED family" is not one construct measured everywhere (only 1 of 17 advanced features is a candidate at all four positions) | §4.9, §17.7 |
| 12 | **`TRADITIONAL_OUTPUT` has 2–4x as many eligible members as `ADVANCED_PERFORMANCE` in every position**, so family-level comparisons must use means and per-member rates, never counts | §4.9, §18.4 |
| 13 | **Trend features exist only at the multi-season horizons**, so the H1 gain is not decomposed into mechanisms. This is a **scope statement, not a weakness of H1**, which concerns the value of additional early-career history as a whole; and the continued gains across RS1_2 → RS1_3 → RS1_5 cannot be attributed to the first appearance of trends | §4.10, §14.6, §16.5 |
| 14 | **Per-position horizon curves are not strictly within-subjects.** 557 players change position cohort somewhere across the 16 datasets | §6.2, §16.4 |
| 15 | **SMOTE is applied before scaling.** Because SMOTE is distance-based, high-variance features dominate neighbour selection. The order is the source's and is identical in both representations | §7.2 |
| 16 | **A single stratified inner split, not an inner K-fold**, is used for tuning — the faithful reading of the paper, but higher-variance than inner cross-validation | §10.2 |
| 17 | **Five documented paper-versus-code discrepancies** are resolved in the paper's favour; the public implementation would have produced different selection, imbalance handling, CV structure, per-class metrics and H3 treatment | §1.3 |
| 18 | **K was reduced to 8 for the four GK datasets** because the smallest TRAIN class count is 8 | §10.1 |
| 19 | **No confidence intervals on sealed-TEST metrics**, and none may be added — that would be a new analysis of sealed data | §12.4 |
| 20 | **The target's ordinal structure is not modelled.** `Regular < Elite < Superstar` is treated as nominal (PLAN §23), yet the confusion matrices show Superstars are most often misplaced into Elite — so the ordinal information is real and unused | §21.7, §23.3 |
| 21 | **Three XGBoost SHAP cells sit in the additivity diagnostic band** (worst 3.787e-04 absolute / 3.287e-03 relative), inside the hard gate by two to four orders of magnitude but outside the tighter diagnostic band | §17.4 |
| 22 | **E08 did not persist the full per-configuration inner-score grid** (incident INC-09), only winners and ties-at-top. No downstream stage consumes it; the requirement was tightened to a hard pre-TEST condition for E10, where all 32,000 grids are present | §9.9 |

### 23.2 Data limitations

| # | Limitation | Evidence |
|---:|---|---|
| 1 | **Outcome-window length is a confounder.** Superstar prevalence spans 0.34% at t = 1 to 11.90% at t = 5 (ratio 35.0); Elite 5.30% to 38.36% (ratio 7.24). 1,723 of 2,101 players have a window shorter than five seasons | §2.5 |
| 2 | **The outcome window observes a fixed part of each career, not each player's best part.** In the boundary audit of the 50 strongest remaining Regulars, **26 had their peak years outside the observed window**, 16 of the strongest 20 recorded more Top-Five goals-plus-assists outside the window than inside, and 13 had a better market rank outside it. *No outside-window evidence is used to assign any label* | §2.8 |
| 3 | **Right-censoring.** The corpus ends at 2025/26, so players still inside their outcome window are systematically under-classified | §2.11 |
| 4 | **Market-value construct overlap with the target.** `MV_ELITE`, `MV_STANDING` and both `ESTABLISHED_HIGH_LEVEL_PLAYER` branches use market value. Among the 12 Elites with no qualifying Top-Five season, `MV_ELITE` accounts for 9. **Not temporal leakage, but partial construct overlap** | §2.9, §19.8 |
| 5 | **Coarse position grouping, with real role heterogeneity inside it.** Sub-positions are **not present in any frozen artefact**, so heterogeneity was quantified by in-group dispersion: MID non-penalty goals CV **0.803** and crosses 0.816 against passes 0.256; MID NPG dispersion 0.803 against FWD 0.451; **36.9% of MID players** have a dominant-position share below 1.0 | §18.13 |
| 6 | **Position cohort membership changes with the horizon by design** — 254 (12.1%) differ from the career-wide position at RS1, falling to 90 (4.3%) at RS1–5 | §3.3 |
| 7 | **Historical and league coverage.** The input universe is 8 competitions in 2 tiers, 2015/16–2025/26; the outcome universe is the Top Five only. **Only 66.8% of RS1–3 input rows come from the Top Five**, so about a third of the early feature matrix is from a different competitive context — which in RAW is not adjusted for (this is precisely what H3 will test) | §2.3, §4.1 |
| 8 | **Left truncation.** The corpus starts at 2015/16, so a player active earlier has RS1 at the window boundary rather than at his true career start — hence the feature name `age_at_first_observed_rs` | §2.2 |
| 9 | **Research time is not calendar time.** Calendar gaps are real and are never filled; all trend features use Form A on the Research-Season index | §2.2, §5.4 |
| 10 | **Intra-league club transfers are generally invisible**, because the provider consolidates them into one row. No club-transfer reconstruction is claimed | §5.8 |
| 11 | **Injury days are a documented lower bound.** A zero means nothing documented, not never injured — and the FWD injury result is substantially a prominence proxy | §5.5, §18.15 |
| 12 | **The available-minutes denominator is inflated by play-offs** in the Championship and Eredivisie; `minutes_share_horizon` is clipped to [0, 1.05] | §5.5 |
| 13 | **Player-level clean-sheet data exists only for goalkeepers** (1,925 non-zero GK seasons, zero for DEF / MID / FWD), which is why defender clean-sheet evidence is the club's; `CS_ELITE` is satisfied by 8 of 374 Elites, 1 on it alone | §2.7 |
| 14 | **The clean-sheet criterion is team-quality dependent** and **the market criterion is age-sensitive** | §2.7 |
| 15 | **Award data is secondary-sourced** (Wikipedia plus corroborating outlets); two Yashin rows remain unresolved to an id (both 10th place, no label effect) | §2.11 |
| 16 | **Benchmark coverage is not complete:** 95.1% of benchmark Superstars and 84.4% of benchmark Elites fall inside the eligible population; 4 benchmark Superstars and 46 benchmark Elites are outside it, mostly one or two seasons short of the 6-season eligibility rule | §2.11 |
| 17 | **GK sample size is the binding constraint:** 135 players, 10 Superstars, TRAIN 108, TEST 27 with 2 held-out Superstars. GK cross-validation standard deviations reach ±0.21 | §3.4, §12.1 |
| 18 | **Structural missingness exists and was never imputed at build time:** `Accurate crosses, %` up to 8.93% in a file (zero denominator), `mv_log_last_horizon` 58 values across 12 files. Imputation happens once, inside the pipeline, on fitting rows only | §5.9, §7.1 |
| 19 | **Small realized held-out minority counts** (2–5 Superstars per cell) make E16 a case-study section rather than a statistical one, and limit §22's power | §21.1, §22.4 |

### 23.3 Interpretation limitations

| # | Limitation |
|---:|---|
| 1 | **Observational design. No causal interpretation is available for any result**, including every SHAP result. No causal suppression and no causal mediation is claimed anywhere (§18.13) |
| 2 | **SHAP prominence is not predictive value.** Without an ablation, a high rank percentile says a feature is used heavily by the fitted model, not that removing it would harm performance |
| 3 | **H2B must not be read as independent evidence that market value predicts football-development ability**, because of the construct overlap of §19.8 |
| 4 | **H2 is `mixed evidence` and must be reported as a position-dependent, indicator-dependent result**, not as a single pooled statement in either direction (§18.11, §18.12) |
| 5 | **Horizon results are about how much early-career history is available.** The target definition and the nominal outcome window are fixed across horizons while the **forecast origin moves later** (end of RS1 to end of RS5), so nothing here speaks to predicting a *different* or *later* outcome window, or to deployment outside the RS1–RS5 observation range (§3.2, §14.6) |
| 6 | **Algorithm leadership is descriptive.** Only 1 of 32 inferential tests survives Holm correction (§22.4) |
| 7 | **The ordinal structure of the target is a known unmodelled feature of the data**, noted by the source study as a discussion point and reproduced here as such (PLAN §23) |
| 8 | **RAW is the unadjusted representation only.** Nothing here supports or refutes any claim about league- or era-adjusted features |
| 9 | **H3 is not answered *by this document*.** No RAW-versus-NORMALIZED comparison exists inside the RAW arm, and Table J is verifiably absent from the RAW freeze (§27.2) — correctly, since Table J is a joint-representation output. H3 has since been answered jointly at E19: **`mixed / partial evidence`** (§26.3; `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md`) |
| 10 | **Category-C choices are ours, not the NBA authors'.** The manuscript must never attribute one to them (§1.2, Appendix B.3) |

---

## 24. Robustness and consistency findings

Independent checks that support — or qualify — the main results. None is a new analysis of sealed data.

### 24.1 Pre-model consistency

- **Univariate corroboration of H1, computed before any model was fitted.** ANOVA `F_max` rises with the horizon in every position: GK 5.75 → 44.70, DEF 35.30 → 112.93, MID 29.71 → 128.18, FWD 33.25 → 101.99; and the retained share rises in DEF (86.67% → 97.50%) and MID (71.88% → 92.68%) (§8.5).
- **Selection is stable.** Mean per-fold retention **0.8542** over 559 (dataset x candidate) rows; in 13 of 16 datasets at least 40% of candidates are retained in **every** fold; retention rises with the horizon in DEF and MID (§8.7).
- **Correlation pruning is minimal:** at most **2** removals in any dataset, 13 in the entire study (§8.3).
- **Population identity verified independently:** `VERIFY_Q1.py` reproduces 2,101 / 74 / 374 / 1,653 with 0 discrepancies and 18/18 regression cases (§2.5).
- **Build-time leakage audit run against the actual final columns**, not the specification: 8 checks, all clean (§5.10).

### 24.2 Within-experiment consistency

- **Two co-primary metrics agree on the TEST leader in 11 of 16 datasets** (§15.2); where they disagree both are reported.
- **E09 ran 320 macro cross-checks** recomputing every macro value from its per-class components and requiring exact agreement, with **0 undefined fold metrics** (§10.5).
- **AUDIT 09-A: 64/64** — the fitted final selector equals the published feature set by membership, order and SHA-256, verified **before TEST was opened** (§8.4).
- **AUDIT 13-A: 48/48** and **AUDIT 13-B: 48/48** at the hard additivity gate, worst deviation 3.783e-04 (§17.4).
- **The SHAP preprocessing helper is verified against the naive pipeline slice in all 36 cells where the naive slice is legal — bit-identical** (§17.3).
- **All 24 MID/FWD (cell x algorithm) SHAP combinations reconstruct exactly**: feature set and order match, additivity passes, `importance_sum` reproduces to 1e-9, ranks are a permutation of 1..n (§18.13).
- **The cross-position prohibition is mechanical:** a synthetic refusal test confirmed that a probability vector spanning two position models raises `CrossPositionViolation`, and it was run **before** any real E11 computation (§14.1).
- **E11 pooling verified by 64 assertions, 0 failures**; every horizon pooled to exactly 421 players with 332 / 74 / 15 (§14.1).
- **The H2B self-audit recomputes the six-family landscape independently and agrees with E15 to 1e-9 on all 30 shared scopes** (§19.9).
- **Assertion totals:** E11 13/13, E12 15/15, E13 17/17, E14 17/17, E15 (validated), E16 15/15, E17 14/14, E18 27/27 — plus the 30-assertion pre-TEST gate at 30/30 and AUDIT 09-A at 64/64.

### 24.3 Convergent evidence for H1 from four independent directions

```
1  co-primary TEST metrics       stratified ROC AUC 0.7285 -> 0.8535 mean over algorithms
2  pooled hard-label metrics     pooled macro F1 +0.0802 to +0.2028 full-span, all 4 algorithms
3  extreme-error counts          121 -> 107 -> 87 -> 65 case rows, a 46% reduction
4  pre-model univariate screen    F_max rises with horizon in all 4 positions
```

Four quantities computed by different stages from different artefacts, three of which are not co-primary metrics, all pointing the same way.

### 24.4 Consistency qualifications — the honest counterweights

- **The RS1 → RS1_2 step is the weak link**, carrying both negative overall contrasts and all four negative DEF ROC AUC contrasts (§14.3, §14.5).
- **Only 1 of 32 inferential tests survives Holm correction**, so algorithm differences are mostly not statistically detectable (§22.4).
- **The CV leader differs from the TEST leader in 11 of 16 datasets** (§13.2).
- **The H2 contrast sign reverses by position**, uniformly inside each position (§18.4).
- **H2B is driven predominantly by one feature** — removing `mv_log_last_horizon` moves the family from rank 1 (0.6241) to rank 4 (0.4910) (§19.6).
- **GK results rest on 135 players, 27 held-out, 2 held-out Superstars**, with CV standard deviations up to ±0.21 (§12.1).
- **Three XGBoost SHAP cells are in the additivity diagnostic band** (§17.4).
- **Recorded corrections, all disclosed:** the E13 counting-rule verdict (§16.3), the E12 precision gate (§15.5), two E18 assembly corrections (§27.5), and the INC-09 persistence gap (§9.9).

### 24.5 Incidents register

`audit/INCIDENTS.json` holds **11 entries, every one with research impact "none"**. Ten are infrastructure (XGBoost allocation failure under machine-wide memory exhaustion; a supervisor kill-relaunch loop; retry coverage; liveness detection replaced by a real worker heartbeat; worker memory growth bounded by lifetime recycling; two over-broad process-matching defects; a hardcoded poll interval) and one is the E08 persistence gap INC-09 (§9.9).

**One incident is itself a reportable methodological lesson.** INC-07 records a **wrong diagnosis**: a supervisor "hang" was diagnosed from a log belonging to one process combined with CPU and lifetime statistics from another. The correction is recorded in the register — the process in question predated the supervisor by 9.2 minutes and had died ordinarily, and the hang count was withdrawn to 0. The register preserves both the original claim and its withdrawal.

---

## 25. Manuscript-ready RAW findings

Eighteen evidence-backed claims, each with the exact supporting number. **These are not final prose** — they are claims that can be used when writing, with their evidence attached.

| # | Finding | Supporting numbers | Section |
|---:|---|---|---|
| **1** | **Long-term career trajectory is predictable from early-career data well above chance, and the best models are strong.** | sealed-TEST macro ROC AUC spans **0.5291 to 0.9257**; best cells GK_RS1_5 RF **0.9257**, FWD_RS1_5 RF **0.9071**, MID_RS1_5 RF **0.9012**; best macro average precision FWD_RS1_5 XGB **0.8374** against a no-skill baseline of 0.339 | §12.2, §14.2 |
| **2** | **Performance increases substantially with the length of the early-career observation window — the H1 result.** | `consistent evidence supporting H1`; the RS1→RS1_5 contrast is positive for **all four algorithms on both co-primary metrics**, gaining **+0.085 to +0.166** stratified ROC AUC and **+0.061 to +0.204** stratified AP; **11 of 12** overall contrasts positive on each metric; mean stratified ROC AUC **0.7285 → 0.8535** | §16.2, §16.3, §14.2 |
| **3** | **The gain is not uniformly incremental: the one-to-two-season step is where it fails.** | the only two negative overall contrasts are **−0.0071** (LOGREG ROC AUC) and **−0.0028** (MLP AP), both at RS1→RS1_2; in DEF **all four algorithms** are negative at that step on ROC AUC (−0.0662 to −0.0138) | §14.3, §16.3 |
| **4** | **Extreme misclassifications fall by 46% as the window lengthens — independent error-side corroboration of H1.** | case rows **121 → 107 → 87 → 65** across RS1 / RS1_2 / RS1_3 / RS1_5; shape A 18 → 6; shape B 59 → 24 | §21.3 |
| **5** | **Algorithm choice matters far less than horizon choice, and is largely not statistically detectable.** | Random Forest leads macro ROC AUC in **11 of 16** datasets but leads **both** co-primary metrics in only **6 of 16**; the CV leader differs from the TEST leader in **11 of 16**; and **only 1 of 32** Friedman tests survives Holm correction | §15.1, §13.2, §22.4 |
| **6** | **The single statistically significant algorithm difference in the whole study.** | Macro ROC AUC on FWD_RS1_3: Friedman **χ² = 17.1600**, p_raw **0.00065516**, **p_Holm = 0.01048256**; Nemenyi at α = 0.10 separates **RF vs LOGREG (p = 0.001570)** and **RF vs MLP (p = 0.002989)** but not RF vs XGB (0.2257); mean fold ranks RF 1.2 / XGB 2.3 / MLP 3.2 / LOGREG 3.3 | §22.3 |
| **7** | **The simple linear benchmark remains competitive.** | Logistic Regression leads **FWD_RS1 on both co-primary metrics** (0.7931 / 0.6274) and leads AP at FWD_RS1_2 (0.6090); it posts the highest macro F1 at MID_RS1_5 (0.6088 against RF's 0.5046) and Superstar recall **1.000** at FWD_RS1 | §15.4 |
| **8** | **H2 is `mixed evidence` — position-dependent and indicator-dependent, not a single pooled result.** | cell-paired ADVANCED−BASIC contrast **−0.0301**; pooled family means ADVANCED **0.4442**, DEVELOPMENT **0.4527** (component 0.4303), BASIC **0.4785**; cell sign positive in **20 of 48**; an advanced feature is the top feature of its cell in **0 of 48** cells | §18.3, §18.4, §18.12 |
| **9** | **The strongest pro-H2 result in the study is in defenders, and it is uniform.** | DEF contrast **+0.1192**, sign-uniform across **3 of 3 algorithms and 4 of 4 horizons**; DEF advanced family mean **0.5444**, the only position above the 0.5 midpoint; **five of the six strongest DEF professional features are advanced** — `Accurate progressive passes, %` 0.6930 (#4 of all 40), `PAdj Interceptions` 0.6746, `xG per 90` 0.6224, `PAdj Sliding tackles` 0.5967, `Defensive duels won, %` 0.5434 | §18.4, §18.10, §20.2 |
| **10** | **Midfielders and forwards invert that result, and the audit shows it is attribution and not coverage.** | MID **−0.1289** (0 of 3 algorithms and 0 of 4 horizons positive); FWD **−0.1175** (negative at all four horizons); **none** of the 17 MID / 13 FWD probed metrics failed to enter any model, and **all 24** MID/FWD SHAP combinations reconstruct exactly; MID `xA per 90` is PERSISTENT 4/4 at only 0.2302 (#38 of 41) | §18.4, §18.13, §20.3, §20.4 |
| **11** | **The single strongest professional indicator in the study is traditional, not advanced.** | `Conceded goals per 90` (GK) mean rank percentile **0.8061**, best rank **1**, Top-3 in 5 of 12 cells, and the **only** professional feature to reach rank 1 of its cell; it strengthens monotonically across the window (0.6666 / 0.7460 / 0.9090 / 0.9027) | §18.6, §20.1 |
| **12** | **Development across the observed window becomes more prominent the longer that window is.** | Component D by horizon: **NA** (structurally absent at RS1) → **0.3854** → **0.4359** → **0.4588** — monotonic; mean per-fold retention 0.8339 over 95 fold observations | §18.7 |
| **13** | **Specific development indicators are among the strongest explanatory features in their positions, which no pooled mean shows.** | MID `trend_padj_interceptions` **0.8153** — **#1 of 28 MID professional features and #4 of all 41** (RS1_3 0.7837, RS1_5 0.8468, BROAD 2/3); GK `trend_clean_sheet_rate` **0.7857** — **#2 of 16 GK professional features**; GK `trend_save_rate` 0.6032; FWD `trend_dribbles` 0.5533 (PERSISTENT 3/3, retention 1.000); MID `trend_progressive_passes` 0.5693; MID `trend_xg` 0.5564 | §18.8, §20.1, §20.3 |
| **14** | **Development is internally uneven, and two sub-domains contribute almost nothing.** | D.1 professional-performance **0.4743**, D.3 market-value **0.5213**, D.2 role **0.3575**, D.4 competition-tier **0.1640**; `tier_direction_horizon` at **0.1640** (median 0.0274) is the **weakest of the 64 features eligible anywhere**; `minutes_share_trend_horizon` 0.3575 with **0 Top-3 and 0 Top-5** appearances in 30 eligible cells; `trend_touches_in_box` 0.2692 | §18.7, §18.8 |
| **15** | **Market-valuation information is the most prominent explanatory family — the H2B result.** | `consistent evidence supporting H2B`; family rank **1 of 6** pooled, mean rank percentile **0.6241**; Top-3 in **47 of 48 cells**; contrast vs BASIC **+0.1578**, positive in 4/4 positions, 4/4 horizons, 3/3 algorithms and 39 of 48 cells | §19.2, §19.3, §19.4 |
| **16** | **That result is driven predominantly by one feature, and the qualification must travel with it.** | `mv_log_last_horizon`: **rank 1 of its cell in all four positions**, mean **0.9820** (median 1.0000), Top-3 in **47 of 48** cells, above midpoint in **48 of 48**, in **16 of 16** final feature sets, per-fold retention **1.0000**. Excluding it moves the family from **0.6241 (rank 1 of 6)** to **0.4910 (rank 4 of 6)**, a shift of **−0.1332** — still above BASIC's 0.4785. Two of the five members sit below the midpoint (0.4540, 0.3322) | §19.5, §19.6 |
| **17** | **The H2B result carries partial construct overlap with the target — not temporal leakage.** | market value appears in the Superstar criterion `MV_STANDING`, the Elite criterion `MV_ELITE` (rank <= 28 or percentile <= 0.60%) and both `ESTABLISHED_HIGH_LEVEL_PLAYER` branches (rank <= 70, <= 100); among the 12 Elites with no qualifying Top-Five season, `MV_ELITE` accounts for **9**, and 8 of those 12 are GK or DEF. Predictors read only `RS <= H`; **all 608 E08 and all 64 E10 leakage assertions passed** | §2.9, §19.8 |
| **18** | **The models reproduce the ordinal structure of the target without being told it exists.** | across all 16 pooled confusion matrices, a true Superstar is most often misplaced into **Elite** rather than Regular (e.g. RS1_3 RF Superstar row `[1, 11, 3]`; RS1_5 XGB `[1, 11, 3]`); correct Elite predictions rise from **18 to 47** of 74 between RS1 RF and RS1_5 RF; the target is modelled as **nominal** throughout | §21.7, §23.1 |

**Two further findings that are useful but need careful wording:**

| # | Finding | Numbers | Required caveat |
|---:|---|---|---|
| 19 | Ranking is informative where hard-label classification of the extreme class is not | DEF_RS1_5 RF Superstar **ROC AUC 0.9670 with F1 0.000**; MID_RS1_5 RF Superstar ROC AUC 0.9048 with F1 0.000; GK_RS1_3 RF 0.9600 with F1 0.000 | must be presented with the fact that **no decision-threshold search was performed** (§23.1) |
| 20 | Forwards show the study's best extreme-class detection | FWD_RS1_5 XGB Superstar **ROC AUC 0.9958, AP 0.9267**; FWD_RS1_5 RF 0.9771 / 0.8625; FWD_RS1_5 MLP Superstar **F1 0.8000** | on **5** held-out Superstars |

---

## 26. What can and cannot yet be claimed

### 26.1 Claims the RAW experiment supports

1. Long-term career trajectory is predictable from early-career data well above chance, with the strongest sealed-TEST cells reaching macro ROC AUC 0.90–0.93 and macro average precision up to 0.84 against a 0.34 no-skill baseline.
2. **H1 is supported:** prediction improves substantially as the early-career observation window lengthens from one season to five, on both co-primary metrics, for all four algorithms, overall and in every position — with the one-to-two-season step as the documented exception.
3. **H2 is `mixed evidence`**, and the defensible readings are `mixed evidence`, `partial support` and `position-dependent support`, each with the numerical basis given in §18.11.
4. Advanced professional indicators are **comparatively prominent in defenders** (contrast +0.1192, sign-uniform in every subgroup) and comparatively weak in midfielders and forwards, where the audit establishes attribution rather than selection as the cause.
5. **Specific** advanced and development indicators are repeatedly among the strongest explanatory features in particular positions, irrespective of their family means.
6. Development information becomes more prominent the longer the window over which it is measured (0.3854 → 0.4359 → 0.4588).
7. **H2B is supported**, with market-valuation information the most prominent family — driven predominantly by last-observed market value, and carrying the construct-overlap qualification.
8. Algorithm choice matters much less than horizon choice: 1 of 32 inferential tests survives correction, and the linear benchmark leads in some cells.
9. Extreme misclassification is strongly asymmetric — 174 false-Superstar against 38 missed-Superstar cases — and falls by 46% as the window lengthens.
10. The pipeline is leakage-free as specified, and the specification was verified mechanically at build time, at selection time (AUDIT 07-A, 09-A), at SHAP time (13-A, 13-B) and at freeze time (27 assertions, independently reproduced root hash).

### 26.2 Claims the RAW experiment does NOT support

1. **Any causal claim.** The design is observational. No SHAP result is causal; no suppression and no mediation is claimed.
2. **Any incremental-value claim.** "Advanced features add X% performance", "development information improves the model", "market value contributes N points of AUC" — **none of these is admissible, because no ablation was run.**
3. **Any claim that Advanced beats Basic in general**, or that it must do so in every position. The result is position-dependent and indicator-dependent.
4. **Any claim that market value predicts football-development ability independently of the target construction** (§19.8).
5. **Any claim that Random Forest is significantly the best algorithm.** Only one dataset shows a detectable difference after correction.
6. **Any claim about predicting a different or later outcome window, or about a model deployed outside the RS1–RS5 observation range.** The horizon axis varies how much early-career history is available, and with it the forecast origin, against a fixed target definition.
7. **Any claim about league- or era-adjusted features**, in either direction.
8. **Any statistical claim about H1, H2 or H2B.** No inferential test of any hypothesis exists, by design.
9. **Any confidence interval on a sealed-TEST metric.** None was computed and none may be added.
10. **Any attribution of a category-C choice to the NBA authors.**

### 26.3 H3 and the NORMALIZED representation — completed jointly at E19

> **H3 / E19 required the NORMALIZED representation to complete the same E00–E18 experimental path independently. That precondition was satisfied on 2026-10-20, and E19 was then executed, validated and sealed as the joint H3 stage — verdict `mixed / partial evidence`.**

| Property | Status |
|---|---|
| H3 hypothesis | the adjusted representation improves prediction relative to the unadjusted one |
| RAW arm | **complete and frozen** at E18 — root `01075d51…60b4a5` |
| NORMALIZED arm | executed independently by the second researcher; **now complete and frozen** at E18 — root `5b236cb6…071e10f` |
| **Table J** (the matched RAW-vs-NORMALIZED comparison) | **verifiably ABSENT from the RAW freeze** — 10 of the 11 PLAN §20 tables are present inside the freeze and Table J is confirmed missing from it. That remains correct and is not a gap: Table J is a joint-representation output and cannot belong to one arm's freeze. It exists **outside** both freezes, at `research/academic_research/E19_RAW_VS_NORMALIZED/tables/TABLE_J_representation_comparison.csv` (61 levels) |
| E19 | **EXECUTED, VALIDATED AND SEALED** (2026-10-20/21). The precondition — both representations independently frozen at E18 — was met, and E19 was then run once as a read-only comparison of the two frozen result sets: 38 pre-execution gates PASS, 20 validation gates PASS, seal root `1a88227d…2d19d41` over 97 artefacts. Verdict **`mixed / partial evidence`** (PLAN §19.4). Metric-name reconciliation remains prepared in Appendix E and `E19_PREPARATION/`, and that preparation is still **not** an E19 result — the E19 results are in `research/academic_research/E19_RAW_VS_NORMALIZED/` |
| Inferential H3 test | **none exists and none will be added** — paper-versus-code discrepancy #5 is resolved by evaluating H3 descriptively (§1.3) |

**The RAW experiment is not an H3 result and must never be presented as one.** The fact that 66.8% of RS1–3 input rows come from the Top Five — so roughly a third of the early feature matrix comes from a different competitive context — is the *motivation* for the NORMALIZED arm, not evidence about it.

---

## 27. E18 freeze, integrity and reproducibility

### 27.1 What E18 freezes

E18 assembles a `results/` tree from scratch — tables, figures, predictions, SHAP outputs, feature sets, configurations, audit files and findings — then binds it with two non-circular hashes. **27 of 27 assertions pass.**

| Field | Value |
|---|---|
| `utc` | **2026-10-11T14:38:38Z** |
| `representation_id` | **RAW** |
| `representation_label` | unadjusted representation |
| `researcher` | Ido Harel |
| `n_artefacts` | **249** |
| `amended_utc` | **2026-10-20T16:33:33Z** (serialization amendment, §27.6) |
| **`root_sha256`** | **`01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5`** |
| **`taxonomy_version`** | **2** |
| `supersedes_root` | `59d366a55effe077fc9441e9a3496d74609354ea195ca740006a2aa2919bcbf7`, `4845367768157cf1fc1f3dc9344257789de3a5deff747e958734677944309164`, `acf8069e49cc6123f3273b235ff08e588fd07b18ff36f9aceeaf40ff8aa34dfe`, `24e36fe0470c7f40b4c116b64934d6eb7dad21f0baa98e4884935be06e53299f`, `6e6dd9e29b346260eedfed201fcebce6795afaa3a13835d36f0fe66bee41a485` |
| `amendments` | **PLAN 26: H2 restored 2026-10-11; professional taxonomy v2 2026-10-11; E18 serialization amendment 2026-10-20** (§27.6) |
| `schema_version` | 1.0 |
| `results_long_rows` | **17,800** |

> **This is the CURRENT final state.** `FROZEN.txt` is the only authoritative carrier of the current root hash; several stage reports written before the 2026-10-11 re-freeze still quote an earlier root in their own headers (Appendix C.2). The **five** entries of `supersedes_root` are the superseded roots in newest-first order; the first of them, `59d366a5…`, is the version-1 root superseded by the 2026-10-20 serialization amendment (§27.6).

Closing text of `FROZEN.txt`, verbatim:

> This result set is IMMUTABLE. Table J and every joint-representation result remain unavailable until the NORMALIZED representation independently reaches E18 and is frozen; only then may E19 run.

**Current-status note, 2026-10-21.** The quotation above is reproduced **unaltered**, and the artefact it quotes is immutable: `FROZEN.txt` lives inside the sealed RAW tree and records the state at the moment of freezing, so it is not edited. Its stated precondition **has since been satisfied.** The NORMALIZED representation independently reached E18 and was frozen on 2026-10-20 (root `5b236cb6…071e10f`), and E19 was then executed, validated and sealed. Table J and the joint-representation results are therefore no longer unavailable: they exist outside both freezes, at `research/academic_research/E19_RAW_VS_NORMALIZED/`, sealed under root `1a88227d…2d19d41`, with the H3 verdict `mixed / partial evidence`.

### 27.2 Artefact inventory

**249 manifest artefacts by producing step:**

| Step | Artefacts | | Step | Artefacts |
|---|---:|---|---|---:|
| E00 | 2 | | E11 | 22 |
| E00–E18 (cross-stage) | 5 | | E12 | 5 |
| E03 | 3 | | E13 | 8 |
| E04 | 2 | | E14 | **68** |
| E05 | 8 | | E15 | 14 |
| E06 | 6 | | E16 | 4 |
| E07 | 10 | | E17 | 4 |
| E08 | 5 | | E18 | 2 |
| E09 | 7 | | **Total** | **249** |
| E10 | **74** | | | |

Contents: **10 tables**, **21 figures**, 64 per-cell plus 16 pooled prediction files, 13 SHAP files plus 48 raw `.npz` arrays, 10 feature-set files, 10 configuration files, 51 audit files, 3 findings documents, `results_long.csv`, `RUN_IDENTITY.json`, `environment_lock.json`.

**Tables: 10 of the 11 PLAN §20 tables are present. Table J is verified ABSENT** (§26.3). Figures: E2 x 3, E3 x 2, F x 12, H2 x 1, I x 1, plus the two E12 algorithm-comparison panels.

`results_long.csv` carries a **16-column canonical schema in fixed order with 17,800 rows**, and its vocabularies are asserted: `step` in {E09, E10, E11, E12, E13, E17}; `scope` in {CV_AGGREGATE, FINAL, OVERALL, fold_01 …}; `class` in {Elite, Regular, Superstar, macro}; `metric_route` in {13.1, 13.2.1, 13.2.2, 13.2.3}. Every row carries `representation_id = RAW` and `schema_version = 1.0`. Rows by step: **E09 15,456; E10 1,344; E11 256; E12 480; E13 168; E17 96**.

All **17,800 rows carry 17,800 distinct scientific coordinates** — the file contains no duplicated measurement key. Freeze version 1 held 17,864 rows, of which 64 were redundant re-serializations of E11 pooled macro values; they were removed by the 2026-10-20 serialization amendment, which changed the E11 row count from 320 to 256 and left every other step untouched (§27.6).

### 27.3 Integrity design — the two non-circular hashes

```
manifest hash   each file's sha256 over its content            -> binds CONTENT
root hash       sha256 over  "path NUL size NUL sha256 LF"
                for every manifest row, in manifest row order  -> binds SET MEMBERSHIP
```

`FROZEN.txt` is written **last** and contributes to **neither** hash, and `ARTEFACT_MANIFEST.csv` is likewise excluded. This is what makes the freeze reproducible: documents inside the frozen set may quote the stable pre-amendment root, and only `FROZEN.txt` carries the current one, so recording the hash cannot change the hash. (An earlier design did embed the current root inside frozen documents, and each freeze consequently changed the hash it recorded — see Appendix C.2.)

### 27.4 Independent re-verification

The freeze was re-verified **from `ARTEFACT_MANIFEST.csv` alone**, recomputing every file digest and then the root hash:

```
manifest rows read            249
content mismatches              0
size mismatches                 0
recomputed root_sha256        01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5
FROZEN.txt root_sha256        01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5
                              EXACT MATCH
membership set equal          True
results_long.csv rows         17,800
Table J present               False
```

Re-verified after the 2026-10-20 serialization amendment with the same
read-only script, `04_raw_E11_E18/scripts/verify_freeze.py`. The **archived
version-1 freeze** was verified independently against its own historical digest
and reproduces `59d366a5…bcbf7` exactly (§27.6).

**Reproducibility inputs also frozen:** `RUN_IDENTITY.json` and `environment_lock.json`; the persisted split manifest, outer folds, inner splits and SMOTE neighbourhood records; and `seed = 42` throughout with per-algorithm determinism settings recorded rather than assumed (§9.5).

**Outside the frozen set, by design:** the H2B extension's 30 files including its 3 figures (§19.9), and the stage reports and master report, which are documentation rather than results.

### 27.5 What can and cannot change without invalidating the RAW experiment

**Can change** — documentation only, with the project's amendment mechanism and a re-freeze that retains the prior root in `supersedes_root`:

- wording, structure and presentation of any report;
- the family taxonomy as an **interpretation** construct (this already happened twice — H2 restored and taxonomy v2, both recorded in `amendments`), because family membership enters the pipeline nowhere: selection screens on ANOVA F and correlation and SHAP is computed per feature, so only **E15 and H2B** re-aggregate;
- additional **descriptive** reporting lenses over existing frozen SHAP values (§18.10 is one);
- additional **read-only** audits.

**Cannot change without reopening earlier stages** — each would invalidate everything downstream:

| Change | Invalidates |
|---|---|
| the population, class definitions, position cohorts or horizons | everything from E00 |
| any feature definition or construction rule | E00 onwards, including both representations |
| the TRAIN/TEST split (E04), the outer folds or the inner splits (E05) | E04 onwards, and breaks pairing with NORMALIZED |
| the ANOVA threshold, the correlation threshold or the concept table | E07 onwards |
| any grid, fixed hyperparameter, imbalance arm or tuning objective | E08 onwards |
| the SHAP explainer, importance definition, eligibility rule or rank-percentile definition | E14 onwards |
| **any re-evaluation on TEST** | **the sealed-TEST guarantee itself** — forbidden outright, and mechanically prevented by the two guards of §6.5 |

**Two E18 assembly corrections are recorded** (both provenance **A**, no result changed): the first staleness check compared collected modification times against the newest stage audit, which is incoherent because the copy operation preserves modification times, and it failed 245 of 249 files — it was replaced by digest faithfulness plus dependency ordering; and the assembly was re-run once because it had collected a superseded reconciliation file. A third fix moved `EXPERIMENT_SUMMARY.md` to be written **before** the manifest rather than after (assertion 19).

### 27.6 The E18 serialization amendment of 2026-10-20

A **serialization-only** amendment was applied to the frozen RAW result set on
2026-10-20. **No scientific metric value, trained model, configuration,
experimental method or accepted conclusion changed.** It is recorded here as a
versioned amendment with full provenance, not as a silent edit.

#### The defect

`results_long.csv` contained **64 duplicated scientific coordinates** at step
E11 — 64 redundant rows out of 17,864. All were confined to one region:

```
step E11 · scope OVERALL · class macro · metric_route 13.2.1
metric in {accuracy, precision, recall, f1}  ×  4 horizons  ×  4 algorithms  =  64
```

#### The cause

`scripts/e18_freeze.py` builds the E11 block of the spine from **two** E11
artefacts: the `class='macro'` rows of `pooled_hardlabel_metrics.csv`, which
**has** an `n_support` column carrying `421`; and **every** row of
`overall_horizon_metrics_macro.csv`, which has **no** `n_support` column. RAW's
`overall_horizon_metrics_macro.csv` holds the four pooled macro quantities
*alongside* the three stratified ones, so those four were written a second
time, without support. The three stratified metrics exist in that source only
and were therefore never duplicated — which is exactly why the defect is
confined to four metric names.

#### Why the duplicated rows were not additional observations

Proven mechanically before anything was modified:

- each duplicated coordinate had **exactly two** rows, never more;
- the two rows carried **byte-identical `value` strings** in all 64 cases;
- the **only** differing field was `n_support` (`421` vs empty);
- both rows of every pair were traced to their source artefact, with the value
  matching the source in **64/64** cases on both sides;
- `n_support = 421` is correct — all 16 pooled prediction files hold exactly
  **421** sealed-TEST players.

The second row was a **re-serialization of the same measurement**. No model was
fitted twice and no data were collected twice.

#### The correction

For each of the 64 coordinates the row carrying the source-supported
`n_support = 421` was **retained** and the support-less re-serialization
**removed**, as a line-level deletion so every surviving row kept its exact
original bytes and its original position. No E18 output was regenerated and no
stage was re-run.

| | version 1 | version 2 |
|---|---|---|
| `results_long.csv` rows | 17,864 | **17,800** |
| distinct scientific coordinates | 17,800 | **17,800** |
| duplicated coordinates | 64 | **0** |
| `results_long.csv` bytes | 2,674,526 | **2,669,842** |
| `results_long.csv` sha256 | `91c0adc1b6bf9e4f859dff2080f3916a3a067456c281724609ab26ad39f1220f` | **`6b296de8b4e6228d123e6ff564e7f82c8c3f57893d75d4949479be4a62d0efed`** |
| `root_sha256` | `59d366a55effe077fc9441e9a3496d74609354ea195ca740006a2aa2919bcbf7` | **`01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5`** |
| `n_artefacts` | 249 | 249 |

Per-step row counts — **only E11 changed**: E09 15,456 → 15,456; E10 1,344 →
1,344; **E11 320 → 256**; E12 480 → 480; E13 168 → 168; E17 96 → 96.

Files changed inside the frozen tree: **exactly three** — `results_long.csv`,
`ARTEFACT_MANIFEST.csv`, `FROZEN.txt`. The other **248** artefacts are
byte-unchanged.

#### Freeze reconciliation and provenance

The root was recomputed with the **original deterministic procedure, unchanged**
(§27.3). That the procedure is the right one was confirmed by recomputing it
over the *unmodified* manifest, which reproduced `59d366a5…bcbf7` exactly
before any change was made.

`FROZEN.txt` retains the original freeze `utc` (`2026-10-11T14:38:38Z`) — the
scientific freeze date is a historical fact and was not overwritten — and adds
`amended_utc`. The version-1 root is **prepended** to `supersedes_root`, giving
a five-entry chain in which all four earlier historical roots are retained, and
the pre-existing `amendments` history is preserved with this amendment
appended.

| record | location |
|---|---|
| authoritative amendment record | `E18_SERIALIZATION_CORRECTION_BACKUP/AMENDMENT_RECORD.md` |
| versioned root ledger | `E18_SERIALIZATION_CORRECTION_BACKUP/AMENDMENT_LEDGER.csv` |
| immutable version-1 archive (256 files) | `E18_SERIALIZATION_CORRECTION_BACKUP/ORIGINAL_FREEZE_SNAPSHOT/` |
| the 64-key evidence (all 128 rows) | `E18_SERIALIZATION_CORRECTION_BACKUP/evidence/DUPLICATE_KEY_EVIDENCE.csv` |

The archived version-1 freeze was independently verified to reproduce
`59d366a5…bcbf7`, and differs from the authoritative tree in exactly the three
files listed above.

#### Historical records deliberately left intact

The E18 run audits, `E18_OUTPUT_INVENTORY.csv`, the paper-completeness audits
and **all H2B outputs and freeze-integrity evidence** still describe freeze
version 1. They were **not** rewritten, because they are historical facts
about the state that existed when they were written.

In particular, `05_raw_H2B_market_valuation/scripts/h2b_self_audit.py` pins the
version-1 root and asserts it is unchanged since H2B ran; **re-running it after
this amendment will report a changed root, which is expected and is not an H2B
defect.** H2B genuinely ran against version 1, read no E11 pooled-macro row,
refitted no model and read no TEST row, so removing 64 redundant serialized
rows cannot affect any H2B result.

#### What did not change

Every scientific metric value; all 17,800 distinct coordinates; all 64 E10
matched-cell results; all 16 overall-horizon results; the frozen schema and all
four vocabularies; all 248 other frozen artefacts byte for byte; every model,
configuration, feature set, SHAP output and prediction; and the H1, H2 and H2B
evidence and verdicts. The NORMALIZED representation was not touched.

---

## 28. Manuscript-ready results inventory

### 28.1 Candidate manuscript tables

Fourteen tables, each with a suggested title, its columns, where the data already is in this document, and its source artefact.

| # | Suggested title | Columns | Data | Source artefact |
|---:|---|---|---|---|
| **1** | Study population and outcome-class distribution | class, N, %, and by position; plus by outcome-window length | **§2.5** (complete) | `data/verify_q1_player_level.csv` |
| **2** | Experimental design matrix | positions, horizons, representation, algorithms, datasets, cells, with per-dataset n and class counts | **§3.1, §3.4** (complete, 16 rows) | `tables/TABLE_A.csv` |
| **3** | Candidate feature families | family, n members, conceptual role, professional?, NBA analogue; per-position candidate counts | **§4.2, §4.9** (complete); full 65-member list §4.3–§4.8 | `e15_h2/feature_family_map.csv`, `scripts/family_map.py` |
| **4** | Final predictive performance by position x horizon x algorithm (sealed TEST) | dataset, algorithm, macro ROC AUC, macro AP, macro F1, precision, recall | **§12.2** (complete, 64 rows) | `tables/TABLE_D_test_performance.csv` |
| **4b** | Per-class sealed-TEST performance | dataset, algorithm, class, precision, recall, F1, ROC AUC, AP, support | **Appendix A.4** (complete, 192 class rows) | `tables/TABLE_D_test_performance.csv` |
| **5** | Selected final model configurations | dataset, algorithm, config_id, imbalance arm, inner score, hyperparameters, n selected, n train, ties | **§13.1** (complete, 64 rows) | `configurations/final_configurations.csv` |
| **5b** | Cross-validated performance | dataset, algorithm, K, macro ROC AUC / AP / F1 / accuracy as mean ± SD | **§12.1** (20 rows) + **Appendix A.3** (complete, 64 rows) | `tables/TABLE_C_cv_performance.csv` |
| **6** | Horizon comparison | horizon, algorithm, stratified macro ROC AUC, stratified macro AP, AP baseline, pooled macro F1, pooled accuracy | **§14.2** (complete, 16 rows) | `tables/TABLE_D2_overall_horizon_performance.csv` |
| **7** | Algorithm comparison | algorithm, datasets led on each co-primary metric, led on both, overall horizons led; per-position leadership | **§15.1** (complete) | `tables/TABLE_E1_algorithm_comparison.csv` |
| **8** | H1 horizon contrasts | algorithm, metric, four horizon values, three contrasts, monotonicity | **§16.3** (complete, 8 series) + **Appendix A.5** (32 per-position series) | `e13_h1/horizon_deltas.csv` |
| **9** | H2 — Advanced versus Basic | scope (overall / position / algorithm / horizon), contrast, cell-sign counts, uniformity flags; pooled family ordering | **§18.4, §18.6** (complete) | `e15_h2/advanced_vs_traditional_contrast.csv`, `contrast_consistency.csv` |
| **10** | H2 — individual indicators | feature, family, eligible positions, eligible cells, mean / median percentile, Top-3, Top-5, cells above midpoint, best rank, retention | **§18.5 (all 17 Advanced)**, **§18.8 (all 16 Development)**; all 65 features in **Appendix A.1** | `e15_h2/individual_feature_stats.csv` |
| **10b** | H2 — per-position individual detail | position, feature, coverage class, horizons present / candidate, four horizon means, equal-horizon mean, median, min / max, algorithm coverage, conditional mean, within-position ranks | **Appendix A.2** (ADVANCED 34 rows + DEVELOPMENT 33 rows) | `e15_h2/individual_feature_rank_within_position.csv` |
| **11** | H2B — market valuation | family standing and the five contrasts; all five members pooled and per position | **§19.3, §19.4, §19.5** (complete) | `h2b/tables/TABLE_H2B1..3` |
| **12** | Position-specific strongest features | position, feature, family, coverage class, mean percentile, within-position rank | **§20.1–§20.4** (top 8 per position, plus strongest per family) | `e15_h2/individual_feature_rank_within_position.csv` |
| **13** | Misclassification analysis | shape definitions and totals; by algorithm, position and horizon; highest per-cell rates; the 16 pooled confusion matrices | **§21.1–§21.4, §21.7** (complete); 192-row rate table in **Appendix A.8** | `tables/TABLE_H_misclassification.csv`, `e11_overall_horizon/overall_confusion_matrices/` |
| **14** | Statistical tests | metric, dataset, blocks, χ², p raw, p Holm, significance, Nemenyi run; plus the Nemenyi matrix for the one significant test | **§22.2 (all 32 rows), §22.3** | `tables/TABLE_I_statistical_comparison.csv` |

**Two supporting tables worth including as supplementary material:**

| # | Suggested title | Data | Source |
|---:|---|---|---|
| S1 | Feature-selection screening by dataset | **§8.5** (16 rows: candidates, passed ANOVA, pruned, selected, F min / median / max) | `feature_sets/anova_selectivity_summary.csv` |
| S2 | All correlation-pruning decisions | **§8.3** (all 13 rows with |r|, both F values and the removed member) | `feature_sets/correlation_decisions.csv` |

### 28.2 Figures already generated

**21 figures inside the frozen set**, at `e18_freeze/results/figures/`. Nothing here was regenerated for this document.

| File | What it shows | Supports | Suitable as-is? |
|---|---|---|---|
| `E2_overall_h1_roc_auc.png` | position-stratified macro ROC AUC across the four horizons, one line per algorithm; the strata caveat is drawn on the canvas | **§14, §16 — the primary H1 figure** | **yes** |
| `E2_overall_h1_ap.png` | the same for position-stratified macro AP, **with its no-skill baseline drawn** | **§14, §16 — the H1 co-primary panel** | **yes** |
| `E2_overall_h1_f1.png` | pooled macro F1 across horizons — the secondary panel | §14.2 | yes, secondary |
| `E3_position_h1_roc_auc.png` | four position panels of the same curve; the cohort-composition caveat is drawn on the canvas | **§14.5, §16.4, §20** | **yes** |
| `E3_position_h1_average_precision.png` | the same for average precision | §14.5, §20 | yes |
| `F_shap_top3_RF_{GK,DEF,MID,FWD}.png` | Random Forest SHAP Top-3 features, each panel covering all four horizons | **§17, §18, §20** | **yes** |
| `F_shap_top3_XGB_{GK,DEF,MID,FWD}.png` | the same for XGBoost | §17, §18, §20 | yes |
| `F_shap_top3_MLP_{GK,DEF,MID,FWD}.png` | the same for the MLP | §17, §18, §20 | yes |
| `H2_error_counts.png` | extreme-error counts per algorithm x dataset, as counts and as a percentage of the realized test set | **§21** | **yes** |
| `I_critical_difference_roc_auc_FWD_RS1_3.png` | the Nemenyi critical-difference diagram — the only one in the study | **§22.3** | **yes** |
| `algo_comparison_roc_auc.png` | algorithm comparison on macro ROC AUC | §15 | yes |
| `algo_comparison_average_precision.png` | algorithm comparison on macro average precision | §15 | yes |

**Outside the frozen set:** the H2B extension's three figures — `H2B_F1_family_landscape.png`, `H2B_F2_contrasts.png`, `H2B_F3_member_drivers.png` — which support §19 and are suitable as-is. E09 additionally produced **7 cross-validation diagnostic figures**, which are **diagnostic rather than manuscript-ready**.

**Two figures the manuscript may want that do not yet exist**, noted without being generated here: a population/class-composition figure (the data is in §2.5), and a feature-family landscape figure for the six-family ordering of §18.6 (the H2B landscape figure covers part of this). **No new figure was generated for this document.**

### 28.3 Where each manuscript section draws from

| Manuscript section | Draw from |
|---|---|
| Introduction / research question | §1.1, §1.4, §1.5 |
| Related work / the NBA parallel | §1.2, §1.3, Appendix B.3 |
| Methods — population and target | §2 (complete) |
| Methods — design | §3 |
| Methods — features | §4, §5 |
| Methods — partitioning and leakage | §6 |
| Methods — preprocessing and imbalance | §7 |
| Methods — feature selection | §8 |
| Methods — models and tuning | §9 |
| Methods — CV and model selection | §10 |
| Methods — final fitting, TEST and metrics | §11 |
| Methods — SHAP | §17 |
| Methods — statistics | §22.1 |
| Results — primary performance | §12, §13 |
| Results — horizon / H1 | §14, §16 |
| Results — algorithms | §15, §22 |
| Results — explainability / H2 | §18 |
| Results — H2B | §19 |
| Results — by position | §20 |
| Results — errors | §21 |
| Discussion | §20, §24, §25, §26 |
| Limitations | §23 |
| Reproducibility statement | §27 |
| Supplementary material | Appendices A, B, C |

---

# Appendix A — Complete numerical tables

Every table in this appendix is printed in full from the frozen artefacts. Together with sections 2–28 these constitute the complete numerical record of the RAW experiment.

## A.1 All 65 candidate features — pooled SHAP rank-percentile statistics

Pooled over every cell in which each feature is eligible (§17.6). `pct` is the mean rank percentile (1.0 = most important in its cell). Ordered by family, then by mean percentile descending. **All 65 candidates appear, including every weak, contrary and never-selected feature.**

| Family | Feature | Eligible positions | cells | mean pct | median | q25 | q75 | best rank | worst rank | Top-3 | Top-5 | above mid | n pos | final sets | fold retention |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Advanced_Performance | `xG against per 90` | GK | 3 | **0.7292** | 0.6875 | 0.6875 | 0.7500 | 4 | 6 | 0 | 1 | 3 | 1 | 1 | 0.531 |
| Advanced_Performance | `Accurate progressive passes, %` | DEF | 12 | **0.6930** | 0.6565 | 0.5438 | 0.8487 | 3 | 21 | 1 | 2 | 11 | 1 | 4 | 1.000 |
| Advanced_Performance | `Prevented goals per 90` | GK | 9 | **0.5752** | 0.6667 | 0.5455 | 0.7143 | 6 | 22 | 0 | 0 | 7 | 1 | 3 | 0.844 |
| Advanced_Performance | `Aerial duels won, %` | DEF;FWD;GK;MID | 39 | **0.4667** | 0.5000 | 0.2679 | 0.6379 | 4 | 36 | 0 | 4 | 19 | 4 | 13 | 0.717 |
| Advanced_Performance | `xG per 90` | DEF;FWD;MID | 30 | **0.4663** | 0.5282 | 0.2132 | 0.7203 | 3 | 34 | 1 | 2 | 16 | 3 | 10 | 0.858 |
| Advanced_Performance | `Defensive duels won, %` | DEF;FWD;MID | 27 | **0.4649** | 0.4118 | 0.2677 | 0.6962 | 5 | 34 | 0 | 1 | 12 | 3 | 9 | 0.850 |
| Advanced_Performance | `Accurate long passes, %` | DEF;GK;MID | 36 | **0.4618** | 0.4846 | 0.2424 | 0.6337 | 3 | 32 | 1 | 3 | 15 | 3 | 12 | 0.950 |
| Advanced_Performance | `PAdj Sliding tackles` | DEF;MID | 24 | **0.4564** | 0.5071 | 0.2882 | 0.6234 | 7 | 34 | 0 | 0 | 12 | 2 | 8 | 0.963 |
| Advanced_Performance | `PAdj Interceptions` | DEF;FWD;MID | 33 | **0.4555** | 0.4828 | 0.1429 | 0.7586 | 3 | 36 | 1 | 3 | 15 | 3 | 11 | 0.875 |
| Advanced_Performance | `xA per 90` | DEF;FWD;MID | 36 | **0.4415** | 0.4650 | 0.1529 | 0.7080 | 3 | 37 | 2 | 3 | 15 | 3 | 12 | 0.950 |
| Advanced_Performance | `Accurate passes, %` | DEF;FWD;MID | 36 | **0.4341** | 0.3938 | 0.2521 | 0.6618 | 4 | 35 | 0 | 1 | 15 | 3 | 12 | 0.992 |
| Advanced_Performance | `Save rate, %` | GK | 12 | **0.3620** | 0.2708 | 0.2173 | 0.5938 | 6 | 21 | 0 | 0 | 4 | 1 | 4 | 0.906 |
| Advanced_Performance | `Accurate crosses, %` | DEF | 9 | **0.3274** | 0.2286 | 0.1600 | 0.4737 | 11 | 30 | 0 | 0 | 2 | 1 | 3 | 0.650 |
| Advanced_Performance | `Shots on target, %` | FWD | 12 | **0.3083** | 0.3778 | 0.2075 | 0.4458 | 17 | 29 | 0 | 0 | 1 | 1 | 4 | 1.000 |
| Advanced_Performance | `Successful dribbles, %` | FWD;MID | 18 | **0.3071** | 0.2656 | 0.1220 | 0.4696 | 5 | 38 | 0 | 1 | 4 | 2 | 6 | 0.750 |
| Advanced_Performance | `clean_sheet_rate` | GK | 12 | **0.2929** | 0.3019 | 0.0417 | 0.4464 | 5 | 24 | 0 | 1 | 1 | 1 | 4 | 0.969 |
| Advanced_Performance | `Accurate short / medium passes, %` | none - never selected in any cell | 0 | **NA** | NA | NA | NA | NA | NA | 0 | 0 | 0 | 1 | 0 | 0.281 |
| Traditional_Output | `Conceded goals per 90` | GK | 12 | **0.8061** | 0.8258 | 0.7292 | 0.9256 | 1 | 9 | 5 | 9 | 11 | 1 | 4 | 0.844 |
| Traditional_Output | `Shots per 90` | FWD;MID | 24 | **0.6961** | 0.8307 | 0.6407 | 0.8750 | 2 | 31 | 4 | 9 | 19 | 2 | 8 | 1.000 |
| Traditional_Output | `Non-penalty goals per 90` | FWD;MID | 24 | **0.6231** | 0.6503 | 0.5187 | 0.7348 | 4 | 25 | 0 | 3 | 18 | 2 | 8 | 0.988 |
| Traditional_Output | `Offensive duels per 90` | FWD | 12 | **0.6030** | 0.5460 | 0.4706 | 0.7878 | 4 | 25 | 0 | 3 | 7 | 1 | 4 | 1.000 |
| Traditional_Output | `Assists per 90` | FWD;MID | 24 | **0.5825** | 0.6270 | 0.5010 | 0.7407 | 4 | 32 | 0 | 2 | 18 | 2 | 8 | 0.938 |
| Traditional_Output | `Progressive passes per 90` | DEF;MID | 21 | **0.5760** | 0.5676 | 0.3243 | 0.8108 | 3 | 30 | 2 | 4 | 11 | 2 | 7 | 0.887 |
| Traditional_Output | `Passes per 90` | DEF;FWD;GK;MID | 39 | **0.5549** | 0.5714 | 0.2675 | 0.8971 | 2 | 35 | 9 | 11 | 23 | 4 | 13 | 0.891 |
| Traditional_Output | `Passes to penalty area per 90` | FWD;MID | 24 | **0.5242** | 0.5000 | 0.3170 | 0.7468 | 3 | 31 | 1 | 2 | 12 | 2 | 8 | 0.963 |
| Traditional_Output | `Dribbles per 90` | FWD;MID | 24 | **0.4859** | 0.5147 | 0.3228 | 0.6324 | 4 | 35 | 0 | 1 | 12 | 2 | 8 | 1.000 |
| Traditional_Output | `Touches in box per 90` | DEF;FWD | 21 | **0.4832** | 0.5789 | 0.2368 | 0.7188 | 6 | 31 | 0 | 0 | 11 | 2 | 7 | 0.875 |
| Traditional_Output | `Yellow cards per 90` | DEF;MID | 24 | **0.4711** | 0.4128 | 0.2689 | 0.7088 | 5 | 36 | 0 | 2 | 10 | 2 | 8 | 0.950 |
| Traditional_Output | `Progressive runs per 90` | DEF;FWD;MID | 33 | **0.4548** | 0.3929 | 0.2286 | 0.6757 | 2 | 37 | 1 | 3 | 14 | 3 | 11 | 0.908 |
| Traditional_Output | `Goals per 90` | DEF | 12 | **0.4434** | 0.3714 | 0.3017 | 0.6642 | 9 | 32 | 0 | 0 | 4 | 1 | 4 | 1.000 |
| Traditional_Output | `Average long pass length, m` | GK | 3 | **0.4306** | 0.2917 | 0.2708 | 0.5208 | 7 | 19 | 0 | 0 | 1 | 1 | 1 | 0.375 |
| Traditional_Output | `Aerial duels per 90` | DEF;FWD;MID | 30 | **0.4228** | 0.3521 | 0.2571 | 0.5958 | 4 | 33 | 0 | 2 | 11 | 3 | 10 | 0.867 |
| Traditional_Output | `Long passes per 90` | DEF;GK;MID | 30 | **0.3812** | 0.3471 | 0.1227 | 0.5860 | 3 | 38 | 1 | 1 | 11 | 3 | 10 | 0.669 |
| Traditional_Output | `Shots blocked per 90` | DEF | 6 | **0.3572** | 0.3400 | 0.2300 | 0.4255 | 15 | 32 | 0 | 0 | 1 | 1 | 2 | 0.575 |
| Traditional_Output | `Smart passes per 90` | MID | 12 | **0.3525** | 0.3251 | 0.1640 | 0.5541 | 9 | 38 | 0 | 0 | 4 | 1 | 4 | 1.000 |
| Traditional_Output | `Defensive duels per 90` | DEF;FWD;MID | 33 | **0.3510** | 0.4000 | 0.2105 | 0.5000 | 12 | 37 | 0 | 0 | 8 | 3 | 11 | 0.908 |
| Traditional_Output | `Crosses per 90` | DEF;FWD;MID | 27 | **0.3048** | 0.2069 | 0.1546 | 0.4237 | 8 | 38 | 0 | 0 | 6 | 3 | 9 | 0.742 |
| Traditional_Output | `Exits per 90` | GK | 12 | **0.2603** | 0.2292 | 0.1591 | 0.3237 | 8 | 22 | 0 | 0 | 1 | 1 | 4 | 0.750 |
| Traditional_Output | `Fouls suffered per 90` | FWD | 12 | **0.2162** | 0.1507 | 0.0683 | 0.2836 | 9 | 35 | 0 | 0 | 1 | 1 | 4 | 0.875 |
| Development_Trend | `trend_clean_sheet_rate` | GK | 6 | **0.7857** | 0.8604 | 0.7256 | 0.8945 | 2 | 13 | 2 | 4 | 5 | 1 | 2 | 0.667 |
| Development_Trend | `trend_save_rate` | GK | 6 | **0.6032** | 0.5923 | 0.4405 | 0.7083 | 3 | 14 | 1 | 1 | 3 | 1 | 2 | 0.708 |
| Development_Trend | `trend_dribbles` | FWD | 9 | **0.5533** | 0.4375 | 0.3529 | 0.8235 | 7 | 24 | 0 | 0 | 4 | 1 | 3 | 1.000 |
| Development_Trend | `trend_xg` | FWD;MID | 15 | **0.5515** | 0.5294 | 0.3919 | 0.7206 | 2 | 35 | 2 | 2 | 8 | 2 | 5 | 0.833 |
| Development_Trend | `trend_padj_interceptions` | DEF;MID | 15 | **0.5473** | 0.5714 | 0.2868 | 0.7568 | 3 | 34 | 1 | 3 | 8 | 2 | 5 | 0.833 |
| Development_Trend | `trend_avg_long_pass_length` | GK | 9 | **0.4784** | 0.4583 | 0.2381 | 0.7727 | 2 | 22 | 1 | 2 | 3 | 1 | 3 | 0.958 |
| Development_Trend | `trend_aerial_won_pct` | DEF | 6 | **0.4687** | 0.5005 | 0.3884 | 0.6295 | 11 | 27 | 0 | 0 | 3 | 1 | 2 | 0.733 |
| Development_Trend | `trend_exits` | GK | 6 | **0.4628** | 0.3920 | 0.3750 | 0.5114 | 8 | 16 | 0 | 0 | 2 | 1 | 2 | 0.792 |
| Development_Trend | `trend_progressive_passes` | DEF;MID | 18 | **0.4252** | 0.4035 | 0.1826 | 0.6128 | 3 | 38 | 1 | 3 | 6 | 2 | 6 | 0.933 |
| Development_Trend | `trend_xa` | DEF;FWD;MID | 24 | **0.3991** | 0.4267 | 0.1776 | 0.6022 | 8 | 36 | 0 | 0 | 9 | 3 | 8 | 0.889 |
| Development_Trend | `trend_defensive_duels_won_pct` | DEF | 9 | **0.3629** | 0.4138 | 0.1379 | 0.4571 | 10 | 39 | 0 | 0 | 2 | 1 | 3 | 0.933 |
| Development_Trend | `minutes_share_trend_horizon` | DEF;FWD;GK;MID | 30 | **0.3575** | 0.3780 | 0.2021 | 0.4966 | 11 | 35 | 0 | 0 | 6 | 4 | 10 | 0.858 |
| Development_Trend | `trend_touches_in_box` | FWD | 9 | **0.2692** | 0.2500 | 0.2188 | 0.3235 | 17 | 34 | 0 | 0 | 1 | 1 | 3 | 0.967 |
| Context_Exposure | `tier1_minutes_share_horizon` | DEF;FWD;GK;MID | 48 | **0.7981** | 0.8750 | 0.7186 | 0.9412 | 1 | 30 | 19 | 30 | 43 | 4 | 16 | 1.000 |
| Context_Exposure | `minutes_share_horizon` | DEF;FWD;GK;MID | 42 | **0.5753** | 0.6761 | 0.2878 | 0.8619 | 1 | 27 | 6 | 10 | 26 | 4 | 14 | 0.897 |
| Context_Exposure | `minutes_per_appearance_horizon` | DEF;FWD;GK;MID | 39 | **0.5689** | 0.6250 | 0.3618 | 0.7500 | 3 | 33 | 2 | 7 | 24 | 4 | 13 | 0.792 |
| Context_Exposure | `inj_days_out_horizon` | DEF;FWD;GK;MID | 33 | **0.4651** | 0.4706 | 0.3125 | 0.5714 | 3 | 37 | 1 | 3 | 12 | 4 | 11 | 0.719 |
| Context_Exposure | `weakest_season_minutes_share_horizon` | DEF;FWD;GK;MID | 27 | **0.4335** | 0.4167 | 0.1951 | 0.6203 | 4 | 37 | 0 | 2 | 11 | 4 | 9 | 0.713 |
| Context_Exposure | `tier_direction_horizon` | DEF;FWD;GK;MID | 30 | **0.1640** | 0.0274 | 0.0000 | 0.2647 | 6 | 38 | 0 | 0 | 5 | 4 | 10 | 0.798 |
| Market_Valuation | `mv_log_last_horizon` | DEF;FWD;GK;MID | 48 | **0.9820** | 1.0000 | 0.9934 | 1.0000 | 1 | 7 | 47 | 47 | 48 | 4 | 16 | 1.000 |
| Market_Valuation | `mv_vs_prior_peak_horizon` | DEF;FWD;GK;MID | 18 | **0.6335** | 0.7782 | 0.3359 | 0.8981 | 3 | 34 | 3 | 5 | 12 | 4 | 6 | 0.834 |
| Market_Valuation | `prior_max_paid_transfer_fee_log_horizon` | DEF;FWD;GK;MID | 45 | **0.5857** | 0.6364 | 0.3514 | 0.8125 | 2 | 34 | 4 | 8 | 31 | 4 | 15 | 0.909 |
| Market_Valuation | `mv_recent_change_horizon` | DEF;FWD;GK;MID | 30 | **0.4540** | 0.4773 | 0.2906 | 0.5902 | 5 | 34 | 0 | 2 | 13 | 4 | 10 | 0.733 |
| Market_Valuation | `prior_paid_transfers_horizon` | DEF;FWD;GK;MID | 36 | **0.3322** | 0.2367 | 0.0337 | 0.5699 | 4 | 39 | 0 | 2 | 10 | 4 | 12 | 0.705 |
| Physical_Demographic | `age_at_first_observed_rs` | DEF;FWD;GK;MID | 48 | **0.8539** | 0.9282 | 0.8482 | 0.9708 | 1 | 33 | 25 | 35 | 44 | 4 | 16 | 1.000 |
| Physical_Demographic | `height_cm` | DEF;FWD;GK;MID | 39 | **0.2655** | 0.2143 | 0.0874 | 0.3431 | 6 | 38 | 0 | 0 | 6 | 4 | 13 | 0.744 |

*Source: `e15_h2/individual_feature_stats.csv` (629 rows = 65 features x 4 scopes: ALL_ELIGIBLE, position, horizon, algorithm).*

## A.2 Per-position detail — all Advanced and all Development indicators

Within-position horizon-robustness view. `cov` is the coverage class with horizons present over that feature's **own** candidate-horizon count (§18.9). The four horizon columns are the mean rank percentile over the RF / XGB / MLP cells in which the feature was selected at that horizon — **`NA` where it was not selected, never a fabricated zero** (§17.6). `alg` is algorithm-cells present / candidate. `rk all` and `rk prof` are the within-position ranks on the conditional mean, among all features and among professional features respectively.

### A.2.1 ADVANCED_PERFORMANCE — all eligible position x feature pairs

34 rows. `Accurate short / medium passes, %` appears with coverage **ABSENT 0/4** in GK: it is a candidate but reached no final set in any cell anywhere in the study.

| Pos | Feature | cov | present/cand | RS1 | RS1_2 | RS1_3 | RS1_5 | eq-horizon mean | median | min | max | alg | cond. mean | rk all | rk prof | cells | E09 retention |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| GK | `xG against per 90` | LIMITED | 1/4 | 0.7292 | NA | NA | NA | **0.7292** | 0.7292 | 0.7292 | 0.7292 | 3/12 | **0.7292** | 8 | 3 | 3 | 0.531 |
| GK | `Aerial duels won, %` | BROAD | 3/4 | 0.5625 | 0.5556 | 0.6212 | NA | **0.5798** | 0.5625 | 0.5556 | 0.6212 | 9/12 | **0.5798** | 10 | 5 | 9 | 0.594 |
| GK | `Prevented goals per 90` | BROAD | 3/4 | NA | 0.4603 | 0.5152 | 0.7500 | **0.5752** | 0.5152 | 0.4603 | 0.7500 | 9/12 | **0.5752** | 11 | 6 | 9 | 0.844 |
| GK | `Accurate long passes, %` | PERSISTENT | 4/4 | 0.3125 | 0.6667 | 0.5909 | 0.2639 | **0.4585** | 0.4517 | 0.2639 | 0.6667 | 12/12 | **0.4585** | 15 | 9 | 12 | 1.000 |
| GK | `Save rate, %` | PERSISTENT | 4/4 | 0.1667 | 0.5238 | 0.2576 | 0.5000 | **0.3620** | 0.3788 | 0.1667 | 0.5238 | 12/12 | **0.3620** | 21 | 13 | 12 | 0.906 |
| GK | `clean_sheet_rate` | PERSISTENT | 4/4 | 0.2917 | 0.3016 | 0.2727 | 0.3056 | **0.2929** | 0.2966 | 0.2727 | 0.3056 | 12/12 | **0.2929** | 24 | 14 | 12 | 0.969 |
| GK | `Accurate short / medium passes, %` | ABSENT | 0/4 | NA | NA | NA | NA | **NA** | NA | NA | NA | 0/12 | **NA** | NA | NA | 0 | 0.281 |
| DEF | `Accurate progressive passes, %` | PERSISTENT | 4/4 | 0.6933 | 0.5747 | 0.7143 | 0.7895 | **0.6930** | 0.7038 | 0.5747 | 0.7895 | 12/12 | **0.6930** | 4 | 1 | 12 | 1.000 |
| DEF | `PAdj Interceptions` | PERSISTENT | 4/4 | 0.7600 | 0.7126 | 0.6381 | 0.5877 | **0.6746** | 0.6754 | 0.5877 | 0.7600 | 12/12 | **0.6746** | 6 | 2 | 12 | 1.000 |
| DEF | `xG per 90` | PERSISTENT | 4/4 | 0.7600 | 0.5977 | 0.5619 | 0.5702 | **0.6224** | 0.5839 | 0.5619 | 0.7600 | 12/12 | **0.6224** | 9 | 4 | 12 | 1.000 |
| DEF | `PAdj Sliding tackles` | PERSISTENT | 4/4 | 0.6933 | 0.5402 | 0.4952 | 0.6579 | **0.5967** | 0.5991 | 0.4952 | 0.6933 | 12/12 | **0.5967** | 10 | 5 | 12 | 1.000 |
| DEF | `Defensive duels won, %` | PERSISTENT | 4/4 | 0.7733 | 0.5402 | 0.4476 | 0.4123 | **0.5434** | 0.4939 | 0.4123 | 0.7733 | 12/12 | **0.5434** | 11 | 6 | 12 | 1.000 |
| DEF | `xA per 90` | PERSISTENT | 4/4 | 0.4533 | 0.7241 | 0.4095 | 0.4123 | **0.4998** | 0.4328 | 0.4095 | 0.7241 | 12/12 | **0.4998** | 16 | 9 | 12 | 0.975 |
| DEF | `Accurate passes, %` | PERSISTENT | 4/4 | 0.5867 | 0.3563 | 0.5238 | 0.5088 | **0.4939** | 0.5163 | 0.3563 | 0.5867 | 12/12 | **0.4939** | 17 | 10 | 12 | 1.000 |
| DEF | `Aerial duels won, %` | BROAD | 3/4 | NA | 0.5057 | 0.4762 | 0.4298 | **0.4706** | 0.4762 | 0.4298 | 0.5057 | 9/12 | **0.4706** | 19 | 11 | 9 | 0.800 |
| DEF | `Accurate long passes, %` | PERSISTENT | 4/4 | 0.5600 | 0.2989 | 0.5714 | 0.3684 | **0.4497** | 0.4642 | 0.2989 | 0.5714 | 12/12 | **0.4497** | 22 | 14 | 12 | 0.900 |
| DEF | `Accurate crosses, %` | BROAD | 3/4 | 0.0933 | NA | 0.3714 | 0.5175 | **0.3274** | 0.3714 | 0.0933 | 0.5175 | 9/12 | **0.3274** | 34 | 24 | 9 | 0.650 |
| MID | `Defensive duels won, %` | LIMITED | 2/4 | NA | 0.4412 | 0.7207 | NA | **0.5809** | 0.5809 | 0.4412 | 0.7207 | 6/12 | **0.5809** | 9 | 4 | 6 | 0.800 |
| MID | `Accurate passes, %` | PERSISTENT | 4/4 | 0.5000 | 0.5098 | 0.7748 | 0.2973 | **0.5205** | 0.5049 | 0.2973 | 0.7748 | 12/12 | **0.5205** | 16 | 9 | 12 | 0.975 |
| MID | `Accurate long passes, %` | PERSISTENT | 4/4 | 0.3485 | 0.4608 | 0.3153 | 0.7838 | **0.4771** | 0.4046 | 0.3153 | 0.7838 | 12/12 | **0.4771** | 19 | 11 | 12 | 0.950 |
| MID | `PAdj Interceptions` | BROAD | 3/4 | NA | 0.2255 | 0.3243 | 0.4505 | **0.3334** | 0.3243 | 0.2255 | 0.4505 | 9/12 | **0.3334** | 33 | 21 | 9 | 0.750 |
| MID | `PAdj Sliding tackles` | PERSISTENT | 4/4 | 0.3182 | 0.3333 | 0.4505 | 0.1622 | **0.3160** | 0.3258 | 0.1622 | 0.4505 | 12/12 | **0.3160** | 34 | 22 | 12 | 0.925 |
| MID | `xG per 90` | BROAD | 3/4 | 0.2879 | 0.1667 | 0.4054 | NA | **0.2867** | 0.2879 | 0.1667 | 0.4054 | 9/12 | **0.2867** | 35 | 23 | 9 | 0.775 |
| MID | `Aerial duels won, %` | PERSISTENT | 4/4 | 0.2727 | 0.2941 | 0.2793 | 0.2613 | **0.2768** | 0.2760 | 0.2613 | 0.2941 | 12/12 | **0.2768** | 36 | 24 | 12 | 0.750 |
| MID | `Successful dribbles, %` | BROAD | 3/4 | NA | 0.2941 | 0.1532 | 0.2793 | **0.2422** | 0.2793 | 0.1532 | 0.2941 | 9/12 | **0.2422** | 37 | 25 | 9 | 0.725 |
| MID | `xA per 90` | PERSISTENT | 4/4 | 0.1212 | 0.1961 | 0.1802 | 0.4234 | **0.2302** | 0.1881 | 0.1212 | 0.4234 | 12/12 | **0.2302** | 38 | 26 | 12 | 0.875 |
| FWD | `Aerial duels won, %` | BROAD | 3/4 | 0.5714 | 0.7083 | 0.5294 | NA | **0.6031** | 0.5714 | 0.5294 | 0.7083 | 9/12 | **0.6031** | 10 | 5 | 9 | 0.725 |
| FWD | `xA per 90` | PERSISTENT | 4/4 | 0.4286 | 0.6458 | 0.6569 | 0.6471 | **0.5946** | 0.6464 | 0.4286 | 0.6569 | 12/12 | **0.5946** | 12 | 7 | 12 | 1.000 |
| FWD | `xG per 90` | BROAD | 3/4 | 0.3452 | 0.4583 | 0.5098 | NA | **0.4378** | 0.4583 | 0.3452 | 0.5098 | 9/12 | **0.4378** | 24 | 14 | 9 | 0.800 |
| FWD | `Successful dribbles, %` | BROAD | 3/4 | NA | 0.3021 | 0.1667 | 0.6471 | **0.3719** | 0.3021 | 0.1667 | 0.6471 | 9/12 | **0.3719** | 27 | 16 | 9 | 0.775 |
| FWD | `PAdj Interceptions` | PERSISTENT | 4/4 | 0.1071 | 0.4792 | 0.2157 | 0.5098 | **0.3279** | 0.3474 | 0.1071 | 0.5098 | 12/12 | **0.3279** | 29 | 18 | 12 | 0.875 |
| FWD | `Shots on target, %` | PERSISTENT | 4/4 | 0.0119 | 0.4271 | 0.3824 | 0.4118 | **0.3083** | 0.3971 | 0.0119 | 0.4271 | 12/12 | **0.3083** | 31 | 19 | 12 | 1.000 |
| FWD | `Accurate passes, %` | PERSISTENT | 4/4 | 0.3095 | 0.4792 | 0.1863 | 0.1765 | **0.2879** | 0.2479 | 0.1765 | 0.4792 | 12/12 | **0.2879** | 34 | 22 | 12 | 1.000 |
| FWD | `Defensive duels won, %` | BROAD | 3/4 | 0.3095 | NA | 0.4510 | 0.0882 | **0.2829** | 0.3095 | 0.0882 | 0.4510 | 9/12 | **0.2829** | 35 | 23 | 9 | 0.750 |

### A.2.2 The 16 Development indicators — all eligible position x feature pairs

33 rows, spanning the three families that carry the development component (§4.5).

| Pos | Feature | cov | present/cand | RS1 | RS1_2 | RS1_3 | RS1_5 | eq-horizon mean | median | min | max | alg | cond. mean | rk all | rk prof | cells | E09 retention |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| GK | `mv_vs_prior_peak_horizon` | BROAD | 1/2 | NA | NA | NA | 0.7917 | **0.7917** | 0.7917 | 0.7917 | 0.7917 | 3/6 | **0.7917** | 4 | NA | 3 | 0.688 |
| GK | `trend_clean_sheet_rate` | BROAD | 2/3 | NA | 0.9048 | 0.6667 | NA | **0.7857** | 0.7857 | 0.6667 | 0.9048 | 6/9 | **0.7857** | 5 | 2 | 6 | 0.667 |
| GK | `trend_save_rate` | BROAD | 2/3 | NA | 0.4286 | NA | 0.7778 | **0.6032** | 0.6032 | 0.4286 | 0.7778 | 6/9 | **0.6032** | 9 | 4 | 6 | 0.708 |
| GK | `trend_avg_long_pass_length` | PERSISTENT | 3/3 | NA | 0.1270 | 0.8636 | 0.4444 | **0.4784** | 0.4444 | 0.1270 | 0.8636 | 9/9 | **0.4784** | 13 | 7 | 9 | 0.958 |
| GK | `trend_exits` | BROAD | 2/3 | NA | NA | 0.4394 | 0.4861 | **0.4628** | 0.4628 | 0.4394 | 0.4861 | 6/9 | **0.4628** | 14 | 8 | 6 | 0.792 |
| GK | `mv_recent_change_horizon` | PERSISTENT | 3/3 | NA | 0.3175 | 0.6212 | 0.3889 | **0.4425** | 0.3889 | 0.3175 | 0.6212 | 9/9 | **0.4425** | 16 | NA | 9 | 0.833 |
| GK | `minutes_share_trend_horizon` | PERSISTENT | 3/3 | NA | 0.4127 | 0.4848 | 0.3472 | **0.4149** | 0.4127 | 0.3472 | 0.4848 | 9/9 | **0.4149** | 19 | 12 | 9 | 1.000 |
| GK | `tier_direction_horizon` | PERSISTENT | 3/3 | NA | 0.1111 | 0.2121 | 0.1806 | **0.1679** | 0.1806 | 0.1111 | 0.2121 | 9/9 | **0.1679** | 28 | NA | 9 | 0.958 |
| DEF | `minutes_share_trend_horizon` | BROAD | 2/3 | NA | NA | 0.3714 | 0.6930 | **0.5322** | 0.5322 | 0.3714 | 0.6930 | 6/9 | **0.5322** | 13 | 8 | 6 | 0.833 |
| DEF | `mv_vs_prior_peak_horizon` | PERSISTENT | 2/2 | NA | NA | 0.4000 | 0.5877 | **0.4939** | 0.4939 | 0.4000 | 0.5877 | 6/6 | **0.4939** | 18 | NA | 6 | 1.000 |
| DEF | `trend_aerial_won_pct` | BROAD | 2/3 | NA | 0.4023 | NA | 0.5351 | **0.4687** | 0.4687 | 0.4023 | 0.5351 | 6/9 | **0.4687** | 20 | 12 | 6 | 0.733 |
| DEF | `mv_recent_change_horizon` | BROAD | 2/3 | NA | 0.5862 | NA | 0.2895 | **0.4378** | 0.4378 | 0.2895 | 0.5862 | 6/9 | **0.4378** | 25 | NA | 6 | 0.667 |
| DEF | `trend_xa` | BROAD | 2/3 | NA | NA | 0.3048 | 0.5614 | **0.4331** | 0.4331 | 0.3048 | 0.5614 | 6/9 | **0.4331** | 26 | 17 | 6 | 0.800 |
| DEF | `trend_padj_interceptions` | PERSISTENT | 3/3 | NA | 0.3333 | 0.5619 | 0.2105 | **0.3686** | 0.3333 | 0.2105 | 0.5619 | 9/9 | **0.3686** | 28 | 19 | 9 | 1.000 |
| DEF | `trend_defensive_duels_won_pct` | PERSISTENT | 3/3 | NA | 0.2759 | 0.6286 | 0.1842 | **0.3629** | 0.2759 | 0.1842 | 0.6286 | 9/9 | **0.3629** | 31 | 21 | 9 | 0.933 |
| DEF | `trend_progressive_passes` | PERSISTENT | 3/3 | NA | 0.4598 | 0.3048 | 0.0789 | **0.2812** | 0.3048 | 0.0789 | 0.4598 | 9/9 | **0.2812** | 36 | 26 | 9 | 0.900 |
| DEF | `tier_direction_horizon` | PERSISTENT | 3/3 | NA | 0.0000 | 0.2000 | 0.2807 | **0.1602** | 0.2000 | 0.0000 | 0.2807 | 9/9 | **0.1602** | 39 | NA | 9 | 1.000 |
| MID | `trend_padj_interceptions` | BROAD | 2/3 | NA | NA | 0.7838 | 0.8468 | **0.8153** | 0.8153 | 0.7838 | 0.8468 | 6/9 | **0.8153** | 4 | 1 | 6 | 0.667 |
| MID | `mv_vs_prior_peak_horizon` | PERSISTENT | 2/2 | NA | NA | 0.6577 | 0.5405 | **0.5991** | 0.5991 | 0.5405 | 0.6577 | 6/6 | **0.5991** | 8 | NA | 6 | 1.000 |
| MID | `trend_progressive_passes` | PERSISTENT | 3/3 | NA | 0.8431 | 0.5766 | 0.2883 | **0.5693** | 0.5766 | 0.2883 | 0.8431 | 9/9 | **0.5693** | 12 | 7 | 9 | 0.967 |
| MID | `trend_xg` | PERSISTENT | 3/3 | NA | 0.6961 | 0.4775 | 0.4955 | **0.5564** | 0.4955 | 0.4775 | 0.6961 | 9/9 | **0.5564** | 14 | 8 | 9 | 0.967 |
| MID | `mv_recent_change_horizon` | BROAD | 2/3 | NA | 0.5196 | NA | 0.5045 | **0.5121** | 0.5121 | 0.5045 | 0.5196 | 6/9 | **0.5121** | 17 | NA | 6 | 0.667 |
| MID | `trend_xa` | PERSISTENT | 3/3 | NA | 0.6078 | 0.4865 | 0.3153 | **0.4699** | 0.4865 | 0.3153 | 0.6078 | 9/9 | **0.4699** | 21 | 13 | 9 | 1.000 |
| MID | `minutes_share_trend_horizon` | PERSISTENT | 3/3 | NA | 0.0490 | 0.3243 | 0.2883 | **0.2205** | 0.2883 | 0.0490 | 0.3243 | 9/9 | **0.2205** | 39 | 27 | 9 | 0.967 |
| MID | `tier_direction_horizon` | LIMITED | 1/3 | NA | NA | 0.0180 | NA | **0.0180** | 0.0180 | 0.0180 | 0.0180 | 3/9 | **0.0180** | 41 | NA | 3 | 0.333 |
| FWD | `mv_vs_prior_peak_horizon` | BROAD | 1/2 | NA | NA | NA | 0.8235 | **0.8235** | 0.8235 | 0.8235 | 0.8235 | 3/6 | **0.8235** | 3 | NA | 3 | 0.650 |
| FWD | `trend_dribbles` | PERSISTENT | 3/3 | NA | 0.3854 | 0.6078 | 0.6667 | **0.5533** | 0.6078 | 0.3854 | 0.6667 | 9/9 | **0.5533** | 14 | 9 | 9 | 1.000 |
| FWD | `trend_xg` | BROAD | 2/3 | NA | NA | 0.3039 | 0.7843 | **0.5441** | 0.5441 | 0.3039 | 0.7843 | 6/9 | **0.5441** | 15 | 10 | 6 | 0.700 |
| FWD | `mv_recent_change_horizon` | PERSISTENT | 3/3 | NA | 0.3125 | 0.5392 | 0.4608 | **0.4375** | 0.4608 | 0.3125 | 0.5392 | 9/9 | **0.4375** | 25 | NA | 9 | 0.767 |
| FWD | `trend_xa` | PERSISTENT | 3/3 | NA | 0.5833 | 0.2059 | 0.1275 | **0.3056** | 0.2059 | 0.1275 | 0.5833 | 9/9 | **0.3056** | 32 | 20 | 9 | 0.867 |
| FWD | `minutes_share_trend_horizon` | BROAD | 2/3 | NA | 0.2708 | NA | 0.3333 | **0.3021** | 0.3021 | 0.2708 | 0.3333 | 6/9 | **0.3021** | 33 | 21 | 6 | 0.633 |
| FWD | `trend_touches_in_box` | PERSISTENT | 3/3 | NA | 0.2292 | 0.1471 | 0.4314 | **0.2692** | 0.2292 | 0.1471 | 0.4314 | 9/9 | **0.2692** | 36 | 24 | 9 | 0.967 |
| FWD | `tier_direction_horizon` | PERSISTENT | 3/3 | NA | 0.0104 | 0.1471 | 0.4804 | **0.2126** | 0.1471 | 0.0104 | 0.4804 | 9/9 | **0.2126** | 39 | NA | 9 | 0.900 |

*Source: `e15_h2/individual_feature_rank_within_position.csv` (150 rows x 28 columns).*

## A.3 Complete cross-validated performance — all 64 cells

> **This is CV evidence from TRAIN outer folds. It is NOT sealed-TEST performance (A.4).** Mean ± SD over the K outer folds; the CV estimate includes per-fold feature selection (§10.3).

| dataset_id | Algo | K | Macro ROC AUC | Macro AP | Macro F1 | Macro Precision | Macro Recall | Accuracy |
|---|---|---:|---|---|---|---|---|---|
| GK_RS1 | LOGREG | 8 | 0.6005 ± 0.1858 | 0.5505 ± 0.1901 | 0.4572 ± 0.1549 | 0.4485 ± 0.1460 | 0.5139 ± 0.2011 | 0.5907 ± 0.1121 |
| GK_RS1 | RF | 8 | 0.5218 ± 0.1835 | 0.4693 ± 0.1169 | 0.3819 ± 0.0874 | 0.4348 ± 0.1472 | 0.3976 ± 0.0782 | 0.6209 ± 0.1028 |
| GK_RS1 | XGB | 8 | 0.4745 ± 0.1515 | 0.4384 ± 0.1233 | 0.3351 ± 0.0847 | 0.3443 ± 0.1057 | 0.3553 ± 0.1147 | 0.5103 ± 0.0561 |
| GK_RS1 | MLP | 8 | 0.5971 ± 0.1643 | 0.5625 ± 0.1953 | 0.4161 ± 0.1672 | 0.4159 ± 0.1508 | 0.4647 ± 0.2268 | 0.5350 ± 0.1183 |
| GK_RS1_2 | LOGREG | 8 | 0.5922 ± 0.2129 | 0.5479 ± 0.1954 | 0.4163 ± 0.1466 | 0.4116 ± 0.1398 | 0.4769 ± 0.1973 | 0.5549 ± 0.0898 |
| GK_RS1_2 | RF | 8 | 0.5806 ± 0.2085 | 0.5180 ± 0.1917 | 0.3422 ± 0.0805 | 0.3578 ± 0.1366 | 0.3571 ± 0.0552 | 0.6016 ± 0.1052 |
| GK_RS1_2 | XGB | 8 | 0.6542 ± 0.1450 | 0.5498 ± 0.1275 | 0.3991 ± 0.1162 | 0.3856 ± 0.1220 | 0.4427 ± 0.1431 | 0.6099 ± 0.0457 |
| GK_RS1_2 | MLP | 8 | 0.6101 ± 0.1846 | 0.5495 ± 0.2176 | 0.4579 ± 0.2205 | 0.4546 ± 0.2150 | 0.4861 ± 0.2338 | 0.6126 ± 0.1414 |
| GK_RS1_3 | LOGREG | 8 | 0.7471 ± 0.1207 | 0.6161 ± 0.1027 | 0.5152 ± 0.0823 | 0.5588 ± 0.1143 | 0.5255 ± 0.1037 | 0.7150 ± 0.1022 |
| GK_RS1_3 | RF | 8 | 0.7462 ± 0.1363 | 0.6420 ± 0.1301 | 0.4737 ± 0.0556 | 0.4820 ± 0.0606 | 0.4890 ± 0.0508 | 0.7589 ± 0.0544 |
| GK_RS1_3 | XGB | 8 | 0.6568 ± 0.1341 | 0.5553 ± 0.0846 | 0.4381 ± 0.0834 | 0.4486 ± 0.0714 | 0.4398 ± 0.0903 | 0.6738 ± 0.1332 |
| GK_RS1_3 | MLP | 8 | 0.7562 ± 0.1483 | 0.6519 ± 0.1081 | 0.5541 ± 0.1130 | 0.5954 ± 0.1272 | 0.5729 ± 0.1483 | 0.7253 ± 0.1388 |
| GK_RS1_5 | LOGREG | 8 | 0.8494 ± 0.1543 | 0.7355 ± 0.1961 | 0.6024 ± 0.1833 | 0.6089 ± 0.1660 | 0.6377 ± 0.2163 | 0.7802 ± 0.1652 |
| GK_RS1_5 | RF | 8 | 0.8895 ± 0.0776 | 0.7761 ± 0.1535 | 0.5353 ± 0.0956 | 0.5179 ± 0.0833 | 0.5747 ± 0.1229 | 0.7685 ± 0.0964 |
| GK_RS1_5 | XGB | 8 | 0.8920 ± 0.0933 | 0.7822 ± 0.1574 | 0.6263 ± 0.1353 | 0.6190 ± 0.1530 | 0.6690 ± 0.1516 | 0.7885 ± 0.1086 |
| GK_RS1_5 | MLP | 8 | 0.8482 ± 0.1643 | 0.7219 ± 0.1861 | 0.6183 ± 0.2149 | 0.6240 ± 0.2233 | 0.6730 ± 0.2373 | 0.7995 ± 0.1540 |
| DEF_RS1 | LOGREG | 10 | 0.7338 ± 0.0671 | 0.4949 ± 0.0977 | 0.4336 ± 0.1128 | 0.4422 ± 0.1044 | 0.5193 ± 0.1363 | 0.6457 ± 0.0605 |
| DEF_RS1 | RF | 10 | 0.7200 ± 0.0905 | 0.4758 ± 0.1053 | 0.3895 ± 0.0456 | 0.3970 ± 0.0607 | 0.3958 ± 0.0469 | 0.7750 ± 0.0585 |
| DEF_RS1 | XGB | 10 | 0.7204 ± 0.0791 | 0.4698 ± 0.0668 | 0.3806 ± 0.0664 | 0.3888 ± 0.0745 | 0.3796 ± 0.0638 | 0.7718 ± 0.0627 |
| DEF_RS1 | MLP | 10 | 0.7140 ± 0.1104 | 0.4476 ± 0.0559 | 0.3586 ± 0.0586 | 0.3617 ± 0.0643 | 0.3612 ± 0.0587 | 0.7310 ± 0.0543 |
| DEF_RS1_2 | LOGREG | 10 | 0.7859 ± 0.0473 | 0.5581 ± 0.1238 | 0.4498 ± 0.0542 | 0.4404 ± 0.0403 | 0.5620 ± 0.1324 | 0.6870 ± 0.0370 |
| DEF_RS1_2 | RF | 10 | 0.8034 ± 0.0678 | 0.5564 ± 0.1243 | 0.4255 ± 0.0442 | 0.4454 ± 0.0479 | 0.4269 ± 0.0467 | 0.8334 ± 0.0304 |
| DEF_RS1_2 | XGB | 10 | 0.8170 ± 0.0526 | 0.5830 ± 0.1046 | 0.4744 ± 0.0860 | 0.5242 ± 0.1198 | 0.4730 ± 0.1070 | 0.8489 ± 0.0286 |
| DEF_RS1_2 | MLP | 10 | 0.7900 ± 0.0637 | 0.5779 ± 0.1175 | 0.5191 ± 0.1309 | 0.5429 ± 0.1511 | 0.5235 ± 0.1390 | 0.8037 ± 0.0418 |
| DEF_RS1_3 | LOGREG | 10 | 0.7928 ± 0.0701 | 0.5245 ± 0.0972 | 0.4727 ± 0.0672 | 0.4655 ± 0.0593 | 0.5497 ± 0.0998 | 0.7156 ± 0.0459 |
| DEF_RS1_3 | RF | 10 | 0.8272 ± 0.0743 | 0.5799 ± 0.1002 | 0.4181 ± 0.0491 | 0.4242 ± 0.0610 | 0.4227 ± 0.0481 | 0.8266 ± 0.0187 |
| DEF_RS1_3 | XGB | 10 | 0.8238 ± 0.0754 | 0.5284 ± 0.0693 | 0.4413 ± 0.0717 | 0.4650 ± 0.0679 | 0.4365 ± 0.0728 | 0.8297 ± 0.0238 |
| DEF_RS1_3 | MLP | 10 | 0.7905 ± 0.0780 | 0.5244 ± 0.0846 | 0.4510 ± 0.0809 | 0.4651 ± 0.0929 | 0.4621 ± 0.0916 | 0.8063 ± 0.0484 |
| DEF_RS1_5 | LOGREG | 10 | 0.8581 ± 0.0502 | 0.5824 ± 0.0833 | 0.5112 ± 0.0821 | 0.4876 ± 0.0586 | 0.6158 ± 0.1663 | 0.7505 ± 0.0481 |
| DEF_RS1_5 | RF | 10 | 0.8815 ± 0.0401 | 0.6435 ± 0.1020 | 0.5079 ± 0.0937 | 0.4943 ± 0.0751 | 0.5393 ± 0.1271 | 0.8352 ± 0.0345 |
| DEF_RS1_5 | XGB | 10 | 0.8626 ± 0.0466 | 0.6427 ± 0.0971 | 0.5442 ± 0.0837 | 0.5380 ± 0.0964 | 0.6028 ± 0.1420 | 0.8259 ± 0.0409 |
| DEF_RS1_5 | MLP | 10 | 0.8463 ± 0.0695 | 0.6139 ± 0.0997 | 0.5444 ± 0.1008 | 0.5282 ± 0.0939 | 0.5858 ± 0.1422 | 0.8213 ± 0.0371 |
| MID_RS1 | LOGREG | 10 | 0.6503 ± 0.0813 | 0.4566 ± 0.0526 | 0.3730 ± 0.0601 | 0.4096 ± 0.0435 | 0.3759 ± 0.1116 | 0.5763 ± 0.0631 |
| MID_RS1 | RF | 10 | 0.6476 ± 0.0938 | 0.4564 ± 0.0537 | 0.3836 ± 0.0442 | 0.3959 ± 0.0555 | 0.3917 ± 0.0532 | 0.7234 ± 0.0745 |
| MID_RS1 | XGB | 10 | 0.6832 ± 0.0994 | 0.4755 ± 0.0669 | 0.4212 ± 0.0591 | 0.4237 ± 0.0594 | 0.4364 ± 0.0645 | 0.7490 ± 0.0778 |
| MID_RS1 | MLP | 10 | 0.6712 ± 0.0524 | 0.4709 ± 0.0274 | 0.4073 ± 0.0421 | 0.4108 ± 0.0473 | 0.4088 ± 0.0375 | 0.7323 ± 0.0556 |
| MID_RS1_2 | LOGREG | 10 | 0.7559 ± 0.0694 | 0.4857 ± 0.0615 | 0.4120 ± 0.0638 | 0.4254 ± 0.0454 | 0.4519 ± 0.0975 | 0.6558 ± 0.0857 |
| MID_RS1_2 | RF | 10 | 0.7905 ± 0.0507 | 0.5244 ± 0.0588 | 0.4225 ± 0.0576 | 0.4244 ± 0.0663 | 0.4312 ± 0.0636 | 0.7782 ± 0.0419 |
| MID_RS1_2 | XGB | 10 | 0.7620 ± 0.0499 | 0.5246 ± 0.0664 | 0.3976 ± 0.0762 | 0.3971 ± 0.0744 | 0.4061 ± 0.0808 | 0.7367 ± 0.0353 |
| MID_RS1_2 | MLP | 10 | 0.7326 ± 0.0611 | 0.4941 ± 0.0658 | 0.4348 ± 0.0874 | 0.4489 ± 0.1061 | 0.4317 ± 0.0818 | 0.7405 ± 0.0564 |
| MID_RS1_3 | LOGREG | 10 | 0.7822 ± 0.0347 | 0.5130 ± 0.0582 | 0.4251 ± 0.0598 | 0.4277 ± 0.0576 | 0.4916 ± 0.0995 | 0.6685 ± 0.0305 |
| MID_RS1_3 | RF | 10 | 0.8173 ± 0.0563 | 0.5546 ± 0.0586 | 0.4514 ± 0.0486 | 0.4615 ± 0.0724 | 0.4624 ± 0.0446 | 0.7882 ± 0.0633 |
| MID_RS1_3 | XGB | 10 | 0.7971 ± 0.0463 | 0.5172 ± 0.0302 | 0.4492 ± 0.0330 | 0.4488 ± 0.0294 | 0.4595 ± 0.0478 | 0.7804 ± 0.0494 |
| MID_RS1_3 | MLP | 10 | 0.7543 ± 0.0531 | 0.5095 ± 0.0415 | 0.4383 ± 0.0598 | 0.4337 ± 0.0506 | 0.4517 ± 0.0743 | 0.7557 ± 0.0401 |
| MID_RS1_5 | LOGREG | 10 | 0.8476 ± 0.0592 | 0.5745 ± 0.1137 | 0.5287 ± 0.0886 | 0.5179 ± 0.0738 | 0.5830 ± 0.1264 | 0.7752 ± 0.0733 |
| MID_RS1_5 | RF | 10 | 0.8957 ± 0.0420 | 0.6705 ± 0.1073 | 0.4842 ± 0.0725 | 0.4803 ± 0.0672 | 0.5033 ± 0.0872 | 0.8209 ± 0.0487 |
| MID_RS1_5 | XGB | 10 | 0.8989 ± 0.0363 | 0.6686 ± 0.0988 | 0.5551 ± 0.1427 | 0.5446 ± 0.1378 | 0.5722 ± 0.1495 | 0.8247 ± 0.0360 |
| MID_RS1_5 | MLP | 10 | 0.8430 ± 0.0518 | 0.5444 ± 0.0431 | 0.4932 ± 0.0656 | 0.4877 ± 0.0652 | 0.5041 ± 0.0723 | 0.8055 ± 0.0464 |
| FWD_RS1 | LOGREG | 10 | 0.7101 ± 0.1136 | 0.5867 ± 0.1443 | 0.4420 ± 0.0757 | 0.4349 ± 0.0555 | 0.5296 ± 0.1504 | 0.5972 ± 0.0798 |
| FWD_RS1 | RF | 10 | 0.7404 ± 0.0870 | 0.6353 ± 0.1305 | 0.5044 ± 0.1379 | 0.5279 ± 0.1593 | 0.5096 ± 0.1459 | 0.7424 ± 0.0592 |
| FWD_RS1 | XGB | 10 | 0.7247 ± 0.0724 | 0.5841 ± 0.1346 | 0.4967 ± 0.1299 | 0.4893 ± 0.1263 | 0.5359 ± 0.1693 | 0.7219 ± 0.0546 |
| FWD_RS1 | MLP | 10 | 0.7141 ± 0.0891 | 0.5915 ± 0.1471 | 0.4843 ± 0.1455 | 0.4924 ± 0.1477 | 0.5239 ± 0.1849 | 0.6914 ± 0.0819 |
| FWD_RS1_2 | LOGREG | 10 | 0.7476 ± 0.0861 | 0.6165 ± 0.1672 | 0.4687 ± 0.0895 | 0.4600 ± 0.0661 | 0.5493 ± 0.1575 | 0.6104 ± 0.0550 |
| FWD_RS1_2 | RF | 10 | 0.7469 ± 0.1269 | 0.6120 ± 0.1482 | 0.5055 ± 0.1061 | 0.5194 ± 0.1120 | 0.5183 ± 0.1373 | 0.7208 ± 0.0633 |
| FWD_RS1_2 | XGB | 10 | 0.7521 ± 0.0822 | 0.5739 ± 0.1206 | 0.5003 ± 0.1273 | 0.4942 ± 0.1295 | 0.5312 ± 0.1494 | 0.6882 ± 0.0606 |
| FWD_RS1_2 | MLP | 10 | 0.7276 ± 0.0696 | 0.5445 ± 0.1317 | 0.4336 ± 0.1322 | 0.4454 ± 0.1580 | 0.4571 ± 0.1594 | 0.6659 ± 0.0664 |
| FWD_RS1_3 | LOGREG | 10 | 0.7615 ± 0.0875 | 0.5966 ± 0.1241 | 0.4947 ± 0.0938 | 0.4864 ± 0.0735 | 0.5752 ± 0.1594 | 0.6584 ± 0.0514 |
| FWD_RS1_3 | RF | 10 | 0.8280 ± 0.0714 | 0.6598 ± 0.1168 | 0.4904 ± 0.1293 | 0.4895 ± 0.1256 | 0.5090 ± 0.1428 | 0.7502 ± 0.0506 |
| FWD_RS1_3 | XGB | 10 | 0.7891 ± 0.0758 | 0.6102 ± 0.1246 | 0.4933 ± 0.1254 | 0.4864 ± 0.1336 | 0.5315 ± 0.1481 | 0.7082 ± 0.0457 |
| FWD_RS1_3 | MLP | 10 | 0.7124 ± 0.0959 | 0.5451 ± 0.1380 | 0.4980 ± 0.1320 | 0.4981 ± 0.1367 | 0.5114 ± 0.1414 | 0.7103 ± 0.0521 |
| FWD_RS1_5 | LOGREG | 10 | 0.8338 ± 0.0564 | 0.6546 ± 0.1148 | 0.5104 ± 0.0871 | 0.4950 ± 0.0675 | 0.5800 ± 0.1487 | 0.7212 ± 0.0637 |
| FWD_RS1_5 | RF | 10 | 0.8754 ± 0.0475 | 0.7044 ± 0.0833 | 0.5565 ± 0.1096 | 0.5827 ± 0.1360 | 0.5642 ± 0.1207 | 0.8195 ± 0.0516 |
| FWD_RS1_5 | XGB | 10 | 0.8634 ± 0.0515 | 0.6982 ± 0.0956 | 0.5841 ± 0.1133 | 0.5896 ± 0.1363 | 0.6275 ± 0.1352 | 0.7945 ± 0.0645 |
| FWD_RS1_5 | MLP | 10 | 0.8511 ± 0.0446 | 0.6675 ± 0.1172 | 0.5749 ± 0.1160 | 0.5716 ± 0.1199 | 0.6217 ± 0.1498 | 0.7815 ± 0.0522 |

*Source: `e18_freeze/results/tables/TABLE_C_cv_performance.csv` (64 rows; per-class means and SDs for every metric are in the same artefact).*

## A.4 Complete per-class sealed-TEST performance — all 64 cells x 3 classes

> **This is the single sealed-TEST evaluation of the 64 final models on 421 held-out players (§11.2). It is NOT cross-validation (A.3).** Macro rows are in §12.2.

| dataset_id | Algo | Class | Precision | Recall | F1 | ROC AUC | Avg Precision | Support |
|---|---|---|---:|---:|---:|---:|---:|---:|
| GK_RS1 | LOGREG | Regular | 0.8571 | 0.6667 | 0.7500 | 0.7346 | 0.8758 | 18 |
| GK_RS1 | LOGREG | Elite | 0.2727 | 0.4286 | 0.3333 | 0.4929 | 0.2694 | 7 |
| GK_RS1 | LOGREG | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.3600 | 0.0871 | 2 |
| GK_RS1 | RF | Regular | 0.7500 | 0.8333 | 0.7895 | 0.7284 | 0.7960 | 18 |
| GK_RS1 | RF | Elite | 0.4000 | 0.2857 | 0.3333 | 0.6429 | 0.3761 | 7 |
| GK_RS1 | RF | Superstar | 0.5000 | 0.5000 | 0.5000 | 0.8600 | 0.6111 | 2 |
| GK_RS1 | XGB | Regular | 0.8333 | 0.8333 | 0.8333 | 0.7840 | 0.8474 | 18 |
| GK_RS1 | XGB | Elite | 0.3333 | 0.2857 | 0.3077 | 0.5143 | 0.3639 | 7 |
| GK_RS1 | XGB | Superstar | 0.3333 | 0.5000 | 0.4000 | 0.8400 | 0.2917 | 2 |
| GK_RS1 | MLP | Regular | 0.6667 | 0.6667 | 0.6667 | 0.6667 | 0.8364 | 18 |
| GK_RS1 | MLP | Elite | 0.1429 | 0.1429 | 0.1429 | 0.5643 | 0.3000 | 7 |
| GK_RS1 | MLP | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.8000 | 0.2250 | 2 |
| GK_RS1_2 | LOGREG | Regular | 0.8125 | 0.7222 | 0.7647 | 0.7037 | 0.8617 | 18 |
| GK_RS1_2 | LOGREG | Elite | 0.3000 | 0.4286 | 0.3529 | 0.5714 | 0.3255 | 7 |
| GK_RS1_2 | LOGREG | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.5200 | 0.1455 | 2 |
| GK_RS1_2 | RF | Regular | 0.7619 | 0.8889 | 0.8205 | 0.8025 | 0.8784 | 18 |
| GK_RS1_2 | RF | Elite | 0.4000 | 0.2857 | 0.3333 | 0.5929 | 0.5011 | 7 |
| GK_RS1_2 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.8000 | 0.2667 | 2 |
| GK_RS1_2 | XGB | Regular | 0.9091 | 0.5556 | 0.6897 | 0.8086 | 0.8906 | 18 |
| GK_RS1_2 | XGB | Elite | 0.3333 | 0.5714 | 0.4211 | 0.6786 | 0.5371 | 7 |
| GK_RS1_2 | XGB | Superstar | 0.2500 | 0.5000 | 0.3333 | 0.7000 | 0.1769 | 2 |
| GK_RS1_2 | MLP | Regular | 0.7778 | 0.7778 | 0.7778 | 0.6543 | 0.7810 | 18 |
| GK_RS1_2 | MLP | Elite | 0.4286 | 0.4286 | 0.4286 | 0.5643 | 0.3409 | 7 |
| GK_RS1_2 | MLP | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.6400 | 0.1500 | 2 |
| GK_RS1_3 | LOGREG | Regular | 0.8824 | 0.8333 | 0.8571 | 0.8580 | 0.9226 | 18 |
| GK_RS1_3 | LOGREG | Elite | 0.3333 | 0.2857 | 0.3077 | 0.5000 | 0.3264 | 7 |
| GK_RS1_3 | LOGREG | Superstar | 0.2500 | 0.5000 | 0.3333 | 0.6000 | 0.1776 | 2 |
| GK_RS1_3 | RF | Regular | 0.7500 | 0.8333 | 0.7895 | 0.7963 | 0.8729 | 18 |
| GK_RS1_3 | RF | Elite | 0.1667 | 0.1429 | 0.1538 | 0.6286 | 0.3875 | 7 |
| GK_RS1_3 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.9600 | 0.5833 | 2 |
| GK_RS1_3 | XGB | Regular | 0.8750 | 0.7778 | 0.8235 | 0.7901 | 0.8599 | 18 |
| GK_RS1_3 | XGB | Elite | 0.3750 | 0.4286 | 0.4000 | 0.6429 | 0.4583 | 7 |
| GK_RS1_3 | XGB | Superstar | 0.3333 | 0.5000 | 0.4000 | 0.9400 | 0.5000 | 2 |
| GK_RS1_3 | MLP | Regular | 0.8333 | 0.8333 | 0.8333 | 0.7840 | 0.8344 | 18 |
| GK_RS1_3 | MLP | Elite | 0.5000 | 0.4286 | 0.4615 | 0.6000 | 0.3688 | 7 |
| GK_RS1_3 | MLP | Superstar | 0.3333 | 0.5000 | 0.4000 | 0.8200 | 0.3500 | 2 |
| GK_RS1_5 | LOGREG | Regular | 0.9375 | 0.8333 | 0.8824 | 0.9630 | 0.9796 | 18 |
| GK_RS1_5 | LOGREG | Elite | 0.5000 | 0.5714 | 0.5333 | 0.6857 | 0.4761 | 7 |
| GK_RS1_5 | LOGREG | Superstar | 0.3333 | 0.5000 | 0.4000 | 0.8000 | 0.2667 | 2 |
| GK_RS1_5 | RF | Regular | 1.0000 | 0.9444 | 0.9714 | 0.9815 | 0.9921 | 18 |
| GK_RS1_5 | RF | Elite | 0.8333 | 0.7143 | 0.7692 | 0.8357 | 0.6949 | 7 |
| GK_RS1_5 | RF | Superstar | 0.5000 | 1.0000 | 0.6667 | 0.9600 | 0.5833 | 2 |
| GK_RS1_5 | XGB | Regular | 0.9412 | 0.8889 | 0.9143 | 0.9506 | 0.9803 | 18 |
| GK_RS1_5 | XGB | Elite | 0.4286 | 0.4286 | 0.4286 | 0.8071 | 0.6302 | 7 |
| GK_RS1_5 | XGB | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.8400 | 0.2667 | 2 |
| GK_RS1_5 | MLP | Regular | 1.0000 | 0.7222 | 0.8387 | 0.9444 | 0.9754 | 18 |
| GK_RS1_5 | MLP | Elite | 0.4444 | 0.5714 | 0.5000 | 0.7071 | 0.4753 | 7 |
| GK_RS1_5 | MLP | Superstar | 0.2000 | 0.5000 | 0.2857 | 0.7000 | 0.1769 | 2 |
| DEF_RS1 | LOGREG | Regular | 0.9192 | 0.6894 | 0.7879 | 0.7738 | 0.9403 | 132 |
| DEF_RS1 | LOGREG | Elite | 0.2162 | 0.3478 | 0.2667 | 0.6465 | 0.2649 | 23 |
| DEF_RS1 | LOGREG | Superstar | 0.0833 | 0.4000 | 0.1379 | 0.8503 | 0.1245 | 5 |
| DEF_RS1 | RF | Regular | 0.8626 | 0.8561 | 0.8593 | 0.7573 | 0.9359 | 132 |
| DEF_RS1 | RF | Elite | 0.2414 | 0.3043 | 0.2692 | 0.6845 | 0.2292 | 23 |
| DEF_RS1 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.8206 | 0.1254 | 5 |
| DEF_RS1 | XGB | Regular | 0.8788 | 0.8788 | 0.8788 | 0.7814 | 0.9423 | 132 |
| DEF_RS1 | XGB | Elite | 0.2500 | 0.2174 | 0.2326 | 0.7417 | 0.2886 | 23 |
| DEF_RS1 | XGB | Superstar | 0.1250 | 0.2000 | 0.1538 | 0.7484 | 0.1023 | 5 |
| DEF_RS1 | MLP | Regular | 0.8712 | 0.8712 | 0.8712 | 0.7089 | 0.8994 | 132 |
| DEF_RS1 | MLP | Elite | 0.4118 | 0.3043 | 0.3500 | 0.7085 | 0.3045 | 23 |
| DEF_RS1 | MLP | Superstar | 0.0909 | 0.2000 | 0.1250 | 0.8323 | 0.1269 | 5 |
| DEF_RS1_2 | LOGREG | Regular | 0.9091 | 0.6667 | 0.7692 | 0.7567 | 0.9374 | 135 |
| DEF_RS1_2 | LOGREG | Elite | 0.1818 | 0.3478 | 0.2388 | 0.6350 | 0.2903 | 23 |
| DEF_RS1_2 | LOGREG | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.6804 | 0.0454 | 4 |
| DEF_RS1_2 | RF | Regular | 0.8983 | 0.7852 | 0.8379 | 0.7443 | 0.9276 | 135 |
| DEF_RS1_2 | RF | Elite | 0.2558 | 0.4783 | 0.3333 | 0.6841 | 0.2519 | 23 |
| DEF_RS1_2 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.7927 | 0.0740 | 4 |
| DEF_RS1_2 | XGB | Regular | 0.8671 | 0.9185 | 0.8921 | 0.6719 | 0.8863 | 135 |
| DEF_RS1_2 | XGB | Elite | 0.2500 | 0.1739 | 0.2051 | 0.6037 | 0.2397 | 23 |
| DEF_RS1_2 | XGB | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.8339 | 0.0887 | 4 |
| DEF_RS1_2 | MLP | Regular | 0.9070 | 0.8667 | 0.8864 | 0.7668 | 0.9369 | 135 |
| DEF_RS1_2 | MLP | Elite | 0.3600 | 0.3913 | 0.3750 | 0.7476 | 0.4005 | 23 |
| DEF_RS1_2 | MLP | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.6851 | 0.0477 | 4 |
| DEF_RS1_3 | LOGREG | Regular | 0.9245 | 0.7206 | 0.8099 | 0.7812 | 0.9502 | 136 |
| DEF_RS1_3 | LOGREG | Elite | 0.2647 | 0.4286 | 0.3273 | 0.6864 | 0.2958 | 21 |
| DEF_RS1_3 | LOGREG | Superstar | 0.1429 | 0.7500 | 0.2400 | 0.8838 | 0.1486 | 4 |
| DEF_RS1_3 | RF | Regular | 0.8921 | 0.9118 | 0.9018 | 0.8000 | 0.9531 | 136 |
| DEF_RS1_3 | RF | Elite | 0.2727 | 0.2857 | 0.2791 | 0.7609 | 0.3605 | 21 |
| DEF_RS1_3 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.9045 | 0.1694 | 4 |
| DEF_RS1_3 | XGB | Regular | 0.8929 | 0.9191 | 0.9058 | 0.7803 | 0.9410 | 136 |
| DEF_RS1_3 | XGB | Elite | 0.2778 | 0.2381 | 0.2564 | 0.7180 | 0.2958 | 21 |
| DEF_RS1_3 | XGB | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.9092 | 0.1652 | 4 |
| DEF_RS1_3 | MLP | Regular | 0.8955 | 0.8824 | 0.8889 | 0.7915 | 0.9473 | 136 |
| DEF_RS1_3 | MLP | Elite | 0.3684 | 0.3333 | 0.3500 | 0.7374 | 0.3421 | 21 |
| DEF_RS1_3 | MLP | Superstar | 0.1250 | 0.2500 | 0.1667 | 0.9188 | 0.2504 | 4 |
| DEF_RS1_5 | LOGREG | Regular | 0.9364 | 0.7464 | 0.8306 | 0.8246 | 0.9570 | 138 |
| DEF_RS1_5 | LOGREG | Elite | 0.1842 | 0.3333 | 0.2373 | 0.6636 | 0.2057 | 21 |
| DEF_RS1_5 | LOGREG | Superstar | 0.1333 | 0.5000 | 0.2105 | 0.9308 | 0.1953 | 4 |
| DEF_RS1_5 | RF | Regular | 0.9167 | 0.9565 | 0.9362 | 0.8232 | 0.9509 | 138 |
| DEF_RS1_5 | RF | Elite | 0.5263 | 0.4762 | 0.5000 | 0.7824 | 0.3605 | 21 |
| DEF_RS1_5 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.9670 | 0.3254 | 4 |
| DEF_RS1_5 | XGB | Regular | 0.9149 | 0.9348 | 0.9247 | 0.8191 | 0.9478 | 138 |
| DEF_RS1_5 | XGB | Elite | 0.3684 | 0.3333 | 0.3500 | 0.7639 | 0.3652 | 21 |
| DEF_RS1_5 | XGB | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.9403 | 0.2158 | 4 |
| DEF_RS1_5 | MLP | Regular | 0.9098 | 0.8768 | 0.8930 | 0.7983 | 0.9551 | 138 |
| DEF_RS1_5 | MLP | Elite | 0.2381 | 0.2381 | 0.2381 | 0.7257 | 0.2386 | 21 |
| DEF_RS1_5 | MLP | Superstar | 0.1111 | 0.2500 | 0.1538 | 0.9025 | 0.1493 | 4 |
| MID_RS1 | LOGREG | Regular | 0.9186 | 0.7315 | 0.8144 | 0.7728 | 0.9168 | 108 |
| MID_RS1 | LOGREG | Elite | 0.2609 | 0.2609 | 0.2609 | 0.5548 | 0.2066 | 23 |
| MID_RS1 | LOGREG | Superstar | 0.0370 | 0.2000 | 0.0625 | 0.7267 | 0.0787 | 5 |
| MID_RS1 | RF | Regular | 0.7934 | 0.8889 | 0.8384 | 0.7126 | 0.9116 | 108 |
| MID_RS1 | RF | Elite | 0.1333 | 0.0870 | 0.1053 | 0.6518 | 0.2384 | 23 |
| MID_RS1 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.6672 | 0.0690 | 5 |
| MID_RS1 | XGB | Regular | 0.8151 | 0.8981 | 0.8546 | 0.6892 | 0.8893 | 108 |
| MID_RS1 | XGB | Elite | 0.2308 | 0.1304 | 0.1667 | 0.6287 | 0.2774 | 23 |
| MID_RS1 | XGB | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.7634 | 0.1224 | 5 |
| MID_RS1 | MLP | Regular | 0.8482 | 0.8796 | 0.8636 | 0.7507 | 0.9204 | 108 |
| MID_RS1 | MLP | Elite | 0.3333 | 0.3043 | 0.3182 | 0.6610 | 0.3001 | 23 |
| MID_RS1 | MLP | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.7511 | 0.0997 | 5 |
| MID_RS1_2 | LOGREG | Regular | 0.8706 | 0.7255 | 0.7914 | 0.7863 | 0.9240 | 102 |
| MID_RS1_2 | LOGREG | Elite | 0.1786 | 0.2000 | 0.1887 | 0.5880 | 0.2430 | 25 |
| MID_RS1_2 | LOGREG | Superstar | 0.1579 | 0.6000 | 0.2500 | 0.8551 | 0.1868 | 5 |
| MID_RS1_2 | RF | Regular | 0.8605 | 0.7255 | 0.7872 | 0.7680 | 0.9218 | 102 |
| MID_RS1_2 | RF | Elite | 0.2258 | 0.2800 | 0.2500 | 0.6206 | 0.2516 | 25 |
| MID_RS1_2 | RF | Superstar | 0.1333 | 0.4000 | 0.2000 | 0.8126 | 0.3284 | 5 |
| MID_RS1_2 | XGB | Regular | 0.8468 | 0.9216 | 0.8826 | 0.7879 | 0.9243 | 102 |
| MID_RS1_2 | XGB | Elite | 0.4706 | 0.3200 | 0.3810 | 0.7350 | 0.4171 | 25 |
| MID_RS1_2 | XGB | Superstar | 0.2500 | 0.2000 | 0.2222 | 0.8803 | 0.3458 | 5 |
| MID_RS1_2 | MLP | Regular | 0.8214 | 0.9020 | 0.8598 | 0.7346 | 0.8980 | 102 |
| MID_RS1_2 | MLP | Elite | 0.3333 | 0.2000 | 0.2500 | 0.6677 | 0.3610 | 25 |
| MID_RS1_2 | MLP | Superstar | 0.2000 | 0.2000 | 0.2000 | 0.8835 | 0.1992 | 5 |
| MID_RS1_3 | LOGREG | Regular | 0.9103 | 0.7172 | 0.8023 | 0.8162 | 0.9341 | 99 |
| MID_RS1_3 | LOGREG | Elite | 0.4828 | 0.5185 | 0.5000 | 0.7184 | 0.4270 | 27 |
| MID_RS1_3 | LOGREG | Superstar | 0.0435 | 0.2500 | 0.0741 | 0.7679 | 0.1375 | 4 |
| MID_RS1_3 | RF | Regular | 0.8165 | 0.8990 | 0.8558 | 0.8019 | 0.9161 | 99 |
| MID_RS1_3 | RF | Elite | 0.3810 | 0.2963 | 0.3333 | 0.7246 | 0.3326 | 27 |
| MID_RS1_3 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.7937 | 0.0971 | 4 |
| MID_RS1_3 | XGB | Regular | 0.8700 | 0.8788 | 0.8744 | 0.7846 | 0.9028 | 99 |
| MID_RS1_3 | XGB | Elite | 0.4643 | 0.4815 | 0.4727 | 0.7314 | 0.4006 | 27 |
| MID_RS1_3 | XGB | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.9048 | 0.1630 | 4 |
| MID_RS1_3 | MLP | Regular | 0.8532 | 0.9394 | 0.8942 | 0.8289 | 0.9345 | 99 |
| MID_RS1_3 | MLP | Elite | 0.5000 | 0.2963 | 0.3721 | 0.7598 | 0.4585 | 27 |
| MID_RS1_3 | MLP | Superstar | 0.2000 | 0.2500 | 0.2222 | 0.8710 | 0.2303 | 4 |
| MID_RS1_5 | LOGREG | Regular | 0.9540 | 0.8384 | 0.8925 | 0.9208 | 0.9746 | 99 |
| MID_RS1_5 | LOGREG | Elite | 0.6071 | 0.6296 | 0.6182 | 0.8216 | 0.5888 | 27 |
| MID_RS1_5 | LOGREG | Superstar | 0.2000 | 0.7500 | 0.3158 | 0.9167 | 0.1889 | 4 |
| MID_RS1_5 | RF | Regular | 0.9082 | 0.8990 | 0.9036 | 0.9176 | 0.9716 | 99 |
| MID_RS1_5 | RF | Elite | 0.5625 | 0.6667 | 0.6102 | 0.8813 | 0.6612 | 27 |
| MID_RS1_5 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.9048 | 0.1674 | 4 |
| MID_RS1_5 | XGB | Regular | 0.9029 | 0.9394 | 0.9208 | 0.9006 | 0.9538 | 99 |
| MID_RS1_5 | XGB | Elite | 0.6538 | 0.6296 | 0.6415 | 0.8655 | 0.6076 | 27 |
| MID_RS1_5 | XGB | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.8790 | 0.1641 | 4 |
| MID_RS1_5 | MLP | Regular | 0.8800 | 0.8889 | 0.8844 | 0.8654 | 0.9425 | 99 |
| MID_RS1_5 | MLP | Elite | 0.5455 | 0.4444 | 0.4898 | 0.8385 | 0.4956 | 27 |
| MID_RS1_5 | MLP | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.7996 | 0.0857 | 4 |
| FWD_RS1 | LOGREG | Regular | 0.8387 | 0.7027 | 0.7647 | 0.7573 | 0.9054 | 74 |
| FWD_RS1 | LOGREG | Elite | 0.3043 | 0.3333 | 0.3182 | 0.6500 | 0.3852 | 21 |
| FWD_RS1 | LOGREG | Superstar | 0.2308 | 1.0000 | 0.3750 | 0.9719 | 0.5917 | 3 |
| FWD_RS1 | RF | Regular | 0.8375 | 0.9054 | 0.8701 | 0.6864 | 0.8482 | 74 |
| FWD_RS1 | RF | Elite | 0.5000 | 0.3333 | 0.4000 | 0.5652 | 0.3026 | 21 |
| FWD_RS1 | RF | Superstar | 0.5000 | 0.6667 | 0.5714 | 0.9754 | 0.5139 | 3 |
| FWD_RS1 | XGB | Regular | 0.8421 | 0.8649 | 0.8533 | 0.6847 | 0.8480 | 74 |
| FWD_RS1 | XGB | Elite | 0.4118 | 0.3333 | 0.3684 | 0.5634 | 0.3096 | 21 |
| FWD_RS1 | XGB | Superstar | 0.4000 | 0.6667 | 0.5000 | 0.9509 | 0.3076 | 3 |
| FWD_RS1 | MLP | Regular | 0.8077 | 0.8514 | 0.8289 | 0.6813 | 0.8787 | 74 |
| FWD_RS1 | MLP | Elite | 0.3571 | 0.2381 | 0.2857 | 0.6141 | 0.2982 | 21 |
| FWD_RS1 | MLP | Superstar | 0.3333 | 0.6667 | 0.4444 | 0.9649 | 0.5667 | 3 |
| FWD_RS1_2 | LOGREG | Regular | 0.8788 | 0.7532 | 0.8112 | 0.7945 | 0.9111 | 77 |
| FWD_RS1_2 | LOGREG | Elite | 0.3600 | 0.4737 | 0.4091 | 0.6472 | 0.4578 | 19 |
| FWD_RS1_2 | LOGREG | Superstar | 0.3333 | 0.7500 | 0.4615 | 0.8411 | 0.4581 | 4 |
| FWD_RS1_2 | RF | Regular | 0.8590 | 0.8701 | 0.8645 | 0.7916 | 0.9221 | 77 |
| FWD_RS1_2 | RF | Elite | 0.3810 | 0.4211 | 0.4000 | 0.7011 | 0.3661 | 19 |
| FWD_RS1_2 | RF | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.9036 | 0.3866 | 4 |
| FWD_RS1_2 | XGB | Regular | 0.8806 | 0.7662 | 0.8194 | 0.7804 | 0.9120 | 77 |
| FWD_RS1_2 | XGB | Elite | 0.3333 | 0.5263 | 0.4082 | 0.6725 | 0.3736 | 19 |
| FWD_RS1_2 | XGB | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.7786 | 0.2285 | 4 |
| FWD_RS1_2 | MLP | Regular | 0.8310 | 0.7662 | 0.7973 | 0.7188 | 0.8889 | 77 |
| FWD_RS1_2 | MLP | Elite | 0.2609 | 0.3158 | 0.2857 | 0.6400 | 0.3152 | 19 |
| FWD_RS1_2 | MLP | Superstar | 0.1667 | 0.2500 | 0.2000 | 0.8594 | 0.1711 | 4 |
| FWD_RS1_3 | LOGREG | Regular | 0.8701 | 0.8481 | 0.8590 | 0.8576 | 0.9517 | 79 |
| FWD_RS1_3 | LOGREG | Elite | 0.3529 | 0.3158 | 0.3333 | 0.6704 | 0.4497 | 19 |
| FWD_RS1_3 | LOGREG | Superstar | 0.4444 | 0.8000 | 0.5714 | 0.9000 | 0.5556 | 5 |
| FWD_RS1_3 | RF | Regular | 0.8795 | 0.9241 | 0.9012 | 0.8645 | 0.9462 | 79 |
| FWD_RS1_3 | RF | Elite | 0.5000 | 0.4211 | 0.4571 | 0.7769 | 0.4338 | 19 |
| FWD_RS1_3 | RF | Superstar | 0.7500 | 0.6000 | 0.6667 | 0.9469 | 0.5037 | 5 |
| FWD_RS1_3 | XGB | Regular | 0.8750 | 0.8861 | 0.8805 | 0.8333 | 0.9440 | 79 |
| FWD_RS1_3 | XGB | Elite | 0.4737 | 0.4737 | 0.4737 | 0.7776 | 0.4359 | 19 |
| FWD_RS1_3 | XGB | Superstar | 0.7500 | 0.6000 | 0.6667 | 0.9245 | 0.5864 | 5 |
| FWD_RS1_3 | MLP | Regular | 0.8875 | 0.8987 | 0.8931 | 0.8434 | 0.9438 | 79 |
| FWD_RS1_3 | MLP | Elite | 0.4091 | 0.4737 | 0.4390 | 0.7425 | 0.4133 | 19 |
| FWD_RS1_3 | MLP | Superstar | 0.0000 | 0.0000 | 0.0000 | 0.7939 | 0.1320 | 5 |
| FWD_RS1_5 | LOGREG | Regular | 0.8873 | 0.8182 | 0.8514 | 0.8295 | 0.9440 | 77 |
| FWD_RS1_5 | LOGREG | Elite | 0.4545 | 0.5263 | 0.4878 | 0.7381 | 0.3874 | 19 |
| FWD_RS1_5 | LOGREG | Superstar | 0.5000 | 0.8000 | 0.6154 | 0.8542 | 0.3823 | 5 |
| FWD_RS1_5 | RF | Regular | 0.9437 | 0.8701 | 0.9054 | 0.8945 | 0.9608 | 77 |
| FWD_RS1_5 | RF | Elite | 0.5833 | 0.7368 | 0.6512 | 0.8498 | 0.6247 | 19 |
| FWD_RS1_5 | RF | Superstar | 0.6667 | 0.8000 | 0.7273 | 0.9771 | 0.8625 | 5 |
| FWD_RS1_5 | XGB | Regular | 0.8919 | 0.8571 | 0.8742 | 0.8782 | 0.9588 | 77 |
| FWD_RS1_5 | XGB | Elite | 0.4348 | 0.5263 | 0.4762 | 0.8286 | 0.6267 | 19 |
| FWD_RS1_5 | XGB | Superstar | 0.7500 | 0.6000 | 0.6667 | 0.9958 | 0.9267 | 5 |
| FWD_RS1_5 | MLP | Regular | 0.8514 | 0.8182 | 0.8344 | 0.8052 | 0.9248 | 77 |
| FWD_RS1_5 | MLP | Elite | 0.3636 | 0.4211 | 0.3902 | 0.7452 | 0.3383 | 19 |
| FWD_RS1_5 | MLP | Superstar | 0.8000 | 0.8000 | 0.8000 | 0.9042 | 0.5646 | 5 |

*Source: `e18_freeze/results/tables/TABLE_D_test_performance.csv` (256 rows = 64 cells x {Regular, Elite, Superstar, macro}).*

## A.5 Complete H1 horizon contrasts — overall and all 32 per-position series

Route 13.2.2 / 13.2.3 at overall level, route 13.1 per position. Three contrasts per series.

### A.5.1 Overall (position-stratified)

| Metric | Algo | Δ RS1→RS1_2 | Δ RS1→RS1_3 | Δ RS1→RS1_5 | positive of 3 |
|---|---|---:|---:|---:|---:|
| Macro ROC AUC | LOGREG | -0.0071 | +0.0522 | +0.1033 | 2 |
| Macro ROC AUC | RF | +0.0297 | +0.0951 | +0.1659 | 3 |
| Macro ROC AUC | XGB | +0.0199 | +0.0876 | +0.1454 | 3 |
| Macro ROC AUC | MLP | +0.0086 | +0.0722 | +0.0851 | 3 |
| Macro AP | LOGREG | +0.0198 | +0.0717 | +0.0811 | 3 |
| Macro AP | RF | +0.0259 | +0.0693 | +0.2038 | 3 |
| Macro AP | XGB | +0.0391 | +0.0962 | +0.1910 | 3 |
| Macro AP | MLP | -0.0028 | +0.0476 | +0.0607 | 2 |

### A.5.2 Per position (route 13.1) — all 32 series

| Position | Metric | Algo | Δ RS1→RS1_2 | Δ RS1→RS1_3 | Δ RS1→RS1_5 | positive of 3 |
|---|---|---|---:|---:|---:|---:|
| GK | Macro ROC AUC | LOGREG | +0.0692 | +0.1235 | +0.2871 | 3 |
| GK | Macro ROC AUC | RF | -0.0120 | +0.0512 | +0.1820 | 2 |
| GK | Macro ROC AUC | XGB | +0.0163 | +0.0782 | +0.1532 | 3 |
| GK | Macro ROC AUC | MLP | -0.0574 | +0.0577 | +0.1069 | 2 |
| GK | Macro AP | LOGREG | +0.0334 | +0.0648 | +0.1633 | 3 |
| GK | Macro AP | RF | -0.0457 | +0.0202 | +0.1624 | 2 |
| GK | Macro AP | XGB | +0.0339 | +0.1051 | +0.1247 | 3 |
| GK | Macro AP | MLP | -0.0299 | +0.0639 | +0.0887 | 2 |
| DEF | Macro ROC AUC | LOGREG | -0.0662 | +0.0269 | +0.0495 | 2 |
| DEF | Macro ROC AUC | RF | -0.0138 | +0.0676 | +0.1033 | 2 |
| DEF | Macro ROC AUC | XGB | -0.0540 | +0.0454 | +0.0840 | 2 |
| DEF | Macro ROC AUC | MLP | -0.0167 | +0.0660 | +0.0589 | 2 |
| DEF | Macro AP | LOGREG | -0.0188 | +0.0216 | +0.0094 | 2 |
| DEF | Macro AP | RF | -0.0123 | +0.0642 | +0.1155 | 2 |
| DEF | Macro AP | XGB | -0.0396 | +0.0229 | +0.0652 | 2 |
| DEF | Macro AP | MLP | +0.0181 | +0.0697 | +0.0040 | 3 |
| MID | Macro ROC AUC | LOGREG | +0.0584 | +0.0827 | +0.2016 | 3 |
| MID | Macro ROC AUC | RF | +0.0565 | +0.0962 | +0.2240 | 3 |
| MID | Macro ROC AUC | XGB | +0.1073 | +0.1132 | +0.1880 | 3 |
| MID | Macro ROC AUC | MLP | +0.0410 | +0.0990 | +0.1136 | 3 |
| MID | Macro AP | LOGREG | +0.0506 | +0.0988 | +0.1834 | 3 |
| MID | Macro AP | RF | +0.0943 | +0.0423 | +0.1938 | 3 |
| MID | Macro AP | XGB | +0.1327 | +0.0591 | +0.1455 | 3 |
| MID | Macro AP | MLP | +0.0460 | +0.1010 | +0.0679 | 3 |
| FWD | Macro ROC AUC | LOGREG | -0.0321 | +0.0163 | +0.0142 | 2 |
| FWD | Macro ROC AUC | RF | +0.0564 | +0.1204 | +0.1648 | 3 |
| FWD | Macro ROC AUC | XGB | +0.0109 | +0.1121 | +0.1679 | 3 |
| FWD | Macro ROC AUC | MLP | -0.0140 | +0.0398 | +0.0647 | 2 |
| FWD | Macro AP | LOGREG | -0.0184 | +0.0249 | -0.0562 | 1 |
| FWD | Macro AP | RF | +0.0034 | +0.0730 | +0.2611 | 3 |
| FWD | Macro AP | XGB | +0.0164 | +0.1671 | +0.3490 | 3 |
| FWD | Macro AP | MLP | -0.1228 | -0.0849 | +0.0281 | 1 |

**Positive contrasts out of 24 per position:** **GK 20/24**; **DEF 17/24**; **MID 24/24**; **FWD 18/24**.

### A.5.3 Overall pooled hard-label contrasts (route 13.2.1)

> **NORMALIZED identities (Appendix E.5, E13 block).** The four pooled
> contrasts map via **E13-05** (`delta_vs_RS1__pooled_accuracy`), **E13-06**
> (`…__pooled_precision`), **E13-07** (`…__pooled_recall`) and **E13-08**
> (`…__pooled_f1`), all at route 13.2.1. The horizon contrast shown in the
> column headers is carried in NORMALIZED's `horizon` column rather than in the
> metric name — see §16.3 and Appendix E.3.

| Metric | Algo | Δ RS1→RS1_2 | Δ RS1→RS1_3 | Δ RS1→RS1_5 |
|---|---|---:|---:|---:|
| Pooled macro F1 | LOGREG | +0.0099 | +0.0791 | +0.1461 |
| Pooled macro F1 | RF | -0.0427 | +0.0377 | +0.2028 |
| Pooled macro F1 | XGB | -0.0005 | +0.0793 | +0.0954 |
| Pooled macro F1 | MLP | -0.0095 | +0.0530 | +0.0802 |
| Pooled macro precision | LOGREG | -0.0002 | +0.0595 | +0.1088 |
| Pooled macro precision | RF | -0.1178 | +0.0663 | +0.1640 |
| Pooled macro precision | XGB | +0.0013 | +0.0918 | +0.1079 |
| Pooled macro precision | MLP | -0.0117 | +0.0561 | +0.0637 |
| Pooled macro recall | LOGREG | +0.0055 | +0.1153 | +0.1821 |
| Pooled macro recall | RF | -0.0053 | +0.0326 | +0.2114 |
| Pooled macro recall | XGB | -0.0089 | +0.0626 | +0.0799 |
| Pooled macro recall | MLP | -0.0117 | +0.0456 | +0.1072 |
| Pooled accuracy | LOGREG | +0.0048 | +0.0641 | +0.1140 |
| Pooled accuracy | RF | -0.0451 | +0.0356 | +0.1093 |
| Pooled accuracy | XGB | +0.0048 | +0.0404 | +0.0736 |
| Pooled accuracy | MLP | -0.0024 | +0.0499 | +0.0285 |

*Source: `e13_h1/horizon_deltas.csv` (168 rows).*

## A.6 The 16 pooled confusion matrices (route 13.2.1)

Rows = true class, columns = predicted class. Every matrix totals 421 with row sums 332 / 74 / 15.

**RS1 — LOGREG**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 234 | 61 | 37 |
| Elite | 27 | 24 | 23 |
| Superstar | 0 | 9 | 6 |

**RS1 — RF**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 291 | 40 | 1 |
| Elite | 54 | 18 | 2 |
| Superstar | 7 | 5 | 3 |

**RS1 — XGB**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 292 | 32 | 8 |
| Elite | 49 | 17 | 8 |
| Superstar | 4 | 7 | 4 |

**RS1 — MLP**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 285 | 34 | 13 |
| Elite | 48 | 20 | 6 |
| Superstar | 7 | 5 | 3 |

**RS1_2 — LOGREG**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 235 | 73 | 24 |
| Elite | 31 | 25 | 18 |
| Superstar | 0 | 9 | 6 |

**RS1_2 — RF**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 263 | 61 | 8 |
| Elite | 38 | 28 | 8 |
| Superstar | 2 | 11 | 2 |

**RS1_2 — XGB**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 287 | 40 | 5 |
| Elite | 41 | 26 | 7 |
| Superstar | 4 | 9 | 2 |

**RS1_2 — MLP**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 282 | 39 | 11 |
| Elite | 43 | 23 | 8 |
| Superstar | 5 | 8 | 2 |

**RS1_3 — LOGREG**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 251 | 49 | 32 |
| Elite | 27 | 31 | 16 |
| Superstar | 0 | 6 | 9 |

**RS1_3 — RF**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 301 | 31 | 0 |
| Elite | 49 | 23 | 2 |
| Superstar | 1 | 11 | 3 |

**RS1_3 — XGB**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 296 | 33 | 3 |
| Elite | 39 | 30 | 5 |
| Superstar | 1 | 10 | 4 |

**RS1_3 — MLP**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 299 | 25 | 8 |
| Elite | 41 | 27 | 6 |
| Superstar | 1 | 11 | 3 |

**RS1_5 — LOGREG**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 264 | 54 | 14 |
| Elite | 19 | 38 | 17 |
| Superstar | 1 | 4 | 10 |

**RS1_5 — RF**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 305 | 26 | 1 |
| Elite | 24 | 47 | 3 |
| Superstar | 1 | 8 | 6 |

**RS1_5 — XGB**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 304 | 27 | 1 |
| Elite | 30 | 37 | 7 |
| Superstar | 1 | 11 | 3 |

**RS1_5 — MLP**

| true \ pred | Regular | Elite | Superstar |
|---|---:|---:|---:|
| Regular | 285 | 39 | 8 |
| Elite | 32 | 29 | 13 |
| Superstar | 3 | 6 | 6 |

*Source: `e11_overall_horizon/overall_confusion_matrices/<HORIZON>_<ALGO>.csv`.*

## A.7 Complete statistical comparison — all 32 Friedman tests

Reproduced in full in §22.2. The ordering below is the artefact's own (metric family, then dataset order). **NORMALIZED identities: Appendix E.5, E17 block (E17-01…E17-06); the legend in §22.2 applies unchanged.**

| Metric | dataset_id | blocks | rows dropped | Friedman χ² | p raw | p Holm | sig. 0.05 | Nemenyi | computable |
|---|---|---:|---:|---:|---:|---:|:-:|:-:|:-:|
| f1 | GK_RS1 | 8 | 0 | 5.8101 | 0.12122240 | 1.00000000 | False | False | True |
| f1 | GK_RS1_2 | 8 | 0 | 1.8846 | 0.59669698 | 1.00000000 | False | False | True |
| f1 | GK_RS1_3 | 8 | 0 | 5.0921 | 0.16517566 | 1.00000000 | False | False | True |
| f1 | GK_RS1_5 | 8 | 0 | 2.1081 | 0.55027418 | 1.00000000 | False | False | True |
| f1 | DEF_RS1 | 10 | 0 | 5.2800 | 0.15240544 | 1.00000000 | False | False | True |
| f1 | DEF_RS1_2 | 10 | 0 | 4.3200 | 0.22891886 | 1.00000000 | False | False | True |
| f1 | DEF_RS1_3 | 10 | 0 | 3.7200 | 0.29332961 | 1.00000000 | False | False | True |
| f1 | DEF_RS1_5 | 10 | 0 | 0.9600 | 0.81092947 | 1.00000000 | False | False | True |
| f1 | MID_RS1 | 10 | 0 | 7.5600 | 0.05603667 | 0.78451341 | False | False | True |
| f1 | MID_RS1_2 | 10 | 0 | 2.2800 | 0.51636320 | 1.00000000 | False | False | True |
| f1 | MID_RS1_3 | 10 | 0 | 2.1122 | 0.54943951 | 1.00000000 | False | False | True |
| f1 | MID_RS1_5 | 10 | 0 | 1.5600 | 0.66849317 | 1.00000000 | False | False | True |
| f1 | FWD_RS1 | 10 | 0 | 8.4000 | 0.03842932 | 0.61486910 | False | False | True |
| f1 | FWD_RS1_2 | 10 | 0 | 8.1600 | 0.04281817 | 0.64227259 | False | False | True |
| f1 | FWD_RS1_3 | 10 | 0 | 1.0102 | 0.79878289 | 1.00000000 | False | False | True |
| f1 | FWD_RS1_5 | 10 | 0 | 4.9200 | 0.17774974 | 1.00000000 | False | False | True |
| roc_auc | GK_RS1 | 8 | 0 | 5.5063 | 0.13826056 | 1.00000000 | False | False | True |
| roc_auc | GK_RS1_2 | 8 | 0 | 1.5000 | 0.68227033 | 1.00000000 | False | False | True |
| roc_auc | GK_RS1_3 | 8 | 0 | 4.1392 | 0.24681590 | 1.00000000 | False | False | True |
| roc_auc | GK_RS1_5 | 8 | 0 | 0.4500 | 0.92973057 | 1.00000000 | False | False | True |
| roc_auc | DEF_RS1 | 10 | 0 | 0.3600 | 0.94837576 | 1.00000000 | False | False | True |
| roc_auc | DEF_RS1_2 | 10 | 0 | 3.0000 | 0.39162518 | 1.00000000 | False | False | True |
| roc_auc | DEF_RS1_3 | 10 | 0 | 7.3200 | 0.06236834 | 0.81078842 | False | False | True |
| roc_auc | DEF_RS1_5 | 10 | 0 | 5.4000 | 0.14474358 | 1.00000000 | False | False | True |
| roc_auc | MID_RS1 | 10 | 0 | 5.8800 | 0.11759670 | 1.00000000 | False | False | True |
| roc_auc | MID_RS1_2 | 10 | 0 | 5.2800 | 0.15240544 | 1.00000000 | False | False | True |
| roc_auc | MID_RS1_3 | 10 | 0 | 12.3600 | 0.00624640 | 0.09369601 | False | False | True |
| roc_auc | MID_RS1_5 | 10 | 0 | 8.8800 | 0.03092964 | 0.43301495 | False | False | True |
| roc_auc | FWD_RS1 | 10 | 0 | 3.2400 | 0.35608121 | 1.00000000 | False | False | True |
| roc_auc | FWD_RS1_2 | 10 | 0 | 1.8000 | 0.61493494 | 1.00000000 | False | False | True |
| roc_auc | FWD_RS1_3 | 10 | 0 | 17.1600 | 0.00065516 | 0.01048256 | True | True | True |
| roc_auc | FWD_RS1_5 | 10 | 0 | 3.3600 | 0.33937869 | 1.00000000 | False | False | True |

*Source: `e18_freeze/results/tables/TABLE_I_statistical_comparison.csv` (32 rows). **0 rows dropped; all 32 computable; 1 significant after Holm.** The Nemenyi matrix for the one significant test is in §22.3.*

## A.8 Complete misclassification rate table — 192 rows

Shape A = true Superstar predicted Regular; B = true Regular predicted Superstar; C = true Superstar predicted not Superstar. **C overlaps A by construction and the counts must not be summed** (§21.1). Percentages use the realized test size of that dataset.

| dataset_id | Algo | Shape | cases | n_test | % of test |
|---|---|:-:|---:|---:|---:|
| GK_RS1 | LOGREG | A | 0 | 27 | 0.00 |
| GK_RS1 | LOGREG | B | 0 | 27 | 0.00 |
| GK_RS1 | LOGREG | C | 2 | 27 | 7.41 |
| GK_RS1 | RF | A | 1 | 27 | 3.70 |
| GK_RS1 | RF | B | 0 | 27 | 0.00 |
| GK_RS1 | RF | C | 1 | 27 | 3.70 |
| GK_RS1 | XGB | A | 0 | 27 | 0.00 |
| GK_RS1 | XGB | B | 0 | 27 | 0.00 |
| GK_RS1 | XGB | C | 1 | 27 | 3.70 |
| GK_RS1 | MLP | A | 2 | 27 | 7.41 |
| GK_RS1 | MLP | B | 0 | 27 | 0.00 |
| GK_RS1 | MLP | C | 2 | 27 | 7.41 |
| GK_RS1_2 | LOGREG | A | 0 | 27 | 0.00 |
| GK_RS1_2 | LOGREG | B | 0 | 27 | 0.00 |
| GK_RS1_2 | LOGREG | C | 2 | 27 | 7.41 |
| GK_RS1_2 | RF | A | 1 | 27 | 3.70 |
| GK_RS1_2 | RF | B | 0 | 27 | 0.00 |
| GK_RS1_2 | RF | C | 2 | 27 | 7.41 |
| GK_RS1_2 | XGB | A | 0 | 27 | 0.00 |
| GK_RS1_2 | XGB | B | 1 | 27 | 3.70 |
| GK_RS1_2 | XGB | C | 1 | 27 | 3.70 |
| GK_RS1_2 | MLP | A | 1 | 27 | 3.70 |
| GK_RS1_2 | MLP | B | 1 | 27 | 3.70 |
| GK_RS1_2 | MLP | C | 2 | 27 | 7.41 |
| GK_RS1_3 | LOGREG | A | 0 | 27 | 0.00 |
| GK_RS1_3 | LOGREG | B | 0 | 27 | 0.00 |
| GK_RS1_3 | LOGREG | C | 1 | 27 | 3.70 |
| GK_RS1_3 | RF | A | 0 | 27 | 0.00 |
| GK_RS1_3 | RF | B | 0 | 27 | 0.00 |
| GK_RS1_3 | RF | C | 2 | 27 | 7.41 |
| GK_RS1_3 | XGB | A | 0 | 27 | 0.00 |
| GK_RS1_3 | XGB | B | 0 | 27 | 0.00 |
| GK_RS1_3 | XGB | C | 1 | 27 | 3.70 |
| GK_RS1_3 | MLP | A | 0 | 27 | 0.00 |
| GK_RS1_3 | MLP | B | 1 | 27 | 3.70 |
| GK_RS1_3 | MLP | C | 1 | 27 | 3.70 |
| GK_RS1_5 | LOGREG | A | 0 | 27 | 0.00 |
| GK_RS1_5 | LOGREG | B | 0 | 27 | 0.00 |
| GK_RS1_5 | LOGREG | C | 1 | 27 | 3.70 |
| GK_RS1_5 | RF | A | 0 | 27 | 0.00 |
| GK_RS1_5 | RF | B | 0 | 27 | 0.00 |
| GK_RS1_5 | RF | C | 0 | 27 | 0.00 |
| GK_RS1_5 | XGB | A | 0 | 27 | 0.00 |
| GK_RS1_5 | XGB | B | 0 | 27 | 0.00 |
| GK_RS1_5 | XGB | C | 2 | 27 | 7.41 |
| GK_RS1_5 | MLP | A | 0 | 27 | 0.00 |
| GK_RS1_5 | MLP | B | 1 | 27 | 3.70 |
| GK_RS1_5 | MLP | C | 1 | 27 | 3.70 |
| DEF_RS1 | LOGREG | A | 0 | 160 | 0.00 |
| DEF_RS1 | LOGREG | B | 15 | 160 | 9.38 |
| DEF_RS1 | LOGREG | C | 3 | 160 | 1.88 |
| DEF_RS1 | RF | A | 2 | 160 | 1.25 |
| DEF_RS1 | RF | B | 0 | 160 | 0.00 |
| DEF_RS1 | RF | C | 5 | 160 | 3.12 |
| DEF_RS1 | XGB | A | 1 | 160 | 0.62 |
| DEF_RS1 | XGB | B | 4 | 160 | 2.50 |
| DEF_RS1 | XGB | C | 4 | 160 | 2.50 |
| DEF_RS1 | MLP | A | 3 | 160 | 1.88 |
| DEF_RS1 | MLP | B | 8 | 160 | 5.00 |
| DEF_RS1 | MLP | C | 4 | 160 | 2.50 |
| DEF_RS1_2 | LOGREG | A | 0 | 162 | 0.00 |
| DEF_RS1_2 | LOGREG | B | 13 | 162 | 8.02 |
| DEF_RS1_2 | LOGREG | C | 4 | 162 | 2.47 |
| DEF_RS1_2 | RF | A | 0 | 162 | 0.00 |
| DEF_RS1_2 | RF | B | 1 | 162 | 0.62 |
| DEF_RS1_2 | RF | C | 4 | 162 | 2.47 |
| DEF_RS1_2 | XGB | A | 1 | 162 | 0.62 |
| DEF_RS1_2 | XGB | B | 2 | 162 | 1.23 |
| DEF_RS1_2 | XGB | C | 4 | 162 | 2.47 |
| DEF_RS1_2 | MLP | A | 2 | 162 | 1.23 |
| DEF_RS1_2 | MLP | B | 4 | 162 | 2.47 |
| DEF_RS1_2 | MLP | C | 4 | 162 | 2.47 |
| DEF_RS1_3 | LOGREG | A | 0 | 161 | 0.00 |
| DEF_RS1_3 | LOGREG | B | 14 | 161 | 8.70 |
| DEF_RS1_3 | LOGREG | C | 1 | 161 | 0.62 |
| DEF_RS1_3 | RF | A | 0 | 161 | 0.00 |
| DEF_RS1_3 | RF | B | 0 | 161 | 0.00 |
| DEF_RS1_3 | RF | C | 4 | 161 | 2.48 |
| DEF_RS1_3 | XGB | A | 0 | 161 | 0.00 |
| DEF_RS1_3 | XGB | B | 2 | 161 | 1.24 |
| DEF_RS1_3 | XGB | C | 4 | 161 | 2.48 |
| DEF_RS1_3 | MLP | A | 1 | 161 | 0.62 |
| DEF_RS1_3 | MLP | B | 6 | 161 | 3.73 |
| DEF_RS1_3 | MLP | C | 3 | 161 | 1.86 |
| DEF_RS1_5 | LOGREG | A | 0 | 163 | 0.00 |
| DEF_RS1_5 | LOGREG | B | 6 | 163 | 3.68 |
| DEF_RS1_5 | LOGREG | C | 2 | 163 | 1.23 |
| DEF_RS1_5 | RF | A | 1 | 163 | 0.61 |
| DEF_RS1_5 | RF | B | 0 | 163 | 0.00 |
| DEF_RS1_5 | RF | C | 4 | 163 | 2.45 |
| DEF_RS1_5 | XGB | A | 0 | 163 | 0.00 |
| DEF_RS1_5 | XGB | B | 1 | 163 | 0.61 |
| DEF_RS1_5 | XGB | C | 4 | 163 | 2.45 |
| DEF_RS1_5 | MLP | A | 1 | 163 | 0.61 |
| DEF_RS1_5 | MLP | B | 3 | 163 | 1.84 |
| DEF_RS1_5 | MLP | C | 3 | 163 | 1.84 |
| MID_RS1 | LOGREG | A | 0 | 136 | 0.00 |
| MID_RS1 | LOGREG | B | 16 | 136 | 11.76 |
| MID_RS1 | LOGREG | C | 4 | 136 | 2.94 |
| MID_RS1 | RF | A | 4 | 136 | 2.94 |
| MID_RS1 | RF | B | 0 | 136 | 0.00 |
| MID_RS1 | RF | C | 5 | 136 | 3.68 |
| MID_RS1 | XGB | A | 3 | 136 | 2.21 |
| MID_RS1 | XGB | B | 3 | 136 | 2.21 |
| MID_RS1 | XGB | C | 5 | 136 | 3.68 |
| MID_RS1 | MLP | A | 2 | 136 | 1.47 |
| MID_RS1 | MLP | B | 2 | 136 | 1.47 |
| MID_RS1 | MLP | C | 5 | 136 | 3.68 |
| MID_RS1_2 | LOGREG | A | 0 | 132 | 0.00 |
| MID_RS1_2 | LOGREG | B | 7 | 132 | 5.30 |
| MID_RS1_2 | LOGREG | C | 2 | 132 | 1.52 |
| MID_RS1_2 | RF | A | 0 | 132 | 0.00 |
| MID_RS1_2 | RF | B | 7 | 132 | 5.30 |
| MID_RS1_2 | RF | C | 3 | 132 | 2.27 |
| MID_RS1_2 | XGB | A | 2 | 132 | 1.52 |
| MID_RS1_2 | XGB | B | 1 | 132 | 0.76 |
| MID_RS1_2 | XGB | C | 4 | 132 | 3.03 |
| MID_RS1_2 | MLP | A | 1 | 132 | 0.76 |
| MID_RS1_2 | MLP | B | 3 | 132 | 2.27 |
| MID_RS1_2 | MLP | C | 4 | 132 | 3.03 |
| MID_RS1_3 | LOGREG | A | 0 | 130 | 0.00 |
| MID_RS1_3 | LOGREG | B | 16 | 130 | 12.31 |
| MID_RS1_3 | LOGREG | C | 3 | 130 | 2.31 |
| MID_RS1_3 | RF | A | 1 | 130 | 0.77 |
| MID_RS1_3 | RF | B | 0 | 130 | 0.00 |
| MID_RS1_3 | RF | C | 4 | 130 | 3.08 |
| MID_RS1_3 | XGB | A | 0 | 130 | 0.00 |
| MID_RS1_3 | XGB | B | 1 | 130 | 0.77 |
| MID_RS1_3 | XGB | C | 4 | 130 | 3.08 |
| MID_RS1_3 | MLP | A | 0 | 130 | 0.00 |
| MID_RS1_3 | MLP | B | 1 | 130 | 0.77 |
| MID_RS1_3 | MLP | C | 3 | 130 | 2.31 |
| MID_RS1_5 | LOGREG | A | 0 | 130 | 0.00 |
| MID_RS1_5 | LOGREG | B | 6 | 130 | 4.62 |
| MID_RS1_5 | LOGREG | C | 1 | 130 | 0.77 |
| MID_RS1_5 | RF | A | 0 | 130 | 0.00 |
| MID_RS1_5 | RF | B | 0 | 130 | 0.00 |
| MID_RS1_5 | RF | C | 4 | 130 | 3.08 |
| MID_RS1_5 | XGB | A | 1 | 130 | 0.77 |
| MID_RS1_5 | XGB | B | 0 | 130 | 0.00 |
| MID_RS1_5 | XGB | C | 4 | 130 | 3.08 |
| MID_RS1_5 | MLP | A | 1 | 130 | 0.77 |
| MID_RS1_5 | MLP | B | 4 | 130 | 3.08 |
| MID_RS1_5 | MLP | C | 4 | 130 | 3.08 |
| FWD_RS1 | LOGREG | A | 0 | 98 | 0.00 |
| FWD_RS1 | LOGREG | B | 6 | 98 | 6.12 |
| FWD_RS1 | LOGREG | C | 0 | 98 | 0.00 |
| FWD_RS1 | RF | A | 0 | 98 | 0.00 |
| FWD_RS1 | RF | B | 1 | 98 | 1.02 |
| FWD_RS1 | RF | C | 1 | 98 | 1.02 |
| FWD_RS1 | XGB | A | 0 | 98 | 0.00 |
| FWD_RS1 | XGB | B | 1 | 98 | 1.02 |
| FWD_RS1 | XGB | C | 1 | 98 | 1.02 |
| FWD_RS1 | MLP | A | 0 | 98 | 0.00 |
| FWD_RS1 | MLP | B | 3 | 98 | 3.06 |
| FWD_RS1 | MLP | C | 1 | 98 | 1.02 |
| FWD_RS1_2 | LOGREG | A | 0 | 100 | 0.00 |
| FWD_RS1_2 | LOGREG | B | 4 | 100 | 4.00 |
| FWD_RS1_2 | LOGREG | C | 1 | 100 | 1.00 |
| FWD_RS1_2 | RF | A | 1 | 100 | 1.00 |
| FWD_RS1_2 | RF | B | 0 | 100 | 0.00 |
| FWD_RS1_2 | RF | C | 4 | 100 | 4.00 |
| FWD_RS1_2 | XGB | A | 1 | 100 | 1.00 |
| FWD_RS1_2 | XGB | B | 1 | 100 | 1.00 |
| FWD_RS1_2 | XGB | C | 4 | 100 | 4.00 |
| FWD_RS1_2 | MLP | A | 1 | 100 | 1.00 |
| FWD_RS1_2 | MLP | B | 3 | 100 | 3.00 |
| FWD_RS1_2 | MLP | C | 3 | 100 | 3.00 |
| FWD_RS1_3 | LOGREG | A | 0 | 103 | 0.00 |
| FWD_RS1_3 | LOGREG | B | 2 | 103 | 1.94 |
| FWD_RS1_3 | LOGREG | C | 1 | 103 | 0.97 |
| FWD_RS1_3 | RF | A | 0 | 103 | 0.00 |
| FWD_RS1_3 | RF | B | 0 | 103 | 0.00 |
| FWD_RS1_3 | RF | C | 2 | 103 | 1.94 |
| FWD_RS1_3 | XGB | A | 1 | 103 | 0.97 |
| FWD_RS1_3 | XGB | B | 0 | 103 | 0.00 |
| FWD_RS1_3 | XGB | C | 2 | 103 | 1.94 |
| FWD_RS1_3 | MLP | A | 0 | 103 | 0.00 |
| FWD_RS1_3 | MLP | B | 0 | 103 | 0.00 |
| FWD_RS1_3 | MLP | C | 5 | 103 | 4.85 |
| FWD_RS1_5 | LOGREG | A | 1 | 101 | 0.99 |
| FWD_RS1_5 | LOGREG | B | 2 | 101 | 1.98 |
| FWD_RS1_5 | LOGREG | C | 1 | 101 | 0.99 |
| FWD_RS1_5 | RF | A | 0 | 101 | 0.00 |
| FWD_RS1_5 | RF | B | 1 | 101 | 0.99 |
| FWD_RS1_5 | RF | C | 1 | 101 | 0.99 |
| FWD_RS1_5 | XGB | A | 0 | 101 | 0.00 |
| FWD_RS1_5 | XGB | B | 0 | 101 | 0.00 |
| FWD_RS1_5 | XGB | C | 2 | 101 | 1.98 |
| FWD_RS1_5 | MLP | A | 1 | 101 | 0.99 |
| FWD_RS1_5 | MLP | B | 0 | 101 | 0.00 |
| FWD_RS1_5 | MLP | C | 1 | 101 | 0.99 |

*Source: `e18_freeze/results/tables/TABLE_H_misclassification.csv` (192 rows = 64 cells x 3 shapes). The 380 individual case rows, with all three probabilities, every final-set feature value and `shap_drivers`, are in the E16 case files.*


---

# Appendix B — E00–E18 provenance map

Supporting material, not article narrative. Its purpose is to let any claim in sections 1–28 be traced back to the stage that produced it.

## B.1 Stage-by-stage map

| Stage | Purpose | Inputs | Main outputs | Main scientific result | Authoritative source |
|---|---|---|---|---|---|
| **E00** | Declare the representation and record the environment before any data is read; stage the 16 RAW POOLs under neutral filenames so no later step can infer the representation from a path | the 16 built POOL datasets; the environment | `RUN_IDENTITY.json`, `environment_lock.json`, the staged POOLs | run identity and a reproducible environment fixed **before** any data was read | `report_sections/e00.md` |
| **E01** | Quality-control the 16 POOLs and record their realized descriptive state. **No feature is removed here** | the staged POOLs | POOL audit, realized descriptives | the dataset and class counts of **§3.4** | `report_sections/e01.md` |
| **E02** | Impose the canonical row order that makes every later seeded operation reproducible; separate X / y / keys so no audit column can become a feature | audited POOLs | ordered X, y and key partitions | the row-ordering rule (category **C**) that underwrites every seeded result | `report_sections/e02.md` |
| **E03** | Prove, before any random structure is generated, that both researchers hold the same population, cohorts and labels — so independently generated splits and folds are guaranteed identical | X / y / keys | invariant fingerprints, cross-check | the three `CROSS_REPRESENTATION_INVARIANTS` verified (**§4.1**) | `report_sections/e03.md` |
| **E04** | Create the single canonical held-out split, once, at player level. **From completion, TEST is sealed until E10** | fingerprinted population | `SPLIT_MANIFEST.csv` | **TRAIN 1,680 / TEST 421**, 12 strata, realized fraction 0.2004 (**§6.1**); 557 cohort changes measured | `report_sections/e04.md` |
| **E05** | Generate the complete shared random structure, persisted by `wyscout_id`, so all four algorithms and both representations are genuinely paired | split manifest | `OUTER_FOLDS.csv`, `INNER_SPLITS_CV.csv`, `INNER_SPLIT_FINAL.csv`, `cv_plan.csv`, `smote_neighborhood.csv` | **K = 8 for GK, 10 elsewhere, SUM(K) = 152** (**§10.1**); the shared blocks that make §22 a paired test | `report_sections/e05.md` |
| **E06** | Prove the eight pipelines, the weight routing and the leakage barrier behave as specified **on the installed libraries**, before any research model is fitted. **No research result is produced** | pipelines, folds | machinery revalidation record | the eight pipelines and the one fit entry point validated (**§7.1**) | `report_sections/e06.md`, `audit/machinery_revalidation/` |
| **E07** | Produce the one **reported** feature set per dataset (Table B) and measure how selective `F > 0.4` actually is. **Reporting and provenance only — not a pre-filter for E08** | X, y, TRAIN rows | `TABLE_B_final_feature_sets.csv`, `TABLE_B2_selection_stability.csv`, `anova_selectivity_summary.csv`, `correlation_decisions.csv`, `unscoreable_features.csv` | the **16 final feature sets** with checksums; ANOVA selectivity 71.88–97.50%; **all 13 correlation decisions**; retention 0.8542 (**§8.3, §8.5, §8.7**) | `report_sections/e07.md`, `ANOVA_SELECTIVITY_REPORT.md` |
| **E08** | Nested outer cross-validation: tune all 2,000 configurations inside every outer fold, refit the winner, score the held-out fold | X, y, TRAIN, folds, inner splits | `outer_fold_metrics.csv`, `fold_winners.csv`, `fold_support.csv` | **608/608 cells, 304,000/304,000 fits, 304,608 models**, 0 failed, `leakage_all_true` in all 608 (**§9.9**) | `02_raw_E08_E09/E08_E09_REPORT.md` |
| **E09** | Aggregate the 608 E08 cells into cross-validated performance and selection-stability evidence | E08 fold metrics | `TABLE_C_cv_performance.csv`, stability rows, 7 figures | the complete **64-row CV table** (**§12.1, A.3**); 320 macro cross-checks; 0 undefined fold metrics | `02_raw_E08_E09/E08_E09_REPORT.md` |
| **E10** | Fit the 64 final models on complete TRAIN, then open the sealed TEST **exactly once** | X, y, TRAIN, final inner split | 32,000 persisted configuration grids, 64 final bundles, `final_configurations.csv`, `TABLE_D_test_performance.csv`, 64 + 16 prediction files | **all 64 final configurations** (**§13.1**); the **sealed-TEST results** (**§12.2, A.4**); 30/30 pre-TEST gate; AUDIT 09-A 64/64 | `04_raw_E11_E18/` E10 artefacts, `FINALIZATION_CHAIN.md` |
| **E11** | Pool the 16 per-cell TEST evaluations into four horizon-level results under the three metric routes | E10 predictions | `TABLE_D2_overall_horizon_performance.csv`, 16 pooled confusion matrices, 40 files | **overall horizon performance** (**§14.2**); the 16 confusion matrices (**§21.7, A.6**); 64 pooling assertions, 0 failures; the mechanical cross-position guard | `E11_REPORT.md` |
| **E12** | Compare the four algorithms on both co-primary metrics, per dataset and per overall horizon | E10 and E11 results | `TABLE_E1_algorithm_comparison.csv`, 2 figures | **leadership counts** — RF 11/16 ROC AUC, 6/16 AP; co-primary agreement 11/16 (**§15.1**) | `E12_REPORT.md` |
| **E13** | Evaluate **H1** from the frozen horizon contrasts under the three-label descriptive rule | E11 horizon results | `horizon_deltas.csv`, `horizon_performance_*.csv`, `direction_consistency.csv`, `monotonicity_observed.csv`, `cohort_change_counts.csv`, `H1_FINDINGS.md` | > **`consistent evidence supporting H1`** (**§16**); 11/12 positive overall contrasts on each metric; all 32 per-position series (**A.5**) | `E13_REPORT.md`, `e13_h1/findings/H1_FINDINGS.md` |
| **E14** | Compute SHAP for the 48 RF/XGB/MLP final models in their final feature spaces | 48 final bundles, TRAIN and TEST rows | 1,452 importance rows, 48 `.npz` arrays, 240 Top-5 rows, 12 Figure-F panels, 161 files | the **complete explainability layer** (**§17**); AUDIT 13-A 48/48 and 13-B 48/48; `PermutationExplainer` resolved in all 48 cells | `E14_REPORT.md` |
| **E15** | Evaluate **H2** from the frozen SHAP values: family contrasts, individual indicators, position and horizon views | E14 importance rows, the frozen family map | `TABLE_G_shap_ranking.csv`, `individual_feature_stats.csv`, `individual_feature_rank_within_position.csv`, `advanced_family_breadth.csv`, `H2_FINDINGS.md`, 21 files | > **H2 `mixed evidence`**; Component A and Component D each `mixed`; all 17 Advanced and all 16 Development indicators individually (**§18**) | `E15_REPORT.md`, `e15_h2/findings/H2_FINDINGS.md` |
| **H2B** *(extension, PLAN §23)* | Evaluate market-valuation prominence as a declared extension | E14 importance rows, the frozen family map | `TABLE_H2B1..3`, 3 figures, 2 findings documents, 30 files | > **`consistent evidence supporting H2B`**, driven predominantly by `mv_log_last_horizon` (**§19**) | `h2b/H2B_FINDINGS.md`, `h2b/H2B_MARKET_VALUATION_ANALYSIS.md` |
| **E16** | Export the extreme misclassifications for all four algorithms in all 64 cells | E10 predictions, E14 SHAP | `TABLE_H_misclassification.csv`, 380 case rows, `H2_error_counts.png`, 384 files | **38 / 174 / 168** cases in shapes A / B / C; the LOGREG asymmetry; the monotone fall 121 → 65 (**§21**) | `E16_REPORT.md` |
| **E17** | Friedman / Holm / Nemenyi comparison of the four algorithms on the shared E08 outer folds. **TEST never used** | `outer_fold_metrics.csv`, `cv_plan.csv` | `TABLE_I_statistical_comparison.csv`, 1 CD diagram, 36 files | **1 of 32** omnibus tests significant after Holm (roc_auc FWD_RS1_3, χ² 17.16, p_holm 0.0105) (**§22**) | `E17_REPORT.md` |
| **E18** | Assemble and freeze the complete RAW result set with two non-circular hashes | every stage above | `results/` with 249 artefacts, `ARTEFACT_MANIFEST.csv`, `FROZEN.txt`, `results_long.csv` | **`root_sha256 = 01075d51…60b4a5`** (freeze version 2; the version-1 root `59d366a5…bcbf7` is retained in `supersedes_root`), taxonomy version 2, 27/27 assertions, 52 paper-completeness requirements verified with 0 missing (**§27**) | `E18_REPORT.md`, `e18_freeze/results/FROZEN.txt` |
| **E19** | *(H3 — RAW vs NORMALIZED)* | **both** frozen representations | `TABLE_J_representation_comparison.csv` (61 levels) + 45 detail tables, 10 figures, `E19_ARTICLE_MASTER.md` | **EXECUTED, VALIDATED AND SEALED** — verdict **`mixed / partial evidence`**; seal root `1a88227d…2d19d41`, 97 artefacts (**§26.3**) | `research/academic_research/E19_RAW_VS_NORMALIZED/`, PLAN §19, §20 |

## B.2 Upstream design documents

| Document | Role | Lines |
|---|---|---:|
| `PRE_MODEL_RESEARCH_DESIGN.md` | the frozen input-side design: the six information domains, the development domains, and the **original H2 wording**. Covers no modelling decision | 2,972 |
| `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md` | the frozen population definition `Q1` — eligibility, the competition universe, all class criteria, the population limitations | 965 |
| `COMPLETE_RESEARCH_PLAN.md` | the frozen methodology: §4 population, §8–§11 splits and imbalance, §9 selection, §12–§13 grids and tuning, §14 metrics, §15–§17 hypotheses and SHAP, §19 H3, §20 tables and figures, §23 exclusions, §24 provenance, §26 amendments | 1,703 |
| `00_protocol_and_config/PROTOCOL.md` | the executable mirror of the plan | 1,899 |
| `EXECUTION_FROM_POOLS.md` | the stage-by-stage execution specification from the POOLs onward | 2,525 |
| `PRE_AGG_TO_POOL_HANDOFF.md` | the handoff from pre-aggregation to the 16 POOL datasets | 2,804 |
| `data/pre_model_raw/BUILD_AUDIT.md` | the dataset-construction audit: consolidation rules, position assignment, leakage checks, missingness | 431 |
| `01_execution_checkpoint_E00_E07/CHECKPOINT_REPORT.md` | the E00–E07 execution record plus eight per-stage sections | 3,604 |
| `02_raw_E08_E09/E08_E09_REPORT.md` | the E08/E09 execution record | 1,523 |
| `04_raw_E11_E18/RAW_EXECUTION_REPORT.md` | the E11–E18 master report | 261 |

## B.3 Provenance register — A / B / C

**A — directly specified by the published NBA paper.** ANOVA F-test as the screening method; the `F > 0.4` threshold; dimensionality reduction based exclusively on training data; the `|r| > 0.90` correlation criterion; the "prioritize the more interpretable or aggregate measure" preference; stratified 10-fold outer cross-validation; the inner-validation-split structure for tuning; the four model families; the LogReg `C` interval; the five RF hyperparameter axes and the exclusion of `max_features`; the four XGBoost axes; the six MLP architectures, both activations, the three batch sizes and the Adam optimizer; 100 epochs with no early stopping; SMOTE versus inverse class-frequency weighting as the two imbalance approaches; imbalance treatment as a tuned hyperparameter; Precision, Recall, F1, ROC AUC under One-vs-Rest, and PR AUC; **ROC AUC and PR AUC as the primary metrics**; the directional reading of H1, H2 and H3 from descriptive evidence rather than significance thresholds; SHAP on RF, XGBoost and MLP but not the benchmark; Top-3 SHAP presentation and both rank-aggregation perspectives; extreme-misclassification analysis; the Friedman test on F1 and ROC AUC; the Nemenyi post-hoc at the 0.90 confidence level; **no advanced-feature ablation**.

**B — resolved from the public implementation where the paper is silent.** `test_size=0.20`; `random_state=42`; stratified splitting; the discrete grid values instantiating the paper's stated ranges; LogReg `penalty`, `solver`, `max_iter`; RF `criterion`, `bootstrap` and the `max_features` value; XGBoost `eval_metric` and the inferred `objective` and `num_class`; XGBoost's default/auto `tree_method` behaviour; the MLP's full construction — three-unit softmax output, sparse categorical cross-entropy, `'adam'` as a string with Keras defaults, no dropout, no regularization, Glorot-uniform initialization, 100 epochs, no callbacks; the absence of scaling for tree models; **SMOTE applied before scaling**; SMOTE's default `k_neighbors=5`; the model-agnostic SHAP explainer on `predict_proba`; training data as the SHAP background with SHAP's own 100-row auto-subsample; held-out test data as the explained observations; `mean(|SHAP|)` per class; the misclassification export shapes; the SHAP additivity tolerance `atol=1e-2, rtol=1e-2`.

**C — necessary football or project adaptations (ours).** Four position-specific feature spaces; the RS1–2 horizon as a full and equal horizon; `f_classif` as the one named ANOVA implementation; median imputation before ANOVA; the unscoreable-feature exclusion rule; non-application of the source's percentage rescaling; the player-level split stratified on RS1 position x class and frozen across horizons and representations; **the canonical row-ordering rule that makes every seeded operation reproducible (E02)**; train-only and per-horizon feature selection; K reduced where realized minority support requires it; outer folds and inner splits shared across all four algorithms and both representations and persisted by `wyscout_id`; the 80/20 inner-validation split; **macro ROC AUC (OvR) as the single tuning criterion for all four algorithms**; the deterministic tie-break orders; reduced SMOTE `k_neighbors` where required; imbalance as a grid axis inside the fold for all four algorithms; per-class metrics from the single multiclass model; **the empty concept-preference table**; explaining the final estimator in its final feature space; the SHAP cross-class sum as the global ranking rule; omission of the removed `multi_class` and `use_label_encoder` arguments; TensorFlow determinism settings and the determinism measurement; the overall horizon-level results and the **two-route metric split** of §11.4 with its pair-count and positives weightings and the mandatory AP baseline; the deliberate **absence** of any calibration step; separation of the single tuning objective from the co-primary evaluation pair; the frozen H1 contrasts and the §16.1 descriptive interpretation language; the H2 and H3 descriptive interpretation language, with no counting thresholds; the optional AP lift as a descriptive derived quantity only; the two-level SHAP additivity audit and the per-model record of the resolved explainer class; **the frozen feature-family map and its six families (taxonomy version 2)**; the eligibility-aware rank-percentile aggregation and the revision of the two NBA rank perspectives for position-specific feature spaces; the per-member family statistics; the five H2 family summaries; the directional restatement of H3 with its descriptive summaries; the Friedman block construction; the Holm correction across the 16 omnibus tests per metric family; coverage of all four algorithms in the misclassification analysis with `SHAP = N/A` recorded for Logistic Regression; the feature-selection stability diagnostic; the three-column `CROSS_REPRESENTATION_INVARIANTS` definition and the explicit non-assertion of byte-equality on the remaining audit-block fields. **Every row of the population and Research-Season-clock correspondence table is also category C** — the 450-minute threshold, the six-season eligibility rule, the dense-rank clock, the gap policy, the tiering and the outcome universe are football-specific decisions made by us.

> **The manuscript never describes a category-C choice as something the NBA authors performed.**

---

# Appendix C — Provenance of amendments, and superseded values in older documents

This appendix exists so that a paper writer reading only this document cannot be misled by an older generated report, and so that the project's own version history remains auditable. **Nothing here changes a scientific result.**

## C.1 The H2 amendment and the taxonomy amendment

Both are recorded in `FROZEN.txt` under `amendments`: *"PLAN 26: H2 restored 2026-10-11; professional taxonomy v2 2026-10-11"*.

**Amendment 1 — H2 restored to its original full formulation (2026-10-11).**

| | |
|---|---|
| **Original wording**, in `PRE_MODEL_RESEARCH_DESIGN.md` §6 "H2 — Advanced and developmental information", written before the modelling design existed | advanced professional indicators **and** information describing the player's development across the observed window provide substantial explanatory value alongside traditional football statistics. That document defines the candidate pool over **six information domains** and states that *"Development is represented in four domains, all retained"* (§18 professional, §19 role, §20 market-value, §21 competition-tier), and that *"H2 is not implemented as an ablation experiment … all approved candidate information enters the pool and the downstream feature selection plus model importance / SHAP answers which domains matter."* |
| **What happened** | the **downstream operationalisation narrowed** H2 to the advanced-current component only. The narrowing was an implementation artefact; it was never justified as a methodological decision |
| **The correction** | the original two-component scope was **restored** as the current authoritative wording, and Component D was implemented explicitly (§18.1, §18.7) |
| **Status of the correction** | **a restoration of the earlier, already-defined input-side research question — not a new post-result hypothesis.** The hypothesis is input-side and was fixed before any value was read |
| **Where the historical narrow wording is preserved** | in the provenance and audit discussion of `H2_FINDINGS.md` and `E15_REPORT.md`, explicitly labelled as the superseded operational wording |
| **Not modified** | `PRE_MODEL_RESEARCH_DESIGN.md` was **deliberately left unedited** — it already carries the original wording and is the primary provenance for it |

**Amendment 2 — professional taxonomy version 2 (2026-10-11).**

| | Version 1 (superseded) | **Version 2 (current)** |
|---|---|---|
| Families | **7** | **6** |
| `ADVANCED_PERFORMANCE` | 6 members | **17 members** |
| `EFFICIENCY_RATE` | 11 members, a separate family | **does not exist** — its 11 success-rate members are advanced professional information inside `ADVANCED_PERFORMANCE` |
| `TRADITIONAL_OUTPUT` | 22 | 22 (unchanged) |

**What did and did not change.** **No feature was added, dropped or re-valued.** The 65 candidates, every fitted model, every TEST result and every SHAP value are bit-for-bit unchanged. Only the family label of 11 features moved, and it moved as a declared conceptual class **before** the re-aggregated numbers were read. Family membership enters the pipeline **nowhere** — selection screens on ANOVA F and correlation, never on family, and SHAP is computed per feature — so the change was satisfiable by re-running **E15 and H2B only**. The version-1 partition survives in `scripts/family_map.py` as `V1_ADVANCED_CORE_6` and `V1_EFFICIENCY_RATE_11`, needed **only** to read pre-amendment artefacts.

**The amendment strengthened the Advanced evidence in DEF and removed two H2B negatives, and both facts are reported honestly rather than presented as the motivation**: DEF's advanced family mean rose to **0.5444**, above the midpoint, and five of DEF's six strongest professional features are now advanced (§18.4, §20.2); and the H2B Market-vs-ADVANCED contrast, which was negative in GK and DEF under the 6-member comparator, is now **positive in all four positions** (§19.4).

## C.2 Superseded statements in older generated documents

Several reports were generated before one or both amendments, or before the 2026-10-11 re-freeze. **This master document carries the current values throughout.** Where an older document disagrees, the older document is superseded as listed here.

**(a) Family-count statements.** Any text reading "seven families", "7 families", "4 of 7", "1 of 7", "5 of 7", "6 of 7", "7th of 7", "the 7-family / 65-feature map" or "35 of 35 shared cells" belongs to version 1. The current readings are **six families**, "4 of 6", "1 of 6", "5 of 6", "6 of 6", "6th of 6", "the six-family / 65-feature map" and **30 shared scopes (6 families x 5 scopes)**. Affected locations include `e15_h2/findings/H2_FINDINGS.md` (the section-5 heading and four further statements), its frozen copy at `e18_freeze/results/findings/H2_FINDINGS.md`, `E15_REPORT.md`, `RAW_EXECUTION_REPORT.md` (four statements), `h2b/H2B_MARKET_VALUATION_ANALYSIS.md` (three statements), `h2b/audit/H2B_SELF_AUDIT.md` (the shared-scope count), and the generating scripts `e15_h2.py`, `reports_14_15_16.py`, `master_report.py`, `h2b_write_md.py`, `h2b_self_audit.py`, `h2b_analysis.py`.

**(b) Version-1 numeric H2 results presented as current.** Section 7 of `H2_FINDINGS.md` (and its frozen copy) quotes the **six-member** advanced contrast: overall **+0.0232**, GK **+0.1652**, DEF **+0.1720**, MID **−0.1925**, FWD **−0.0519**, with "only 2 of 6 members clear the midpoint" and "all four field-position advanced indicators are below the scale midpoint". The **current** 17-member values are **overall −0.0301; GK +0.0067, DEF +0.1192, MID −0.1289, FWD −0.1175**, with **3 of 16 eligible members above the midpoint** (§18.4, §18.5). Two further statements there — "in MID 0 of 4 advanced members are individually above the midpoint" — are superseded by the verified current value **2 of 9** (§18.4 breadth table); the qualitative claim of weak MID members is therefore weaker than those sentences state. The same section attributes `Accurate progressive passes, %` to **goalkeepers**; it is a **DEF** feature, #1 of 27 DEF professional features and #4 of all 40 (§18.5, §20.2). A family-concentration paragraph says "four families … move by only −0.0025 to −0.0128" while listing three; the fourth was `EFFICIENCY_RATE` (§18.6 gives the current three-family reading).

**(c) A superseded H2B sentence.** `h2b/H2B_FINDINGS.md` contains a line stating that the contrast against `ADVANCED_PERFORMANCE` is "negative in GK (+0.1459) and DEF (+0.0379)" — which both contradicts its own stated positive values and belongs to the version-1 comparator. The current reading is **positive in all four positions** (§19.4).

**(d) Older root hashes in stage-report headers.** `E18_REPORT.md` records `root_sha256 6e6dd9e29b346260eedfed201fcebce6795afaa3a13835d36f0fe66bee41a485` and carries no `taxonomy_version` line, because it was written before the 2026-10-11 re-freeze. `RAW_EXECUTION_REPORT.md` records `4845367768157cf1…` and a three-entry `supersedes_root` chain. **Both are superseded. The current root is `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5`, carried only by `e18_freeze/results/FROZEN.txt`, with the five-entry `supersedes_root` chain of §27.1 — of which `59d366a5…bcbf7` is the newest-superseded entry (version 1, replaced by the 2026-10-20 serialization amendment, §27.6).**

**(e) A rounding difference.** One sentence in `H2_FINDINGS.md` §5.4 gives a family average as 0.5901 where its own table gives **0.5902** (0.59018…). Immaterial; the table value is correct.

**Why these were not corrected in place for this document.** Correcting them requires editing the generating scripts, regenerating five reports and **re-freezing E18, which changes the root hash** — explicitly outside the scope of this documentation task. They are therefore recorded here with their correct current values. **A text-only correction pass plus a clean re-freeze, retaining the prior root in `supersedes_root`, is the appropriate follow-up** (§27.5 confirms this is a permitted documentation change).

## C.3 Recorded corrections during execution — all disclosed, none changing a result

| Stage | What went wrong | Resolution | Cat. |
|---|---|---|:-:|
| **E13 / H1** | the first implementation derived the verdict from a **counting rule** (`positive deltas >= 10 of 12` AND zero co-primary disagreement), returning `mixed evidence` — which PLAN §16.3 forbids; the accompanying audit assertion claiming no threshold was used was false | both corrected; the verdict is read as the plan specifies and materiality assessed in magnitude terms (worst negative 0.0071 against smallest full-span gain 0.0607) | **A** |
| **E12** | ranking values were written at 12 significant digits and failed the exact-equality check against Table D on 374 of 384 values | **the gate was not loosened** — the artefact was rewritten at round-trip-exact precision | **A** |
| **E10** | `e10_test.py` raised a float32 JSON serialisation error **after** all 64 TEST evaluations had been persisted | TEST was **not** re-run; a separate read-only `e10_verify.py` was written instead | **A** |
| **E18** | the first staleness check compared collected modification times against the newest stage audit — incoherent, because the copy operation preserves modification times — failing 245 of 249 files | replaced by digest faithfulness plus dependency ordering | **A** |
| **E18** | the assembly had collected a superseded reconciliation file | the assembly was re-run once | **A** |
| **E18** | `EXPERIMENT_SUMMARY.md` was written **after** the manifest | moved to before the manifest (assertion 19) | **A** |
| **E18** | documents inside the frozen set embedded their own `root_sha256`, so each freeze changed the hash it recorded (three successive roots) | the current hash was delegated to `FROZEN.txt`, which is written last and excluded from both hashes; the freeze then reproduced identically (§27.3) | **A** |
| **E08** | incident **INC-09**: the full per-configuration inner-score grid was not persisted, only winners and ties-at-top | accepted and disclosed; **E08 was not re-run** because no downstream stage consumes it. Complete grid persistence was made a **hard pre-TEST PASS condition for E10**, where all 32,000 are present | **B** |
| **H2B** | an early draft rested the verdict on uniform superiority over `ADVANCED_PERFORMANCE`, which does not follow from the H2B wording | rebuilt around the five-component prominence package (§19.2) | **A** |
| **Infrastructure** | 10 further incidents in `audit/INCIDENTS.json`, **all with research impact "none"** — including **INC-07, a recorded wrong diagnosis** of a supervisor hang, withdrawn to 0 in the register itself | §24.5 | **B** |

---

# Appendix D — Coverage checklist

Self-audit of this document against the RAW experiment. Every row was verified against the frozen artefacts while compiling, not asserted.

## D.1 Content coverage

| # | Requirement | Where | Status |
|---:|---|---|:-:|
| 1 | Population definition complete — eligibility, universe, Research-Season clock, corpus | §2.1–§2.4, §2.11 | **PASS** |
| 2 | Target definition complete — all Superstar, Elite and Regular criteria, with every route and suppression rule | §2.6, §2.7, §2.8 | **PASS** |
| 3 | Exact final counts — 2,101 / 74 / 374 / 1,653, by position and by outcome-window length | §2.5 | **PASS** |
| 4 | The three windows distinguished (predictor observation / prediction horizon / outcome) | §2.1 | **PASS** |
| 5 | Why the target is a career-trajectory target, not current ability | §2.10 | **PASS** |
| 6 | Market value's role in the class definition surfaced | §2.9, §19.8 | **PASS** |
| 7 | Experimental matrix — 4 positions x 4 horizons x RAW x 4 algorithms; why 16 datasets | §3.1, §3.2 | **PASS** |
| 8 | Per-dataset n and class counts for all 16 datasets | §3.4 | **PASS** |
| 9 | Complete feature taxonomy — six families, 65 candidates, every member listed | §4.2–§4.9, A.1 | **PASS** |
| 10 | **BASIC = 22 members, all listed** | §4.3 | **PASS** |
| 11 | **ADVANCED = 17 members, all listed** | §4.4 | **PASS** |
| 12 | Development component — 16 indicators in four sub-domains, with exclusions stated | §4.5 | **PASS** |
| 13 | Context, market and physical families documented | §4.6, §4.7, §4.8 | **PASS** |
| 14 | Feature construction — per-90, percentages, consolidation, trends, market value, playing time, tiers, injuries, demographics, multi-club seasons, missingness, transformations | §5.1–§5.9 | **PASS** |
| 15 | Partitioning and leakage control, paper-quality | §6.1–§6.5 | **PASS** |
| 16 | Exact TEST audit trail — sealed until E10, opened **once**, 30/30 gate, 64-row write-once log, two mechanical guards | §6.5 | **PASS** |
| 17 | Preprocessing and imbalance — eight pipelines, SMOTE-then-scale, two arms, routing, seeds | §7.1–§7.4 | **PASS** |
| 18 | Feature selection — ANOVA rule and threshold, correlation rule and threshold, conflict resolution, the three scopes, stability | §8.1–§8.7 | **PASS** |
| 19 | **All 13 correlation-pruning decisions** | §8.3 | **PASS** |
| 20 | ANOVA selectivity for all 16 datasets | §8.5 | **PASS** |
| 21 | Models and tuning — all four grids, every fixed default, the exact MLP architecture search, the tuning objective, all tie-break orders | §9.1–§9.8 | **PASS** |
| 22 | Recorded fitting scale — 2,000 / 304,608 / 32,064 | §9.9 | **PASS** |
| 23 | CV protocol — K rule, inner split, the full nested diagram, what selection does and does not mean | §10.1–§10.5 | **PASS** |
| 24 | Metric specification — co-primary pair, class order, undefined-value rule, the three cross-position routes | §11.3, §11.4 | **PASS** |
| 25 | **Exact CV numbers** — macro ROC AUC, AP, F1, precision, recall, accuracy as mean ± SD for all 64 cells | §12.1 + **A.3** | **PASS** |
| 26 | **Exact sealed-TEST numbers** — macro for all 64 cells | §12.2 | **PASS** |
| 27 | **Per-class TEST performance** for all 64 cells x 3 classes | §12.3 + **A.4** | **PASS** |
| 28 | Confusion-matrix information | §21.7 + **A.6** | **PASS** |
| 29 | Confidence intervals — explicitly recorded as **not computed** | §12.4 | **PASS** |
| 30 | CV and TEST evidence never mixed; every table labelled | §0 rule 1, §12 header, A.3 / A.4 headers | **PASS** |
| 31 | **All 16 RAW tasks explicitly represented**, each with its selected configuration, CV result and TEST result | §3.4, §12.1, §12.2, §13.1, §13.2 | **PASS** |
| 32 | CV-versus-TEST leader disagreement documented | §13.2 | **PASS** |
| 33 | Horizon analysis with actual numbers, easiest / hardest, monotonicity, per-position patterns, qualifications | §14.1–§14.6 | **PASS** |
| 34 | Algorithm analysis — dominance question, position and horizon dependence, simpler models, statistical evidence | §15.1–§15.5 | **PASS** |
| 35 | **H1 — exact wording, method, verdict, full numerical evidence, per-position findings, caveats** | §16.1–§16.5, **A.5** | **PASS** |
| 36 | SHAP methodology — which models, why LogReg differs, explainer, multiclass handling, importance definition, ranking, percentile rationale, aggregation, signed SHAP, additivity | §17.1–§17.10 | **PASS** |
| 37 | **Non-selected features are explicitly NOT assigned artificial zero importance** | §17.6, §0 rule 4, A.2 header | **PASS** |
| 38 | **H2 — exact current wording, comparison structure, family result, verdict, interpretation rule** | §18.1–§18.4, §18.12 | **PASS** |
| 39 | **All 17 Advanced indicators individually** — including the never-selected one | §18.5 (17/17), **A.1**, **A.2.1** | **PASS** |
| 40 | **All 16 Development indicators individually** — including the weak and contrary ones | §18.8 (16/16), **A.1**, **A.2.2** | **PASS** |
| 41 | H2 per-position interpretation with coverage classes and LIMITED warnings | §18.9, §18.10, §20 | **PASS** |
| 42 | The three defensible H2 wordings with their numerical bases | §18.11 | **PASS** |
| 43 | MID/FWD audit and the FWD injury diagnosis, read-only | §18.13, §18.15 | **PASS** |
| 44 | **H2B — exact wording, methodological reading, family standing, all contrasts, cell signs, Top-3/5, selection stability** | §19.1–§19.5 | **PASS** |
| 45 | **All 5 Market indicators individually, pooled and per position** | §19.5 (5/5) | **PASS** |
| 46 | `mv_log_last_horizon` dominance preserved — #1 in all four positions, Top-3 in 47/48, all 16 final sets, family with and without it | §19.6 | **PASS** |
| 47 | The target-overlap limitation documented prominently and not buried | §2.9, §19.8, §23.2 #4, §25 #17, §26.2 #4 | **PASS** |
| 48 | **Four position summaries**, each self-contained | §20.1–§20.4 | **PASS** |
| 49 | **E16 misclassification** — methodology, shapes, distributions, rates, recurring cases, probabilities, confusion matrices | §21.1–§21.7, **A.8** | **PASS** |
| 50 | **E17 statistics** — every test with question, unit, hypotheses, correction, statistic, p-values, conclusion; significance vs practical importance | §22.1–§22.4, **A.7** | **PASS** |
| 51 | No inferential test invented that was not run | §22 (32 Friedman + 1 Nemenyi only); §1.6, §23.1 #5 | **PASS** |
| 52 | **Current E18 freeze state** — artefact counts, integrity, current root, taxonomy version, supersedes chain, reproducibility, what can and cannot change | §27.1–§27.5 | **PASS** |
| 53 | Limitations split into methodological / data / interpretation, each evidence-backed | §23.1 (22), §23.2 (19), §23.3 (10) | **PASS** |
| 54 | No invented limitations | every row of §23 carries a section reference | **PASS** |
| 55 | **Manuscript-ready findings** — 18 + 2 evidence-backed claims with exact numbers | §25 | **PASS** |
| 56 | **Candidate manuscript tables** — 14 named plus 2 supplementary, with columns, data location and source | §28.1 | **PASS** |
| 57 | **Figures inventory** — all 21 frozen figures plus the 3 H2B figures, with purpose and suitability | §28.2 | **PASS** |
| 58 | **No new figure generated** for this document | §28.2 closing note | **PASS** |
| 59 | **E00–E18 provenance map** with the required six columns | **B.1** | **PASS** |
| 60 | A / B / C provenance register, with the no-attribution rule | **B.3** | **PASS** |
| 61 | `Source:` path under every major table | throughout §2–§28 and Appendix A | **PASS** |
| 62 | Results appear as numbers in-document, not only as source paths | throughout | **PASS** |
| 63 | H3 / E19 explicitly **not** claimed as completed, with the required statement | §1.5, §26.3, D.3 | **PASS** |
| 64 | Amendment provenance preserved without falsifying history | **C.1**, **C.2**, **C.3** | **PASS** |

## D.2 No-stale-results audit

| # | Check | Result |
|---:|---|---|
| 1 | Current taxonomy stated as **six families** | **PASS** — §4.2; every family table has six rows |
| 2 | **BASIC = 22** | **PASS** — §4.2, §4.3, §18.2 |
| 3 | **ADVANCED = 17** | **PASS** — §4.2, §4.4, §18.2, §18.5 |
| 4 | No current `EFFICIENCY_RATE` family | **PASS** — every mention is explicitly historical: §4.2 ("no `EFFICIENCY_RATE` family in the current taxonomy"), §18.10 ("no current `EFFICIENCY_RATE` professional category"), C.1 and C.2 (labelled version 1) |
| 5 | Correct current H2 wording, comparative and not incremental | **PASS** — §18.1, with the no-ablation prohibition in §1.6, §18.1, §23.1 #5, §26.2 #2 |
| 6 | H2B compared against the **17-member** ADVANCED, with the 6-member comparator labelled superseded | **PASS** — §19.4, C.2(c) |
| 7 | Current E18 root recorded | **PASS** — `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` (freeze version 2), §27.1, independently reproduced §27.4; the version-1 root `59d366a5…` is labelled superseded throughout |
| 8 | Old roots appear only as the labelled `supersedes_root` chain or as labelled stale report headers | **PASS** — §27.1, §27.6, C.2(d) |
| 9 | Current formal verdicts | **PASS** — H1 `consistent evidence supporting H1` (§16.2); H2 `mixed evidence` with both components `mixed` (§18.3); H2B `consistent evidence supporting H2B` (§19.2) |
| 10 | No 7-family count presented as current | **PASS** — all such strings are inside C.1 / C.2 as superseded |
| 11 | No version-1 6-member advanced result presented as current | **PASS** — the v1 figures (+0.0232 / +0.1652 / +0.1720 / −0.1925 / −0.0519) appear **only** in C.2(b), labelled superseded, beside the current values |
| 12 | `taxonomy_version 2` recorded | **PASS** — §27.1 |
| 13 | No new verdict decided in this document | **PASS** — stated explicitly in §18.3 |
| 14 | Historical values appear only where labelled as historical provenance | **PASS** — §4.2 version-history paragraph, Appendix C |

## D.3 Standing statement on H3

> **H3 / E19 required the NORMALIZED representation to complete the same E00–E18 experimental path independently. That precondition was satisfied on 2026-10-20, and E19 was then executed, validated and sealed as the joint H3 stage — verdict `mixed / partial evidence`.**

Nothing in this document is an H3 result, and Table J is verifiably absent from the **RAW freeze** (§26.3, §27.2) — correctly, because Table J is a joint output. The H3 result lives in the joint E19 set: `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md`, verdict `mixed / partial evidence`, seal root `1a88227d…2d19d41`.

## D.4 Known gaps — information that could not be recovered from the frozen experiment

| # | Gap | Why | Consequence |
|---:|---|---|---|
| 1 | **Confidence intervals on sealed-TEST metrics** | never computed; producing them now would be a new analysis of sealed data | report CV standard deviations (§12.1, A.3) and §22 instead |
| 2 | **Effect sizes for the Friedman and Nemenyi tests** | not computed in E17 | report χ², raw and Holm-adjusted p, and mean fold ranks (§22.3) |
| 3 | **Per-configuration inner scores for E08** | incident INC-09 — only winners and ties-at-top were persisted | no downstream effect; E10's 32,000 grids are complete (§9.9) |
| 4 | **Sub-position labels (DMF / CMF / AMF / wide)** | **not present in any frozen artefact** | role heterogeneity is quantified by in-group dispersion instead (§18.13, §23.2 #5) |
| 5 | **Aggregate probability statistics over the 380 misclassification case rows** | not computed; the three probabilities are present per row but were never aggregated | §21.6 states this explicitly rather than estimating it |
| 6 | **A decomposition of the H1 gain into mechanisms** — more performance observations, richer context, or more informative / more stable developmental estimates | would require an ablation, which was excluded by design | **No effect on the H1 conclusion**, which concerns the value of additional early-career history as a whole (§14.6, §16.5). §14.6 also records that the gains across RS1_2 → RS1_3 → RS1_5 cannot be due to trends first appearing |
| 7 | **Intra-league club transfers** | the data provider consolidates them into one row | no club-transfer reconstruction is claimed (§5.8, §23.2 #10) |
| 8 | **Any RAW-versus-NORMALIZED quantity** | **not recoverable from the RAW freeze alone** — a joint quantity requires both frozen arms, and Appendix E prepares only the metric-name reconciliation | **No longer an open gap.** E19 has since been executed, validated and sealed over both frozen arms: verdict **`mixed / partial evidence`**, seal root `1a88227d…2d19d41` (§26.3; `research/academic_research/E19_RAW_VS_NORMALIZED/`) |

---

# Appendix E — Cross-representation metric nomenclature

## E.1 Why this appendix exists

RAW and NORMALIZED are **two independent experimental representations being
compared in one paper**, executed independently by two researchers by design.
They named several derived metrics differently. This appendix is the mapping
legend: it states, for every metric whose name differs, which NORMALIZED name
denotes the same measured quantity.

> **A shared name never implies a shared number.** RAW and NORMALIZED values
> differ, and are *supposed* to differ — that difference is the H3 finding.
> A common canonical identity means "these two numbers answer the same
> question", never "these two numbers are equal". **The two result sets are
> compared, not merged.**

The complete reproducible package — machine-readable crosswalk, read-only
validator, coverage report and provenance — lives at
**`research/academic_research/E19_PREPARATION/`**:

| file | what it is |
|---|---|
| `METRIC_HARMONIZATION_CROSSWALK.csv` | all 33 mappings, 25 columns, canonical source of truth |
| `METRIC_HARMONIZATION.md` | full methodology and evidence |
| `validate_harmonization.py` | read-only validator (40 gates) |
| `VALIDATION_RESULTS.txt`, `STAGE_COVERAGE.csv` | validation output |
| `DUPLICATE_CORRECTION_PROVENANCE.md` | link to §27.6 |
| `E19_READINESS.md` | readiness and boundaries |
| `CHECKSUM_INVENTORY.csv` | 27 inputs, 7 outputs |

**Verified against** RAW freeze root `01075d51…60b4a5` and NORMALIZED freeze
root `5b236cb6…071e10f`.

## E.2 Scope of the difference

| | |
|---|---|
| Mappings | **33** — E11 7, E12 12, E13 8, E17 6 |
| Exact semantic equivalence | **25** |
| Equivalent after explicit coordinate transformation | **8** (all E13) |
| Genuine methodological differences | **0** |
| Unproven / ambiguous | **0** |
| RAW spine rows governed | **1,000** — all matched, 0 ambiguous, 0 unmatched |
| Additional NORMALIZED rows | **1,812** — finer granularity, retained and identified |
| Required by the pre-registered E19 | **4** |

**E09 and E10 need no mapping at all.** Their key sets are identical across the
two representations — 15,456 and 1,344 keys, zero asymmetry — so the co-primary
*matched-cell* comparison and the CV comparison join directly on names the two
sides already share.

## E.3 Two kinds of difference, kept distinct

**Exact semantic equivalence (25 mappings).** Same formula, same inputs, same
estimand, same coordinates. The names differ and nothing else. Verified by
reading both implementations and by independently recomputing each side's
accepted outputs from its own persisted inputs.

**Equivalent after explicit coordinate transformation (8 mappings, all E13).**
The estimand is identical; the *serialization* differs. RAW encodes the horizon
contrast **inside the metric name** and leaves the coordinate columns empty:

```
RAW         metric = "roc_auc_delta_RS1_to_RS1_2"   dataset_id = ""   horizon = ""   position = "MID"
NORMALIZED  metric = "delta_vs_RS1__macro_roc_auc"  dataset_id = "MID_RS1_2"   horizon = "RS1_2"   position = "MID"
```

The transformation is: **parse `<H>` out of the RAW metric name, write it to
`horizon`, and reconstruct `dataset_id = "<position>_<H>"`.** It is
deterministic, invertible and information-preserving — RAW loses nothing, it
stores the same coordinate elsewhere. Both sides compute
`Δ = v(contrast) − v(RS1)` with the same subtraction order and the same RS1
reference.

## E.4 Route-dependent naming ambiguity — a name alone is not a key

**RAW reuses two metric names for two different estimands each.** Any join on
metric name alone would silently conflate them.

| RAW name | mapping | scope / route | what it actually measures |
|---|---|---|---|
| `roc_auc_rank` | E12-05 | FINAL / 13.1 | rank on **E10 per-dataset** Macro ROC AUC |
| `roc_auc_rank` | E12-07 | OVERALL / 13.2.2 | rank on **E11 position-stratified** macro |
| `average_precision_rank` | E12-06 | FINAL / 13.1 | rank on **E10 per-dataset** Macro AP |
| `average_precision_rank` | E12-08 | OVERALL / 13.2.3 | rank on **E11 position-stratified** macro |

The same applies to the E13 bases `roc_auc` and `average_precision`, each
appearing at route 13.1 and at its stratified route. The full key is therefore

```
stage · dataset_id · position · horizon · algorithm · scope · class · metric_route
```

with `metric_route` load-bearing. NORMALIZED's names are self-disambiguating,
so the ambiguity is RAW-side only.

## E.5 The 33 mappings

### E11 — overall horizon (reported in §14.2, §14.3, §A.5.3) · all EXACT

| id | RAW | NORMALIZED | route | E19 |
|---|---|---|---|---|
| E11-01 | `precision` | `pooled_precision` | 13.2.1 | — |
| E11-02 | `recall` | `pooled_recall` | 13.2.1 | — |
| E11-03 | `f1` | `pooled_f1` | 13.2.1 | **secondary** |
| E11-04 | `accuracy` | `pooled_accuracy` | 13.2.1 | — |
| E11-05 | `roc_auc_macro_stratified` | `macro_roc_auc_strat` | 13.2.2 | **CO-PRIMARY** |
| E11-06 | `average_precision_macro_stratified` | `macro_average_precision_strat` | 13.2.3 | **CO-PRIMARY** |
| E11-07 | `average_precision_macro_baseline` | `macro_average_precision_baseline_strat` | 13.2.3 | **CO-PRIMARY baseline** |

`accuracy` has no class dimension; both sides record it at `class = macro`, and
NORMALIZED deliberately does **not** prefix it with `macro_`. That asymmetry is
correct on both sides.

### E12 — algorithm comparison (reported in §15.2, §15.4, §15.5) · all EXACT

| id | RAW | NORMALIZED | scope / route |
|---|---|---|---|
| E12-01 | `accuracy_rank` | `rank__accuracy` | FINAL / 13.1 |
| E12-02 | `precision_rank` | `rank__macro_precision` | FINAL / 13.1 |
| E12-03 | `recall_rank` | `rank__macro_recall` | FINAL / 13.1 |
| E12-04 | `f1_rank` | `rank__macro_f1` | FINAL / 13.1 |
| E12-05 | `roc_auc_rank` | `rank__macro_roc_auc` | FINAL / 13.1 |
| E12-06 | `average_precision_rank` | `rank__macro_average_precision` | FINAL / 13.1 |
| E12-07 | `roc_auc_rank` | `rank__macro_roc_auc_strat` | **OVERALL / 13.2.2** |
| E12-08 | `average_precision_rank` | `rank__macro_average_precision_strat` | **OVERALL / 13.2.3** |
| E12-09 | `pooled_accuracy_rank` | `rank__pooled_accuracy` | OVERALL / 13.2.1 |
| E12-10 | `pooled_precision_rank` | `rank__pooled_precision` | OVERALL / 13.2.1 |
| E12-11 | `pooled_recall_rank` | `rank__pooled_recall` | OVERALL / 13.2.1 |
| E12-12 | `pooled_f1_rank` | `rank__pooled_f1` | OVERALL / 13.2.1 |

### E13 — H1 horizon deltas (reported in §16.3) · all EQUIVALENT AFTER TRANSFORMATION

| id | RAW base (contrast in the name) | NORMALIZED | scope / route |
|---|---|---|---|
| E13-01 | `roc_auc_delta_RS1_to_<H>` | `delta_vs_RS1__macro_roc_auc` | PER_POSITION / 13.1 |
| E13-02 | `roc_auc_delta_RS1_to_<H>` | `delta_vs_RS1__macro_roc_auc_strat` | OVERALL / 13.2.2 |
| E13-03 | `average_precision_delta_RS1_to_<H>` | `delta_vs_RS1__macro_average_precision` | PER_POSITION / 13.1 |
| E13-04 | `average_precision_delta_RS1_to_<H>` | `delta_vs_RS1__macro_average_precision_strat` | OVERALL / 13.2.3 |
| E13-05 | `pooled_accuracy_delta_RS1_to_<H>` | `delta_vs_RS1__pooled_accuracy` | OVERALL / 13.2.1 |
| E13-06 | `pooled_precision_delta_RS1_to_<H>` | `delta_vs_RS1__pooled_precision` | OVERALL / 13.2.1 |
| E13-07 | `pooled_recall_delta_RS1_to_<H>` | `delta_vs_RS1__pooled_recall` | OVERALL / 13.2.1 |
| E13-08 | `pooled_f1_delta_RS1_to_<H>` | `delta_vs_RS1__pooled_f1` | OVERALL / 13.2.1 |

`<H>` ∈ {`RS1_2`, `RS1_3`, `RS1_5`}. RAW's 18 E13 metric names are 6 bases × 3
contrasts; each base+route maps to **one** canonical identity at **three**
horizon coordinates.

### E17 — Friedman / Holm (reported in §22.2, §22.3, §A.7) · all EXACT

| id | RAW | NORMALIZED |
|---|---|---|
| E17-01 | `f1_friedman_statistic` | `friedman_statistic__macro_f1` |
| E17-02 | `f1_friedman_p_raw` | `friedman_p_raw__macro_f1` |
| E17-03 | `f1_friedman_p_holm` | `friedman_p_holm_adjusted__macro_f1` |
| E17-04 | `roc_auc_friedman_statistic` | `friedman_statistic__macro_roc_auc` |
| E17-05 | `roc_auc_friedman_p_raw` | `friedman_p_raw__macro_roc_auc` |
| E17-06 | `roc_auc_friedman_p_holm` | `friedman_p_holm_adjusted__macro_roc_auc` |

**RAW's `f1` family *is* Macro F1** — the E08 input is filtered to
`class == 'macro'`. Holm correction is applied **within each metric family
separately**, never pooled across the two.

## E.6 Canonical metric identity, and what it is not

Five things are kept strictly separate, and the crosswalk preserves all five:

| concept | example |
|---|---|
| **scientific metric identity** (`canonical_metric_id`) | `roc_auc_strat` |
| **display name** | Position-stratified Macro ROC AUC |
| **original source-field names**, preserved on both sides, never overwritten | `roc_auc_macro_stratified` / `macro_roc_auc_strat` |
| **structural coordinates** | representation, stage, dataset, position, horizon, algorithm, scope, class, metric_route |
| **scientific result value** — never harmonized | a result |

`representation` is a **coordinate**, never part of the identity. Throughout
this document the **RAW name is retained**; the NORMALIZED identity is given
here and in the crosswalk, and is never substituted for the RAW name in any
results table.

## E.7 Shared measurements versus additional NORMALIZED granularity

| stage | RAW rows | NORM rows | matched | NORM-only |
|---|---|---|---|---|
| E11 | 256 | 448 | **256** | 192 |
| E12 | 480 | 1,440 | **480** | 960 |
| E13 | 168 | 828 | **168** | 660 |
| E17 | 96 | 96 | **96** | 0 |
| **total** | **1,000** | **2,812** | **1,000** | **1,812** |

RAW's E11 count is **256** because of the serialization amendment of §27.6.

The 1,812 extra NORMALIZED rows are **not** a re-presentation of the same
aggregates, and the situation differs by stage:

| stage | status |
|---|---|
| E11 (192) | genuinely finer measurements — **RAW computed them too**, in `e11_overall_horizon/position_stratified_{auc,ap}.csv`, but did not publish them into its frozen spine |
| E12 (960) | RAW ranks per class for the two co-primary metrics only (`algorithm_ranking_by_class.csv`); for per-class F1/Precision/Recall RAW has no ranking, though all 144 underlying value sets are in its spine |
| E13 (660) | RAW publishes the per-class E10 values (`horizon_performance_by_position.csv`) but **never differences them** — these are genuinely new derived quantities on the NORMALIZED side |

**Direction of derivability:** the macro is the *unweighted* mean of the three
per-class values, verified on both sides; a per-class value is **not**
recoverable from the macro. Nothing is discarded, and no artificial RAW
counterpart was invented for any NORMALIZED row.

## E.8 What this appendix does not do

- It **does not execute E19** and contains no comparison, delta or test.
- It **adds no inferential comparison**. PLAN §19.4 and §19.5 permit none for
  the representation question, and none is introduced.
- It **does not narrow or expand the approved E19 scope.** Of the 33 mappings,
  only **4** feed a pre-registered comparison — E11-05, E11-06, E11-07
  (co-primary) and E11-03 (secondary pooled Macro F1). **E12, E13 and E17 do
  not appear in the PLAN §19.3 comparison table at all**: E12 is a
  within-representation algorithm descriptive (§15), E13 is within-representation
  H1 evidence (§16.3), and E17 answers the *algorithm* question. Documenting
  them here is for manuscript traceability and is **not** a licence to compare
  them across representations.
- **H2B remains outside the current E19 scope.** Nothing here changes that.

---

## RAW ARTICLE MASTER — coverage confirmed

| | |
|---|---|
| Scope | the complete RAW experiment, POOL datasets through the E18 freeze |
| Stages covered | **E00 – E18, all represented** (§1–§28, B.1) |
| RAW tasks represented | **16 of 16**, each with configuration, CV and sealed-TEST results |
| Hypotheses | H1 **answered**; H2 **answered**; H2B **answered**; **H3 answered jointly at E19 — `mixed / partial evidence`** |
| Current frozen root | `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` (freeze version 2, §27.6) |
| Superseded root | `59d366a55effe077fc9441e9a3496d74609354ea195ca740006a2aa2919bcbf7` (version 1) |
| Taxonomy | version **2** — six families, BASIC 22, ADVANCED 17 |
| Cross-representation nomenclature | Appendix E — 33 mappings, 25 exact, 8 after coordinate transformation |
| Stale results | **none presented as current**; all historical values labelled in Appendix C |
| Joint H3 stage | **E19 executed, validated and sealed** — `research/academic_research/E19_RAW_VS_NORMALIZED/E19_ARTICLE_MASTER.md`, seal root `1a88227d…2d19d41`, verdict `mixed / partial evidence` |
| Research status | **SCIENTIFIC EXECUTION COMPLETE — E00–E19/H3 complete. No E20 exists. Next phase: manuscript preparation.** |

**End of document.**
