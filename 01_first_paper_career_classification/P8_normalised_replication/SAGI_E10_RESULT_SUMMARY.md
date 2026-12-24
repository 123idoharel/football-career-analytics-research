# SAGI E10 RESULT SUMMARY - NORMALIZED (Phase 1)

```
Representation: NORMALIZED          Researcher: Sagi Horowitz
Run started / completed (UTC): 2026-10-17T17:46:35Z / 2026-10-20T08:02:05Z
COMPLETE_RESEARCH_PLAN.md sha256: 32b20e5ee506e4b365779704f12fec68fe651ba707bafc585a78ba595a4732b5
EXECUTION_FROM_POOLS.md sha256:   41eaacdd1418799398156690b484fc28e588d61c864741be7c6293629eab25d3
frozen spec sha256: 0b99a8d73e6df6a9f204bd659c538bc3f6b60139e3cfbbc218ae1e05b117e610

E10: PASS

--- scale actually executed
cells:                  64 / 64
final tuning fits:      32,000 / 32,000
final refits:           64 / 64
TEST evaluations:       64 / 64      (each exactly once)
total fitted models:    32,064 / 32,064
pairs partial / corrupt / failed:  3 / 0 / 0   (the 3 partial pairs are the interrupted session's in-flight RF pairs, rerun from the beginning - see INCIDENTS)

--- PRE-TEST gate
assertions run: 32    failures: 0   (must be 0)
AUDIT 09-A:             64 / 64 members_match, 64 / 64 checksum_match
tuning-grid persistence: 64 / 64 complete
final inner split read from E05, not regenerated: YES
utc at which the pre-TEST gate passed: 2026-10-20T08:01:38Z
utc of the first TEST read: 2026-10-20T08:01:38Z

--- POST-TEST gate
evaluated id set == manifest TEST set:    64 / 64
every test row predicted exactly once:    64 / 64
test_evaluation_log rows:                 64 (must be 64)
probability integrity passed:             64 / 64
  per algorithm, dtype and max |row sum - 1|:
     LOGREG float64 2.220e-16  RF float64 1.110e-15  XGB float32 8.589e-08  MLP float32 1.300e-07
classes_ == [0,1,2] on every estimator:   64 / 64

--- validator
spec/validate_e10.py exit code: 0    gates PASS/FAIL: 56 / 0

--- environment and reproducibility
python 3.10.11 · numpy 2.2.6 · pandas 2.3.3 · scikit-learn 1.7.2 · scipy 1.15.3 · imbalanced-learn 0.14.2 · xgboost 3.2.0 · tensorflow 2.21.0 · keras 3.12.4 · scikeras 0.13.0 · joblib 1.6.0 · shap 0.49.1 · scikit-posthocs 0.17.1 · matplotlib 3.10.9
OS Windows 10 10.0.26200 (Windows-10-10.0.26200-SP0) · CPU 11th Gen Intel(R) Core(TM) i7-1165G7 @ 2.80GHz · 4 physical / 8 logical cores
n_jobs 1 per worker process (E10 Phase A: 3 workers; E14: 4 workers) · TF threads: TensorFlow default · seeds 42 (global, PYTHONHASHSEED, estimators, SMOTE, MLP re-seed, SHAP) · TF op determinism: success

--- descriptive, NOT compared with RAW
tie-breaks applied:  11 / 64      winners by arm: smote 23 weight 41
winners by algorithm (datasets where the algorithm's final inner score is the highest of the four): LOGREG 0 RF 5 XGB 6 MLP 5

DEVIATIONS FROM THE FROZEN DOCUMENTS
    NONE
WARNINGS / ANOMALIES
    E10-PHASE-A-INTERRUPTION: The first Phase A session (started 2026-10-17T17:47Z, 3 workers) stopped at about 2026-10-17T18:21Z with 4/64 pairs complete; the three RF pairs then running (DEF_RS1__RF, MID_RS1_2__RF, MID_RS1__RF) were ~85% through their grids. No worker was alive afterwards (most likely the machine slept or the session closed). Impact: None on results. Partial pairs have no bundle/marker and were rerun FROM THE BEGINNING (instructions 5.7). The 4 completed pairs re-validated from disk. The stale .lock files were removed by the resume scan after confirming their PIDs were not running. Not a stop.
    E10-PHASE-A-MEMORY-KILL: The second Phase A session (3 workers) was terminated at about 2026-10-18T17:20Z with 13/64 pairs complete: the host tool (Claude Code) reaped the background run under low system memory. The three pairs then running (GK_RS1__RF, GK_RS1_2__RF, GK_RS1_3__RF) were partial. Impact: None on results. Partial pairs have no bundle/marker and were rerun from the beginning (instructions 5.7); the 13 completed pairs re-validated from disk; stale .lock files removed by the resume scan. Not a stop.
OPEN QUESTIONS FOR US
    NONE
```
