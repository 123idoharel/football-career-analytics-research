# Complete Research Plan

### Football career-trajectory classification — the frozen study

| | |
|---|---|
| Status | **FROZEN.** Any later change is a dated, reasoned amendment appended to this file. |
| Scope | The complete agreed study, from the 16 canonical POOL files through to the representation comparison. |
| Companion document | `EXECUTION_FROM_POOLS.md` — the step-by-step operational sequence. This file says *what and why*; that file says *exactly how*. |
| Methodological authority | Milošević, Milošević, Milenković, Dragović, Rakićević, Zukanović, *From rookie to contract extension: Modeling NBA player career trajectories with machine learning*, Journal of Sports Analytics, DOI 10.1177/22150218261484000. |
| Secondary source | The authors' public implementation, `github.com/DejanMilosevic/nba-player-career-ml` (7 notebooks, `utils.py`, 4 data CSVs). Consulted **only** where the paper is silent. |
| Upstream provenance | `PRE_MODEL_RESEARCH_DESIGN.md` and `PRE_AGG_TO_POOL_HANDOFF.md`, both frozen. The population, target, competition universe, Research-Season clock and horizons were decided there and are **not reopened**. |
| **Required reading for downstream execution** | **For downstream execution from the already-created POOLs, these are the only two documents a researcher needs to read:** `COMPLETE_RESEARCH_PLAN.md` and `EXECUTION_FROM_POOLS.md`. They are self-contained — every upstream decision either researcher needs is **restated here in full**: the population and Research-Season clock in §4, the class definitions in §4.3, the POOL column contract in §6. **The existing upstream PRE documentation remains preserved, unchanged and in place in the project**, and remains authoritative for provenance, for the historical methodological record, for how the frozen POOLs were constructed, and for traceability of the upstream population, target and feature decisions. It is simply **not required reading in order to continue the research from the POOLs**, because both researchers already hold their 16 POOL files. |

---

# 1. Objective and the two researchers

Predict a footballer's **long-term career outcome class** from **early-career information only**, as a direct methodological adaptation of the published NBA career-trajectory study.

The study is run **twice, independently, by two researchers**, on two representations of the same players:

```
Researcher A    representation = RAW          unadjusted football statistics
Researcher B    representation = NORMALIZED   context-adjusted football statistics
```

Both execute the identical procedure. The only intended difference is the numeric content of the feature columns. The comparison of the two frozen result sets is hypothesis **H3**.

Each researcher's starting point is **his own 16 canonical POOL files**. Nothing upstream of the POOLs is in scope for this plan.

---

# 2. Governing methodological principle

Decisions are made in a strict order:

1. **If the published paper explicitly specifies it → follow the paper.** This holds even where the public implementation differs.
2. **If the paper is silent and the public implementation clearly resolves it → follow the implementation**, and record the code location.
3. **If paper and implementation conflict → document the discrepancy and follow the paper.** Never silently substitute the code's behaviour for an explicitly published method.
4. **If neither specifies it → make the smallest necessary pre-registered adaptation**, justify it, and label it **C**.

Priority among competing concerns:

1. faithful correspondence with the published methodology;
2. leakage-free statistical validity;
3. transparent, minimal football adaptation;
4. computational convenience — last, and only after the three above are preserved.

**No procedure is shortened, no grid trimmed, no architecture dropped, no fold removed and no analysis omitted for runtime reasons.**

### Provenance labels, used throughout

```
A   directly specified by the published paper
B   resolved from the public implementation where the paper is silent
C   necessary football or project adaptation
```

**The manuscript never attributes a category-C choice to the NBA authors.**

### The five documented paper-versus-code discrepancies

Each is resolved in the paper's favour and disclosed in the manuscript limitations.

| # | The paper says | The code does | We do | §|
|---|---|---|---|---|
| 1 | ANOVA F-test, `F > 0.4` | `abs(Pearson r(feature, ordinal class code)) > 0.4`; `f_classif` is imported in four notebooks but never called | the paper's ANOVA F-test | 9.1 |
| 2 | imbalance handling is a tuned hyperparameter | SMOTE applied once to all of `X_train` outside any CV; an imbalance axis only for LogReg and RF; none for XGBoost; no grid at all for the MLP | the paper — imbalance as a tuned axis, inside the fold, for all four algorithms | 11 |
| 3 | stratified 10-fold CV with an inner validation split for tuning | one global `GridSearchCV(cv=10)` on the whole 80%, no outer loop, consuming a hardcoded feature list | the paper's nested structure | 8.3 |
| 4 | per-class ROC AUC and PR performance | separate binary one-vs-rest models with their own re-splits per class | per-class values from the single multiclass model's probabilities | 14.2 |
| 5 | Friedman/Nemenyi compares **algorithms**; the conclusion nonetheless cites significance while calling H3 partially supported, though no representation-level test is specified | no statistical-test code is exposed | reproduce Friedman/Nemenyi for the algorithm question only; evaluate H3 descriptively; add no inferential H3 test | 19.5 |

---

# 3. NBA correspondence and the football adaptations

| NBA study | This study | Cat. |
|---|---|:-:|
| Rookie season | RS1 | A |
| — | RS1–2, a full and equal horizon, not an appendix | **C** |
| First three seasons | RS1–3 | A |
| First five seasons | RS1–5 | A |
| Rotation Player | Regular | A |
| High-Impact Starter | Elite | A |
| Elite Player | Superstar | A |
| One common feature space | Four position-specific feature spaces | **C** |
| 3 temporal datasets | 16 datasets = 4 positions × 4 horizons | **C** |
| Era-adjusted vs unadjusted representation | NORMALIZED vs RAW representation | A |

## 3.1 Population and continuity — where the correspondence is NOT one-to-one

The season clock, the qualifying rule and the eligibility rule are **structurally different** between the two sports. The differences are stated here so that no football-specific filter can be mistaken for a published NBA criterion.

| Dimension | NBA study | This study | Cat. |
|---|---|---|:-:|
| Season unit | an NBA regular season | a **Research Season (RS)** — a season in which the player met our minutes threshold inside our competition universe | **C** |
| What makes a season count | an NBA season in which the player appeared | **≥ 450 league minutes** in a senior first-team competition inside the 8-competition universe; reserve, B, academy and youth football excluded | **C** |
| Career-length requirement | a career long enough to observe the study's later-career outcome window | **≥ 6 qualifying Research Seasons** inside the universe | **C** |
| Season indexing | NBA seasons are naturally **consecutive in calendar time** | the RS index is the **dense rank of the qualifying calendar year**, so Research Seasons are consecutive in the **index** but **not necessarily in calendar time** | **C** |
| Gap handling | not an issue in the source structure | **calendar gaps are real and are NEVER filled, interpolated or imputed.** A player who drops below 450 minutes, moves outside the universe, or misses a season simply has no Research Season for that year, and the next qualifying year becomes the next RS index | **C** |
| Left truncation | not applicable | the universe begins at **2015/16**, so a player active before then has RS1 observed at our window boundary rather than at their true career start. **Documented, not corrected** — hence the feature name `age_at_first_observed_rs` | **C** |
| Competition scope | one league | **8 competitions in 2 tiers** for inputs; **Top Five only** for the outcome universe | **C** |

**Every row of this table is category C.** The minutes threshold, the six-season eligibility rule, the dense-rank clock, the gap policy, the tiering and the outcome universe are **football-specific decisions made by us**, frozen upstream in `PRE_MODEL_RESEARCH_DESIGN.md`. **None of them is a published NBA criterion, and the manuscript never presents them as one.** Where this plan describes the NBA side of a row above, it describes the *structure* the source design implies, not a quoted eligibility rule; no numeric NBA threshold is asserted anywhere in this study.

What *is* preserved from the source is the **shape** of the design, which is what makes the parallel legitimate: early-career input horizons, a disjoint later-career outcome window, three ordered outcome classes, and a population restricted to players observable long enough for that outcome to exist.

**This table is for transparency only. The frozen population of §4 is not reopened.**

---

# 4. Population, eligibility and the Research-Season clock

Frozen upstream. Recorded here so the study is self-describing.

```
COMPETITION UNIVERSE     8 competitions, 2 tiers, study period 2015/16 - 2025/26
  Tier 1 (Top Five)      Premier League - La Liga - Serie A - Bundesliga - Ligue 1
  Tier 2                 Eredivisie - Primeira Liga - Championship
  input universe          all eight
  outcome universe        Top Five only

QUALIFYING RESEARCH SEASON
  >= 450 league minutes in a senior first-team competition inside the universe
  reserve, B, academy and youth football excluded

ELIGIBILITY              >= 6 qualifying Research Seasons inside the universe

RESEARCH-SEASON CLOCK    RS1 = the player's first qualifying season in the universe.
                         The index is the DENSE RANK of the qualifying calendar year, so
                         Research Seasons are consecutive in the INDEX but not necessarily
                         in calendar time. Calendar gaps are real and are NEVER filled.
                         Left-truncation at 2015/16 is documented, not corrected - hence
                         the feature name age_at_first_observed_rs.
```

## 4.1 Input horizons

Four, all equal in every respect:

```
RS1        the first qualifying season alone
RS1-2      the first two qualifying seasons
RS1-3      the first three qualifying seasons
RS1-5      the first five qualifying seasons
```

**RS1–2 is treated identically to the other three** in feature selection, cross-validation, tuning, final testing, SHAP, misclassification analysis, statistical comparison, tables, figures and interpretation (**C**).

## 4.2 Target window

```
Research Seasons 6-10, or RS6 -> the last available season where fewer than ten exist.
```

**Disjoint from every input horizon by construction:** inputs end at RS5 at the latest, the target begins at RS6. The separation is structural, not enforced by a filter.

## 4.3 Classes

```
final_class in { Regular, Elite, Superstar }
encoded, frozen everywhere    Regular = 0 - Elite = 1 - Superstar = 2

N = 2,101
  Regular     1,653   78.68 %
  Elite         374   17.80 %
  Superstar      74    3.52 %
imbalance ratio    1 : 5.1 : 22.3
```

Every player appears at **all four horizons** with the **same** `final_class`. The four horizon populations are therefore identical in membership and in class composition.

## 4.4 The precise leakage claim

No RS6+ outcome measurement, target-window statistic, target-derived feature, or other future information enters the predictor matrix **X**.

`final_class` is used **only as the supervised response `y`** where methodologically required — stratified splitting, fold construction, ANOVA screening, hyperparameter scoring, model fitting, evaluation. It is **never an input feature** and **never participates in feature construction**.

Three clarifications, because an imprecise claim would be false:

- **Supervised selection and tuning use `y`, and that is not leakage.** ANOVA screening is a supervised test; stratification reads the labels; the tuning score requires `y`; fitting requires `y`. What makes these leakage-free is *which rows'* labels are used: only the rows in the current fit scope — inner-training during tuning, outer-training at refit, the full 80% for the final model. Validation and test labels are never read for any of these purposes.
- **SHAP explains the fitted model from X.** `final_class` is not an explanatory input to any explainer.
- **Leakage would be** future or held-out information entering **X**, or held-out outcomes influencing a training decision. Neither occurs: selection lives inside the fit scope (§9.4), a second test evaluation is structurally detectable (§13.4), and every gate scans its artefacts for test identifiers.

---

# 5. Positions, cohorts and position switching

Four position-specific modeling spaces: **GK, DEF, MID, FWD**. A player's cohort is assigned **per horizon** by dominant minutes, carried in the POOL column `pos_horizon`.

**16 datasets = 4 positions × 4 horizons.** Within one horizon the four position files partition the population exactly:

```
RS1 realized cohort sizes (every horizon totals N = 2,101)
  GK   135      Regular  88   Elite  37   Superstar 10
  DEF  795      Regular 656   Elite 116   Superstar 23
  MID  681      Regular 540   Elite 116   Superstar 25
  FWD  490      Regular 369   Elite 105   Superstar 16
```

## 5.1 Position switching — a property of the design, not a defect

A player may occupy different cohorts at different horizons. This is handled consistently and explicitly at three points:

1. **The split stratifies on the RS1 cohort and is frozen at player level** (§8.1), so the same individuals stay on the same side of the split at every horizon.
2. **Per-position horizon comparisons carry a standing cohort-composition caveat** (§16.2): a position-specific horizon comparison involves changing cohort composition.
3. **The overall horizon comparison carries the strata caveat** (§16.2): the held-out player population is identical across all four horizons, but a player who changes cohort may be evaluated by a different position-specific model at a later horizon. The same individuals are compared; the position/model strata are not necessarily fixed. This is an interpretation caveat and **changes nothing in the metric construction**.

The number of players whose cohort differs from their RS1 cohort is published per horizon and restated beneath every overall H1 table and figure.

---

# 6. The POOL contract

Each researcher holds 16 POOL files, one per `position × horizon`. Every file has three kinds of column.

```
IDENTITY / AUDIT BLOCK    7 / 8 / 9 / 11 columns at RS1 / RS1-2 / RS1-3 / RS1-5
   wyscout_id             player identity. INTEGER, and MAY BE NEGATIVE.
   player                 name string
   pos_horizon            the position cohort for this horizon
   pos_dominant_share     share of horizon minutes in the dominant position
   pos_label_mismatch     flag: upstream artefact position vs pos_horizon
   mv_observed_horizon    derived from mv_end_eur / mv_start_eur
   rs1_calendar_year      calendar year of observed Research Season 1
   rs2_calendar_year      (RS1-2, RS1-3, RS1-5 only)
   rs3_calendar_year      (RS1-3, RS1-5 only)
   rs4_calendar_year      (RS1-5 only)
   rs5_calendar_year      (RS1-5 only)

TARGET                    final_class            the supervised response y

CANDIDATE FEATURES        the MODEL_FEATURE columns defined for that
                          (position, horizon) dataset - the matrix X
                          65 distinct candidate features across all four positions
```

## 6.1 Candidate counts - two different facts, both frozen

These two are routinely confused, so both are stated explicitly and neither substitutes
for the other.

**(a) The per-position candidate POOL** - the union of a position's candidates over its
four horizons, which is also exactly what its widest horizon `RS1_5` carries:

```
GK   30        DEF   40        MID   41        FWD   39
```

**(b) The per-DATASET candidate count** - horizon-specific, and the number that actually
governs the width of `X` for a given `(position, horizon)`:

```
             RS1   RS1_2   RS1_3   RS1_5
GK            21      29      30      30
DEF           30      39      40      40
MID           32      40      41      41
FWD           30      38      39      39
```

**Why they differ, by construction.** Trend features (`trend_*`, `minutes_share_trend_horizon`),
multi-season features (`weakest_season_minutes_share_horizon`) and market-value change
features (`mv_recent_change_horizon`, `mv_vs_prior_peak_horizon`, `tier_direction_horizon`)
**cannot exist at RS1**: a single season has no trend to measure. This is the same fact
the `DEVELOPMENT_TREND` family of §17.4 records as "Form-A change features". The sets are
**monotonically nested** across horizons in all four positions, and each per-dataset set
agrees exactly with `FEATURE_MANIFEST.csv` for that `(position, horizon)`.

Table (b) is the authority for any per-dataset assertion. Table (a) is the authority for
per-position statements such as the family-eligibility counts of §17.4. Both were verified
against the delivered POOLs.

**No audit-block column and no target column is ever a predictor.** No feature is engineered, added, removed or rescaled in this study; the candidate pools are exactly as the POOLs deliver them.

---

# 7. The two representations and the cross-representation invariants

## 7.1 What differs by design

The numeric values of the **candidate feature columns**, and of the market-value-derived audit field. RAW carries unadjusted statistics; NORMALIZED carries context-adjusted statistics.

## 7.2 CROSS_REPRESENTATION_INVARIANTS — exactly three columns

```
wyscout_id      player identity
pos_horizon     the position cohort
final_class     the target
```

**These three, and the player coverage they imply, must be identical in both representations.** They are exactly what the shared random structure consumes, and nothing more:

| Where the invariants matter | Why |
|---|---|
| the train/test split (§8.1) | the stratum is `RS1 pos_horizon` × `final_class`, keyed by `wyscout_id` |
| the outer folds (§8.2) | stratified on `final_class`, keyed by `wyscout_id`, within each dataset |
| the inner validation splits (§8.3) | stratified on `final_class`, keyed by `wyscout_id` |
| the SMOTE neighbourhood plan (§11.1) | derived from realized inner-training `final_class` counts |
| dataset membership | which of the 16 datasets a player belongs to is `pos_horizon` × horizon |
| every paired comparison in H3 (§19) | a matched cell is only matched if it holds the same players with the same labels |

## 7.3 What is NOT required to be identical

The **other nine audit-block columns** — `player`, `pos_dominant_share`, `pos_label_mismatch`, `mv_observed_horizon`, `rs1_calendar_year` … `rs5_calendar_year`. Each must satisfy the same schema. **Byte-equality is not asserted**, for a concrete reason: `mv_observed_horizon` is derived from `mv_end_eur / mv_start_eur`, and market values are in scope for the normalization. The upstream PRE→POOL contract guarantees these columns' presence, order, dtype and semantics — not their invariance under normalization.

**No step of this study reads any of the nine for any shared decision.** They appear in descriptive audit output and in misclassification case files only.

> **The principle.** Cross-representation equality is enforced only on the explicitly frozen fields needed to guarantee the same population, target, cohorts and shared random structure. Representation-dependent feature values and unrelated audit/provenance fields are not forced to match.

## 7.4 What is a result and must never be forced to match

Selected feature sets; best hyperparameters; chosen imbalance arm; best-performing algorithm; every CV metric; every test metric; predictions and probabilities; SHAP values and rankings; misclassification patterns; the H1 and H2 outcomes.

**Differing results are the object of study, never a compatibility failure.**

---

# 8. Experimental design — split, folds, inner validation

## 8.1 The player-level train/test split

```
stratify variable (frozen)  :  RS1 pos_horizon  x  final_class        12 strata
test_size                   :  0.20   (float, not an integer)
random_state                :  42
granularity                 :  PLAYER level, created ONCE
projection                  :  the resulting TRAIN/TEST label is projected onto all four
                               horizons and onto BOTH representations
implementation              :  train_test_split(player_ids, test_size=0.20,
                                 random_state=42, stratify=joint_stratum)
                               joint_stratum = RS1_pos_horizon + "|" + final_class
```

**Why the stratum differs from the source (C).** The source used `stratify=y` in all seven notebooks because it had one population and one modeling space. We fit four position-specific models and the goalkeeper minority class is extremely small, so the joint stratum is required. It preserves approximately stratified class support *inside* the position-specific structure rather than only in aggregate; it protects the very small GK Superstar group from an unlucky allocation; and it keeps the same individuals on the same side of the split at every horizon, which the primary H1 comparison requires.

`test_size=0.20` and `random_state=42` are taken from the source (**B**).

**The realized held-out size and composition are derived from the generated assignment, never asserted in advance.** This plan states no expected held-out N, per-class count or per-position count. Every table and every sentence of prose uses the realized figures.

## 8.2 Outer cross-validation

**Stratified K-fold, K = 10** wherever the realized minority training count permits (**A** — the paper specifies stratified 10-fold). Where it does not, K is reduced **only** to the maximum mathematically valid value for that dataset, and the reduction is documented as a football-specific necessity (**C**). The reduction expected for GK is confirmed from the realized assignment, never assumed. **No observation is ever duplicated to force K = 10.**

```
StratifiedKFold(n_splits=K, shuffle=True, random_state=42)
```

Folds are generated **per dataset**, over that dataset's TRAIN players only, stratified on `final_class`, and persisted by `wyscout_id`.

## 8.3 Inner validation

A **single stratified 80/20 split** of the outer-training portion — not an inner K-fold. The paper's phrasing is singular: *"hyperparameter tuning was conducted using an inner validation split drawn from the training portion."*

```
inner fraction        0.20                                        C
CV inner splits       random_state = 42 + fold_index
final inner split     random_state = 42       (used for the final model, §13)
```

The inner fraction of 0.20 is **C** — neither source specifies it; 20 % mirrors the study's own holdout convention.

## 8.4 Why one shared random structure matters

All four algorithms and both representations read the **same** player-level assignments. This is what makes every algorithm comparison and every representation comparison genuinely **paired** rather than merely similarly randomized. It is also what makes the Friedman blocks of §18 valid.

## 8.5 Disclosed consequence

With up to 1,440 configurations scored on an inner-validation split whose minority support is small, inner selection will be noisy and exact or near ties will be common. This follows directly from applying the paper's structure to a minority class far rarer than the NBA's. It is accepted under the governing hierarchy, disclosed in the limitations, and made **reproducible rather than resolved** by the tie-break rules of §13.2.

---

# 9. Feature selection

## 9.1 ANOVA screening

| Element | Specification | Cat. |
|---|---|:-:|
| Method | one-way ANOVA F-test | **A** |
| Threshold | `F > 0.4`, strict inequality | **A** |
| Implementation | `sklearn.feature_selection.f_classif(X_imputed, y)` — one function, everywhere | **C** |
| Data | only the rows being fitted — inner-train, outer-train, or the full 80 % | **A** |
| Order | median imputation **first**, then `f_classif` on the imputed matrix | **C** |
| Constant feature | zero variance, F undefined → **excluded**, logged `unscoreable_constant` | **C** |
| Feature all-missing in a fit scope | `SimpleImputer(..., keep_empty_features=True)`, so the column is **retained at width** and filled with 0, then excluded by the non-finite-F rule below and logged. The library default would **silently drop the column**, changing the matrix width and breaking feature-name alignment — so the setting is frozen rather than left to the default | **C** |
| Non-finite F | → **excluded**, logged `unscoreable_nonfinite` | **C** |
| p-values | computed and stored, **descriptive only**, never used to select | **C** |
| Primary result | `F > 0.4` is used regardless of how permissive it proves | **A** |
| Sensitivity analysis | any stricter criterion is a separately labelled secondary analysis, never substituted into the primary results, never chosen on test performance | **C** |

**The documented discrepancy, quantified.** The public implementation computes `|Pearson r(feature, ordinal class code)| > 0.4` (`prepareDataset.ipynb` cell 55, `select_high_corr_features`) and never calls `f_classif`. **We follow the paper.** The two rules are far apart: for a 3-class ANOVA, `F > 0.4` corresponds to η² > 0.10 % at DEF-sized n, rising to 0.60 % at GK-sized n, whereas `|r| > 0.4` requires η² ≥ 16 %, i.e. `F > 76.4` (DEF), 63.0 (MID), 47.2 (FWD), 12.6 (GK) — a factor of 31× to 191× in F units. Under the null, `P(F > 0.4) = 0.67`, so the published rule retains about two thirds of pure noise.

**Expected retention is therefore high, and this is anticipated, not a surprise.** The real reduction is expected from correlation pruning — which is also what carried the NBA study from 59 candidates to its reported final set. **Low selectivity is a recorded finding, never a failure, and never a reason to change the threshold** (§22).

## 9.2 Correlation pruning

```
input  : the imputed, ANOVA-retained training features of that fit only
metric : absolute Pearson correlation
rule   : remove one member of a pair only when |r| > 0.90 (strict)
walk   : pairs in DESCENDING |r|; recompute and recheck after each removal;
         terminate when no surviving pair exceeds 0.90

resolution order for each pair:
  1. CONCEPT  - only if the pre-registered table names the pair as two
                representations of essentially the same construct.
                >> THE TABLE IS EMPTY AT FREEZE. <<
  2. ANOVA    - keep the feature with the higher F-score
  3. TIE      - keep the lexicographically earlier column name
log    : dataset, fit-scope, feature A, feature B, r, retained, removed, reason code
```

The paper's instruction to prioritize the more interpretable or aggregate measure (**A**) is honoured by retaining the mechanism. The concept table is **empty** because the candidate pools were already curated for conceptual distinctness upstream, so no indisputable same-construct pair exists a priori. **No broad football assumption is encoded** — not "xG over shots or goals", not "market-value level over market-value trend", and no automatic preference of a level over its own trend. Adding an entry requires re-approval and is logged as an amendment.

The source resolved pairs manually from scatter plots with a hand-written drop list (`features_to_drop`, `prepareDataset.ipynb` cell 60); a deterministic rule is required here because the selector runs inside every fold (**C**).

## 9.3 The selector

```
AnovaCorrSelector.fit(X_rows, y_rows):     # X_rows is ONLY ever inner-train,
                                           # outer-train, or the full 80%
  1. median imputation    SimpleImputer(strategy='median',
                                        keep_empty_features=True).fit(X_rows) -> Ximp
                          medians stored for transform
                          keep_empty_features=True is REQUIRED: the default silently
                          DROPS any column that is all-missing in X_rows, which would
                          change the matrix width and desynchronise the feature names
  2. ANOVA                F, p = f_classif(Ximp, y_rows)
                          retained_1 = { j : F_j > 0.4 and F_j finite }
                          constant / non-finite -> excluded + logged
  3. correlation pruning  as §9.2, on Ximp[:, retained_1]
  4. store                selected_  (names, in original POOL column order)
                          + one decision-log row per removal

AnovaCorrSelector.transform(X):            # applies the STORED medians,
                                           # then subsets to selected_
```

**Imputation scope.** The median is computed **only** over the rows passed to `fit`, and the stored medians are what `transform` applies to validation and test rows. No statistic is ever computed over held-out data.

## 9.4 The reported-set / tuning / final-model boundary

This is the structural core of the leakage argument.

```
REPORTED FEATURE SETS   (reporting and provenance only)
    selector.fit( full 80% training rows )  ->  FINAL_SET[D] + checksum[D]  ->  Table B
    This artefact is NEVER an input to tuning.

OUTER CV
    for each outer fold f:
        selector.fit( outer-training rows of fold f )   <- starts from ALL candidate columns
        inner tuning -> refit on outer-training -> evaluate the outer-validation fold
    AUDIT 07-A: the CV step imports nothing from the reported-set step
                (import-graph and path scan).

FINAL MODEL
    X_cand = ALL candidate MODEL_FEATURE columns          <- NOT Table B
    inner split of the full 80% (the persisted final inner split)
    tune over the full grid x both imbalance arms, selection fitted on inner-train only
    final_pipe = build(final_cfg).fit( full 80% )         <- the selector refits HERE
    AUDIT 09-A (hard, 64 checks):
        final_pipe.named_steps['select'].selected_  ==  FINAL_SET[D]
        sha256(sorted(selected_))                   ==  checksum[D]
    then evaluate ONCE on the sealed test set
```

AUDIT 09-A is the structural proof that Table B is the feature set the final model actually used, **without Table B having influenced tuning**. It must pass for all 64 cells; any mismatch is a stop condition.

**Consequence stated in the manuscript.** Because CV re-selects per fold, the CV figures estimate the performance of **the whole pipeline including selection** — the leakage-free quantity — and not of the specific final feature set. §9.5 is the honest bridge between the two.

## 9.5 Feature-selection stability reporting

Per dataset and per candidate feature: the number and fraction of outer folds in which it survived ANOVA, survived correlation pruning and was finally retained, plus its mean F-score and mean rank across folds.

**Diagnostic only.** It creates no selection rule, no threshold and no feature set. The paper-reported set remains the selector fitted on the complete 80 % training partition. The table answers one question: was that reported set consistently selected across folds, or is it fold-sensitive?

---

# 10. Preprocessing order per algorithm

Resolved from the source: the public code applies `smote.fit_resample(X_train, y_train)` on the raw matrix and fits `StandardScaler` **afterwards** inside the pipeline (`logisticRegression.ipynb` cell 9; `nnet.ipynb` cell 11). Order is **SMOTE then scale** (**B**).

| Algorithm | SMOTE arm | Weighting arm |
|---|---|---|
| **LogReg** | `impute → select → SMOTE → scale → LogisticRegression()` | `impute → select → scale → LogisticRegression(class_weight='balanced')` |
| **RF** | `impute → select → SMOTE → RandomForestClassifier()` | `impute → select → RandomForestClassifier(class_weight='balanced')` |
| **XGB** | `impute → select → SMOTE → XGBClassifier()` | `impute → select → XGBClassifier()` + `sample_weight` |
| **MLP** | `impute → select → SMOTE → scale → KerasClassifier()` | `impute → select → scale → KerasClassifier()` + `class_weight` |

All eight are `imblearn.Pipeline` objects, which apply resampling **during `fit` only** and never during `transform` or `predict`. Every step — imputer, selector, scaler, SMOTE — is fitted solely on the rows passed to `fit`, so the structure is **structurally incapable** of touching inner-validation, outer-validation or test rows. This is proved by mutation test, not asserted.

Tree-based models are **not scaled** (**B** — the source does not scale them).

*Caveat recorded in the limitations, not corrected:* SMOTE is distance-based, so interpolating before scaling lets high-variance features dominate neighbour selection. The order is the source's, it is identical across both representations, and it therefore does not affect the H3 comparison.

---

# 11. Class imbalance

Two arms only, as published (**A**): **SMOTE** and **inverse class-frequency weighting**. There is **no third `none` arm** in the primary experiment. The choice is part of inner model selection, as the paper states (**A**).

## 11.1 SMOTE

```
imblearn.over_sampling.SMOTE(random_state=42, k_neighbors=k_D)
```

`k_neighbors` is **5** where valid (**A/B** — the source uses `SMOTE(random_state=42)`, i.e. the default 5), and reduced **only** where the realized inner-training minority count makes 5 mathematically impossible (**C**). Every reduction is recorded per dataset. **No observation is ever duplicated to make the default settings work.**

SMOTE operates only on the rows passed to `fit` — inner-training during tuning, outer-training at refit, the full 80 % for the final model. It never sees inner validation, outer validation or the test set.

## 11.2 Inverse-frequency weighting

```
weight_c = n_fit / (3 * n_c_fit)
```

`n_fit` is the number of rows in the current fit; `n_c_fit` is the count of class `c` among them. This is exactly the scikit-learn `"balanced"` convention. **Recomputed at every fit** — never once from the complete dataset.

| Algorithm | Mechanism | Equivalence |
|---|---|---|
| LogReg | `class_weight='balanced'` on the estimator | exact |
| RF | `class_weight='balanced'` on the estimator | exact |
| XGB | `sample_weight = compute_sample_weight('balanced', y_fit)` | exact — per-row expansion of the same weights |
| MLP | `class_weight='balanced'` on the `KerasClassifier` constructor | exact |

All four are the identical weighting of the same loss; only the API differs.

## 11.3 The frozen fit-weight routing

Three of the four arms are **dynamic by construction** — the estimator itself recomputes the weights from the `y` it is handed. Only XGBoost needs a parameter injected, because `XGBClassifier` has no `class_weight`. Resolved against the pinned library sources, not assumed:

| Arm | Mechanism | Verified against |
|---|---|---|
| LogReg weighting | `class_weight='balanced'` set on the estimator; sklearn recomputes per fit | sklearn 1.8.0 |
| RF weighting | `class_weight='balanced'` set on the estimator; sklearn recomputes per fit | sklearn 1.8.0 |
| **MLP weighting** | `class_weight='balanced'` on the **`KerasClassifier` constructor**, *not* passed to `fit`. SciKeras removes `class_weight` from its fit kwargs and re-processes it internally as `sample_weight *= compute_sample_weight(class_weight=self.class_weight, y=y)` on the `y` of that fit | `scikeras/wrappers.py` — the `_fit_kwargs` property and `KerasClassifier.fit` |
| **XGB weighting** | explicit routing: `pipe.fit(X_fit, y_fit, model__sample_weight=compute_sample_weight('balanced', y_fit))` | legacy `step__param` routing confirmed on sklearn 1.8.0 with `enable_metadata_routing=False` (the default), and documented in `imblearn.pipeline.Pipeline.fit` |
| any SMOTE arm | **no class or sample weights at all** | — |

**One fit entry point, used everywhere:**

```
def fit_pipeline(pipe, X_fit, y_fit, cfg):
    # The ONE fit entry point. Never call pipe.fit(...) directly anywhere.

    if cfg.imbalance == 'smote':
        return pipe.fit(X_fit, y_fit)                     # no weights, ever

    if cfg.algorithm == 'XGB':
        w = compute_sample_weight('balanced', y_fit)      # from THIS fit subset only
        return pipe.fit(X_fit, y_fit, model__sample_weight=w)

    # LogReg / RF / MLP: 'balanced' is already set on the estimator and the library
    # recomputes it from the y it receives, so no routing is required.
    return pipe.fit(X_fit, y_fit)
```

Used identically at all **three** fit scopes — inner-training during tuning, complete outer-training when refitting a fold winner, and the complete 80 % when fitting the final model. `y_fit` is always the labels of exactly those rows.

**Why the XGB route is safe inside a pipeline.** `model__sample_weight` carries one weight per row of `X_fit`. A resampler would change the row count and break that alignment — which cannot happen, because the weighting arm contains no SMOTE step and the two arms are mutually exclusive. This invariant is tested explicitly.

---

# 12. Models, grids and fixed defaults

Exactly the four families reported in the paper (**A**). **KNN is excluded** — `knn.ipynb` exists in the public repository but no KNN appears in the paper. No model family is added.

## 12.1 Logistic Regression — 8 configurations

**Grid**

| Parameter | Values | Cat. |
|---|---|:-:|
| `C` | `0.01, 0.1, 1, 10` | **A+B** — paper interval [0.01, 10]; discrete values from code |
| imbalance | SMOTE \| `class_weight='balanced'` | **A** |

**Fixed defaults**

| Parameter | Value | Cat. |
|---|---|:-:|
| `penalty` | `'l2'` | **B** |
| `solver` | `'lbfgs'` | **B** |
| `max_iter` | `1000` | **B** |
| multinomial form | implicit | **C** — the source's `multi_class='multinomial'` was removed from scikit-learn; the remaining lbfgs behaviour is verified multinomial (`predict_proba` equals `softmax(decision_function)` exactly), so omission is behaviour-preserving |
| `random_state` | `42` | **B** |
| `fit_intercept`, `tol` | library defaults | **B** |
| scaling | `StandardScaler` inside the pipeline | **B** |

## 12.2 Random Forest — 1,440 configurations

**Grid**

| Parameter | Values | Cat. |
|---|---|:-:|
| `n_estimators` | `100, 200, 300, 400, 500` | **A+B** — paper "100 to 500" |
| `max_depth` | `None, 10, 20, 50` | **A** |
| `min_samples_split` | `2, 5, 10` | **A** |
| `min_samples_leaf` | `1, 2, 5` | **A** |
| `max_leaf_nodes` | `10, 20, 25, 30` | **A+B** — paper "10 to 30" |
| imbalance | SMOTE \| `class_weight='balanced'` | **A** |

`max_features` is **not a grid axis**: it appears in the public code but is **not listed in the paper's experimental hyperparameter grid**, and the paper governs (**A**).

**Fixed defaults**

| Parameter | Value | Cat. |
|---|---|:-:|
| `criterion` | `'gini'` | **B** — library default; the source passes nothing |
| `bootstrap` | `True` | **B** |
| `max_features` | `'sqrt'` (library default) | **B** |
| `random_state` | `42` | **B** |
| `n_jobs` | `-1` | **C** — performance only, no effect on results |
| scaling | none | **B** |

## 12.3 XGBoost — 480 configurations

**Grid**

| Parameter | Values | Cat. |
|---|---|:-:|
| `n_estimators` | `100, 200, 300, 400, 500` | **A+B** — paper "100 to 500" |
| `learning_rate` | `0.01, 0.1, 0.3, 0.4` | **A+B** — paper interval [0.01, 0.4] |
| `max_depth` | `3, 4, 5, 6` | **A** |
| `subsample` | `0.8, 0.9, 1.0` | **A** |
| imbalance | SMOTE \| balanced `sample_weight` | **A** |

**Fixed defaults**

| Parameter | Value | Cat. |
|---|---|:-:|
| `eval_metric` | `'mlogloss'` | **B** |
| `random_state` | `42` | **B** |
| `n_jobs` | `-1` | **C** |
| `objective` | **not set** — the library infers `multi:softprob` | **B** — as the source relied on |
| `num_class` | **not set** — the library infers `3` | **B** |
| `tree_method` | **not set** — the pinned version's default/auto behaviour is used, exactly as in the source. The resolved behaviour is **recorded, not overridden**: every run persists `booster.save_config()` verbatim, which carries `tree_method`, `updater` and `objective` as the library resolved them on this platform | **B** |
| `use_label_encoder` | **omitted** — the argument no longer exists in XGBoost 3.x and was a no-op; omission is behaviour-preserving | **C** |
| scaling | none | **B** |

**No other source argument is omitted.** The only permissible omissions are obsolete arguments that no longer exist and are behaviour-preserving to remove.

## 12.4 Multilayer Perceptron — 72 configurations

Keras / SciKeras / TensorFlow, chosen to match the source implementation family and because it is the only route that supports class weighting for an MLP (**B**).

**Grid**

| Parameter | Values | Cat. |
|---|---|:-:|
| `hidden_layers` | `[64]`, `[128]`, `[300]`, `[128, 64]`, `[300, 128]`, `[300, 128, 64]` | **A** |
| `activation` | `relu`, `tanh` | **A** |
| `batch_size` | `16`, `32`, `64` | **A** |
| imbalance | SMOTE \| Keras `class_weight` | **A** |

**No architecture dropped, no batch size fixed, no reduction for runtime.**

**Fixed architecture and defaults**, from `create_model` in `nnet.ipynb`:

| Element | Value | Cat. |
|---|---|:-:|
| Model type | `Sequential` | **B** |
| First layer | `Dense(hidden_layers[0], input_dim=n_features, activation=activation)` | **B** |
| Further layers | `Dense(units, activation=activation)` for each subsequent entry | **B** |
| Output layer | `Dense(3, activation='softmax')` | **B** |
| Loss | `'sparse_categorical_crossentropy'` | **B** |
| Optimizer | `'adam'` passed as a **string**, so Keras defaults apply: `learning_rate=0.001`, `beta_1=0.9`, `beta_2=0.999`, `epsilon=1e-7`. `Adam` is imported in the source but **never instantiated** | **B** |
| Compile metric | `['accuracy']` — monitoring only, never a selection metric | **B** |
| Dropout | **none** | **B** — verified absent |
| Kernel / bias regularization | **none** | **B** — verified absent |
| Initialization | Keras `Dense` defaults — `glorot_uniform` kernel, `zeros` bias | **B** |
| `epochs` | `100` | **A+B** |
| Early stopping / callbacks | **none** | **A+B** — verified absent |
| `verbose` | `0` | **B** |
| scaling | `StandardScaler` inside the pipeline | **B** |
| Seeding | `PYTHONHASHSEED=42`, `random.seed(42)`, `np.random.seed(42)`, `tf.keras.utils.set_random_seed(42)` before each fit; `tf.config.experimental.enable_op_determinism()` attempted with its success recorded; the TensorFlow intra-op / inter-op thread values recorded and held constant within that researcher's run — no required value and no cross-researcher match (§21.2); CPU-only | **C** |

Residual nondeterminism, if any, is **measured once** — the same configuration fitted twice on the same fold, delta recorded — and **reported rather than assumed away**.

## 12.5 Total grid size

```
LogReg   8  +  RF 1,440  +  XGBoost 480  +  MLP 72  =  2,000 configurations
                                  per dataset, per tuning event
```

---

# 13. Tuning, tie-breaks, final fitting and the sealed test

## 13.1 The tuning criterion — one, for everything

**Macro ROC AUC, One-vs-Rest.** Identical for all four algorithms, all 16 datasets, every fold and both representations. **Category C.**

Rationale: ROC AUC is a primary metric in the paper; the paper reports multiclass ROC AUC using OvR; macro averaging weights all three career classes equally; it avoids optimizing different algorithms against different objectives; and it is less threshold-sensitive than F1 under severe imbalance.

*Why this cannot be lifted from the source:* the public code uses **three different answers** — `scoring='roc_auc_ovo'` for LogReg and KNN, `scoring='f1_macro'` for RF and XGBoost, and no grid search at all for the MLP. Tuning competing algorithms against different objectives would invalidate the algorithm comparison, so a single pre-registered criterion is required. It is labelled **C** and the manuscript never implies the NBA authors used one common criterion.

**This is the tuning objective only, not the evaluation hierarchy** (§14).

## 13.2 Tie-breaks

Applied **only** to exact ties in the inner-validation score. **Never** informed by outer-validation or test behaviour.

| Algorithm | Priority after an exact tie |
|---|---|
| **LogReg** | 1. smaller `C` (stronger regularization) → 2. fixed grid order |
| **RF** | 1. fewer `n_estimators` → 2. smaller `max_leaf_nodes` → 3. shallower `max_depth` (`None` ranks last, as deepest) → 4. larger `min_samples_leaf` → 5. larger `min_samples_split` → 6. fixed grid order |
| **XGB** | 1. fewer `n_estimators` → 2. shallower `max_depth` → 3. fixed grid order for `learning_rate` and `subsample` — **no defensible complexity ordering exists for these two and none is invented** |
| **MLP** | 1. fewer total hidden units (`[64] < [128] < [128,64] < [300] < [300,128] < [300,128,64]`) → 2. fewer layers → 3. fixed grid order for `activation` and `batch_size` — **no defensible ordering, none invented** |
| **Imbalance arm** | no defensible ordering; fixed order, SMOTE before weighting — documented as arbitrary-but-frozen |

The fixed grid order is the literal iteration order of the grids as written in §12, which is deterministic.

## 13.3 Final model fitting

For each dataset and each algorithm: tune over the identical full grid × both arms on the **final inner split** of the 80 %, starting from **all candidate features** — never from the reported feature set; refit the winner on **all** training rows; then predict the sealed test set **exactly once**. AUDIT 09-A must pass before the test set is touched (§9.4).

## 13.4 The write-once evaluation log

One appended row per `(dataset, algorithm)` test evaluation, timestamped and hashed. **A second row for the same cell is an audit failure.** This makes a second test evaluation structurally detectable.

## 13.5 "Best algorithm"

All four algorithms are reported for every cell; none is dropped. Hyperparameters and imbalance treatment are selected **only** from training and inner-validation data. Test results may be used **descriptively** to compare algorithms in the Results section. Where the manuscript uses the phrase "best-performing model", it is defined as **a post-hoc descriptive label applied to the already-frozen test results**, not a further model-selection step. **No model is retrained, altered, re-tuned or re-evaluated after any test metric has been seen.**

---

# 14. Metric hierarchy and definitions

## 14.1 The hierarchy

The paper states that ROC AUC and PR AUC were the metrics selected for evaluating and comparing the algorithms. That structure is preserved, and kept **separate** from the tuning objective.

**Co-primary predictive-performance metrics** (**A**) — used for **algorithm comparison** and for the performance-based hypotheses **H1 and H3**:

```
Macro ROC AUC (OvR)
Macro Average Precision (AP)
```

**H2 is not evaluated from these.** It rests solely on the frozen SHAP evidence package of §17.

For an overall cross-position result these become their position-stratified forms (§14.3):

```
position-stratified Macro ROC AUC
position-stratified Macro AP, always with its prevalence baseline
```

**Secondary metrics** — always computed and reported, never hypothesis-primary:

```
Macro F1 - Precision - Recall - class-specific values of all metrics
Accuracy  (descriptive only, never a comparison criterion)
```

**The separation, stated once:**

```
TUNING OBJECTIVE      Macro ROC AUC (OvR)  -- one criterion, all algorithms   (C)
EVALUATION EVIDENCE   Macro ROC AUC  AND  Macro AP  -- co-primary, for
                      algorithm comparison and for H1 / H3 only               (A)
```

A single tuning criterion keeps model selection comparable across algorithms, while the performance-based evidence rests on both metrics the paper named as primary.

**No evaluation metric's status may change after any result is seen. Neither co-primary metric may be dropped, demoted or substituted.**

**PR terminology, frozen.** Precision-recall performance is operationalised throughout as **Average Precision (AP)**, computed with `sklearn.metrics.average_precision_score`, **matching the source implementation** (`utils.py` calls `average_precision_score(y_test, y_pred_proba, average="macro")`). Where the paper says "PR AUC", our operational quantity is AP. This plan makes **no claim** that AP and a numerically integrated area under a precision-recall curve are identical estimators; they are related summaries of the same curve and we report the one the source computes.

## 14.2 Single-model metrics

Applies wherever **one** model produced every probability in the evaluation set — every per-cell result and every per-position result.

```
CLASS ORDER (frozen everywhere)   Regular = 0, Elite = 1, Superstar = 2
MACRO                             the unweighted arithmetic mean over exactly those three

Precision / Recall / F1     sklearn.metrics.precision_recall_fscore_support(
                              y_true, y_pred, labels=[0,1,2],
                              average=None | 'macro', zero_division=0)
                            per-class support printed beside every per-class value

ROC AUC                     sklearn.metrics.roc_auc_score(
                              y_true, y_proba, multi_class='ovr',
                              average=None | 'macro', labels=[0,1,2])
                            y_proba comes from the SINGLE multiclass model

Average Precision (AP)      sklearn.metrics.average_precision_score(
                              label_binarize(y_true, classes=[0,1,2]),
                              y_proba, average=None | 'macro')

Accuracy                    recorded, descriptive only, never a selection metric
Confusion matrix            confusion_matrix(y_true, y_pred, labels=[0,1,2])
```

ROC AUC uses the documented One-vs-Rest convention (**A+B** — the paper states OvR; `utils.py` calls `roc_auc_score(..., multi_class='ovr', average="macro")`).

**Per-class AUCs come from the single multiclass model's probabilities.** No separate binary models are fitted and no new splits are created to obtain them (**C**).

**Undefined values.** `zero_division=0` for Precision, Recall and F1. A metric that is mathematically undefined for a fold — for instance per-class AP where that class has no positives in the evaluation set — is recorded as `NaN`, counted in an undefined-metric register, excluded from the mean **with the effective n printed beside it**, and footnoted in the table. **No fold is ever silently dropped.**

## 14.3 Cross-position metrics — the two-route split

An overall horizon result spans four **independently fitted** position models. Their probability scales are not guaranteed to be comparable, and this study adds **no calibration step**, because calibration is absent from the NBA study. Therefore the metrics split into two routes (**C**).

### Route 1 — pooled hard-label metrics

Predicted labels are categorical, so pooling them compares no scores across models. Computed exactly as in §14.2 on the concatenated held-out player set:

```
Precision, Recall, F1   per class and macro, zero_division=0
Accuracy                descriptive only
Confusion matrix        labels=[0,1,2]
```

These are labelled **"pooled"** in every output.

### Route 2 — position-stratified ROC AUC

For class `c` (One-vs-Rest) and position `p`, using **only** position `p`'s own model probabilities on position `p`'s held-out rows:

```
n_pos(p,c) = held-out players in p whose true class is c
n_neg(p,c) = held-out players in p whose true class is not c
AUC(p,c)   = roc_auc_score( 1[y==c] , proba_p[:, c] )     # within p ONLY
w(p,c)     = n_pos(p,c) * n_neg(p,c)                      # comparable pairs in p

                     SUM_p  w(p,c) * AUC(p,c)
AUC_strat(c)  =     --------------------------       over positions with w(p,c) > 0
                        SUM_p  w(p,c)

Macro_ROC_AUC_strat = ( AUC_strat(Regular) + AUC_strat(Elite)
                        + AUC_strat(Superstar) ) / 3
```

**Why this weighting.** By the Mann-Whitney identity, `w(p,c) * AUC(p,c)` is the number of concordant positive-negative pairs inside position `p`. The weighted mean is therefore exactly

```
total concordant pairs across positions / total comparable pairs across positions
```

where a pair is comparable **only if both members come from the same position cohort**. The quantity has a precise reading: *the probability that a randomly chosen player of class `c` is ranked above a randomly chosen player not of class `c`, given that both are drawn from the same position cohort.* **No GK probability is ever compared with a FWD probability.** This is the standard stratified concordance estimator; it introduces no model, no calibration and no tuning.

A position with `w(p,c) = 0` is excluded from that class's aggregation and the exclusion is recorded.

### Route 3 — position-stratified average precision

AP has no pair decomposition, so it is weighted by the quantity it averages over — the positives:

```
AP(p,c)  = average_precision_score( 1[y==c] , proba_p[:, c] )   # within p ONLY

                    SUM_p  n_pos(p,c) * AP(p,c)
AP_strat(c)  =     -----------------------------      over positions with
                       SUM_p  n_pos(p,c)               n_pos(p,c) >= 1 and n_neg(p,c) >= 1

Macro_AP_strat = ( AP_strat(Regular) + AP_strat(Elite) + AP_strat(Superstar) ) / 3
```

Reported as **"position-stratified average precision"** and **never** as a pooled AP or a pooled PR AUC.

**Mandatory accompanying baseline.** AP's no-skill baseline is the class prevalence, which differs by position. Every `AP_strat(c)` is therefore reported beside its matching positives-weighted mean prevalence:

```
                         SUM_p  n_pos(p,c) * [ n_pos(p,c) / N(p) ]
baseline_strat(c)  =    -------------------------------------------
                                SUM_p  n_pos(p,c)
```

so the reader always sees the lift over no-skill rather than a bare number. The per-position `AP(p,c)`, `n_pos(p,c)`, `n_neg(p,c)` and prevalence are always published so any other aggregation can be recomputed from the record.

**Optional derived quantity.** `lift_strat(c) = AP_strat(c) / baseline_strat(c)` may be reported as a descriptive aid. It is **not** a primary metric, is never used for tuning, ranking, hypothesis verdicts or the H3 comparison, and never replaces `AP_strat(c)` and `baseline_strat(c)`, both of which are always shown.

### Scope

Routes 1–3 govern every **overall horizon** result, the H1 metrics (§16) and the H3 co-primary metrics (§19). Per-cell and per-position results use §14.2 unchanged.

---

# 15. Hypotheses

**H1 — predictive performance improves as more early-career information becomes available.** Directional. Sequence RS1 → RS1–2 → RS1–3 → RS1–5. Evidence: **both co-primary metrics** in their overall position-stratified forms. Interpretation pre-specified in §16.3. **Monotonicity is a descriptive result to observe, never an assumption or a selection rule.**

**H2 — advanced professional indicators, and information describing the player’s development across the observed window, provide substantial explanatory value relative to traditional/basic professional statistics.** Evaluated **through SHAP only** (§17), paralleling the paper’s treatment of PER and WS. **There is no advanced-feature ablation experiment.** Feature families are frozen **before any SHAP value is computed**. H2 has **two components** — **A**, advanced-current information, and **D**, development across the observed window — which are evidenced separately and then read together.

> **Amendment 2026-10-11 (see §26).** This restores the formulation frozen upstream in `PRE_MODEL_RESEARCH_DESIGN.md` §6. The wording in force until 2026-10-11 was the narrower *"advanced professional indicators carry substantial explanatory value relative to traditional output statistics"*, which dropped the developmental half of the already-frozen input-side hypothesis. That narrowing was never recorded as an intentional scope change. **This is a restoration of the earlier research question, not a new post-result hypothesis.** Interpretation pre-specified in §17.6.

**H3 — the context-adjusted representation *improves* predictive performance relative to the unadjusted representation.** Directional, matching the paper's own directional H3. Evidence: **both co-primary metrics**, matched across representations. Evaluated only after both result sets are frozen. Interpretation pre-specified in §19.4.

**No evaluation metric's status may change after any result is seen.** H1 and H3 are interpreted from both co-primary metrics together, H2 from its own frozen SHAP package, and all three from the full pre-specified evidence rather than from a single number.

---

# 16. H1 — the horizon analysis

## 16.1 The overall horizon result

At each horizon the four position cohorts partition the whole population, and the split is player-level, so the four position test sets partition the held-out set exactly.

```
for horizon H in {RS1, RS1-2, RS1-3, RS1-5}:
    for algorithm M in {LogReg, RF, XGBoost, MLP}:

        parts  = [ test predictions of (GK,H,M), (DEF,H,M), (MID,H,M), (FWD,H,M) ]
        pooled = concat(parts)

        ASSERT 10-A   pooled wyscout_id is unique
        ASSERT 10-B   set(pooled wyscout_id) == the TEST id set
        ASSERT 10-C   len(pooled) == the number of unique TEST player ids
        ASSERT 10-D   pooled class totals == the TEST class totals

        # route 1: hard labels, pooled directly
        pooled Precision / Recall / F1 per class and macro, accuracy, confusion matrix

        # route 2 and 3: probabilities, position-stratified
        for p in {GK, DEF, MID, FWD}:
            for c in {Regular, Elite, Superstar}:
                AUC(p,c), AP(p,c), n_pos(p,c), n_neg(p,c), prevalence(p,c)
                    computed on part p ALONE, from part p's own model probabilities
        AUC_strat(c), AP_strat(c), baseline_strat(c)     then macro over the 3 classes
```

Each player is scored by the model of **their own position cohort at that horizon**. **Predictions are never mixed across algorithms** — an overall result for an algorithm uses only that algorithm's four position models. **Probabilities are never ranked across positions**, which is the whole point of routes 2 and 3.

**The held-out N and its class composition are read from the generated split assignment; this plan states no expected value.**

These overall results are the closest direct analogue to the paper's one-, three- and five-season results, and are the **primary evidence for H1**.

## 16.2 Reporting levels

- **Co-primary** — the overall **position-stratified Macro ROC AUC** and the overall **position-stratified Macro AP with its prevalence baseline**, at RS1 → RS1–2 → RS1–3 → RS1–5, per algorithm. Both are reported for every contrast; neither is the single headline. Because the split is player-level and every player appears at every horizon, **the same individuals are compared across all four horizons.**
- **Secondary** — the pooled Macro F1; Precision and Recall; per-class values of all metrics; accuracy descriptively; and the position-specific results.
- **Position-specific detail** — the same horizon progression separately for GK, DEF, MID and FWD, computed under §14.2 because each is a single-model result. This remains the detailed football analysis.
- **Standing caveat on every per-position panel:** players whose position cohort changes between horizons mean that position-specific horizon comparisons involve **changing cohort composition**, whereas the overall player-level comparison retains the same individuals.
- **Standing caveat on the overall horizon comparison:** the held-out player population is **identical across all four horizons**, but a player who changes position cohort may be **evaluated by a different position-specific model** at a later horizon. The overall comparison therefore uses the **same held-out individuals**, while the **position/model strata are not necessarily fixed across horizons**. This is an interpretation caveat and **changes nothing in the metric construction** — the §14.3 aggregation is computed per horizon from whatever cohort each player occupies at that horizon, which is exactly the frozen design. The per-horizon cohort-change count is published and restated beneath every overall H1 table and figure.

## 16.3 The frozen H1 interpretation rule

H1 is directional: performance is expected to improve as the observation horizon lengthens. Interpretation is **descriptive**, as in the NBA study, and introduces **no significance test and no numerical threshold**.

**Always reported, for BOTH co-primary metrics:**

1. Δ from RS1 to **RS1–2**, per algorithm.
2. Δ from RS1 to **RS1–3**, per algorithm.
3. Δ from RS1 to **RS1–5**, per algorithm.
4. The **direction** of each of those three contrasts, per algorithm.
5. **Monotonicity** across the intermediate horizons — a descriptive observation only, never required.
6. **Any disagreement between ROC AUC and AP** — stated explicitly wherever the two co-primary metrics point in different directions, for a given algorithm or horizon.
7. The same items for the secondary metrics, so a divergence is visible rather than hidden.
8. The **strata caveat** of §16.2 restated with every overall H1 table and figure.

**Interpretation language, pre-specified:**

```
consistent evidence supporting H1   both co-primary metrics show a broadly consistent
                                    improvement at later horizons across the algorithms

mixed evidence                      the two co-primary metrics materially disagree,
                                    or the algorithms materially disagree

no evidence supporting H1           the expected directional improvement is not observed
```

This is descriptive hypothesis interpretation, exactly as the NBA study performed it — not a new statistical rule. **Every underlying value, delta and direction is published**, so the verbal conclusion cannot conceal contrary evidence.

**Neither co-primary metric is dropped or substituted after results are seen.** ROC AUC does not replace AP and AP does not replace ROC AUC; where they disagree, the disagreement is the finding.

---

# 17. SHAP and H2

H2 is evaluated through SHAP, paralleling the paper's treatment of PER and WS. **There is no advanced-feature ablation experiment** (**A**). The question is not whether performance drops when advanced features are removed, but whether advanced professional indicators emerge as consistently important signals in the trained models.

## 17.1 Input contract

The primary analysis explains the **final estimator in its actual final selected feature space** — not the complete pipeline, and not a pre-transformed matrix fed to a pipeline callable.

```
for each final RF / XGB / MLP model of dataset D:

  1. take the RAW candidate matrices  X_train_cand (the full 80%)  and  X_test_cand

  2. pass both through the ALREADY-FITTED deterministic preprocessing steps of that
     final pipeline, in pipeline order, SKIPPING the resampler:

         imputer  ->  selector  ->  scaler (LogReg/MLP arms only; absent for RF/XGB)

     SMOTE is NEVER applied at transform time.
     In a SMOTE arm the scaler is the one fitted on resampled data, applied to raw rows,
     which is exactly the pipeline's own predict-time behaviour.

  3. obtain  X_train_finalspace  and  X_test_finalspace  as DataFrames whose columns are
     the explicit final feature names in the selector's output order

  4. AUDIT 13-A (hard):  list(X_train_finalspace.columns)
                      == list(X_test_finalspace.columns)
                      == FINAL_SET[D]            (and the reported-set checksum matches)
     No ranking, table or figure may be produced before this passes.

  5. explainer   = shap.Explainer(final_estimator.predict_proba, X_train_finalspace)
     shap_values = explainer(X_test_finalspace)
```

`final_estimator` is the fitted classifier itself (`final_pipe.named_steps['model']`), so every SHAP value corresponds to a feature the classifier actually consumed and **nothing is preprocessed twice**.

## 17.2 Specification

| Aspect | Specification | Cat. |
|---|---|:-:|
| Models | RF, XGBoost, MLP — **48 instances** (3 × 4 positions × 4 horizons). **Logistic Regression excluded** from the primary SHAP comparison. | **A** |
| Explainer | `shap.Explainer` on the estimator's `predict_proba` — the model-agnostic auto-explainer. **Not `TreeExplainer`**, even for RF and XGBoost. | **B** — `utils.py` line 88; no `TreeExplainer` appears anywhere in the source |
| Background | the full 80 % training rows in final feature space. SHAP's `Independent` masker subsamples to **100 rows** (`max_samples=100`, verified in `shap/maskers/_tabular.py`), which is also what the source received. | **B** |
| Explained | the held-out test rows in final feature space | **B** |
| Per-class values | preserved: `np.mean(np.abs(values), axis=0)` → shape (features × 3) | **A+B** |
| Global ranking | **the sum of the three class-specific mean-absolute SHAP values** — rank-equivalent to their mean, applied uniformly to all three model families | **C** — the source's two notebooks disagree: `utils.py` sorts by the class columns, `nnet.ipynb` by the cross-class sum |
| Figures | stacked horizontal bar, **Top-3** per dataset × algorithm → Figure set F, panelled by position across the four horizons | **A+B** |
| Prohibitions | SHAP never informs feature selection or model selection. The explainer and background size are **not** changed for speed. If computational failure is demonstrated, the evidence is reported and **one** replacement rule is approved for **both** representations before either changes. | **A** |

## 17.3 Rank construction, within a cell

A **cell** is one `(position, horizon, algorithm)` triple — 48 of them. Within a cell, every feature of that cell's final selected set receives:

```
importance   = sum over the 3 classes of mean|SHAP|
rank         = 1 for the largest importance, ascending
n_cell       = number of selected features in that cell
percentile   = 1 - (rank - 1) / (n_cell - 1)      in [0, 1]; 1.0 = most important
               ( defined as 1.0 when n_cell == 1 )
```

The **rank percentile** exists because cells differ in width: rank 3 of 12 and rank 3 of 30 are not the same statement. **All cross-cell aggregation uses the percentile, never the raw rank.**

Ties in importance are broken by the feature's own cross-class sum at full precision, then lexicographically by column name.

**Top-3** per cell feeds the figures; **Top-5** per cell feeds the ranking tables.

## 17.4 The frozen feature-family map

Created **before any SHAP value is computed**, so that no feature can be classified after its rank is known. It assigns each of the **65 distinct candidate features** exactly one conceptual family, validated against the 16 POOL headers — no unmapped feature, no map entry that is not a candidate.

**Taxonomy version 2 (amended 2026-10-11, §26).** Exactly **two professional-statistics families** — basic/traditional and advanced — plus development as the separate temporal component and three non-professional information families. **Six families over the same 65 candidates.**

| Family | n | Definition | NBA analogue |
|---|---:|---|---|
| `TRADITIONAL_OUTPUT` (basic) | **22** | direct output, volume or count-rate statistics | PTS, FG, TRB, AST, TOV |
| `ADVANCED_PERFORMANCE` | **17** | derived, quality, expected, adjusted, possession-adjusted, success-rate or outcome-over-expectation measures | PER, WS, BPM, VORP, FG%, FT% |
| `DEVELOPMENT_TREND` | 13 | Form-A change features | no analogue (**C**) |
| `CONTEXT_EXPOSURE` | 6 | participation, tier and availability context | GS, MP |
| `MARKET_VALUATION` | 5 | market value and transfer history | no analogue (**C**) |
| `PHYSICAL_DEMOGRAPHIC` | 2 | age and height | physical characteristics |

**There is no separate `EFFICIENCY_RATE` family in the current taxonomy.** Its 11 success-rate members are advanced professional information and sit inside `ADVANCED_PERFORMANCE`. **No feature was added, dropped or re-valued** — the 65 candidates and every SHAP value are bit-for-bit unchanged; only the family label of those 11 features moved. Version 1 (7 families, `ADVANCED_PERFORMANCE` 6 and `EFFICIENCY_RATE` 11) is retained in `scripts/family_map.py` as `V1_ADVANCED_CORE_6` / `V1_EFFICIENCY_RATE_11`, needed only to read pre-amendment artefacts, and remains the partition inside the superseded E18 snapshot.

**The complete frozen assignment:**

```
TRADITIONAL_OUTPUT  (22)   -- BASIC professional statistics
  Goals per 90 | Non-penalty goals per 90 | Assists per 90 | Shots per 90
  Passes per 90 | Long passes per 90 | Progressive passes per 90
  Passes to penalty area per 90 | Smart passes per 90 | Crosses per 90
  Dribbles per 90 | Progressive runs per 90 | Touches in box per 90
  Offensive duels per 90 | Defensive duels per 90 | Aerial duels per 90
  Shots blocked per 90 | Exits per 90 | Conceded goals per 90
  Yellow cards per 90 | Fouls suffered per 90 | Average long pass length, m

ADVANCED_PERFORMANCE  (17)  -- ADVANCED professional statistics
  expected / adjusted / outcome-over-expectation (6):
    xG per 90 | xA per 90 | xG against per 90 | Prevented goals per 90
    PAdj Interceptions | PAdj Sliding tackles
  derived success-rate / quality ratios (11):
    Accurate passes, % | Accurate long passes, % | Accurate short / medium passes, %
    Accurate progressive passes, % | Accurate crosses, % | Successful dribbles, %
    Defensive duels won, % | Aerial duels won, % | Shots on target, %
    Save rate, % | clean_sheet_rate
  (the two groups are shown for readability only; they are ONE family)

DEVELOPMENT_TREND  (13)
  trend_save_rate | trend_clean_sheet_rate | trend_avg_long_pass_length
  trend_exits | trend_padj_interceptions | trend_aerial_won_pct
  trend_progressive_passes | trend_xa | trend_defensive_duels_won_pct
  trend_xg | trend_touches_in_box | trend_dribbles | minutes_share_trend_horizon

CONTEXT_EXPOSURE  (6)
  minutes_share_horizon | minutes_per_appearance_horizon
  weakest_season_minutes_share_horizon | tier1_minutes_share_horizon
  tier_direction_horizon | inj_days_out_horizon

MARKET_VALUATION  (5)
  mv_log_last_horizon | mv_recent_change_horizon | mv_vs_prior_peak_horizon
  prior_paid_transfers_horizon | prior_max_paid_transfer_fee_log_horizon

PHYSICAL_DEMOGRAPHIC  (2)
  age_at_first_observed_rs | height_cm
```

Eligible members per position, verified against the POOLs — the `ADVANCED` vs `TRADITIONAL` contrast is computable in all four:

| Position | candidates | ADV | TRAD | EFF | DEV | CTX | MKT | PHYS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GK | 30 | 2 | 5 | 5 | 5 | 6 | 5 | 2 |
| DEF | 40 | 4 | 11 | 6 | 6 | 6 | 5 | 2 |
| MID | 41 | 4 | 14 | 5 | 5 | 6 | 5 | 2 |
| FWD | 39 | 3 | 13 | 5 | 5 | 6 | 5 | 2 |

Note the structural asymmetry: `TRADITIONAL_OUTPUT` has 2–4× as many eligible members as `ADVANCED_PERFORMANCE` in every position. **Every family comparison therefore uses per-member statistics** — mean/median rank percentile, Top-k appearance rate per eligible member — **never raw counts**, which would otherwise favour the larger family by construction.

The map is identical across both representations.

## 17.5 Rank aggregation and the H2 summaries

**The eligibility rule.** A feature is *eligible* in a cell only if it belongs to that position's candidate pool **and** survived selection into that cell's final feature set. A feature is **never** assigned a rank, a percentile or a worst-case value in a cell where it was not eligible. **Non-eligibility is never treated as low importance.**

**The two NBA rank perspectives, made eligibility-aware** (**C**, revised because our four positions have different candidate feature spaces where the NBA had one):

- **Perspective 1 — across horizons, within a position, per algorithm.** For each position and each of RF / XGBoost / MLP, average a feature's rank percentile over the horizons of that position in which it was eligible, and record the eligible-cell count beside every mean. This is the direct analogue of the paper's "average ranks for each attribute across datasets for each ML algorithm", restricted to the one feature space in which the average is meaningful. **No raw column rank is averaged across positions.**
- **Perspective 2 — across algorithms, within a dataset.** For each `(position, horizon)` cell, average a feature's rank percentile over the three ML algorithms. Already confined to a single feature space; needs no revision.

**Cross-position statements** are made **only** through the frozen family map. **No column-level quantity is ever aggregated across positions.**

**Pre-specified H2 summaries**, computed for every family:

1. **Top-3 and Top-5 appearance frequency by family** — the number of cells in which at least one member of the family appears in the Top-k, and the per-eligible-member appearance rate, over the cells where the family has ≥ 1 eligible member.
2. **Rank-percentile distribution by family** — mean, median and IQR of the rank percentile of the family's eligible members, per position and pooled across positions at family level.
3. **The `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` contrast** — the difference in mean and in median rank percentile between the two families, computed only over cells where **both** families have ≥ 1 eligible feature, reported per position, per horizon, per algorithm, and overall.
4. **Consistency** — whether the sign of that contrast is stable across the three algorithms and across the four horizons, within each position.
5. **Selection frequency by family** — the fraction of eligible candidates per family that survived into the final set, and the per-fold retention rate. This makes a family that is systematically *dropped before SHAP* visible, rather than silently absent from the rankings.

## 17.6 The H2 interpretation rule (amended 2026-10-11, §26)

H2 is interpreted from the **consistency and prominence** of the evidence in the SHAP rankings, as the NBA study interpreted it. **No counting threshold and no significance test is introduced.**

The complete evidence package is the five summaries of §17.5, read together, **for each of the two components of the amended H2**:

```
Component A  advanced-current information
             ADVANCED_PERFORMANCE, against TRADITIONAL_OUTPUT
Component D  development across the observed window
             the 16 frozen development features of PRE_MODEL §18-§21, in
             four sub-domains: professional development (12), role
             development (1), market-value development (2),
             competition-tier development (1)
```

**Component D membership is fixed by the upstream design, not by results.** It deliberately excludes level market value, transfer history, age, height, current minutes share, current tier-1 exposure and injury burden: those are useful predictors but they are not development across the window. They remain in the broader landscape and in H2B.

**Each component is read on the same five dimensions** — strength / prominence, breadth across its own indicators, persistence across the eligible horizons, consistency across positions and algorithms, and the comparison with `TRADITIONAL_OUTPUT` where conceptually applicable. "Prominent" means at or above the **midpoint of the rank-percentile scale itself**; this is a property of the scale, not a chosen cut-point, and **no numeric threshold is introduced**.

**The two components are labelled separately, then integrated.** The integrated label is a stated conjunction, so the reader can always see which component carries the result:

```
both components consistent        -> consistent evidence supporting H2
neither component prominent       -> no evidence supporting H2
anything else                     -> mixed evidence
```

**Methodological note, stated rather than hidden.** The original three-label rule was written for a single family contrast. Extending it to a two-component hypothesis requires an integration rule, and the conjunction above is that rule. It is the minimum defensible extension: it adds no threshold, keeps the three frozen labels, and never lets one component stand in for the whole hypothesis. The amendment is registered in §26.

**Interpretation language, pre-specified:**

```
consistent evidence supporting H2   advanced indicators are consistently prominent in the
                                    SHAP rankings -- the contrast favours
                                    ADVANCED_PERFORMANCE and holds in direction across
                                    positions, algorithms and horizons

mixed evidence                      the direction varies materially across positions,
                                    algorithms or horizons

no evidence supporting H2           advanced indicators are not prominent and the contrast
                                    does not favour ADVANCED_PERFORMANCE
```

Magnitudes, per-position contrasts, per-member rates and the eligible-member counts are **always reported alongside the verdict**. **No additional threshold is invented after results are seen.** **No ablation is performed**, and SHAP never informs feature or model selection.

## 17.7 The frozen SHAP additivity audit

The explainer that `shap.Explainer(callable, DataFrame)` resolves to is **not fixed across cells**, and this plan does not force one. Verified from the pinned SHAP source (`shap/explainers/_explainer.py`, the `algorithm == "auto"` branch): a callable model with an `Independent` masker dispatches on the **number of features**:

```
masker.shape[1] <= 10   ->  ExactExplainer          (enumerates all coalitions)
masker.shape[1]  > 10   ->  PermutationExplainer    (max_evals default 500)
```

Our final feature sets differ in width per cell, so **narrow cells may receive the Exact explainer and wide cells the Permutation explainer.** This is the source-resolved behaviour and is preserved; it is **recorded per model** — cell, resolved explainer class, `masker.shape`, background rows, `max_evals`, derived `npermutations` — and **never overridden**.

**Is exact additivity theoretically expected? Yes, in both branches.**

- `ExactExplainer` enumerates the full coalition space, so local accuracy holds by construction.
- `PermutationExplainer` is documented in the pinned source as a method that *"guarantees local accuracy (additivity) by iterating completely through an entire permutation of the features in both forward and reverse directions"*. Each complete permutation is a telescoping sum from the background to the instance, so local accuracy holds for every permutation individually and therefore for their mean — **independently of how many permutations are run**. With `max_evals = 500` and `npermutations = max_evals // (2M + 1)`, our widest cell (at most 41 selected features) yields `npermutations >= 6`; the explainer raises only when `npermutations == 0`, which needs `M > 249`. Additivity is therefore expected to hold to floating-point accumulation, not approximately.

**The reconstructed quantity.** For every explained row `i` and every class `c`:

```
reconstructed[i, c]  =  base_values[i, c]  +  SUM_j shap_values[i, j, c]
reference[i, c]      =  final_estimator.predict_proba(X_test_finalspace)[i, c]
```

`reference` is recomputed from the same `X_test_finalspace` matrix handed to the explainer, so the audit tests the attribution, not the preprocessing.

**The frozen two-level rule**, identical for both representations:

```
HARD GATE        np.allclose(reconstructed, reference, atol=1e-2, rtol=1e-2)
                 -> on failure: STOP. Report the worst row, class, cell and difference.

DIAGNOSTIC BAND  np.allclose(reconstructed, reference, atol=1e-6, rtol=1e-5)
                 -> on failure: WARN and record. Not a stop.
```

**Why the hard threshold is `atol=1e-2, rtol=1e-2`.** It is **SHAP's own additivity tolerance**, taken from `TreeExplainer.assert_additivity` in the pinned source (`np.allclose(sum_val, model_output, atol=1e-2, rtol=1e-2)`), rather than a number we chose. Using the library's own criterion keeps the gate source-supported (**B** for the value, **C** for applying it to a model-agnostic explainer the library does not itself gate). Because additivity is theoretically exact here, a breach at this tolerance indicates a real defect — a mis-shaped matrix, the wrong estimator, or double preprocessing — which is exactly what a hard stop should catch.

**Why the tight band is diagnostic, not a gate.** `atol=1e-6, rtol=1e-5` reflects realistic floating-point accumulation over up to ~41 attribution terms and the permutation averaging. A breach there is a numerical-quality signal, not a correctness failure. **The hard feature-name and checksum audit 13-A is unaffected and remains an unconditional stop.**

---

# 18. Misclassification analysis and the statistical algorithm comparison

## 18.1 Misclassification analysis

Follows the paper's investigation of important model errors, which exports cases where the highest class is predicted as the lowest and vice versa (**A**; the source's `export_model_classification_results` writes `allstar_as_bench`, `bench_as_allstar` and `missed_allstar` files).

**Football equivalent, the two extremes:**

```
Actual Superstar  ->  Predicted Regular
Actual Regular    ->  Predicted Superstar
```

Also exported, matching the source's third file: `Actual Superstar -> Predicted anything other than Superstar`.

**All four algorithms are covered**, including Logistic Regression — the error analysis is not restricted to the SHAP models.

**For every such case, save:** `wyscout_id`; `player`; position; horizon; algorithm; true class; predicted class; `p_Regular`, `p_Elite`, `p_Superstar`; the player's values for every feature in that dataset's final feature set; and the `shap_drivers` column.

**The `shap_drivers` column:**

```
RF / XGBoost / MLP   that player's top SHAP drivers
Logistic Regression  the literal string  SHAP = N/A
```

**Logistic Regression is not added to the primary SHAP experiment in order to populate these files.** It remains the benchmark model and stays outside the SHAP comparison, exactly as in the paper; its error cases are reported with the probabilities and feature values but without SHAP attribution, and the absence is recorded explicitly rather than left blank.

**Also tabulate**, as the paper does: error counts and rates per algorithm × dataset, expressed both as counts and as a percentage of that dataset's realized test set.

**Qualitative reading.** Written as descriptive interpretation only, examining why an early-career profile may have produced an incorrect long-term prediction — late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

**Hard constraints.** Strictly post-hoc. **No model is modified, refitted, re-tuned or re-selected after inspecting these cases.** Every interpretation carries a "descriptive only" marker. Error cases never feed back into feature selection, model selection or reporting choices.

**Honest framing stated in the manuscript:** because the realized per-dataset held-out minority counts are small, this is a **case-study section, not a statistical one**.

## 18.2 Friedman / Holm / Nemenyi

```
for metric in {Macro F1, Macro ROC AUC}:                 # two independent families

    for each of the 16 datasets D:
        matrix = K x 4      rows = the PERSISTED shared OUTER VALIDATION folds of D
                            cols = LogReg, RF, XGBoost, MLP
        p_D = scipy.stats.friedmanchisquare( column-wise )

    p_adj = holm( p_1 .. p_16 )                          # within THIS metric family only

    for datasets with p_adj < 0.05:
        Nemenyi post-hoc (scikit-posthocs), alpha = 0.10     # the paper's 90% confidence
        + critical-difference diagram
```

- **Friedman** on Macro F1 and on Macro ROC AUC, separately (**A**).
- **Blocks** are the persisted outer validation folds, which is valid precisely because one fold assignment is shared across all four algorithms — every row is a genuinely paired block (**C**; the source exposes no statistical-test code and the paper's wording is self-contradictory on this point).
- **Friedman α = 0.05** on the Holm-adjusted omnibus p-values.
- **Nemenyi α = 0.10**, i.e. the paper's 90 % confidence level (**A**).
- Blocks per test = that dataset's K.

**Justification for the Holm correction (C).** The paper ran this comparison over 3 datasets; our operationalization produces 16 omnibus tests per metric family, so uncorrected testing would be expected to produce roughly one false positive per family by chance alone. Holm is the minimal, uniformly-more-powerful-than-Bonferroni correction and changes no other aspect of the published procedure. **Both the raw and the adjusted p-values are reported** so a reader can see exactly what the correction did.

**No additional primary family of Friedman tests is introduced.** Cross-dataset or cross-horizon omnibus tests are not part of the primary study; if ever wanted they are labelled exploratory extensions.

---

# 19. H3 — the representation comparison, pre-specified

**H3 — the context-adjusted representation *improves* predictive performance relative to the unadjusted representation.** Directional, matching the paper's own directional H3 ("Considering changes in playing style across NBA eras **improves** the performance of career trajectory prediction models").

**Evidence: the two co-primary metrics of §14.1** — overall position-stratified Macro ROC AUC and overall position-stratified Macro AP with its prevalence baseline — the same co-primary pair used for H1, fixed here in advance.

Executes **only** after both result sets are frozen and neither can change.

## 19.1 What must be identical across the two runs

```
the three CROSS_REPRESENTATION_INVARIANTS and the player coverage they imply  (§7.2)
the train/test assignment      the outer folds        both inner split sets
the K plan                     the SMOTE k_neighbors plan
every seed                     all four grids         both imbalance arms
the tuning criterion           the tie-break rules
the ANOVA rule and threshold   the correlation rule   the pipeline orders
the fit-weight routing         the SHAP procedure     the statistical procedure
every metric definition        the feature-family map
the H1 / H2 / H3 interpretation rules
```

**The environment is NOT on this list.** It is recorded by each researcher and disclosed, never matched (§21.2). What guarantees the two runs share the same random structure is the deterministic procedure plus the two hash comparisons of `EXECUTION_FROM_POOLS.md` steps E03 and E05.

## 19.2 What is allowed to differ, because it is a result

§7.4. **These are never forced to match.**

## 19.3 Pre-registered comparisons

| Level | Compared | Metric route |
|---|---|---|
| **CO-PRIMARY — overall horizon** | the **16 overall-horizon cells** (4 horizons × 4 algorithms): paired Δ on **position-stratified Macro ROC AUC** and on **position-stratified Macro AP** (with baseline) | §14.3 routes 2, 3 |
| **CO-PRIMARY — matched cells** | all **64** `position × horizon × algorithm` cells: paired Δ on Macro ROC AUC and on Macro AP | §14.2 |
| Secondary — overall horizon | the same 16 cells on pooled Macro F1 | §14.3 route 1 |
| Secondary — matched cells | the 64 cells on Precision, Recall and F1, per class and macro | §14.2 |
| Per position | the same comparison within each position, per horizon and per algorithm | §14.2 |
| CV | mean ± SD per cell, with delta and sign | §14.2 |
| Selected features | Jaccard overlap per cell; features unique to each representation; selection-stability differences; **family composition of each final set** via the shared family map | — |
| Configurations | best hyperparameters and chosen imbalance arm per cell, with an agreement rate | — |
| SHAP | Top-3 and Top-5 overlap per cell; Spearman correlation of the within-cell rank percentiles; **family-level contrast differences** from §17.5 | — |
| Extreme errors | the two extreme-error sets; players misclassified under one representation only | — |

## 19.4 Inferential treatment and the frozen interpretation rule

The NBA study supports **no inferential test** for the representation comparison: it compared its two representations descriptively and used Friedman only for the algorithm comparison. H3 is therefore evaluated from the pre-specified descriptive evidence below. **No inferential H3 test will be added after the results are seen.** Adding one requires a pre-registered amendment before either experiment is unblinded. **None is currently registered.**

**Pre-specified descriptive summaries**, computed on **both co-primary metrics**:

1. **Paired Δ for every matched cell** — `adjusted − unadjusted`, for all 64 `position × horizon × algorithm` cells.
2. **Paired Δ for every overall-horizon cell** — all 16 `horizon × algorithm` cells.
3. **Mean and median paired Δ**, reported separately for the 64 matched cells and for the 16 overall-horizon cells.
4. **Number and proportion of positive deltas**, for each of those two sets.
5. **Overall-horizon Δ at each horizon**, per algorithm, so the trajectory of any representation effect across RS1 → RS1–5 is visible.
6. **Direction consistency across algorithms** — whether the sign of the overall-horizon Δ agrees across all four algorithms, at each horizon.
7. Items 1–6 computed for **each co-primary metric separately**, plus the same for the secondary metrics, so a divergence between metrics is visible rather than hidden.
8. An explicit statement wherever the two co-primary metrics disagree in direction, for a given cell, horizon or algorithm.

**H3 interpretation language, pre-specified.** Read from **both co-primary metrics** together. **No counting threshold and no inferential test is introduced.**

```
consistent evidence supporting H3   the context-adjusted representation shows a broadly
                                    consistent positive change in BOTH position-stratified
                                    Macro ROC AUC and position-stratified Macro AP

mixed / partial evidence            the two co-primary metrics, the algorithms, the
                                    horizons or the positions disagree materially

no evidence supporting H3           the expected positive representation effect is not
                                    observed
```

**Every underlying paired delta remains published** — all 64 matched cells and all 16 overall-horizon cells, for both co-primary metrics and for the secondary metrics — so the qualitative conclusion cannot conceal the actual pattern.

**Neither co-primary metric is dropped or substituted after either representation is unblinded.** Where ROC AUC and AP disagree on direction, that disagreement is reported as the finding.

## 19.5 A documented ambiguity in the source study

The NBA paper defines Friedman and Nemenyi as a comparison of **algorithm** performance, and reports statistically significant algorithm differences on some temporal datasets. Its conclusion then cites statistically significant performance differences while describing **H3 as partially supported** — even though the published procedure specifies **no direct paired inferential test comparing the era-adjusted and unadjusted representations themselves**.

This is an ambiguity in the source, and it is recorded here as such rather than quietly repaired.

Our study therefore:

- **reproduces Friedman / Nemenyi for the algorithm-comparison question**, which is what the published procedure actually tests (§18.2);
- **compares the two representations through the fully pre-specified paired evidence package of §19.3–19.4**, which reports direction, magnitude, agreement and disagreement, and publishes every paired delta;
- **does not attribute inferential significance to RAW-versus-adjusted differences**, because no source-supported representation-level test exists;
- adds no new inferential test of its own.

The manuscript states this as **a documented ambiguity in the source study, not as an error we silently corrected**, and it appears in the limitations alongside the other documented paper-versus-code discrepancies of §2.

## 19.6 Prohibitions

Neither researcher changes their procedure based on the other's results. Neither run is rerun, re-tuned or re-reported after alignment. **No modeling step needs to be rerun to create the comparison.**

---

# 20. Paper-ready tables and figures

Enumerated before any result exists, so nothing is chosen after seeing which results are attractive.

| ID | Output | Content |
|---|---|---|
| **Table A** | Dataset description | per cell: N, class counts and %, candidate feature count, selected feature count |
| **Table B** | Final selected feature sets | the 16 sets, with full provenance and checksums |
| **Table B2** | Selection stability | per-feature retention frequency across outer folds |
| **Table C** | Cross-validation performance | F1 and ROC AUC mean ± SD, per class and macro, per cell; AP, Precision, Recall |
| **Table D** | Final test performance | per class and macro Precision, Recall, F1, ROC AUC, AP; confusion matrices |
| **Table D2** | **Overall horizon performance** | per horizon × algorithm: **pooled** hard-label Precision/Recall/F1/accuracy (route 1) and **position-stratified** Macro ROC AUC and Macro AP with baseline (routes 2–3), each column labelled with its route; per-position AUC/AP, `n_pos`, `n_neg` and prevalence published beneath |
| **Table E1** | Algorithm comparison | ranking per cell and per overall horizon on **both co-primary metrics**, each labelled with its route; win grid |
| **Figure E2** | **Overall H1 curves** | **both co-primary metrics** across the four horizons, per algorithm — position-stratified Macro ROC AUC and position-stratified Macro AP with its baseline, shown as **equal panels** — with pooled Macro F1 as a secondary panel |
| **Figure E3** | Per-position H1 curves | the same, four panels, each with the cohort-composition caveat |
| **Figure F** | SHAP Top-3 | RF, XGBoost, MLP × 4 positions × 4 horizons |
| **Table G** | SHAP feature ranking and H2 | Top-5 per cell; both eligibility-aware rank perspectives (§17.5); the five pre-specified family summaries including the `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` contrast and selection frequency by family |
| **Table H** | Misclassification analysis | extreme errors for **all four** algorithms, with probabilities, feature values, and `shap_drivers` — SHAP attributions for RF/XGB/MLP and the literal `SHAP = N/A` for Logistic Regression |
| **Figure H2** | Error counts | per algorithm × dataset, counts and % of the realized test set |
| **Table I** | Statistical model comparison | Friedman raw and Holm-adjusted p; Nemenyi matrices; CD diagrams |
| **Table J** | *(H3)* Representation comparison | matched RAW vs NORMALIZED comparison at every level of §19.3, with the §19.4 descriptive summaries computed for **both co-primary metrics** and the pre-specified §19.4 interpretation |

**No output is added, dropped or reframed after results are seen.** Additions require a logged amendment.

---

# 21. Reproducibility and environment

## 21.1 What is recorded

- This document and `EXECUTION_FROM_POOLS.md`.
- Every constant: seeds, fractions, thresholds, grids, fixed defaults, tie-break orders, metric definitions, interpretation rules.
- The SHA-256 of each of the 16 input POOL files.
- The observed environment: Python, numpy, pandas, scikit-learn, scipy, xgboost, shap, imbalanced-learn, scikit-posthocs, tensorflow and scikeras versions; OS; CPU; thread settings; determinism flags; and the XGBoost `booster.save_config()` capture of the resolved `tree_method` / `updater` / `objective`.
- The train/test assignment, all outer folds and both inner split sets, **persisted by `wyscout_id`**.
- **Traceability:** every fitted model and every result row carries `(dataset, algorithm, fold_or_FINAL, config_id, feature_set_checksum, seed)`. Nothing in the result set is unattributable.
- An artefact manifest — every file with its size, SHA-256 and producing step — plus a freeze marker.

## 21.2 The environment is recorded, not matched

Each researcher records the environment they actually used (§21.1) and it is disclosed in the manuscript. **Identical library versions are not a methodological prerequisite of this study**, and a version difference is not a stop condition.

**What actually synchronises the two runs** is the deterministic procedure plus two hash comparisons:

```
E03   the invariant fingerprints      -> proves both researchers hold the same
                                         population, cohorts and labels
                                         (wyscout_id - pos_horizon - final_class)

E05   the assignment hashes           -> proves both researchers independently
                                         generated the SAME train/test split,
                                         outer folds, inner CV splits, final inner
                                         split, K plan and SMOTE-neighbour plan

If E03 and E05 match, continue.  If they do not, STOP and diagnose.
```

This is the whole mechanism, and for the thing that matters it is strictly stronger than version matching: it checks the **actual assignments** rather than a proxy for them. Matching versions would not prove the assignments agree; the hashes do, and they are compared **before any research model is fitted**.

**Within a single run**, seeds and determinism settings are still fixed, because they make that researcher's own work reproducible: all seeds at `42`, `PYTHONHASHSEED=42`, `tf.keras.utils.set_random_seed(42)` before each MLP fit, `enable_op_determinism()` attempted with its outcome recorded, the TensorFlow intra-op / inter-op thread values recorded and held constant for the whole run, CPU-only. These are properties of one run, not a contract between the two.

**Recorded and disclosed, never required to match:** Python and library versions, OS build, CPU model, core count, RAM and wall-clock timings. They are captured per run and reported in Table J so a reader can see the conditions under which each representation was executed.

**Where practical**, running both representations in the same environment on the same machine is convenient and removes the question. **It is not required**, and nothing in this plan depends on it.

**Verified reference behaviour:** on `scikit-learn 1.8.0` / `numpy 2.4.2`, the split, outer-fold and inner-split generation were confirmed bit-reproducible from identical sorted input, and confirmed to change under a different input order — which is why the canonical ordering rule of `EXECUTION_FROM_POOLS.md` E02 is frozen, and why E05's hashes are the check that matters.

## 21.3 Expected compute burden

Fits per dataset per algorithm are `(K + 1) × (grid + 1)`: K outer tuning events plus the final tuning event, each followed by one refit.

| Algorithm | Fits, 16 datasets | sec/fit | Core-hours | At 8-way parallel |
|---|---:|---|---|---|
| Logistic Regression | ~1.5 k | 0.01–0.03 | < 0.1 | < 0.1 h |
| Random Forest | ~242 k | 0.10–0.25 | 11–29 | 1.4–3.6 h |
| XGBoost | ~81 k | 0.20–0.50 | 8–19 | 1.0–2.4 h |
| MLP (Keras) | ~12 k | 6–20 | 35–116 | 4.3–14.5 h |
| **Total** | **~337 k** | | **54–164** | **7–20 h** |

Includes a 1.7× allowance for the SMOTE arm's enlarged training sets. SHAP adds roughly 1–3 hours across the 48 model instances. Total roughly **one to two days of wall clock on eight cores**, resumable per `(dataset, algorithm)`.

The MLP dominates because of 100 epochs with no early stopping at batch size 16 — both category-A/B choices.

**This is a planning fact, not an argument for trimming anything.** Nothing is removed, reduced or simplified for runtime.

---

# 22. Methodological failure versus a negative research result

The distinction is pre-specified so that no disappointing number can be reinterpreted as a technical fault, and no technical fault can be reported as a finding.

## 22.1 A METHODOLOGICAL FAILURE — stop, fix, re-run that step

```
a POOL checksum, schema, column or count mismatch
a duplicate wyscout_id, or a player on both sides of a split within a dataset
any CROSS_REPRESENTATION_INVARIANT differing between the two runs
a class with ZERO members in TRAIN or in TEST in any dataset
K exceeding a dataset's minimum training class count
SMOTE k_neighbors >= the realized inner-training minority count
zero features retained after ANOVA, or zero after correlation pruning
f_classif raising, or returning non-finite F for a non-constant feature
the median imputer producing non-finite output
any test identifier reachable from a training-time computation
an audit-block column or final_class appearing among the candidate features
the leakage mutation test failing
any weight-routing test failing
AUDIT 07-A failing  - the CV step importing from the reported-set step
AUDIT 09-A failing  - the final pipeline's selected set not matching the reported set
AUDIT 13-A failing  - SHAP feature names not matching the reported set
the SHAP additivity HARD gate failing
a second test evaluation row for the same (dataset, algorithm)
an E03 invariant fingerprint, or an E05 assignment hash, differing between the two runs
any ASSERT 10-A..10-D failing in the overall horizon construction
a probability vector spanning more than one position model entering an AUC or AP
```

## 22.2 A NEGATIVE OR UNEXPECTED RESEARCH RESULT — record it and continue

```
F > 0.4 proving permissive or near-non-selective, retaining most candidates
correlation pruning removing very few features, or very many
feature sets differing substantially between RAW and NORMALIZED
weak CV or weak test performance anywhere
one algorithm performing badly, or the benchmark beating the complex models
frequent exact ties in inner selection
undefined per-class metrics in some folds (counted, with the effective n shown)
a reduced K for a position
a reduced SMOTE k_neighbors for a dataset
H1 not supported, or non-monotonic across horizons
the two co-primary metrics disagreeing in direction
H2 not supported, or the contrast favouring TRADITIONAL_OUTPUT
a family systematically dropped before SHAP (it is reported as such)
no significant algorithm difference anywhere in Friedman / Nemenyi
very few or zero extreme misclassification cases
H3 not supported, or the context-adjusted representation performing worse
residual MLP nondeterminism (measured and reported)
a SHAP additivity DIAGNOSTIC-band breach (warned and recorded)
```

**Every item in §22.2 is a publishable finding.** None of them licenses changing a threshold, a grid, a metric, a horizon, the population, the selection rule or the interpretation language.

## 22.3 The only two items frozen with a measurement attached

Neither is an open design decision:

- **TensorFlow determinism** is configured as far as `enable_op_determinism()` permits on this CPU build. Whether bit-exact MLP reproducibility is achieved is a property of the installed library, not a design choice. It is measured once — the same configuration fitted twice on the same fold, delta recorded — and reported. **The plan does not change either way.**
- **SHAP runtime** is estimated at 1–3 hours and the explainer is frozen. If the model-agnostic explainer proves computationally infeasible, the evidence is reported and execution stops; **no substitution is made without a single replacement rule approved for both representations.**

---

# 23. Excluded from the primary study

- No calibration study.
- No advanced-feature ablation.
- No additional model families — KNN exists in the NBA repository but not in the paper, and is excluded.
- No ordinal classifier. The target's ordinal interpretation (`Regular < Elite < Superstar`) is noted as a limitation and a future-work item, matching the paper's own treatment of it as a discussion point rather than a modeling choice.
- No alternative target definition.
- No post-hoc decision-threshold search.
- No feature engineering, and no change to the candidate pools.
- No resampling scheme beyond the two published arms.
- No player removed on the basis of model performance.
- No change to the player population, the position cohorts, the horizons or the class definitions.
- No inferential H3 test.
- No additional primary family of Friedman tests.

Any of these, if wanted later, is a clearly labelled **extension**, executed and reported **after** this NBA-parallel study is frozen, and never folded into the primary results.

---

# 24. Provenance master table

## A — directly specified by the published paper

ANOVA F-test as the screening method; the `F > 0.4` threshold; dimensionality reduction based exclusively on training data; the `|r| > 0.90` correlation criterion; the "prioritize the more interpretable or aggregate measure" preference; stratified 10-fold outer cross-validation; the inner-validation-split structure for hyperparameter tuning; the four model families; the LogReg `C` interval; the five RF hyperparameter axes and the exclusion of `max_features`; the four XGBoost axes; the six MLP architectures, both activations, the three batch sizes and the Adam optimizer; 100 epochs with no early stopping; SMOTE versus inverse class-frequency weighting as the two imbalance approaches; imbalance treatment as a tuned hyperparameter; Precision, Recall, F1, ROC AUC under One-vs-Rest, and PR AUC; **ROC AUC and PR AUC as the primary metrics for evaluating and comparing the algorithms** (operationalised here as ROC AUC and Average Precision); the directional reading of H1, H2 and H3 from descriptive evidence rather than from significance thresholds; SHAP on RF, XGBoost and MLP but not the benchmark; Top-3 SHAP presentation and both rank-aggregation perspectives; extreme-misclassification analysis; the Friedman test on F1 and ROC AUC; the Nemenyi post-hoc at the 0.90 confidence level; no advanced-feature ablation.

## B — resolved from the public implementation where the paper is silent

`test_size=0.20`; `random_state=42`; stratified splitting; the discrete grid values that instantiate the paper's stated ranges; LogReg `penalty`, `solver` and `max_iter`; RF `criterion`, `bootstrap` and the `max_features` value; XGBoost `eval_metric` and the inferred `objective` and `num_class`; XGBoost's default/auto `tree_method` behaviour; the MLP's full construction — three-unit softmax output, sparse categorical cross-entropy, `'adam'` as a string with Keras defaults, no dropout, no regularization, Glorot-uniform initialization, 100 epochs, no callbacks; the absence of scaling for tree-based models; **SMOTE applied before scaling**; SMOTE's default `k_neighbors=5`; the model-agnostic SHAP explainer on `predict_proba`; training data as the SHAP background with SHAP's own 100-row auto-subsample; held-out test data as the explained observations; `mean(|SHAP|)` per class; the misclassification export shapes; the SHAP additivity tolerance value `atol=1e-2, rtol=1e-2`.

## C — necessary football or project adaptations

Four position-specific feature spaces; the RS1–2 horizon as a full and equal horizon; `f_classif` as the one named ANOVA implementation; median imputation before ANOVA; the unscoreable-feature exclusion rule; non-application of the source's percentage rescaling; the player-level split stratified on `RS1 pos_horizon × final_class` and frozen across horizons and representations; **the canonical row-ordering rule that makes every seeded operation reproducible** (step E02); train-only and per-horizon feature selection; K reduced where realized minority support requires it; outer folds and inner splits shared across all four algorithms and both representations and persisted by `wyscout_id`; the 80/20 inner-validation split; macro ROC AUC (OvR) as the single tuning criterion for all four algorithms; the deterministic tie-break orders; reduced SMOTE `k_neighbors` where required; imbalance as a grid axis inside the fold for all four algorithms; per-class metrics from the single multiclass model; the empty concept-preference table; explaining the final estimator in its final feature space; the SHAP cross-class sum as the global ranking rule; the omission of the removed `multi_class` and `use_label_encoder` arguments; TensorFlow determinism settings and the determinism measurement; the overall horizon-level results and the **two-route metric split** of §14.3 — pooled hard-label metrics with position-stratified ROC AUC and average precision, their pair-count and positives weightings, and the mandatory AP baseline; the deliberate **absence** of any calibration step; the separation of the single tuning objective from the co-primary evaluation pair; the frozen H1 contrasts and the §16.3 descriptive interpretation language; the §17.6 H2 and §19.4 H3 descriptive interpretation language, with no counting thresholds; the optional AP lift as a descriptive derived quantity only; the two-level SHAP additivity audit of §17.7 and the per-model record of the resolved explainer class; the frozen feature-family map and its six families (taxonomy version 2, §26); the eligibility-aware rank-percentile aggregation and the revision of the two NBA rank perspectives for position-specific feature spaces; the per-member family statistics; the §17.5 H2 summaries; the directional restatement of H3 with its §19.4 descriptive summaries; the Friedman block construction; the Holm correction across the 16 omnibus tests per metric family; the coverage of all four algorithms in the misclassification analysis with `SHAP = N/A` recorded for Logistic Regression; the feature-selection stability diagnostic; **the three-column `CROSS_REPRESENTATION_INVARIANTS` definition and the explicit non-assertion of byte-equality on the remaining audit-block fields** (§7).

**The manuscript never describes a category-C choice as something the NBA authors performed.**

---

# 25. Stale-content reconciliation

This document supersedes all earlier drafts. Every item below was present in an earlier generation of the planning material and has been reconciled to the current accepted state.

| # | Stale statement in earlier material | Current accepted version | Where |
|---|---|---|---|
| 1 | A 47-file shared software package, package manifests, payload/root hashes, `build_partner_package.py`, `run_stage.py`, a README + guide + amendments + package-spec document set | **Removed entirely.** Two human-facing documents: this plan and `EXECUTION_FROM_POOLS.md`. Each researcher regenerates the shared random structure deterministically from his own POOLs and cross-checks five hash strings | §1, E04–E06 |
| 2 | Stage numbering `06a` / `06b` | **Never adopted.** No such identifier exists | — |
| 3 | A proposed renumbering of the protocol stages to `00–19`, with audit IDs remapped to `08-A` / `10-A` / `14-A` / `14-B` / `11-A..D` | **Not adopted.** The original audit identifiers are retained for provenance: `AUDIT 07-A`, `AUDIT 09-A`, `AUDIT 13-A`, `AUDIT 13-B`, `ASSERT 10-A..10-D`, `WR-1..WR-6`. Execution uses its own `E`-step numbering, mapped in `EXECUTION_FROM_POOLS.md` §0 | §9.4, §16.1 |
| 4 | "H3 is Stage 18" / "Stage 19" | H3 is the **final joint comparison**, executed after both runs freeze. Execution step **E19** | §19, E19 |
| 5 | Pearson-to-class selection, `abs(r) > 0.4`, as the selection rule | **The published ANOVA F-test, `f_classif`, `F > 0.4` strict.** The Pearson rule is the *code's* behaviour and is recorded only as documented discrepancy #1, with the 31×–191× gap quantified | §9.1 |
| 6 | "Run feature selection once, then use that set everywhere" | **Three distinct scopes:** the reported set from the full 80 % (reporting only), per-fold re-selection inside CV, and the final model re-selecting from all candidates. `AUDIT 07-A` and `AUDIT 09-A` enforce the boundary | §9.4 |
| 7 | A third `none` imbalance arm; a global SMOTE applied once outside CV | **Two arms only**, SMOTE and `balanced` weighting, as a tuned axis **inside the fold** for all four algorithms | §11 |
| 8 | XGBoost weighting via `class_weight`; MLP weighting via a `fit(class_weight=...)` kwarg | **XGB:** `model__sample_weight` routing. **MLP:** `class_weight` on the `KerasClassifier` **constructor**, re-processed internally by SciKeras. Both verified against the pinned library sources | §11.3 |
| 9 | A single primary metric / "the primary metric" | **Co-primary pair** — Macro ROC AUC and Macro AP — for algorithm comparison, H1 and H3; a **separate single** tuning objective, Macro ROC AUC OvR; H2 from SHAP only | §14.1 |
| 10 | "PR AUC" as a computed quantity, or AP claimed equivalent to a trapezoidal PR area | **Average Precision via `average_precision_score`**, explicitly flagged as the operational quantity, with **no equivalence claim** | §14.1 |
| 11 | Pooled ROC AUC / pooled AP across positions; pooled probabilities ranked together | **Forbidden.** Pooling is hard-label only (route 1). AUC is pair-count-weighted position-stratified (route 2); AP is positives-weighted with a mandatory prevalence baseline (route 3) | §14.3 |
| 12 | An AP figure reported without its no-skill baseline | `baseline_strat(c)` is **mandatory** beside every `AP_strat(c)`; `lift_strat(c)` is optional and descriptive only | §14.3 |
| 13 | H1/H2/H3 verdicts by counting thresholds ("supported in at least 12 of 16", "partially supported") | **Three pre-specified descriptive labels** per hypothesis, no counts, no significance tests, every underlying delta published | §16.3, §17.6, §19.4 |
| 14 | A non-directional H3 ("representation affects performance") | **Directional H3** — the context-adjusted representation *improves* performance — matching the paper | §19 |
| 15 | An inferential paired test for H3 | **None.** No source-supported representation-level test exists; the source's own ambiguity is documented rather than repaired | §19.4, §19.5 |
| 16 | Hard-coded held-out counts (420 / 421 / 331 / 75 / 15), or a fixed `K = 8` for GK | **Nothing is asserted in advance.** Realized counts come from the generated split; K is derived per dataset from realized minority support | §8.1, §8.2 |
| 17 | SHAP on the full fitted pipeline's `predict_proba`, or `TreeExplainer` for the tree models | **The final estimator in final feature space**, via the model-agnostic `shap.Explainer`; feature-count-dependent Exact/Permutation dispatch recorded, never overridden | §17.1, §17.7 |
| 18 | Raw SHAP column ranks averaged across positions | **Rank percentiles only**, eligibility-aware; cross-position statements only through the frozen family map | §17.3, §17.5 |
| 19 | `XGBClassifier(tree_method='hist')` | **`tree_method` not set.** The library's resolved behaviour is captured verbatim via `booster.save_config()` | §12.3 |
| 20 | `max_features` as an RF grid axis | **Not a grid axis** — absent from the paper's grid; the paper governs | §12.2 |
| 21 | An ANOVA-and-correlation sweep that silently skipped constant features | Constant and non-finite-F features are **excluded and logged** under explicit reason codes | §9.1, §9.3 |
| 22 | Filenames encoding the representation (`*_RAW.csv` as the working input name) | Each researcher stages his POOLs under **neutral** working names; representation identity is declared once, in `RUN_IDENTITY.json`, and never inferred from a path | E01 |
| 23 | "`y` and `keys` must not differ between representations" | **Exactly three invariants** — `wyscout_id`, `pos_horizon`, `final_class`. The other nine audit-block fields satisfy the same schema with **no byte-equality assertion**, because `mv_observed_horizon` is market-value-derived | §7.2, §7.3 |
| 24 | A target/leakage claim that `final_class` is never used in "selection" or "tuning" | **Corrected and made precise:** `y` is used in stratification, ANOVA, tuning and fitting; what makes it leakage-free is *which rows'* labels are read | §4.4 |
| 25 | Exact library versions required to match between the two runs, with a mismatch as a hard stop | **Removed.** The environment is **recorded and disclosed, never matched.** Synchronisation is the deterministic procedure plus the E03 invariant hashes and the E05 assignment hashes, which are compared before any model is fitted and which check the assignments themselves rather than a proxy for them | §21.2 |

```
STALE METHODOLOGICAL STATEMENTS REMAINING: 0
UNRESOLVED METHODOLOGICAL ITEMS: None
```

---

# 26. Amendments

Any post-freeze change is appended below with the date, the section affected, the change, the reason, and whether any already-produced result is invalidated.

## 2026-10-11 — professional taxonomy finalised to two families (version 2)

**Sections affected:** §17.4 (the family map), and every §17.5 family summary that is computed per family. Mirrored in `00_protocol_and_config/PROTOCOL.md`. Also §15, where the H2 comparator is now named explicitly.

**The change.** `ADVANCED_PERFORMANCE` goes from 6 members to **17** by absorbing the 11 members of the former `EFFICIENCY_RATE` family, which **ceases to exist as a professional family**. The taxonomy goes from seven families to **six**: two professional-statistics families (`TRADITIONAL_OUTPUT` 22 basic, `ADVANCED_PERFORMANCE` 17 advanced), `DEVELOPMENT_TREND` 13 as the temporal component of H2, and the three non-professional families `CONTEXT_EXPOSURE` 6, `MARKET_VALUATION` 5, `PHYSICAL_DEMOGRAPHIC` 2.

**The reason.** Success-rate ratios — accuracy percentages, duel-win percentages, save rate, clean-sheet rate — are *derived quality* measures, not direct output. Conceptually they belong with the expected, adjusted and possession-adjusted measures, not as a third professional category. Holding them apart made the H2 comparison a 6-vs-22 contrast between a narrow modelled-metric group and the whole basic output group, which understated the advanced side. The decision is conceptual and was taken **before** the re-aggregated numbers were read; the 11 members were moved as a declared class, not selected on their SHAP results.

**What is invalidated.** No model, no fold, no tuning result, no prediction and no SHAP value. Family membership enters the pipeline **only at E15**, as an interpretation and aggregation construct over the frozen per-feature E14 importances — `family_map.py` is imported by E15 and by the H2B scripts and by nothing in E06–E10 or E14; selection screens on ANOVA F and correlation, never on family. The change was satisfied by re-running **E15 and H2B only**. TEST was not reopened.

**What the amendment changes in the results.** The focal H2 comparison becomes **17 vs 22**. The overall ADVANCED-minus-BASIC mean rank-percentile contrast moves from **+0.0232 to −0.0301**; per position it becomes DEF **+0.1192** (sign-uniform across all 3 algorithms and all 4 horizons), GK **+0.0067**, FWD **−0.1175**, MID **−0.1289** (uniformly negative). The pooled family ordering becomes `MARKET_VALUATION` 0.6241 > `PHYSICAL_DEMOGRAPHIC` 0.5902 > `CONTEXT_EXPOSURE` 0.5326 > `TRADITIONAL_OUTPUT` 0.4785 > `DEVELOPMENT_TREND` 0.4527 > `ADVANCED_PERFORMANCE` 0.4442. The integrated H2 label remains **`mixed evidence`**, and H2B's secondary Market-vs-Advanced comparator is recomputed against the 17-member family.

**Effect on the freeze — the re-freeze has been executed.** Both amendments were finalised and then a single clean E18 re-freeze was run in place, under the corrected taxonomy. There is one permanent RAW result tree, at `04_raw_E11_E18/e18_freeze/results/`, and no competing copy was created.

```
pre-amendment root_sha256   6e6dd9e29b346260eedfed201fcebce6795afaa3a13835d36f0fe66bee41a485
current root_sha256         see `e18_freeze/results/FROZEN.txt`
n_artefacts                 249        results_long_rows   17864
taxonomy_version            2
amendments                  PLAN §26: H2 restored 2026-10-11; taxonomy v2 2026-10-11
```

**`FROZEN.txt` is the authority for the current root hash, and this document deliberately does not duplicate it.** A document that lives inside the frozen set cannot state its own root hash — embedding it would change the hash it records. `FROZEN.txt` carries `root_sha256`, `taxonomy_version`, and `supersedes_root`, the latter holding the chain of every hash this set has had, so the lineage back to the pre-amendment state above stays auditable across this and any future re-freeze. The E18 audit passed 27 of 27 assertions on the re-freeze, and `FROZEN.txt` was written last as always. **E19 remains blocked** until the NORMALIZED representation independently reaches E18.

## 2026-10-11 — H2 restored to its original full formulation

**Sections affected:** §15 (hypothesis statement), §17.5 (evidence package), §17.6 (interpretation rule). Mirrored in `00_protocol_and_config/PROTOCOL.md` and `EXECUTION_FROM_POOLS.md`.

**The change.** H2 now reads *“Advanced professional indicators, and information describing the player’s development across the observed window, provide substantial explanatory value alongside traditional football statistics.”* The wording in force from the writing of this plan until 2026-10-11 was *“advanced professional indicators carry substantial explanatory value relative to traditional output statistics”*, operationalised as the single `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` contrast.

**The reason.** A provenance audit established that the restored wording is the formulation already frozen upstream in `PRE_MODEL_RESEARCH_DESIGN.md` §6 (v1 2026-10-05 … v7 2026-10-06), under the heading *“H2 — Advanced and developmental information”*, where the same section records that *“Development is represented in four domains, all retained”*. The downstream operationalisation narrowed that hypothesis by binding it to the NBA paper’s own H2 — which has no developmental analogue — and by reducing it to one family contrast. **The narrowing was never recorded as an intentional scope change:** no sentence in this plan or in the protocol ties `DEVELOPMENT_TREND` to H2 or explains its exclusion, and this register held no entry for it. **This amendment therefore restores an earlier research question; it does not introduce a new post-result hypothesis.** The developmental features were built, selected and SHAP-ranked throughout; only the H2 *test* had lost them.

**What is invalidated.** No model, no fold, no tuning result, no prediction and no SHAP value. Component membership is an E15-level interpretation construct over already-frozen E14 output, so the amendment is satisfied by re-running **E15 only**. E08, E09, E10 and E14 are untouched; TEST is not reopened; no family identity in §17.4 is changed.

**What the amendment does change.** The E15 evidence package, the H2 interpretation rule, and the H2 narrative in `e15_h2/findings/H2_FINDINGS.md`, `E15_REPORT.md` and `RAW_EXECUTION_REPORT.md`. The integrated H2 label is **unchanged at `mixed evidence`**, now for a transparent two-component reason rather than from one contrast: Component A `mixed evidence`, Component D `mixed evidence`.

**Effect on the E18 RAW freeze.** The pre-amendment snapshot carried `root_sha256` `6e6dd9e29b346260eedfed201fcebce6795afaa3a13835d36f0fe66bee41a485`. After both amendments were finalised, E18 was re-run in place; the current hash and the full superseded chain are in `e18_freeze/results/FROZEN.txt`. See the taxonomy entry above. No duplicate results tree was created.

**2026-10-10 — documentation reconciliation after E08/E09, no methodological change.**

| Section | Change | Reason | Result invalidated |
|---|---|---|---|
| none in this document | **No edit.** Every methodological contract covering the executed stages - population and eligibility (§4), positions and cohorts (§5), the POOL contract and both candidate-count facts (§6, §6.1), the three cross-representation invariants (§7), the split and both fold layers (§8), feature selection and the reported-set / tuning / final-model boundary (§9), preprocessing order (§10), imbalance handling and fit-weight routing (§11), all four grids (§12), the single tuning objective and tie-breaks (§13.1-13.2), the metric hierarchy and single-model metric definitions including Accuracy as descriptive-only (§14.1-14.2), and the leakage claim (§4.4) - was checked against the accepted artefacts and matched exactly | reconciliation requested after the E08/E09 block completed | No |
| `EXECUTION_FROM_POOLS.md` E08 §12-13 | Output block rewritten to the accepted layout; an explicit divergence note records that `tuning/.../grid_results.csv` and `run_log.csv` were specified but not produced | the earlier block described a per-(dataset, algorithm) file layout that the accepted run consolidated, and named two artefacts the run did not write | No - every grid was walked in full and verified three independent ways; no downstream step consumes the per-configuration grid |
| `EXECUTION_FROM_POOLS.md` E09 §12-13 | Output list completed: `feature_selection_stability_by_algorithm.csv`, the three by-dataset figures, and the `effective_n`, `mean_support` and `agrees_1e-12` columns | these are produced and gate-checked, but were missing from the explicit output contract - and `effective_n` is the very quantity §14.2 makes mandatory | No |
| `EXECUTION_FROM_POOLS.md` Appendix B | `GRID_POSITION` base stated explicitly as 0-based | `FOLD_INDEX` had its base stated while `GRID_POSITION`, which is the final tie-break in the frozen WINNER rule, did not | No - the base is notation only; the minimum among tied configurations is the same under either base |

No frozen methodological decision was changed, reinterpreted or added. No completed artefact or result was modified. The sealed TEST set was not opened.

**2026-10-10 — two approved decisions on the E08 output-contract gap.**

| Decision | Resolution | Rationale | Result invalidated |
|---|---|---|---|
| E08 per-configuration `grid_results` persistence gap | **Accepted and disclosed. E08 is NOT re-run.** | The complete grids were executed and their integrity independently established three ways; re-running 304,000 inner fits solely to reconstruct a non-consumed audit artefact is not justified | No |
| E10 final tuning grids | **Complete persistence of every `final_tuning_grid/<DATASET_ID>_<ALGO>_grid_results.csv` is now a HARD PRE-TEST PASS condition** (`EXECUTION_FROM_POOLS.md` E10 §14) | so the E08 auditability gap cannot recur; every configuration actually evaluated during final tuning must be persisted completely, and that is verified before the seal is broken | No |

Neither decision alters any methodological choice. Both were approved before E10 began.

**2026-10-11 — E10 reconciliation after execution, no methodological change.**

47 checks of the executed E10 against PLAN §9.4, §13.3, §13.4, §13.5, §14.2 and `EXECUTION_FROM_POOLS.md` E10 and Appendix B returned **ALL MATCH, 0 mismatches** (`03_raw_E10/audit/E10_DOC_RECONCILIATION.json`).

| Section | Change | Reason | Result invalidated |
|---|---|---|---|
| none in this document | **No edit.** Every E10 contract matched execution: the final inner split read from E05 and never regenerated; tuning started from all candidate columns and never from Table B; full frozen grids walked with nothing trimmed; both imbalance arms; the single macro ROC AUC OvR objective; the frozen tie-break reproducing every winner from the persisted grid; the refit on all TRAIN rows with the selector refitting there; AUDIT 09-A passing 64/64 in members, order and digest; the write-once log holding exactly one row per cell; the dtype-aware probability gate; and no model, grid or bundle modified after the test log was written | reconciliation requested after E10 completed | No |
| `EXECUTION_FROM_POOLS.md` E10 §12-13 | Output contract completed to the accepted output set, and the two-module pre-TEST / TEST arrangement recorded | the documented list omitted the undefined-metric register, the checkpoint and log directories, and the three audit records that were produced — the same class of gap already corrected for E08 and E09 | No |

**Correction to this amendment, 2026-10-11.** The E10 reconciliation as first reported contained two factual errors about the pre-TEST gate, corrected here and recorded in full in `03_raw_E10/audit/E10_GATE_PROVENANCE.json`. It stated that 31 assertions ran before the seal was broken; **30 ran, and all 30 passed** — 31 is the current count after a representation-identity assertion was added *after* the TEST evaluation, as a post-E10 reconciliation verification. It also attributed a vacuous assertion to the E10 gate; the E10 gate never contained a representation assertion, and the vacuous check belonged to the separate E08/E09 methodology reconciliation script, where it has now been replaced with a real one (that reconciliation re-runs at 48 checks, ALL MATCH). The original E10 completion report, which stated 30 assertions and 0 failures, was correct. **No methodological consequence:** the authorisation to open the seal rested on 30 substantive, passing checks, including AUDIT 09-A 64/64, complete 32,000-row tuning-grid persistence, and winner re-derivability from disk.

Four further execution-time occurrences were classified **category A — execution or infrastructure detail with no methodological effect** — and are recorded in `03_raw_E10/audit/E10_INFRASTRUCTURE.json` rather than here: deterministic cost-balanced worker sharding; a mid-run worker recycle-threshold adjustment; a float32 JSON serialisation defect in my own summary-writing code that occurred after all 64 evaluations had been persisted; and the consequent decision to verify the persisted outputs from disk rather than re-run any evaluation. **No category-C divergence was found.**

**2026-10-11 — E08/E09 output-contract reconciliation, no methodological change.**

A pre-delivery audit of the outgoing NORMALIZED E08-E09 handoff compared the documented
E08/E09 output contract against the accepted RAW artefacts field by field. Four
descriptive gaps were found, all in `EXECUTION_FROM_POOLS.md` output blocks, and all
corrected there. **No methodological decision, threshold, grid, seed, gate, metric
definition or schema semantic was changed, and no produced artefact was modified or
renamed.** The corrections exist so that the independent NORMALIZED run emits artefacts
with the same names and columns as the accepted RAW run, which is a precondition for the
E19 paired comparison reading both from one schema.

| Section | Change | Reason | Result invalidated |
|---|---|---|---|
| `EXECUTION_FROM_POOLS.md` E08 §12–13 | fold-file placeholders corrected from `<DATASET_ID>_<ALGO>_f<NN>` to `<DATASET_ID>__<ALGO>__f<NN>`; the confusion-matrix header and the `<NN>` padding stated | a `DATASET_ID` contains underscores (`DEF_RS1_2`), so a single-underscore join is not uniquely parseable. The accepted run used `__` at E08 **and** at E10, so the convention is established and unambiguous; only the placeholder in the document was wrong | No — naming of already-written files is unchanged; the document now matches the disk |
| `EXECUTION_FROM_POOLS.md` E09 §12–13 | `undefined_metric_folds.csv` column list corrected to the accepted per-cell aggregate `dataset_id, algorithm, metric, class, n_undefined, n_folds, effective_n`, with an explicit pointer to E08's per-fold `undefined_metric_folds_e08.csv` for the reason string | the documented list was a copy of E08's per-fold register. Both files are produced and both are required; the E09 PASS condition ("no NaN silently dropped, every exclusion appears in the register") is satisfied by the pair, and the per-fold reason was never lost | No |
| `EXECUTION_FROM_POOLS.md` E09 §12–13 | `feature_selection_stability.csv` gains `n_folds_F_finite` in the documented column list | it is produced and it is the denominator of `mean_F`; without it the reported mean is not auditable | No |
| `EXECUTION_FROM_POOLS.md` E09 §12–13 | `feature_selection_stability_by_algorithm.csv` columns stated explicitly as `dataset_id, algorithm, feature, n_folds_retained, n_folds, frac_retained` | the phrase "the same stability definitions resolved per algorithm" is broader than what is produced and than what is meaningful: ANOVA and correlation pruning are algorithm-independent within a fold, so only retention varies by algorithm. Two compliant implementations could have read the old phrasing differently | No |

These are the same class of output-contract gap already corrected for E08, E09 and E10 on
2026-10-10 and 2026-10-11. The reconciliation that found them is recorded in the
pre-delivery audit of `sagi_pool/SAGI_E08_E09_SEND_PACKAGE/`.
