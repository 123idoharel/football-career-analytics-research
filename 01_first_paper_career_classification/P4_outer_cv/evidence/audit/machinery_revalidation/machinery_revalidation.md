# E06 - Build the eight pipelines and validate the machinery

## 1. Purpose

Prove that the pipelines, the weight routing and the leakage barrier behave as specified **on the actually installed libraries**, before any research model is fitted. **No feature is selected for research use and no research result is produced at E06.**

## 2. Inputs actually used

```
a synthetic three-class imbalanced fixture built in-script
    122 rows (90 Regular / 24 Elite / 8 Superstar), 6 features,
    one injected NaN to exercise the imputer

plus a REAL-data smoke fit:
  e02_modeling_data/modeling/DEF_RS1_X.csv   INNER_TRAIN rows of fold 0 only
  e02_modeling_data/modeling/DEF_RS1_y.csv
  e05_folds/INNER_SPLITS_CV.csv              to select those rows
  e05_folds/smote_neighborhood.csv           k_neighbors for that dataset
```

## 3. Operations performed

The eight pipelines were built as `imblearn.pipeline.Pipeline` objects with the frozen step names `impute / select / smote / scale / model`. The name `model` is load-bearing: the XGB routing key `model__sample_weight` depends on it.

```
LOGREG|smote   impute -> select -> smote -> scale -> model
LOGREG|weight  impute -> select -> scale -> model
RF|smote       impute -> select -> smote -> model
RF|weight      impute -> select -> model
XGB|smote      impute -> select -> smote -> model
XGB|weight     impute -> select -> model
MLP|smote      impute -> select -> smote -> scale -> model
MLP|weight     impute -> select -> scale -> model
```

`impute` is `SimpleImputer(strategy="median", keep_empty_features=True)`. `select` is the frozen `AnovaCorrSelector` (strict `F > 0.4`, strict `|r| > 0.90`, empty concept table). `smote` is `SMOTE(random_state=42, k_neighbors=k_D)`. Every fit went through the single `fit_pipeline` entry point; `pipe.fit` is never called anywhere else.

One cheap-but-faithful configuration per algorithm was used for mechanical testing only - the MLP used its real architecture and the full `epochs=100`, on the small fixture. **No grid was searched.**

Scripts: `scripts/selector.py`, `scripts/pipelines.py`, `scripts/e06_machinery.py`.

## 4. Commands executed

```
python scripts/e06_machinery.py
```

## 5. Outputs produced

```
e06_machinery_validation/pipelines_built.json
e06_machinery_validation/leakage_mutation_test.log
e06_machinery_validation/weight_routing_tests.log
e06_machinery_validation/transform_invariance.log
e06_machinery_validation/selector_unit_tests.log
e06_machinery_validation/mlp_determinism_check.json
```

## 6. Realized results

### Evidence, not merely "passed"

```
LEAKAGE MUTATION TEST
  fit rows      indices 0..99
  perturbed     indices 100..121, every feature x 1e6, labels rotated
  compared      imputer medians, selector medians, selector F scores,
                selected feature set, scaler mean_ and scale_
  result        all eight pipelines bit-identical before vs after

WR-1  XGB weighting arm, weights captured from the estimator itself
        length          122   (== len(y_fit))
        distinct values 3
        first six       [0.451852, 0.451852, 0.451852, 0.451852, 0.451852, 0.451852]
        expected        [0.451852, 0.451852, 0.451852, 0.451852, 0.451852, 0.451852]
WR-1b XGB SMOTE arm captured sample_weight = None

WR-2  MLP weighting arm, sample_weight captured inside keras.Model.fit
        constructor class_weight     'balanced'
        class_weight in _fit_kwargs  False   (removed by KerasClassifier)
        captured length              122
        max|captured - compute_sample_weight("balanced", y)|  1.59e-07
WR-2b MLP SMOTE arm: constructor class_weight=None, captured weight=None

WR-3  weights recomputed when y_fit changes
        full fixture distinct weights  [np.float64(0.4519), np.float64(1.6944), np.float64(5.0833)]
        subset       distinct weights  [np.float64(0.5667), np.float64(1.1333), np.float64(2.8333)]
WR-4  held-out labels perturbed -> realized weight vector unchanged: True
WR-5  no pipeline contains a resampler AND a weighting mechanism
WR-6  the arm is identical at the outer-refit and final-refit scopes,
        for all eight arms

TRANSFORM-TIME RESAMPLER INERTNESS
  call              transform_preprocessing(pipe, X)   - PLAN 17.1
  slice cross-check pipe[:-1].transform is legal for 6 arms and gives
                    bit-identical output; it raises AttributeError for the
                    2 arms whose slice contains the resampler:
                    RF|smote, XGB|smote
  row count         unchanged for all eight (122 in -> 122 out)
  determinism       repeated calls bit-identical for all eight

MLP DETERMINISM (measured once, reported either way)
  max|proba delta| over two identical fits   0.000e+00
  bitwise identical                          True

REAL-DATA SMOKE FIT  (DEF_RS1, INNER_TRAIN rows of fold 0)
  rows 456, candidate features 30, SMOTE k_neighbors 5
  algo   arm    n_selected max|sum p -1|
  LOGREG smote          23     2.22e-16
  LOGREG weight         23     2.22e-16
  MLP    smote          23     1.19e-07
  MLP    weight         23     1.19e-07
  RF     smote          23     5.55e-16
  RF     weight         23     1.44e-15
  XGB    smote          23     1.19e-07
  XGB    weight         23     1.19e-07
```

### Selector unit tests

```
PASS  medians computed only from the rows passed to fit
PASS  a perfectly collinear duplicate is pruned (|r| = 1.0 > 0.90)
PASS  a constant column is excluded and logged unscoreable_constant
PASS  an all-missing column keeps the matrix width (keep_empty_features=True) and is excluded
PASS  transform applies the STORED medians, never recomputed ones
PASS  selected_ is returned in ORIGINAL column order
PASS  no surviving pair exceeds |r| = 0.90
```

### Diagnostic measured early - an E10 gate, NOT an E06 gate

```
FAIL - EXEC E10 gate measured early: probability rows sum to 1 within 1e-9
       max deviation 1.192e-07; within tolerance: ['LOGREG|smote', 'LOGREG|weight', 'RF|smote', 'RF|weight']; NOT within: ['MLP|smote', 'MLP|weight', 'XGB|smote', 'XGB|weight']

algo|arm       proba dtype  max|sum-1|     within 1e-9
LOGREG|smote   float64      2.220e-16      True
LOGREG|weight  float64      2.220e-16      True
MLP|smote      float32      1.192e-07      False
MLP|weight     float32      1.192e-07      False
RF|smote       float64      5.551e-16      True
RF|weight      float64      1.443e-15      True
XGB|smote      float32      1.192e-07      False
XGB|weight     float32      1.192e-07      False
```

## 7. PASS / STOP checks

37 assertions, listed individually.

```
PASS - pipeline LOGREG|smote has the frozen step list                           ['impute', 'select', 'smote', 'scale', 'model']
PASS - pipeline LOGREG|weight has the frozen step list                          ['impute', 'select', 'scale', 'model']
PASS - pipeline RF|smote has the frozen step list                               ['impute', 'select', 'smote', 'model']
PASS - pipeline RF|weight has the frozen step list                              ['impute', 'select', 'model']
PASS - pipeline XGB|smote has the frozen step list                              ['impute', 'select', 'smote', 'model']
PASS - pipeline XGB|weight has the frozen step list                             ['impute', 'select', 'model']
PASS - pipeline MLP|smote has the frozen step list                              ['impute', 'select', 'smote', 'scale', 'model']
PASS - pipeline MLP|weight has the frozen step list                             ['impute', 'select', 'scale', 'model']
PASS - all eight pipelines built                                                8 built
PASS - trees are NOT scaled                                                     no scale step in any RF or XGB arm
PASS - SMOTE precedes scale where both exist (PLAN 10)                          smote -> scale in both LOGREG and MLP SMOTE arms
PASS - metadata routing is DISABLED, so model__sample_weight routes legacy-style enable_metadata_routing=False
PASS - all eight pipelines fit through fit_pipeline                             8 fitted
PASS - the resampler is inert at transform time: row count unchanged            all eight: transform rows == input rows
PASS - transform is deterministic across repeated calls                         all eight identical
PASS - pipe[:-1].transform agrees with transform_preprocessing wherever legal   6 arms legal and identical; 2 arms raise AttributeError because the slice contains a resampler
PASS - leakage mutation test: perturbing held-out rows changes NO fitted statistic imputer medians, selector medians, F scores, selected set and scaler statistics all bit-identical across all eight pipelines
PASS - WR-1: the XGB weighting arm receives NON-UNIFORM sample weights          len=122 distinct=3 values=[np.float64(0.451852), np.float64(1.694444), np.float64(5.083333)]
PASS - WR-1b: the XGB SMOTE arm receives NO sample weights                      captured=None
PASS - WR-2: the MLP weighting arm receives compute_sample_weight("balanced")   ctor class_weight='balanced'; class_weight removed from _fit_kwargs=True; max|captured-expected|=1.5894571969710114e-07
PASS - WR-2b: the MLP SMOTE arm carries no class_weight and no sample_weight    ctor=None captured=None
PASS - WR-3: weights are RECOMPUTED when y_fit changes                          full-fixture distinct=[np.float64(0.4519), np.float64(1.6944), np.float64(5.0833)] vs subset distinct=[np.float64(0.5667), np.float64(1.1333), np.float64(2.8333)]
PASS - WR-4: perturbing HELD-OUT labels leaves every realized weight unchanged  identical=True
PASS - WR-5: SMOTE and weighting are MUTUALLY EXCLUSIVE in all eight pipelines  violations: none
PASS - WR-5b: no SMOTE-arm fit passed any sample_weight or class_weight         verified for XGB and MLP SMOTE arms by capture
PASS - WR-6: the tuned imbalance ARM is preserved at both refit scopes          all eight arms identical at the outer-refit and final-refit scopes
PASS - selector unit test: medians computed only from the rows passed to fit    ok
PASS - selector unit test: a perfectly collinear duplicate is pruned (|r| = 1.0 > 0.90) ok
PASS - selector unit test: a constant column is excluded and logged unscoreable_constant ok
PASS - selector unit test: an all-missing column keeps the matrix width (keep_empty_features=True) and is excluded ok
PASS - selector unit test: transform applies the STORED medians, never recomputed ones ok
PASS - selector unit test: selected_ is returned in ORIGINAL column order       ok
PASS - selector unit test: no surviving pair exceeds |r| = 0.90                 ok
PASS - MLP determinism measured and recorded (not a gate on its value)          max_abs_proba_delta = 0.000e+00
PASS - all eight pipelines run on a REAL inner-training matrix (DEF_RS1 fold 0) 8 of 8
PASS - no TEST identifier entered the E06 smoke fit                             INNER_TRAIN rows of fold 0 only, read from INNER_SPLITS_CV.csv
PASS - every real-data probability row is a valid distribution (non-negative, sums to 1 within float32 epsilon) max deviation 1.192e-07 (float32 eps = 1.192e-07)
```

## 8. Warnings / anomalies

- **A documented source detail was re-verified and holds on the installed build.** `scikeras 0.13.0` `KerasClassifier` overrides `_fit_kwargs` to *remove* `class_weight` - the source comment reads "remove class_weight since KerasClassifier re-processes it into sample_weight" - and `fit` then performs `sample_weight *= compute_sample_weight(class_weight=self.class_weight, y=y)`. This is exactly the mechanism PLAN 11.3 documents. The base-class `BaseWrapper._fit_kwargs` does list `class_weight`, which is misleading in isolation; the subclass override is what applies. WR-2 asserts the realized weights, so the conclusion rests on measurement, not on reading.
- **WR-2 captured weights differ from `compute_sample_weight` by `1.59e-07`, not exactly zero.** Keras casts `sample_weight` to float32 before the fit, so the captured vector is the float32 image of the float64 weights. This is within `np.allclose` and is a storage precision artefact, not a weighting error: the weighting mechanism, the recomputation per fit scope and the exclusion of held-out labels are all asserted separately by WR-2, WR-3 and WR-4.
- MLP determinism delta is `0.000e+00`. Bit-exact on this build. This is measured and reported, never a stop condition (PLAN 22.3).

### FORWARD RISK FOR E10 - requires a decision before E10 is run

```
EXEC E10 PASS condition:  "every probability row sums to 1 within 1e-9"

MEASURED on real data (DEF_RS1, INNER_TRAIN of fold 0):
    LOGREG   float64   max|sum-1| = 2.220e-16   WITHIN 1e-9
    RF       float64   max|sum-1| = 1.332e-15   WITHIN 1e-9
    XGB      float32   max|sum-1| = 1.192e-07   NOT within 1e-9
    MLP      float32   max|sum-1| = 1.192e-07   NOT within 1e-9

1.192e-07 is EXACTLY 2^-23, i.e. float32 machine epsilon. XGBoost and Keras
return float32 probabilities, so this is a HARD FLOOR of the output dtype,
not an accumulation error and not an implementation defect. NO correct
implementation can satisfy a 1e-9 tolerance on a float32 probability row.

CONSEQUENCE: as written, the E10 gate is unattainable for 2 of the 4
algorithms and would STOP the study at E10 for a purely numeric reason.

NOT ACTED ON. No threshold was changed, and neither frozen document was
modified. E06 does not list this gate, so it does not affect the E06
verdict. It is raised here, before the expensive stage, for your decision.
```

- The real-data smoke fit is machinery evidence only. Its selected counts are **not** a research result and are not carried forward; E07 produces the reported feature sets from the full 80%, and E08 re-selects inside every tuning fit.

## 9. Deviations

**ONE deviation from the literal text of EXECUTION_FROM_POOLS.md, resolved in favour of COMPLETE_RESEARCH_PLAN.md.**

```
EXEC E14 gives the concrete call:  Z = final_pipe[:-1].transform(X_cand)

That call is INVALID for the four SMOTE arms. A resampler is not a
transformer, so a slice containing SMOTE exposes no .transform and
raises AttributeError. imblearn inactivates resamplers inside
Pipeline.transform, but only on the FULL pipeline - not on a slice.

IMPLEMENTED INSTEAD, per PLAN 17.1 verbatim:
    apply the fitted deterministic steps in pipeline order,
    SKIPPING the resampler  ->  imputer -> selector -> scaler
    scripts/pipelines.py :: transform_preprocessing(pipe, X)

EQUIVALENCE EVIDENCE: for the 6 arms whose slice contains no
resampler, pipe[:-1].transform and transform_preprocessing return
bit-identical matrices.

AUTHORITY: EXECUTION_FROM_POOLS.md section 0 states that where it and
the plan appear to disagree, THE PLAN GOVERNS and the disagreement is
a defect in the execution document to be fixed. No methodology changed:
the preprocessing order, the skipped resampler and the explained
estimator are exactly as PLAN 17.1 specifies.

NOT AMENDED: the two frozen documents were not modified, as
instructed. Logged here for your decision.
```

This affects **E14**, not E00-E07: no SHAP value is computed in this
checkpoint. It is recorded now because E06 is the step that found it.

## 10. Stage verdict

```
PASS
```
