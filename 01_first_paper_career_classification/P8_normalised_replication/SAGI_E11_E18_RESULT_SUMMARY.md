# SAGI E11-E18 RESULT SUMMARY - NORMALIZED (Phase 2)

```
Representation: NORMALIZED          Researcher: Sagi Horowitz
Run started / completed (UTC): 2026-10-17T17:46:35Z / 2026-10-20T08:51:14Z
COMPLETE_RESEARCH_PLAN.md sha256: 32b20e5ee506e4b365779704f12fec68fe651ba707bafc585a78ba595a4732b5
EXECUTION_FROM_POOLS.md sha256:   41eaacdd1418799398156690b484fc28e588d61c864741be7c6293629eab25d3
frozen spec sha256: 0b99a8d73e6df6a9f204bd659c538bc3f6b60139e3cfbbc218ae1e05b117e610

E11: PASS        E12: PASS        E13: PASS
E14: PASS        E15: PASS        E16: PASS
E17: PASS        E18: PASS

--- E11
ASSERT 10-A..10-D:        64 / 64 assertion-combinations passed
cross-position guard test refused a mixed vector: YES
pooled files: 16 / 16    AP rows carrying their baseline: 192 / 192

--- E12
rankings reproducing Tables D and D2 exactly: YES
routes mixed anywhere: NO

--- E13
both co-primary metrics present for every contrast: YES
caveats attached to every panel / table / figure: YES
H1 integrated label: consistent evidence supporting H1

--- E14
models explained: 48 / 48
AUDIT 13-A: 48 / 48      AUDIT 13-B hard gate: 48 / 48
diagnostic-band breaches: 0   (recorded, not a stop)
resolved explainer classes: Exact 0 , Permutation 48
helper validated against the literal slice on every legal arm: 53 / 53  (illegal arms, helper only: 11)

--- E15
family map: 65 / 65 mapped, each to exactly one family
Component D membership exactly the 16 frozen features: YES
all four sub-domains reported separately: YES
no raw rank averaged across positions: confirmed
no feature ranked where ineligible: confirmed
Component A label:  mixed evidence        Component D label:  mixed evidence
INTEGRATED H2 label: mixed evidence       (the stated conjunction)

--- E16
cases exported: 401      every case traces to an E10 prediction row: YES
LOGREG rows carrying exactly "SHAP = N/A": 141 / 141

--- E17
computable datasets: Macro F1 16 / 16, Macro ROC AUC 16 / 16
rows dropped for NaN: 0        significant after Holm at 0.05: 0
the two families corrected separately: YES

--- E18
n_artefacts: 168        results_long rows: 19612
root_sha256: 5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f        schema_version: 1.0     taxonomy_version: 2
E19 self-sufficiency assertion: PASS
FROZEN.txt written last: YES
spec/validate_e11_e18.py: PASS (109 PASS / 0 FAIL / 0 SKIPPED)

--- environment and reproducibility
python 3.10.11 · numpy 2.2.6 · pandas 2.3.3 · scikit-learn 1.7.2 · scipy 1.15.3 · imbalanced-learn 0.14.2 · xgboost 3.2.0 · tensorflow 2.21.0 · keras 3.12.4 · scikeras 0.13.0 · joblib 1.6.0 · shap 0.49.1 · scikit-posthocs 0.17.1 · matplotlib 3.10.9
OS Windows 10 10.0.26200 (Windows-10-10.0.26200-SP0) · CPU 11th Gen Intel(R) Core(TM) i7-1165G7 @ 2.80GHz · 4 physical / 8 logical cores
n_jobs 1 per worker process (E10 Phase A: 3 workers; E14: 4 workers) · TF threads: TensorFlow default · seeds 42 (global, PYTHONHASHSEED, estimators, SMOTE, MLP re-seed, SHAP) · TF op determinism: success

DEVIATIONS FROM THE FROZEN DOCUMENTS
    NONE in method. Implementation notes (no methodological effect): (1) E14 passes the masked rows to final_estimator.predict_proba as a plain float array (the estimators were fitted on arrays; values, order and function unchanged). (2) E13 adds a 'baseline' column to horizon_performance_by_position.csv and a 'caveat' column to both horizon tables, and writes undefined deltas to horizon_deltas_undefined.csv; horizon_deltas.csv carries position and route columns so each delta is recomputable. (3) E15 adds component_d_vs_traditional_contrast.csv, component_d_by_horizon.csv and component_d_by_scope.csv (the Component D comparison with TRADITIONAL_OUTPUT and its persistence/consistency). (4) E17 always writes figures/I_friedman_summary.png; critical-difference diagrams exist only for significant datasets. (5) Aggregated contrast levels (E15, H2B) use the mean and the median of the per-cell mean differences.
WARNINGS / ANOMALIES
    NONE
OPEN QUESTIONS FOR US
    NONE
```
