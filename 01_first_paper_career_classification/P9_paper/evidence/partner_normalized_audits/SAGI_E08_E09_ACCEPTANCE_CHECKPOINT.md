# Partner NORMALIZED E08-E09 - acceptance checkpoint

```
audited_utc            2026-10-17T11:16:15Z
subject                sagi_pool/SAGI_NORMALIZED_E08_E09/
researcher             Sagi Horowitz · representation_id = NORMALIZED
his run window         2026-10-13T12:32:46Z .. 2026-10-17T09:35:44Z
files received          3389  (74,742,089 bytes)
subject directory       NOT MODIFIED by this audit

VERDICT                 PASS - AUTHORIZED TO PROCEED TO E10
```

---

## 1. What was received

```
SAGI_E08_E09_RESULT_SUMMARY.md     his stage summary
VALIDATION_E08_E09.csv / .json     his run of the supplied validator
CHECKPOINT_MANIFEST.csv            3388 entries
EXECUTION_STATE.json · RUN_IDENTITY.json · environment_lock.json · RUN_LOG.csv

e08_outer_cv/   fold_winners.csv (608) · cell_provenance.csv (608)
                outer_fold_metrics.csv (12,768) · fold_feature_sets.csv
                probability_integrity.csv (608) · undefined_metric_folds_e08.csv
                fold_selector_diagnostics.csv            [beyond contract]
                fold_predictions/ (608) · fold_confusion_matrices/ (608)
                checkpoints/ (608 bundles + 608 markers)
                tuning/ (608 per-cell grid files, 50 MB)  [OPTIONAL, delivered]

e09_cv_results/ cv_summary.csv (1,344) · cv_by_class.csv (960)
                macro_crosscheck.csv (320) · undefined_metric_folds.csv
                feature_selection_stability.csv (559)
                feature_selection_stability_by_algorithm.csv
                TABLE_C_cv_performance.csv (64) · TABLE_B2_selection_stability.csv
                TABLE_C_FOOTNOTES.txt                    [beyond contract]
                figures/ (7)

audit/          PREFLIGHT · AUDIT_07A · AUDIT_07A_static · E08_AUDIT · E09_AUDIT
                E09_RECONCILIATION · REEXECUTION · SMOKE_TEST · INCIDENTS
                XGB_BOOSTER_CONFIG
code/           his own implementation + HOW_TO_RUN_E08.md   [beyond contract]
logs/           all_gates.csv (197) · per-stage gate logs · console · failures/
                heartbeat/ · opened_files/ · worker_env/ · workers/
```

Every contract artefact of handoff §4.8 / §5.4 is present. He additionally delivered
the **optional per-configuration tuning grids**, his own source, a selector-diagnostics
file and Table C footnotes. The tuning grids are what made the strongest check below
possible.

## 2. Supplied validator, re-run by us

```
spec sha256 20e051fbdee4502bca42c869bd2c82a9da0ed741a84a86fcccafd02035c2531c

   INPUT (his E00-E07 artefacts) : PASS
   E08                           : PASS
   E09                           : PASS
   STOP boundary (no E10+)       : PASS
   gates                         : 102 PASS · 0 FAIL · 7 RECORDED
   OVERALL                       : PASS

his own run of the same validator reported the same verdict (his
VALIDATION_E08_E09.csv), and his own gate ledger reports 190 PASS / 7 RECORDED / 0 STOP
across 197 gates.
```

## 3. Independent deep audit - beyond the validator

The validator checks structure. This audit additionally **re-derived the research**
from his underlying artefacts with independent code.

```
gates: 48 PASS · 0 FAIL · 6 RECORDED
   PKG  package integrity and provenance      PASS
   E08  grid, coverage, leakage, selection    PASS
   E09  independent recomputation             PASS
   STOP boundary                              PASS
```

### 3.1 The decisive check - all 608 winners re-derived

Because he persisted the full per-configuration grids, the winner rule could be
re-applied from the raw inner scores rather than trusted:

```
persisted inner evaluations          304,000 / 304,000   (608 files x grid_size)
every row decodes to the frozen grid  608 / 608 files, 0 violations
grid_position contiguous 0..n-1       608 / 608 files
no duplicate config_id in a file      608 / 608 files
every inner score finite and in [0,1] 608 / 608 files

WINNERS RE-DERIVED by min(-score, tie_break_key, grid_position)
                                      608 / 608 reproduced exactly
winner score matches its grid row     608 / 608 to 1e-12
tie-break accounting agrees           128 cells tied at the top, matching his
                                      n_tied_at_top / tie_break_needed columns
```

**128 of 608 cells had an exact tie at the top**, so the frozen tie-break genuinely
decided 21 % of the winners. `COMPLETE_RESEARCH_PLAN.md` §8.5 anticipates exactly this
("exact or near ties will be common") and makes it *reproducible rather than resolved*.
All 128 resolved to his stored winner under the frozen key.

### 3.2 Coverage, leakage and selection

```()
cell universe                         608 = 4 datasets x 8 folds x 4 algos (GK)
                                          + 12 datasets x 10 folds x 4 algos
fold_winners covers it exactly once   608 / 608
grid files cover the same cell set    608 / 608
TEST ids in ANY e08/e09 csv with a
  wyscout_id column                   0
prediction files == fold OUTER_VAL    608 / 608 exact id-set equality
y_true matches his E02 y              608 / 608 files
total predicted rows                  26,880
per-class n_support sums to |OUTER_VAL| 608 / 608
selected features subset of candidates 608 / 608
audit column or target in a set        0
empty selected set                     0
outer_selected_checksum == sha256 of
  the sorted set                       608 / 608
n_outer_selected == stored set size    608 / 608
n_candidates == frozen per-dataset     608 / 608
```

### 3.3 Probability integrity

```
gate passed                            608 / 608
realized deviation <= recorded
  dtype-aware tolerance                608 / 608
dtypes                                 float64 304 · float32 304
max |row sum - 1| by algorithm
    LOGREG   3.331e-16     float64
    RF       1.554e-15     float64
    XGB      1.192e-07     float32
    MLP      1.192e-07     float32
```

`1.192e-07` is exactly `2**-23`, the float32 floor. The amended dtype-aware rule
`tol = max(1e-9, 10 * eps)` admits it correctly; the superseded absolute `1e-9` would
have stopped his run for a pure dtype reason. **Independent third confirmation** of
that correction, after RAW and his own E06.

### 3.4 E09 recomputed from E08

```
outer_fold_metrics rows                12,768
cv_summary rows                         1,344
every cv_summary row maps to E08 data   1,344 / 1,344
n_defined recomputed                    1,344 / 1,344 agree
mean recomputed                         1,344 / 1,344 agree to 1e-9
sd (ddof=1) recomputed                  1,344 / 1,344 agree to 1e-9
n_folds == K, effective_n == n_defined,
  n_undefined == n_folds - n_defined    1,344 / 1,344
macro == unweighted mean of the 3 per-class
  values of the SAME fold               all cells, to 1e-12
his macro_crosscheck                    320 / 320 agree at 1e-12
stability rows                          559, one per dataset candidate
n_retained recomputed from
  fold_feature_sets                     559 / 559 agree
monotonicity retained<=corr<=anova<=elig 559 / 559
frac_retained arithmetic                559 / 559
```

## 4. Provenance

```
his CHECKPOINT_MANIFEST.csv revalidates         every listed file, 0 failures
no file on disk missing from the manifest       confirmed
his accepted E00-E07 checkpoint byte-unchanged  162 / 162 entries

he executed against the exact copies we shipped:
   COMPLETE_RESEARCH_PLAN.md  baa20c8d29d72d04d495093ae05616b190d7fa8419b40f0af...
   EXECUTION_FROM_POOLS.md    112bc7b4b85576f34ff1727e24e3de220896d53d0bbf5cc25...
   e08_e09_frozen_spec.json   20e051fbdee4502bca42c869bd2c82a9da0ed741a84a86fcc...
   handoff                    7b7b663aa21e938dfde2eebcb6c5828c4136b3754e7a471ce...
all four digests match the delivered package exactly.

environment: Python 3.10.11
   numpy 2.2.6, pandas 2.3.3, scikit-learn 1.7.2, scipy 1.15.3, imbalanced-learn 0.14.2, xgboost 3.2.0
   PYTHONHASHSEED 42 · enable_op_determinism success
   recorded, not matched, per PLAN 21.2
```

## 5. Anomalies, incidents and deviations

```
incidents recorded by him: 1
   INC-01  [B]
      Worker crashed on heartbeat file rename (Windows file lock)
      research impact: none - the heartbeat is a liveness log only; no partial grid was accepted, no result was a

cells with a rerun attempt: 18   failed attempts rerun from scratch: 20
   -> handled by the frozen resume rule: a failed cell is deleted and rerun from
      the beginning, never accepted partially. Final state: 0 partial, 0 corrupt,
      0 failed, 608 bundles, 608 markers, 0 leftover tmp files, 0 leftover locks.

no unexplained anomaly was found.
```

### 5.1 One finding in OUR tooling, not in his execution

This audit initially reported 3 of 608 winners as non-reproducing (`GK_RS1_3 RF f02`,
`GK_RS1_5 RF f05`, `MID_RS1_3 RF f04`). **The defect was ours.** The shipped
`e08_e09_frozen_spec.json` stores each configuration's `tie_break_key` as an array of
**strings** for display. Comparing those strings sorts lexicographically, which inverts
the two negated RF components - `'-2' < '-5'` as text, but `-5 < -2` as a number. Our
first audit pass compared the string arrays.

```
with PROPERLY TYPED NUMERIC keys, as tie_break_definition.keys specifies:
    GK_RS1_3 RF f02  -> RF:01257   = his stored winner
    GK_RS1_5 RF f05  -> RF:00105   = his stored winner
    MID_RS1_3 RF f04 -> RF:00128   = his stored winner
    all 608          -> reproduced

He implemented the frozen rule correctly. No correction is required on his side,
and no artefact of his is affected.
```

**Carried forward:** any machine-readable spec we ship from now on must emit
tie-break components as typed numbers, not strings, or must omit the per-configuration
key and ship only the field list. This is recorded so the trap is not re-laid for
E10-E18.

## 6. What is NOT required to match RAW

```
his inner scores, fold winners, chosen hyperparameters, chosen imbalance arms,
per-fold feature sets and checksums, every CV mean and SD, every stability figure,
and every figure

These are RESULTS (PLAN 7.4). They were deliberately NOT compared with RAW, and no
gate in this audit tests them for agreement. E08/E09 carry no synchronization hash;
the paired comparison happens at E19 and does not require agreement.
```

## 7. Verdict

```
PACKAGE COMPLETENESS        PASS - every contract artefact present, plus optional extras
E08                         PASS - 608/608 cells, 304,000/304,000 inner fits,
                                   608/608 outer refits, all winners re-derived
E09                         PASS - fully recomputed from E08 by independent code
LEAKAGE / TEST ISOLATION    PASS - 0 TEST identifiers anywhere
STOP BOUNDARY              PASS - no E10+ artefact; e10_started = false
RESEARCH INTEGRITY          CONFIRMED

SAGI NORMALIZED E08-E09: ACCEPTED
AUTHORIZED TO PROCEED TO E10
```

No material issue remains unresolved. His returned directory was not modified, our
accepted RAW artefacts were not modified, and no methodology was changed.
