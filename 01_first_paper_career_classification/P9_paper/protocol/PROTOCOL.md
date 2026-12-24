# Experimental Protocol — football career-trajectory study

### The frozen, pre-specified protocol from the 16 final POOL files through to the representation comparison

| | |
|---|---|
| Status | **FROZEN at approval.** Any later change is a logged protocol amendment: dated, with a reason, in `AMENDMENTS.md`. |
| Methodological authority | The published NBA paper — Milošević, Milošević, Milenković, Dragović, Rakićević, Zukanović, *From rookie to contract extension: Modeling NBA player career trajectories with machine learning*, Journal of Sports Analytics, DOI 10.1177/22150218261484000. |
| Secondary source | The authors' public implementation, `github.com/DejanMilosevic/nba-player-career-ml` (7 notebooks, `utils.py`, 4 data CSVs). Used **only** where the paper is silent. A verbatim copy and the verification log live in `00_protocol_and_config/nba_source_evidence/`. |
| Conflict rule | Where paper and code conflict, the **paper** governs; the discrepancy is documented in the manuscript. |
| Provenance labels | **A** — directly from the published paper. **B** — code-resolved detail where the paper is silent. **C** — necessary football/project adaptation. |
| Prohibition | No procedure is shortened, no grid trimmed, no architecture dropped, no fold removed and no analysis omitted for runtime reasons. |

---

# 1. Governing methodological principle

The objective is a study describable as a **direct methodological adaptation of the published NBA career-trajectory study**. Decisions are made in a strict order:

1. **If the published paper explicitly specifies it → follow the paper.** This holds even where the public implementation differs.
2. **If the paper is silent and the public implementation clearly resolves it → follow the implementation**, and record the code location.
3. **If paper and implementation conflict → document the discrepancy and follow the paper.** Never silently substitute the code's behaviour for an explicitly published method.
4. **If neither specifies it → make the smallest necessary pre-registered adaptation**, justify it, and label it **C**.

Priority among competing concerns:

1. faithful correspondence with the published methodology;
2. leakage-free statistical validity;
3. transparent, minimal football adaptation;
4. computational convenience — last, and only after the three above are preserved.

**The manuscript never attributes a category-C choice to the NBA authors.**

## 1.1 The frozen upstream design

The population, target, competition universe, Research-Season clock and horizons were decided and frozen **before** this protocol and are **not reopened here**. They are recorded so the experiment is self-describing; the authoritative documents are `PRE_MODEL_RESEARCH_DESIGN.md` and `PRE_AGG_TO_POOL_HANDOFF.md`, both frozen.

```
COMPETITION UNIVERSE     8 competitions, 2 tiers, study period 2015/16 - 2025/26
  Tier 1 (Top Five)      Premier League · La Liga · Serie A · Bundesliga · Ligue 1
  Tier 2                 Eredivisie · Primeira Liga · Championship
  input universe         all eight          outcome universe  Top Five only

QUALIFYING RESEARCH SEASON
  >= 450 league minutes in a senior first-team competition inside the universe
  reserve, B, academy and youth football excluded

ELIGIBILITY              >= 6 qualifying Research Seasons inside the universe

RESEARCH-SEASON CLOCK    RS1 = the player's first qualifying season in the universe;
                         the index is the dense rank of the qualifying calendar year, so
                         Research Seasons are consecutive in the INDEX but not necessarily
                         in calendar time. Calendar gaps are real and never filled.
                         Left-truncation at 2015/16 is documented, not corrected -- hence
                         the feature name age_at_first_observed_rs.

INPUT HORIZONS           RS1 · RS1-2 · RS1-3 · RS1-5        (all four equal, §14)

TARGET WINDOW            Research Seasons 6-10, or RS6 -> last available season when fewer
                         than ten exist. Disjoint from every input horizon BY CONSTRUCTION:
                         inputs end at RS5 at the latest, the target begins at RS6.

TARGET                   final_class in {Regular, Elite, Superstar}
                         N = 2,101   Regular 1,653 (78.68%) · Elite 374 (17.80%)
                                     · Superstar 74 (3.52%)       ratio 1 : 5.1 : 22.3

MODELING SPACES          four position-specific candidate feature spaces
                         GK · DEF · MID · FWD,  assigned per horizon by dominant minutes
```

**The precise leakage claim.** No RS6+ outcome measurement, target-window statistic, target-derived feature, or other future information enters the predictor matrix **X**. `final_class` is used **only as the supervised response `y`** where methodologically required — for stratified splitting and fold construction, ANOVA feature screening, hyperparameter scoring, model fitting and evaluation. It is **never an input feature** and **never participates in feature construction**.

The target window begins at RS6; every predictor ends at RS5 at the latest; the separation is structural, not enforced by a filter.

Three clarifications, because the distinction matters and an imprecise claim would be false:

- **Supervised selection and tuning use `y`, and that is not leakage.** ANOVA screening is a supervised test, stratification reads the labels, the tuning score requires `y`, and fitting obviously requires `y`. What makes these leakage-free is *which rows'* labels are used: only the rows in the current fit scope — inner-training during tuning, outer-training at refit, the full 80% for the final model. Validation and test labels are never read for any of these purposes.
- **SHAP explains the fitted model from X.** `final_class` is not an explanatory input to any explainer; the SHAP analysis sees only the final feature space and the model's own output.
- **Leakage would be** future or held-out information entering **X**, or held-out outcomes influencing a training decision. Neither occurs: §6.4 keeps selection inside the fit scope, §12.2 makes a second test evaluation structurally detectable, and every stage gate scans its artefacts for test identifiers.

**Position switching.** A player's position cohort is assigned per horizon from dominant minutes, so a player may sit in different cohorts at different horizons. This is a property of the frozen design, not a defect. It is handled consistently and explicitly at three points: the split stratifies on the **RS1** cohort and is frozen at player level (§4.2); per-position horizon comparisons carry a standing cohort-composition caveat (§14.2); and the overall horizon comparison carries the strata caveat of §14.2 while still comparing the same individuals.

Stage 01 verifies the frozen counts before anything else runs.

## 1.2 The football correspondence

| NBA study | This study |
|---|---|
| Rookie season | RS1 |
| — | RS1–2 (**C**, a full and equal horizon, not an appendix) |
| First three seasons | RS1–3 |
| First five seasons | RS1–5 |
| Rotation Player | Regular |
| High-Impact Starter | Elite |
| Elite Player | Superstar |
| One common feature space | Four position-specific feature spaces (**C**) |
| 3 temporal datasets | 16 datasets = 4 positions × 4 horizons (**C**) |

## 1.3 The evaluation-metric hierarchy

The paper states that ROC AUC and PR AUC were the metrics selected for evaluating and comparing the algorithms. That structure is preserved, and it is kept **separate** from the tuning objective.

**Co-primary predictive-performance metrics** — used for **algorithm comparison** and for the **performance-based hypotheses H1 and H3** (**A**). H2 is **not** evaluated from these: it rests solely on the frozen SHAP evidence package of §15.5–15.6.

```
Macro ROC AUC (OvR)
Macro Average Precision (AP)
```

**PR terminology, frozen.** Precision-recall performance is operationalised throughout as **Average Precision (AP)**, computed with `sklearn.metrics.average_precision_score`, **matching the source implementation** (`utils.py` calls `average_precision_score(y_test, y_pred_proba, average="macro")`). Where the paper says "PR AUC", our operational quantity is AP. The protocol makes **no claim** that AP and a numerically integrated (for example trapezoidal) area under a precision-recall curve are identical estimators; they are related summaries of the same curve and we report the one the source computes.

For an overall cross-position result these become their position-stratified forms (§13.2):

```
position-stratified Macro ROC AUC                                       (§13.2.2)
position-stratified Macro AP, always with its prevalence baseline        (§13.2.3)
```

**Secondary metrics** — always computed and reported, never hypothesis-primary:

```
Macro F1 · Precision · Recall · class-specific values of all metrics
Accuracy  (descriptive only, never a comparison criterion)
```

**The tuning objective is distinct and single.**

```
TUNING OBJECTIVE      Macro ROC AUC (OvR)  -- one criterion, all algorithms (§11.1, C)
EVALUATION EVIDENCE   Macro ROC AUC  AND  Macro AP  -- co-primary, for algorithm
                      comparison and for H1 / H3 only  (A)
```

There is no need and no attempt to optimize against two objectives: a single tuning criterion keeps model selection comparable across algorithms, while the performance-based evidence rests on both published primary metrics. **Neither co-primary metric may be dropped, demoted or substituted after any result is seen.**

**Scope.** The co-primary pair governs algorithm comparison (§11, Stage 11), H1 (§14) and H3 (§18). **H2 is evaluated only from the SHAP evidence package** (§15.5, §15.6) and never from these metrics — it is a question about which predictors matter, not about how well a model predicts.

## 1.4 Hypotheses

**H1 — predictive performance improves as more early-career information becomes available.** Directional. Sequence RS1 → RS1–2 → RS1–3 → RS1–5.

- **Evidence: both co-primary metrics**, in their overall position-stratified forms.
- Contrasts reported: RS1 → RS1–2, RS1 → RS1–3, RS1 → RS1–5, per algorithm, for each co-primary metric.
- Secondary: Macro F1, per-class values, position-specific results.
- Interpretation pre-specified in §14.3. **Monotonicity is a descriptive result to observe, never an assumption or a selection rule.**

**H2 — advanced professional indicators, and information describing the player’s development across the observed window, provide substantial explanatory value relative to traditional/basic professional statistics.** Evaluated **through SHAP only** (§15), paralleling the paper’s treatment of PER and WS. **There is no advanced-feature ablation experiment.** Feature families are frozen **before any SHAP value is computed**. H2 has **two components** — **A**, advanced-current information, and **D**, development across the observed window — which are evidenced separately and then read together.

> **Amendment 2026-10-11 (see §26).** This restores the formulation frozen upstream in `PRE_MODEL_RESEARCH_DESIGN.md` §6. The wording in force until 2026-10-11 was the narrower *"advanced professional indicators carry substantial explanatory value relative to traditional output statistics"*, which dropped the developmental half of the already-frozen input-side hypothesis. That narrowing was never recorded as an intentional scope change. **This is a restoration of the earlier research question, not a new post-result hypothesis.** **There is no advanced-feature ablation experiment.**

- Evidence: the pre-specified family-level SHAP summaries of §15.5, contrasting `ADVANCED_PERFORMANCE` against `TRADITIONAL_OUTPUT` using the frozen `FEATURE_FAMILY_MAP.csv` (§15.4).
- Feature families are frozen in stage 00, **before any SHAP value is computed**.
- Interpretation pre-specified in §15.6.

**H3 — the context-adjusted representation *improves* predictive performance relative to the unadjusted representation.** Directional, matching the paper's own directional H3.

- **Evidence: both co-primary metrics**, matched across representations.
- Comparisons: paired deltas for every `position × horizon × algorithm` cell and for every `horizon × algorithm` overall result.
- Secondary: F1, per-class metrics, feature-set differences, SHAP differences, configuration and imbalance-arm differences, misclassification patterns.
- Evaluated only after both experiments are frozen. Interpretation pre-specified in §18.4.

**No evaluation metric's status may change after any result is seen.** The co-primary pair is fixed here, in advance; H1 and H3 are interpreted from both of them together, H2 from its own frozen SHAP package, and all three from the full pre-specified evidence rather than from a single number.

---

# 2. Research workspace

```
academic_research/
├── data/pre_model_raw/            FROZEN INPUT, checksummed, never modified
├── data/pre_agg/                  FROZEN upstream artefacts
├── PRE_MODEL_RESEARCH_DESIGN.md   FROZEN
├── PRE_AGG_TO_POOL_HANDOFF.md     FROZEN
│
├── 00_protocol_and_config/            this document, config, seeds, grids, defaults, source evidence
├── 01_pool_audit/                     POOL audit + checksums
├── 02_modeling_data_preparation/       X / y / keys separation, label order frozen
├── 03_train_test_split/                player-level 80/20, seed 42        <- SHARED ARTEFACT
├── 04_feature_selection_machinery/     the selector + ANOVA selectivity report  <- TECHNICAL GATE
├── 05_final_feature_sets/              selector on the full 80% -> Table B (reporting only)
├── 06_fold_and_pipeline_setup/         outer folds + inner splits persisted by ID; 8 pipelines
├── 07_outer_cv_inner_tuning/           the nested experiment
├── 08_cv_results/                      Table C + selection-stability table
├── 09_final_models_test_evaluation/    final tuning from candidates -> one test evaluation
├── 10_overall_horizon_results/         pooled held-out metrics per horizon (primary H1)
├── 11_algorithm_comparison/            per-cell algorithm ranking
├── 12_horizon_comparison_H1/           overall + per-position horizon curves
├── 13_shap_explainability/             SHAP values and Top-3 figures
├── 14_shap_feature_ranking_H2/         Top-5 tables and both NBA rank perspectives
├── 15_misclassification_analysis/      extreme-error analysis
├── 16_statistical_model_comparison/    Friedman + Holm + Nemenyi
├── 17_experiment_summary/              frozen result package + artefact manifest
└── 18_representation_comparison_H3/    pre-specified here, executed after both packages freeze
```

Every stage folder has the same internal shape:

```
NN_stage_name/
├── README.md          purpose, inputs, methodology, outputs, results, decisions, deviations
├── code/              the Python for this stage
├── config_used.json   resolved config snapshot actually used
├── outputs/           CSV / JSON results
├── figures/           PNG + PDF
├── audit/             validation reports; every gate must PASS
└── logs/              run log with timestamps, seeds, library versions, wall time
```

---

# 3. Stages

## Stage 00 — `00_protocol_and_config`

**Purpose.** Freeze every parameter before any result is seen, so that both representations execute an identical procedure.

**Inputs.** This document; the NBA paper; the downloaded public implementation.

**Operations.**
- Install this document as `PROTOCOL.md`.
- Write `config.py` and `experiment_config.json` containing: `TEST_FRACTION=0.20`, `GLOBAL_SEED=42`, `INNER_VAL_FRACTION=0.20`, `ANOVA_F_THRESHOLD=0.4`, `CORR_THRESHOLD=0.90`, `TUNING_METRIC='macro_roc_auc_ovr'` (the single tuning objective), `CO_PRIMARY_METRICS=['macro_roc_auc_ovr','macro_average_precision']`, `SECONDARY_METRICS=['macro_f1','precision','recall','accuracy']`, `SHAP_ADDITIVITY={'hard':{'atol':1e-2,'rtol':1e-2},'diagnostic':{'atol':1e-6,'rtol':1e-5}}`, `CLASS_ORDER=['Regular','Elite','Superstar']`, the four complete grids (§9), the two imbalance arms, the **empty** concept-preference table, the tie-break orders (§11.2), the metric set (§13), the SHAP configuration (§15), the statistical configuration (§17), and the 16 dataset identifiers.
- Write the shared library: `common/io.py`, `common/selector.py`, `common/pipelines.py`, `common/metrics.py`, `common/plotting.py`.
- Write **`FEATURE_FAMILY_MAP.csv`** — the frozen conceptual family of every candidate feature in every position (§15.4), created **before any SHAP value exists**, and validated against the 16 POOL headers.
- Install and pin: `numpy`, `pandas`, `scikit-learn`, `scipy`, `xgboost`, `shap`, `imbalanced-learn`, `scikit-posthocs`, `tensorflow`, `scikeras`, `matplotlib`, `seaborn`, `joblib`.
- Record `environment_lock.json`: all library versions, Python version, OS, CPU, thread settings, determinism flags, and the XGBoost `booster.save_config()` capture of the resolved `tree_method` / `updater` / `objective` on this platform.
- Copy `nba_source_evidence/`: `utils.py`, the six extracted notebook code files, and `SOURCE_VERIFICATION.md`.

**Outputs.** `PROTOCOL.md`, `config.py`, `experiment_config.json` + SHA-256, `environment_lock.json`, `requirements-experiment.txt`, `common/`, `FEATURE_FAMILY_MAP.csv` + SHA-256, `nba_source_evidence/`, `AMENDMENTS.md` (empty).

**Hard gates.** Every library imports. Config hash recorded. `shap`, `imbalanced-learn`, `scikit-posthocs`, `tensorflow`, `scikeras` present. **`FEATURE_FAMILY_MAP.csv` classifies every candidate feature of every position exactly once, with no unmapped feature and no map entry that is not a candidate feature** — asserted against the POOL headers.

---

## Stage 01 — `01_pool_audit`

**Purpose.** Protocol Step 1 — quality control of all 16 POOLs. **No feature is removed here.**

**Inputs.** `data/pre_model_raw/{GK,DEF,MID,FWD}_{RS1,RS1_2,RS1_3,RS1_5}_RAW.csv` (read-only); `DATASET_MANIFEST.csv`; `FEATURE_MANIFEST.csv`.

**Operations.** Per dataset: position, horizon, N, class counts and proportions, candidate MODEL_FEATURE count, per-feature missing rate, min/max/mean/median/SD, constant and near-constant detection, target distribution. Globally: SHA-256 of each POOL; `wyscout_id` uniqueness within each dataset; every player has exactly one `final_class` across all appearances; the audit block is exactly the documented 7/8/9/11 columns per horizon; the register of players whose position cohort differs between horizons.

**Outputs.** `pool_inventory.csv`, `feature_descriptives.csv`, `missingness.csv`, `near_constant_features.csv`, `class_distribution.csv`, `cohort_switchers.csv`, `pool_checksums.txt`, `POOL_AUDIT.md`, Table A (candidate-count columns).

**Hard gates.** 16 files found. 2,101 players at every horizon. Class totals 1,653 Regular / 374 Elite / 74 Superstar at every horizon. No duplicate ids. No unexpected or missing column. No feature 100% missing. `final_class` never null.

---

## Stage 02 — `02_modeling_data_preparation`

**Purpose.** Produce the canonical `X` / `y` / `keys` separation so no later stage can use an audit column as a predictor.

**Inputs.** Stage 01 outputs; the 16 POOLs.

**Operations.** Per dataset write three aligned artefacts: `X` (MODEL_FEATURE columns only, original order), `y` (`final_class`), `keys` (`wyscout_id`, `player`, and the full audit block). Freeze the label encoding `Regular=0, Elite=1, Superstar=2` so every confusion matrix and probability column means the same thing everywhere.

**Outputs.** `modeling/{POS}_{HOR}_X.csv`, `_y.csv`, `_keys.csv`; `label_encoding.json`; `column_partition_audit.csv`.

**Hard gates.** For all 16: `|X| + |keys| + 1 == |POOL|`; `X ∩ audit = ∅`; `final_class ∉ X`; row order and count preserved; label encoding identical across datasets.

---

## Stage 03 — `03_train_test_split`

**Purpose.** Create the single fixed held-out split, then measure it. See §4 for the full procedure.

**Inputs.** Stage 02 `y` and `keys`; `TEST_FRACTION`, `GLOBAL_SEED`.

**Operations.** Build the 12-stratum joint stratification variable; one player-level stratified split; project the resulting assignment onto all four horizons; write the manifest; derive and report the realized composition for all 16 datasets.

**Outputs.** `SPLIT_MANIFEST.csv`, `split_checksum.txt`, `realized_split_composition.csv`, `cohort_change_by_dataset.csv`, `SPLIT_README.md`.

**Hard gates.** §4.3. **This artefact is exchanged with the second researcher before either proceeds.**

---

## Stage 04 — `04_feature_selection_machinery`

**Purpose.** Build and unit-test the leakage-safe selector, and report how selective the published `F > 0.4` criterion actually is.

**Inputs.** Stage 02 `X`/`y`; Stage 03 split; `ANOVA_F_THRESHOLD`, `CORR_THRESHOLD`.

**Operations.** Implement `AnovaCorrSelector` (§6.1–6.2) as a single sklearn-compatible transformer. Unit-test it on synthetic data: that it fits only on rows passed to `fit`; that imputation precedes ANOVA; that no surviving pair exceeds 0.90; that constant and non-finite-F features are excluded and logged. Then run it once on the full 80% training partition of all 16 datasets and report candidate count, retained count, percentage retained, the full F and p distributions, and the features removed at each step.

**Outputs.** `selector.py`, `selector_unit_tests.log`, `anova_scores.csv` (dataset, feature, F, p, n, status, retained), `anova_selectivity_summary.csv`, `unscoreable_features.csv`, `figures/f_distribution_by_dataset.png`, `ANOVA_SELECTIVITY_REPORT.md`.

**Hard gates.** §21. This is a **technical** gate: low selectivity is recorded, not treated as failure.

---

## Stage 05 — `05_final_feature_sets`

**Purpose.** Freeze the one **reported** feature set per dataset. Reporting and provenance only — never an input to tuning.

**Inputs.** Stage 04.

**Operations.** Emit the 16 final sets with full provenance (candidate → dropped by ANOVA → dropped by correlation → retained), every pruning decision with its reason code, a SHA-256 per set, and Table B. Fill the selected-count column of Table A.

**Outputs.** `final_feature_sets.json`, `final_feature_sets.csv`, `feature_selection_provenance.csv`, `correlation_decisions.csv`, `feature_set_checksums.txt`, `TABLE_B_final_feature_sets.md/.csv`, `figures/corr_heatmap_{POS}_{HOR}.png`.

**Hard gates.** Every set non-empty; every member present in its POOL; no audit column and no `final_class` present; checksums recorded; counts reconcile with stages 01 and 04.

---

## Stage 06 — `06_fold_and_pipeline_setup`

**Purpose.** Generate and persist every fold and split; build the eight pipelines; prove the structure is leakage-safe.

**Inputs.** Stage 03 split; Stage 02 `y`; the grids and `INNER_VAL_FRACTION`.

**Operations.** Determine K per dataset from realized minority training support (§5.1). Generate outer folds and all inner splits and persist them **by `wyscout_id`** (§5.2). Compute the per-dataset SMOTE `k_neighbors` plan from realized inner-training minority counts. Build the eight `imblearn.Pipeline` templates (§7) and the single `fit_pipeline` helper (§8.3). Run the leakage mutation test: perturb a held-out row and assert that no fitted imputer statistic, scaler statistic, selector output or synthetic sample changes. **Run the weight-routing unit tests below.** Run the environment-compatibility audit (§20.1). Measure MLP determinism once: fit one configuration twice on the same fold and record the delta.

**The weight-routing unit tests** — six assertions on a three-class imbalanced fixture, run against the actually installed libraries:

```
WR-1  XGB weighting arm receives NON-UNIFORM sample weights
      capture what the final XGB estimator is fitted with; assert len == len(y_fit)
      and that at least two distinct weight values occur when the classes are imbalanced

WR-2  MLP weighting arm receives the expected class weighting
      assert the KerasClassifier carries class_weight='balanced' and that the
      sample weights SciKeras derives equal compute_sample_weight('balanced', y_fit)

WR-3  weights are RECOMPUTED when y_fit changes
      fit the same pipeline on two subsets with different class balance;
      assert the realized weight vectors differ

WR-4  validation and test labels are NEVER used to compute weights
      perturb the held-out labels; assert every realized weight vector is unchanged

WR-5  SMOTE and weighting are MUTUALLY EXCLUSIVE
      assert no pipeline contains a resampler AND a weighting mechanism;
      assert no SMOTE-arm fit passes any sample_weight or class_weight

WR-6  the tuned imbalance ARM is preserved at outer refit and at the final refit
      assert the arm recorded by tuning is the arm used by fit_pipeline at both refits
```

**A failure of any of WR-1 … WR-6 is a Stage-06 hard stop.** The protocol does not proceed to Stage 07 with an unverified weight path.

**Outputs.** `OUTER_FOLDS.csv`, `INNER_SPLITS_CV.csv`, `INNER_SPLIT_FINAL.csv`, `fold_checksums.txt`, `cv_plan.csv`, `smote_neighborhood.csv`, `pipelines.py`, `fit_helper.py`, `leakage_mutation_test.log`, `weight_routing_tests.log`, `environment_compatibility_audit.json`, `mlp_determinism_check.json`, `FEASIBILITY_REPORT.md`.

**Hard gates.** Every outer fold and every inner split contains ≥1 of each class. Every dataset's K ≤ its minimum training class count. SMOTE `k_neighbors` < inner-training minority count everywhere. The leakage mutation test passes. **All six weight-routing tests WR-1 … WR-6 pass.** **The environment-compatibility audit of §20.1 passes.** **These artefacts are exchanged with the second researcher.**

---

## Stage 07 — `07_outer_cv_inner_tuning`

**Purpose.** The nested experiment: stratified K-fold outer CV with inner-validation tuning, per the paper.

**Inputs.** Stage 02 `X` (all candidates) and `y`; Stage 06 folds, splits and pipelines; the grids.

**Operations.** §10.1, executed for each dataset × algorithm × outer fold. Resumable per `(dataset, algorithm)`.

**Outputs.** `tuning/{POS}_{HOR}_{ALGO}_grid_results.csv` (every configuration's inner score), `tuning/{POS}_{HOR}_{ALGO}_fold_winners.csv`, `outer_fold_metrics.csv` (fold-level per-class and macro Precision, Recall, F1, ROC AUC, AP), `fold_feature_sets.csv` (the fold-specific selected sets), run logs with wall time.

**Hard gates.** No test identifier appears in any artefact (mechanical intersection check against `SPLIT_MANIFEST.csv`). **AUDIT 07-A:** stage 07 imports nothing from stage 05 — verified by import-graph and path scan. Every dataset × algorithm × fold has a stored winner. Fold assignments reproduce on re-run.

---

## Stage 08 — `08_cv_results`

**Purpose.** The CV result set — the paper's Table 2 equivalent — computed **only** from the outer folds.

**Inputs.** Stage 07 `outer_fold_metrics.csv` and `fold_feature_sets.csv`.

**Operations.** Aggregate fold-level metrics to mean ± SD per class and macro, per dataset × algorithm, for F1 and ROC AUC (the pair the paper's CV table reports) plus AP, Precision and Recall. Count and report folds where a metric was mathematically undefined. Build the selection-stability table (§6.5). **No second CV run is performed.**

**Outputs.** `cv_summary.csv`, `cv_by_class.csv`, `undefined_metric_folds.csv`, `feature_selection_stability.csv`, `TABLE_C_cv_performance.md/.csv`, `TABLE_B2_selection_stability.md/.csv`, `figures/cv_stability_{POS}.png`.

**Hard gates.** Fold counts match `cv_plan.csv`. No NaN silently dropped. Macro values recomputed independently from the per-class values and cross-checked.

---

## Stage 09 — `09_final_models_test_evaluation`

**Purpose.** Fit the final model per dataset × algorithm and evaluate it **exactly once** on the sealed test set.

**Inputs.** Stage 02 `X` (all candidates) and `y`; Stage 03 split; Stage 06 `INNER_SPLIT_FINAL.csv` and pipelines; Stage 05 checksums (for the audit only).

**Operations.** §12.

**Outputs.** `models/{POS}_{HOR}_{ALGO}.joblib`, `predictions/{POS}_{HOR}_{ALGO}_test_pred.csv` (`wyscout_id`, `player`, true, predicted, `p_Regular`, `p_Elite`, `p_Superstar`), `final_configurations.csv` (dataset, algorithm, feature-set checksum, imbalance arm, hyperparameters, inner score, seed), `test_metrics_by_class.csv`, `test_metrics_macro.csv`, `confusion_matrices/`, `TABLE_D_test_performance.md/.csv`, `test_evaluation_log.csv` (write-once).

**Hard gates.** **AUDIT 09-A (hard, 64 checks):** the final pipeline's own selector output equals `FINAL_SET[D]` and its checksum equals `checksum[D]`. Test ids exactly match the manifest. Every test row predicted exactly once. Probabilities sum to 1. Per-class support printed beside every per-class metric. The write-once log shows exactly one evaluation per cell.

---

## Stage 10 — `10_overall_horizon_results`

**Purpose.** The complete-player-level result at each horizon — the closest direct analogue to the paper's one-/three-/five-season results, and the **primary H1 evidence**.

**Inputs.** Stage 09 predictions and probabilities; Stage 03 `SPLIT_MANIFEST.csv`.

**Operations.** §14.1. Two distinct metric routes, because the four position models are independently fitted:

- **pooled hard-label metrics** — Precision, Recall, F1, accuracy and the confusion matrix, computed directly on the concatenated held-out player set;
- **position-stratified probability metrics** — the **two co-primary metrics**, ROC AUC and AP, computed within each position and then aggregated by the frozen weighting rules of §13.2, with AP always accompanied by its prevalence baseline. **Probabilities from different position models are never ranked against one another.**

**Outputs.** `pooled_predictions/{HOR}_{ALGO}.csv`, `pooled_hardlabel_metrics.csv`, `position_stratified_auc.csv` (per position × class: AUC, n_pos, n_neg, pair weight), `position_stratified_ap.csv` (per position × class: AP, n_pos, prevalence), `overall_horizon_metrics_macro.csv`, `overall_confusion_matrices/`, `TABLE_D2_overall_horizon_performance.md/.csv`.

**Hard gates.** Assertions 10-A to 10-D in §14.1. No ROC AUC or AP value in any output is computed from a probability vector spanning more than one position model — asserted by construction and by a unit test on synthetic data.

---

## Stage 11 — `11_algorithm_comparison`

**Purpose.** Determine descriptively whether classifier choice affects performance, per dataset and overall.

**Inputs.** Stage 09 test metrics; Stage 10 overall metrics; Stage 08 CV metrics.

**Operations.** Rank the four algorithms at two levels, each under its own metric route:

- **per dataset** (16 cells) — on Macro ROC AUC and Macro AP computed under §13.1, since each cell is a single model;
- **per overall horizon** (4 horizons) — on the **position-stratified** co-primary pair of §13.2.2-3, Macro ROC AUC and Macro AP (with baseline), never on a probability vector spanning position models.

Report per-class breakdowns, identify the leader in each cell, and summarise how often each algorithm leads, by position and by horizon.

**Outputs.** `algorithm_ranking_by_dataset.csv`, `algorithm_ranking_overall_horizon.csv`, `best_algorithm_grid.csv`, `TABLE_E1_algorithm_comparison.md/.csv`, `figures/algo_comparison_{metric}.png`.

**Hard gates.** Rankings reproduce the Table D and D2 numbers exactly. **Every metric column states its route (§13.1 or §13.2) and the two are never mixed within one column or one ranking.** No metric mixed across classes or averaging conventions. No model retrained or re-selected (§12.3).

---

## Stage 12 — `12_horizon_comparison_H1`

**Purpose.** The H1 analysis at both levels.

**Inputs.** Stage 10 overall metrics; Stage 09 per-cell metrics; Stage 03 `cohort_change_by_dataset.csv`.

**Operations.** §14.2 and §14.3.

**Outputs.** `horizon_performance_overall.csv`, `horizon_performance_by_position.csv`, `horizon_deltas.csv` (Δ from RS1 to RS1–2, RS1–3 and RS1–5, per algorithm, for **both co-primary metrics** and the secondary metrics), `direction_consistency.csv`, `coprimary_disagreement.csv`, `monotonicity_observed.csv`, `figures/E2_overall_h1_{metric}.png`, `figures/E3_position_h1_{metric}.png`, `H1_FINDINGS.md`.

**Hard gates.** All 16 datasets and all four overall horizons present. **Both co-primary metrics** — position-stratified Macro ROC AUC and position-stratified Macro AP with its baseline — are reported for every H1 contrast, and neither is omitted or substituted. The pooled-hard-label and position-stratified routes are never mixed within one metric column. The cohort-composition caveat is attached to every per-position panel. The §14.3 interpretation rule is applied as written, with no post-hoc substitution of the headline metric.

---

## Stage 13 — `13_shap_explainability`

**Purpose.** SHAP for RF, XGBoost and MLP, following the source-resolved implementation.

**Inputs.** Stage 09 fitted models; Stage 02 raw candidate matrices; Stage 03 split; Stage 05 final sets (for the audit).

**Operations.** §15.

**Outputs.** `shap_values/{POS}_{HOR}_{ALGO}.npz`, `shap_importance.csv` (dataset, algorithm, feature, per-class mean |SHAP|, cross-class sum, rank), `shap_feature_name_audit.csv`, `figures/F_shap_top3_{ALGO}_{POS}.png`.

**Hard gates.** **AUDIT 13-A (hard):** SHAP feature names equal `FINAL_SET[D]` in order, and the stage-05 checksum matches — for all 48 model instances, before any ranking or figure is produced. **AUDIT 13-B (additivity, §15.7):** hard at SHAP's own tolerance, diagnostic at the tight band. The resolved explainer class, the background size and the permutation count are recorded per model.

---

## Stage 14 — `14_shap_feature_ranking_H2`

**Purpose.** The H2 evidence. No ablation.

**Inputs.** Stage 13 `shap_importance.csv`; Stage 00 `FEATURE_FAMILY_MAP.csv`; Stage 05 final feature sets; Stage 08 selection stability.

**Operations.** §15.3 (rank construction), §15.4 (the frozen family map), §15.5 (the H2 summaries).

**Outputs.** `shap_rank_within_cell.csv` (rank and rank percentile per cell), `shap_rank_within_position.csv` (perspective 1, eligibility-aware), `shap_rank_within_dataset.csv` (perspective 2), `family_topk_frequency.csv`, `family_rank_percentile_summary.csv`, `family_selection_frequency.csv`, `advanced_vs_traditional_contrast.csv`, `TABLE_G_shap_ranking.md/.csv`, `H2_FINDINGS.md`.

**Hard gates.** Ranks consistent with stage 13 values. No Logistic Regression in the primary comparison. **No raw column rank is averaged across positions** — asserted by construction: cross-position aggregation occurs only over family-level quantities. **No feature is ever assigned a rank in a cell where it was not eligible.** Every candidate feature carries a family from the stage-00 map. Ties handled by the §15.3 rule.

---

## Stage 15 — `15_misclassification_analysis`

**Purpose.** The paper's extreme-error analysis, adapted. Post-hoc and descriptive only.

**Inputs.** Stage 09 predictions and probabilities; Stage 13 SHAP; Stage 02 `keys`; the frozen POOLs for feature values.

**Operations.** §16.

**Outputs.** `extreme_errors.csv`, `error_rates.csv`, `error_case_files/{wyscout_id}_{POS}_{HOR}.md`, `TABLE_H_misclassification.md/.csv`, `figures/H2_error_counts.png`, `MISCLASSIFICATION_NOTES.md`.

**Hard gates.** Every exported case traceable to a stage-09 prediction row. No model refitted, altered or re-evaluated. Every interpretation carries a "descriptive only" marker. **All four algorithms are covered**; RF / XGBoost / MLP cases carry their stage-13 SHAP drivers, and Logistic Regression cases record `SHAP = N/A` in that column. **Logistic Regression is not added to the primary SHAP experiment to populate these files.**

---

## Stage 16 — `16_statistical_model_comparison`

**Purpose.** The statistical algorithm comparison named in the paper.

**Inputs.** Stage 07 `outer_fold_metrics.csv`; Stage 06 `OUTER_FOLDS.csv`.

**Operations.** §17.

**Outputs.** `friedman_results.csv` (raw and Holm-adjusted p per dataset per metric), `nemenyi_matrices/`, `TABLE_I_statistical_comparison.md/.csv`, `figures/I_critical_difference_{metric}_{dataset}.png`.

**Hard gates.** Blocks are the persisted outer folds. The same fold rows used for all four algorithms. Both raw and adjusted p-values reported. No additional primary family of tests.

---

## Stage 17 — `17_experiment_summary`

**Purpose.** Assemble, verify and freeze the complete result package.

**Inputs.** All earlier stages.

**Operations.** Collect every required record; emit all paper tables and figures in final form; write the H1 and H2 findings; produce the reproduction guide; compute the artefact manifest with checksums; declare the experiment frozen.

**Outputs.** `RESULT_PACKAGE/`, `paper_assets/`, `EXPERIMENT_SUMMARY.md`, `H1_H2_FINDINGS.md`, `REPRODUCTION_GUIDE.md`, `ARTEFACT_MANIFEST.csv`, `FROZEN.txt`.

**Hard gates.** All 16 datasets represented in every record type. Every item of §19 present. Every checksum recorded. No stage output missing or stale relative to its inputs.

---

## Stage 18 — `18_representation_comparison_H3`

**Purpose.** The pre-specified matched comparison of the two representations. Executes only after **both** packages are frozen.

**Inputs.** Both `RESULT_PACKAGE/` directories and both `ARTEFACT_MANIFEST.csv` files.

**Operations.** §18.

**Outputs.** `matched_cells.csv` (paired Δ on both co-primary metrics for all 64 cells), `overall_horizon_comparison.csv` (paired Δ on both co-primary metrics for the 16 overall-horizon cells), `coprimary_disagreement.csv`, `position_comparison.csv`, `cv_comparison.csv`, `feature_set_overlap.csv`, `configuration_agreement.csv`, `shap_rank_correlation.csv`, `error_pattern_comparison.csv`, `h3_descriptive_summary.csv`, `TABLE_J_representation_comparison.md/.csv`, `H3_FINDINGS.md`.

**Hard gates.** Both experiments used byte-identical shared artefacts (§18.1), verified by checksum — **including `FEATURE_FAMILY_MAP.csv`, the §13.2 metric definitions and the §15.7 additivity rule**. Both co-primary metrics are reported for every comparison, with no substitution or omission. The §18.4 interpretation rule is applied as written. Neither experiment is modified after alignment.

---

# 4. The train/test split

## 4.1 Procedure

```
stratify variable (frozen) :  RS1_POSITION_COHORT  x  final_class      (12 strata)
test_size                  :  0.20                (float, not an integer)
random_state               :  42
granularity                :  PLAYER level, created ONCE
projection                 :  the resulting TRAIN/TEST player assignment is projected onto
                              all four horizons and onto BOTH representations
```

Implementation: `train_test_split(player_ids, test_size=0.20, random_state=42, stratify=joint_stratum)`, where `joint_stratum = RS1_position_cohort + "|" + final_class`. The output is a single `TRAIN`/`TEST` label per player, written once and reused everywhere.

## 4.2 The stratification rule, and why it differs from the source

**Category C.** The source used `stratify=y` (`train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)`, in all seven notebooks) because it had one common player population and one modeling space. We train four position-specific models and the goalkeeper minority class is extremely small, so the joint stratum is required. Its justification:

- it preserves approximately stratified class support **inside the position-specific modeling structure**, rather than only in aggregate;
- it protects the very small GK Superstar group from an unlucky allocation;
- it keeps the same individuals on the same side of the split at every horizon, which the primary H1 comparison requires.

`test_size=0.20` and `random_state=42` are taken from the source (**B**).

**The realized held-out size and composition are derived from the generated manifest, never asserted in advance.** No integer test size is forced. **Nothing in this protocol states an expected held-out N, per-class count or per-position count** — those are outputs of stage 03, and every table and every sentence of prose uses the realized figures.

For orientation only, and explicitly not a specification: scikit-learn allocates `n_test = ceil(0.20 × n)` for a float `test_size`, and the per-stratum allocation is then distributed across the 12 strata, so neither the total nor the composition follows from simple rounding.

## 4.3 Stage-03 audit and stop conditions

Stage 03 reports, for **all 16** position × horizon datasets: realized N, train N, test N; realized per-class counts and proportions for train and test; the deviation of each dataset's test class proportions from its full-dataset proportions; and the count of players whose cohort at that horizon differs from their RS1 cohort.

**Stop conditions** — report realized counts, never resample, never regenerate:

- any dataset where a class has **zero** TEST members (per-class test metrics would be undefined);
- any dataset where a class has **zero** TRAIN members;
- any player assigned to both sides within a dataset;
- manifest coverage other than every player at every horizon exactly once.

Small-but-nonzero minority support is **reported, not fixed.** If a later-horizon position cohort has weak minority support because players changed position, the protocol stops and reports the realized counts for a decision. **No second split is ever generated for another horizon or for the other representation.**

---

# 5. Outer folds and inner splits

## 5.1 K per dataset

K = 10 wherever the realized minority training count permits (**A** — the paper specifies stratified 10-fold). Where it does not, K is reduced **only** to the maximum mathematically valid value for that dataset, and the reduction is documented as a football-specific necessity (**C**). The reduction expected for GK is **confirmed from the realized manifest in stage 06, not assumed here.** No observation is ever duplicated to force K = 10.

## 5.2 Generation and persistence

Generated once in stage 06 and persisted **by `wyscout_id`**:

| Artefact | Content |
|---|---|
| `SPLIT_MANIFEST.csv` | player, horizon, position cohort, `TRAIN`/`TEST` |
| `OUTER_FOLDS.csv` | dataset, fold index, player, `OUTER_TRAIN`/`OUTER_VAL` |
| `INNER_SPLITS_CV.csv` | dataset, fold index, player, `INNER_TRAIN`/`INNER_VAL` |
| `INNER_SPLIT_FINAL.csv` | dataset, player, `INNER_TRAIN`/`INNER_VAL` (for stage 09) |
| `fold_checksums.txt` | SHA-256 of each of the above |

Generation uses `StratifiedKFold(n_splits=K, shuffle=True, random_state=42)` for outer folds, and an 80/20 stratified inner split with `random_state = 42 + fold_index` for CV folds and `random_state = 42` for the stage-09 final split.

**The persisted ID assignments, not the seed logic, are the contract.** All four algorithms read the same files, and so does the second representation. This is what makes every algorithm comparison and every representation comparison genuinely **paired** rather than merely similarly randomized.

The inner-split fraction of 0.20 is **C** — neither source specifies it; 20% mirrors the study's own holdout convention.

---

# 6. Feature selection

## 6.1 ANOVA screening

| Element | Specification | Cat. |
|---|---|:-:|
| Method | one-way ANOVA F-test | **A** |
| Threshold | `F > 0.4`, strict inequality | **A** |
| Implementation | `sklearn.feature_selection.f_classif(X_imputed, y)` — one function, everywhere | **C** |
| Data | only the rows being fitted (inner-train, outer-train, or the full 80%) | **A** |
| Order | median imputation **first**, then `f_classif` on the imputed matrix | **C** |
| Constant feature | zero variance, F undefined → **excluded**, logged `unscoreable_constant` | **C** |
| Non-finite F | → **excluded**, logged `unscoreable_nonfinite` | **C** |
| p-values | computed and stored, **descriptive only**, never used to select | **C** |
| Primary result | `F > 0.4` is used regardless of how permissive it proves | **A** |
| Sensitivity analysis | any stricter criterion is a separately labelled secondary analysis, never substituted into the primary results, and never chosen on test performance | **C** |

**Documented discrepancy.** The paper specifies an ANOVA F-test at 0.4. The public implementation computes `|Pearson r(feature, ordinal class code)| > 0.4` (`prepareDataset.ipynb` cell 55, `select_high_corr_features`) and never calls `f_classif`, though four notebooks import it. **We follow the paper.** The rules are far apart: for a 3-class ANOVA, `F > 0.4` is equivalent to η² > 0.10% at DEF-sized n, rising to 0.60% at GK-sized n; whereas `|r| > 0.4` requires η² ≥ 16%, i.e. `F > 76.4` (DEF), 63.0 (MID), 47.2 (FWD), 12.6 (GK) — a factor of 31× to 191× in F units. Under the null, `P(F > 0.4) = 0.67`, so the published rule retains about two thirds of pure noise. Expected retention on our pools is therefore high, and the real reduction is expected from correlation pruning — which is also what carried the NBA study from 59 candidates to its reported final set.

## 6.2 Correlation pruning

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

The paper's instruction to prioritize the more interpretable or aggregate measure (**A**) is honoured by retaining the mechanism. The table is **empty** because the candidate pools were already curated for conceptual distinctness upstream, so no indisputable same-construct pair exists a priori. **No broad football assumption is encoded** — not "xG over shots or goals", not "market-value level over market-value trend", and no automatic preference of a level over its own trend. Adding an entry requires re-approval and is logged as an amendment.

The source resolved pairs manually from scatter plots with a hand-written drop list (`features_to_drop` in `prepareDataset.ipynb` cell 60); a deterministic rule is required here because the selector runs inside every fold (**C**).

## 6.3 The selector

```
AnovaCorrSelector.fit(X_rows, y_rows):      # X_rows is ONLY ever inner-train,
                                            # outer-train, or the full 80%
    1. median imputation      SimpleImputer(strategy='median').fit(X_rows) -> Ximp
                              medians stored for transform
    2. ANOVA                  F, p = f_classif(Ximp, y_rows)
                              retained_1 = { j : F_j > 0.4 and F_j finite }
                              constant / non-finite -> excluded + logged
    3. correlation pruning    as §6.2, on Ximp[:, retained_1]
    4. store                  selected_  (names, in original POOL order)
                              + a decision-log row per removal

AnovaCorrSelector.transform(X):             # applies the stored medians,
                                            # then subsets to selected_
```

## 6.4 The Stage-05 / 07 / 09 boundary

```
STAGE 05   (reporting / provenance only)
    selector.fit( full 80% training rows )  ->  FINAL_SET[D] + checksum[D]  ->  Table B
    This artefact is NEVER an input to tuning.

STAGE 07   (outer CV)
    for each outer fold f:
        selector.fit( outer-training rows of fold f )     <- starts from ALL candidate columns
        inner tuning -> refit on outer-training -> evaluate the outer-validation fold
    AUDIT 07-A: stage 07 imports nothing from stage 05 (import-graph and path scan).

STAGE 09   (final model)
    X_cand = ALL candidate MODEL_FEATURE columns           <- NOT Table B
    inner split of the full 80% (persisted in stage 06)
    tune over the full grid x both imbalance arms, selection fitted on inner-train only
    final_pipe = build(final_cfg).fit( full 80% )          <- the selector refits here
    AUDIT 09-A (hard, 64 checks):
        final_pipe.named_steps['select'].selected_  ==  FINAL_SET[D]
        sha256(sorted(selected_))                   ==  checksum[D]
    then evaluate ONCE on the sealed test set
```

Audit 09-A is the structural proof that Table B is the feature set the final model actually used, without Table B having influenced tuning. It must pass for all 64 cells; any mismatch is a stop condition.

**Consequence stated in the manuscript.** Because CV re-selects per fold, the stage-08 CV figures estimate the performance of **the whole pipeline including selection** — the leakage-free quantity — and not of the specific final feature set. §6.5 is the honest bridge between the two.

## 6.5 Feature-selection stability reporting

Stage 08 emits `feature_selection_stability.csv`: per dataset and per candidate feature, the number and fraction of outer folds in which it survived ANOVA, survived correlation pruning and was finally retained, plus its mean F-score and mean rank across folds.

**Diagnostic only.** It creates no selection rule, no threshold and no feature set. The paper-reported set remains the stage-05 selector fitted on the complete 80% training partition. The table answers one question: was that reported set consistently selected across folds, or is it fold-sensitive?

---

# 7. Preprocessing order per algorithm and imbalance arm

Resolved from the source: the public code applies `smote.fit_resample(X_train, y_train)` on the raw matrix and fits `StandardScaler` **afterwards** inside the pipeline (`logisticRegression.ipynb` cell 9; `nnet.ipynb` cell 11). Order is **SMOTE then scale** (**B**).

| Algorithm | SMOTE arm | Weighting arm |
|---|---|---|
| **LogReg** | `impute → select → SMOTE → scale → LogisticRegression()` | `impute → select → scale → LogisticRegression(class_weight='balanced')` |
| **RF** | `impute → select → SMOTE → RandomForestClassifier()` | `impute → select → RandomForestClassifier(class_weight='balanced')` |
| **XGB** | `impute → select → SMOTE → XGBClassifier()` | `impute → select → XGBClassifier()` + `sample_weight` |
| **MLP** | `impute → select → SMOTE → scale → KerasClassifier()` | `impute → select → scale → KerasClassifier()` + `class_weight` |

All eight are `imblearn.Pipeline` objects, which apply resampling **during `fit` only** and never during `transform` or `predict`. Every step — imputer, selector, scaler, SMOTE — is fitted solely on the rows passed to `fit`, so the structure is structurally incapable of touching inner-validation, outer-validation or test rows. Stage 06 proves this by mutation test rather than assertion.

Tree-based models are not scaled (**B** — the source does not scale them).

*Caveat recorded in the limitations, not corrected:* SMOTE is distance-based, so interpolating before scaling lets high-variance features dominate neighbour selection. The order is the source's, it is identical across both representations, and it therefore does not affect the H3 comparison.

---

# 8. Class imbalance

Two arms only, as published (**A**): **SMOTE** and **inverse class-frequency weighting**. There is no third `none` arm in the primary experiment. The choice is part of inner model selection, as the paper states (**A**).

## 8.1 SMOTE

`imblearn.over_sampling.SMOTE(random_state=42, k_neighbors=k_D)`. `k_neighbors` is **5** where valid (**A/B** — the source uses `SMOTE(random_state=42)`, i.e. the default 5), and reduced **only** where the realized inner-training minority count makes 5 mathematically impossible (**C**). Every reduction is recorded per dataset in `smote_neighborhood.csv`. **No observation is ever duplicated to make the default settings work.**

SMOTE operates only on the rows passed to `fit` — inner-training during tuning, outer-training at refit, the full 80% for the final model. It never sees inner validation, outer validation or the test set.

*Documented discrepancy:* the public code applies SMOTE **once to all of `X_train`, outside any cross-validation**, and pairs it with hand-picked hyperparameters; its grid contains `class_weight:[None,'balanced']` for LogReg and RF only, no imbalance axis at all for XGBoost, and no grid for the MLP. We implement what the paper **describes** — imbalance as a tuned hyperparameter, inside the fold, for all four algorithms (**C**, stricter than the source).

## 8.2 Inverse-frequency weighting formula

```
weight_c = n_fit / (3 × n_c_fit)
```

`n_fit` is the number of rows in the current fit; `n_c_fit` is the count of class `c` among them. This is exactly the scikit-learn `"balanced"` convention. **Recomputed at every fit** — inner-training during tuning, outer-training at refit, the full 80% for the final model — and never once from the complete dataset.

| Algorithm | Mechanism | Equivalence |
|---|---|---|
| LogReg | `class_weight='balanced'` | exact |
| RF | `class_weight='balanced'` | exact |
| XGB | `sample_weight = compute_sample_weight('balanced', y_fit)` | exact — per-row expansion of the same weights |
| MLP | `fit(..., class_weight=dict(zip(classes, compute_class_weight('balanced', classes=classes, y=y_fit))))` | exact |

All four are the identical weighting of the same loss; only the API differs.

### 8.3 The frozen fit helper — how the weights actually reach the estimator

Three of the four arms are **dynamic by construction**: the estimator itself calls `compute_sample_weight` / `compute_class_weight` on the `y` it is handed, so the weights are automatically recomputed for every fit scope. Only XGBoost needs a parameter injected, because `XGBClassifier` has no `class_weight`.

Resolved against the pinned sources, not assumed:

| Arm | Mechanism | Verified against |
|---|---|---|
| LogReg weighting | `class_weight='balanced'` set on the estimator; sklearn recomputes per fit | sklearn 1.8.0 |
| RF weighting | `class_weight='balanced'` set on the estimator; sklearn recomputes per fit | sklearn 1.8.0 |
| **MLP weighting** | **`class_weight='balanced'` set on the `KerasClassifier` constructor, not passed to `fit`.** SciKeras removes `class_weight` from its fit kwargs and re-processes it internally as `sample_weight *= compute_sample_weight(class_weight=self.class_weight, y=y)` on the `y` of that fit | `scikeras/wrappers.py` — `_fit_kwargs` property and `KerasClassifier.fit` |
| **XGB weighting** | **explicit routing:** `pipe.fit(X_fit, y_fit, model__sample_weight=compute_sample_weight('balanced', y_fit))` | legacy `step__param` routing confirmed working on sklearn 1.8.0 with `enable_metadata_routing=False` (the default), and documented for `imblearn.pipeline.Pipeline.fit` in its own docstring |
| any SMOTE arm | no class or sample weights at all | — |

**The single helper, used at every fit location:**

```
def fit_pipeline(pipe, X_fit, y_fit, cfg):
    # The ONE fit entry point. Never call pipe.fit(...) directly anywhere.

    if cfg.imbalance == 'smote':
        return pipe.fit(X_fit, y_fit)                      # no weights, ever

    # ---- weighting arm
    if cfg.algorithm == 'XGB':
        w = compute_sample_weight('balanced', y_fit)       # from THIS fit subset only
        return pipe.fit(X_fit, y_fit, model__sample_weight=w)

    # LogReg / RF / MLP: 'balanced' is already set on the estimator and the library
    # recomputes it from the y it receives, so no routing is required.
    return pipe.fit(X_fit, y_fit)
```

**Used identically at all three fit scopes** — inner-training during tuning (§10.1 step 3, §12.1 step 2), complete outer-training when refitting the fold winner (§10.1 step 4), and the complete 80% when fitting the final model (§12.1 step 3). `y_fit` is always the labels of exactly those rows; no other labels are visible to it.

**Why the XGB route is safe inside a pipeline.** `model__sample_weight` carries one weight per row of `X_fit`. A resampler would change the row count and break that alignment — which cannot happen here, because the weighting arm contains no SMOTE step and the two arms are mutually exclusive. Stage 06 tests this invariant explicitly.

**Stage-00 install-time verification.** The routing syntax is re-verified against the actually installed `imblearn` and `scikeras` builds as part of the stage-00 environment gate, not assumed from the source read: a three-class imbalanced fixture is pushed through one XGB weighting pipeline and one MLP weighting pipeline, and the realized weights are asserted non-uniform. If a pinned version changes the supported mechanism, stage 00 stops and the mechanism is re-resolved before anything else runs.

---

# 9. Models, grids and fixed defaults

Exactly the four families reported in the paper (**A**). **KNN is excluded** — `knn.ipynb` exists in the public repository but no KNN appears in the paper. No model family is added.

## 9.1 Logistic Regression

**Grid**

| Parameter | Values | Cat. |
|---|---|:-:|
| `C` | `0.01, 0.1, 1, 10` | **A+B** — paper interval [0.01, 10]; discrete values from code |
| imbalance | SMOTE \| `class_weight='balanced'` | **A** |

**8 configurations.**

**Fixed defaults**

| Parameter | Value | Cat. |
|---|---|:-:|
| `penalty` | `'l2'` | **B** |
| `solver` | `'lbfgs'` | **B** |
| `max_iter` | `1000` | **B** |
| multinomial form | implicit | **C** — the source's `multi_class='multinomial'` was **removed** from scikit-learn; the remaining lbfgs behaviour is verified multinomial (`predict_proba` equals `softmax(decision_function)` exactly), so omission is behaviour-preserving |
| `random_state` | `42` | **B** |
| `fit_intercept`, `tol` | library defaults | **B** |
| scaling | `StandardScaler` inside the pipeline | **B** |

## 9.2 Random Forest

**Grid**

| Parameter | Values | Cat. |
|---|---|:-:|
| `n_estimators` | `100, 200, 300, 400, 500` | **A+B** — paper "100 to 500"; discrete values from code |
| `max_depth` | `None, 10, 20, 50` | **A** |
| `min_samples_split` | `2, 5, 10` | **A** |
| `min_samples_leaf` | `1, 2, 5` | **A** |
| `max_leaf_nodes` | `10, 20, 25, 30` | **A+B** — paper "10 to 30"; discrete values from code |
| imbalance | SMOTE \| `class_weight='balanced'` | **A** |

**1,440 configurations.** `max_features` is **not a grid axis**: it appears in the public code but is **not listed in the paper's experimental hyperparameter grid**, and the paper governs (**A**).

**Fixed defaults**

| Parameter | Value | Cat. |
|---|---|:-:|
| `criterion` | `'gini'` | **B** — library default; the source passes nothing |
| `bootstrap` | `True` | **B** |
| `max_features` | `'sqrt'` (library default) | **B** |
| `random_state` | `42` | **B** |
| `n_jobs` | `-1` | **C** — performance only, no effect on results |
| scaling | none | **B** |

## 9.3 XGBoost

**Grid**

| Parameter | Values | Cat. |
|---|---|:-:|
| `n_estimators` | `100, 200, 300, 400, 500` | **A+B** — paper "100 to 500" |
| `learning_rate` | `0.01, 0.1, 0.3, 0.4` | **A+B** — paper interval [0.01, 0.4] |
| `max_depth` | `3, 4, 5, 6` | **A** |
| `subsample` | `0.8, 0.9, 1.0` | **A** |
| imbalance | SMOTE \| balanced `sample_weight` | **A** |

**480 configurations.**

**Fixed defaults**

| Parameter | Value | Cat. |
|---|---|:-:|
| `eval_metric` | `'mlogloss'` | **B** |
| `random_state` | `42` | **B** |
| `n_jobs` | `-1` | **C** |
| `objective` | **not set** — the library infers `multi:softprob` | **B** — as the source relied on |
| `num_class` | **not set** — the library infers `3` | **B** |
| `tree_method` | **not set** — the pinned version's default/auto behaviour is used, exactly as in the source. The resolved behaviour is **recorded, not overridden**: stage 00 and every run persist `booster.save_config()` verbatim, which carries `tree_method`, `updater` and `objective` as the library resolved them on this platform. | **B** |
| `use_label_encoder` | **omitted** — the argument no longer exists in XGBoost 3.x and was a no-op; omission is behaviour-preserving | **C** |
| scaling | none | **B** |

**No other source argument is omitted.** The only permissible omissions are obsolete arguments that no longer exist and are behaviour-preserving to remove.

## 9.4 Multilayer Perceptron — Keras / SciKeras / TensorFlow

Framework chosen to match the source implementation family and because it is the only route that supports class weighting for an MLP (**B**).

**Grid**

| Parameter | Values | Cat. |
|---|---|:-:|
| `hidden_layers` | `[64]`, `[128]`, `[300]`, `[128, 64]`, `[300, 128]`, `[300, 128, 64]` | **A** |
| `activation` | `relu`, `tanh` | **A** |
| `batch_size` | `16`, `32`, `64` | **A** |
| imbalance | SMOTE \| Keras `class_weight` | **A** |

**72 configurations.** No architecture dropped, no batch size fixed, no reduction for runtime.

**Fixed architecture and defaults**, from `create_model` in `nnet.ipynb`:

| Element | Value | Cat. |
|---|---|:-:|
| Model type | `Sequential` | **B** |
| First layer | `Dense(hidden_layers[0], input_dim=n_features, activation=activation)` | **B** |
| Further layers | `Dense(units, activation=activation)` for each subsequent entry | **B** |
| Output layer | `Dense(3, activation='softmax')` — three-unit softmax | **B** |
| Loss | `'sparse_categorical_crossentropy'` | **B** |
| Optimizer | `'adam'` passed as a **string**, so Keras defaults apply: `learning_rate=0.001`, `beta_1=0.9`, `beta_2=0.999`, `epsilon=1e-7`. `Adam` is imported in the source but **never instantiated**. | **B** |
| Compile metric | `['accuracy']` — monitoring only, never a selection metric | **B** |
| Dropout | **none** | **B** — verified absent |
| Kernel / bias regularization | **none** | **B** — verified absent |
| Initialization | Keras `Dense` defaults — `glorot_uniform` kernel, `zeros` bias | **B** |
| `epochs` | `100` | **A+B** |
| Early stopping / callbacks | **none** | **A+B** — verified absent |
| `verbose` | `0` | **B** |
| scaling | `StandardScaler` inside the pipeline | **B** |
| Seeding | `PYTHONHASHSEED=42`, `random.seed(42)`, `np.random.seed(42)`, `tf.keras.utils.set_random_seed(42)` before each fit; `tf.config.experimental.enable_op_determinism()` attempted with its success recorded; `TF_NUM_INTRAOP_THREADS` / `TF_NUM_INTEROP_THREADS` pinned; CPU-only | **C** |

Residual nondeterminism, if any, is **measured once** in stage 06 — the same configuration fitted twice on the same fold, delta recorded in `mlp_determinism_check.json` — and reported rather than assumed away.

---

# 10. Outer-CV and inner-validation mechanics

## 10.1 The nested loop

```
for each dataset D  (position x horizon, 16 of them):

    K          = cv_plan[D]                                 # 10 where valid; see §5.1
    outer      = persisted OUTER_FOLDS.csv rows for D       # shared by all 4 algorithms
    X_train_D  = ALL candidate MODEL_FEATURE columns, TRAIN rows only
    y_train_D  = final_class, TRAIN rows only

    for each algorithm M in (LogReg, RF, XGBoost, MLP):
        for fold f = 1..K:

            # ---- 1. the outer-validation fold is sealed from here on
            otr = players labelled OUTER_TRAIN in fold f
            ova = players labelled OUTER_VAL   in fold f

            # ---- 2. inner validation split, read from INNER_SPLITS_CV.csv
            itr = players labelled INNER_TRAIN for (D, f)
            iva = players labelled INNER_VAL   for (D, f)        # itr + iva == otr

            # ---- 3. the full grid x both imbalance arms, scored on the inner split only
            best = None
            for cfg in GRID[M] x {smote, weight}:        # §9; 8 / 1440 / 480 / 72
                pipe = build_pipeline(M, cfg)            # §7; selector INSIDE the pipeline
                fit_pipeline(pipe, X[itr], y[itr], cfg)  # §8.3 -- the ONE fit entry point;
                                                         # imputer, selector, scaler, SMOTE
                                                         # ALL fitted on inner-train only;
                                                         # weights, where used, from y[itr]
                s = macro_roc_auc_ovr(y[iva], pipe.predict_proba(X[iva]))
                record(D, M, f, cfg, s)
                if tie_break_better(s, cfg, best): best = (s, cfg)

            # ---- 4. refit the winner on the COMPLETE outer-training portion
            final_pipe = build_pipeline(M, best.cfg)
            fit_pipeline(final_pipe, X[otr], y[otr], best.cfg)   # §8.3; selection refits on
                                                         # outer-train; weights from y[otr];
                                                         # the tuned imbalance ARM is preserved

            # ---- 5. ONE evaluation of the outer-validation fold
            record_fold_metrics(D, M, f,
                                y[ova],
                                final_pipe.predict(X[ova]),
                                final_pipe.predict_proba(X[ova]),
                                best.cfg,
                                final_pipe.named_steps['select'].selected_)
```

This preserves the paper's explicit structure: *"Model selection and evaluation were performed using stratified 10-fold cross-validation... Within each fold, hyperparameter tuning was conducted using an inner validation split drawn from the training portion. Dimensionality reduction was applied based exclusively on the training data to avoid data leakage."* (**A**)

The inner validation is a **single stratified split**, as the paper's singular phrasing states — not an inner K-fold.

*Documented discrepancy:* the public implementation performs **one global `GridSearchCV(cv=10)` on the complete 80% training partition** with no outer loop, and consumes a hardcoded feature list from `utils.get_selected_features(n)` rather than selecting per fold. We implement the paper's structure (**A**).

## 10.2 Disclosed consequence

With up to 1,440 configurations scored on an inner-validation split whose minority-class support is small, inner selection will be noisy and exact or near ties will be common. This follows directly from applying the paper's structure to a minority class far rarer than the NBA's. It is accepted under the governing hierarchy, disclosed in the limitations, and made reproducible — not resolved — by the tie-break rules in §11.2.

---

# 11. Tuning criterion and tie-breaks

## 11.1 The criterion

**Macro ROC AUC, One-vs-Rest** — one criterion, identical for all four algorithms and all 16 datasets. **Category C.**

Rationale: ROC AUC is a primary metric in the paper; the paper reports multiclass ROC AUC using OvR; macro averaging weights all three career classes equally; it avoids optimizing different algorithms against different objectives; and it is less threshold-sensitive than F1 under severe imbalance.

*Why this cannot be lifted from the source:* the public code uses **three different answers** — `scoring='roc_auc_ovo'` for LogReg and KNN, `scoring='f1_macro'` for RF and XGBoost, and no grid search at all for the MLP. Tuning competing algorithms against different objectives would invalidate the algorithm comparison, so a single pre-registered criterion is required. It is labelled **C** and the manuscript never implies the NBA authors used one common criterion.

**This is the tuning objective only, not the evaluation hierarchy.** Macro AP is a **co-primary predictive-performance metric** (§1.3) and is always computed and reported alongside, at every level, together with Macro F1, Precision, Recall and all class-level values. Using one criterion for selection and two for evidence is deliberate: a single objective keeps model selection comparable across the four algorithms, while the performance-based evidence for algorithm comparison, H1 and H3 rests on both metrics the paper named as primary.

The tuning criterion never changes between algorithms, datasets, folds or representations.

## 11.2 Tie-breaks

Applied **only** to exact ties in the inner-validation score. **Never** informed by outer-validation or test behaviour.

| Algorithm | Priority after an exact tie |
|---|---|
| **LogReg** | 1. smaller `C` (stronger regularization) → 2. fixed grid order |
| **RF** | 1. fewer `n_estimators` → 2. smaller `max_leaf_nodes` → 3. shallower `max_depth` (`None` ranks last, as deepest) → 4. larger `min_samples_leaf` → 5. larger `min_samples_split` → 6. fixed grid order |
| **XGB** | 1. fewer `n_estimators` → 2. shallower `max_depth` → 3. fixed grid order for `learning_rate` and `subsample` — **no defensible complexity ordering exists for these two and none is invented** |
| **MLP** | 1. fewer total hidden units (`[64] < [128] < [128,64] < [300] < [300,128] < [300,128,64]`) → 2. fewer layers → 3. fixed grid order for `activation` and `batch_size` — **no defensible ordering, none invented** |
| **Imbalance arm** | no defensible ordering; fixed order, SMOTE before weighting — documented as arbitrary-but-frozen |

The fixed grid order is the literal iteration order of the grids as written in §9, which is deterministic.

---

# 12. Final model fitting and test evaluation

## 12.1 Procedure

```
for each dataset D, for each algorithm M:

    1. X_cand = ALL candidate MODEL_FEATURE columns, TRAIN rows only     # NOT Table B
       itr, iva = INNER_SPLIT_FINAL.csv rows for D                       # 80/20, seed 42

    2. for cfg in GRID[M] x {smote, weight}:                             # the identical grid
           pipe = build_pipeline(M, cfg)
           fit_pipeline(pipe, X_cand[itr], y[itr], cfg)                  # §8.3; selection on
                                                                         # inner-train; weights
                                                                         # from y[itr]
           s = macro_roc_auc_ovr(y[iva], pipe.predict_proba(X_cand[iva]))
       final_cfg = argmax with the §11.2 tie-break                       # same mechanism as CV

    3. final_pipe = build_pipeline(M, final_cfg)
       fit_pipeline(final_pipe, X_cand[TRAIN], y[TRAIN], final_cfg)      # §8.3; selector refits
                                                                         # on all 80%; weights
                                                                         # from y[TRAIN]

    4. AUDIT 09-A (hard):
           final_pipe.named_steps['select'].selected_ == FINAL_SET[D]
           sha256(sorted(selected_))                  == checksum[D]

    5. y_pred  = final_pipe.predict(X_cand[TEST])
       y_proba = final_pipe.predict_proba(X_cand[TEST])                  # ONE evaluation

    6. persist final_pipe, predictions, probabilities, all §13 metrics,
       the confusion matrix, and the configuration record
```

## 12.2 The write-once evaluation log

Stage 09 maintains `test_evaluation_log.csv` with one appended row per `(dataset, algorithm)` evaluation, timestamped and hashed. A second row for the same cell is an audit failure. This makes a second test evaluation structurally detectable.

## 12.3 "Best algorithm"

All four algorithms are reported for every cell; none is dropped. Hyperparameters and imbalance treatment are selected **only** from training and inner-validation data. Test results may be used **descriptively** to compare algorithms in the Results section. Where the manuscript uses the phrase "best-performing model", it is defined as **a post-hoc descriptive label applied to the already-frozen test results**, not a further model-selection step. **No model is retrained, altered, re-tuned or re-evaluated after any test metric has been seen.**

---

# 13. Metric definitions

## 13.1 Single-model metrics

```
CLASS ORDER (frozen everywhere)   Regular = 0, Elite = 1, Superstar = 2
MACRO                             the unweighted arithmetic mean over exactly those three

Precision / Recall / F1           sklearn.metrics.precision_recall_fscore_support(
                                    y_true, y_pred, labels=[0,1,2],
                                    average=None | 'macro', zero_division=0)
                                  per-class support printed beside every per-class value

ROC AUC                           sklearn.metrics.roc_auc_score(
                                    y_true, y_proba, multi_class='ovr',
                                    average=None | 'macro', labels=[0,1,2])
                                  y_proba comes from the SINGLE multiclass model

Average Precision (AP)            sklearn.metrics.average_precision_score(
                                    label_binarize(y_true, classes=[0,1,2]),
                                    y_proba, average=None | 'macro')

Accuracy                          recorded, descriptive only, never a selection metric
Confusion matrix                  confusion_matrix(y_true, y_pred, labels=[0,1,2])
```

ROC AUC uses the documented One-vs-Rest multiclass convention (**A+B** — the paper states OvR; the source's `utils.py` calls `roc_auc_score(..., multi_class='ovr', average="macro")`).

Precision-recall performance is **Average Precision (AP)**, computed with `average_precision_score` under one-vs-rest, **used as the operational implementation of PR performance and matching the source implementation** (**B** — `utils.py` calls `average_precision_score(y_test, y_pred_proba, average="macro")`). The paper's term is "PR AUC"; our operational quantity is AP, and the protocol makes no claim that AP and a numerically integrated area under a precision-recall curve are identical estimators.

**Undefined values.** `zero_division=0` for Precision, Recall and F1. A metric that is mathematically undefined for a fold — for instance per-class AP where that class has no positives in the evaluation set — is recorded as `NaN`, counted in `undefined_metric_folds.csv`, excluded from the mean **with the effective n printed beside it**, and footnoted in the table. **No fold is ever silently dropped.**

**Per-class AUCs come from the single multiclass model's probabilities.** No separate binary models are fitted and no new splits are created to obtain them (**C**). *Documented discrepancy:* the public code obtains its per-class ROC AUC and precision-recall figures by fitting **separate binary one-vs-rest models with their own re-splits** per class; we do not.

§13.1 applies wherever **one** model produced every probability in the evaluation set — that is, every per-cell result in stages 07, 08 and 09, and every per-position result anywhere. It does **not** apply across positions; see §13.2.

---

## 13.2 Cross-position metrics — the position-stratified definitions

An overall horizon result spans four **independently fitted** position models. Their probability scales are not guaranteed to be comparable, and the protocol adds **no calibration step**, because calibration is absent from the NBA study. Therefore the metrics split into two routes (**C**).

### 13.2.1 Pooled hard-label metrics — computed directly on the concatenated set

Predicted labels are categorical, so pooling them compares no scores across models. Computed exactly as in §13.1 on the concatenated held-out player set:

```
Precision, Recall, F1   per class and macro, zero_division=0
Accuracy                descriptive only
Confusion matrix        labels=[0,1,2]
```

These are the **pooled** metrics and are labelled "pooled" in every output.

### 13.2.2 Position-stratified ROC AUC

For class `c` (One-vs-Rest) and position `p`, using **only** position `p`'s own model probabilities for class `c` on position `p`'s held-out rows:

```
n_pos(p,c) = held-out players in p whose true class is c
n_neg(p,c) = held-out players in p whose true class is not c
AUC(p,c)   = roc_auc_score( 1[y==c] , proba_p[:, c] )          # within p only
w(p,c)     = n_pos(p,c) * n_neg(p,c)                           # comparable pairs in p
```

The class-level stratified AUC is the pair-count-weighted mean:

```
                     SUM_p  w(p,c) * AUC(p,c)
AUC_strat(c)  =     --------------------------          over positions with w(p,c) > 0
                        SUM_p  w(p,c)
```

The overall figure is the unweighted mean over the three classes:

```
Macro_ROC_AUC_strat  =  ( AUC_strat(Regular) + AUC_strat(Elite) + AUC_strat(Superstar) ) / 3
```

**Why this weighting.** By the Mann-Whitney identity, `w(p,c) * AUC(p,c)` is the number of concordant positive-negative pairs inside position `p`. The weighted mean is therefore exactly

```
total concordant pairs across positions / total comparable pairs across positions
```

where a pair is comparable **only if both members come from the same position cohort**. The quantity has a precise reading: *the probability that a randomly chosen player of class `c` is ranked above a randomly chosen player not of class `c`, given that both are drawn from the same position cohort.* No GK probability is ever compared with a FWD probability. This is the standard stratified concordance estimator; it introduces no model, no calibration and no tuning.

A position with `w(p,c) = 0` is excluded from that class's aggregation and the exclusion is recorded in `position_stratified_auc.csv`. Stage 03's stop conditions make this unreachable in practice.

### 13.2.3 Position-stratified average precision

Average precision has no pair decomposition, so it is weighted by the quantity it averages over — the positives:

```
AP(p,c)  = average_precision_score( 1[y==c] , proba_p[:, c] )   # within p only

                    SUM_p  n_pos(p,c) * AP(p,c)
AP_strat(c)  =     -----------------------------       over positions with
                       SUM_p  n_pos(p,c)                n_pos(p,c) >= 1 and n_neg(p,c) >= 1

Macro_AP_strat  =  ( AP_strat(Regular) + AP_strat(Elite) + AP_strat(Superstar) ) / 3
```

This is reported as **"position-stratified average precision"** and **never** as a pooled AP or pooled PR AUC.

**Mandatory accompanying baseline.** AP's no-skill baseline is the class prevalence, which differs by position. Every `AP_strat(c)` is therefore reported beside its matching positives-weighted mean prevalence:

```
                         SUM_p  n_pos(p,c) * [ n_pos(p,c) / N(p) ]
baseline_strat(c)  =    -------------------------------------------
                                SUM_p  n_pos(p,c)
```

so the reader always sees the lift over no-skill rather than a bare number. The per-position `AP(p,c)`, `n_pos(p,c)` and prevalence are published in `position_stratified_ap.csv` so any other aggregation can be recomputed from the record.

**Optional derived quantity.** `lift_strat(c) = AP_strat(c) / baseline_strat(c)` may be reported as a descriptive aid. It is **not** a primary metric, is never used for tuning, ranking, hypothesis verdicts or the H3 comparison, and never replaces `AP_strat(c)` and `baseline_strat(c)`, both of which are always shown.

### 13.2.4 Scope

§13.2 governs every **overall horizon** result (stage 10), the H1 co-primary and secondary metrics (§14), and the H3 co-primary metrics (§18). Per-cell and per-position results continue to use §13.1 unchanged.

---

# 14. H1 — horizon analysis

## 14.1 The overall horizon result

At each horizon the four position cohorts partition the whole population, and the split is player-level, so the four position test sets partition the held-out set exactly.

```
for horizon H in {RS1, RS1-2, RS1-3, RS1-5}:
    for algorithm M in {LogReg, RF, XGBoost, MLP}:

        parts  = [ stage-09 test predictions of (GK,H,M), (DEF,H,M),
                                                 (MID,H,M), (FWD,H,M) ]
        pooled = concat(parts)

        ASSERT 10-A   pooled['wyscout_id'].is_unique
        ASSERT 10-B   set(pooled['wyscout_id']) == set of TEST ids in SPLIT_MANIFEST
        ASSERT 10-C   len(pooled) == number of unique TEST player ids in SPLIT_MANIFEST
        ASSERT 10-D   pooled class totals == TEST class totals in SPLIT_MANIFEST

        # ---- route 1: hard labels, pooled directly  (§13.2.1)
        pooled Precision / Recall / F1 per class and macro, accuracy, confusion matrix

        # ---- route 2: probabilities, position-stratified  (§13.2.2, §13.2.3)
        for p in {GK, DEF, MID, FWD}:
            for c in {Regular, Elite, Superstar}:
                AUC(p,c), AP(p,c), n_pos(p,c), n_neg(p,c), prevalence(p,c)
                     computed on part p ALONE, from part p's own model probabilities
        AUC_strat(c), AP_strat(c), baseline_strat(c)      then macro over the 3 classes
```

Each player is scored by the model of **their own position cohort at that horizon**. **Predictions are never mixed across algorithms** — an overall result for an algorithm uses only that algorithm's four position models. **Probabilities are never ranked across positions**, which is the whole point of route 2.

**The held-out N and its class composition are read from `SPLIT_MANIFEST.csv`; this protocol states no expected value.** Every table and every sentence of prose uses the realized figures emitted by stage 03 and re-asserted by 10-A to 10-D.

These overall results are the closest direct analogue to the paper's one-, three- and five-season results, and are the **primary evidence for H1**.

## 14.2 Reporting levels

- **Co-primary** — the overall **position-stratified Macro ROC AUC** (§13.2.2) **and** the overall **position-stratified Macro AP with its prevalence baseline** (§13.2.3), at RS1 → RS1–2 → RS1–3 → RS1–5, per algorithm. Both are reported for every contrast; neither is the single headline. Because the split is player-level and every player appears at every horizon, **the same individuals are compared across all four horizons.**
- **Secondary** — the pooled Macro F1 (§13.2.1); Precision and Recall; per-class values of all metrics; accuracy descriptively; and the position-specific results.
- **Position-specific detail** — the same horizon progression separately for GK, DEF, MID and FWD, computed under §13.1 because each is a single-model result. This remains the detailed football analysis.
- **Standing caveat on every per-position panel:** players whose position cohort changes between horizons mean that position-specific horizon comparisons involve **changing cohort composition**, whereas the overall player-level comparison retains the same individuals. The per-dataset counts come from `cohort_change_by_dataset.csv`.
- **Standing caveat on the overall horizon comparison:** the held-out player population is **identical across all four horizons**, but a player who changes position cohort may be **evaluated by a different position-specific model** at a later horizon. The overall comparison therefore uses the **same held-out individuals**, while the **position/model strata are not necessarily fixed across horizons**. This is an interpretation caveat and **changes nothing in the metric construction** — the §13.2 aggregation is computed per horizon from whatever cohort each player occupies at that horizon, which is exactly the frozen design. The number of players whose cohort differs from their RS1 cohort, per horizon, is published in `cohort_change_by_dataset.csv` and restated beneath every overall H1 table and figure.

## 14.3 The frozen H1 interpretation rule

H1 is directional: performance is expected to improve as the observation horizon lengthens. Interpretation is **descriptive**, as in the NBA study, and introduces **no significance test and no numerical threshold**.

**Always reported, for BOTH co-primary metrics** (position-stratified Macro ROC AUC and position-stratified Macro AP with its baseline):

1. Δ from RS1 to **RS1–2**, per algorithm.
2. Δ from RS1 to **RS1–3**, per algorithm.
3. Δ from RS1 to **RS1–5**, per algorithm.
4. The **direction** of each of those three contrasts, per algorithm.
5. **Monotonicity** across the intermediate horizons — a descriptive observation only, never required.
6. **Any disagreement between ROC AUC and AP** — stated explicitly wherever the two co-primary metrics point in different directions, for a given algorithm or horizon.
7. The same items for the secondary metrics, so a divergence is visible rather than hidden.
8. The **strata caveat** of §14.2 restated with every overall H1 table and figure: the same held-out individuals are compared across horizons, but the position/model strata need not be fixed across horizons.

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

RS1–2 is treated identically to the other three horizons in feature selection, CV, tuning, final testing, SHAP, misclassification analysis, statistical comparison, tables, figures and interpretation. It is **not** an appendix or auxiliary analysis (**C**).

---

# 15. SHAP and H2

H2 is evaluated through SHAP, paralleling the paper's treatment of PER and WS. **There is no advanced-feature ablation experiment** (**A**). The question is not whether performance drops when advanced features are removed, but whether advanced professional indicators emerge as consistently important signals in the trained models.

## 15.1 Input contract

The primary analysis explains the **final estimator in its actual final selected feature space** — not the complete pipeline, and not a pre-transformed matrix fed to a pipeline callable.

```
for each final RF / XGB / MLP model of dataset D:

  1. take the RAW candidate matrices  X_train_cand (the full 80%)  and  X_test_cand

  2. pass both through the ALREADY-FITTED deterministic preprocessing steps of that
     final pipeline, in pipeline order, skipping the resampler:

         imputer  ->  selector  ->  scaler (LogReg/MLP arms only; absent for RF/XGB)

     SMOTE is NEVER applied at transform time.
     In a SMOTE arm the scaler is the one fitted on resampled data, applied to raw rows,
     which is exactly the pipeline's own predict-time behaviour.

  3. obtain  X_train_finalspace  and  X_test_finalspace  as DataFrames whose columns are
     the explicit final feature names in the selector's output order

  4. AUDIT 13-A (hard):  list(X_train_finalspace.columns)
                      == list(X_test_finalspace.columns)
                      == FINAL_SET[D]            (and the stage-05 checksum matches)
     No ranking, table or figure may be produced before this passes.

  5. explainer   = shap.Explainer(final_estimator.predict_proba, X_train_finalspace)
     shap_values = explainer(X_test_finalspace)
```

`final_estimator` is the fitted classifier itself (`final_pipe.named_steps['model']`), so every SHAP value corresponds to a feature the classifier actually consumed and **nothing is preprocessed twice**.

## 15.2 Specification

| Aspect | Specification | Cat. |
|---|---|:-:|
| Models | RF, XGBoost, MLP — 48 instances (3 × 4 positions × 4 horizons). **Logistic Regression excluded** from the primary SHAP comparison. | **A** |
| Explainer | `shap.Explainer` on the estimator's `predict_proba` — the model-agnostic auto-explainer. **Not `TreeExplainer`**, even for RF and XGBoost. | **B** — `utils.py` line 88; no `TreeExplainer` appears anywhere in the source |
| Background | the full 80% training rows in final feature space. SHAP's `Independent` masker subsamples to **100 rows** (`max_samples=100`, verified in `shap/maskers/_tabular.py`), which is also what the source received. | **B** |
| Explained | the held-out test rows in final feature space | **B** |
| Per-class values | preserved: `np.mean(np.abs(values), axis=0)` → shape (features × 3) | **A+B** |
| Global ranking | **the sum of the three class-specific mean-absolute SHAP values** — rank-equivalent to their mean, applied uniformly to all three model families | **C** — the source's two notebooks disagree: `utils.py` sorts by the class columns, `nnet.ipynb` by the cross-class sum |
| Figures | stacked horizontal bar, **Top-3** per dataset × algorithm → Figure set F, panelled by position across the four horizons | **A+B** |
| Prohibitions | SHAP never informs feature selection or model selection. The explainer and background size are **not** changed for speed. If computational failure is demonstrated, the evidence is reported and **one** replacement rule is approved for **both** representations before either changes. | **A** |

## 15.3 Rank construction, within a cell

A **cell** is one `(position, horizon, algorithm)` triple — 48 of them. Within a cell, every feature of that cell's final selected set receives:

```
importance   = sum over the 3 classes of mean|SHAP|        (§15.2 global ranking rule)
rank         = 1 for the largest importance, ascending
n_cell       = number of selected features in that cell
percentile   = 1 - (rank - 1) / (n_cell - 1)               in [0, 1]; 1.0 = most important
               ( defined as 1.0 when n_cell == 1 )
```

The **rank percentile** exists because cells differ in width: rank 3 of 12 and rank 3 of 30 are not the same statement. All cross-cell aggregation uses the percentile, never the raw rank.

Ties in importance are broken by the feature's own cross-class sum at full precision, then lexicographically by column name.

**Top-3** per cell feeds the figures; **Top-5** per cell feeds the ranking tables.

## 15.4 `FEATURE_FAMILY_MAP.csv` — frozen in stage 00

Created **before any SHAP value is computed**, so that no feature can be classified after its rank is known. It assigns each of the **65 distinct candidate features** exactly one conceptual family, validated against the 16 POOL headers (no unmapped feature; no map entry that is not a candidate).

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

Note the structural asymmetry: `TRADITIONAL_OUTPUT` has 2–4× as many eligible members as `ADVANCED_PERFORMANCE` in every position. Every family comparison therefore uses **per-member** statistics (mean/median rank percentile, Top-k appearance rate per eligible member), never raw counts, which would otherwise favour the larger family by construction.

The map file is identical across both representations and is part of the §18.1 shared bundle.

## 15.5 Rank aggregation and the H2 summaries

**The eligibility rule.** A feature is *eligible* in a cell only if it belongs to that position's candidate pool **and** survived selection into that cell's final feature set. A feature is **never** assigned a rank, a percentile or a worst-case value in a cell where it was not eligible. Non-eligibility is never treated as low importance.

**The two NBA rank perspectives, made eligibility-aware** (**C**, revised because our four positions have different candidate feature spaces where the NBA had one):

- **Perspective 1 — across horizons, within a position, per algorithm.** For each position and each of RF / XGBoost / MLP, average a feature's rank percentile over the horizons of that position in which it was eligible, and record the eligible-cell count beside every mean. This is the direct analogue of the paper's "average ranks for each attribute across datasets for each ML algorithm", restricted to the one feature space in which the average is meaningful. **No raw column rank is averaged across positions.**
- **Perspective 2 — across algorithms, within a dataset.** For each `(position, horizon)` cell, average a feature's rank percentile over the three ML algorithms. This is already confined to a single feature space and needs no revision; it is the direct analogue of the paper's second perspective.

**Cross-position statements** are made **only** through the frozen family map. No column-level quantity is ever aggregated across positions.

**Pre-specified H2 summaries**, computed for every family and reported in Table G:

1. **Top-3 and Top-5 appearance frequency by family** — the number of cells in which at least one member of the family appears in the Top-k, and the per-eligible-member appearance rate, over the cells where the family has ≥1 eligible member.
2. **Rank-percentile distribution by family** — mean, median and IQR of the rank percentile of the family's eligible members, per position and pooled across positions at family level.
3. **The `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` contrast** — the difference in mean and in median rank percentile between the two families, computed only over cells where **both** families have ≥1 eligible feature, reported per position, per horizon, per algorithm, and overall.
4. **Consistency** — whether the sign of that contrast is stable across the three algorithms and across the four horizons, within each position.
5. **Selection frequency by family** — from stage 05 and stage 08, the fraction of eligible candidates per family that survived into the final set and the per-fold retention rate. This makes a family that is systematically *dropped before SHAP* visible, rather than silently absent from the rankings.

## 15.6 The frozen H2 interpretation rule

H2 is interpreted from the **consistency and prominence** of advanced indicators in the SHAP rankings, as the NBA study interpreted it. **No counting threshold and no significance test is introduced.**

The complete frozen evidence package is the five summaries of §15.5, read together:

1. the `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` rank-percentile contrast;
2. Top-3 and Top-5 per-eligible-member appearance rates by family;
3. selection frequency by family;
4. consistency of the contrast across the four positions;
5. consistency across the three algorithms and across the four horizons.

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

Magnitudes, per-position contrasts, per-member rates and the eligible-member counts are **always reported alongside the verdict**, so the family-level evidence stays visible regardless of the verbal conclusion. **No additional threshold is invented after results are seen.**

**No ablation is performed**, and SHAP never informs feature or model selection.

## 15.7 The frozen SHAP additivity audit

The explainer that `shap.Explainer(callable, DataFrame)` resolves to is **not fixed across cells**, and the protocol does not force one. Verified from the pinned SHAP source (`shap/explainers/_explainer.py`, the `algorithm == "auto"` branch): a callable model with an `Independent` masker dispatches on the **number of features**:

```
masker.shape[1] <= 10   ->  ExactExplainer          (enumerates all coalitions)
masker.shape[1]  > 10   ->  PermutationExplainer    (max_evals default 500)
```

Our final feature sets differ in width per cell, so **narrow cells may receive the Exact explainer and wide cells the Permutation explainer.** This is the source-resolved behaviour and is preserved; it is **recorded per model** in `shap_explainer_registry.csv` (cell, resolved explainer class, `masker.shape`, background rows, `max_evals`, derived `npermutations`), never overridden.

**Is exact additivity theoretically expected? Yes, in both branches.**

- `ExactExplainer` enumerates the full coalition space, so local accuracy holds by construction.
- `PermutationExplainer` is documented in the pinned source as a method that *"guarantees local accuracy (additivity) by iterating completely through an entire permutation of the features in both forward and reverse directions"*. Each complete permutation is a telescoping sum from the background to the instance, so local accuracy holds for every permutation individually and therefore for their mean — **independently of how many permutations are run**. With `max_evals = 500` and `npermutations = max_evals // (2M + 1)`, our widest cell (41 candidate features, so at most 41 selected) yields `npermutations >= 6`; the explainer raises only when `npermutations == 0`, which needs `M > 249`. Additivity is therefore expected to hold to floating-point accumulation, not approximately.

**The reconstructed quantity.** For every explained row `i` and every class `c`:

```
reconstructed[i, c]  =  base_values[i, c]  +  SUM_j shap_values[i, j, c]
reference[i, c]      =  final_estimator.predict_proba(X_test_finalspace)[i, c]
```

`reference` is recomputed from the same `X_test_finalspace` matrix handed to the explainer, so the audit tests the attribution, not the preprocessing.

**The frozen two-level rule** (recorded in `experiment_config.json` so both representations use the identical criterion):

```
HARD GATE        np.allclose(reconstructed, reference, atol=1e-2, rtol=1e-2)
                 -> on failure: STOP. Report the worst row, class, cell and difference.

DIAGNOSTIC BAND  np.allclose(reconstructed, reference, atol=1e-6, rtol=1e-5)
                 -> on failure: WARN and record. Not a stop.
```

**Why the hard threshold is `atol=1e-2, rtol=1e-2`.** It is **SHAP's own additivity tolerance**, taken from `TreeExplainer.assert_additivity` in the pinned source (`np.allclose(sum_val, model_output, atol=1e-2, rtol=1e-2)`), rather than a number we chose. Using the library's own criterion keeps the gate source-supported (**B** for the value, **C** for applying it to a model-agnostic explainer the library does not itself gate). Because additivity is theoretically exact here, a breach at this tolerance indicates a real defect — a mis-shaped matrix, the wrong estimator, or double preprocessing — which is exactly what a hard stop should catch.

**Why the tight band is diagnostic, not a gate.** `atol=1e-6, rtol=1e-5` reflects realistic floating-point accumulation over up to ~41 attribution terms and the permutation averaging. A breach there is a numerical-quality signal, not a correctness failure, so it is reported in `shap_additivity_audit.csv` (per cell: max absolute difference, max relative difference, worst row and class, hard-gate pass, diagnostic-band pass) and summarised in the stage README. **The hard feature-name and checksum audit 13-A is unaffected and remains an unconditional stop.**

---

# 16. Misclassification analysis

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
RF / XGBoost / MLP   that player's top SHAP drivers from stage 13
Logistic Regression  the literal string  SHAP = N/A
```

**Logistic Regression is not added to the primary SHAP experiment in order to populate these files.** It remains the benchmark model and stays outside the SHAP comparison, exactly as in the paper; its error cases are reported with the probabilities and feature values but without SHAP attribution, and the absence is recorded explicitly rather than left blank.

**Also tabulate**, as the paper does: error counts and rates per algorithm × dataset, expressed both as counts and as a percentage of that dataset's realized test set.

**Qualitative reading.** Written as descriptive interpretation only, examining why an early-career profile may have produced an incorrect long-term prediction — late development; strong early performance followed by decline; unusual playing-time trajectories; injuries; changes in competitive level; atypical market-value development.

**Hard constraints.** This analysis is strictly post-hoc. **No model is modified, refitted, re-tuned or re-selected after inspecting these cases.** Every interpretation carries a "descriptive only" marker. Error cases never feed back into feature selection, model selection or reporting choices.

Honest framing to be stated in the manuscript: because the realized per-dataset held-out minority counts are small, this is a **case-study section, not a statistical one**.

---

# 17. Friedman / Holm / Nemenyi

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
- **Blocks** are the persisted outer validation folds, which is valid precisely because stage 06 shares one fold assignment across all four algorithms — every row is a genuinely paired block (**C**; the source exposes no statistical-test code and the paper's wording is self-contradictory on this point).
- **Friedman α = 0.05** on the Holm-adjusted omnibus p-values.
- **Nemenyi α = 0.10**, i.e. the paper's 90% confidence level (**A**).
- Blocks per test = that dataset's K.

**Justification for the Holm correction (C).** The paper ran this comparison over 3 datasets; our operationalization produces 16 omnibus tests per metric family, so uncorrected testing would be expected to produce roughly one false positive per family by chance alone. Holm is the minimal, uniformly-more-powerful-than-Bonferroni correction and changes no other aspect of the published procedure. **Both the raw and the adjusted p-values are reported in Table I** so a reader can see exactly what the correction did.

**No additional primary family of Friedman tests is introduced.** Cross-dataset or cross-horizon omnibus tests are not part of the primary study; if ever wanted they are labelled exploratory extensions.

---

# 18. H3 — the representation comparison, pre-specified

**H3 — the context-adjusted representation *improves* predictive performance relative to the unadjusted representation.** Directional, matching the paper's own directional H3 ("Considering changes in playing style across NBA eras **improves** the performance of career trajectory prediction models").

**Evidence: the two co-primary metrics of §1.3** — overall position-stratified Macro ROC AUC and overall position-stratified Macro AP with its prevalence baseline — the same co-primary pair used for H1, fixed here in advance.

Executes **only** after both result packages are frozen and neither can change. Each researcher runs this entire protocol independently on their own 16 POOL files.

## 18.1 What must be byte-identical across the two representations

Shipped as one bundle **before either experiment starts**:

```
SPLIT_MANIFEST.csv          OUTER_FOLDS.csv            INNER_SPLITS_CV.csv
INNER_SPLIT_FINAL.csv       fold_checksums.txt         experiment_config.json + SHA-256
PROTOCOL.md                 common/selector.py         common/pipelines.py
common/metrics.py           all four grids             both imbalance arms
the tuning criterion        the tie-break rules        the ANOVA rule and threshold
the correlation rule        the pipeline orders        the SHAP procedure
the statistical procedure   every output schema        every random seed
FEATURE_FAMILY_MAP.csv      the §13.1 metric functions the §13.2 aggregation rules
the §14.3 H1 rule           the §15.5 H2 rules         the §18.4 H3 rule
fit_helper.py (§8.3)        requirements-experiment.txt  ENVIRONMENT_SPEC.json (§20.1)
```

### The software environment is part of the H3 contract

H3 is meant to isolate the **representation** difference. A library version difference between the two runs would be an uncontrolled confound on exactly that comparison, so the environment is frozen alongside the code (**C**).

**Must match exactly** — specified in `ENVIRONMENT_SPEC.json` (§20.1) and audited before Stage 07 in both runs:

```
Python          exact version
numpy · pandas · scikit-learn · scipy      exact versions
imbalanced-learn                            exact version
xgboost                                     exact version
tensorflow · keras · scikeras               exact versions
shap                                        exact version
scikit-posthocs                             exact version
deterministic settings                      PYTHONHASHSEED, all seeds,
                                            enable_op_determinism outcome,
                                            TF intra/inter-op thread counts
device                                      CPU-only
```

**Recorded but not required to be byte-identical:** OS build, CPU model, core count, RAM and wall-clock timings. These are captured in each run's own `environment_lock.json` and reported in Table J, so a reader can see whether the two runs shared hardware.

**Preferred execution.** Where practical, both representations are run in the **same pinned environment on the same machine**, which removes the question entirely. Where that is not practical, the §20.1 audit is the control, and any hardware difference is disclosed in the H3 limitations.

**No XGBoost, SHAP or TensorFlow version difference is permitted between the two runs.** A mismatch is a Stage-06 hard stop in the affected run, not a note in the discussion.

## 18.2 What is allowed to differ, because it is a result

Selected feature sets; best hyperparameters; chosen imbalance arm; best-performing algorithm; CV metrics; final test metrics; SHAP rankings; misclassification patterns. **These are never forced to match.**

## 18.3 Pre-registered comparisons

| Level | Compared | Metric route |
|---|---|---|
| **CO-PRIMARY — overall horizon** | the **16 overall-horizon cells** (4 horizons × 4 algorithms): paired Δ on **position-stratified Macro ROC AUC** and on **position-stratified Macro AP** (with baseline) | §13.2.2, §13.2.3 |
| **CO-PRIMARY — matched cells** | all **64** `position × horizon × algorithm` cells: paired Δ on Macro ROC AUC and on Macro AP | §13.1 |
| Secondary — overall horizon | the same 16 cells on pooled Macro F1 | §13.2.1 |
| Secondary — matched cells | the 64 cells on Precision, Recall and F1, per class and macro | §13.1 |
| Per position | the same comparison within each position, per horizon and per algorithm | §13.1 |
| CV | Table C mean ± SD per cell, with delta and sign | §13.1 |
| Selected features | Jaccard overlap per cell; features unique to each representation; selection-stability differences; **family composition of each final set** via the shared `FEATURE_FAMILY_MAP.csv` | — |
| Configurations | best hyperparameters and chosen imbalance arm per cell, with an agreement rate | — |
| SHAP | Top-3 and Top-5 overlap per cell; Spearman correlation of the within-cell rank percentiles; **family-level contrast differences** from §15.5 | — |
| Extreme errors | the two extreme-error sets; players misclassified under one representation only | — |

## 18.4 Inferential treatment and the frozen interpretation rule

The NBA study supports **no inferential test** for the representation comparison: it compared its two representations descriptively and used Friedman only for the algorithm comparison. H3 is therefore evaluated from the pre-specified descriptive evidence below. **No inferential H3 test will be added after the results are seen.** Adding one requires a pre-registered amendment before either experiment is unblinded. **None is currently registered.**

**Pre-specified descriptive summaries**, computed on **both co-primary metrics**:

1. **Paired Δ for every matched cell** — `adjusted − unadjusted`, for all 64 `position × horizon × algorithm` cells.
2. **Paired Δ for every overall-horizon cell** — all 16 `horizon × algorithm` cells.
3. **Mean and median paired Δ**, reported separately for the 64 matched cells and for the 16 overall-horizon cells.
4. **Number and proportion of positive deltas**, for each of those two sets.
5. **Overall-horizon Δ at each horizon**, per algorithm, so the trajectory of any representation effect across RS1 → RS1–5 is visible.
6. **Direction consistency across algorithms** — whether the sign of the overall-horizon Δ agrees across all four algorithms, at each horizon.
7. Items 1-6 computed for **each co-primary metric separately** — position-stratified Macro ROC AUC and position-stratified Macro AP with its baseline — plus the same for the secondary metrics, so a divergence between metrics is visible rather than hidden.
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

## 18.5 A documented ambiguity in the source study

The NBA paper defines Friedman and Nemenyi as a comparison of **algorithm** performance, and reports statistically significant algorithm differences on some temporal datasets. Its conclusion then cites statistically significant performance differences while describing **H3 as partially supported** — even though the published procedure specifies **no direct paired inferential test comparing the era-adjusted and unadjusted representations themselves**.

This is an ambiguity in the source, and it is recorded here as such rather than quietly repaired.

Our study therefore:

- **reproduces Friedman / Nemenyi for the algorithm-comparison question**, which is what the published procedure actually tests (§17);
- **compares the two representations through the fully pre-specified paired evidence package of §18.3–18.4**, which reports direction, magnitude, agreement and disagreement, and publishes every paired delta;
- **does not attribute inferential significance to RAW-versus-adjusted differences**, because no source-supported representation-level test exists;
- adds no new inferential test of its own (§18.4).

The manuscript states this as **a documented ambiguity in the source study, not as an error we silently corrected**, and it appears in the limitations alongside the other documented paper-versus-code discrepancies of §6.1, §8.1, §10.1 and §13.1.

## 18.6 Prohibitions

Neither researcher changes their experimental protocol based on the other's results. Neither experiment is rerun, re-tuned or re-reported after alignment. No modeling step needs to be rerun to create the comparison.

---

# 19. Paper-ready tables and figures

Enumerated before any result exists, so nothing is chosen after seeing which results are attractive.

| ID | Output | Content | Stage |
|---|---|---|---|
| **Table A** | Dataset description | per cell: N, class counts and %, candidate feature count, selected feature count | 01, 05 |
| **Table B** | Final selected feature sets | the 16 sets, with full provenance and checksums | 05 |
| **Table B2** | Selection stability | per-feature retention frequency across outer folds | 08 |
| **Table C** | Cross-validation performance | F1 and ROC AUC mean ± SD, per class and macro, per cell; AP, Precision, Recall | 08 |
| **Table D** | Final test performance | per class and macro Precision, Recall, F1, ROC AUC, AP; confusion matrices | 09 |
| **Table D2** | **Overall horizon performance** | per horizon × algorithm: **pooled** hard-label Precision/Recall/F1/accuracy (§13.2.1) and **position-stratified** Macro ROC AUC and Macro AP with baseline (§13.2.2–3), each column labelled with its route; per-position AUC/AP, n_pos, n_neg and prevalence published beneath | 10 |
| **Table E1** | Algorithm comparison | ranking per cell and per overall horizon on **both co-primary metrics**, each labelled with its §13.1 or §13.2 route; win grid | 11 |
| **Figure E2** | **Overall H1 curves** | **both co-primary metrics** across the four horizons, per algorithm — position-stratified Macro ROC AUC and position-stratified Macro AP with its baseline, shown as equal panels — with pooled Macro F1 as a secondary panel | 12 |
| **Figure E3** | Per-position H1 curves | the same, four panels, each with the cohort-composition caveat | 12 |
| **Figure F** | SHAP Top-3 | RF, XGBoost, MLP × 4 positions × 4 horizons | 13 |
| **Table G** | SHAP feature ranking and H2 | Top-5 per cell; both eligibility-aware rank perspectives (§15.5); the five pre-specified family summaries including the `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` contrast and selection frequency by family | 14 |
| **Table H** | Misclassification analysis | extreme errors for **all four** algorithms, with probabilities, feature values, and `shap_drivers` — SHAP attributions for RF/XGB/MLP and the literal `SHAP = N/A` for Logistic Regression | 15 |
| **Figure H2** | Error counts | per algorithm × dataset, counts and % of the realized test set | 15 |
| **Table I** | Statistical model comparison | Friedman raw and Holm-adjusted p; Nemenyi matrices; CD diagrams | 16 |
| **Table J** | *(H3)* Representation comparison | matched RAW vs adjusted comparison at every level of §18.3, with the §18.4 descriptive summaries computed for **both co-primary metrics** and the pre-specified §18.4 interpretation | 18 |

**No output is added, dropped or reframed after results are seen.** Additions require a logged amendment in `AMENDMENTS.md`.

---

# 20. Reproducibility artefacts

**Stage 00 records:** this document; `experiment_config.json` + SHA-256; `environment_lock.json` containing Python, numpy, pandas, scikit-learn, scipy, xgboost, shap, imbalanced-learn, scikit-posthocs, tensorflow and scikeras versions, OS, CPU, thread settings, determinism flags, and the XGBoost `booster.save_config()` capture of the resolved `tree_method` / `updater` / `objective`; every random seed; every non-grid model default of §9; and `nba_source_evidence/`.

## 20.1 `ENVIRONMENT_SPEC.json` and the compatibility audit

Stage 00 emits **`ENVIRONMENT_SPEC.json`** — the *required* environment, as distinct from each machine's observed `environment_lock.json`. It contains the exact pinned version of every library listed in §18.1, the deterministic settings, and the CPU-only requirement. It is part of the §18.1 shared bundle and is byte-identical across both representations.

**Before Stage 07, in each run**, an audit compares the observed `environment_lock.json` against `ENVIRONMENT_SPEC.json`:

```
PASS   every required library version matches exactly
       every deterministic setting matches
       the device is CPU-only
       the weight-routing tests WR-1 ... WR-6 passed on THIS build

STOP   any required version differs
       any deterministic setting differs
       execution is not CPU-only

NOTE   OS build, CPU model, core count, RAM and timings differ
       -> recorded in environment_compatibility_audit.json and surfaced in Table J,
          never a stop
```

**Stage 01 records:** SHA-256 of each of the 16 input POOL files.

**Persisted by `wyscout_id`:** the held-out split, all outer folds, all inner splits (CV and final).

**Traceability:** every fitted model and every result row carries `(dataset, algorithm, fold_or_FINAL, config_id, feature_set_checksum, seed)`. Nothing in the result package is unattributable.

**Stage 17 emits** `ARTEFACT_MANIFEST.csv` — every file with its size, SHA-256 and producing stage — plus `FROZEN.txt`. This manifest is the alignment key for stage 18: the second researcher's package is matched against it file for file.

**Amendments.** Any post-freeze change is recorded in `AMENDMENTS.md` with the date, the section affected, the change and the reason. The config hash is regenerated and both the old and new hashes are recorded.

---

# 21. Stage-04 stop conditions

Stage 04 is a **technical** gate. It does not exist to re-open the methodology.

**Does NOT stop the study.** `F > 0.4` proving permissive or near-non-selective. Low selectivity is **not a failure**: the result is recorded and the primary study continues with the published threshold, as specified in §6.1.

**Does stop the study:**

- a dataset retains **zero** features after ANOVA, or zero after correlation pruning;
- `f_classif` raises, or returns non-finite values for a feature that is not constant;
- a POOL checksum mismatch, a schema change, or a missing or extra column;
- any test identifier reachable from a stage-04 computation;
- an audit-block column or the target appearing among the candidates;
- the median imputer producing non-finite output.

Any stricter ANOVA criterion remains a **separately labelled sensitivity analysis**, designed only after the primary study is complete, never substituted into the primary results, and never selected on held-out test performance.

---

# 22. Excluded from the primary experiment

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

Any of these, if wanted later, is a clearly labelled **extension**, executed and reported **after** this NBA-parallel study is frozen, and never folded into the primary results.

---

# 23. Provenance master table

## A — directly specified by the published paper

ANOVA F-test as the screening method; the `F > 0.4` threshold; dimensionality reduction based exclusively on training data; the `|r| > 0.90` correlation criterion; the "prioritize the more interpretable or aggregate measure" preference; stratified 10-fold outer cross-validation; the inner-validation-split structure for hyperparameter tuning; the four model families; the LogReg `C` interval; the five RF hyperparameter axes and the exclusion of `max_features`; the four XGBoost axes; the six MLP architectures, both activations, the three batch sizes and the Adam optimizer; 100 epochs with no early stopping; SMOTE versus inverse class-frequency weighting as the two imbalance approaches; imbalance treatment as a tuned hyperparameter; Precision, Recall, F1, ROC AUC under One-vs-Rest, and PR AUC; **ROC AUC and PR AUC as the primary metrics for evaluating and comparing the algorithms** (operationalised here as ROC AUC and Average Precision, §13.1); the directional reading of H1, H2 and H3 from descriptive evidence rather than from significance thresholds; SHAP on RF, XGBoost and MLP but not the benchmark; Top-3 SHAP presentation and both rank-aggregation perspectives; extreme-misclassification analysis; the Friedman test on F1 and ROC AUC; the Nemenyi post-hoc at the 0.90 confidence level; no advanced-feature ablation.

## B — resolved from the public implementation where the paper is silent

`test_size=0.20`; `random_state=42`; stratified splitting; the discrete grid values that instantiate the paper's stated ranges; LogReg `penalty`, `solver` and `max_iter`; RF `criterion`, `bootstrap` and the `max_features` value; XGBoost `eval_metric` and the inferred `objective` and `num_class`; XGBoost's default/auto `tree_method` behaviour; the MLP's full construction — three-unit softmax output, sparse categorical cross-entropy, `'adam'` as a string with Keras defaults, no dropout, no regularization, Glorot-uniform initialization, 100 epochs, no callbacks; the absence of scaling for tree-based models; **SMOTE applied before scaling**; SMOTE's default `k_neighbors=5`; the model-agnostic SHAP explainer on `predict_proba`; training data as the SHAP background with SHAP's own 100-row auto-subsample; held-out test data as the explained observations; `mean(|SHAP|)` per class; the misclassification export shapes.

## C — necessary football or project adaptations

Four position-specific feature spaces; the RS1–2 horizon as a full and equal horizon; `f_classif` as the one named ANOVA implementation; median imputation before ANOVA; the unscoreable-feature exclusion rule; non-application of the source's percentage rescaling; the player-level split stratified on `RS1_POSITION_COHORT × final_class` and frozen across horizons and representations; train-only and per-horizon feature selection; K reduced where realized minority support requires it; outer folds and inner splits shared across all four algorithms and both representations and persisted by `wyscout_id`; the 80/20 inner-validation split; macro ROC AUC (OvR) as the single tuning criterion for all four algorithms; the deterministic tie-break orders; reduced SMOTE `k_neighbors` where required; imbalance as a grid axis inside the fold for all four algorithms; per-class metrics from the single multiclass model; the empty concept-preference table; explaining the final estimator in its final feature space; the SHAP cross-class sum as the global ranking rule; the omission of the removed `multi_class` and `use_label_encoder` arguments; TensorFlow determinism settings and the determinism measurement; the overall horizon-level results and the **two-route metric split** of §13.2 — pooled hard-label metrics with position-stratified ROC AUC and average precision, their pair-count and positives weightings, and the mandatory AP baseline; the deliberate **absence** of any calibration step; the separation of the single tuning objective from the co-primary evaluation pair; the frozen H1 contrasts and the §14.3 descriptive interpretation language; the §15.6 H2 and §18.4 H3 descriptive interpretation language, with no counting thresholds; the optional AP lift as a descriptive derived quantity only; the two-level SHAP additivity audit of §15.7 — hard at SHAP's own `atol=1e-2, rtol=1e-2` (B for the value) and diagnostic at `atol=1e-6, rtol=1e-5` — together with the per-model record of the resolved explainer class; the frozen `FEATURE_FAMILY_MAP.csv` and its six families (taxonomy version 2); the eligibility-aware rank-percentile aggregation and the revision of the two NBA rank perspectives for position-specific feature spaces; the per-member family statistics; the §15.5 H2 summaries and the §15.6 interpretation language; the directional restatement of H3 with its §18.4 descriptive summaries and interpretation language; the Friedman block construction; the Holm correction across the 16 omnibus tests per metric family; the coverage of all four algorithms in the misclassification analysis with `SHAP = N/A` recorded for Logistic Regression; the feature-selection stability diagnostic.

**The manuscript never describes a category-C choice as something the NBA authors performed.**

---

# 24. Expected compute burden

Grid sizes: LogReg **8**, RF **1,440**, XGBoost **480**, MLP **72** — **2,000 configurations per dataset per tuning event**. Fits per dataset per algorithm are `(K + 1) × (grid + 1)`: K outer tuning events plus the stage-09 final tuning event, each followed by one refit.

| Algorithm | Fits, 16 datasets | sec/fit | Core-hours | At 8-way parallel |
|---|---:|---|---|---|
| Logistic Regression | ~1.5k | 0.01–0.03 | <0.1 | <0.1 h |
| Random Forest | ~242k | 0.10–0.25 | 11–29 | 1.4–3.6 h |
| XGBoost | ~81k | 0.20–0.50 | 8–19 | 1.0–2.4 h |
| MLP (Keras) | ~12k | 6–20 | 35–116 | 4.3–14.5 h |
| **Total** | **~337k** | | **54–164** | **7–20 h** |

Includes a 1.7× allowance for the SMOTE arm's enlarged training sets. Stage 13 SHAP adds roughly 1–3 hours across the 48 model instances. Total roughly **one to two days of wall clock on eight cores**, resumable per `(dataset, algorithm)`.

Exact fit counts follow from the realized K values confirmed in stage 06. The MLP dominates because of 100 epochs with no early stopping at batch size 16 — both category-A/B choices.

**This is reported as a planning fact, not as an argument for trimming anything.** Nothing is removed, reduced or simplified for runtime.

---

# 25. REMAINING UNRESOLVED ITEMS

**None.**

Every methodological choice is fixed by the published paper, resolved from the public implementation, or frozen as a documented category-C adaptation.

Two items are frozen **with a measurement attached**, which is not the same as being undecided:

- **TensorFlow determinism** is configured as far as `enable_op_determinism()` permits on this CPU build. Whether bit-exact MLP reproducibility is achieved is a property of the installed library, not a design choice; stage 06 measures it once — the same configuration fitted twice on the same fold, delta recorded — and reports the result. The protocol does not change either way.
- **SHAP runtime** is estimated at 1–3 hours and the explainer is frozen. If the model-agnostic explainer proves computationally infeasible, stage 13 reports the evidence and stops; no substitution is made without a single replacement rule approved for both representations.

Both are technical feasibility observations that cannot be resolved before they are measured, not avoidable design decisions.

---

# 26. FINAL PRE-FREEZE AUDIT

Performed before freeze, against the published paper, the verified public implementation, the frozen football population/target design, and every decision approved during planning.

| Area | Checked against paper | Checked against code | Internally consistent | Remaining issue |
|---|---|---|---|---|
| **A** Research question, populations, hypotheses | yes — 3 horizons → 4; 3 classes; H1/H2/H3 restated directionally where the paper is directional | n/a — the paper is the authority here | yes — §1.1 now states the 8 competitions, 2015/16–2025/26, ≥450-minute qualifying RS, ≥6-RS eligibility, the RS1 clock, the RS6 target window, the frozen class counts, the four modeling spaces and the position-switching handling | **none** — §1.1 was added by this audit; it was previously absent |
| **B** NBA methodological correspondence | yes — every A item traced to a quoted sentence | yes — every B item traced to a file and cell | yes — §23 lists A, B and C separately and forbids attributing C to the authors | **none** |
| **C** Train/test split | holdout proportion not stated in the paper | yes — `test_size=0.2`, `random_state=42`, `stratify=y` in all 7 notebooks | yes — §4.1–4.3; player-level, created once, float 0.20, seed 42, joint stratum, same side across horizons and representations, realized counts derived, no hard-coded N, no silent re-split | **none** |
| **D** Outer CV and inner validation | yes — stratified 10-fold and the inner split are both explicit | discrepancy: the code runs one global `GridSearchCV`, no outer loop — documented, paper followed | yes — §5, §10.1, §12.1; stages 06/07/09 read the same persisted files; K from realized support; GK reduction confirmed at stage 06, not assumed | **none** |
| **E** Feature selection | yes — ANOVA F-test, `F > 0.4`, `\|r\| > 0.90`, training-only | discrepancy: the code uses `\|Pearson r\| > 0.4` and never calls `f_classif` — documented, paper followed | yes — one `AnovaCorrSelector` (§6.3); the 05/07/09 boundary with audits 07-A and 09-A; empty concept table; no football assumptions | **none** |
| **F** Preprocessing and imbalance | yes — the two arms and imbalance as a tuned hyperparameter | yes — SMOTE-before-scaling resolved from `logisticRegression.ipynb` cell 9 and `nnet.ipynb` cell 11; discrepancy that the code ran SMOTE outside CV is documented | yes — §7 lists all eight pipelines; §8.2 one weighting formula with four equivalent APIs; §15.1 SHAP path mirrors the fitted pipeline and skips the resampler | **none** |
| **G** Four model definitions | yes — all grid axes traced; `max_features` excluded because the paper does not list it | yes — discrete values, fixed defaults and the MLP construction all traced | yes — §9.1–9.4; grid counts 8 / 1,440 / 480 / 72 match §24's fit arithmetic exactly | **none** |
| **H** Hyperparameter tuning | the paper names no scoring metric | the code uses three different ones — cannot be lifted; single criterion pre-registered as **C** | yes — §11.1 separates the tuning objective from the co-primary evaluation pair; §12.1 mirrors §10.1 exactly; tie-breaks frozen in §11.2 | **none** |
| **I** Evaluation metrics | yes — Precision, Recall, F1, ROC AUC (OvR), PR AUC as the primary comparison metrics | yes — `roc_auc_score(multi_class='ovr', average='macro')` and `average_precision_score(average='macro')` | yes — §13.1; class order, macro definition, `zero_division=0`, undefined-value handling with effective n, accuracy descriptive only; PR operationalised as AP with no equivalence claim | **none** |
| **J** Overall cross-position metrics | the paper has no cross-model pooling problem (one feature space) | the code has none either | yes — §13.2 two routes; pair-count-weighted AUC, positives-weighted AP, mandatory baseline, optional lift; stages 10/11/12, H1, H3, Table D2 and all prose carry the route label | **none** — mechanical sweep finds no "pooled ROC AUC", "pooled PR AUC" or "pooled AP" except the prohibition sentence |
| **K** H1 | yes — directional, ROC AUC emphasised | n/a | yes — §14.1–14.3; both co-primary metrics; three deltas; direction per algorithm; metric disagreement reported; monotonicity descriptive; both caveats attached | **none** |
| **L** H2 | yes — advanced vs traditional, SHAP-based, no ablation | n/a — the code has no family analysis | yes — §15.4 map validated feature-by-feature against the 16 POOL headers: **65 candidates, 65 distinct entries, 0 unmapped, 0 spurious**; every family present in every position; ADV-vs-TRAD computable in all four; per-member statistics; eligibility rules; no cross-position raw ranks | **none** |
| **M** SHAP | yes — RF/XGB/MLP only, Top-3 presentation, both rank perspectives | yes — explainer, background, explained set, per-class `mean(\|SHAP\|)`, 100-row masker default, Exact-vs-Permutation dispatch and additivity guarantee all traced to the pinned source | yes — §15.1–15.7; final estimator in final feature space; audit 13-A hard; audit 13-B two-level with SHAP's own tolerance | **none** |
| **N** Misclassification analysis | yes — extreme errors, counts and rates | yes — the three export shapes traced to `export_model_classification_results` | yes — §16; all four algorithms; `SHAP = N/A` for LogReg; post-hoc only; small-count framing stated | **none** |
| **O** Friedman / Holm / Nemenyi | yes — Friedman on F1 and ROC AUC, Nemenyi at 0.90 | **absent from the repository** — blocks unresolvable from source, so the block construction is **C** | yes — §17; two metric families; shared persisted folds as blocks; raw and Holm-adjusted p both reported; Nemenyi only after a significant adjusted omnibus | **none** — Holm is labelled **C**, never attributed to the authors |
| **P** H3 | yes — directional in the paper; no inferential test in the paper | n/a | yes — §18.1 shared bundle includes the family map, the §13.1/§13.2 definitions and all three interpretation rules; §18.3 co-primary rows; §18.4 eight summaries on both metrics; no threshold, no post-hoc test | **none** |
| **Q** Tables and figures | yes — Tables A–I map onto the paper's own table set | yes | yes — §19; every one of the ten research questions below is answerable from a named CSV, table or figure; no primary result lives only in a log | **none** |
| **R** Reproducibility and traceability | n/a | n/a | yes — §20; POOL checksums, config hash, shared-artefact checksums, split/fold/inner-split manifests by `wyscout_id`, library versions, seeds, model defaults, environment, per-row provenance, `ARTEFACT_MANIFEST.csv`, `FROZEN.txt`, `AMENDMENTS.md` | **none** |
| **S** Stop conditions | n/a | n/a | yes — §4.3, §21, and the per-stage gates distinguish technical failure from statistical weakness. A permissive ANOVA, weak performance, an unsupported hypothesis, a poor algorithm or a worse adjusted representation are **findings**, not stops | **none** |
| **T** Exclusions | yes — the paper performs none of them either | yes | yes — §22; calibration, ablation, ordinal models, extra classifiers, alternative targets, post-hoc thresholds, post-hoc engineering, re-splitting, post-hoc metric choice and test-driven changes are all excluded by name | **none** |
| **U** Leakage statement precision | n/a | n/a | yes — §1.1 states the precise claim: no RS6+ or future information in **X**; `final_class` used only as the supervised response `y` within the current fit scope. The three clarifications distinguish supervised selection/tuning from leakage, confirm SHAP does not consume the target, and define what leakage would be | **none** — added by the end-to-end review; the previous wording wrongly implied the target is not used in selection or tuning |
| **V** Weight fit-routing | n/a | yes — SciKeras `class_weight` is a constructor param removed from fit kwargs and re-processed internally; `step__param` routing confirmed on sklearn 1.8.0 and documented for `imblearn.pipeline.Pipeline.fit` | yes — §8.3 freezes one `fit_pipeline` helper; §10.1 and §12.1 both call it and no raw `pipe.fit` survives in either; Stage 06 gates on WR-1 … WR-6 | **none** — added by the end-to-end review; the pseudocode previously showed `pipe.fit(X, y)` with no path for the XGB sample weights |
| **W** Shared execution environment | n/a | n/a | yes — §18.1 adds `ENVIRONMENT_SPEC.json`, `requirements-experiment.txt` and `fit_helper.py` to the shared bundle; §20.1 defines the must-match list, the recorded-only list and the pre-Stage-07 audit; a version mismatch is a hard stop | **none** — added by the end-to-end review; the environment was previously outside the H3 contract |
| **X** H3 source ambiguity | yes — the paper's Friedman/Nemenyi tests algorithms, yet its conclusion cites significance while calling H3 partially supported | the repository contains no statistical-test code at all | yes — §18.5 records the ambiguity, states what we reproduce, and states that no inferential significance is attributed to RAW-vs-adjusted differences | **none** — documented as a source ambiguity, not silently corrected |

## 26.1 Mechanical consistency sweep

Executed over the complete document. Patterns required to be **absent**, and their result:

```
pooled ROC AUC / pooled Macro ROC                           0
pooled PR AUC / pooled AP                                   0 real  (1 prohibition sentence)
hard-coded held-out N                                       0
fixed K = 8 asserted                                        0
tree_method='hist'                                          0
full-pipeline SHAP (fitted_pipeline.predict_proba)          0
single "primary metric" wording                             0
old H1/H2/H3 counting thresholds                            0
non-directional H3 wording                                  0
SHAP for Logistic Regression in the primary set             0
feature ranks averaged across incompatible positions        0
calibration entering the pipeline                           0 real  (2 exclusion statements)
old Pearson selection rule adopted                          0
ANOVA alternatives in the primary experiment                0
AP-equals-trapezoidal-PR-AUC claim                          0 real  (2 disclaimer sentences)
RS1-2 missing or treated differently                        0
unshared split/fold generation between representations      0
test-set-dependent selection                                0
raw pipe.fit( at any call site in §10 or §12               0
   (the 5 occurrences of pipe.fit are all INSIDE the §8.3 helper
    definition and its routing table, which is where they belong)
wording that the target is unused in selection/tuning       0
```

Three patterns return non-zero in the body and were inspected individually; all three are the **rule stating the prohibition**, not a violation of it: the two sentences forbidding a "pooled AP / pooled PR AUC", the two sentences disclaiming that AP and a trapezoidal PR-curve integral are identical estimators, and the five `pipe.fit` occurrences inside the §8.3 helper. **Zero real failures.**

Patterns required to be **present** — all 42 confirmed, including the frozen upstream design, the co-primary scope restriction, the AP operational wording and its no-equivalence disclaimer, the H1 strata caveat, both stratified formulas with their weightings, the AP baseline and optional lift, `F > 0.4` strict, `f_classif`, `|r| > 0.90` strict, the empty concept table, audits 07-A / 09-A / 13-A / 13-B, both additivity tolerances, the explainer registry, SMOTE-before-scale, the weighting formula, the Holm correction, Nemenyi α = 0.10, `SHAP = N/A`, the 65-feature map, the eligibility rule, RS1–2 parity, `FROZEN.txt`, `AMENDMENTS.md` and `ARTEFACT_MANIFEST.csv`.

## 26.2 Manuscript claims the frozen experiment will support

Stated as **types of evidence**, with no prediction of direction.

**H1 — observation-window effect.** Overall held-out performance on both co-primary metrics at RS1, RS1–2, RS1–3 and RS1–5, for each of four algorithms, on the same held-out individuals; the three deltas from RS1; the direction of each per algorithm; whether ROC AUC and AP agree; whether the progression is monotonic; and the same progression within each position. Reportable as consistent / mixed / no evidence under §14.3, with every value published.

**H2 — predictor importance.** For 48 model instances, per-class and cross-class SHAP importance in the exact final feature space; Top-3 and Top-5 per cell; two eligibility-aware rank aggregations; and five family-level summaries including the `ADVANCED_PERFORMANCE` vs `TRADITIONAL_OUTPUT` rank-percentile contrast per position, per horizon and per algorithm, plus selection frequency by family. Reportable as consistent / mixed / no evidence under §15.6. **No ablation claim is available and none will be made.**

**H3 — representation effect.** Paired deltas on both co-primary metrics for 64 matched cells and 16 overall-horizon cells; mean, median and positive proportion for each set; the per-horizon trajectory; cross-algorithm direction consistency; metric disagreement; plus feature-set overlap, configuration agreement, SHAP rank correlation and divergent error cases. Reportable as consistent / mixed-partial / no evidence under §18.4. **No inferential H3 claim is available.**

**Algorithm comparison.** Per-cell and per-overall-horizon rankings on both co-primary metrics; CV mean ± SD per cell; a win grid by position and horizon; and Friedman with Holm-adjusted omnibus p-values plus Nemenyi pairwise results at 90% confidence where the adjusted omnibus is significant. Statistical support for algorithm differences is therefore available; for horizon and representation differences it is not, and will not be claimed.

**Position differences.** Complete per-position results at every horizon for every algorithm, with per-position feature sets, SHAP rankings and error patterns — and the standing caveat that position cohorts shift between horizons.

**Feature importance.** The 16 final feature sets with full provenance; fold-level selection stability; and the SHAP evidence above. Claims about which *concepts* matter across positions are available through the family map; claims about individual columns are available only within a position.

**Errors.** Every extreme misclassification for all four algorithms, with probabilities, final-feature values and SHAP drivers where applicable, plus counts and rates per algorithm and dataset — framed as a case study, not a statistical result.

## 26.3 Remaining unresolved items

**None.** See §25 for the two items that are frozen with a measurement attached rather than left undecided.

## 26.4 Final execution confirmation

- **No experimental stage has run.** No ANOVA, no correlation pruning, no SMOTE, no grid search, no cross-validation, no model fit, no SHAP, no statistical test.
- **No test result has been viewed.** The held-out split does not yet exist.
- **The POOL files remain untouched** — read-only access only, unchanged since 2026-10-06.
- **No stage folder exists** under `academic_research/`.
- **All methodology is frozen** by this document.
- **This document is exactly what will be installed** as `academic_research/00_protocol_and_config/PROTOCOL.md`.
