# Finalization chain - run this when all 608 E08 cells are complete

State is preserved cleanly. Every step below is already written and smoke-tested
end-to-end on partial data. Nothing needs to be authored; this is mechanical.

## Preconditions

    python scripts/state.py            # full validation (not --quick)
    # require: cells 608/608, tuning fits 304000/304000, partial 0, corrupt 0

## The chain, in order

    cd research/academic_research/02_raw_E08_E09

    python scripts/e08_collect.py      # bundles -> frozen CSV artefacts
    python scripts/e08_audit.py        # full E08 self-audit; MUST pass before E09
    python scripts/e09_results.py      # Table C, Table B2, per-class, macro,
                                       # mean+/-SD, effective n, stability, figures
    python scripts/e09_reconcile.py    # independent reconciliation from predictions
    python scripts/build_report.py     # final E08_E09_REPORT.md

## Stop conditions

- `e08_audit.py` exits non-zero  -> do NOT run E09; read audit/E08_AUDIT.json
- `e09_reconcile.py` exits non-zero -> aggregation defect; fix, regenerate, rerun

## Absolute boundary

DO NOT start E10. DO NOT open TEST. DO NOT compute test predictions or metrics.

## Current run control

    # restart the run if it is not live (5 workers, chosen by benchmark)
    export PYTHONHASHSEED=42 TF_CPP_MIN_LOG_LEVEL=3 CUDA_VISIBLE_DEVICES=-1
    export SUPERVISE_HOURS=96 E08_NSHARD=5 E08_STALL=2400 E08_HB_STALE=900
    export E08_STUCK_SECS=5400 E08_CPU_SAMPLE=20
    nohup python scripts/supervise.py >> e08_outer_cv/logs/supervisor_stdout.txt 2>&1 &

    # the supervisor launches and owns all workers; do NOT launch workers by hand
    # (that creates duplicates its liveness check cannot see)

## Live inspection

    python scripts/state.py --quick                 # counts
    cat e08_outer_cv/logs/heartbeat_0*.json         # per-shard progress
    tail e08_outer_cv/logs/supervisor.log           # scheduling decisions
