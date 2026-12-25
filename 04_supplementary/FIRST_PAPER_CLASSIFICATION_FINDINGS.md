# First paper — career classification research: key findings

**Supplementary research document 4.2** · compiled 2026-12-24

A substantive account of the completed first paper, which predicts a football player's future
career status from early-career information. Source of record:
[`../01_first_paper_career_classification/P9_paper/manuscript/workspace/`](../01_first_paper_career_classification/P9_paper/manuscript/workspace/)
(chapters 1–7 plus the appendix;
[`FULL_MANUSCRIPT.md`](../01_first_paper_career_classification/P9_paper/manuscript/workspace/FULL_MANUSCRIPT.md)
is regenerated from them).

> **A distinction maintained throughout this document, because the study's central result depends on
> it: discrimination, ranking quality and categorical classification accuracy are three different
> things, and this study separates cleanly only because it reports all three.** Reported metrics are
> preserved exactly as published.

---

## 1. Research question and framing

**Can a professional football player's eventual career status be predicted from information available
in the early seasons of his career, and which features carry that information?**

The motivating observation is that **impressive early performance does not guarantee long-term
success**: one player posts strong statistics in his first seasons without reaching an elite level,
while another develops gradually and eventually achieves a great deal. The study adapts the
methodological framework of Milošević et al. (2026) for predicting NBA career trajectories to
professional football, and extends it in three ways — **separate positional models, developmental
features, and market-value and transfer information.**

### 1.1 Hypotheses

| | hypothesis |
|---|---|
| **H1** | Extending the early-career observation window improves prediction of future career status |
| **H2** | Advanced performance metrics and developmental features are more explanatorily important than traditional metrics |
| **H2B** | Market value and transfer information are prominent and consistent explanatory factors |
| **H3** | Normalising performance metrics by season and position improves predictive performance |

---

## 2. Experimental design

### 2.1 Population and targets

| | |
|---|---|
| players | **2,101** |
| competitions | **8 European competitions**, two competitive tiers |
| seasons | **2015/16 – 2025/26** |
| eligibility | at least **six documented research seasons**, each meeting a playing-time threshold |
| observation window | research seasons 1–5 |
| outcome period | research seasons **6–10** |

**Career classes**, assigned on predefined professional and economic criteria over the outcome period:

| class | players | share |
|---|---:|---:|
| Regular | 1,653 | **78.68%** |
| Elite | 374 | **17.80%** |
| **Superstar** | **74** | **3.52%** |

Domestic professional achievement evidence used to determine career status was restricted to
**Europe's five major leagues**, while input data came from the eight competitions.

### 2.2 The experimental grid

| axis | levels |
|---|---|
| observation window | **RS1, RS1–2, RS1–3, RS1–5** |
| positional group | **goalkeepers, defenders, midfielders, forwards** |
| algorithm | **Logistic Regression, Random Forest, XGBoost, MLP** |
| data representation | **raw** and **normalized** (performance metrics normalised by season and position) |

**128 final models** were trained and evaluated (64 per representation).

Positional group sizes vary by window because a player's group is assigned per window from where he
accumulated the most minutes: goalkeepers **135**, defenders **795–812**, midfielders **655–681**,
forwards **490–507**.

### 2.3 Split, preprocessing and selection

- **One player-level split, roughly 80/20: 1,680 training, 421 held-out test**, stratified on the
  combination of RS1 positional group and future career class. **The split is preserved across all
  four windows and both representations** — a training player is never a test player in any dataset.
- Test set composition: **332 Regular, 74 Elite, 15 Superstar.**
- **Missing values are not imputed at construction**, preserving the distinction between observed and
  unavailable; median imputation happens inside the training pipeline and is **recalculated within
  each fold.**
- **Feature selection in two stages, repeated within every fold**: univariate **ANOVA with an
  F > 0.4 retention rule**, then **removal of one feature from each pair with |Pearson r| > 0.90**,
  keeping the higher F-statistic and breaking ties lexicographically. Candidate counts run 21–41 per
  dataset, and **correlation reduction removed no more than two features in any dataset.**
- Class imbalance addressed with **SMOTE and class weighting**, applied in training only.
- Cross-validation: **8 folds for goalkeepers, 10 for the other groups.**

### 2.4 Evaluation

Two primary metrics, chosen for different purposes:

| metric | what it measures |
|---|---|
| **Macro ROC AUC** | **discrimination** — how well the model ranks members of a class above non-members |
| **Macro Average Precision (AP)** | **identification quality under low prevalence** — complementary, and the more honest metric for the rare Superstar class |

Supplemented by Accuracy, Precision, Recall and F1, both macro-averaged and per class. ROC AUC and AP
are computed per positional group and aggregated with weighting; categorical metrics are computed by
pooling predictions across groups. The **AP baseline from class prevalence is 0.337–0.339**, and all
aggregate results exceed it.

---

## 3. Main results

### 3.1 Aggregate test-set performance

| window | best algorithm (raw) | **ROC AUC** | **AP** | **Macro F1** |
|---|---|---:|---:|---:|
| RS1 | MLP | 0.736 | 0.473 | 0.437 |
| RS1–2 | Random Forest | 0.751 | 0.498 | 0.424 |
| RS1–3 | Random Forest | 0.816 | 0.542 | 0.504 |
| **RS1–5** | **Random Forest** | **0.887** | **0.676** | **0.669** |

The best single configuration is **Random Forest, RS1–5, raw: Macro ROC AUC 0.887, Macro AP 0.676,
Macro F1 0.669, Accuracy 85.04%.** In the normalized representation Random Forest also leads both
primary metrics after five seasons (**ROC AUC 0.884, AP 0.677**), though XGBoost takes Macro F1
(0.602 against 0.566).

**After a single research season, aggregate ROC AUC is approximately 0.72–0.74 for most algorithms** —
some ability to distinguish career classes, but far short of what accumulated information provides.

### 3.2 H1 — the observation-window effect (the study's central finding)

Averaged across the four algorithms:

| observation window | raw ROC AUC | raw AP | normalized ROC AUC | normalized AP |
|---|---:|---:|---:|---:|
| RS1 | 0.7285 | 0.4673 | 0.7180 | 0.4689 |
| RS1–2 | 0.7413 | 0.4878 | 0.7451 | 0.4831 |
| RS1–3 | 0.8053 | 0.5385 | 0.8023 | 0.5461 |
| **RS1–5** | **0.8535** | **0.6014** | **0.8551** | **0.6063** |

**A consistent increase at every transition, for both metrics and both representations.** Mean ROC
AUC rises from **0.7285 to 0.8535** and mean AP from **0.4673 to 0.6014**.

**Verdict: consistent support for H1** — with three qualifications the study states itself:

1. **Not every individual model improved at every step.** In raw, moving from one to two seasons,
   Logistic Regression's ROC AUC and MLP's AP both declined. All four algorithms did improve in both
   metrics between the shortest and longest windows.
2. **The pattern differs by position.** Improvement is particularly consistent for midfielders;
   defenders show a *decline* from one to two seasons before improving in the longer windows.
3. **Extending the window also moves the prediction point.** The improvement reflects the advantage of
   having more information *at a later stage*, and **does not imply that the same performance could be
   achieved at an earlier prediction point.** This is an important caveat for anyone reading the
   result as "more data is better".

Developmental features only become available from the two-season window, so improvement in the three-
and five-season windows **cannot be attributed to their introduction alone.**

### 3.3 Performance by position

Best RS1–5 results per group (raw unless noted):

| group | players | test set | best algorithm | ROC AUC | AP |
|---|---:|---:|---|---:|---:|
| Goalkeepers | 135 | 27 (2 Superstar) | Random Forest | **0.926** (0.944 normalized) | 0.757 (0.820 normalized) |
| Defenders | 795–812 | 163 (4 Superstar) | Random Forest | 0.858 (0.867 normalized) | 0.546 (0.560 normalized) |
| Midfielders | 655–681 | 130 (4 Superstar) | Random Forest | **0.901** | 0.600 |
| Forwards | 490–507 | 101 (5 Superstar) | Random Forest / XGBoost | **0.907** (RF) | **0.837** (XGB) |

The forwards' **AP of 0.837** is the highest Macro Average Precision among the 64 position × window ×
algorithm models in the raw representation.

**The study explicitly declines to rank the positions**: the groups differ in size, class composition
and feature space, and the values come from a single test set, so *"the metric values alone do not
establish that one positional group can be predicted more reliably than another under all
conditions."* Goalkeeper results in particular rest on 27 test players of whom **two** are Superstar.

A notable pattern: **Logistic Regression is competitive when information is scarce.** Among forwards
after one season it led both primary metrics (ROC AUC 0.7931, AP 0.6274), indicating a linear model
can match more complex ones when early-career information is limited.

### 3.4 Discrimination against categorical identification — the most important finding

**This is where the study's careful metric separation pays off, and it is the result most likely to
be misreported if the distinction is collapsed.**

Random Forest, RS1–5, raw, by class and position:

| position | class | n | Precision | Recall | F1 | **ROC AUC** | AP |
|---|---|---:|---:|---:|---:|---:|---:|
| Goalkeepers | Regular | 18 | 1.000 | 0.944 | 0.971 | 0.982 | 0.992 |
| Goalkeepers | Elite | 7 | 0.833 | 0.714 | 0.769 | 0.836 | 0.695 |
| Goalkeepers | **Superstar** | 2 | 0.500 | 1.000 | 0.667 | 0.960 | 0.583 |
| Defenders | Regular | 138 | 0.917 | 0.957 | 0.936 | 0.823 | 0.951 |
| Defenders | Elite | 21 | 0.526 | 0.476 | 0.500 | 0.782 | 0.360 |
| Defenders | **Superstar** | 4 | **0.000** | **0.000** | **0.000** | **0.967** | 0.325 |
| Midfielders | Regular | 99 | 0.908 | 0.899 | 0.904 | 0.918 | 0.972 |
| Midfielders | Elite | 27 | 0.563 | 0.667 | 0.610 | 0.881 | 0.661 |
| Midfielders | **Superstar** | 4 | **0.000** | **0.000** | **0.000** | **0.905** | 0.167 |
| Forwards | Regular | 77 | 0.944 | 0.870 | 0.905 | 0.894 | 0.961 |
| Forwards | Elite | 19 | 0.583 | 0.737 | 0.651 | 0.850 | 0.625 |
| Forwards | **Superstar** | 5 | 0.667 | 0.800 | 0.727 | 0.977 | 0.863 |

> **For defenders and midfielders, the Superstar class has ROC AUC of 0.967 and 0.905 alongside
> Recall and F1 of exactly zero.**

**Not one of the four Superstar defenders or four Superstar midfielders was categorically identified,
while the models ranked them well above their peers.** ROC AUC asks how effectively a model *orders*
Superstar players above others; F1 depends on the class actually *predicted*. A model can rank a
Superstar highly and still assign him to Elite when Elite's predicted probability is larger. **No
dedicated decision-threshold adjustment for rare classes was performed.**

Aggregated: Random Forest in RS1–5 raw **identified 6 of 15 Superstar players — Recall 40% — while
achieving Accuracy of 85.04%.** Of the nine missed, **eight were classified as Elite and one as
Regular**, so the misses were mostly near-misses into the adjacent class.

**Class difficulty is cleanly ordered:** Regular is identified well (F1 **0.904–0.971** across
groups), Elite is harder (F1 **0.500–0.769**), and Superstar varies drastically by group (F1 0.000 to
0.727).

**The small-sample caveat is severe and the study states it plainly.** With four Superstar players in
a test group, one additional correct identification moves Recall by **25 percentage points**; among
goalkeepers each of the two represents **50 points**. *Neither zero Recall nor 100% Recall in such
groups supports stable conclusions.* SMOTE and class weighting help with the learning problem but
**cannot substitute for genuine Superstar examples.**

### 3.5 Algorithm comparison — descriptive lead, limited statistical evidence

Datasets in which each algorithm achieved the highest score (16 datasets per metric per
representation):

| algorithm | raw ROC AUC | raw AP | normalized ROC AUC | normalized AP |
|---|---:|---:|---:|---:|
| Logistic Regression | 1 | 2 | 2 | 1 |
| **Random Forest** | **11** | **6** | **7** | 3 |
| XGBoost | 2 | 4 | 6 | **7** |
| MLP | 2 | 4 | 1 | 5 |

**Random Forest leads most often in ROC AUC, particularly in raw (11 of 16); XGBoost is more
prominent in AP in normalized (7 of 16).** There is a descriptive advantage for tree-based models but
**no dominance by any single algorithm** — the leader varies by position, window, representation and
metric.

**The statistical test does not support an algorithm ranking.** Friedman tests on cross-validation
folds, 32 per representation (16 per metric), Holm-corrected:

| metric | tests | significant in raw | significant in normalized |
|---|---:|---:|---:|
| Macro ROC AUC | 16 | **1** | 0 |
| Macro F1 | 16 | 0 | 0 |

**Exactly one of 64 tests survived correction**: forwards in RS1–3 for Macro ROC AUC, χ² = 17.16,
Holm-adjusted p = 0.0105. Nemenyi post hoc showed Random Forest significantly better than Logistic
Regression (p = 0.0016) and MLP (p = 0.0030), with **no significant difference from XGBoost**.

**The study is careful here:** a lack of significance does not establish equivalence, and *"a
descriptive lead does not establish the statistical superiority of an algorithm."* No significance
tests were conducted for H1, H2, H2B or H3.

### 3.6 H2 — advanced and developmental features: mixed support

**Advanced metrics show no overall advantage over traditional ones.** Mean importance rank
percentiles: advanced **0.4442** against traditional **0.4785** in raw; **0.4351** against **0.4816**
in normalized.

Model-level paired differences (positive favours advanced):

| positional group | raw | normalized |
|---|---:|---:|
| Goalkeepers | +0.0067 | **+0.1158** |
| Defenders | **+0.1192** | +0.0512 |
| Midfielders | −0.1289 | −0.1150 |
| Forwards | −0.1175 | **−0.1666** |
| **all models** | **−0.0301** | **−0.0287** |

**Advanced metrics are more prominent for defenders and goalkeepers; traditional metrics for
midfielders and forwards.** Notable advanced features for defenders: progressive pass accuracy,
possession-adjusted interceptions, defensive duel success rate. Notable traditional features: shots
per 90, non-penalty goals, passes into the penalty area.

**Developmental features scored below traditional metrics overall** (raw 0.4303 against 0.4785;
normalized 0.4450 against 0.4816), **but their importance rises with the observation window**:

| window | raw | normalized |
|---|---:|---:|
| RS1–2 | 0.3854 | 0.399 |
| RS1–3 | 0.4359 | 0.468 |
| RS1–5 | **0.4588** | 0.461 |

Prominent examples: changes in clean-sheet rates for goalkeepers, changes in interceptions and
progressive passing for midfielders, changes in xG and dribbling for forwards. **Features describing
changes in competitive level had relatively low importance.**

**Verdict: mixed support for H2.** This differs from the NBA study, where advanced efficiency metrics
(PER, Win Shares) were consistently prominent. **The study's own constraint on this result is
important: SHAP describes contributions to predictions from trained models. Because no
feature-family ablation with retraining was performed, the rankings do not establish that these
features independently improved predictive performance.**

### 3.7 H2B — market value and transfers: the most prominent family

| feature family | raw | normalized |
|---|---:|---:|
| **Market value and transfers** | **0.6241** | **0.6263** |
| Demographic and physical | 0.5902 | 0.5962 |
| Participation and competitive context | 0.5326 | 0.5363 |
| Traditional performance metrics | 0.4785 | 0.4816 |
| Developmental features | 0.4527 | 0.4623 |
| Advanced performance metrics | 0.4442 | 0.4351 |

**First in both representations**, with a mean model-level advantage of **0.1578** over traditional
metrics in raw, and **at least one feature from the family among the top three in 47 of 48 models.**

Most of this is one feature: **`mv_log_last_horizon`**, the most recent market value observed in the
window — **selected in all 16 datasets, among the top three in 47 of 48 models, mean importance rank
percentile 0.9820.**

**Verdict: consistent support for H2B as to explanatory prominence — with a declared confound.**
Market value also enters some of the criteria defining the career classes. Although predictor and
outcome are temporally separated, **a partial conceptual overlap remains**, and the study concludes
its prominence *"should not be considered evidence that economic information independently
contributes to the prediction of professional success."* (This finding is the point of departure for
supplementary document 4.1.)

### 3.8 H3 — normalisation: mixed and partial support

| comparison level | metric | mean difference (normalized − raw) | positive |
|---|---|---:|---:|
| 16 aggregate results | Macro ROC AUC | **−0.0020** | 9 of 16 |
| 16 aggregate results | Macro AP | **+0.0023** | 8 of 16 |
| 64 position-specific models | Macro ROC AUC | **−0.0026** | 33 of 64 |
| 64 position-specific models | Macro AP | **+0.0034** | 32 of 64 |

**Raw holds a small advantage in ROC AUC, normalized a small advantage in AP**, and in **17 of 64**
comparisons the two metrics moved in opposite directions. **No combination of window and metric
showed a uniform direction across all four algorithms.**

By position: defenders gain in both metrics (ROC AUC improves in **13 of 16** comparisons); forwards
decline in both, especially AP (−0.0208); goalkeepers and midfielders split by metric. By algorithm,
**XGBoost is the only one improving in both** (+0.0051 ROC AUC, +0.0156 AP).

**The effect is not stable between evaluation stages.** Cross-validation showed normalized ahead in
both metrics (+0.0036, +0.0034), the test set did not; **the direction of change matched between the
two stages in only 22 of 64 datasets for ROC AUC and 26 of 64 for AP.**

At the player level, over **6,736 matched prediction pairs**: normalization **corrected 266** previously
wrong predictions but **broke 301** previously correct ones — a net **35 fewer correct predictions**.

**But the selected features and their importance were highly stable across representations**:
identical feature lists in **8 of 16** datasets, mean Jaccard **0.9627**; the same feature ranked first
in **42 of 48** paired models; mean Spearman correlation between rank percentiles **0.774**; and the
ordering of the six feature families was unchanged.

**Verdict: mixed and partial support for H3.** Normalisation helps in specific conditions — defenders,
XGBoost — but was **not shown to improve predictive performance in general.** The comparison was
descriptive; **no significance test was performed**, so neither an advantage nor equivalence is
established.

### 3.9 Misclassification analysis

Across 6,736 held-out classification events in raw, three non-overlapping Superstar-related error
types:

| window | Superstar → Regular | Superstar → Elite | Regular → Superstar | total |
|---|---:|---:|---:|---:|
| RS1 | 18 | 26 | 59 | **103** |
| RS1–2 | 11 | 37 | 48 | 96 |
| RS1–3 | 3 | 38 | 43 | 84 |
| **RS1–5** | 6 | 29 | 24 | **59** |
| total | 38 | 130 | 174 | **342** |

**Errors fall with window length — 103 to 59** — with the sharpest falls in the most severe types:
Superstar misread as Regular drops from 18 to 6, and Regular over-predicted as Superstar from 59 to
24. **But Elite/Superstar confusion remains common even in the longest window**, consistent with §3.4.

Algorithms err differently: **Logistic Regression over-predicts Superstar; Random Forest
under-predicts it**, missing more genuine Superstars by calling them Regular — a direct illustration
of the trade-off in identifying a rare class.

Individual cases (normalized): **Rúben Dias** (Superstar, consistently predicted Elite),
**Martin Ødegaard** and **Thibaut Courtois** (Superstar, sometimes predicted Regular or Elite) in one
direction; **Dan-Axel Zagadou** and **Daniele Rugani** (Regular, sometimes predicted Superstar) in the
other. These illustrate error patterns only — **no causal examination of later development, playing
time or competitive level was performed for any individual.**

---

## 4. Summary against the hypotheses

| hypothesis | main finding | conclusion |
|---|---|---|
| **H1** — observation window | consistent improvement in mean aggregate performance across all windows, both representations and both primary metrics, with exceptions in individual models | **consistent support** |
| **H2** — advanced metrics and development | importance varies by position and feature type; no general advantage over traditional metrics | **mixed support** |
| **H2B** — market value and transfers | high and consistent explanatory prominence, especially the most recent observed market value | **consistent support for explanatory prominence** |
| **H3** — seasonal and positional normalisation | improvements in some configurations, declines in others, no consistent overall advantage | **mixed and partial support** |

---

## 5. Limitations

1. **Class imbalance is severe.** Superstar is 74 players (3.52%), 15 in the test set, split further
   across four positional models. Goalkeepers have 135 players and **two** test Superstars. SMOTE and
   class weighting cannot replace genuine minority observations, and metrics for Superstar are
   sensitive to individual players.
2. **Survivorship bias.** Only players with at least six documented research seasons are included,
   excluding short or sparsely documented careers. **The bias was not quantified by sensitivity
   analysis**, so results apply to the eligible population.
3. **Incomplete and unequal follow-up — a substantial effect.** **1,723 of 2,101 players had fewer
   than five observed outcome seasons.** Superstar prevalence rises from **0.34%** among players with
   one observed outcome season to **11.90%** among those with five — roughly a **35-fold difference**;
   the Elite figures are 5.30% and 38.36%, a 7.24-fold difference. **The study may therefore
   underestimate career status for some players**, and these associations are explicitly *not*
   presented as causal. (Because both representations share the outcome definition and population,
   this does not explain raw-versus-normalized differences.)
4. **The career-class definition is one research conception of success**, not success itself. Regular
   is a residual class containing diverse trajectories, and **market value appears in some outcome
   criteria**, creating the overlap noted in §3.7.
5. **RS1 is the first *observed* season, not necessarily the professional debut** — the data begin in
   2015/16.
6. **Scope asymmetry**: input data from eight competitions across two tiers, but achievement evidence
   for career status restricted to Europe's five major leagues. This limits generalisability to other
   leagues and career pathways.
7. **Supplementary sources are incomplete** — injuries, transfers and individual achievements do not
   have consistent coverage for all players and seasons.
8. **Positional groups are not homogeneous** — defensive and attacking midfielders sit in one group —
   and a player's group can change between windows.
9. **Feature selection was ANOVA plus correlation reduction only**; interactions were not examined and
   alternative methods might yield different subsets and results.
10. **No external validation.** No new player population and no separate future cohort were used, so
    generalisability beyond the study population is not directly established.
11. **A normalisation leakage caveat, disclosed by the study.** The season-and-position reference
    distributions were computed **before** cross-validation rather than within folds, and **included
    unlabeled observations from players later assigned to the held-out test set.** Career outcome
    labels were not used, but **the potential influence of this shared reference information was not
    independently quantified** — a limitation to carry when reading the raw/normalized comparison.
12. **No probability calibration, no decision-threshold adjustment for minority classes, and no
    ordinal-classification algorithms** were evaluated — all three are directly relevant to the
    discrimination-versus-identification gap in §3.4.
13. **SHAP explains predictions, not causes.** Without feature-family ablation and retraining, the
    rankings cannot establish independent contribution to predictive performance.

---

## 6. Conclusions, and what they are good for

1. **Meaningful predictive information does exist in early-career data**, and performance rises
   consistently as information accumulates — mean ROC AUC **0.7285 → 0.8535**, mean AP
   **0.4673 → 0.6014**. (H1)
2. **But the improvement is partly a matter of predicting later.** A longer window moves the
   prediction point forward; it does not show that the same accuracy is available earlier.
3. **Ranking ability substantially exceeds categorical identification for rare classes.** The
   headline case — **ROC AUC 0.967 with Recall 0.000** for Superstar defenders — is the single most
   important methodological result, and it means **a reported ROC AUC must never be presented as the
   ability to *find* superstars.** The model at 85.04% accuracy found **6 of 15**.
4. **Near-misses dominate the failures**: eight of the nine missed Superstars were called Elite.
5. **No algorithm wins.** Random Forest leads descriptively, but **1 of 64 Friedman tests survives
   correction.** Algorithm choice is dataset- and metric-dependent.
6. **Feature importance is position-dependent**, which is a direct argument for the position-specific
   modelling this project carries forward into its feature-engineering work.
7. **Economic information dominates the explanations — and is confounded with the outcome
   definition.** This is the honest finding that motivates building an independent professional-level
   measure (supplementary document 4.1).
8. **Normalisation is not a general improvement**, though the *features selected* are highly stable
   between representations (Jaccard 0.9627).

**For the paper and presentation**, the defensible framing is: *the study establishes that early-career
information supports useful discrimination between career trajectories, that this improves with
accumulated seasons, and that the hardest and most practically important task — identifying the rare
future superstar categorically — remains unsolved, with a measured gap between ranking quality and
categorical accuracy.*

**What it does not establish:** that any algorithm is superior, that normalisation helps, that advanced
metrics beat traditional ones, that market value contributes independently of how success was
defined, or that the findings generalise beyond the eligible population and the eight competitions.

---

## 7. Sources

| chapter | content drawn on |
|---|---|
| `CH1_Introduction.md` | motivation and research question |
| `CH4_Dataset_Construction.md` | population, classes, follow-up distribution |
| `CH5_Experimental_Design.md` | split, preprocessing, feature selection, metrics, statistical protocol |
| `CH6_Results_and_Discussion.md` | all results tables 10–29 |
| `CH7_Conclusions.md` | conclusions, contributions, limitations, future directions |
| `APPENDIX.md` | supporting detail |

Reference framework: Milošević et al. (2026), NBA player career trajectories with machine learning.
All metrics above are transcribed exactly as published in the manuscript workspace, which is the
single active source of record; the `MANUSCRIPT_2026-10-23/` directory is historical and must not be
treated as authoritative.
