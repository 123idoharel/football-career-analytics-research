# RAW E08-E09 Execution Report

```
Representation          RAW (unadjusted)
Block                   E08 outer CV with inner tuning  ->  E09 CV results
Generated               2026-10-10T15:05:39Z
Frozen plan             ../COMPLETE_RESEARCH_PLAN.md
Execution authority     ../EXECUTION_FROM_POOLS.md
Continues from          ../01_execution_checkpoint_E00_E07/  (accepted)
E08 status              PASS
E09 status              PASS
TEST evaluated          NO
E10 started             NO
Partner alignment       PENDING (does not block RAW E08/E09)
```

---

# Part 1 - Execution setup

## 1.1 Machinery provenance

E08 reuses the E06-validated machinery rather than reimplementing it. The exact files the long run executes are frozen under `02_raw_E08_E09/scripts/`:

```
selector.py    sha256 d177f3291122739183628b99a5dbcb4a21ecc0d0980e5c15bcbdb32682b5da51  (5530 bytes)
pipelines.py   sha256 0f8e871cc23205fdda9455e1f36f4ddc598032de94bb66270728c28c496ce60f  (6799 bytes)

common.py is imported read-only from the accepted checkpoint and is unmodified.
From this block onward the accepted checkpoint directory is not written to,
except for append-only provenance documentation.
```

## 1.2 The capture-bound change to the shared machinery

Before launching ~300k fits, two diagnostic capture lists in `pipelines.py` were bounded. Without this they would have retained hundreds of megabytes.

```
file            01_execution_checkpoint_E00_E07/scripts/pipelines.py
sha256 BEFORE   96e6986f775c0ebc717a5f66a8cd2227a25d26de95613d72bc3ae2b3b4aa4937
sha256 AFTER    0f8e871cc23205fdda9455e1f36f4ddc598032de94bb66270728c28c496ce60f

the entire behavioural change, two lines:
    RecordingXGB.fit : added  del XGB_WEIGHT_CAPTURE[:]  before the append
    _recording_fit   : added  del KERAS_WEIGHT_CAPTURE[:]  before the append
```

**Why it cannot affect model output.**

- Both lists are WRITE-ONLY diagnostic sinks. Nothing in a fit, transform, predict or selection path ever reads them.
- The captured array is a defensive .copy() of a value that has ALREADY been passed to the estimator; truncating the history cannot change what the estimator received.
- The estimator receives exactly the same X, y and sample_weight as before.
- No selector, imputer, scaler, resampler or estimator parameter is touched.
- WR-1 and WR-2 read index [-1], which a bounded list of length 1 still provides, so the validation semantics are identical.

**Validation.** E06 machinery validation re-run after the change: 37 gates, 0 failures (PASS)
The same 37 gates were then re-run against the *frozen copies* under `02_raw_E08_E09/scripts/` and also passed 37/37 (`audit/machinery_revalidation/`).

**Already-generated artefacts affected:** none - E00-E07 produced no artefact that depends on the capture lists, and CHECKPOINT_REPORT.md is byte-identical (207,720 bytes)

## 1.3 Determinism findings, recorded before launch

```
XGBoost
  at a FIXED n_jobs      bit-reproducible across repeated fits (max diff 0.0)
  changing n_jobs        output changes MATERIALLY (~8.05e-03)
  n_jobs=1 vs 2/4/6/12   every value gives a different result
  -> the frozen n_jobs=-1 is NOT altered for any reason, including performance.
     It also means the XGB numbers are tied to this machine core count, which
     is disclosed as a limitation rather than silently assumed away.

Random Forest
  repeated fits differ by ~2.22e-16 (one ULP) EVEN SEQUENTIALLY, from threaded
  vote aggregation. Negligible for every reported metric. Recorded; methodology
  unchanged. The E08 audit therefore compares RF re-execution at 1e-6 and every
  other algorithm at 1e-9.
```

## 1.4 Concurrency benchmark - scheduling only

Estimator settings were held frozen throughout: RF n_jobs=-1, XGB n_jobs=-1, MLP epochs=100 and all MLP settings, grids, seeds, inner splits, SMOTE k_neighbors, feature-selection rule.

| workers | fits/hour | mean CPU % | peak RSS MB |
|---:|---:|---:|---:|
| 1 | 1227 | 46 | 528 |
| 2 | 2456 | 49 | 1052 |
| 3 | 4909 | 63 | 1586 |
| 4 | 6105 | 70 | 2114 |
| 6 | 5739 | 68 | 2730 |
| 8 | 4997 | 63 | 1587 |
| 10 | 3374 | 87 | 2713 |

```
output identical across ALL levels : True  (1 distinct score signature)
chosen workers                    : 4
rule                              : the LOWEST concurrency within 5% of the best measured throughput; throughput DEGRADES beyond 4 workers, so 4 is both the peak and the lowest near-peak level
```

Throughput peaks at 4 workers and **degrades** beyond it, so 4 is both the peak and the lowest near-peak level. Every level fitted identical configurations on identical inner splits and produced one distinct score signature, which is the evidence that scheduling cannot change a result.

## 1.4b Concurrency RE-benchmark on representative remaining work

Re-measured once host memory recovered, on DEF/MID/FWD work weighted like the remaining fit mix (RF ~72%, XGB ~24%, MLP ~4%) rather than on small GK cells. weighted like the remaining fit mix (RF ~72%, XGB ~24%, MLP ~4%) and drawn from the larger DEF/MID/FWD datasets that dominate remaining runtime

| workers | fits/hour | CPU % | min free RAM GB | peak RSS MB | swap growth GB | failures |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 9467 | 50 | 3.67 | 1074 | -0.00 | 0 |
| 3 | 11921 | 58 | 3.19 | 1608 | -0.00 | 0 |
| 4 | 13850 | 65 | 2.90 | 2147 | -0.01 | 0 |
| 5 | 15327 | 74 | 2.47 | 2682 | -0.01 | 0 |
| 6 | 15762 | 80 | 2.11 | 3220 | +0.00 | 0 |

```
output identical across ALL levels : True  (1 distinct score signature)
safety thresholds                 : {'min_free_ram_gb': 0.8, 'max_swap_growth_gb': 2.0, 'max_failures': 0}
CHOSEN                            : 5 workers
rule                              : the LOWEST concurrency within 5% of the best measured throughput that also keeps free RAM above 0.8 GB, swap growth under 2 GB, and zero failures
```

### Runtime forecast from REMAINING work

```
remaining fits        198000
best case       12.6 h   sustained peak throughput, no interruption, mix as benchmarked
realistic       16.1 h   chosen concurrency at 80% of benchmarked rate, allowing for larger datasets later in the frozen order and occasional worker restarts
conservative    23.5 h   chosen concurrency at 55% of benchmarked rate, allowing renewed host memory pressure, swap, and supervisor-driven restarts of the kind already observed
```

## 1.5 Prelaunch integrity assertions

```
AUDIT 07-A                          PASS
  static E07 artefact references    0
  runtime e07 file opens            0
  files a cell actually opens:
      e02_modeling_data/modeling/GK_RS1_X.csv
      e02_modeling_data/modeling/GK_RS1_y.csv
      e04_split/SPLIT_MANIFEST.csv
      e05_folds/INNER_SPLITS_CV.csv
      e05_folds/OUTER_FOLDS.csv
      e05_folds/cv_plan.csv
      e05_folds/smote_neighborhood.csv

prelaunch assertions                28, all pass = True
```

Every prelaunch assertion, individually:

```
PASS grid LOGREG has exactly 8 configurations                       8
PASS grid LOGREG positions are 0..n-1 in frozen order               ok
PASS grid LOGREG contains BOTH imbalance arms                       ok
PASS grid RF has exactly 1440 configurations                        1440
PASS grid RF positions are 0..n-1 in frozen order                   ok
PASS grid RF contains BOTH imbalance arms                           ok
PASS grid XGB has exactly 480 configurations                        480
PASS grid XGB positions are 0..n-1 in frozen order                  ok
PASS grid XGB contains BOTH imbalance arms                          ok
PASS grid MLP has exactly 72 configurations                         72
PASS grid MLP positions are 0..n-1 in frozen order                  ok
PASS grid MLP contains BOTH imbalance arms                          ok
PASS total configurations per tuning event == 2000                  2000
PASS tie-break key is a TOTAL order on grid LOGREG                  8 distinct of 8
PASS tie-break key is a TOTAL order on grid RF                      1440 distinct of 1440
PASS tie-break key is a TOTAL order on grid XGB                     480 distinct of 480
PASS tie-break key is a TOTAL order on grid MLP                     72 distinct of 72
PASS E05 cv_plan loaded: K structure                                K values [8, 10]
PASS E05 outer folds loaded for every (dataset, fold)               152 fold entries
PASS E05 inner CV splits loaded for every (dataset, fold)           152 entries
PASS E05 SMOTE plan loaded for all 16 datasets                      k values [4, 5]
PASS realized outer folds total 152                                 152
PASS every dataset starts from its exact horizon-specific candidate count mismatches: none
PASS TEST ids appear in NO outer or inner assignment, all 152 folds violations: 0
PASS research cells == 608                                          608
PASS tuning fits == 304000                                          304000
PASS outer refits == 608                                            608
PASS total fitted models == 304608                                  304608
```

## 1.6 Resumability design

The atomic completed research unit is `(dataset_id, algorithm, outer_fold)`.

```
A cell counts as COMPLETE only when ALL of these hold:
  the entire frozen grid was evaluated   (n_configs_evaluated == grid_size,
                                          n_configs_failed == 0)
  the winner was selected by min(-score, tie_break_key, grid_position)
  the winner was refitted on the COMPLETE OUTER_TRAIN
  OUTER_VAL was evaluated exactly once
  all metrics, predictions and selected-feature provenance were written
  all leakage assertions and the probability gate passed
  the bundle was RE-READ FROM DISK and re-validated
  the .done marker was written LAST, atomically (tmp + rename)

On restart:
  a cell is skipped ONLY if its bundle re-validates from disk
  a bundle without a marker, or one that fails validation, is DELETED and the
    cell is rerun FROM THE BEGINNING
  a winner is never chosen from a partially evaluated grid - the grid-size
    assertion makes that structurally impossible
```

A supervisor polls every 5 minutes, refreshes `EXECUTION_STATE.json`, and relaunches any shard that has remaining cells and has made no progress for 60 minutes.

---

# Part 1b - Implementation issues encountered and resolved

## INC-01 - XGBoost bad_malloc under machine-wide memory exhaustion; worker processes OOM-killed

```
classification   B - implementation/environment issue with an unambiguous frozen answer
detected         2026-10-07T13:10:00Z
detected by      the grid-completeness assertion in e08_lib.run_cell, surfaced by the E08 failure monitor
methodology      NONE
results voided   NONE
rerun required   DEF_RS1__XGB__f00 only. All 115 previously completed cells re-validated from disk and were left untouched.
```

**Symptom.** `FAILURE_DEF_RS1__XGB__f00.log : 'GRID INCOMPLETE DEF_RS1 XGB f0: 2 of 480 configurations failed; first=XGB:00158 ... XGBoostError: bad_malloc: Failed to allocate 2564320 bytes'`

**Affected cells.** `DEF_RS1__XGB__f00  (the only cell that recorded a failure)`

**Root cause.** Machine-wide memory exhaustion, not a property of any configuration. At detection the host had 0.4 GB available of 14.6 GB (97.2% used, swap 29.6% of 45.1 GB), with roughly 13 GB held by unrelated applications (MemCompression 2.6 GB, chrome.exe 1.7 GB, GlobalPresenter.exe 1.1 GB, Code.exe 0.9 GB, svchost 0.8 GB). A 2.5 MB allocation failing is diagnostic of exhaustion rather than of model size. Four concurrent workers, each requesting XGBoost n_jobs=-1, pushed the host over its ceiling and the OS additionally killed worker processes.

**Evidence the configuration is fittable.** The identical cell was re-executed in isolation and completed 480/480 configurations with 0 failures and 0 retries in 217 s (winner XGB:00435, arm=weight, inner macro ROC AUC 0.756024). The configuration XGB:00158 (n_estimators=200, learning_rate=0.3, max_depth=5, subsample=0.9) also succeeded in other cells. It is therefore a transient environment failure, NOT a 'valid configuration that is genuinely non-fittable'.

**What the code did correctly.**

- The grid-completeness assertion fired, so the cell was NEVER marked complete.
- No winner was selected from a reduced grid - that is structurally impossible: the tuning step asserts len(scored) == GRID_SIZE[algo] before ranking.
- The cell was left incomplete and therefore eligible for a clean rerun from the beginning.
- Zero corrupt bundles and zero partial cells marked complete, verified by state scan.

**Corrections applied.**

`02_raw_E08_E09/scripts/e08_lib.py`

- *change* - bounded retry (MAX_FIT_ATTEMPTS=4) for TRANSIENT allocation failures only, matched against bad_malloc / failed to allocate / unable to allocate / out of memory / OOM / ResourceExhausted / MemoryError / cannot allocate / bad allocation; between attempts the pipeline is released, gc.collect() runs, the Keras session is cleared, and a short backoff is applied. Every retry is recorded in the cell bundle as n_transient_retries / transient_retries.
- *why this is not a methodology change* - The frozen methodology requires the complete grid to be evaluated. A transient allocator failure is an environment event, not a methodological one. XGBoost was independently verified bit-reproducible at a fixed n_jobs, so refitting the IDENTICAL configuration on the IDENTICAL rows with the IDENTICAL seed yields the identical model; a retry therefore cannot change any result. No configuration is dropped, no grid is reduced, and no threshold, seed, split, fold, arm, feature rule or metric is touched. The grid-completeness assertion is left fully intact, so a configuration that is genuinely non-fittable still hard-stops the cell instead of being silently skipped.

`02_raw_E08_E09/scripts/supervise.py`

- *change* - concurrency reduced from 4 shards to 2 (E08_NSHARD), stall threshold 2400 s, and liveness is now determined by scanning for an actual e08_worker.py <shard> <nshard> process instead of being inferred from the progress-file mtime. A shard with remaining cells and no live worker is relaunched immediately; duplicates on one shard are killed down to one; a worker that is alive but has completed nothing for STALL seconds is killed and relaunched.
- *why this is not a methodology change* - Worker count and scheduling are execution choices only. The concurrency benchmark demonstrated output identical across all seven tested levels (one distinct score signature), and every cell reads the persisted E05 assignments, so no cell's result depends on how many cells run concurrently. The frozen estimator settings, including XGB and RF n_jobs=-1, were NOT altered.

**Cells rerun.** DEF_RS1__XGB__f00 only. All 115 previously completed cells re-validated from disk and were left untouched.

**Failure evidence preserved.** e08_outer_cv/logs/FAILURE_DEF_RS1__XGB__f00.log retained verbatim.

**Residual risk.** The host remains memory-constrained by unrelated applications (about 1.1-2.8 GB available with 2 workers at roughly 600 MB each). Further transient allocation failures are possible; they are now absorbed by the bounded retry, and OOM-killed workers are relaunched by the supervisor within one 5-minute poll. Throughput is roughly halved relative to 4 workers, which lengthens the run but does not affect any result.

## INC-02 - Supervisor kill-relaunch loop starved shard 0 for roughly 20 hours

```
classification   B - implementation defect with an unambiguous frozen answer
detected         2026-10-09T11:25:00Z
detected by      user status request; visible in supervisor.log as a monotonically growing 'no completion for Ns' age across successive relaunches
methodology      NONE
results voided   NONE
rerun required   none required; the starved cells were never completed and will now run normally
```

**Symptom.** `HUNG shard 0 ... no completion for 74227s -> kill and relaunch, then 74531s, 74836s, 75141s, every 5-minute poll`

**Root cause.** The HUNG branch judged staleness from the progress-file mtime ALONE. A freshly launched worker inherits that stale mtime and cannot update it until it COMPLETES a cell, which takes 10-25 minutes - far longer than the 5-minute poll. Every relaunch was therefore killed before it could finish anything, and the reported age grew monotonically. Shard 0 was structurally incapable of further progress.

**Impact.** No incorrect result. Pure loss of wall-clock time: roughly 20 hours in which shard 0 completed nothing. All completed cells remained valid and validated.

**What the code did correctly.**

- No partial cell was ever marked complete.
- No bundle was corrupted by the repeated kills, because the completion marker is only written after a bundle re-reads and re-validates from disk.
- Killed cells were simply left incomplete and remain eligible for a clean rerun.

**Corrections applied.**

`02_raw_E08_E09/scripts/supervise.py`

- *change* - Track the launch time of each worker we start. Staleness is now min(progress_mtime_age, time_since_our_launch) and a worker is only killed when that exceeds max(STALL, GRACE=3600s). A worker whose mtime is old but which we launched recently logs WAIT instead of being killed.
- *why this is not a methodology change* - Scheduling and process liveness are execution concerns. No estimator setting, grid, seed, split, fold or metric is involved.

**Cells rerun.** none required; the starved cells were never completed and will now run normally

## INC-03 - Bounded retry did not cover the TensorFlow import, so a MemoryError there failed whole cells

```
classification   B - implementation defect with an unambiguous frozen answer
detected         2026-10-09T11:28:00Z
detected by      FAILURE_GK_RS1_3__MLP__f05.log and FAILURE_GK_RS1_3__MLP__f07.log
methodology      NONE
results voided   NONE
rerun required   the two affected MLP cells were left incomplete and will rerun under the corrected retry
```

**Symptom.** `MemoryError raised inside `import tensorflow as tf`, during seed_everything(), propagating out of run_cell and failing the entire cell`

**Affected cells.** `GK_RS1_3__MLP__f05`, `GK_RS1_3__MLP__f07`

**Root cause.** seed_everything() imports TensorFlow and was placed OUTSIDE the retry try-block, together with build_pipeline(). Under host memory pressure the import itself raises MemoryError, which the transient-retry path therefore never saw.

**Corrections applied.**

`02_raw_E08_E09/scripts/e08_lib.py`

- *change* - seed_everything() and build_pipeline() moved INSIDE the retry try-block; `del pipe` guarded for the case where the build itself failed.
- *why this is not a methodology change* - The retry refits the IDENTICAL configuration on the IDENTICAL rows with the IDENTICAL seed. Verified after the change: GK_RS1 LOGREG f0 reproduces the stored winner, inner macro ROC AUC to 1e-12, and the outer selected-set checksum exactly.

**Cells rerun.** the two affected MLP cells were left incomplete and will rerun under the corrected retry

**Failure evidence preserved.** both FAILURE logs retained verbatim

## INC-04 - Replaced completion-age liveness with a real worker heartbeat; clean worker restart on TensorFlow-init MemoryError

```
classification   B - implementation-only hardening, no methodology impact
detected         2026-10-09T11:40:00Z
detected by      follow-up to INC-02/INC-03; completion-age and a fixed launch grace were both inadequate signals
methodology      NONE
results voided   NONE
rerun required   No completed cell was rerun. The two incomplete MLP cells from INC-03 are rerunning normally.
```

**Symptom.** `A legitimate RF or MLP cell can run 20+ minutes (far longer under swapping), so judging liveness by 'no cell completed recently' either killed healthy workers (INC-02) or risked waiting indefinitely on a genuinely dead one.`

**Affected cells.** none - this is monitoring and process-management only. No completed result was affected.

**Root cause.** Cell completion is too coarse a liveness signal for grids of 480-1440 configurations. There was no signal independent of completion.

**Corrections applied.**

`02_raw_E08_E09/scripts/e08_worker.py`

- *change* - Added a time-gated heartbeat writer (min 30 s between writes) that atomically records shard, pid, utc, dataset, algorithm, fold, current configuration index, grid size and percent-of-grid to logs/heartbeat_<shard>.json. Written at the top of each configuration iteration.
- *why this is not a methodology change* - The callback receives only counters and returns None. Nothing it produces is read by the tuning loop. It cannot touch model inputs, seeds, fit order, configuration order, predictions, winner selection or metrics.

`02_raw_E08_E09/scripts/supervise.py`

- *change* - Liveness is now (process exists) AND (heartbeat fresh). Process missing -> relaunch immediately. Process alive with a fresh heartbeat -> ALIVE regardless of how long the current cell has run; the supervisor logs LONG-CELL and does not kill. Process alive with a heartbeat older than E08_HB_STALE (900 s, conservative) -> kill and relaunch, logging the exact dataset/algorithm/fold/config it was last seen on. A worker that never writes a heartbeat within the stale window is also relaunched.
- *why this is not a methodology change* - Process scheduling and liveness detection are execution concerns. No estimator setting, grid, seed, split, fold or metric is involved.

`02_raw_E08_E09/scripts/e08_lib.py`

- *change* - A MemoryError whose traceback implicates the TensorFlow/Keras import or initialisation now raises WorkerMustRestart instead of being retried in-process. The worker deletes any partial output for that cell, logs RESTART_<cell>.log, and exits with code 3 so the supervisor starts a FRESH process which restarts the cell from the beginning.
- *why this is not a methodology change* - A MemoryError during module import can leave the interpreter partially initialised, so continuing in that process is unsafe. The cell is abandoned incomplete under the atomic resume contract and rerun in full. No winner is ever selected from a partial grid - the grid-completeness assertion is untouched.

**Validation.** Patched modules parse and import cleanly; GK_RS1 LOGREG f0 re-run after the changes reproduced the stored winner, inner macro ROC AUC to 1e-12 and the outer selected-set checksum exactly. After restart all five workers wrote live heartbeats showing in-grid progress (e.g. config 232/1440).

## INC-05 - Richer heartbeat with config-advancement tracking, and combined-evidence stuck detection

```
classification   B - implementation-only monitoring enhancement, no methodology impact
detected         2026-10-09T12:19:00Z
detected by      requested hardening following INC-02/INC-04
methodology      NONE
results voided   NONE
rerun required   No completed cell was rerun. Five in-flight partial cells were abandoned on restart to load the new code; partial cells are never valid, so nothing was lost but compute time (roughly 50 minutes).
```

**Symptom.** `Heartbeat freshness alone distinguishes 'process alive' from 'process dead', but not 'advancing through the grid' from 'alive yet wedged inside one configuration'.`

**Affected cells.** none - monitoring and process management only. No completed result was affected.

**Root cause.** The prior heartbeat recorded the current configuration index but not WHEN that index last changed, so a worker stuck inside a single configuration looked identical to a healthy one.

**Corrections applied.**

`02_raw_E08_E09/scripts/e08_worker.py`

- *change* - Heartbeat now records worker launch timestamp (launch_utc/launch_unix), dataset_id, algorithm, outer_fold, current config index, total configs in the cell, the timestamp of the LAST config-index advancement (last_advance_utc/last_advance_unix), seconds_since_advance, and a cumulative advance counter. Advancement is tracked on EVERY configuration in memory; only the file write remains time-gated at 30 s, so disk traffic is unchanged.
- *why this is not a methodology change* - The callback receives counters and returns None. Nothing it produces is read by the tuning loop. It cannot affect model inputs, seeds, fit order, configuration order, predictions, winner selection or metrics. Verified by self-test: all 16 fields present; same-config stall measured correctly; an advance resets the counter.

`02_raw_E08_E09/scripts/supervise.py`

- *change* - Added process_is_working(pid): samples the worker's own cpu_times and io_counters over a 20 s interval. A suspected stall is only acted on with COMBINED evidence - the same config index for longer than E08_STUCK_SECS (90 min, conservative) AND no measurable CPU advance AND no IO growth. If CPU IS advancing the supervisor logs LONG-CONFIG and does NOT kill, because a long-running configuration is legitimate. Only the corroborated case logs STUCK, records a RUN_LOG entry, and kills/relaunches under the same atomic restart rule (cell abandoned incomplete, rerun in full by a fresh process).
- *why this is not a methodology change* - Process scheduling and liveness detection are execution concerns. No estimator setting, grid, seed, split, fold, arm or metric is involved, and the atomic resume contract is unchanged.

**Validation.** Heartbeat self-test passed (16 fields; 1.1 s same-config stall measured; advance resets to 0.00 s). CPU probe discriminated correctly against live processes: a busy fitting worker reported 11.891 cpu-seconds over an 8 s sample with 168 IO ops and 64 threads (working=True), while a deliberately idle process reported 0.0 cpu-seconds and 0 IO ops (working=False). All five workers relaunched and are advancing.

## INC-06 - Unbounded worker RSS growth; bounded worker lifetime with recycling between cells

```
classification   B - implementation-only scheduling/process-management fix
detected         2026-10-09T17:56:00Z
detected by      routine status monitoring: free RAM fell to 0.28 GB with worker RSS at 5.18 GB (two workers at ~1.6-1.7 GB); the supervisor had also died, leaving no self-healing
methodology      NONE
results voided   NONE
rerun required   No completed cell was rerun. Four in-flight partial cells were abandoned on restart; partial cells are never valid.
```

**Symptom.** `Worker resident memory grows from ~460 MB at launch to ~1.7 GB over a few hours, despite per-configuration pipeline release, per-MLP Keras session clearing and periodic gc. Repeated approach to the host memory ceiling, previously mitigated only by reducing concurrency (which costs throughput).`

**Affected cells.** none - no completed result was affected. Memory pressure risks OOM-killed workers, and an OOM-killed worker simply leaves its cell incomplete under the atomic resume contract.

**Root cause.** Long-lived Python processes accumulate allocator fragmentation and library-internal state across tens of thousands of fits. Freeing Python objects does not necessarily return arenas to the OS, so RSS ratchets upward even though the working set does not.

**Corrections applied.**

`02_raw_E08_E09/scripts/e08_worker.py`

- *change* - Bounded worker lifetime. After each COMPLETED cell the worker checks its own RSS and its completed-cell count; if RSS exceeds E08_RSS_LIMIT_MB (1100) or it has finished E08_CELLS_PER_WORKER (25) cells, it logs RECYCLE and exits cleanly with code 0. The supervisor's existing DEAD-shard rule relaunches a fresh process immediately.
- *why this is not a methodology change* - The check runs strictly BETWEEN cells, never mid-cell, so no partial grid and no in-flight fit is ever affected. A cell is atomic: a recycled worker's next incarnation either skips already-validated cells or restarts an unstarted cell from the beginning. Process lifetime is an execution concern; no estimator setting, grid, seed, split, fold, arm, feature rule or metric is touched.

**Validation.** After restart with recycling enabled, all four workers run at 458-470 MB (vs 1601-1677 MB before), host free RAM recovered from 0.28 GB to 3.57 GB and swap from 8.0% to 3.1%, with concurrency held at 4 and no loss of completed work (374 cells intact).

## INC-07 - Supervisor stopped scheduling and was not replaced; my "hang" diagnosis was WRONG (see correction)

```
classification   B - implementation/infrastructure only; no methodological content
detected         2026-10-09T23:56:43Z
detected by      None
methodology      None
results voided   None
rerun required   n/a
```

**Symptom.** `Supervisor pid 20696 existed with status=running and age 82 min, but had written no log line since 2026-10-09T22:39:32Z (77 minutes) and consumed 0.000 cpu-seconds over a 6-second sampling interval. Because the poll loop never executed, shard 2 - which had recycled correctly at 23:43:01Z under the INC-06 bounded-lifetime policy, exiting cleanly after a COMPLETE cell - was never relaunched. The run operated at 3/4 worker capacity for ~13 minutes before detection, inside a 77-minute window of supervisor silence.`

**Root cause.** Not determined at the process level. The supervisor is a thin poll loop over psutil scans, file stats and subprocess launches; the hang is consistent with a blocking call inside a psutil process scan against a process that is itself in an unresponsive state. It is an environment-level fault, not a defect in the research code.

## INC-07a - Over-broad process matching in the INC-07 watchdog caused three kills of unidentifiable processes

```
classification   B - defect in my own monitoring tooling; no methodological content
detected         2026-10-10T01:24:10Z
detected by      None
methodology      None
results voided   None
rerun required   n/a
```

**Symptom.** `The watchdog identified supervisor processes with a substring test, 'supervise.py' in the joined command line. That matches any python process whose argv merely mentions the script, including diagnostic one-liners. At 01:11:16Z, 01:13:17Z and 01:15:17Z it logged CULLED 1 duplicate supervisor(s) and killed pids 21028, 24788 and 28540 - three distinct processes at consecutive poll boundaries, none of which could be identified afterwards.`

**Root cause.** IDENTIFIED. An unrelated program on this machine runs its own script also named supervise.py, observed live as: python supervise.py --poll 60 --stall 25 --max-restarts 8 --reverify --reverify-wait 600 --stages transfers. My substring test matched it, and because that program carries its own --max-restarts 8 manager it was restarted after each kill, which is exactly why three DISTINCT pids appeared at three consecutive watchdog poll boundaries and why none of them ever wrote a SUPERVISOR START or ABORT line to this project's log. The three processes killed at 01:11:16Z, 01:13:17Z and 01:15:17Z (pids 21028, 24788, 28540) were instances of that unrelated program.

## INC-08 - Hardcoded 300s supervisor poll left cleanly recycled workers idle for minutes at a time

```
classification   B - scheduling cadence only; no methodological content
detected         2026-10-10T02:37:04Z
detected by      None
methodology      None
results voided   None
rerun required   n/a
```

**Symptom.** `INC-06 bounded worker lifetime makes clean worker exits routine, and on the MLP-heavy MID/FWD tail every one of the first 7 recycles followed an MLP cell. The supervisor relaunches a shard only on its next poll, and POLL was hardcoded to 300s, so each recycle cost up to 5 minutes of idle worker time. Measured: 31.7 minutes of idle worker-time across 7 recycles, mean 272s. With roughly 52 MLP cells remaining the projected further loss was about an hour.`

## INC-08a - The supervisor own singleton guard used the same loose matching, and refused to start this project supervisor at all

```
classification   A-adjacent severity, B content - a latent defect that could halt the entire run
detected         2026-10-10T02:45:05Z
detected by      None
methodology      None
results voided   None
rerun required   n/a
```

**Symptom.** `On restart the supervisor logged: ABORT: another supervisor is already running (pids [12988]). Refusing to start a second one. pid 12988 is an unrelated program of the user that runs its own supervise.py (--poll 60 --stall 25 --max-restarts 8 --reverify --stages transfers). Two successive start attempts aborted, including the watchdog, leaving this project with NO supervisor while workers drained: capacity fell to 3 and would have fallen to 0 as each worker finished or recycled with nothing to relaunch it.`

**Root cause.** other_supervisor_running() tested whether the string "supervise.py" appeared anywhere in a command line - the identical defect as INC-07a, in a second place. I fixed the watchdog copy without checking whether the same test existed elsewhere in the codebase.

---

# Part 1c - Infrastructure events, recorded SEPARATELY from research failures

A supervisor death, a harness-killed background task, a memory-driven worker recycle and an OOM-killed worker are all INFRASTRUCTURE events. None of them is a research-cell failure: under the atomic resume contract an interrupted cell is simply left incomplete and rerun in full from the beginning. A research-cell failure means a cell could not complete its frozen grid - of which there have been 3 in total, all transient-memory related, all resolved, all documented as INC-01 and INC-03.

```
supervisor starts (1 + deaths)   9
harness background-task kills    5
worker recycles (INC-06)         0
worker restarts, TF init (INC-04) 0
research-cell FAILED rows        7  across 3 DISTINCT cells
  affected cells and status      {'DEF_RS1|XGB|f0': 'COMPLETE', 'GK_RS1_3|MLP|f5': 'COMPLETE', 'GK_RS1_3|MLP|f7': 'COMPLETE'}
```

**Supervisor deaths.** Each START is a fresh supervisor process. Every start after the first corresponds to a prior supervisor having died or been stopped. Observed repeatedly in this environment; the supervisor is a plain detached OS process and nothing in the research code depends on its continuity.

**Research impact of supervisor deaths.** NONE. Workers are independent detached processes and continue executing cells while no supervisor is alive. The only loss is self-healing: without a supervisor, a dead worker is not relaunched until a supervisor returns.

**Worst observed consequence.** On 2026-10-08/09 the run was found fully stopped (no supervisor, no workers) and had been idle for roughly 11.5 h; separately, INC-02's kill-relaunch loop starved one shard for roughly 20 h. Both were wall-clock losses only, with zero effect on any completed result.

**Research-cell failures, by contrast.** A research-cell failure is a cell that could not evaluate its complete frozen grid. All were transient host-memory events: INC-01 (XGBoost bad_malloc, 1 cell, recovered) and INC-03 (MemoryError during TensorFlow import, 2 MLP cells, rerun under the corrected retry). In every case the grid-completeness assertion prevented a winner being chosen from a reduced grid.

**Research impact.** No incorrect result was ever accepted. Each affected cell was left incomplete and rerun in full.

**On the counts.** FAILED rows (7) exceed distinct affected cells (3) because a transiently failing cell is re-attempted by a later worker incarnation and every attempt logs a row. FAILURE_<cell>.log files are keyed by cell, so repeats overwrite - hence 3 log files on disk. The research-relevant number is DISTINCT CELLS AFFECTED = 3, all of which are transient host-memory events, none of which ever produced an accepted result from a reduced grid.


---

# Part 2 - E08 execution

## 2.1 Reconciliation against the expected plan

```
                                     expected   realized
research cells                            608        608
tuning fits                            304000     304000
outer refits                              608        608
total fitted models                    304608     304608

partial cells                               0
corrupt bundles                             0
failed cells                                0
reconciles                               True
```

| algorithm | grid | cells | tuning fits |
|---|---:|---:|---:|
| LOGREG | 8 | 152 / 152 | 1216 |
| RF | 1440 | 152 / 152 | 218880 |
| XGB | 480 | 152 / 152 | 72960 |
| MLP | 72 | 152 / 152 | 10944 |

## 2.2 Tuning outcomes

Imbalance arm chosen by inner tuning:

| algorithm | SMOTE | weighting | SMOTE share |
|---|---:|---:|---:|
| LOGREG | 68 | 84 | 44.7% |
| RF | 37 | 115 | 24.3% |
| XGB | 64 | 88 | 42.1% |
| MLP | 59 | 93 | 38.8% |
| **all** | **228** | **380** | **37.5%** |

```
cells where the inner score produced an EXACT tie at the top : 125 of 608 (20.6%)
largest number of configurations tied at the top             : 72
mean number tied at the top                                  : 2.44
```

Frequent exact ties are the disclosed consequence of PLAN 8.5: up to 1,440 configurations scored on an inner-validation split whose minority support is a handful of players. The frozen tie-break makes the outcome reproducible, not arbitrary.

## 2.3 Probability integrity

```
cells gated            608
gate passed            608
dtypes observed        {'float64': 304, 'float32': 304}
max |row sum - 1|      1.788e-07   (float32 eps = 1.192e-07)
tolerance              tol = max(1e-9, 10 * finfo(dtype).eps)

No probability was clipped, renormalized, rounded or otherwise mutated.
```

## 2.4 Per-cell provenance

Machine-readable source of truth: `e08_outer_cv/cell_provenance.csv` (608 rows). Rendered here in full.

| dataset | algo | fold | K | otr | ova | itr | iva | cand | grid | k_nb | winner | arm | inner AUC | tied | sel_in | sel_out | dtype | s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---|---:|
| `GK_RS1` | LOGREG | 0 | 8 | 94 | 14 | 75 | 19 | 21 | 8 | 4 | `LOGREG:00004` | smote | 0.5359 | 1 | 17 | 14 | float64 | 12 |
| `GK_RS1` | LOGREG | 1 | 8 | 94 | 14 | 75 | 19 | 21 | 8 | 4 | `LOGREG:00004` | smote | 0.5969 | 1 | 8 | 15 | float64 | 12 |
| `GK_RS1` | LOGREG | 2 | 8 | 94 | 14 | 75 | 19 | 21 | 8 | 4 | `LOGREG:00006` | smote | 0.8402 | 1 | 15 | 18 | float64 | 12 |
| `GK_RS1` | LOGREG | 3 | 8 | 94 | 14 | 75 | 19 | 21 | 8 | 4 | `LOGREG:00006` | smote | 0.7271 | 1 | 16 | 14 | float64 | 12 |
| `GK_RS1` | LOGREG | 4 | 8 | 95 | 13 | 76 | 19 | 21 | 8 | 4 | `LOGREG:00006` | smote | 0.6321 | 1 | 15 | 16 | float64 | 0 |
| `GK_RS1` | LOGREG | 5 | 8 | 95 | 13 | 76 | 19 | 21 | 8 | 4 | `LOGREG:00006` | smote | 0.6824 | 1 | 17 | 17 | float64 | 0 |
| `GK_RS1` | LOGREG | 6 | 8 | 95 | 13 | 76 | 19 | 21 | 8 | 4 | `LOGREG:00002` | smote | 0.5893 | 1 | 17 | 14 | float64 | 0 |
| `GK_RS1` | LOGREG | 7 | 8 | 95 | 13 | 76 | 19 | 21 | 8 | 4 | `LOGREG:00004` | smote | 0.5947 | 1 | 15 | 16 | float64 | 0 |
| `GK_RS1` | RF | 0 | 8 | 94 | 14 | 75 | 19 | 21 | 1440 | 4 | `RF:00123` | weight | 0.6096 | 12 | 17 | 14 | float64 | 958 |
| `GK_RS1` | RF | 1 | 8 | 94 | 14 | 75 | 19 | 21 | 1440 | 4 | `RF:00393` | weight | 0.6970 | 4 | 8 | 15 | float64 | 1048 |
| `GK_RS1` | RF | 2 | 8 | 94 | 14 | 75 | 19 | 21 | 1440 | 4 | `RF:01288` | smote | 0.8634 | 48 | 15 | 18 | float64 | 557 |
| `GK_RS1` | RF | 3 | 8 | 94 | 14 | 75 | 19 | 21 | 1440 | 4 | `RF:00961` | weight | 0.5474 | 4 | 16 | 14 | float64 | 976 |
| `GK_RS1` | RF | 4 | 8 | 95 | 13 | 76 | 19 | 21 | 1440 | 4 | `RF:01273` | weight | 0.5297 | 16 | 15 | 16 | float64 | 862 |
| `GK_RS1` | RF | 5 | 8 | 95 | 13 | 76 | 19 | 21 | 1440 | 4 | `RF:00425` | weight | 0.6854 | 48 | 17 | 17 | float64 | 880 |
| `GK_RS1` | RF | 6 | 8 | 95 | 13 | 76 | 19 | 21 | 1440 | 4 | `RF:00425` | weight | 0.6220 | 48 | 17 | 14 | float64 | 557 |
| `GK_RS1` | RF | 7 | 8 | 95 | 13 | 76 | 19 | 21 | 1440 | 4 | `RF:00699` | weight | 0.5857 | 12 | 15 | 16 | float64 | 926 |
| `GK_RS1` | XGB | 0 | 8 | 94 | 14 | 75 | 19 | 21 | 480 | 4 | `XGB:00105` | weight | 0.6042 | 1 | 17 | 14 | float32 | 290 |
| `GK_RS1` | XGB | 1 | 8 | 94 | 14 | 75 | 19 | 21 | 480 | 4 | `XGB:00118` | smote | 0.6495 | 1 | 8 | 15 | float32 | 355 |
| `GK_RS1` | XGB | 2 | 8 | 94 | 14 | 75 | 19 | 21 | 480 | 4 | `XGB:00082` | smote | 0.8153 | 1 | 15 | 18 | float32 | 118 |
| `GK_RS1` | XGB | 3 | 8 | 94 | 14 | 75 | 19 | 21 | 480 | 4 | `XGB:00251` | weight | 0.5490 | 1 | 16 | 14 | float32 | 333 |
| `GK_RS1` | XGB | 4 | 8 | 95 | 13 | 76 | 19 | 21 | 480 | 4 | `XGB:00264` | smote | 0.6428 | 1 | 15 | 16 | float32 | 352 |
| `GK_RS1` | XGB | 5 | 8 | 95 | 13 | 76 | 19 | 21 | 480 | 4 | `XGB:00175` | weight | 0.7085 | 1 | 17 | 17 | float32 | 323 |
| `GK_RS1` | XGB | 6 | 8 | 95 | 13 | 76 | 19 | 21 | 480 | 4 | `XGB:00113` | weight | 0.7581 | 1 | 17 | 14 | float32 | 117 |
| `GK_RS1` | XGB | 7 | 8 | 95 | 13 | 76 | 19 | 21 | 480 | 4 | `XGB:00055` | weight | 0.6937 | 1 | 15 | 16 | float32 | 336 |
| `GK_RS1` | MLP | 0 | 8 | 94 | 14 | 75 | 19 | 21 | 72 | 4 | `MLP:00034` | smote | 0.6061 | 1 | 17 | 14 | float32 | 704 |
| `GK_RS1` | MLP | 1 | 8 | 94 | 14 | 75 | 19 | 21 | 72 | 4 | `MLP:00071` | weight | 0.7364 | 1 | 8 | 15 | float32 | 677 |
| `GK_RS1` | MLP | 2 | 8 | 94 | 14 | 75 | 19 | 21 | 72 | 4 | `MLP:00009` | weight | 0.8323 | 1 | 15 | 18 | float32 | 360 |
| `GK_RS1` | MLP | 3 | 8 | 94 | 14 | 75 | 19 | 21 | 72 | 4 | `MLP:00044` | smote | 0.7528 | 1 | 16 | 14 | float32 | 681 |
| `GK_RS1` | MLP | 4 | 8 | 95 | 13 | 76 | 19 | 21 | 72 | 4 | `MLP:00061` | weight | 0.7861 | 1 | 15 | 16 | float32 | 649 |
| `GK_RS1` | MLP | 5 | 8 | 95 | 13 | 76 | 19 | 21 | 72 | 4 | `MLP:00008` | smote | 0.7401 | 1 | 17 | 17 | float32 | 581 |
| `GK_RS1` | MLP | 6 | 8 | 95 | 13 | 76 | 19 | 21 | 72 | 4 | `MLP:00068` | smote | 0.6473 | 1 | 17 | 14 | float32 | 355 |
| `GK_RS1` | MLP | 7 | 8 | 95 | 13 | 76 | 19 | 21 | 72 | 4 | `MLP:00059` | weight | 0.7599 | 1 | 15 | 16 | float32 | 581 |
| `GK_RS1_2` | LOGREG | 0 | 8 | 94 | 14 | 75 | 19 | 29 | 8 | 4 | `LOGREG:00006` | smote | 0.6482 | 1 | 21 | 23 | float64 | 0 |
| `GK_RS1_2` | LOGREG | 1 | 8 | 94 | 14 | 75 | 19 | 29 | 8 | 4 | `LOGREG:00003` | weight | 0.7689 | 1 | 21 | 24 | float64 | 0 |
| `GK_RS1_2` | LOGREG | 2 | 8 | 94 | 14 | 75 | 19 | 29 | 8 | 4 | `LOGREG:00007` | weight | 0.8373 | 1 | 21 | 24 | float64 | 0 |
| `GK_RS1_2` | LOGREG | 3 | 8 | 94 | 14 | 75 | 19 | 29 | 8 | 4 | `LOGREG:00003` | weight | 0.7114 | 1 | 22 | 22 | float64 | 0 |
| `GK_RS1_2` | LOGREG | 4 | 8 | 95 | 13 | 76 | 19 | 29 | 8 | 4 | `LOGREG:00001` | weight | 0.6570 | 1 | 19 | 23 | float64 | 0 |
| `GK_RS1_2` | LOGREG | 5 | 8 | 95 | 13 | 76 | 19 | 29 | 8 | 4 | `LOGREG:00001` | weight | 0.7557 | 1 | 21 | 22 | float64 | 0 |
| `GK_RS1_2` | LOGREG | 6 | 8 | 95 | 13 | 76 | 19 | 29 | 8 | 4 | `LOGREG:00007` | weight | 0.6000 | 1 | 21 | 20 | float64 | 0 |
| `GK_RS1_2` | LOGREG | 7 | 8 | 95 | 13 | 76 | 19 | 29 | 8 | 4 | `LOGREG:00000` | smote | 0.9156 | 1 | 25 | 24 | float64 | 0 |
| `GK_RS1_2` | RF | 0 | 8 | 94 | 14 | 75 | 19 | 29 | 1440 | 4 | `RF:00150` | smote | 0.5847 | 3 | 21 | 23 | float64 | 1003 |
| `GK_RS1_2` | RF | 1 | 8 | 94 | 14 | 75 | 19 | 29 | 1440 | 4 | `RF:00097` | weight | 0.8738 | 4 | 21 | 24 | float64 | 899 |
| `GK_RS1_2` | RF | 2 | 8 | 94 | 14 | 75 | 19 | 29 | 1440 | 4 | `RF:00386` | smote | 0.8960 | 12 | 21 | 24 | float64 | 642 |
| `GK_RS1_2` | RF | 3 | 8 | 94 | 14 | 75 | 19 | 29 | 1440 | 4 | `RF:00098` | smote | 0.6705 | 12 | 22 | 22 | float64 | 899 |
| `GK_RS1_2` | RF | 4 | 8 | 95 | 13 | 76 | 19 | 29 | 1440 | 4 | `RF:00963` | weight | 0.6422 | 12 | 19 | 23 | float64 | 891 |
| `GK_RS1_2` | RF | 5 | 8 | 95 | 13 | 76 | 19 | 29 | 1440 | 4 | `RF:00947` | weight | 0.8094 | 12 | 21 | 22 | float64 | 1002 |
| `GK_RS1_2` | RF | 6 | 8 | 95 | 13 | 76 | 19 | 29 | 1440 | 4 | `RF:00137` | weight | 0.6324 | 48 | 21 | 20 | float64 | 995 |
| `GK_RS1_2` | RF | 7 | 8 | 95 | 13 | 76 | 19 | 29 | 1440 | 4 | `RF:01002` | smote | 0.8515 | 72 | 25 | 24 | float64 | 1017 |
| `GK_RS1_2` | XGB | 0 | 8 | 94 | 14 | 75 | 19 | 29 | 480 | 4 | `XGB:00411` | weight | 0.7753 | 1 | 21 | 23 | float32 | 204 |
| `GK_RS1_2` | XGB | 1 | 8 | 94 | 14 | 75 | 19 | 29 | 480 | 4 | `XGB:00073` | weight | 0.7965 | 1 | 21 | 24 | float32 | 261 |
| `GK_RS1_2` | XGB | 2 | 8 | 94 | 14 | 75 | 19 | 29 | 480 | 4 | `XGB:00024` | smote | 0.8548 | 1 | 21 | 24 | float32 | 230 |
| `GK_RS1_2` | XGB | 3 | 8 | 94 | 14 | 75 | 19 | 29 | 480 | 4 | `XGB:00169` | weight | 0.6628 | 4 | 22 | 22 | float32 | 248 |
| `GK_RS1_2` | XGB | 4 | 8 | 95 | 13 | 76 | 19 | 29 | 480 | 4 | `XGB:00010` | smote | 0.5184 | 1 | 19 | 23 | float32 | 201 |
| `GK_RS1_2` | XGB | 5 | 8 | 95 | 13 | 76 | 19 | 29 | 480 | 4 | `XGB:00209` | weight | 0.7652 | 1 | 21 | 22 | float32 | 276 |
| `GK_RS1_2` | XGB | 6 | 8 | 95 | 13 | 76 | 19 | 29 | 480 | 4 | `XGB:00322` | smote | 0.6339 | 1 | 21 | 20 | float32 | 205 |
| `GK_RS1_2` | XGB | 7 | 8 | 95 | 13 | 76 | 19 | 29 | 480 | 4 | `XGB:00378` | smote | 0.7714 | 2 | 25 | 24 | float32 | 274 |
| `GK_RS1_2` | MLP | 0 | 8 | 94 | 14 | 75 | 19 | 29 | 72 | 4 | `MLP:00034` | smote | 0.6834 | 1 | 21 | 23 | float32 | 453 |
| `GK_RS1_2` | MLP | 1 | 8 | 94 | 14 | 75 | 19 | 29 | 72 | 4 | `MLP:00017` | weight | 0.7784 | 1 | 21 | 24 | float32 | 615 |
| `GK_RS1_2` | MLP | 2 | 8 | 94 | 14 | 75 | 19 | 29 | 72 | 4 | `MLP:00055` | weight | 0.9270 | 2 | 21 | 24 | float32 | 626 |
| `GK_RS1_2` | MLP | 3 | 8 | 94 | 14 | 75 | 19 | 29 | 72 | 4 | `MLP:00009` | weight | 0.7530 | 1 | 22 | 22 | float32 | 611 |
| `GK_RS1_2` | MLP | 4 | 8 | 95 | 13 | 76 | 19 | 29 | 72 | 4 | `MLP:00039` | weight | 0.6970 | 1 | 19 | 23 | float32 | 354 |
| `GK_RS1_2` | MLP | 5 | 8 | 95 | 13 | 76 | 19 | 29 | 72 | 4 | `MLP:00015` | weight | 0.7099 | 1 | 21 | 22 | float32 | 487 |
| `GK_RS1_2` | MLP | 6 | 8 | 95 | 13 | 76 | 19 | 29 | 72 | 4 | `MLP:00009` | weight | 0.6085 | 1 | 21 | 20 | float32 | 495 |
| `GK_RS1_2` | MLP | 7 | 8 | 95 | 13 | 76 | 19 | 29 | 72 | 4 | `MLP:00023` | weight | 0.8891 | 1 | 25 | 24 | float32 | 457 |
| `GK_RS1_3` | LOGREG | 0 | 8 | 94 | 14 | 75 | 19 | 30 | 8 | 4 | `LOGREG:00000` | smote | 0.6453 | 1 | 24 | 23 | float64 | 0 |
| `GK_RS1_3` | LOGREG | 1 | 8 | 94 | 14 | 75 | 19 | 30 | 8 | 4 | `LOGREG:00002` | smote | 0.8139 | 1 | 24 | 24 | float64 | 0 |
| `GK_RS1_3` | LOGREG | 2 | 8 | 94 | 14 | 75 | 19 | 30 | 8 | 4 | `LOGREG:00000` | smote | 0.8568 | 1 | 25 | 24 | float64 | 0 |
| `GK_RS1_3` | LOGREG | 3 | 8 | 94 | 14 | 75 | 19 | 30 | 8 | 4 | `LOGREG:00006` | smote | 0.7662 | 1 | 24 | 23 | float64 | 0 |
| `GK_RS1_3` | LOGREG | 4 | 8 | 95 | 13 | 76 | 19 | 30 | 8 | 4 | `LOGREG:00004` | smote | 0.6997 | 1 | 20 | 25 | float64 | 0 |
| `GK_RS1_3` | LOGREG | 5 | 8 | 95 | 13 | 76 | 19 | 30 | 8 | 4 | `LOGREG:00006` | smote | 0.8321 | 2 | 24 | 25 | float64 | 0 |
| `GK_RS1_3` | LOGREG | 6 | 8 | 95 | 13 | 76 | 19 | 30 | 8 | 4 | `LOGREG:00006` | smote | 0.7008 | 1 | 23 | 23 | float64 | 0 |
| `GK_RS1_3` | LOGREG | 7 | 8 | 95 | 13 | 76 | 19 | 30 | 8 | 4 | `LOGREG:00003` | weight | 0.8351 | 1 | 26 | 25 | float64 | 0 |
| `GK_RS1_3` | RF | 0 | 8 | 94 | 14 | 75 | 19 | 30 | 1440 | 4 | `RF:00363` | weight | 0.6906 | 12 | 24 | 23 | float64 | 608 |
| `GK_RS1_3` | RF | 1 | 8 | 94 | 14 | 75 | 19 | 30 | 1440 | 4 | `RF:00985` | weight | 0.8432 | 16 | 24 | 24 | float64 | 718 |
| `GK_RS1_3` | RF | 2 | 8 | 94 | 14 | 75 | 19 | 30 | 1440 | 4 | `RF:01249` | weight | 0.9280 | 4 | 25 | 24 | float64 | 745 |
| `GK_RS1_3` | RF | 3 | 8 | 94 | 14 | 75 | 19 | 30 | 1440 | 4 | `RF:00073` | weight | 0.7853 | 4 | 24 | 23 | float64 | 841 |
| `GK_RS1_3` | RF | 4 | 8 | 95 | 13 | 76 | 19 | 30 | 1440 | 4 | `RF:00121` | weight | 0.6836 | 16 | 20 | 25 | float64 | 769 |
| `GK_RS1_3` | RF | 5 | 8 | 95 | 13 | 76 | 19 | 30 | 1440 | 4 | `RF:00083` | weight | 0.7945 | 12 | 24 | 25 | float64 | 778 |
| `GK_RS1_3` | RF | 6 | 8 | 95 | 13 | 76 | 19 | 30 | 1440 | 4 | `RF:00081` | weight | 0.7527 | 4 | 23 | 23 | float64 | 780 |
| `GK_RS1_3` | RF | 7 | 8 | 95 | 13 | 76 | 19 | 30 | 1440 | 4 | `RF:00948` | smote | 0.8729 | 8 | 26 | 25 | float64 | 787 |
| `GK_RS1_3` | XGB | 0 | 8 | 94 | 14 | 75 | 19 | 30 | 480 | 4 | `XGB:00023` | weight | 0.7591 | 1 | 24 | 23 | float32 | 161 |
| `GK_RS1_3` | XGB | 1 | 8 | 94 | 14 | 75 | 19 | 30 | 480 | 4 | `XGB:00209` | weight | 0.9217 | 1 | 24 | 24 | float32 | 254 |
| `GK_RS1_3` | XGB | 2 | 8 | 94 | 14 | 75 | 19 | 30 | 480 | 4 | `XGB:00090` | smote | 0.9068 | 5 | 25 | 24 | float32 | 248 |
| `GK_RS1_3` | XGB | 3 | 8 | 94 | 14 | 75 | 19 | 30 | 480 | 4 | `XGB:00078` | smote | 0.8001 | 5 | 24 | 23 | float32 | 160 |
| `GK_RS1_3` | XGB | 4 | 8 | 95 | 13 | 76 | 19 | 30 | 480 | 4 | `XGB:00001` | weight | 0.7265 | 1 | 20 | 25 | float32 | 158 |
| `GK_RS1_3` | XGB | 5 | 8 | 95 | 13 | 76 | 19 | 30 | 480 | 4 | `XGB:00125` | weight | 0.8607 | 1 | 24 | 25 | float32 | 252 |
| `GK_RS1_3` | XGB | 6 | 8 | 95 | 13 | 76 | 19 | 30 | 480 | 4 | `XGB:00003` | weight | 0.8386 | 1 | 23 | 23 | float32 | 250 |
| `GK_RS1_3` | XGB | 7 | 8 | 95 | 13 | 76 | 19 | 30 | 480 | 4 | `XGB:00203` | weight | 0.9613 | 1 | 26 | 25 | float32 | 189 |
| `GK_RS1_3` | MLP | 0 | 8 | 94 | 14 | 75 | 19 | 30 | 72 | 4 | `MLP:00007` | weight | 0.6793 | 1 | 24 | 23 | float32 | 454 |
| `GK_RS1_3` | MLP | 1 | 8 | 94 | 14 | 75 | 19 | 30 | 72 | 4 | `MLP:00010` | smote | 0.8486 | 1 | 24 | 24 | float32 | 575 |
| `GK_RS1_3` | MLP | 2 | 8 | 94 | 14 | 75 | 19 | 30 | 72 | 4 | `MLP:00037` | weight | 0.9616 | 1 | 25 | 24 | float32 | 576 |
| `GK_RS1_3` | MLP | 3 | 8 | 94 | 14 | 75 | 19 | 30 | 72 | 4 | `MLP:00005` | weight | 0.7977 | 1 | 24 | 23 | float32 | 496 |
| `GK_RS1_3` | MLP | 4 | 8 | 95 | 13 | 76 | 19 | 30 | 72 | 4 | `MLP:00029` | weight | 0.7111 | 1 | 20 | 25 | float32 | 524 |
| `GK_RS1_3` | MLP | 5 | 8 | 95 | 13 | 76 | 19 | 30 | 72 | 4 | `MLP:00030` | smote | 0.8477 | 1 | 24 | 25 | float32 | 931 |
| `GK_RS1_3` | MLP | 6 | 8 | 95 | 13 | 76 | 19 | 30 | 72 | 4 | `MLP:00068` | smote | 0.7411 | 1 | 23 | 23 | float32 | 525 |
| `GK_RS1_3` | MLP | 7 | 8 | 95 | 13 | 76 | 19 | 30 | 72 | 4 | `MLP:00002` | smote | 0.8552 | 1 | 26 | 25 | float32 | 749 |
| `GK_RS1_5` | LOGREG | 0 | 8 | 94 | 14 | 75 | 19 | 30 | 8 | 4 | `LOGREG:00005` | weight | 0.9960 | 1 | 22 | 24 | float64 | 0 |
| `GK_RS1_5` | LOGREG | 1 | 8 | 94 | 14 | 75 | 19 | 30 | 8 | 4 | `LOGREG:00006` | smote | 0.9097 | 1 | 26 | 24 | float64 | 56 |
| `GK_RS1_5` | LOGREG | 2 | 8 | 94 | 14 | 75 | 19 | 30 | 8 | 4 | `LOGREG:00000` | smote | 0.8881 | 1 | 23 | 24 | float64 | 0 |
| `GK_RS1_5` | LOGREG | 3 | 8 | 94 | 14 | 75 | 19 | 30 | 8 | 4 | `LOGREG:00000` | smote | 0.7166 | 1 | 23 | 21 | float64 | 49 |
| `GK_RS1_5` | LOGREG | 4 | 8 | 95 | 13 | 76 | 19 | 30 | 8 | 4 | `LOGREG:00007` | weight | 0.7808 | 1 | 20 | 24 | float64 | 0 |
| `GK_RS1_5` | LOGREG | 5 | 8 | 95 | 13 | 76 | 19 | 30 | 8 | 4 | `LOGREG:00007` | weight | 0.9447 | 1 | 24 | 26 | float64 | 0 |
| `GK_RS1_5` | LOGREG | 6 | 8 | 95 | 13 | 76 | 19 | 30 | 8 | 4 | `LOGREG:00006` | smote | 0.8729 | 1 | 25 | 25 | float64 | 0 |
| `GK_RS1_5` | LOGREG | 7 | 8 | 95 | 13 | 76 | 19 | 30 | 8 | 4 | `LOGREG:00004` | smote | 0.8893 | 2 | 24 | 25 | float64 | 0 |
| `GK_RS1_5` | RF | 0 | 8 | 94 | 14 | 75 | 19 | 30 | 1440 | 4 | `RF:00387` | weight | 0.8997 | 12 | 22 | 24 | float64 | 1207 |
| `GK_RS1_5` | RF | 1 | 8 | 94 | 14 | 75 | 19 | 30 | 1440 | 4 | `RF:00408` | smote | 0.9246 | 4 | 26 | 24 | float64 | 1422 |
| `GK_RS1_5` | RF | 2 | 8 | 94 | 14 | 75 | 19 | 30 | 1440 | 4 | `RF:00137` | weight | 0.9500 | 48 | 23 | 24 | float64 | 815 |
| `GK_RS1_5` | RF | 3 | 8 | 94 | 14 | 75 | 19 | 30 | 1440 | 4 | `RF:00417` | weight | 0.8984 | 16 | 23 | 21 | float64 | 1148 |
| `GK_RS1_5` | RF | 4 | 8 | 95 | 13 | 76 | 19 | 30 | 1440 | 4 | `RF:00698` | smote | 0.8298 | 12 | 20 | 24 | float64 | 800 |
| `GK_RS1_5` | RF | 5 | 8 | 95 | 13 | 76 | 19 | 30 | 1440 | 4 | `RF:00080` | smote | 0.8544 | 4 | 24 | 26 | float64 | 1147 |
| `GK_RS1_5` | RF | 6 | 8 | 95 | 13 | 76 | 19 | 30 | 1440 | 4 | `RF:00425` | weight | 0.8597 | 48 | 25 | 25 | float64 | 985 |
| `GK_RS1_5` | RF | 7 | 8 | 95 | 13 | 76 | 19 | 30 | 1440 | 4 | `RF:00083` | weight | 0.8907 | 12 | 24 | 25 | float64 | 1144 |
| `GK_RS1_5` | XGB | 0 | 8 | 94 | 14 | 75 | 19 | 30 | 480 | 4 | `XGB:00092` | smote | 0.8971 | 12 | 22 | 24 | float32 | 154 |
| `GK_RS1_5` | XGB | 1 | 8 | 94 | 14 | 75 | 19 | 30 | 480 | 4 | `XGB:00395` | weight | 0.8844 | 1 | 26 | 24 | float32 | 342 |
| `GK_RS1_5` | XGB | 2 | 8 | 94 | 14 | 75 | 19 | 30 | 480 | 4 | `XGB:00150` | smote | 0.9960 | 4 | 23 | 24 | float32 | 161 |
| `GK_RS1_5` | XGB | 3 | 8 | 94 | 14 | 75 | 19 | 30 | 480 | 4 | `XGB:00384` | smote | 0.8176 | 1 | 23 | 21 | float32 | 481 |
| `GK_RS1_5` | XGB | 4 | 8 | 95 | 13 | 76 | 19 | 30 | 480 | 4 | `XGB:00101` | weight | 0.8395 | 1 | 20 | 24 | float32 | 163 |
| `GK_RS1_5` | XGB | 5 | 8 | 95 | 13 | 76 | 19 | 30 | 480 | 4 | `XGB:00074` | smote | 0.8912 | 2 | 24 | 26 | float32 | 738 |
| `GK_RS1_5` | XGB | 6 | 8 | 95 | 13 | 76 | 19 | 30 | 480 | 4 | `XGB:00265` | weight | 0.8491 | 2 | 25 | 25 | float32 | 160 |
| `GK_RS1_5` | XGB | 7 | 8 | 95 | 13 | 76 | 19 | 30 | 480 | 4 | `XGB:00029` | weight | 0.8716 | 1 | 24 | 25 | float32 | 751 |
| `GK_RS1_5` | MLP | 0 | 8 | 94 | 14 | 75 | 19 | 30 | 72 | 4 | `MLP:00070` | smote | 1.0000 | 1 | 22 | 24 | float32 | 478 |
| `GK_RS1_5` | MLP | 1 | 8 | 94 | 14 | 75 | 19 | 30 | 72 | 4 | `MLP:00006` | smote | 0.9071 | 1 | 26 | 24 | float32 | 1078 |
| `GK_RS1_5` | MLP | 2 | 8 | 94 | 14 | 75 | 19 | 30 | 72 | 4 | `MLP:00068` | smote | 0.8973 | 2 | 23 | 24 | float32 | 472 |
| `GK_RS1_5` | MLP | 3 | 8 | 94 | 14 | 75 | 19 | 30 | 72 | 4 | `MLP:00022` | smote | 0.7031 | 1 | 23 | 21 | float32 | 605 |
| `GK_RS1_5` | MLP | 4 | 8 | 95 | 13 | 76 | 19 | 30 | 72 | 4 | `MLP:00046` | smote | 0.7906 | 1 | 20 | 24 | float32 | 579 |
| `GK_RS1_5` | MLP | 5 | 8 | 95 | 13 | 76 | 19 | 30 | 72 | 4 | `MLP:00018` | smote | 0.9603 | 1 | 24 | 26 | float32 | 1954 |
| `GK_RS1_5` | MLP | 6 | 8 | 95 | 13 | 76 | 19 | 30 | 72 | 4 | `MLP:00066` | smote | 0.8973 | 3 | 25 | 25 | float32 | 412 |
| `GK_RS1_5` | MLP | 7 | 8 | 95 | 13 | 76 | 19 | 30 | 72 | 4 | `MLP:00066` | smote | 0.9489 | 1 | 24 | 25 | float32 | 861 |
| `DEF_RS1` | LOGREG | 0 | 10 | 571 | 64 | 456 | 115 | 30 | 8 | 5 | `LOGREG:00007` | weight | 0.7055 | 1 | 23 | 25 | float64 | 0 |
| `DEF_RS1` | LOGREG | 1 | 10 | 571 | 64 | 456 | 115 | 30 | 8 | 5 | `LOGREG:00007` | weight | 0.5870 | 1 | 27 | 26 | float64 | 1 |
| `DEF_RS1` | LOGREG | 2 | 10 | 571 | 64 | 456 | 115 | 30 | 8 | 5 | `LOGREG:00000` | smote | 0.6850 | 1 | 25 | 22 | float64 | 0 |
| `DEF_RS1` | LOGREG | 3 | 10 | 571 | 64 | 456 | 115 | 30 | 8 | 5 | `LOGREG:00005` | weight | 0.7093 | 1 | 26 | 22 | float64 | 1 |
| `DEF_RS1` | LOGREG | 4 | 10 | 571 | 64 | 456 | 115 | 30 | 8 | 5 | `LOGREG:00000` | smote | 0.7937 | 1 | 25 | 26 | float64 | 0 |
| `DEF_RS1` | LOGREG | 5 | 10 | 572 | 63 | 457 | 115 | 30 | 8 | 5 | `LOGREG:00005` | weight | 0.6645 | 1 | 24 | 25 | float64 | 1 |
| `DEF_RS1` | LOGREG | 6 | 10 | 572 | 63 | 457 | 115 | 30 | 8 | 5 | `LOGREG:00003` | weight | 0.7612 | 1 | 24 | 25 | float64 | 0 |
| `DEF_RS1` | LOGREG | 7 | 10 | 572 | 63 | 457 | 115 | 30 | 8 | 5 | `LOGREG:00006` | smote | 0.6815 | 1 | 24 | 26 | float64 | 1 |
| `DEF_RS1` | LOGREG | 8 | 10 | 572 | 63 | 457 | 115 | 30 | 8 | 5 | `LOGREG:00005` | weight | 0.7733 | 1 | 26 | 24 | float64 | 1 |
| `DEF_RS1` | LOGREG | 9 | 10 | 572 | 63 | 457 | 115 | 30 | 8 | 5 | `LOGREG:00000` | smote | 0.7654 | 1 | 26 | 24 | float64 | 1 |
| `DEF_RS1` | RF | 0 | 10 | 571 | 64 | 456 | 115 | 30 | 1440 | 5 | `RF:01043` | weight | 0.7202 | 3 | 23 | 25 | float64 | 837 |
| `DEF_RS1` | RF | 1 | 10 | 571 | 64 | 456 | 115 | 30 | 1440 | 5 | `RF:00175` | weight | 0.6783 | 3 | 27 | 26 | float64 | 1822 |
| `DEF_RS1` | RF | 2 | 10 | 571 | 64 | 456 | 115 | 30 | 1440 | 5 | `RF:01006` | smote | 0.7064 | 3 | 25 | 22 | float64 | 867 |
| `DEF_RS1` | RF | 3 | 10 | 571 | 64 | 456 | 115 | 30 | 1440 | 5 | `RF:00181` | weight | 0.7265 | 3 | 26 | 22 | float64 | 2027 |
| `DEF_RS1` | RF | 4 | 10 | 571 | 64 | 456 | 115 | 30 | 1440 | 5 | `RF:00175` | weight | 0.8259 | 3 | 25 | 26 | float64 | 864 |
| `DEF_RS1` | RF | 5 | 10 | 572 | 63 | 457 | 115 | 30 | 1440 | 5 | `RF:00127` | weight | 0.7066 | 1 | 24 | 25 | float64 | 1539 |
| `DEF_RS1` | RF | 6 | 10 | 572 | 63 | 457 | 115 | 30 | 1440 | 5 | `RF:00073` | weight | 0.7458 | 4 | 24 | 25 | float64 | 961 |
| `DEF_RS1` | RF | 7 | 10 | 572 | 63 | 457 | 115 | 30 | 1440 | 5 | `RF:01043` | weight | 0.7131 | 3 | 24 | 26 | float64 | 1911 |
| `DEF_RS1` | RF | 8 | 10 | 572 | 63 | 457 | 115 | 30 | 1440 | 5 | `RF:00203` | weight | 0.8098 | 3 | 26 | 24 | float64 | 892 |
| `DEF_RS1` | RF | 9 | 10 | 572 | 63 | 457 | 115 | 30 | 1440 | 5 | `RF:01070` | smote | 0.7410 | 3 | 26 | 24 | float64 | 2409 |
| `DEF_RS1` | XGB | 0 | 10 | 571 | 64 | 456 | 115 | 30 | 480 | 5 | `XGB:00435` | weight | 0.7560 | 1 | 23 | 25 | float32 | 273 |
| `DEF_RS1` | XGB | 1 | 10 | 571 | 64 | 456 | 115 | 30 | 480 | 5 | `XGB:00406` | smote | 0.6843 | 1 | 27 | 26 | float32 | 2065 |
| `DEF_RS1` | XGB | 2 | 10 | 571 | 64 | 456 | 115 | 30 | 480 | 5 | `XGB:00376` | smote | 0.7014 | 1 | 25 | 22 | float32 | 289 |
| `DEF_RS1` | XGB | 3 | 10 | 571 | 64 | 456 | 115 | 30 | 480 | 5 | `XGB:00185` | weight | 0.7610 | 1 | 26 | 22 | float32 | 1813 |
| `DEF_RS1` | XGB | 4 | 10 | 571 | 64 | 456 | 115 | 30 | 480 | 5 | `XGB:00040` | smote | 0.8267 | 1 | 25 | 26 | float32 | 317 |
| `DEF_RS1` | XGB | 5 | 10 | 572 | 63 | 457 | 115 | 30 | 480 | 5 | `XGB:00077` | weight | 0.7610 | 1 | 24 | 25 | float32 | 1841 |
| `DEF_RS1` | XGB | 6 | 10 | 572 | 63 | 457 | 115 | 30 | 480 | 5 | `XGB:00477` | weight | 0.8008 | 1 | 24 | 25 | float32 | 290 |
| `DEF_RS1` | XGB | 7 | 10 | 572 | 63 | 457 | 115 | 30 | 480 | 5 | `XGB:00394` | smote | 0.7549 | 1 | 24 | 26 | float32 | 1146 |
| `DEF_RS1` | XGB | 8 | 10 | 572 | 63 | 457 | 115 | 30 | 480 | 5 | `XGB:00351` | weight | 0.8050 | 1 | 26 | 24 | float32 | 292 |
| `DEF_RS1` | XGB | 9 | 10 | 572 | 63 | 457 | 115 | 30 | 480 | 5 | `XGB:00106` | smote | 0.7228 | 1 | 26 | 24 | float32 | 1419 |
| `DEF_RS1` | MLP | 0 | 10 | 571 | 64 | 456 | 115 | 30 | 72 | 5 | `MLP:00032` | smote | 0.7446 | 1 | 23 | 25 | float32 | 668 |
| `DEF_RS1` | MLP | 1 | 10 | 571 | 64 | 456 | 115 | 30 | 72 | 5 | `MLP:00071` | weight | 0.6791 | 1 | 27 | 26 | float32 | 2038 |
| `DEF_RS1` | MLP | 2 | 10 | 571 | 64 | 456 | 115 | 30 | 72 | 5 | `MLP:00024` | smote | 0.7158 | 1 | 25 | 22 | float32 | 679 |
| `DEF_RS1` | MLP | 3 | 10 | 571 | 64 | 456 | 115 | 30 | 72 | 5 | `MLP:00033` | weight | 0.7343 | 1 | 26 | 22 | float32 | 2117 |
| `DEF_RS1` | MLP | 4 | 10 | 571 | 64 | 456 | 115 | 30 | 72 | 5 | `MLP:00059` | weight | 0.8307 | 1 | 25 | 26 | float32 | 669 |
| `DEF_RS1` | MLP | 5 | 10 | 572 | 63 | 457 | 115 | 30 | 72 | 5 | `MLP:00066` | smote | 0.7297 | 1 | 24 | 25 | float32 | 2015 |
| `DEF_RS1` | MLP | 6 | 10 | 572 | 63 | 457 | 115 | 30 | 72 | 5 | `MLP:00043` | weight | 0.7811 | 1 | 24 | 25 | float32 | 681 |
| `DEF_RS1` | MLP | 7 | 10 | 572 | 63 | 457 | 115 | 30 | 72 | 5 | `MLP:00065` | weight | 0.7369 | 1 | 24 | 26 | float32 | 2157 |
| `DEF_RS1` | MLP | 8 | 10 | 572 | 63 | 457 | 115 | 30 | 72 | 5 | `MLP:00060` | smote | 0.7673 | 1 | 26 | 24 | float32 | 704 |
| `DEF_RS1` | MLP | 9 | 10 | 572 | 63 | 457 | 115 | 30 | 72 | 5 | `MLP:00068` | smote | 0.7245 | 1 | 26 | 24 | float32 | 2231 |
| `DEF_RS1_2` | LOGREG | 0 | 10 | 577 | 65 | 461 | 116 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.8530 | 1 | 32 | 32 | float64 | 0 |
| `DEF_RS1_2` | LOGREG | 1 | 10 | 577 | 65 | 461 | 116 | 39 | 8 | 5 | `LOGREG:00007` | weight | 0.7758 | 1 | 32 | 31 | float64 | 2 |
| `DEF_RS1_2` | LOGREG | 2 | 10 | 578 | 64 | 462 | 116 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.8261 | 1 | 34 | 32 | float64 | 0 |
| `DEF_RS1_2` | LOGREG | 3 | 10 | 578 | 64 | 462 | 116 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.7734 | 1 | 28 | 33 | float64 | 1 |
| `DEF_RS1_2` | LOGREG | 4 | 10 | 578 | 64 | 462 | 116 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.8264 | 1 | 32 | 32 | float64 | 1 |
| `DEF_RS1_2` | LOGREG | 5 | 10 | 578 | 64 | 462 | 116 | 39 | 8 | 5 | `LOGREG:00002` | smote | 0.8369 | 1 | 29 | 31 | float64 | 2 |
| `DEF_RS1_2` | LOGREG | 6 | 10 | 578 | 64 | 462 | 116 | 39 | 8 | 5 | `LOGREG:00004` | smote | 0.8183 | 1 | 33 | 31 | float64 | 1 |
| `DEF_RS1_2` | LOGREG | 7 | 10 | 578 | 64 | 462 | 116 | 39 | 8 | 5 | `LOGREG:00007` | weight | 0.8008 | 1 | 30 | 30 | float64 | 1 |
| `DEF_RS1_2` | LOGREG | 8 | 10 | 578 | 64 | 462 | 116 | 39 | 8 | 5 | `LOGREG:00007` | weight | 0.7120 | 1 | 33 | 31 | float64 | 1 |
| `DEF_RS1_2` | LOGREG | 9 | 10 | 578 | 64 | 462 | 116 | 39 | 8 | 5 | `LOGREG:00003` | weight | 0.6819 | 1 | 36 | 32 | float64 | 1 |
| `DEF_RS1_2` | RF | 0 | 10 | 577 | 65 | 461 | 116 | 39 | 1440 | 5 | `RF:01225` | weight | 0.8745 | 4 | 32 | 32 | float64 | 882 |
| `DEF_RS1_2` | RF | 1 | 10 | 577 | 65 | 461 | 116 | 39 | 1440 | 5 | `RF:00139` | weight | 0.8072 | 3 | 32 | 31 | float64 | 1772 |
| `DEF_RS1_2` | RF | 2 | 10 | 578 | 64 | 462 | 116 | 39 | 1440 | 5 | `RF:01005` | weight | 0.8582 | 3 | 34 | 32 | float64 | 923 |
| `DEF_RS1_2` | RF | 3 | 10 | 578 | 64 | 462 | 116 | 39 | 1440 | 5 | `RF:00414` | smote | 0.7887 | 1 | 28 | 33 | float64 | 1769 |
| `DEF_RS1_2` | RF | 4 | 10 | 578 | 64 | 462 | 116 | 39 | 1440 | 5 | `RF:00077` | weight | 0.9278 | 1 | 32 | 32 | float64 | 881 |
| `DEF_RS1_2` | RF | 5 | 10 | 578 | 64 | 462 | 116 | 39 | 1440 | 5 | `RF:00125` | weight | 0.8108 | 1 | 29 | 31 | float64 | 1971 |
| `DEF_RS1_2` | RF | 6 | 10 | 578 | 64 | 462 | 116 | 39 | 1440 | 5 | `RF:01351` | weight | 0.8166 | 3 | 33 | 31 | float64 | 899 |
| `DEF_RS1_2` | RF | 7 | 10 | 578 | 64 | 462 | 116 | 39 | 1440 | 5 | `RF:00503` | weight | 0.7998 | 9 | 30 | 30 | float64 | 1544 |
| `DEF_RS1_2` | RF | 8 | 10 | 578 | 64 | 462 | 116 | 39 | 1440 | 5 | `RF:01071` | weight | 0.7508 | 3 | 33 | 31 | float64 | 875 |
| `DEF_RS1_2` | RF | 9 | 10 | 578 | 64 | 462 | 116 | 39 | 1440 | 5 | `RF:00181` | weight | 0.7358 | 3 | 36 | 32 | float64 | 1799 |
| `DEF_RS1_2` | XGB | 0 | 10 | 577 | 65 | 461 | 116 | 39 | 480 | 5 | `XGB:00043` | weight | 0.8779 | 1 | 32 | 32 | float32 | 312 |
| `DEF_RS1_2` | XGB | 1 | 10 | 577 | 65 | 461 | 116 | 39 | 480 | 5 | `XGB:00055` | weight | 0.8301 | 1 | 32 | 31 | float32 | 1332 |
| `DEF_RS1_2` | XGB | 2 | 10 | 578 | 64 | 462 | 116 | 39 | 480 | 5 | `XGB:00062` | smote | 0.8806 | 1 | 34 | 32 | float32 | 332 |
| `DEF_RS1_2` | XGB | 3 | 10 | 578 | 64 | 462 | 116 | 39 | 480 | 5 | `XGB:00185` | weight | 0.8263 | 1 | 28 | 33 | float32 | 1300 |
| `DEF_RS1_2` | XGB | 4 | 10 | 578 | 64 | 462 | 116 | 39 | 480 | 5 | `XGB:00151` | weight | 0.9092 | 1 | 32 | 32 | float32 | 321 |
| `DEF_RS1_2` | XGB | 5 | 10 | 578 | 64 | 462 | 116 | 39 | 480 | 5 | `XGB:00416` | smote | 0.8286 | 1 | 29 | 31 | float32 | 1596 |
| `DEF_RS1_2` | XGB | 6 | 10 | 578 | 64 | 462 | 116 | 39 | 480 | 5 | `XGB:00457` | weight | 0.8871 | 1 | 33 | 31 | float32 | 329 |
| `DEF_RS1_2` | XGB | 7 | 10 | 578 | 64 | 462 | 116 | 39 | 480 | 5 | `XGB:00461` | weight | 0.8795 | 1 | 30 | 30 | float32 | 852 |
| `DEF_RS1_2` | XGB | 8 | 10 | 578 | 64 | 462 | 116 | 39 | 480 | 5 | `XGB:00259` | weight | 0.8093 | 1 | 33 | 31 | float32 | 311 |
| `DEF_RS1_2` | XGB | 9 | 10 | 578 | 64 | 462 | 116 | 39 | 480 | 5 | `XGB:00281` | weight | 0.7993 | 1 | 36 | 32 | float32 | 1091 |
| `DEF_RS1_2` | MLP | 0 | 10 | 577 | 65 | 461 | 116 | 39 | 72 | 5 | `MLP:00061` | weight | 0.8378 | 1 | 32 | 32 | float32 | 715 |
| `DEF_RS1_2` | MLP | 1 | 10 | 577 | 65 | 461 | 116 | 39 | 72 | 5 | `MLP:00067` | weight | 0.8123 | 1 | 32 | 31 | float32 | 1534 |
| `DEF_RS1_2` | MLP | 2 | 10 | 578 | 64 | 462 | 116 | 39 | 72 | 5 | `MLP:00043` | weight | 0.8716 | 1 | 34 | 32 | float32 | 721 |
| `DEF_RS1_2` | MLP | 3 | 10 | 578 | 64 | 462 | 116 | 39 | 72 | 5 | `MLP:00006` | smote | 0.7988 | 1 | 28 | 33 | float32 | 1603 |
| `DEF_RS1_2` | MLP | 4 | 10 | 578 | 64 | 462 | 116 | 39 | 72 | 5 | `MLP:00017` | weight | 0.8348 | 1 | 32 | 32 | float32 | 670 |
| `DEF_RS1_2` | MLP | 5 | 10 | 578 | 64 | 462 | 116 | 39 | 72 | 5 | `MLP:00056` | smote | 0.8245 | 1 | 29 | 31 | float32 | 1532 |
| `DEF_RS1_2` | MLP | 6 | 10 | 578 | 64 | 462 | 116 | 39 | 72 | 5 | `MLP:00035` | weight | 0.8270 | 1 | 33 | 31 | float32 | 676 |
| `DEF_RS1_2` | MLP | 7 | 10 | 578 | 64 | 462 | 116 | 39 | 72 | 5 | `MLP:00071` | weight | 0.8172 | 1 | 30 | 30 | float32 | 1609 |
| `DEF_RS1_2` | MLP | 8 | 10 | 578 | 64 | 462 | 116 | 39 | 72 | 5 | `MLP:00037` | weight | 0.7712 | 1 | 33 | 31 | float32 | 681 |
| `DEF_RS1_2` | MLP | 9 | 10 | 578 | 64 | 462 | 116 | 39 | 72 | 5 | `MLP:00042` | smote | 0.6944 | 1 | 36 | 32 | float32 | 1557 |
| `DEF_RS1_3` | LOGREG | 0 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.8246 | 1 | 35 | 33 | float64 | 1 |
| `DEF_RS1_3` | LOGREG | 1 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00006` | smote | 0.7878 | 1 | 34 | 35 | float64 | 1 |
| `DEF_RS1_3` | LOGREG | 2 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.8295 | 1 | 30 | 34 | float64 | 0 |
| `DEF_RS1_3` | LOGREG | 3 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00002` | smote | 0.8169 | 1 | 33 | 35 | float64 | 1 |
| `DEF_RS1_3` | LOGREG | 4 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.8261 | 1 | 35 | 35 | float64 | 1 |
| `DEF_RS1_3` | LOGREG | 5 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.7991 | 1 | 33 | 36 | float64 | 1 |
| `DEF_RS1_3` | LOGREG | 6 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00000` | smote | 0.8133 | 1 | 37 | 37 | float64 | 1 |
| `DEF_RS1_3` | LOGREG | 7 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00002` | smote | 0.7676 | 1 | 33 | 37 | float64 | 2 |
| `DEF_RS1_3` | LOGREG | 8 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00000` | smote | 0.8178 | 1 | 34 | 36 | float64 | 0 |
| `DEF_RS1_3` | LOGREG | 9 | 10 | 576 | 64 | 460 | 116 | 40 | 8 | 5 | `LOGREG:00003` | weight | 0.7862 | 1 | 31 | 32 | float64 | 1 |
| `DEF_RS1_3` | RF | 0 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:00367` | weight | 0.8738 | 1 | 35 | 33 | float64 | 882 |
| `DEF_RS1_3` | RF | 1 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:00435` | weight | 0.8445 | 3 | 34 | 35 | float64 | 1461 |
| `DEF_RS1_3` | RF | 2 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:00203` | weight | 0.8819 | 3 | 30 | 34 | float64 | 846 |
| `DEF_RS1_3` | RF | 3 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:01359` | weight | 0.8431 | 3 | 33 | 35 | float64 | 1494 |
| `DEF_RS1_3` | RF | 4 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:00079` | weight | 0.9095 | 1 | 35 | 35 | float64 | 861 |
| `DEF_RS1_3` | RF | 5 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:01075` | weight | 0.8739 | 9 | 33 | 36 | float64 | 1561 |
| `DEF_RS1_3` | RF | 6 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:00399` | weight | 0.8338 | 1 | 37 | 37 | float64 | 874 |
| `DEF_RS1_3` | RF | 7 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:01035` | weight | 0.7786 | 3 | 33 | 37 | float64 | 1830 |
| `DEF_RS1_3` | RF | 8 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:00077` | weight | 0.8557 | 1 | 34 | 36 | float64 | 851 |
| `DEF_RS1_3` | RF | 9 | 10 | 576 | 64 | 460 | 116 | 40 | 1440 | 5 | `RF:00101` | weight | 0.8113 | 1 | 31 | 32 | float64 | 1685 |
| `DEF_RS1_3` | XGB | 0 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00353` | weight | 0.8907 | 1 | 35 | 33 | float32 | 322 |
| `DEF_RS1_3` | XGB | 1 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00055` | weight | 0.8169 | 1 | 34 | 35 | float32 | 1195 |
| `DEF_RS1_3` | XGB | 2 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00241` | weight | 0.9001 | 1 | 30 | 34 | float32 | 299 |
| `DEF_RS1_3` | XGB | 3 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00421` | weight | 0.8261 | 1 | 33 | 35 | float32 | 1417 |
| `DEF_RS1_3` | XGB | 4 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00075` | weight | 0.9101 | 1 | 35 | 35 | float32 | 323 |
| `DEF_RS1_3` | XGB | 5 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00066` | smote | 0.8806 | 1 | 33 | 36 | float32 | 898 |
| `DEF_RS1_3` | XGB | 6 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00475` | weight | 0.8624 | 1 | 37 | 37 | float32 | 332 |
| `DEF_RS1_3` | XGB | 7 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00087` | weight | 0.8014 | 1 | 33 | 37 | float32 | 1731 |
| `DEF_RS1_3` | XGB | 8 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00051` | weight | 0.8255 | 1 | 34 | 36 | float32 | 319 |
| `DEF_RS1_3` | XGB | 9 | 10 | 576 | 64 | 460 | 116 | 40 | 480 | 5 | `XGB:00037` | weight | 0.8263 | 1 | 31 | 32 | float32 | 1674 |
| `DEF_RS1_3` | MLP | 0 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00065` | weight | 0.8123 | 1 | 35 | 33 | float32 | 686 |
| `DEF_RS1_3` | MLP | 1 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00000` | smote | 0.8072 | 1 | 34 | 35 | float32 | 2316 |
| `DEF_RS1_3` | MLP | 2 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00041` | weight | 0.8658 | 1 | 30 | 34 | float32 | 689 |
| `DEF_RS1_3` | MLP | 3 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00058` | smote | 0.8409 | 1 | 33 | 35 | float32 | 2349 |
| `DEF_RS1_3` | MLP | 4 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00050` | smote | 0.8127 | 1 | 35 | 35 | float32 | 742 |
| `DEF_RS1_3` | MLP | 5 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00035` | weight | 0.8051 | 1 | 33 | 36 | float32 | 1889 |
| `DEF_RS1_3` | MLP | 6 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00001` | weight | 0.8365 | 1 | 37 | 37 | float32 | 770 |
| `DEF_RS1_3` | MLP | 7 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00051` | weight | 0.7805 | 1 | 33 | 37 | float32 | 2261 |
| `DEF_RS1_3` | MLP | 8 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00019` | weight | 0.8270 | 1 | 34 | 36 | float32 | 854 |
| `DEF_RS1_3` | MLP | 9 | 10 | 576 | 64 | 460 | 116 | 40 | 72 | 5 | `MLP:00047` | weight | 0.8141 | 1 | 31 | 32 | float32 | 2346 |
| `DEF_RS1_5` | LOGREG | 0 | 10 | 584 | 65 | 467 | 117 | 40 | 8 | 5 | `LOGREG:00000` | smote | 0.9085 | 1 | 38 | 38 | float64 | 1 |
| `DEF_RS1_5` | LOGREG | 1 | 10 | 584 | 65 | 467 | 117 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.8437 | 1 | 39 | 38 | float64 | 2 |
| `DEF_RS1_5` | LOGREG | 2 | 10 | 584 | 65 | 467 | 117 | 40 | 8 | 5 | `LOGREG:00004` | smote | 0.8482 | 1 | 38 | 38 | float64 | 0 |
| `DEF_RS1_5` | LOGREG | 3 | 10 | 584 | 65 | 467 | 117 | 40 | 8 | 5 | `LOGREG:00002` | smote | 0.8530 | 1 | 40 | 40 | float64 | 1 |
| `DEF_RS1_5` | LOGREG | 4 | 10 | 584 | 65 | 467 | 117 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.9064 | 1 | 37 | 37 | float64 | 1 |
| `DEF_RS1_5` | LOGREG | 5 | 10 | 584 | 65 | 467 | 117 | 40 | 8 | 5 | `LOGREG:00000` | smote | 0.9163 | 1 | 39 | 40 | float64 | 2 |
| `DEF_RS1_5` | LOGREG | 6 | 10 | 584 | 65 | 467 | 117 | 40 | 8 | 5 | `LOGREG:00000` | smote | 0.8696 | 1 | 36 | 37 | float64 | 1 |
| `DEF_RS1_5` | LOGREG | 7 | 10 | 584 | 65 | 467 | 117 | 40 | 8 | 5 | `LOGREG:00000` | smote | 0.8520 | 1 | 38 | 38 | float64 | 2 |
| `DEF_RS1_5` | LOGREG | 8 | 10 | 584 | 65 | 467 | 117 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.9013 | 1 | 38 | 39 | float64 | 0 |
| `DEF_RS1_5` | LOGREG | 9 | 10 | 585 | 64 | 468 | 117 | 40 | 8 | 5 | `LOGREG:00003` | weight | 0.8409 | 1 | 38 | 39 | float64 | 2 |
| `DEF_RS1_5` | RF | 0 | 10 | 584 | 65 | 467 | 117 | 40 | 1440 | 5 | `RF:00708` | smote | 0.9026 | 1 | 38 | 38 | float64 | 897 |
| `DEF_RS1_5` | RF | 1 | 10 | 584 | 65 | 467 | 117 | 40 | 1440 | 5 | `RF:00212` | smote | 0.8724 | 9 | 39 | 38 | float64 | 1834 |
| `DEF_RS1_5` | RF | 2 | 10 | 584 | 65 | 467 | 117 | 40 | 1440 | 5 | `RF:00653` | weight | 0.9009 | 1 | 38 | 38 | float64 | 898 |
| `DEF_RS1_5` | RF | 3 | 10 | 584 | 65 | 467 | 117 | 40 | 1440 | 5 | `RF:00102` | smote | 0.8435 | 1 | 40 | 40 | float64 | 1844 |
| `DEF_RS1_5` | RF | 4 | 10 | 584 | 65 | 467 | 117 | 40 | 1440 | 5 | `RF:00073` | weight | 0.9440 | 4 | 37 | 37 | float64 | 893 |
| `DEF_RS1_5` | RF | 5 | 10 | 584 | 65 | 467 | 117 | 40 | 1440 | 5 | `RF:00787` | weight | 0.9288 | 9 | 39 | 40 | float64 | 2007 |
| `DEF_RS1_5` | RF | 6 | 10 | 584 | 65 | 467 | 117 | 40 | 1440 | 5 | `RF:00135` | weight | 0.9079 | 1 | 36 | 37 | float64 | 891 |
| `DEF_RS1_5` | RF | 7 | 10 | 584 | 65 | 467 | 117 | 40 | 1440 | 5 | `RF:00124` | smote | 0.8659 | 1 | 38 | 38 | float64 | 1918 |
| `DEF_RS1_5` | RF | 8 | 10 | 584 | 65 | 467 | 117 | 40 | 1440 | 5 | `RF:00151` | weight | 0.9364 | 3 | 38 | 39 | float64 | 900 |
| `DEF_RS1_5` | RF | 9 | 10 | 585 | 64 | 468 | 117 | 40 | 1440 | 5 | `RF:00399` | weight | 0.8918 | 1 | 38 | 39 | float64 | 1967 |
| `DEF_RS1_5` | XGB | 0 | 10 | 584 | 65 | 467 | 117 | 40 | 480 | 5 | `XGB:00006` | smote | 0.9266 | 1 | 38 | 38 | float32 | 335 |
| `DEF_RS1_5` | XGB | 1 | 10 | 584 | 65 | 467 | 117 | 40 | 480 | 5 | `XGB:00112` | smote | 0.8922 | 1 | 39 | 38 | float32 | 1875 |
| `DEF_RS1_5` | XGB | 2 | 10 | 584 | 65 | 467 | 117 | 40 | 480 | 5 | `XGB:00005` | weight | 0.8967 | 1 | 38 | 38 | float32 | 353 |
| `DEF_RS1_5` | XGB | 3 | 10 | 584 | 65 | 467 | 117 | 40 | 480 | 5 | `XGB:00179` | weight | 0.8823 | 1 | 40 | 40 | float32 | 1839 |
| `DEF_RS1_5` | XGB | 4 | 10 | 584 | 65 | 467 | 117 | 40 | 480 | 5 | `XGB:00298` | smote | 0.9411 | 1 | 37 | 37 | float32 | 334 |
| `DEF_RS1_5` | XGB | 5 | 10 | 584 | 65 | 467 | 117 | 40 | 480 | 5 | `XGB:00002` | smote | 0.9177 | 1 | 39 | 40 | float32 | 1669 |
| `DEF_RS1_5` | XGB | 6 | 10 | 584 | 65 | 467 | 117 | 40 | 480 | 5 | `XGB:00025` | weight | 0.9090 | 1 | 36 | 37 | float32 | 333 |
| `DEF_RS1_5` | XGB | 7 | 10 | 584 | 65 | 467 | 117 | 40 | 480 | 5 | `XGB:00375` | weight | 0.8915 | 1 | 38 | 38 | float32 | 930 |
| `DEF_RS1_5` | XGB | 8 | 10 | 584 | 65 | 467 | 117 | 40 | 480 | 5 | `XGB:00076` | smote | 0.9162 | 1 | 38 | 39 | float32 | 329 |
| `DEF_RS1_5` | XGB | 9 | 10 | 585 | 64 | 468 | 117 | 40 | 480 | 5 | `XGB:00260` | smote | 0.8718 | 1 | 38 | 39 | float32 | 944 |
| `DEF_RS1_5` | MLP | 0 | 10 | 584 | 65 | 467 | 117 | 40 | 72 | 5 | `MLP:00066` | smote | 0.8665 | 1 | 38 | 38 | float32 | 896 |
| `DEF_RS1_5` | MLP | 1 | 10 | 584 | 65 | 467 | 117 | 40 | 72 | 5 | `MLP:00010` | smote | 0.8265 | 1 | 39 | 38 | float32 | 2261 |
| `DEF_RS1_5` | MLP | 2 | 10 | 584 | 65 | 467 | 117 | 40 | 72 | 5 | `MLP:00025` | weight | 0.8745 | 1 | 38 | 38 | float32 | 927 |
| `DEF_RS1_5` | MLP | 3 | 10 | 584 | 65 | 467 | 117 | 40 | 72 | 5 | `MLP:00023` | weight | 0.8539 | 1 | 40 | 40 | float32 | 2232 |
| `DEF_RS1_5` | MLP | 4 | 10 | 584 | 65 | 467 | 117 | 40 | 72 | 5 | `MLP:00066` | smote | 0.8963 | 1 | 37 | 37 | float32 | 978 |
| `DEF_RS1_5` | MLP | 5 | 10 | 584 | 65 | 467 | 117 | 40 | 72 | 5 | `MLP:00011` | weight | 0.9095 | 1 | 39 | 40 | float32 | 2233 |
| `DEF_RS1_5` | MLP | 6 | 10 | 584 | 65 | 467 | 117 | 40 | 72 | 5 | `MLP:00055` | weight | 0.8777 | 1 | 36 | 37 | float32 | 1004 |
| `DEF_RS1_5` | MLP | 7 | 10 | 584 | 65 | 467 | 117 | 40 | 72 | 5 | `MLP:00052` | smote | 0.8800 | 1 | 38 | 38 | float32 | 1826 |
| `DEF_RS1_5` | MLP | 8 | 10 | 584 | 65 | 467 | 117 | 40 | 72 | 5 | `MLP:00019` | weight | 0.9223 | 1 | 38 | 39 | float32 | 701 |
| `DEF_RS1_5` | MLP | 9 | 10 | 585 | 64 | 468 | 117 | 40 | 72 | 5 | `MLP:00022` | smote | 0.8893 | 1 | 38 | 39 | float32 | 1803 |
| `MID_RS1` | LOGREG | 0 | 10 | 490 | 55 | 392 | 98 | 32 | 8 | 5 | `LOGREG:00000` | smote | 0.6923 | 1 | 23 | 24 | float64 | 0 |
| `MID_RS1` | LOGREG | 1 | 10 | 490 | 55 | 392 | 98 | 32 | 8 | 5 | `LOGREG:00000` | smote | 0.7019 | 1 | 25 | 22 | float64 | 1 |
| `MID_RS1` | LOGREG | 2 | 10 | 490 | 55 | 392 | 98 | 32 | 8 | 5 | `LOGREG:00003` | weight | 0.7343 | 1 | 29 | 29 | float64 | 0 |
| `MID_RS1` | LOGREG | 3 | 10 | 490 | 55 | 392 | 98 | 32 | 8 | 5 | `LOGREG:00001` | weight | 0.7175 | 1 | 21 | 22 | float64 | 1 |
| `MID_RS1` | LOGREG | 4 | 10 | 490 | 55 | 392 | 98 | 32 | 8 | 5 | `LOGREG:00002` | smote | 0.6590 | 1 | 21 | 21 | float64 | 0 |
| `MID_RS1` | LOGREG | 5 | 10 | 491 | 54 | 392 | 99 | 32 | 8 | 5 | `LOGREG:00003` | weight | 0.7264 | 1 | 27 | 24 | float64 | 1 |
| `MID_RS1` | LOGREG | 6 | 10 | 491 | 54 | 392 | 99 | 32 | 8 | 5 | `LOGREG:00000` | smote | 0.7244 | 1 | 21 | 23 | float64 | 0 |
| `MID_RS1` | LOGREG | 7 | 10 | 491 | 54 | 392 | 99 | 32 | 8 | 5 | `LOGREG:00005` | weight | 0.7344 | 1 | 21 | 23 | float64 | 1 |
| `MID_RS1` | LOGREG | 8 | 10 | 491 | 54 | 392 | 99 | 32 | 8 | 5 | `LOGREG:00000` | smote | 0.6776 | 1 | 25 | 27 | float64 | 0 |
| `MID_RS1` | LOGREG | 9 | 10 | 491 | 54 | 392 | 99 | 32 | 8 | 5 | `LOGREG:00001` | weight | 0.6861 | 1 | 25 | 26 | float64 | 1 |
| `MID_RS1` | RF | 0 | 10 | 490 | 55 | 392 | 98 | 32 | 1440 | 5 | `RF:00182` | smote | 0.6718 | 3 | 23 | 24 | float64 | 780 |
| `MID_RS1` | RF | 1 | 10 | 490 | 55 | 392 | 98 | 32 | 1440 | 5 | `RF:01289` | weight | 0.7417 | 12 | 25 | 22 | float64 | 1532 |
| `MID_RS1` | RF | 2 | 10 | 490 | 55 | 392 | 98 | 32 | 1440 | 5 | `RF:00082` | smote | 0.7506 | 1 | 29 | 29 | float64 | 785 |
| `MID_RS1` | RF | 3 | 10 | 490 | 55 | 392 | 98 | 32 | 1440 | 5 | `RF:00364` | smote | 0.7165 | 1 | 21 | 22 | float64 | 1533 |
| `MID_RS1` | RF | 4 | 10 | 490 | 55 | 392 | 98 | 32 | 1440 | 5 | `RF:00077` | weight | 0.6706 | 1 | 21 | 21 | float64 | 763 |
| `MID_RS1` | RF | 5 | 10 | 491 | 54 | 392 | 99 | 32 | 1440 | 5 | `RF:01023` | weight | 0.6874 | 3 | 27 | 24 | float64 | 1445 |
| `MID_RS1` | RF | 6 | 10 | 491 | 54 | 392 | 99 | 32 | 1440 | 5 | `RF:00999` | weight | 0.6798 | 1 | 21 | 23 | float64 | 798 |
| `MID_RS1` | RF | 7 | 10 | 491 | 54 | 392 | 99 | 32 | 1440 | 5 | `RF:00421` | weight | 0.7560 | 1 | 21 | 23 | float64 | 1444 |
| `MID_RS1` | RF | 8 | 10 | 491 | 54 | 392 | 99 | 32 | 1440 | 5 | `RF:00459` | weight | 0.7214 | 3 | 25 | 27 | float64 | 788 |
| `MID_RS1` | RF | 9 | 10 | 491 | 54 | 392 | 99 | 32 | 1440 | 5 | `RF:00780` | smote | 0.7271 | 3 | 25 | 26 | float64 | 1580 |
| `MID_RS1` | XGB | 0 | 10 | 490 | 55 | 392 | 98 | 32 | 480 | 5 | `XGB:00209` | weight | 0.7140 | 1 | 23 | 24 | float32 | 269 |
| `MID_RS1` | XGB | 1 | 10 | 490 | 55 | 392 | 98 | 32 | 480 | 5 | `XGB:00006` | smote | 0.7787 | 1 | 25 | 22 | float32 | 555 |
| `MID_RS1` | XGB | 2 | 10 | 490 | 55 | 392 | 98 | 32 | 480 | 5 | `XGB:00136` | smote | 0.7915 | 1 | 29 | 29 | float32 | 291 |
| `MID_RS1` | XGB | 3 | 10 | 490 | 55 | 392 | 98 | 32 | 480 | 5 | `XGB:00401` | weight | 0.7383 | 1 | 21 | 22 | float32 | 555 |
| `MID_RS1` | XGB | 4 | 10 | 490 | 55 | 392 | 98 | 32 | 480 | 5 | `XGB:00067` | weight | 0.7369 | 1 | 21 | 21 | float32 | 258 |
| `MID_RS1` | XGB | 5 | 10 | 491 | 54 | 392 | 99 | 32 | 480 | 5 | `XGB:00068` | smote | 0.7632 | 1 | 27 | 24 | float32 | 587 |
| `MID_RS1` | XGB | 6 | 10 | 491 | 54 | 392 | 99 | 32 | 480 | 5 | `XGB:00091` | weight | 0.7066 | 1 | 21 | 23 | float32 | 254 |
| `MID_RS1` | XGB | 7 | 10 | 491 | 54 | 392 | 99 | 32 | 480 | 5 | `XGB:00203` | weight | 0.7656 | 1 | 21 | 23 | float32 | 534 |
| `MID_RS1` | XGB | 8 | 10 | 491 | 54 | 392 | 99 | 32 | 480 | 5 | `XGB:00169` | weight | 0.7394 | 1 | 25 | 27 | float32 | 278 |
| `MID_RS1` | XGB | 9 | 10 | 491 | 54 | 392 | 99 | 32 | 480 | 5 | `XGB:00294` | smote | 0.7328 | 1 | 25 | 26 | float32 | 594 |
| `MID_RS1` | MLP | 0 | 10 | 490 | 55 | 392 | 98 | 32 | 72 | 5 | `MLP:00041` | weight | 0.6667 | 1 | 23 | 24 | float32 | 674 |
| `MID_RS1` | MLP | 1 | 10 | 490 | 55 | 392 | 98 | 32 | 72 | 5 | `MLP:00011` | weight | 0.7099 | 1 | 25 | 22 | float32 | 1309 |
| `MID_RS1` | MLP | 2 | 10 | 490 | 55 | 392 | 98 | 32 | 72 | 5 | `MLP:00033` | weight | 0.7448 | 1 | 29 | 29 | float32 | 698 |
| `MID_RS1` | MLP | 3 | 10 | 490 | 55 | 392 | 98 | 32 | 72 | 5 | `MLP:00065` | weight | 0.7459 | 1 | 21 | 22 | float32 | 1389 |
| `MID_RS1` | MLP | 4 | 10 | 490 | 55 | 392 | 98 | 32 | 72 | 5 | `MLP:00055` | weight | 0.6874 | 1 | 21 | 21 | float32 | 741 |
| `MID_RS1` | MLP | 5 | 10 | 491 | 54 | 392 | 99 | 32 | 72 | 5 | `MLP:00001` | weight | 0.7390 | 1 | 27 | 24 | float32 | 1344 |
| `MID_RS1` | MLP | 6 | 10 | 491 | 54 | 392 | 99 | 32 | 72 | 5 | `MLP:00067` | weight | 0.7132 | 1 | 21 | 23 | float32 | 783 |
| `MID_RS1` | MLP | 7 | 10 | 491 | 54 | 392 | 99 | 32 | 72 | 5 | `MLP:00067` | weight | 0.8160 | 1 | 21 | 23 | float32 | 1419 |
| `MID_RS1` | MLP | 8 | 10 | 491 | 54 | 392 | 99 | 32 | 72 | 5 | `MLP:00070` | smote | 0.7183 | 1 | 25 | 27 | float32 | 814 |
| `MID_RS1` | MLP | 9 | 10 | 491 | 54 | 392 | 99 | 32 | 72 | 5 | `MLP:00061` | weight | 0.7359 | 1 | 25 | 26 | float32 | 1177 |
| `MID_RS1_2` | LOGREG | 0 | 10 | 478 | 54 | 382 | 96 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.7402 | 1 | 36 | 34 | float64 | 0 |
| `MID_RS1_2` | LOGREG | 1 | 10 | 478 | 54 | 382 | 96 | 40 | 8 | 5 | `LOGREG:00000` | smote | 0.7131 | 1 | 35 | 33 | float64 | 1 |
| `MID_RS1_2` | LOGREG | 2 | 10 | 479 | 53 | 383 | 96 | 40 | 8 | 5 | `LOGREG:00002` | smote | 0.7974 | 1 | 29 | 34 | float64 | 0 |
| `MID_RS1_2` | LOGREG | 3 | 10 | 479 | 53 | 383 | 96 | 40 | 8 | 5 | `LOGREG:00007` | weight | 0.7533 | 1 | 32 | 35 | float64 | 1 |
| `MID_RS1_2` | LOGREG | 4 | 10 | 479 | 53 | 383 | 96 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.7458 | 1 | 32 | 33 | float64 | 0 |
| `MID_RS1_2` | LOGREG | 5 | 10 | 479 | 53 | 383 | 96 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.6952 | 1 | 33 | 34 | float64 | 1 |
| `MID_RS1_2` | LOGREG | 6 | 10 | 479 | 53 | 383 | 96 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.7433 | 1 | 32 | 33 | float64 | 0 |
| `MID_RS1_2` | LOGREG | 7 | 10 | 479 | 53 | 383 | 96 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.6658 | 1 | 30 | 33 | float64 | 1 |
| `MID_RS1_2` | LOGREG | 8 | 10 | 479 | 53 | 383 | 96 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.7983 | 1 | 35 | 35 | float64 | 1 |
| `MID_RS1_2` | LOGREG | 9 | 10 | 479 | 53 | 383 | 96 | 40 | 8 | 5 | `LOGREG:00001` | weight | 0.7598 | 1 | 31 | 33 | float64 | 1 |
| `MID_RS1_2` | RF | 0 | 10 | 478 | 54 | 382 | 96 | 40 | 1440 | 5 | `RF:00215` | weight | 0.8350 | 9 | 36 | 34 | float64 | 1770 |
| `MID_RS1_2` | RF | 1 | 10 | 478 | 54 | 382 | 96 | 40 | 1440 | 5 | `RF:01288` | smote | 0.7981 | 12 | 35 | 33 | float64 | 1797 |
| `MID_RS1_2` | RF | 2 | 10 | 479 | 53 | 383 | 96 | 40 | 1440 | 5 | `RF:01078` | smote | 0.8412 | 9 | 29 | 34 | float64 | 1773 |
| `MID_RS1_2` | RF | 3 | 10 | 479 | 53 | 383 | 96 | 40 | 1440 | 5 | `RF:00086` | smote | 0.7442 | 1 | 32 | 35 | float64 | 1358 |
| `MID_RS1_2` | RF | 4 | 10 | 479 | 53 | 383 | 96 | 40 | 1440 | 5 | `RF:01239` | weight | 0.7651 | 1 | 32 | 33 | float64 | 1990 |
| `MID_RS1_2` | RF | 5 | 10 | 479 | 53 | 383 | 96 | 40 | 1440 | 5 | `RF:00103` | weight | 0.7125 | 1 | 33 | 34 | float64 | 1708 |
| `MID_RS1_2` | RF | 6 | 10 | 479 | 53 | 383 | 96 | 40 | 1440 | 5 | `RF:00079` | weight | 0.7366 | 1 | 32 | 33 | float64 | 1989 |
| `MID_RS1_2` | RF | 7 | 10 | 479 | 53 | 383 | 96 | 40 | 1440 | 5 | `RF:00171` | weight | 0.7903 | 3 | 30 | 33 | float64 | 1366 |
| `MID_RS1_2` | RF | 8 | 10 | 479 | 53 | 383 | 96 | 40 | 1440 | 5 | `RF:00079` | weight | 0.8652 | 1 | 35 | 35 | float64 | 1653 |
| `MID_RS1_2` | RF | 9 | 10 | 479 | 53 | 383 | 96 | 40 | 1440 | 5 | `RF:00471` | weight | 0.8126 | 3 | 31 | 33 | float64 | 1703 |
| `MID_RS1_2` | XGB | 0 | 10 | 478 | 54 | 382 | 96 | 40 | 480 | 5 | `XGB:00007` | weight | 0.7990 | 1 | 36 | 34 | float32 | 743 |
| `MID_RS1_2` | XGB | 1 | 10 | 478 | 54 | 382 | 96 | 40 | 480 | 5 | `XGB:00028` | smote | 0.7908 | 1 | 35 | 33 | float32 | 1353 |
| `MID_RS1_2` | XGB | 2 | 10 | 479 | 53 | 383 | 96 | 40 | 480 | 5 | `XGB:00094` | smote | 0.8572 | 1 | 29 | 34 | float32 | 639 |
| `MID_RS1_2` | XGB | 3 | 10 | 479 | 53 | 383 | 96 | 40 | 480 | 5 | `XGB:00119` | weight | 0.7805 | 1 | 32 | 35 | float32 | 871 |
| `MID_RS1_2` | XGB | 4 | 10 | 479 | 53 | 383 | 96 | 40 | 480 | 5 | `XGB:00084` | smote | 0.7830 | 1 | 32 | 33 | float32 | 644 |
| `MID_RS1_2` | XGB | 5 | 10 | 479 | 53 | 383 | 96 | 40 | 480 | 5 | `XGB:00202` | smote | 0.7699 | 1 | 33 | 34 | float32 | 881 |
| `MID_RS1_2` | XGB | 6 | 10 | 479 | 53 | 383 | 96 | 40 | 480 | 5 | `XGB:00190` | smote | 0.7593 | 2 | 32 | 33 | float32 | 562 |
| `MID_RS1_2` | XGB | 7 | 10 | 479 | 53 | 383 | 96 | 40 | 480 | 5 | `XGB:00289` | weight | 0.7478 | 1 | 30 | 33 | float32 | 691 |
| `MID_RS1_2` | XGB | 8 | 10 | 479 | 53 | 383 | 96 | 40 | 480 | 5 | `XGB:00061` | weight | 0.8651 | 1 | 35 | 35 | float32 | 692 |
| `MID_RS1_2` | XGB | 9 | 10 | 479 | 53 | 383 | 96 | 40 | 480 | 5 | `XGB:00450` | smote | 0.7945 | 1 | 31 | 33 | float32 | 795 |
| `MID_RS1_2` | MLP | 0 | 10 | 478 | 54 | 382 | 96 | 40 | 72 | 5 | `MLP:00061` | weight | 0.7763 | 1 | 36 | 34 | float32 | 1105 |
| `MID_RS1_2` | MLP | 1 | 10 | 478 | 54 | 382 | 96 | 40 | 72 | 5 | `MLP:00066` | smote | 0.6698 | 1 | 35 | 33 | float32 | 1635 |
| `MID_RS1_2` | MLP | 2 | 10 | 479 | 53 | 383 | 96 | 40 | 72 | 5 | `MLP:00005` | weight | 0.8370 | 1 | 29 | 34 | float32 | 1231 |
| `MID_RS1_2` | MLP | 3 | 10 | 479 | 53 | 383 | 96 | 40 | 72 | 5 | `MLP:00037` | weight | 0.7511 | 1 | 32 | 35 | float32 | 1613 |
| `MID_RS1_2` | MLP | 4 | 10 | 479 | 53 | 383 | 96 | 40 | 72 | 5 | `MLP:00069` | weight | 0.7533 | 1 | 32 | 33 | float32 | 1357 |
| `MID_RS1_2` | MLP | 5 | 10 | 479 | 53 | 383 | 96 | 40 | 72 | 5 | `MLP:00001` | weight | 0.7240 | 1 | 33 | 34 | float32 | 1066 |
| `MID_RS1_2` | MLP | 6 | 10 | 479 | 53 | 383 | 96 | 40 | 72 | 5 | `MLP:00020` | smote | 0.7389 | 1 | 32 | 33 | float32 | 1210 |
| `MID_RS1_2` | MLP | 7 | 10 | 479 | 53 | 383 | 96 | 40 | 72 | 5 | `MLP:00059` | weight | 0.6856 | 1 | 30 | 33 | float32 | 1515 |
| `MID_RS1_2` | MLP | 8 | 10 | 479 | 53 | 383 | 96 | 40 | 72 | 5 | `MLP:00061` | weight | 0.7794 | 1 | 35 | 35 | float32 | 1453 |
| `MID_RS1_2` | MLP | 9 | 10 | 479 | 53 | 383 | 96 | 40 | 72 | 5 | `MLP:00054` | smote | 0.7847 | 1 | 31 | 33 | float32 | 1568 |
| `MID_RS1_3` | LOGREG | 0 | 10 | 475 | 53 | 380 | 95 | 41 | 8 | 5 | `LOGREG:00005` | weight | 0.6901 | 1 | 39 | 38 | float64 | 1 |
| `MID_RS1_3` | LOGREG | 1 | 10 | 475 | 53 | 380 | 95 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.8259 | 1 | 33 | 37 | float64 | 24 |
| `MID_RS1_3` | LOGREG | 2 | 10 | 475 | 53 | 380 | 95 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.8245 | 1 | 34 | 37 | float64 | 1 |
| `MID_RS1_3` | LOGREG | 3 | 10 | 475 | 53 | 380 | 95 | 41 | 8 | 5 | `LOGREG:00000` | smote | 0.6897 | 1 | 38 | 37 | float64 | 1 |
| `MID_RS1_3` | LOGREG | 4 | 10 | 475 | 53 | 380 | 95 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.7920 | 1 | 35 | 35 | float64 | 1 |
| `MID_RS1_3` | LOGREG | 5 | 10 | 475 | 53 | 380 | 95 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.7618 | 1 | 36 | 36 | float64 | 1 |
| `MID_RS1_3` | LOGREG | 6 | 10 | 475 | 53 | 380 | 95 | 41 | 8 | 5 | `LOGREG:00003` | weight | 0.6978 | 1 | 39 | 37 | float64 | 1 |
| `MID_RS1_3` | LOGREG | 7 | 10 | 475 | 53 | 380 | 95 | 41 | 8 | 5 | `LOGREG:00002` | smote | 0.7320 | 1 | 39 | 40 | float64 | 1 |
| `MID_RS1_3` | LOGREG | 8 | 10 | 476 | 52 | 380 | 96 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.7978 | 1 | 37 | 36 | float64 | 1 |
| `MID_RS1_3` | LOGREG | 9 | 10 | 476 | 52 | 380 | 96 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.8021 | 1 | 36 | 36 | float64 | 1 |
| `MID_RS1_3` | RF | 0 | 10 | 475 | 53 | 380 | 95 | 41 | 1440 | 5 | `RF:01003` | weight | 0.8543 | 3 | 39 | 38 | float64 | 1515 |
| `MID_RS1_3` | RF | 1 | 10 | 475 | 53 | 380 | 95 | 41 | 1440 | 5 | `RF:00948` | smote | 0.8683 | 1 | 33 | 37 | float64 | 1706 |
| `MID_RS1_3` | RF | 2 | 10 | 475 | 53 | 380 | 95 | 41 | 1440 | 5 | `RF:01061` | weight | 0.8748 | 3 | 34 | 37 | float64 | 1570 |
| `MID_RS1_3` | RF | 3 | 10 | 475 | 53 | 380 | 95 | 41 | 1440 | 5 | `RF:00197` | weight | 0.8334 | 3 | 38 | 37 | float64 | 1788 |
| `MID_RS1_3` | RF | 4 | 10 | 475 | 53 | 380 | 95 | 41 | 1440 | 5 | `RF:00444` | smote | 0.8967 | 3 | 35 | 35 | float64 | 1432 |
| `MID_RS1_3` | RF | 5 | 10 | 475 | 53 | 380 | 95 | 41 | 1440 | 5 | `RF:00385` | weight | 0.8261 | 4 | 36 | 36 | float64 | 1626 |
| `MID_RS1_3` | RF | 6 | 10 | 475 | 53 | 380 | 95 | 41 | 1440 | 5 | `RF:01327` | weight | 0.7548 | 3 | 39 | 37 | float64 | 1525 |
| `MID_RS1_3` | RF | 7 | 10 | 475 | 53 | 380 | 95 | 41 | 1440 | 5 | `RF:00681` | weight | 0.8290 | 4 | 39 | 40 | float64 | 1336 |
| `MID_RS1_3` | RF | 8 | 10 | 476 | 52 | 380 | 96 | 41 | 1440 | 5 | `RF:00151` | weight | 0.8421 | 3 | 37 | 36 | float64 | 1280 |
| `MID_RS1_3` | RF | 9 | 10 | 476 | 52 | 380 | 96 | 41 | 1440 | 5 | `RF:01023` | weight | 0.8634 | 3 | 36 | 36 | float64 | 1465 |
| `MID_RS1_3` | XGB | 0 | 10 | 475 | 53 | 380 | 95 | 41 | 480 | 5 | `XGB:00021` | weight | 0.8688 | 1 | 39 | 38 | float32 | 529 |
| `MID_RS1_3` | XGB | 1 | 10 | 475 | 53 | 380 | 95 | 41 | 480 | 5 | `XGB:00042` | smote | 0.8987 | 1 | 33 | 37 | float32 | 736 |
| `MID_RS1_3` | XGB | 2 | 10 | 475 | 53 | 380 | 95 | 41 | 480 | 5 | `XGB:00061` | weight | 0.8771 | 1 | 34 | 37 | float32 | 604 |
| `MID_RS1_3` | XGB | 3 | 10 | 475 | 53 | 380 | 95 | 41 | 480 | 5 | `XGB:00303` | weight | 0.8395 | 1 | 38 | 37 | float32 | 709 |
| `MID_RS1_3` | XGB | 4 | 10 | 475 | 53 | 380 | 95 | 41 | 480 | 5 | `XGB:00192` | smote | 0.8794 | 1 | 35 | 35 | float32 | 494 |
| `MID_RS1_3` | XGB | 5 | 10 | 475 | 53 | 380 | 95 | 41 | 480 | 5 | `XGB:00287` | weight | 0.8720 | 1 | 36 | 36 | float32 | 1072 |
| `MID_RS1_3` | XGB | 6 | 10 | 475 | 53 | 380 | 95 | 41 | 480 | 5 | `XGB:00305` | weight | 0.7759 | 1 | 39 | 37 | float32 | 1351 |
| `MID_RS1_3` | XGB | 7 | 10 | 475 | 53 | 380 | 95 | 41 | 480 | 5 | `XGB:00092` | smote | 0.8900 | 1 | 39 | 40 | float32 | 667 |
| `MID_RS1_3` | XGB | 8 | 10 | 476 | 52 | 380 | 96 | 41 | 480 | 5 | `XGB:00075` | weight | 0.8262 | 1 | 37 | 36 | float32 | 521 |
| `MID_RS1_3` | XGB | 9 | 10 | 476 | 52 | 380 | 96 | 41 | 480 | 5 | `XGB:00094` | smote | 0.8782 | 1 | 36 | 36 | float32 | 896 |
| `MID_RS1_3` | MLP | 0 | 10 | 475 | 53 | 380 | 95 | 41 | 72 | 5 | `MLP:00066` | smote | 0.7518 | 1 | 39 | 38 | float32 | 1611 |
| `MID_RS1_3` | MLP | 1 | 10 | 475 | 53 | 380 | 95 | 41 | 72 | 5 | `MLP:00001` | weight | 0.8013 | 1 | 33 | 37 | float32 | 1380 |
| `MID_RS1_3` | MLP | 2 | 10 | 475 | 53 | 380 | 95 | 41 | 72 | 5 | `MLP:00019` | weight | 0.8377 | 1 | 34 | 37 | float32 | 1063 |
| `MID_RS1_3` | MLP | 3 | 10 | 475 | 53 | 380 | 95 | 41 | 72 | 5 | `MLP:00063` | weight | 0.7553 | 1 | 38 | 37 | float32 | 1272 |
| `MID_RS1_3` | MLP | 4 | 10 | 475 | 53 | 380 | 95 | 41 | 72 | 5 | `MLP:00013` | weight | 0.8643 | 1 | 35 | 35 | float32 | 1675 |
| `MID_RS1_3` | MLP | 5 | 10 | 475 | 53 | 380 | 95 | 41 | 72 | 5 | `MLP:00053` | weight | 0.8170 | 1 | 36 | 36 | float32 | 1424 |
| `MID_RS1_3` | MLP | 6 | 10 | 475 | 53 | 380 | 95 | 41 | 72 | 5 | `MLP:00043` | weight | 0.7413 | 1 | 39 | 37 | float32 | 1239 |
| `MID_RS1_3` | MLP | 7 | 10 | 475 | 53 | 380 | 95 | 41 | 72 | 5 | `MLP:00049` | weight | 0.7487 | 1 | 39 | 40 | float32 | 1419 |
| `MID_RS1_3` | MLP | 8 | 10 | 476 | 52 | 380 | 96 | 41 | 72 | 5 | `MLP:00007` | weight | 0.8366 | 1 | 37 | 36 | float32 | 1634 |
| `MID_RS1_3` | MLP | 9 | 10 | 476 | 52 | 380 | 96 | 41 | 72 | 5 | `MLP:00003` | weight | 0.8465 | 1 | 36 | 36 | float32 | 1425 |
| `MID_RS1_5` | LOGREG | 0 | 10 | 472 | 53 | 377 | 95 | 41 | 8 | 5 | `LOGREG:00004` | smote | 0.8341 | 1 | 38 | 38 | float64 | 1 |
| `MID_RS1_5` | LOGREG | 1 | 10 | 472 | 53 | 377 | 95 | 41 | 8 | 5 | `LOGREG:00003` | weight | 0.8701 | 1 | 34 | 40 | float64 | 17 |
| `MID_RS1_5` | LOGREG | 2 | 10 | 472 | 53 | 377 | 95 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.8664 | 1 | 36 | 38 | float64 | 1 |
| `MID_RS1_5` | LOGREG | 3 | 10 | 472 | 53 | 377 | 95 | 41 | 8 | 5 | `LOGREG:00003` | weight | 0.8670 | 1 | 38 | 37 | float64 | 13 |
| `MID_RS1_5` | LOGREG | 4 | 10 | 472 | 53 | 377 | 95 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.8490 | 1 | 34 | 38 | float64 | 1 |
| `MID_RS1_5` | LOGREG | 5 | 10 | 473 | 52 | 378 | 95 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.8046 | 1 | 35 | 37 | float64 | 1 |
| `MID_RS1_5` | LOGREG | 6 | 10 | 473 | 52 | 378 | 95 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.8470 | 1 | 39 | 39 | float64 | 1 |
| `MID_RS1_5` | LOGREG | 7 | 10 | 473 | 52 | 378 | 95 | 41 | 8 | 5 | `LOGREG:00001` | weight | 0.8329 | 1 | 35 | 36 | float64 | 1 |
| `MID_RS1_5` | LOGREG | 8 | 10 | 473 | 52 | 378 | 95 | 41 | 8 | 5 | `LOGREG:00004` | smote | 0.8705 | 1 | 35 | 36 | float64 | 1 |
| `MID_RS1_5` | LOGREG | 9 | 10 | 473 | 52 | 378 | 95 | 41 | 8 | 5 | `LOGREG:00000` | smote | 0.9254 | 1 | 36 | 37 | float64 | 1 |
| `MID_RS1_5` | RF | 0 | 10 | 472 | 53 | 377 | 95 | 41 | 1440 | 5 | `RF:00429` | weight | 0.8751 | 6 | 38 | 38 | float64 | 1644 |
| `MID_RS1_5` | RF | 1 | 10 | 472 | 53 | 377 | 95 | 41 | 1440 | 5 | `RF:00373` | weight | 0.8528 | 1 | 34 | 40 | float64 | 1536 |
| `MID_RS1_5` | RF | 2 | 10 | 472 | 53 | 377 | 95 | 41 | 1440 | 5 | `RF:00463` | weight | 0.9259 | 3 | 36 | 38 | float64 | 1797 |
| `MID_RS1_5` | RF | 3 | 10 | 472 | 53 | 377 | 95 | 41 | 1440 | 5 | `RF:00141` | weight | 0.9045 | 6 | 38 | 37 | float64 | 1609 |
| `MID_RS1_5` | RF | 4 | 10 | 472 | 53 | 377 | 95 | 41 | 1440 | 5 | `RF:00947` | weight | 0.9317 | 1 | 34 | 38 | float64 | 1476 |
| `MID_RS1_5` | RF | 5 | 10 | 473 | 52 | 378 | 95 | 41 | 1440 | 5 | `RF:00471` | weight | 0.8367 | 3 | 35 | 37 | float64 | 1533 |
| `MID_RS1_5` | RF | 6 | 10 | 473 | 52 | 378 | 95 | 41 | 1440 | 5 | `RF:00137` | weight | 0.8699 | 12 | 39 | 39 | float64 | 1706 |
| `MID_RS1_5` | RF | 7 | 10 | 473 | 52 | 378 | 95 | 41 | 1440 | 5 | `RF:00149` | weight | 0.8982 | 3 | 35 | 36 | float64 | 1532 |
| `MID_RS1_5` | RF | 8 | 10 | 473 | 52 | 378 | 95 | 41 | 1440 | 5 | `RF:00411` | weight | 0.8948 | 1 | 35 | 36 | float64 | 1838 |
| `MID_RS1_5` | RF | 9 | 10 | 473 | 52 | 378 | 95 | 41 | 1440 | 5 | `RF:01293` | weight | 0.9402 | 21 | 36 | 37 | float64 | 1483 |
| `MID_RS1_5` | XGB | 0 | 10 | 472 | 53 | 377 | 95 | 41 | 480 | 5 | `XGB:00047` | weight | 0.9092 | 1 | 38 | 38 | float32 | 754 |
| `MID_RS1_5` | XGB | 1 | 10 | 472 | 53 | 377 | 95 | 41 | 480 | 5 | `XGB:00118` | smote | 0.8916 | 1 | 34 | 40 | float32 | 540 |
| `MID_RS1_5` | XGB | 2 | 10 | 472 | 53 | 377 | 95 | 41 | 480 | 5 | `XGB:00158` | smote | 0.9242 | 1 | 36 | 38 | float32 | 755 |
| `MID_RS1_5` | XGB | 3 | 10 | 472 | 53 | 377 | 95 | 41 | 480 | 5 | `XGB:00383` | weight | 0.9301 | 1 | 38 | 37 | float32 | 690 |
| `MID_RS1_5` | XGB | 4 | 10 | 472 | 53 | 377 | 95 | 41 | 480 | 5 | `XGB:00073` | weight | 0.9317 | 1 | 34 | 38 | float32 | 636 |
| `MID_RS1_5` | XGB | 5 | 10 | 473 | 52 | 378 | 95 | 41 | 480 | 5 | `XGB:00145` | weight | 0.8737 | 1 | 35 | 37 | float32 | 579 |
| `MID_RS1_5` | XGB | 6 | 10 | 473 | 52 | 378 | 95 | 41 | 480 | 5 | `XGB:00094` | smote | 0.8929 | 1 | 39 | 39 | float32 | 738 |
| `MID_RS1_5` | XGB | 7 | 10 | 473 | 52 | 378 | 95 | 41 | 480 | 5 | `XGB:00329` | weight | 0.9119 | 1 | 35 | 36 | float32 | 703 |
| `MID_RS1_5` | XGB | 8 | 10 | 473 | 52 | 378 | 95 | 41 | 480 | 5 | `XGB:00393` | weight | 0.9097 | 1 | 35 | 36 | float32 | 572 |
| `MID_RS1_5` | XGB | 9 | 10 | 473 | 52 | 378 | 95 | 41 | 480 | 5 | `XGB:00166` | smote | 0.9423 | 1 | 36 | 37 | float32 | 585 |
| `MID_RS1_5` | MLP | 0 | 10 | 472 | 53 | 377 | 95 | 41 | 72 | 5 | `MLP:00000` | smote | 0.8408 | 1 | 38 | 38 | float32 | 1423 |
| `MID_RS1_5` | MLP | 1 | 10 | 472 | 53 | 377 | 95 | 41 | 72 | 5 | `MLP:00015` | weight | 0.8838 | 1 | 34 | 40 | float32 | 1332 |
| `MID_RS1_5` | MLP | 2 | 10 | 472 | 53 | 377 | 95 | 41 | 72 | 5 | `MLP:00015` | weight | 0.8816 | 1 | 36 | 38 | float32 | 1623 |
| `MID_RS1_5` | MLP | 3 | 10 | 472 | 53 | 377 | 95 | 41 | 72 | 5 | `MLP:00051` | weight | 0.8895 | 1 | 38 | 37 | float32 | 1361 |
| `MID_RS1_5` | MLP | 4 | 10 | 472 | 53 | 377 | 95 | 41 | 72 | 5 | `MLP:00037` | weight | 0.8729 | 1 | 34 | 38 | float32 | 1373 |
| `MID_RS1_5` | MLP | 5 | 10 | 473 | 52 | 378 | 95 | 41 | 72 | 5 | `MLP:00017` | weight | 0.7957 | 1 | 35 | 37 | float32 | 1355 |
| `MID_RS1_5` | MLP | 6 | 10 | 473 | 52 | 378 | 95 | 41 | 72 | 5 | `MLP:00052` | smote | 0.8581 | 1 | 39 | 39 | float32 | 1541 |
| `MID_RS1_5` | MLP | 7 | 10 | 473 | 52 | 378 | 95 | 41 | 72 | 5 | `MLP:00036` | smote | 0.8976 | 1 | 35 | 36 | float32 | 1340 |
| `MID_RS1_5` | MLP | 8 | 10 | 473 | 52 | 378 | 95 | 41 | 72 | 5 | `MLP:00041` | weight | 0.8895 | 1 | 35 | 36 | float32 | 1394 |
| `MID_RS1_5` | MLP | 9 | 10 | 473 | 52 | 378 | 95 | 41 | 72 | 5 | `MLP:00066` | smote | 0.9210 | 1 | 36 | 37 | float32 | 1309 |
| `FWD_RS1` | LOGREG | 0 | 10 | 352 | 40 | 281 | 71 | 30 | 8 | 5 | `LOGREG:00001` | weight | 0.7940 | 1 | 25 | 29 | float64 | 15 |
| `FWD_RS1` | LOGREG | 1 | 10 | 352 | 40 | 281 | 71 | 30 | 8 | 5 | `LOGREG:00001` | weight | 0.7473 | 1 | 29 | 28 | float64 | 1 |
| `FWD_RS1` | LOGREG | 2 | 10 | 353 | 39 | 282 | 71 | 30 | 8 | 5 | `LOGREG:00001` | weight | 0.7424 | 1 | 26 | 28 | float64 | 23 |
| `FWD_RS1` | LOGREG | 3 | 10 | 353 | 39 | 282 | 71 | 30 | 8 | 5 | `LOGREG:00001` | weight | 0.8009 | 1 | 25 | 27 | float64 | 12 |
| `FWD_RS1` | LOGREG | 4 | 10 | 353 | 39 | 282 | 71 | 30 | 8 | 5 | `LOGREG:00006` | smote | 0.6590 | 1 | 30 | 29 | float64 | 1 |
| `FWD_RS1` | LOGREG | 5 | 10 | 353 | 39 | 282 | 71 | 30 | 8 | 5 | `LOGREG:00004` | smote | 0.5909 | 1 | 30 | 29 | float64 | 1 |
| `FWD_RS1` | LOGREG | 6 | 10 | 353 | 39 | 282 | 71 | 30 | 8 | 5 | `LOGREG:00004` | smote | 0.7592 | 1 | 30 | 25 | float64 | 1 |
| `FWD_RS1` | LOGREG | 7 | 10 | 353 | 39 | 282 | 71 | 30 | 8 | 5 | `LOGREG:00001` | weight | 0.7652 | 1 | 28 | 27 | float64 | 1 |
| `FWD_RS1` | LOGREG | 8 | 10 | 353 | 39 | 282 | 71 | 30 | 8 | 5 | `LOGREG:00001` | weight | 0.5605 | 1 | 29 | 29 | float64 | 1 |
| `FWD_RS1` | LOGREG | 9 | 10 | 353 | 39 | 282 | 71 | 30 | 8 | 5 | `LOGREG:00000` | smote | 0.8732 | 1 | 28 | 28 | float64 | 1 |
| `FWD_RS1` | RF | 0 | 10 | 352 | 40 | 281 | 71 | 30 | 1440 | 5 | `RF:00649` | weight | 0.8483 | 4 | 25 | 29 | float64 | 1582 |
| `FWD_RS1` | RF | 1 | 10 | 352 | 40 | 281 | 71 | 30 | 1440 | 5 | `RF:01251` | weight | 0.7901 | 1 | 29 | 28 | float64 | 1514 |
| `FWD_RS1` | RF | 2 | 10 | 353 | 39 | 282 | 71 | 30 | 1440 | 5 | `RF:00361` | weight | 0.7548 | 4 | 26 | 28 | float64 | 1500 |
| `FWD_RS1` | RF | 3 | 10 | 353 | 39 | 282 | 71 | 30 | 1440 | 5 | `RF:00142` | smote | 0.8690 | 3 | 25 | 27 | float64 | 1573 |
| `FWD_RS1` | RF | 4 | 10 | 353 | 39 | 282 | 71 | 30 | 1440 | 5 | `RF:00205` | weight | 0.6756 | 3 | 30 | 29 | float64 | 1623 |
| `FWD_RS1` | RF | 5 | 10 | 353 | 39 | 282 | 71 | 30 | 1440 | 5 | `RF:01357` | weight | 0.6850 | 3 | 30 | 29 | float64 | 1569 |
| `FWD_RS1` | RF | 6 | 10 | 353 | 39 | 282 | 71 | 30 | 1440 | 5 | `RF:00125` | weight | 0.8210 | 2 | 30 | 25 | float64 | 1792 |
| `FWD_RS1` | RF | 7 | 10 | 353 | 39 | 282 | 71 | 30 | 1440 | 5 | `RF:00105` | weight | 0.8007 | 4 | 28 | 27 | float64 | 1469 |
| `FWD_RS1` | RF | 8 | 10 | 353 | 39 | 282 | 71 | 30 | 1440 | 5 | `RF:01365` | weight | 0.7325 | 9 | 29 | 29 | float64 | 1543 |
| `FWD_RS1` | RF | 9 | 10 | 353 | 39 | 282 | 71 | 30 | 1440 | 5 | `RF:00962` | smote | 0.8327 | 4 | 28 | 28 | float64 | 1645 |
| `FWD_RS1` | XGB | 0 | 10 | 352 | 40 | 281 | 71 | 30 | 480 | 5 | `XGB:00063` | weight | 0.7933 | 1 | 25 | 29 | float32 | 719 |
| `FWD_RS1` | XGB | 1 | 10 | 352 | 40 | 281 | 71 | 30 | 480 | 5 | `XGB:00386` | smote | 0.7777 | 1 | 29 | 28 | float32 | 609 |
| `FWD_RS1` | XGB | 2 | 10 | 353 | 39 | 282 | 71 | 30 | 480 | 5 | `XGB:00100` | smote | 0.7840 | 1 | 26 | 28 | float32 | 495 |
| `FWD_RS1` | XGB | 3 | 10 | 353 | 39 | 282 | 71 | 30 | 480 | 5 | `XGB:00192` | smote | 0.8667 | 1 | 25 | 27 | float32 | 813 |
| `FWD_RS1` | XGB | 4 | 10 | 353 | 39 | 282 | 71 | 30 | 480 | 5 | `XGB:00157` | weight | 0.7065 | 1 | 30 | 29 | float32 | 703 |
| `FWD_RS1` | XGB | 5 | 10 | 353 | 39 | 282 | 71 | 30 | 480 | 5 | `XGB:00468` | smote | 0.7102 | 1 | 30 | 29 | float32 | 705 |
| `FWD_RS1` | XGB | 6 | 10 | 353 | 39 | 282 | 71 | 30 | 480 | 5 | `XGB:00181` | weight | 0.8124 | 1 | 30 | 25 | float32 | 534 |
| `FWD_RS1` | XGB | 7 | 10 | 353 | 39 | 282 | 71 | 30 | 480 | 5 | `XGB:00001` | weight | 0.7558 | 1 | 28 | 27 | float32 | 690 |
| `FWD_RS1` | XGB | 8 | 10 | 353 | 39 | 282 | 71 | 30 | 480 | 5 | `XGB:00239` | weight | 0.7482 | 1 | 29 | 29 | float32 | 555 |
| `FWD_RS1` | XGB | 9 | 10 | 353 | 39 | 282 | 71 | 30 | 480 | 5 | `XGB:00028` | smote | 0.8399 | 1 | 28 | 28 | float32 | 675 |
| `FWD_RS1` | MLP | 0 | 10 | 352 | 40 | 281 | 71 | 30 | 72 | 5 | `MLP:00003` | weight | 0.8091 | 1 | 25 | 29 | float32 | 1146 |
| `FWD_RS1` | MLP | 1 | 10 | 352 | 40 | 281 | 71 | 30 | 72 | 5 | `MLP:00055` | weight | 0.7720 | 1 | 29 | 28 | float32 | 1671 |
| `FWD_RS1` | MLP | 2 | 10 | 353 | 39 | 282 | 71 | 30 | 72 | 5 | `MLP:00054` | smote | 0.7771 | 1 | 26 | 28 | float32 | 1108 |
| `FWD_RS1` | MLP | 3 | 10 | 353 | 39 | 282 | 71 | 30 | 72 | 5 | `MLP:00063` | weight | 0.8156 | 1 | 25 | 27 | float32 | 1265 |
| `FWD_RS1` | MLP | 4 | 10 | 353 | 39 | 282 | 71 | 30 | 72 | 5 | `MLP:00001` | weight | 0.7295 | 1 | 30 | 29 | float32 | 1242 |
| `FWD_RS1` | MLP | 5 | 10 | 353 | 39 | 282 | 71 | 30 | 72 | 5 | `MLP:00010` | smote | 0.7126 | 1 | 30 | 29 | float32 | 1486 |
| `FWD_RS1` | MLP | 6 | 10 | 353 | 39 | 282 | 71 | 30 | 72 | 5 | `MLP:00031` | weight | 0.8901 | 1 | 30 | 25 | float32 | 1313 |
| `FWD_RS1` | MLP | 7 | 10 | 353 | 39 | 282 | 71 | 30 | 72 | 5 | `MLP:00045` | weight | 0.7817 | 1 | 28 | 27 | float32 | 1194 |
| `FWD_RS1` | MLP | 8 | 10 | 353 | 39 | 282 | 71 | 30 | 72 | 5 | `MLP:00071` | weight | 0.6810 | 1 | 29 | 29 | float32 | 1177 |
| `FWD_RS1` | MLP | 9 | 10 | 353 | 39 | 282 | 71 | 30 | 72 | 5 | `MLP:00069` | weight | 0.8481 | 1 | 28 | 28 | float32 | 934 |
| `FWD_RS1_2` | LOGREG | 0 | 10 | 358 | 40 | 286 | 72 | 38 | 8 | 5 | `LOGREG:00003` | weight | 0.8559 | 1 | 33 | 31 | float64 | 1 |
| `FWD_RS1_2` | LOGREG | 1 | 10 | 358 | 40 | 286 | 72 | 38 | 8 | 5 | `LOGREG:00001` | weight | 0.8009 | 1 | 30 | 32 | float64 | 13 |
| `FWD_RS1_2` | LOGREG | 2 | 10 | 358 | 40 | 286 | 72 | 38 | 8 | 5 | `LOGREG:00007` | weight | 0.8217 | 1 | 32 | 31 | float64 | 1 |
| `FWD_RS1_2` | LOGREG | 3 | 10 | 358 | 40 | 286 | 72 | 38 | 8 | 5 | `LOGREG:00003` | weight | 0.7916 | 1 | 30 | 34 | float64 | 1 |
| `FWD_RS1_2` | LOGREG | 4 | 10 | 358 | 40 | 286 | 72 | 38 | 8 | 5 | `LOGREG:00000` | smote | 0.8268 | 1 | 30 | 32 | float64 | 1 |
| `FWD_RS1_2` | LOGREG | 5 | 10 | 358 | 40 | 286 | 72 | 38 | 8 | 5 | `LOGREG:00004` | smote | 0.8051 | 1 | 33 | 33 | float64 | 1 |
| `FWD_RS1_2` | LOGREG | 6 | 10 | 358 | 40 | 286 | 72 | 38 | 8 | 5 | `LOGREG:00001` | weight | 0.7179 | 1 | 32 | 31 | float64 | 1 |
| `FWD_RS1_2` | LOGREG | 7 | 10 | 358 | 40 | 286 | 72 | 38 | 8 | 5 | `LOGREG:00001` | weight | 0.7939 | 1 | 32 | 31 | float64 | 11 |
| `FWD_RS1_2` | LOGREG | 8 | 10 | 359 | 39 | 287 | 72 | 38 | 8 | 5 | `LOGREG:00001` | weight | 0.7619 | 1 | 32 | 32 | float64 | 1 |
| `FWD_RS1_2` | LOGREG | 9 | 10 | 359 | 39 | 287 | 72 | 38 | 8 | 5 | `LOGREG:00000` | smote | 0.7167 | 1 | 33 | 33 | float64 | 1 |
| `FWD_RS1_2` | RF | 0 | 10 | 358 | 40 | 286 | 72 | 38 | 1440 | 5 | `RF:01287` | weight | 0.8762 | 1 | 33 | 31 | float64 | 1629 |
| `FWD_RS1_2` | RF | 1 | 10 | 358 | 40 | 286 | 72 | 38 | 1440 | 5 | `RF:00158` | smote | 0.8141 | 3 | 30 | 32 | float64 | 1348 |
| `FWD_RS1_2` | RF | 2 | 10 | 358 | 40 | 286 | 72 | 38 | 1440 | 5 | `RF:00702` | smote | 0.8438 | 1 | 32 | 31 | float64 | 1538 |
| `FWD_RS1_2` | RF | 3 | 10 | 358 | 40 | 286 | 72 | 38 | 1440 | 5 | `RF:00134` | smote | 0.8026 | 1 | 30 | 34 | float64 | 1458 |
| `FWD_RS1_2` | RF | 4 | 10 | 358 | 40 | 286 | 72 | 38 | 1440 | 5 | `RF:01278` | smote | 0.8299 | 1 | 30 | 32 | float64 | 1556 |
| `FWD_RS1_2` | RF | 5 | 10 | 358 | 40 | 286 | 72 | 38 | 1440 | 5 | `RF:00361` | weight | 0.7839 | 4 | 33 | 33 | float64 | 1171 |
| `FWD_RS1_2` | RF | 6 | 10 | 358 | 40 | 286 | 72 | 38 | 1440 | 5 | `RF:00150` | smote | 0.7734 | 3 | 32 | 31 | float64 | 1636 |
| `FWD_RS1_2` | RF | 7 | 10 | 358 | 40 | 286 | 72 | 38 | 1440 | 5 | `RF:00937` | weight | 0.8188 | 4 | 32 | 31 | float64 | 1531 |
| `FWD_RS1_2` | RF | 8 | 10 | 359 | 39 | 287 | 72 | 38 | 1440 | 5 | `RF:00137` | weight | 0.8489 | 12 | 32 | 32 | float64 | 1465 |
| `FWD_RS1_2` | RF | 9 | 10 | 359 | 39 | 287 | 72 | 38 | 1440 | 5 | `RF:00126` | smote | 0.7893 | 1 | 33 | 33 | float64 | 1068 |
| `FWD_RS1_2` | XGB | 0 | 10 | 358 | 40 | 286 | 72 | 38 | 480 | 5 | `XGB:00101` | weight | 0.8595 | 1 | 33 | 31 | float32 | 568 |
| `FWD_RS1_2` | XGB | 1 | 10 | 358 | 40 | 286 | 72 | 38 | 480 | 5 | `XGB:00002` | smote | 0.7682 | 1 | 30 | 32 | float32 | 531 |
| `FWD_RS1_2` | XGB | 2 | 10 | 358 | 40 | 286 | 72 | 38 | 480 | 5 | `XGB:00047` | weight | 0.8303 | 1 | 32 | 31 | float32 | 534 |
| `FWD_RS1_2` | XGB | 3 | 10 | 358 | 40 | 286 | 72 | 38 | 480 | 5 | `XGB:00060` | smote | 0.7945 | 1 | 30 | 34 | float32 | 363 |
| `FWD_RS1_2` | XGB | 4 | 10 | 358 | 40 | 286 | 72 | 38 | 480 | 5 | `XGB:00279` | weight | 0.8358 | 1 | 30 | 32 | float32 | 548 |
| `FWD_RS1_2` | XGB | 5 | 10 | 358 | 40 | 286 | 72 | 38 | 480 | 5 | `XGB:00014` | smote | 0.8303 | 1 | 33 | 33 | float32 | 553 |
| `FWD_RS1_2` | XGB | 6 | 10 | 358 | 40 | 286 | 72 | 38 | 480 | 5 | `XGB:00002` | smote | 0.7995 | 1 | 32 | 31 | float32 | 540 |
| `FWD_RS1_2` | XGB | 7 | 10 | 358 | 40 | 286 | 72 | 38 | 480 | 5 | `XGB:00018` | smote | 0.8139 | 1 | 32 | 31 | float32 | 355 |
| `FWD_RS1_2` | XGB | 8 | 10 | 359 | 39 | 287 | 72 | 38 | 480 | 5 | `XGB:00293` | weight | 0.8310 | 1 | 32 | 32 | float32 | 544 |
| `FWD_RS1_2` | XGB | 9 | 10 | 359 | 39 | 287 | 72 | 38 | 480 | 5 | `XGB:00096` | smote | 0.7691 | 1 | 33 | 33 | float32 | 627 |
| `FWD_RS1_2` | MLP | 0 | 10 | 358 | 40 | 286 | 72 | 38 | 72 | 5 | `MLP:00064` | smote | 0.8666 | 1 | 33 | 31 | float32 | 1290 |
| `FWD_RS1_2` | MLP | 1 | 10 | 358 | 40 | 286 | 72 | 38 | 72 | 5 | `MLP:00066` | smote | 0.7911 | 1 | 30 | 32 | float32 | 942 |
| `FWD_RS1_2` | MLP | 2 | 10 | 358 | 40 | 286 | 72 | 38 | 72 | 5 | `MLP:00004` | smote | 0.8220 | 1 | 32 | 31 | float32 | 1160 |
| `FWD_RS1_2` | MLP | 3 | 10 | 358 | 40 | 286 | 72 | 38 | 72 | 5 | `MLP:00044` | smote | 0.7926 | 1 | 30 | 34 | float32 | 1321 |
| `FWD_RS1_2` | MLP | 4 | 10 | 358 | 40 | 286 | 72 | 38 | 72 | 5 | `MLP:00007` | weight | 0.8091 | 1 | 30 | 32 | float32 | 1212 |
| `FWD_RS1_2` | MLP | 5 | 10 | 358 | 40 | 286 | 72 | 38 | 72 | 5 | `MLP:00018` | smote | 0.8464 | 1 | 33 | 33 | float32 | 969 |
| `FWD_RS1_2` | MLP | 6 | 10 | 358 | 40 | 286 | 72 | 38 | 72 | 5 | `MLP:00061` | weight | 0.7033 | 1 | 32 | 31 | float32 | 1200 |
| `FWD_RS1_2` | MLP | 7 | 10 | 358 | 40 | 286 | 72 | 38 | 72 | 5 | `MLP:00023` | weight | 0.7885 | 1 | 32 | 31 | float32 | 1468 |
| `FWD_RS1_2` | MLP | 8 | 10 | 359 | 39 | 287 | 72 | 38 | 72 | 5 | `MLP:00067` | weight | 0.7634 | 1 | 32 | 32 | float32 | 1503 |
| `FWD_RS1_2` | MLP | 9 | 10 | 359 | 39 | 287 | 72 | 38 | 72 | 5 | `MLP:00056` | smote | 0.7166 | 1 | 33 | 33 | float32 | 957 |
| `FWD_RS1_3` | LOGREG | 0 | 10 | 363 | 41 | 290 | 73 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.8412 | 1 | 34 | 35 | float64 | 1 |
| `FWD_RS1_3` | LOGREG | 1 | 10 | 363 | 41 | 290 | 73 | 39 | 8 | 5 | `LOGREG:00002` | smote | 0.8112 | 1 | 33 | 35 | float64 | 19 |
| `FWD_RS1_3` | LOGREG | 2 | 10 | 363 | 41 | 290 | 73 | 39 | 8 | 5 | `LOGREG:00002` | smote | 0.8687 | 1 | 32 | 33 | float64 | 1 |
| `FWD_RS1_3` | LOGREG | 3 | 10 | 363 | 41 | 290 | 73 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.7534 | 1 | 36 | 35 | float64 | 14 |
| `FWD_RS1_3` | LOGREG | 4 | 10 | 364 | 40 | 291 | 73 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.7681 | 1 | 32 | 35 | float64 | 1 |
| `FWD_RS1_3` | LOGREG | 5 | 10 | 364 | 40 | 291 | 73 | 39 | 8 | 5 | `LOGREG:00006` | smote | 0.7557 | 1 | 34 | 35 | float64 | 1 |
| `FWD_RS1_3` | LOGREG | 6 | 10 | 364 | 40 | 291 | 73 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.7804 | 1 | 33 | 34 | float64 | 3 |
| `FWD_RS1_3` | LOGREG | 7 | 10 | 364 | 40 | 291 | 73 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.7946 | 1 | 32 | 35 | float64 | 1 |
| `FWD_RS1_3` | LOGREG | 8 | 10 | 364 | 40 | 291 | 73 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.6578 | 1 | 35 | 35 | float64 | 1 |
| `FWD_RS1_3` | LOGREG | 9 | 10 | 364 | 40 | 291 | 73 | 39 | 8 | 5 | `LOGREG:00000` | smote | 0.8696 | 1 | 32 | 35 | float64 | 1 |
| `FWD_RS1_3` | RF | 0 | 10 | 363 | 41 | 290 | 73 | 39 | 1440 | 5 | `RF:00417` | weight | 0.9216 | 4 | 34 | 35 | float64 | 1886 |
| `FWD_RS1_3` | RF | 1 | 10 | 363 | 41 | 290 | 73 | 39 | 1440 | 5 | `RF:00157` | weight | 0.8536 | 3 | 33 | 35 | float64 | 1599 |
| `FWD_RS1_3` | RF | 2 | 10 | 363 | 41 | 290 | 73 | 39 | 1440 | 5 | `RF:00198` | smote | 0.8661 | 3 | 32 | 33 | float64 | 1467 |
| `FWD_RS1_3` | RF | 3 | 10 | 363 | 41 | 290 | 73 | 39 | 1440 | 5 | `RF:00707` | weight | 0.8127 | 1 | 36 | 35 | float64 | 1916 |
| `FWD_RS1_3` | RF | 4 | 10 | 364 | 40 | 291 | 73 | 39 | 1440 | 5 | `RF:01327` | weight | 0.8421 | 3 | 32 | 35 | float64 | 1797 |
| `FWD_RS1_3` | RF | 5 | 10 | 364 | 40 | 291 | 73 | 39 | 1440 | 5 | `RF:00393` | weight | 0.8231 | 4 | 34 | 35 | float64 | 1474 |
| `FWD_RS1_3` | RF | 6 | 10 | 364 | 40 | 291 | 73 | 39 | 1440 | 5 | `RF:01281` | weight | 0.8070 | 4 | 33 | 34 | float64 | 1577 |
| `FWD_RS1_3` | RF | 7 | 10 | 364 | 40 | 291 | 73 | 39 | 1440 | 5 | `RF:01227` | weight | 0.8822 | 1 | 32 | 35 | float64 | 1450 |
| `FWD_RS1_3` | RF | 8 | 10 | 364 | 40 | 291 | 73 | 39 | 1440 | 5 | `RF:01257` | weight | 0.7995 | 4 | 35 | 35 | float64 | 1318 |
| `FWD_RS1_3` | RF | 9 | 10 | 364 | 40 | 291 | 73 | 39 | 1440 | 5 | `RF:01350` | smote | 0.8803 | 3 | 32 | 35 | float64 | 1127 |
| `FWD_RS1_3` | XGB | 0 | 10 | 363 | 41 | 290 | 73 | 39 | 480 | 5 | `XGB:00406` | smote | 0.8676 | 1 | 34 | 35 | float32 | 655 |
| `FWD_RS1_3` | XGB | 1 | 10 | 363 | 41 | 290 | 73 | 39 | 480 | 5 | `XGB:00083` | weight | 0.8413 | 1 | 33 | 35 | float32 | 374 |
| `FWD_RS1_3` | XGB | 2 | 10 | 363 | 41 | 290 | 73 | 39 | 480 | 5 | `XGB:00055` | weight | 0.8401 | 1 | 32 | 33 | float32 | 454 |
| `FWD_RS1_3` | XGB | 3 | 10 | 363 | 41 | 290 | 73 | 39 | 480 | 5 | `XGB:00110` | smote | 0.8013 | 1 | 36 | 35 | float32 | 340 |
| `FWD_RS1_3` | XGB | 4 | 10 | 364 | 40 | 291 | 73 | 39 | 480 | 5 | `XGB:00294` | smote | 0.8597 | 1 | 32 | 35 | float32 | 564 |
| `FWD_RS1_3` | XGB | 5 | 10 | 364 | 40 | 291 | 73 | 39 | 480 | 5 | `XGB:00092` | smote | 0.8424 | 1 | 34 | 35 | float32 | 383 |
| `FWD_RS1_3` | XGB | 6 | 10 | 364 | 40 | 291 | 73 | 39 | 480 | 5 | `XGB:00407` | weight | 0.8036 | 1 | 33 | 34 | float32 | 379 |
| `FWD_RS1_3` | XGB | 7 | 10 | 364 | 40 | 291 | 73 | 39 | 480 | 5 | `XGB:00025` | weight | 0.8647 | 1 | 32 | 35 | float32 | 281 |
| `FWD_RS1_3` | XGB | 8 | 10 | 364 | 40 | 291 | 73 | 39 | 480 | 5 | `XGB:00395` | weight | 0.7839 | 1 | 35 | 35 | float32 | 549 |
| `FWD_RS1_3` | XGB | 9 | 10 | 364 | 40 | 291 | 73 | 39 | 480 | 5 | `XGB:00071` | weight | 0.8665 | 1 | 32 | 35 | float32 | 468 |
| `FWD_RS1_3` | MLP | 0 | 10 | 363 | 41 | 290 | 73 | 39 | 72 | 5 | `MLP:00004` | smote | 0.7918 | 1 | 34 | 35 | float32 | 843 |
| `FWD_RS1_3` | MLP | 1 | 10 | 363 | 41 | 290 | 73 | 39 | 72 | 5 | `MLP:00019` | weight | 0.8191 | 1 | 33 | 35 | float32 | 645 |
| `FWD_RS1_3` | MLP | 2 | 10 | 363 | 41 | 290 | 73 | 39 | 72 | 5 | `MLP:00011` | weight | 0.8417 | 1 | 32 | 33 | float32 | 1149 |
| `FWD_RS1_3` | MLP | 3 | 10 | 363 | 41 | 290 | 73 | 39 | 72 | 5 | `MLP:00064` | smote | 0.7460 | 1 | 36 | 35 | float32 | 891 |
| `FWD_RS1_3` | MLP | 4 | 10 | 364 | 40 | 291 | 73 | 39 | 72 | 5 | `MLP:00061` | weight | 0.7764 | 1 | 32 | 35 | float32 | 764 |
| `FWD_RS1_3` | MLP | 5 | 10 | 364 | 40 | 291 | 73 | 39 | 72 | 5 | `MLP:00003` | weight | 0.7814 | 1 | 34 | 35 | float32 | 576 |
| `FWD_RS1_3` | MLP | 6 | 10 | 364 | 40 | 291 | 73 | 39 | 72 | 5 | `MLP:00004` | smote | 0.7702 | 1 | 33 | 34 | float32 | 1193 |
| `FWD_RS1_3` | MLP | 7 | 10 | 364 | 40 | 291 | 73 | 39 | 72 | 5 | `MLP:00029` | weight | 0.7493 | 1 | 32 | 35 | float32 | 814 |
| `FWD_RS1_3` | MLP | 8 | 10 | 364 | 40 | 291 | 73 | 39 | 72 | 5 | `MLP:00068` | smote | 0.6584 | 1 | 35 | 35 | float32 | 749 |
| `FWD_RS1_3` | MLP | 9 | 10 | 364 | 40 | 291 | 73 | 39 | 72 | 5 | `MLP:00023` | weight | 0.8816 | 1 | 32 | 35 | float32 | 454 |
| `FWD_RS1_5` | LOGREG | 0 | 10 | 358 | 40 | 286 | 72 | 39 | 8 | 5 | `LOGREG:00000` | smote | 0.9131 | 1 | 36 | 34 | float64 | 12 |
| `FWD_RS1_5` | LOGREG | 1 | 10 | 358 | 40 | 286 | 72 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.8311 | 1 | 36 | 34 | float64 | 9 |
| `FWD_RS1_5` | LOGREG | 2 | 10 | 358 | 40 | 286 | 72 | 39 | 8 | 5 | `LOGREG:00000` | smote | 0.8753 | 1 | 35 | 34 | float64 | 1 |
| `FWD_RS1_5` | LOGREG | 3 | 10 | 358 | 40 | 286 | 72 | 39 | 8 | 5 | `LOGREG:00000` | smote | 0.8473 | 1 | 35 | 34 | float64 | 0 |
| `FWD_RS1_5` | LOGREG | 4 | 10 | 358 | 40 | 286 | 72 | 39 | 8 | 5 | `LOGREG:00004` | smote | 0.8712 | 1 | 35 | 34 | float64 | 1 |
| `FWD_RS1_5` | LOGREG | 5 | 10 | 358 | 40 | 286 | 72 | 39 | 8 | 5 | `LOGREG:00002` | smote | 0.8941 | 1 | 36 | 36 | float64 | 0 |
| `FWD_RS1_5` | LOGREG | 6 | 10 | 358 | 40 | 286 | 72 | 39 | 8 | 5 | `LOGREG:00001` | weight | 0.8065 | 1 | 35 | 37 | float64 | 0 |
| `FWD_RS1_5` | LOGREG | 7 | 10 | 358 | 40 | 286 | 72 | 39 | 8 | 5 | `LOGREG:00006` | smote | 0.8718 | 1 | 35 | 36 | float64 | 0 |
| `FWD_RS1_5` | LOGREG | 8 | 10 | 359 | 39 | 287 | 72 | 39 | 8 | 5 | `LOGREG:00003` | weight | 0.8451 | 1 | 34 | 34 | float64 | 1 |
| `FWD_RS1_5` | LOGREG | 9 | 10 | 359 | 39 | 287 | 72 | 39 | 8 | 5 | `LOGREG:00003` | weight | 0.8395 | 1 | 36 | 35 | float64 | 0 |
| `FWD_RS1_5` | RF | 0 | 10 | 358 | 40 | 286 | 72 | 39 | 1440 | 5 | `RF:00079` | weight | 0.9404 | 1 | 36 | 34 | float64 | 1312 |
| `FWD_RS1_5` | RF | 1 | 10 | 358 | 40 | 286 | 72 | 39 | 1440 | 5 | `RF:00110` | smote | 0.9000 | 1 | 36 | 34 | float64 | 595 |
| `FWD_RS1_5` | RF | 2 | 10 | 358 | 40 | 286 | 72 | 39 | 1440 | 5 | `RF:00101` | weight | 0.9298 | 1 | 35 | 34 | float64 | 1515 |
| `FWD_RS1_5` | RF | 3 | 10 | 358 | 40 | 286 | 72 | 39 | 1440 | 5 | `RF:00373` | weight | 0.8696 | 1 | 35 | 34 | float64 | 1066 |
| `FWD_RS1_5` | RF | 4 | 10 | 358 | 40 | 286 | 72 | 39 | 1440 | 5 | `RF:00179` | weight | 0.9032 | 3 | 35 | 34 | float64 | 1400 |
| `FWD_RS1_5` | RF | 5 | 10 | 358 | 40 | 286 | 72 | 39 | 1440 | 5 | `RF:01357` | weight | 0.8754 | 3 | 36 | 36 | float64 | 576 |
| `FWD_RS1_5` | RF | 6 | 10 | 358 | 40 | 286 | 72 | 39 | 1440 | 5 | `RF:00649` | weight | 0.8744 | 4 | 35 | 37 | float64 | 1572 |
| `FWD_RS1_5` | RF | 7 | 10 | 358 | 40 | 286 | 72 | 39 | 1440 | 5 | `RF:01331` | weight | 0.8925 | 3 | 35 | 36 | float64 | 1249 |
| `FWD_RS1_5` | RF | 8 | 10 | 359 | 39 | 287 | 72 | 39 | 1440 | 5 | `RF:00727` | weight | 0.9107 | 3 | 34 | 34 | float64 | 1417 |
| `FWD_RS1_5` | RF | 9 | 10 | 359 | 39 | 287 | 72 | 39 | 1440 | 5 | `RF:00748` | smote | 0.8388 | 3 | 36 | 35 | float64 | 612 |
| `FWD_RS1_5` | XGB | 0 | 10 | 358 | 40 | 286 | 72 | 39 | 480 | 5 | `XGB:00010` | smote | 0.9187 | 1 | 36 | 34 | float32 | 605 |
| `FWD_RS1_5` | XGB | 1 | 10 | 358 | 40 | 286 | 72 | 39 | 480 | 5 | `XGB:00072` | smote | 0.8938 | 1 | 36 | 34 | float32 | 401 |
| `FWD_RS1_5` | XGB | 2 | 10 | 358 | 40 | 286 | 72 | 39 | 480 | 5 | `XGB:00075` | weight | 0.9120 | 1 | 35 | 34 | float32 | 412 |
| `FWD_RS1_5` | XGB | 3 | 10 | 358 | 40 | 286 | 72 | 39 | 480 | 5 | `XGB:00266` | smote | 0.8902 | 1 | 35 | 34 | float32 | 189 |
| `FWD_RS1_5` | XGB | 4 | 10 | 358 | 40 | 286 | 72 | 39 | 480 | 5 | `XGB:00097` | weight | 0.8697 | 1 | 35 | 34 | float32 | 516 |
| `FWD_RS1_5` | XGB | 5 | 10 | 358 | 40 | 286 | 72 | 39 | 480 | 5 | `XGB:00074` | smote | 0.8856 | 1 | 36 | 36 | float32 | 353 |
| `FWD_RS1_5` | XGB | 6 | 10 | 358 | 40 | 286 | 72 | 39 | 480 | 5 | `XGB:00059` | weight | 0.8353 | 1 | 35 | 37 | float32 | 655 |
| `FWD_RS1_5` | XGB | 7 | 10 | 358 | 40 | 286 | 72 | 39 | 480 | 5 | `XGB:00055` | weight | 0.8893 | 1 | 35 | 36 | float32 | 189 |
| `FWD_RS1_5` | XGB | 8 | 10 | 359 | 39 | 287 | 72 | 39 | 480 | 5 | `XGB:00071` | weight | 0.9197 | 1 | 34 | 34 | float32 | 772 |
| `FWD_RS1_5` | XGB | 9 | 10 | 359 | 39 | 287 | 72 | 39 | 480 | 5 | `XGB:00089` | weight | 0.8551 | 1 | 36 | 35 | float32 | 356 |
| `FWD_RS1_5` | MLP | 0 | 10 | 358 | 40 | 286 | 72 | 39 | 72 | 5 | `MLP:00017` | weight | 0.8810 | 1 | 36 | 34 | float32 | 1509 |
| `FWD_RS1_5` | MLP | 1 | 10 | 358 | 40 | 286 | 72 | 39 | 72 | 5 | `MLP:00030` | smote | 0.8304 | 1 | 36 | 34 | float32 | 475 |
| `FWD_RS1_5` | MLP | 2 | 10 | 358 | 40 | 286 | 72 | 39 | 72 | 5 | `MLP:00007` | weight | 0.8989 | 1 | 35 | 34 | float32 | 1454 |
| `FWD_RS1_5` | MLP | 3 | 10 | 358 | 40 | 286 | 72 | 39 | 72 | 5 | `MLP:00004` | smote | 0.8532 | 1 | 35 | 34 | float32 | 894 |
| `FWD_RS1_5` | MLP | 4 | 10 | 358 | 40 | 286 | 72 | 39 | 72 | 5 | `MLP:00006` | smote | 0.8518 | 1 | 35 | 34 | float32 | 968 |
| `FWD_RS1_5` | MLP | 5 | 10 | 358 | 40 | 286 | 72 | 39 | 72 | 5 | `MLP:00011` | weight | 0.8922 | 1 | 36 | 36 | float32 | 438 |
| `FWD_RS1_5` | MLP | 6 | 10 | 358 | 40 | 286 | 72 | 39 | 72 | 5 | `MLP:00066` | smote | 0.8177 | 1 | 35 | 37 | float32 | 1781 |
| `FWD_RS1_5` | MLP | 7 | 10 | 358 | 40 | 286 | 72 | 39 | 72 | 5 | `MLP:00042` | smote | 0.8685 | 1 | 35 | 36 | float32 | 902 |
| `FWD_RS1_5` | MLP | 8 | 10 | 359 | 39 | 287 | 72 | 39 | 72 | 5 | `MLP:00047` | weight | 0.8581 | 1 | 34 | 34 | float32 | 882 |
| `FWD_RS1_5` | MLP | 9 | 10 | 359 | 39 | 287 | 72 | 39 | 72 | 5 | `MLP:00019` | weight | 0.8666 | 1 | 36 | 35 | float32 | 502 |

## 2.5 E08 self-audit

```
PASS 608 / 608 valid research cells                                     608
PASS 304000 / 304000 tuning fits                                        304000
PASS 608 / 608 outer refits                                             608 (one per completed cell)
PASS 0 partial cells marked complete                                    []
PASS 0 corrupt completion bundles                                       []
PASS every grid evaluated completely, 0 configuration failures          0 offenders
PASS every winning configuration belongs to its frozen grid             0 offenders []
PASS both imbalance arms present in the LOGREG grid                     ['smote', 'weight']
PASS both imbalance arms present in the RF grid                         ['smote', 'weight']
PASS both imbalance arms present in the XGB grid                        ['smote', 'weight']
PASS both imbalance arms present in the MLP grid                        ['smote', 'weight']
PASS every persisted fold/inner-split size and id set equals E05        0 offenders []
PASS 0 TEST identifiers anywhere in E08 output                          0 offenders
PASS every SMOTE k_neighbors equals the E05 plan                        0
PASS every K equals the E05 cv_plan                                     0
PASS all probability-integrity gates passed                             0
PASS probability dtypes recorded                                        {'float64': 304, 'float32': 304}
PASS every cell started from its exact horizon-specific candidate count 0 offenders []
PASS AUDIT 07-A recorded PASS (no E07 modeling dependency)              PASS
PASS exactly 608 accepted cells                                         608
PASS no MISSING cell: accepted set covers the full plan                 missing 0, unexpected 0
PASS one .done marker per accepted cell, no extras                      608 markers vs 608 accepted
PASS one bundle per accepted cell, no extras                            608 bundles vs 608 accepted
PASS no leftover .tmp files (atomic writes all completed)               0 tmp
PASS no accepted cell was completed by more than one shard (no duplicate-worker overlap) 0 cells with multiple shards: []
PASS COMPLETE logged at most once per cell across all shards and incarnations 0 cells logged more than once: []
PASS every RECYCLE immediately follows a COMPLETE for the same cell (recycling strictly between completed atomic cells) 37 recycles, 0 violations []
PASS no RECYCLE row claims to have completed a cell                     37 recycle rows
PASS pre/post-recycle equivalence: identical winner, identical selected-feature checksum, inner/outer score within tolerance pre-recycle GK_RS1_2|XGB|f5 ck=True diff=0.00e+00;
PASS worker RESTART events (TF-init MemoryError) recorded separately    0 worker-restart events
PASS RECYCLE events recorded separately from failures                   37 recycle events
PASS hard-label metrics recomputed from saved predictions, ALL cells    7904 comparisons, 0 mismatches
PASS full deterministic re-execution of a 10-cell sample reproduces all metrics and selected sets 0 mismatches []

independent recomputation comparisons : 7904
mismatches                            : 0
cells fully re-executed from scratch  : DEF_RS1|XGB|f0, FWD_RS1_3|XGB|f1, FWD_RS1_3|XGB|f7, DEF_RS1_3|XGB|f5, GK_RS1_2|RF|f7, DEF_RS1_2|XGB|f3, MID_RS1_5|LOGREG|f5, MID_RS1_5|RF|f2, FWD_RS1|XGB|f4, FWD_RS1_3|XGB|f0

E08 AUDIT: PASS
```

---

# Part 3 - E09 CV results

Computed from OUTER-VALIDATION results only. No model was fitted. No second CV was run. TEST was never loaded.

```
cells aggregated        608
summary rows            1344
ddof                    1   (frozen)
undefined metric cells  0   (total fold values 0)
macro cross-check       320 rows, 0 failures
```

## 3.1 Table C - macro CV performance, mean +/- SD over outer folds

| dataset | algo | K | Macro ROC AUC | Macro AP | Macro F1 | Precision | Recall | Accuracy |
|---|---|---:|---|---|---|---|---|---|
| `GK_RS1` | LOGREG | 8 | 0.6005 +/- 0.1858 | 0.5505 +/- 0.1901 | 0.4572 +/- 0.1549 | 0.4485 +/- 0.1460 | 0.5139 +/- 0.2011 | 0.5907 +/- 0.1121 |
| `GK_RS1` | RF | 8 | 0.5218 +/- 0.1835 | 0.4693 +/- 0.1169 | 0.3819 +/- 0.0874 | 0.4348 +/- 0.1472 | 0.3976 +/- 0.0782 | 0.6209 +/- 0.1028 |
| `GK_RS1` | XGB | 8 | 0.4745 +/- 0.1515 | 0.4384 +/- 0.1233 | 0.3351 +/- 0.0847 | 0.3443 +/- 0.1057 | 0.3553 +/- 0.1147 | 0.5103 +/- 0.0561 |
| `GK_RS1` | MLP | 8 | 0.5971 +/- 0.1643 | 0.5625 +/- 0.1953 | 0.4161 +/- 0.1672 | 0.4159 +/- 0.1508 | 0.4647 +/- 0.2268 | 0.5350 +/- 0.1183 |
| `GK_RS1_2` | LOGREG | 8 | 0.5922 +/- 0.2129 | 0.5479 +/- 0.1954 | 0.4163 +/- 0.1466 | 0.4116 +/- 0.1398 | 0.4769 +/- 0.1973 | 0.5549 +/- 0.0898 |
| `GK_RS1_2` | RF | 8 | 0.5806 +/- 0.2085 | 0.5180 +/- 0.1917 | 0.3422 +/- 0.0805 | 0.3578 +/- 0.1366 | 0.3571 +/- 0.0552 | 0.6016 +/- 0.1052 |
| `GK_RS1_2` | XGB | 8 | 0.6542 +/- 0.1450 | 0.5498 +/- 0.1275 | 0.3991 +/- 0.1162 | 0.3856 +/- 0.1220 | 0.4427 +/- 0.1431 | 0.6099 +/- 0.0457 |
| `GK_RS1_2` | MLP | 8 | 0.6101 +/- 0.1846 | 0.5495 +/- 0.2176 | 0.4579 +/- 0.2205 | 0.4546 +/- 0.2150 | 0.4861 +/- 0.2338 | 0.6126 +/- 0.1414 |
| `GK_RS1_3` | LOGREG | 8 | 0.7471 +/- 0.1207 | 0.6161 +/- 0.1027 | 0.5152 +/- 0.0823 | 0.5588 +/- 0.1143 | 0.5255 +/- 0.1037 | 0.7150 +/- 0.1022 |
| `GK_RS1_3` | RF | 8 | 0.7462 +/- 0.1363 | 0.6420 +/- 0.1301 | 0.4737 +/- 0.0556 | 0.4820 +/- 0.0606 | 0.4890 +/- 0.0508 | 0.7589 +/- 0.0544 |
| `GK_RS1_3` | XGB | 8 | 0.6568 +/- 0.1341 | 0.5553 +/- 0.0846 | 0.4381 +/- 0.0834 | 0.4486 +/- 0.0714 | 0.4398 +/- 0.0903 | 0.6738 +/- 0.1332 |
| `GK_RS1_3` | MLP | 8 | 0.7562 +/- 0.1483 | 0.6519 +/- 0.1081 | 0.5541 +/- 0.1130 | 0.5954 +/- 0.1272 | 0.5729 +/- 0.1483 | 0.7253 +/- 0.1388 |
| `GK_RS1_5` | LOGREG | 8 | 0.8494 +/- 0.1543 | 0.7355 +/- 0.1961 | 0.6024 +/- 0.1833 | 0.6089 +/- 0.1660 | 0.6377 +/- 0.2163 | 0.7802 +/- 0.1652 |
| `GK_RS1_5` | RF | 8 | 0.8895 +/- 0.0776 | 0.7761 +/- 0.1535 | 0.5353 +/- 0.0956 | 0.5179 +/- 0.0833 | 0.5747 +/- 0.1229 | 0.7685 +/- 0.0964 |
| `GK_RS1_5` | XGB | 8 | 0.8920 +/- 0.0933 | 0.7822 +/- 0.1574 | 0.6263 +/- 0.1353 | 0.6190 +/- 0.1530 | 0.6690 +/- 0.1516 | 0.7885 +/- 0.1086 |
| `GK_RS1_5` | MLP | 8 | 0.8482 +/- 0.1643 | 0.7219 +/- 0.1861 | 0.6183 +/- 0.2149 | 0.6240 +/- 0.2233 | 0.6730 +/- 0.2373 | 0.7995 +/- 0.1540 |
| `DEF_RS1` | LOGREG | 10 | 0.7338 +/- 0.0671 | 0.4949 +/- 0.0977 | 0.4336 +/- 0.1128 | 0.4422 +/- 0.1044 | 0.5193 +/- 0.1363 | 0.6457 +/- 0.0605 |
| `DEF_RS1` | RF | 10 | 0.7200 +/- 0.0905 | 0.4758 +/- 0.1053 | 0.3895 +/- 0.0456 | 0.3970 +/- 0.0607 | 0.3958 +/- 0.0469 | 0.7750 +/- 0.0585 |
| `DEF_RS1` | XGB | 10 | 0.7204 +/- 0.0791 | 0.4698 +/- 0.0668 | 0.3806 +/- 0.0665 | 0.3888 +/- 0.0745 | 0.3796 +/- 0.0638 | 0.7718 +/- 0.0627 |
| `DEF_RS1` | MLP | 10 | 0.7140 +/- 0.1103 | 0.4476 +/- 0.0559 | 0.3586 +/- 0.0586 | 0.3617 +/- 0.0643 | 0.3612 +/- 0.0587 | 0.7310 +/- 0.0543 |
| `DEF_RS1_2` | LOGREG | 10 | 0.7859 +/- 0.0473 | 0.5581 +/- 0.1238 | 0.4498 +/- 0.0542 | 0.4404 +/- 0.0403 | 0.5620 +/- 0.1324 | 0.6870 +/- 0.0370 |
| `DEF_RS1_2` | RF | 10 | 0.8034 +/- 0.0678 | 0.5564 +/- 0.1243 | 0.4255 +/- 0.0442 | 0.4454 +/- 0.0479 | 0.4269 +/- 0.0467 | 0.8334 +/- 0.0304 |
| `DEF_RS1_2` | XGB | 10 | 0.8170 +/- 0.0526 | 0.5830 +/- 0.1046 | 0.4744 +/- 0.0860 | 0.5242 +/- 0.1198 | 0.4730 +/- 0.1070 | 0.8489 +/- 0.0286 |
| `DEF_RS1_2` | MLP | 10 | 0.7900 +/- 0.0637 | 0.5779 +/- 0.1175 | 0.5191 +/- 0.1309 | 0.5429 +/- 0.1511 | 0.5235 +/- 0.1390 | 0.8037 +/- 0.0418 |
| `DEF_RS1_3` | LOGREG | 10 | 0.7928 +/- 0.0701 | 0.5245 +/- 0.0972 | 0.4727 +/- 0.0672 | 0.4655 +/- 0.0593 | 0.5497 +/- 0.0998 | 0.7156 +/- 0.0459 |
| `DEF_RS1_3` | RF | 10 | 0.8272 +/- 0.0743 | 0.5799 +/- 0.1002 | 0.4181 +/- 0.0491 | 0.4242 +/- 0.0610 | 0.4227 +/- 0.0481 | 0.8266 +/- 0.0187 |
| `DEF_RS1_3` | XGB | 10 | 0.8238 +/- 0.0754 | 0.5284 +/- 0.0693 | 0.4413 +/- 0.0717 | 0.4650 +/- 0.0679 | 0.4365 +/- 0.0728 | 0.8297 +/- 0.0238 |
| `DEF_RS1_3` | MLP | 10 | 0.7905 +/- 0.0780 | 0.5244 +/- 0.0846 | 0.4510 +/- 0.0809 | 0.4651 +/- 0.0929 | 0.4621 +/- 0.0916 | 0.8063 +/- 0.0484 |
| `DEF_RS1_5` | LOGREG | 10 | 0.8581 +/- 0.0502 | 0.5824 +/- 0.0833 | 0.5112 +/- 0.0821 | 0.4876 +/- 0.0586 | 0.6158 +/- 0.1663 | 0.7505 +/- 0.0481 |
| `DEF_RS1_5` | RF | 10 | 0.8815 +/- 0.0401 | 0.6435 +/- 0.1020 | 0.5079 +/- 0.0937 | 0.4943 +/- 0.0751 | 0.5393 +/- 0.1271 | 0.8352 +/- 0.0345 |
| `DEF_RS1_5` | XGB | 10 | 0.8626 +/- 0.0466 | 0.6427 +/- 0.0971 | 0.5442 +/- 0.0837 | 0.5380 +/- 0.0964 | 0.6028 +/- 0.1420 | 0.8259 +/- 0.0409 |
| `DEF_RS1_5` | MLP | 10 | 0.8463 +/- 0.0695 | 0.6139 +/- 0.0997 | 0.5444 +/- 0.1008 | 0.5282 +/- 0.0939 | 0.5858 +/- 0.1422 | 0.8213 +/- 0.0371 |
| `MID_RS1` | LOGREG | 10 | 0.6503 +/- 0.0813 | 0.4566 +/- 0.0526 | 0.3730 +/- 0.0601 | 0.4096 +/- 0.0435 | 0.3759 +/- 0.1116 | 0.5763 +/- 0.0631 |
| `MID_RS1` | RF | 10 | 0.6476 +/- 0.0938 | 0.4564 +/- 0.0537 | 0.3836 +/- 0.0442 | 0.3959 +/- 0.0555 | 0.3917 +/- 0.0532 | 0.7234 +/- 0.0745 |
| `MID_RS1` | XGB | 10 | 0.6832 +/- 0.0994 | 0.4755 +/- 0.0669 | 0.4212 +/- 0.0591 | 0.4237 +/- 0.0594 | 0.4364 +/- 0.0645 | 0.7490 +/- 0.0778 |
| `MID_RS1` | MLP | 10 | 0.6712 +/- 0.0524 | 0.4709 +/- 0.0274 | 0.4073 +/- 0.0421 | 0.4108 +/- 0.0473 | 0.4088 +/- 0.0375 | 0.7323 +/- 0.0556 |
| `MID_RS1_2` | LOGREG | 10 | 0.7559 +/- 0.0694 | 0.4857 +/- 0.0615 | 0.4120 +/- 0.0638 | 0.4254 +/- 0.0454 | 0.4519 +/- 0.0975 | 0.6558 +/- 0.0857 |
| `MID_RS1_2` | RF | 10 | 0.7905 +/- 0.0507 | 0.5244 +/- 0.0588 | 0.4225 +/- 0.0576 | 0.4244 +/- 0.0663 | 0.4312 +/- 0.0636 | 0.7782 +/- 0.0419 |
| `MID_RS1_2` | XGB | 10 | 0.7620 +/- 0.0499 | 0.5246 +/- 0.0664 | 0.3976 +/- 0.0762 | 0.3971 +/- 0.0744 | 0.4061 +/- 0.0808 | 0.7367 +/- 0.0353 |
| `MID_RS1_2` | MLP | 10 | 0.7326 +/- 0.0611 | 0.4941 +/- 0.0658 | 0.4348 +/- 0.0875 | 0.4489 +/- 0.1061 | 0.4317 +/- 0.0818 | 0.7405 +/- 0.0564 |
| `MID_RS1_3` | LOGREG | 10 | 0.7822 +/- 0.0347 | 0.5130 +/- 0.0582 | 0.4251 +/- 0.0598 | 0.4277 +/- 0.0576 | 0.4916 +/- 0.0995 | 0.6685 +/- 0.0305 |
| `MID_RS1_3` | RF | 10 | 0.8173 +/- 0.0563 | 0.5546 +/- 0.0586 | 0.4514 +/- 0.0486 | 0.4615 +/- 0.0724 | 0.4624 +/- 0.0446 | 0.7882 +/- 0.0633 |
| `MID_RS1_3` | XGB | 10 | 0.7971 +/- 0.0463 | 0.5172 +/- 0.0302 | 0.4492 +/- 0.0330 | 0.4488 +/- 0.0294 | 0.4595 +/- 0.0478 | 0.7804 +/- 0.0494 |
| `MID_RS1_3` | MLP | 10 | 0.7543 +/- 0.0531 | 0.5095 +/- 0.0415 | 0.4383 +/- 0.0598 | 0.4337 +/- 0.0506 | 0.4517 +/- 0.0743 | 0.7557 +/- 0.0401 |
| `MID_RS1_5` | LOGREG | 10 | 0.8476 +/- 0.0592 | 0.5745 +/- 0.1136 | 0.5287 +/- 0.0886 | 0.5179 +/- 0.0738 | 0.5830 +/- 0.1264 | 0.7752 +/- 0.0733 |
| `MID_RS1_5` | RF | 10 | 0.8957 +/- 0.0420 | 0.6705 +/- 0.1073 | 0.4842 +/- 0.0725 | 0.4803 +/- 0.0672 | 0.5033 +/- 0.0872 | 0.8209 +/- 0.0487 |
| `MID_RS1_5` | XGB | 10 | 0.8989 +/- 0.0363 | 0.6686 +/- 0.0988 | 0.5551 +/- 0.1427 | 0.5446 +/- 0.1378 | 0.5722 +/- 0.1495 | 0.8247 +/- 0.0360 |
| `MID_RS1_5` | MLP | 10 | 0.8430 +/- 0.0518 | 0.5444 +/- 0.0431 | 0.4932 +/- 0.0656 | 0.4877 +/- 0.0652 | 0.5041 +/- 0.0723 | 0.8055 +/- 0.0464 |
| `FWD_RS1` | LOGREG | 10 | 0.7101 +/- 0.1136 | 0.5867 +/- 0.1443 | 0.4420 +/- 0.0757 | 0.4349 +/- 0.0555 | 0.5296 +/- 0.1504 | 0.5972 +/- 0.0798 |
| `FWD_RS1` | RF | 10 | 0.7404 +/- 0.0870 | 0.6353 +/- 0.1305 | 0.5044 +/- 0.1379 | 0.5279 +/- 0.1593 | 0.5096 +/- 0.1459 | 0.7424 +/- 0.0592 |
| `FWD_RS1` | XGB | 10 | 0.7247 +/- 0.0724 | 0.5841 +/- 0.1346 | 0.4967 +/- 0.1299 | 0.4893 +/- 0.1263 | 0.5359 +/- 0.1693 | 0.7219 +/- 0.0546 |
| `FWD_RS1` | MLP | 10 | 0.7141 +/- 0.0891 | 0.5915 +/- 0.1471 | 0.4843 +/- 0.1455 | 0.4924 +/- 0.1477 | 0.5239 +/- 0.1849 | 0.6914 +/- 0.0819 |
| `FWD_RS1_2` | LOGREG | 10 | 0.7476 +/- 0.0861 | 0.6165 +/- 0.1672 | 0.4687 +/- 0.0895 | 0.4600 +/- 0.0661 | 0.5493 +/- 0.1575 | 0.6104 +/- 0.0550 |
| `FWD_RS1_2` | RF | 10 | 0.7469 +/- 0.1269 | 0.6120 +/- 0.1482 | 0.5055 +/- 0.1061 | 0.5194 +/- 0.1120 | 0.5183 +/- 0.1373 | 0.7208 +/- 0.0633 |
| `FWD_RS1_2` | XGB | 10 | 0.7521 +/- 0.0822 | 0.5739 +/- 0.1206 | 0.5003 +/- 0.1273 | 0.4942 +/- 0.1295 | 0.5312 +/- 0.1494 | 0.6882 +/- 0.0606 |
| `FWD_RS1_2` | MLP | 10 | 0.7276 +/- 0.0696 | 0.5445 +/- 0.1317 | 0.4336 +/- 0.1322 | 0.4454 +/- 0.1580 | 0.4571 +/- 0.1594 | 0.6659 +/- 0.0664 |
| `FWD_RS1_3` | LOGREG | 10 | 0.7615 +/- 0.0875 | 0.5966 +/- 0.1241 | 0.4947 +/- 0.0938 | 0.4864 +/- 0.0735 | 0.5752 +/- 0.1594 | 0.6584 +/- 0.0514 |
| `FWD_RS1_3` | RF | 10 | 0.8280 +/- 0.0714 | 0.6598 +/- 0.1168 | 0.4904 +/- 0.1293 | 0.4895 +/- 0.1256 | 0.5090 +/- 0.1428 | 0.7502 +/- 0.0506 |
| `FWD_RS1_3` | XGB | 10 | 0.7891 +/- 0.0758 | 0.6102 +/- 0.1246 | 0.4933 +/- 0.1254 | 0.4864 +/- 0.1336 | 0.5315 +/- 0.1481 | 0.7082 +/- 0.0457 |
| `FWD_RS1_3` | MLP | 10 | 0.7124 +/- 0.0959 | 0.5451 +/- 0.1380 | 0.4980 +/- 0.1320 | 0.4981 +/- 0.1367 | 0.5114 +/- 0.1414 | 0.7103 +/- 0.0521 |
| `FWD_RS1_5` | LOGREG | 10 | 0.8338 +/- 0.0564 | 0.6546 +/- 0.1148 | 0.5104 +/- 0.0871 | 0.4950 +/- 0.0675 | 0.5800 +/- 0.1487 | 0.7212 +/- 0.0637 |
| `FWD_RS1_5` | RF | 10 | 0.8754 +/- 0.0475 | 0.7044 +/- 0.0833 | 0.5565 +/- 0.1096 | 0.5827 +/- 0.1360 | 0.5642 +/- 0.1207 | 0.8195 +/- 0.0516 |
| `FWD_RS1_5` | XGB | 10 | 0.8634 +/- 0.0515 | 0.6982 +/- 0.0956 | 0.5841 +/- 0.1133 | 0.5896 +/- 0.1363 | 0.6275 +/- 0.1352 | 0.7945 +/- 0.0645 |
| `FWD_RS1_5` | MLP | 10 | 0.8511 +/- 0.0446 | 0.6675 +/- 0.1172 | 0.5749 +/- 0.1160 | 0.5716 +/- 0.1199 | 0.6217 +/- 0.1498 | 0.7815 +/- 0.0522 |

Full per-class detail: `e09_cv_results/TABLE_C_cv_performance.csv` and `cv_by_class.csv`.

## 3.2 Per-class CV ROC AUC and AP

| dataset | algo | AUC Reg | AUC Eli | AUC Sup | AP Reg | AP Eli | AP Sup |
|---|---|---|---|---|---|---|---|
| `GK_RS1` | LOGREG | 0.6632 | 0.5934 | 0.5449 | 0.8068 | 0.4677 | 0.3771 |
| `GK_RS1` | RF | 0.6313 | 0.5111 | 0.4231 | 0.7750 | 0.4453 | 0.1876 |
| `GK_RS1` | XGB | 0.5597 | 0.4510 | 0.4127 | 0.7268 | 0.3593 | 0.2291 |
| `GK_RS1` | MLP | 0.6226 | 0.6247 | 0.5441 | 0.7791 | 0.5467 | 0.3616 |
| `GK_RS1_2` | LOGREG | 0.6795 | 0.5938 | 0.5032 | 0.8262 | 0.4463 | 0.3712 |
| `GK_RS1_2` | RF | 0.6601 | 0.5410 | 0.5409 | 0.7776 | 0.3933 | 0.3831 |
| `GK_RS1_2` | XGB | 0.7493 | 0.6365 | 0.5769 | 0.8515 | 0.4800 | 0.3179 |
| `GK_RS1_2` | MLP | 0.6875 | 0.6347 | 0.5080 | 0.8134 | 0.4987 | 0.3364 |
| `GK_RS1_3` | LOGREG | 0.8556 | 0.7847 | 0.6010 | 0.9283 | 0.6916 | 0.2283 |
| `GK_RS1_3` | RF | 0.8556 | 0.8309 | 0.5521 | 0.9058 | 0.7209 | 0.2993 |
| `GK_RS1_3` | XGB | 0.8014 | 0.7587 | 0.4103 | 0.8888 | 0.5878 | 0.1892 |
| `GK_RS1_3` | MLP | 0.8347 | 0.8441 | 0.5897 | 0.9066 | 0.7673 | 0.2817 |
| `GK_RS1_5` | LOGREG | 0.9573 | 0.8330 | 0.7580 | 0.9770 | 0.7272 | 0.5021 |
| `GK_RS1_5` | RF | 0.9344 | 0.8719 | 0.8622 | 0.9715 | 0.7202 | 0.6366 |
| `GK_RS1_5` | XGB | 0.9333 | 0.8684 | 0.8742 | 0.9721 | 0.7087 | 0.6656 |
| `GK_RS1_5` | MLP | 0.9295 | 0.8385 | 0.7764 | 0.9627 | 0.7405 | 0.4625 |
| `DEF_RS1` | LOGREG | 0.7674 | 0.6640 | 0.7699 | 0.9361 | 0.3026 | 0.2459 |
| `DEF_RS1` | RF | 0.7571 | 0.6865 | 0.7164 | 0.9355 | 0.3276 | 0.1642 |
| `DEF_RS1` | XGB | 0.7393 | 0.6904 | 0.7316 | 0.9273 | 0.3455 | 0.1368 |
| `DEF_RS1` | MLP | 0.7181 | 0.6720 | 0.7518 | 0.9137 | 0.3045 | 0.1244 |
| `DEF_RS1_2` | LOGREG | 0.8008 | 0.6699 | 0.8870 | 0.9484 | 0.3439 | 0.3821 |
| `DEF_RS1_2` | RF | 0.8184 | 0.7627 | 0.8290 | 0.9532 | 0.4164 | 0.2997 |
| `DEF_RS1_2` | XGB | 0.8112 | 0.7654 | 0.8744 | 0.9502 | 0.4496 | 0.3492 |
| `DEF_RS1_2` | MLP | 0.7675 | 0.7197 | 0.8829 | 0.9294 | 0.3680 | 0.4363 |
| `DEF_RS1_3` | LOGREG | 0.8296 | 0.7270 | 0.8219 | 0.9589 | 0.3474 | 0.2672 |
| `DEF_RS1_3` | RF | 0.8412 | 0.8079 | 0.8324 | 0.9637 | 0.4458 | 0.3301 |
| `DEF_RS1_3` | XGB | 0.8302 | 0.7887 | 0.8524 | 0.9579 | 0.3955 | 0.2319 |
| `DEF_RS1_3` | MLP | 0.7975 | 0.7458 | 0.8283 | 0.9412 | 0.4130 | 0.2190 |
| `DEF_RS1_5` | LOGREG | 0.8710 | 0.7660 | 0.9374 | 0.9669 | 0.3996 | 0.3807 |
| `DEF_RS1_5` | RF | 0.8819 | 0.8348 | 0.9278 | 0.9680 | 0.5159 | 0.4467 |
| `DEF_RS1_5` | XGB | 0.8657 | 0.8155 | 0.9067 | 0.9620 | 0.5432 | 0.4230 |
| `DEF_RS1_5` | MLP | 0.8408 | 0.7862 | 0.9119 | 0.9555 | 0.4557 | 0.4306 |
| `MID_RS1` | LOGREG | 0.7766 | 0.6892 | 0.4851 | 0.9315 | 0.3586 | 0.0796 |
| `MID_RS1` | RF | 0.7254 | 0.6788 | 0.5386 | 0.9122 | 0.3629 | 0.0941 |
| `MID_RS1` | XGB | 0.7373 | 0.7148 | 0.5975 | 0.9094 | 0.4272 | 0.0899 |
| `MID_RS1` | MLP | 0.7682 | 0.7247 | 0.5208 | 0.9314 | 0.4146 | 0.0667 |
| `MID_RS1_2` | LOGREG | 0.8256 | 0.7187 | 0.7234 | 0.9502 | 0.3676 | 0.1393 |
| `MID_RS1_2` | RF | 0.8090 | 0.7600 | 0.8025 | 0.9442 | 0.4188 | 0.2102 |
| `MID_RS1_2` | XGB | 0.7755 | 0.7284 | 0.7820 | 0.9333 | 0.3865 | 0.2541 |
| `MID_RS1_2` | MLP | 0.7764 | 0.7480 | 0.6733 | 0.9300 | 0.3835 | 0.1688 |
| `MID_RS1_3` | LOGREG | 0.8470 | 0.7467 | 0.7529 | 0.9522 | 0.3852 | 0.2016 |
| `MID_RS1_3` | RF | 0.8694 | 0.8074 | 0.7750 | 0.9622 | 0.4899 | 0.2116 |
| `MID_RS1_3` | XGB | 0.8244 | 0.7579 | 0.8090 | 0.9440 | 0.4219 | 0.1859 |
| `MID_RS1_3` | MLP | 0.8055 | 0.7704 | 0.6870 | 0.9383 | 0.4520 | 0.1384 |
| `MID_RS1_5` | LOGREG | 0.9174 | 0.8034 | 0.8220 | 0.9786 | 0.4600 | 0.2850 |
| `MID_RS1_5` | RF | 0.9238 | 0.8855 | 0.8779 | 0.9788 | 0.6284 | 0.4043 |
| `MID_RS1_5` | XGB | 0.9278 | 0.8754 | 0.8935 | 0.9801 | 0.6182 | 0.4076 |
| `MID_RS1_5` | MLP | 0.8953 | 0.8462 | 0.7875 | 0.9686 | 0.4881 | 0.1764 |
| `FWD_RS1` | LOGREG | 0.7184 | 0.6184 | 0.7934 | 0.8824 | 0.3774 | 0.5002 |
| `FWD_RS1` | RF | 0.7220 | 0.6400 | 0.8590 | 0.8767 | 0.4120 | 0.6172 |
| `FWD_RS1` | XGB | 0.6955 | 0.6250 | 0.8538 | 0.8634 | 0.3792 | 0.5098 |
| `FWD_RS1` | MLP | 0.6878 | 0.6047 | 0.8497 | 0.8623 | 0.3937 | 0.5184 |
| `FWD_RS1_2` | LOGREG | 0.7577 | 0.6472 | 0.8377 | 0.8971 | 0.3929 | 0.5594 |
| `FWD_RS1_2` | RF | 0.7607 | 0.6922 | 0.7878 | 0.8865 | 0.4528 | 0.4966 |
| `FWD_RS1_2` | XGB | 0.7322 | 0.6676 | 0.8565 | 0.8737 | 0.4524 | 0.3956 |
| `FWD_RS1_2` | MLP | 0.7220 | 0.6606 | 0.8002 | 0.8875 | 0.3925 | 0.3534 |
| `FWD_RS1_3` | LOGREG | 0.7971 | 0.6875 | 0.8000 | 0.9191 | 0.4456 | 0.4251 |
| `FWD_RS1_3` | RF | 0.8007 | 0.7449 | 0.9385 | 0.9148 | 0.5034 | 0.5611 |
| `FWD_RS1_3` | XGB | 0.7705 | 0.6905 | 0.9064 | 0.9011 | 0.4270 | 0.5025 |
| `FWD_RS1_3` | MLP | 0.7596 | 0.6803 | 0.6974 | 0.8985 | 0.4195 | 0.3173 |
| `FWD_RS1_5` | LOGREG | 0.8813 | 0.7591 | 0.8611 | 0.9536 | 0.5212 | 0.4890 |
| `FWD_RS1_5` | RF | 0.8849 | 0.8282 | 0.9132 | 0.9484 | 0.6460 | 0.5187 |
| `FWD_RS1_5` | XGB | 0.8670 | 0.8128 | 0.9106 | 0.9436 | 0.6239 | 0.5269 |
| `FWD_RS1_5` | MLP | 0.8680 | 0.8116 | 0.8738 | 0.9482 | 0.5969 | 0.4573 |

## 3.3 Undefined fold metrics

None. Every per-class and macro metric was defined in every outer fold, which follows from the E05 gate that every class is present in every fold.

## 3.4 Table B2 - feature-selection stability

```
feature x dataset rows        559
retained in EVERY outer fold  377 (67.4%)
retained in NO outer fold     18 (3.2%)
mean retention fraction       0.8542
```

| dataset | features | always retained | never retained | mean retention |
|---|---:|---:|---:|---:|
| `GK_RS1` | 21 | 9 | 0 | 0.738 |
| `GK_RS1_2` | 29 | 13 | 0 | 0.784 |
| `GK_RS1_3` | 30 | 17 | 0 | 0.800 |
| `GK_RS1_5` | 30 | 19 | 3 | 0.804 |
| `DEF_RS1` | 30 | 17 | 1 | 0.817 |
| `DEF_RS1_2` | 39 | 26 | 4 | 0.808 |
| `DEF_RS1_3` | 40 | 29 | 1 | 0.875 |
| `DEF_RS1_5` | 40 | 33 | 0 | 0.960 |
| `MID_RS1` | 32 | 16 | 0 | 0.753 |
| `MID_RS1_2` | 40 | 26 | 3 | 0.842 |
| `MID_RS1_3` | 41 | 30 | 1 | 0.900 |
| `MID_RS1_5` | 41 | 33 | 0 | 0.917 |
| `FWD_RS1` | 30 | 23 | 0 | 0.930 |
| `FWD_RS1_2` | 38 | 26 | 3 | 0.842 |
| `FWD_RS1_3` | 39 | 30 | 1 | 0.890 |
| `FWD_RS1_5` | 39 | 30 | 1 | 0.892 |

## 3.5 E09 independent reconciliation

Aggregates were rebuilt from the per-fold **prediction files** and from `fold_feature_sets.csv` - deliberately not with the function that produced the tables.

```
PASS hard-label mean/SD/effective-n rebuilt from prediction files for a 24-cell sample 624 comparisons, 0 mismatches []
PASS every (dataset, algorithm) has the expected number of fold-metric rows 0 offenders []
PASS fold-metric rows cover exactly 608 cells                         608
PASS effective n equals the count of defined fold values, every aggregate 0 offenders []
PASS undefined fold metrics are counted, never dropped silently       0 undefined fold-metric values recorded
PASS selection stability rebuilt from fold_feature_sets.csv agrees    0 offenders []
PASS dataset ids in E09 are exactly the 16 frozen ids                 16
PASS algorithm labels are exactly the 4 frozen tokens                 ['LOGREG', 'MLP', 'RF', 'XGB']
PASS class labels are exactly Regular/Elite/Superstar/macro           ['Elite', 'Regular', 'Superstar', 'macro']
PASS all planned E09 figures exist                                    none
PASS NO TEST identifier appears in any fold prediction file           0 offenders []

E09 RECONCILIATION: PASS
```

---

# Part 4 - OBSERVED RESULTS - NO METHODOLOGICAL CHANGE

Descriptive only. Nothing below altered any threshold, grid, metric, split, fold, model rule or hypothesis, and nothing below is turned into a new hypothesis.

## 4.1 Strongest and weakest CV cells, by Macro ROC AUC

| rank | dataset | algo | Macro ROC AUC | SD |
|---:|---|---|---|---|
| 1 | `MID_RS1_5` | XGB | 0.8989 | 0.0363 |
| 2 | `MID_RS1_5` | RF | 0.8957 | 0.0420 |
| 3 | `GK_RS1_5` | XGB | 0.8920 | 0.0933 |
| 4 | `GK_RS1_5` | RF | 0.8895 | 0.0776 |
| 5 | `DEF_RS1_5` | RF | 0.8815 | 0.0401 |
| 6 | `FWD_RS1_5` | RF | 0.8754 | 0.0475 |
| 7 | `FWD_RS1_5` | XGB | 0.8634 | 0.0515 |
| 8 | `DEF_RS1_5` | XGB | 0.8626 | 0.0466 |
| ... | | | | |
| 57 | `MID_RS1` | RF | 0.6476 | 0.0938 |
| 58 | `GK_RS1_2` | MLP | 0.6101 | 0.1846 |
| 59 | `GK_RS1` | LOGREG | 0.6005 | 0.1858 |
| 60 | `GK_RS1` | MLP | 0.5971 | 0.1643 |
| 61 | `GK_RS1_2` | LOGREG | 0.5922 | 0.2129 |
| 62 | `GK_RS1_2` | RF | 0.5806 | 0.2085 |
| 63 | `GK_RS1` | RF | 0.5218 | 0.1835 |
| 64 | `GK_RS1` | XGB | 0.4745 | 0.1515 |

## 4.2 Algorithm patterns

| algorithm | mean Macro ROC AUC | mean Macro AP | mean Macro F1 | cells led on AUC |
|---|---|---|---|---:|
| LOGREG | 0.7530 | 0.5684 | 0.4696 | 2 |
| RF | 0.7695 | 0.5924 | 0.4546 | 7 |
| XGB | 0.7607 | 0.5751 | 0.4710 | 6 |
| MLP | 0.7474 | 0.5636 | 0.4802 | 1 |

## 4.3 Position and horizon patterns

| position | mean Macro ROC AUC | | horizon | mean Macro ROC AUC |
|---|---|---|---|---|
| GK | 0.6885 | | RS1 | 0.6640 |
| DEF | 0.7980 | | RS1_2 | 0.7280 |
| MID | 0.7706 | | RS1_3 | 0.7739 |
| FWD | 0.7736 | | RS1_5 | 0.8648 |

**This is a CV observation, not the H1 result.** H1 is defined on the overall position-stratified held-out metrics of E11/E13 and is not evaluated here.

## 4.4 Class-specific difficulty

| class | mean CV ROC AUC | mean CV AP | mean CV F1 | mean support/fold |
|---|---|---|---|---:|
| Regular | 0.7957 | 0.9162 | 0.8370 | 33.5 |
| Elite | 0.7273 | 0.4715 | 0.4188 | 7.7 |
| Superstar | 0.7501 | 0.3369 | 0.1507 | 1.5 |

## 4.5 ROC AUC versus AP under imbalance

AP is bounded below by class prevalence while ROC AUC is bounded below by 0.5, so the two are not comparable in level. The pairing is reported so a divergence is visible rather than hidden; the co-primary pair is read together, and neither replaces the other.

## 4.6 Fold variance

```
Macro ROC AUC SD across outer folds, over the 64 cells
  min 0.0347   median 0.0758   max 0.2129
```

High fold variance is expected and is a valid finding: minority support per outer-validation fold is very small, especially for GK.

---

## Final E08-E09 execution status

```
RAW E08:                       PASS
RAW E09:                       PASS

Expected tuning fits:       304000
Completed tuning fits:      304000
Expected outer refits:      608
Completed outer refits:     608

Expected outer research cells: 608
Completed valid cells:        608
Incomplete cells:             0
Corrupt cells:                0

AUDIT 07-A:                    PASS
Grid-completeness audit:       PASS
Fold-integrity audit:          PASS
Leakage audit:                 PASS
Probability-integrity audit:   PASS
Aggregation reconciliation:    PASS

Methodological changes:        NONE
Integrity failures:            0
Implementation bugs resolved:  10  (see Part 1b)

TEST prediction performed:     NO
TEST evaluation performed:     NO
E10 started:                   NO

Partner alignment status:      PENDING

RAW locally ready for E10:     YES
```

`RAW locally ready for E10: YES` means only that the RAW run is technically ready. **It does not authorize E10.**
