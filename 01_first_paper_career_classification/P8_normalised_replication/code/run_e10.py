"""
NORMALIZED E10 supervisor -- resumable, stoppable, one supervisor owning every Phase A worker.

    python run_e10.py preflight                instructions steps 1-3 + frozen-grid checks -> audit/E10_PREFLIGHT.json
    python run_e10.py smoke-test GK_RS1:LOGREG step 5: ONE pair through Phase A only; validate; DELETE; rerun; compare
    python run_e10.py run [--workers 3]        step 6: Phase A for all 64 pairs. Safe to start again at any time.
    python run_e10.py stop                     ask the run to stop after the pairs now running finish
    python run_e10.py status                   progress, failures, estimated time left
    python run_e10.py gate                     step 7: the PRE-TEST gate of 6.1 (reads NO test row)
    python run_e10.py phase-b                  step 8-9: re-runs the gate itself, then the 64 single TEST
                                               evaluations, metrics, and the POST-TEST verification
    python run_e10.py verify                   step 9 again: POST-TEST verification from the persisted files
    python run_e10.py validate                 step 10: spec/validate_e10.py -> VALIDATION_E10.csv / .json

STOPPING AND RESUMING (Phase A)
    The atomic unit is one (dataset, algorithm) PAIR. A pair is complete only when its bundle was re-read from
    disk, re-validated, and its .done marker written LAST. On every start, completed pairs are re-validated and
    skipped; anything without a valid marker is deleted and rerun from the beginning.

    - clean stop  : `python run_e10.py stop` (or create STOP_REQUESTED). Running pairs finish, then exit.
    - hard stop   : Ctrl+C / shutdown / crash. Only the pairs running at that moment are lost.
    - hibernate   : the processes are frozen and continue exactly where they were. Nothing is lost.

This module is the supervisor only: it never fits a model and never opens a TEST row.
"""
from __future__ import annotations

import os
import sys

if os.environ.get("PYTHONHASHSEED") != "42" or os.environ.get("CUDA_VISIBLE_DEVICES") != "-1":
    import subprocess
    env = dict(os.environ, PYTHONHASHSEED="42", CUDA_VISIBLE_DEVICES="-1")
    sys.exit(subprocess.call([sys.executable] + sys.argv, env=env))      # determinism env BEFORE start

sys.dont_write_bytecode = True
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True, encoding="utf-8")

import argparse  # noqa: E402
import ast  # noqa: E402
import csv  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from e10_common import (AUDIT, CKPT, E08_DIR, LOGS, MAX_ATTEMPTS, OUT, PACKAGE, PROJECT, RUN_DIR,  # noqa: E402
                        SPEC_PATH, STOP_FILE, all_pairs, atomic_write_text, delete_pair, failure_count, load_spec,
                        parse_stem, read_rows, sha256_file, stem_of, tie_break_key, utc_now, validate_pair,
                        write_json)
from e10_gate import PACKAGE_DIGESTS  # noqa: E402

CODE = Path(__file__).resolve().parent
PHASE_A = CODE / "e10_phase_a.py"
PHASE_B = CODE / "e10_phase_b.py"
GRID_AXES = {      # the literal nesting of EXECUTION_FROM_POOLS.md E08 section 5 (imbalance innermost)
    "LOGREG": [("C", [0.01, 0.1, 1, 10])],
    "RF": [("n_estimators", [100, 200, 300, 400, 500]), ("max_depth", [None, 10, 20, 50]),
           ("min_samples_split", [2, 5, 10]), ("min_samples_leaf", [1, 2, 5]), ("max_leaf_nodes", [10, 20, 25, 30])],
    "XGB": [("n_estimators", [100, 200, 300, 400, 500]), ("learning_rate", [0.01, 0.1, 0.3, 0.4]),
            ("max_depth", [3, 4, 5, 6]), ("subsample", [0.8, 0.9, 1.0])],
    "MLP": [("hidden_layers", [[64], [128], [300], [128, 64], [300, 128], [300, 128, 64]]),
            ("activation", ["relu", "tanh"]), ("batch_size", [16, 32, 64])],
}
EXPECTED_CANDIDATES = {"GK": [21, 29, 30, 30], "DEF": [30, 39, 40, 40], "MID": [32, 40, 41, 41],
                       "FWD": [30, 38, 39, 39]}
HORIZONS = ["RS1", "RS1_2", "RS1_3", "RS1_5"]
# seconds per PAIR, from this machine's E08 per-cell medians (x1.1 for the larger final-tuning rows); used only
# until real pairs of that algorithm exist
SEC_PER_PAIR_PLAN = {"LOGREG": 3.0, "RF": 2700.0, "XGB": 560.0, "MLP": 1000.0}
EXEC_RANK = {"RF": 0, "MLP": 1, "XGB": 2, "LOGREG": 3}       # longest-first scheduling (performance only)


# ====================================================================== small helpers
def run_log(step, action, detail, wall=0.0):
    p = RUN_DIR / "RUN_LOG.csv"
    new = not p.exists()
    with open(p, "a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        if new:
            w.writerow(["utc", "step", "action", "detail", "wall_seconds"])
        w.writerow([utc_now(), step, action, detail, f"{wall:.3f}"])


def fmt_h(sec):
    if sec is None:
        return "?"
    return f"{sec / 3600:.1f} h" if sec >= 3600 else f"{sec / 60:.0f} min"


def child_env():
    return dict(os.environ, PYTHONHASHSEED="42", CUDA_VISIBLE_DEVICES="-1", TF_CPP_MIN_LOG_LEVEL="2",
                PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")


def exec_queue(spec):
    """Execution order of Phase A (performance only - results do not depend on it): the most expensive pairs
    first, so no long RF pair starts last. Output order everywhere else is the frozen order."""
    ntrain = {}
    for r in read_rows(CKPT / "e04_split" / "SPLIT_MANIFEST.csv"):
        if r["split"] == "TRAIN":
            ntrain[r["dataset_id"]] = ntrain.get(r["dataset_id"], 0) + 1
    return [stem_of(d, a) for d, a in sorted(all_pairs(spec), key=lambda p: (EXEC_RANK[p[1]], -ntrain[p[0]]))]


# ====================================================================== import graph (structure audit)
def import_graph(entry):
    roots = [CODE, CKPT / "code"]
    seen, todo = [], [Path(entry)]
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.append(f)
        tree = ast.parse(f.read_text(encoding="utf-8"))
        mods = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods += [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                mods.append(node.module.split(".")[0])
        for m in mods:
            for r in roots:
                if (r / f"{m}.py").exists():
                    todo.append(r / f"{m}.py")
                    break
    return seen


# ====================================================================== pre-flight (steps 1-3)
def preflight(verbose=True):
    t0 = time.perf_counter()
    res = []

    def check(name, ok, observed, expected=""):
        res.append({"assertion": name, "expected": str(expected), "observed": str(observed),
                    "verdict": "PASS" if ok else "FAIL"})
        if verbose:
            print(f"  [{'PASS' if ok else 'FAIL'}] {name} | observed: {observed}"
                  + (f" | expected: {expected}" if expected != "" else ""))
        return ok

    # -- step 1: package digests, documents replaced
    for rel, dg in PACKAGE_DIGESTS.items():
        p = PACKAGE / rel
        got = sha256_file(p) if p.exists() else "MISSING"
        check(f"package digest {rel}", got == dg, got, dg)
    for name in ("COMPLETE_RESEARCH_PLAN.md", "EXECUTION_FROM_POOLS.md"):
        p = PROJECT / name
        got = sha256_file(p) if p.exists() else "MISSING"
        check(f"local copy {name} replaced by the E10 package version", got == PACKAGE_DIGESTS[f"docs/{name}"],
              got, PACKAGE_DIGESTS[f"docs/{name}"])
    check("PYTHONHASHSEED == 42", os.environ.get("PYTHONHASHSEED") == "42", os.environ.get("PYTHONHASHSEED"), "42")
    check("CUDA_VISIBLE_DEVICES == -1 (CPU only)", os.environ.get("CUDA_VISIBLE_DEVICES") == "-1",
          os.environ.get("CUDA_VISIBLE_DEVICES"), "-1")

    # -- step 3: both earlier checkpoints unchanged against their own manifests
    for label, root in (("E00-E07", CKPT), ("E08-E09", E08_DIR)):
        man = read_rows(root / "CHECKPOINT_MANIFEST.csv")
        changed = [r["path"] for r in man if not (root / r["path"]).exists()
                   or sha256_file(root / r["path"]) != r["sha256"]]
        check(f"{label} checkpoint unchanged vs its CHECKPOINT_MANIFEST.csv (every listed file)", not changed,
              f"{len(man) - len(changed)}/{len(man)} identical" + (f"; changed {changed[:5]}" if changed else ""),
              f"{len(man)}/{len(man)}")

    # -- the frozen grids, re-derived from the literal nesting; typed-numeric tie-break keys
    spec = load_spec()
    total = 0
    for algo, n_exp in (("LOGREG", 8), ("RF", 1440), ("XGB", 480), ("MLP", 72)):
        confs = spec["grids"][algo]["configurations"]
        names = [a for a, _ in GRID_AXES[algo]]
        mine = []
        for combo in itertools.product(*[v for _, v in GRID_AXES[algo]]):
            for imb in ("smote", "weight"):
                hp = dict(zip(names, combo))
                if algo == "MLP":
                    hp["epochs"] = 100
                mine.append((len(mine), f"{algo}:{len(mine):05d}", imb, json.dumps(hp, sort_keys=True)))
        theirs = [(c["grid_position"], c["config_id"], c["imbalance"], json.dumps(c["hyperparameters"], sort_keys=True))
                  for c in confs]
        check(f"grid {algo}: {n_exp} configurations, == the literal E08 nesting (order, ids, arms, hyperparameters)",
              len(confs) == n_exp == len(mine) and mine == theirs, "identical" if mine == theirs else "DIFFERS", n_exp)
        keys = [tie_break_key(algo, c["hyperparameters"], c["imbalance"], c["grid_position"]) for c in confs]
        typed = all(isinstance(x, (int, float)) and not isinstance(x, bool) for c in confs for x in c["tie_break_key"])
        check(f"spec tie_break_key of {algo} is typed-numeric and equals the frozen key definition",
              typed and [tuple(float(x) for x in k) for k in keys]
              == [tuple(float(x) for x in c["tie_break_key"]) for c in confs], "identical" if typed else "NOT NUMERIC")
        check(f"tie_break_key is a TOTAL order on grid {algo}", len(set(keys)) == len(confs),
              f"{len(set(keys))}/{len(confs)} distinct", f"{len(confs)}/{len(confs)}")
        total += len(confs)
    check("total configurations per dataset (all four grids) == 2,000", total == 2000, total, 2000)

    # -- the final inner split and SMOTE plan (read, never regenerated)
    ds_list = spec["frozen_order"]["datasets"]
    split = read_rows(CKPT / "e04_split" / "SPLIT_MANIFEST.csv")
    train, test, ycls = {}, {}, {}
    for r in split:
        (test if r["split"] == "TEST" else train).setdefault(r["dataset_id"], set()).add(int(r["wyscout_id"]))
        ycls[(r["dataset_id"], int(r["wyscout_id"]))] = r["final_class"]
    fin = {}
    for r in read_rows(CKPT / "e05_folds" / "INNER_SPLIT_FINAL.csv"):
        fin.setdefault(r["dataset_id"], {}).setdefault(r["role"], set()).add(int(r["wyscout_id"]))
    check("INNER_SPLIT_FINAL.csv present for all 16 datasets", sorted(fin) == sorted(ds_list), len(fin), 16)
    check("INNER_TRAIN and INNER_VAL disjoint and their union == manifest TRAIN, every dataset",
          all(not (fin[d]["INNER_TRAIN"] & fin[d]["INNER_VAL"]) and fin[d]["INNER_TRAIN"] | fin[d]["INNER_VAL"]
              == train[d] for d in ds_list), "all 16" if fin else "-", "all 16")
    check("no TEST id in INNER_SPLIT_FINAL", not any((fin[d]["INNER_TRAIN"] | fin[d]["INNER_VAL"]) & test[d]
                                                     for d in ds_list), 0, 0)
    check("every class present in INNER_VAL, every dataset",
          all({ycls[(d, i)] for i in fin[d]["INNER_VAL"]} == {"Regular", "Elite", "Superstar"} for d in ds_list),
          "all 16", "all 16")
    kd = {r["dataset_id"]: int(r["k_neighbors"]) for r in read_rows(CKPT / "e05_folds" / "smote_neighborhood.csv")}
    check("k_D from smote_neighborhood.csv: GK 4, others 5",
          len(kd) == 16 and all(kd[d] == (4 if d.startswith("GK") else 5) for d in ds_list),
          {d: kd[d] for d in ds_list[::4]}, "GK 4 / 5")
    mism = []
    for d in ds_list:
        with open(CKPT / "e02_modeling_data" / "modeling" / f"{d}_X.csv", encoding="utf-8-sig", newline="") as fh:
            head = next(csv.reader(fh))
        pos, hz = d.split("_", 1)
        if head[0] != "wyscout_id" or len(head) - 1 != EXPECTED_CANDIDATES[pos][HORIZONS.index(hz)]:
            mism.append((d, len(head) - 1))
    check("every dataset starts from its EXACT horizon-specific candidate count", not mism, f"{len(mism)} {mism}", 0)

    # -- scale
    pairs = all_pairs(spec)
    fits = sum(spec["grids"][a]["grid_size"] for _, a in pairs)
    check("pairs == 64", len(pairs) == 64, len(pairs), 64)
    check("final tuning fits == 32,000", fits == 32000, fits, 32000)
    check("total fitted models == 32,064", fits + len(pairs) == 32064, fits + len(pairs), 32064)

    # -- the two-module construction
    ga = [p.name for p in import_graph(PHASE_A)]
    check("Phase A import graph contains neither Phase B nor the gate", "e10_phase_b.py" not in ga
          and "e10_gate.py" not in ga, ga)
    gb = [p.name for p in import_graph(PHASE_B)]
    check("Phase B imports the pre-TEST gate (it re-runs the gate itself)", "e10_gate.py" in gb, gb)
    check("SEAL intact: no test_evaluation_log.csv and no prediction file",
          not (OUT / "test_evaluation_log.csv").exists() and not list((OUT / "predictions").glob("*"))
          if (OUT / "predictions").exists() else not (OUT / "test_evaluation_log.csv").exists(), "intact")

    ok = all(r["verdict"] == "PASS" for r in res)
    write_json(AUDIT / "E10_PREFLIGHT.json", {"utc": utc_now(), "verdict": "PASS" if ok else "FAIL",
                                              "n_assertions": len(res),
                                              "n_failures": sum(r["verdict"] == "FAIL" for r in res),
                                              "assertions": res})
    if ok and not (RUN_DIR / "RUN_IDENTITY.json").exists():
        write_json(RUN_DIR / "RUN_IDENTITY.json", {
            "representation_id": "NORMALIZED", "researcher": "Sagi Horowitz",
            "stages": ["E10", "E11", "E12", "E13", "E14", "E15", "E16", "E17", "E18", "H2B"],
            "created_utc": utc_now(),
            "authoritative_documents": {n: {"path": str(PACKAGE / "docs" / n), "sha256": PACKAGE_DIGESTS[f"docs/{n}"]}
                                        for n in ("COMPLETE_RESEARCH_PLAN.md", "EXECUTION_FROM_POOLS.md")},
            "frozen_spec_sha256": PACKAGE_DIGESTS["spec/e10_e18_frozen_spec.json"],
            "package_digests": PACKAGE_DIGESTS,
            "e10_instructions_sha256": sha256_file(PACKAGE / "SAGI_E10_EXECUTION_INSTRUCTIONS.md"),
            "artefact_naming": "<DATASET_ID>__<ALGO> (double underscore) everywhere",
            "e00_e07_checkpoint": str(CKPT), "e08_e09_checkpoint": str(E08_DIR)})
    run_log("E10", "PREFLIGHT", f"{'PASS' if ok else 'FAIL'}: {len(res)} assertions", time.perf_counter() - t0)
    print(f"\nPRE-FLIGHT: {'PASS' if ok else 'FAIL'} ({len(res)} assertions) -> audit/E10_PREFLIGHT.json")
    return ok


# ====================================================================== resume scan
def resume_scan(spec, verbose=True):
    ck = OUT / "checkpoints"
    ck.mkdir(parents=True, exist_ok=True)
    for lock in ck.glob("*.lock"):                      # no worker is alive at this point
        lock.unlink()
    for tmp in OUT.rglob("*.tmp"):
        tmp.unlink()
    valid, deleted = [], []
    for d, a in all_pairs(spec):
        stem = stem_of(d, a)
        if not any((OUT / rel).exists() for rel in (f"checkpoints/{stem}.json", f"checkpoints/{stem}.done",
                                                    f"models/{stem}.joblib",
                                                    f"final_tuning_grid/{stem}_grid_results.csv")):
            continue
        ok, why = validate_pair(OUT, stem, spec)
        if ok:
            valid.append(stem)
        else:
            delete_pair(OUT, stem)
            deleted.append((stem, why))
    if verbose:
        print(f"resume: {len(valid)} completed pairs re-validated from disk; "
              f"{len(deleted)} partial/corrupt pairs deleted (they rerun from the beginning)")
        for s, why in deleted:
            print(f"    deleted {s}: {why}")
    if deleted:
        run_log("E10", "RESUME_DELETE", "; ".join(f"{s} ({w})" for s, w in deleted))
    return valid, deleted


# ====================================================================== progress
def progress(spec):
    algos = spec["frozen_order"]["algorithms"]
    done = {a: 0 for a in algos}
    total = {a: 0 for a in algos}
    secs = {a: [] for a in algos}
    for d, a in all_pairs(spec):
        stem = stem_of(d, a)
        total[a] += 1
        if (OUT / "checkpoints" / f"{stem}.done").exists():
            done[a] += 1
            try:
                secs[a].append(json.loads((OUT / "checkpoints" / f"{stem}.json").read_text(encoding="utf-8"))
                               ["wall_seconds"])
            except Exception:
                pass
    remaining = sum(((sum(secs[a]) / len(secs[a])) if secs[a] else SEC_PER_PAIR_PLAN[a]) * (total[a] - done[a])
                    for a in algos)
    failed = [stem_of(d, a) for d, a in all_pairs(spec) if failure_count(stem_of(d, a)) >= MAX_ATTEMPTS
              and not (OUT / "checkpoints" / f"{stem_of(d, a)}.done").exists()]
    return done, total, remaining, failed, {a: bool(secs[a]) for a in algos}


def heartbeats():
    out = []
    d = LOGS / "heartbeat"
    for p in sorted(d.glob("w*.json")) if d.exists() else []:
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            pass
    return out


def print_status(spec, workers=None, alive_pids=None):
    done, total, remaining, failed, measured = progress(spec)
    nd, nt = sum(done.values()), sum(total.values())
    per = " ".join(f"{a} {done[a]}/{total[a]}" for a in done)
    w = max(1, workers or 1)
    est = " (E08-based estimate)" if not all(measured[a] for a in done if done[a] < total[a]) else ""
    print(f"[{time.strftime('%H:%M:%S')}] {nd}/{nt} pairs ({100 * nd / nt:.1f}%) | {per} | "
          f"left ~{fmt_h(remaining)} compute, ~{fmt_h(remaining / w)} wall at {w} worker(s){est}")
    for hb in heartbeats():
        if alive_pids is not None and hb.get("pid") not in alive_pids:
            continue
        age = time.time() - hb.get("epoch", time.time())
        cfg = f"{hb.get('configs_done')}/{hb.get('grid_size')}" if hb.get("grid_size") else "starting"
        warn = "   <-- no config advanced for %s" % fmt_h(age) if age > 3600 else ""
        mem = f", {hb['rss_mb']:.0f} MB" if hb.get("rss_mb") else ""
        print(f"      w{hb.get('worker')}: {hb.get('pair')} config {cfg}{mem}{warn}")
    if failed:
        print(f"      {len(failed)} pair(s) failed {MAX_ATTEMPTS} times and are skipped: {failed[:5]} - see logs/failures/")
    return nd, nt, failed


# ====================================================================== run (supervisor)
def launch(worker_id, args, queue):
    (LOGS / "workers").mkdir(parents=True, exist_ok=True)
    log = open(LOGS / "workers" / f"w{worker_id}.log", "a", encoding="utf-8")
    log.write(f"\n===== launch {utc_now()} =====\n")
    log.flush()
    p = subprocess.Popen([sys.executable, str(PHASE_A), "--worker-id", str(worker_id), "--max-pairs",
                          str(args.max_pairs_per_worker), "--rss-limit-mb", str(args.rss_limit_mb), "--queue", *queue],
                         stdout=log, stderr=subprocess.STDOUT, env=child_env(), cwd=str(CODE))
    p._log = log
    return p


def cmd_run(args):
    spec = load_spec()
    if (OUT / "test_evaluation_log.csv").exists():
        print("The seal is already broken (test_evaluation_log.csv exists). Phase A must never run again.")
        return 1
    if STOP_FILE.exists():
        STOP_FILE.unlink()
        print("removed an old STOP_REQUESTED file from the previous session")
    if not preflight(verbose=False):
        print("PRE-FLIGHT FAILED - not launching. Run `python run_e10.py preflight` to see which assertion.")
        return 1
    shutil.rmtree(LOGS / "heartbeat", ignore_errors=True)
    resume_scan(spec)
    queue = exec_queue(spec)
    run_log("E10", "PHASE_A_START", f"workers={args.workers}")
    print(f"\nlaunching {args.workers} worker(s). To stop cleanly: `python run_e10.py stop` in another terminal "
          f"(or create {STOP_FILE.name}). Ctrl+C also works - only the running pairs are lost.\n")
    t0 = time.perf_counter()
    workers = {i: launch(i, args, queue) for i in range(args.workers)}
    last_print = 0.0
    try:
        while workers:
            time.sleep(5)
            for i, p in list(workers.items()):
                rc = p.poll()
                if rc is None:
                    continue
                p._log.close()
                done, total, _, failed, _ = progress(spec)
                remaining = sum(total.values()) - sum(done.values()) - len(failed)
                if rc in (2, 3) and not STOP_FILE.exists() and remaining > 0:
                    why = "after a pair failure" if rc == 2 else "to bound memory"
                    print(f"[{time.strftime('%H:%M:%S')}] worker {i} exited ({rc}) - relaunching {why}")
                    workers[i] = launch(i, args, queue)
                else:
                    if rc not in (0, 10):
                        print(f"[{time.strftime('%H:%M:%S')}] worker {i} exited with code {rc}; see logs/workers/w{i}.log")
                    del workers[i]
            if time.perf_counter() - last_print > args.status_every or not workers:
                print_status(spec, args.workers, {p.pid for p in workers.values()})
                last_print = time.perf_counter()
    except KeyboardInterrupt:
        print("\nCtrl+C - waiting for workers to exit (their running pairs are discarded and will rerun)...")
        for p in workers.values():
            try:
                p.wait(timeout=60)
            except Exception:
                p.kill()
        run_log("E10", "PHASE_A_INTERRUPTED", "Ctrl+C", time.perf_counter() - t0)
        return 130
    done, total, _, failed, _ = progress(spec)
    nd, nt = sum(done.values()), sum(total.values())
    run_log("E10", "PHASE_A_END", f"{nd}/{nt} pairs complete; stop requested={STOP_FILE.exists()}",
            time.perf_counter() - t0)
    if nd == nt:
        print("\nALL 64 PAIRS COMPLETE. Next: `python run_e10.py gate` (the PRE-TEST gate).")
    elif STOP_FILE.exists():
        print(f"\nStopped cleanly at {nd}/{nt}. Start again with `python run_e10.py run` to resume.")
    else:
        print(f"\nWorkers finished at {nd}/{nt}. {len(failed)} pair(s) exhausted {MAX_ATTEMPTS} attempts - "
              f"inspect logs/failures/, fix the cause, delete those attempt files, and run again.")
    return 0


def cmd_stop(_):
    atomic_write_text(STOP_FILE, f"stop requested {utc_now()}\n")
    print("STOP_REQUESTED written. Each worker finishes its current pair and exits; nothing is lost.")
    return 0


def cmd_status(_):
    print_status(load_spec())
    return 0


# ====================================================================== smoke test (step 5)
def run_only(stems, worker_id=99):
    return subprocess.call([sys.executable, str(PHASE_A), "--worker-id", str(worker_id), "--only", *stems],
                           env=child_env(), cwd=str(CODE))


def cmd_smoke(args):
    spec = load_spec()
    ds, algo = args.pair.split(":")
    stem = stem_of(ds, algo)
    t0 = time.perf_counter()
    print(f"smoke test {stem} (Phase A only): (1) run")
    delete_pair(OUT, stem)
    if run_only([stem]) != 0:
        print("smoke test FAILED: first run did not complete - see e10_final_models/logs/failures/")
        return 1
    ok1, why1 = validate_pair(OUT, stem, spec)
    first = json.loads((OUT / "checkpoints" / f"{stem}.json").read_text(encoding="utf-8"))
    grid1 = (OUT / "final_tuning_grid" / f"{stem}_grid_results.csv").read_bytes()
    print(f"(2) validate the bundle from disk: {why1}")
    removed = delete_pair(OUT, stem)
    print(f"(3) DELETE: {len(removed)} artefacts removed")
    print("(4) rerun from scratch")
    if run_only([stem]) != 0:
        print("smoke test FAILED: rerun did not complete")
        return 1
    ok2, why2 = validate_pair(OUT, stem, spec)
    second = json.loads((OUT / "checkpoints" / f"{stem}.json").read_text(encoding="utf-8"))
    grid2 = (OUT / "final_tuning_grid" / f"{stem}_grid_results.csv").read_bytes()
    diffs = [k for k in ("config_id", "imbalance", "inner_score", "n_tied_at_top", "feature_set_sha")
             if first["winner"][k] != second["winner"][k]]
    if first["feature_set"] != second["feature_set"]:
        diffs.append("feature_set")
    if grid1 != grid2:
        diffs.append("persisted grid bytes")
    verdict = ok1 and ok2 and not diffs
    write_json(AUDIT / "E10_SMOKE_TEST.json", {
        "utc": utc_now(), "pair": stem, "phase": "A only - no TEST row read", "first_run_valid": why1,
        "deleted_artefacts": removed, "rerun_valid": why2, "differences": diffs,
        "audit_09A": second["audit_09A"]["verdict"], "reload_check": second["reload_check"],
        "wall_seconds_first": first["wall_seconds"], "wall_seconds_rerun": second["wall_seconds"],
        "verdict": "PASS" if verdict else "FAIL"})
    run_log("E10", "SMOKE_TEST", f"{stem}: {'PASS' if verdict else 'FAIL'}", time.perf_counter() - t0)
    print(f"(5) compare winner, selected set and the full persisted grid: {len(diffs)} differences {diffs}")
    print(f"SMOKE TEST {'PASS' if verdict else 'FAIL'} -> audit/E10_SMOKE_TEST.json")
    return 0 if verdict else 1


# ====================================================================== gate / phase B / verify / validate
def cmd_gate(_):
    from e10_gate import run_gate
    t0 = time.perf_counter()
    v, rows = run_gate(verbose=True, write=True)
    n_fail = sum(r["verdict"] == "FAIL" for r in rows)
    run_log("E10", "PRETEST_GATE", f"{v}: {len(rows)} assertions, {n_fail} failures", time.perf_counter() - t0)
    print(f"\nE10 PRE-TEST GATE: {v} ({len(rows)} assertions, {n_fail} failures) -> audit/E10_PRETEST_GATE.json")
    if v != "PASS":
        print("STOP. Do not read the test set. Fix the cause, rerun the affected pairs, re-run the gate.")
    return 0 if v == "PASS" else 1


def cmd_phase_b(_):
    t0 = time.perf_counter()
    log = RUN_DIR / "logs" / "E10_phase_b_console.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.Popen([sys.executable, str(PHASE_B)], env=child_env(), cwd=str(CODE),
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                         errors="replace")
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(f"\n===== phase B {utc_now()} =====\n")
        for line in p.stdout:
            if "WARNING" in line or "oneDNN" in line or "retracing" in line or "super().__init__" in line:
                fh.write(line)
                continue
            sys.stdout.write(line)
            fh.write(line)
    rc = p.wait()
    run_log("E10", "PHASE_B", f"exit {rc}", time.perf_counter() - t0)
    return rc


def cmd_verify(_):
    return subprocess.call([sys.executable, str(PHASE_B), "--verify-only"], env=child_env(), cwd=str(CODE))


def cmd_validate(_):
    t0 = time.perf_counter()
    rc = subprocess.call([sys.executable, str(PACKAGE / "spec" / "validate_e10.py"), str(RUN_DIR),
                          "--e07root", str(CKPT)], cwd=str(RUN_DIR))
    run_log("E10", "VALIDATE", f"spec/validate_e10.py exit {rc}", time.perf_counter() - t0)
    return rc


# ====================================================================== cli
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight")
    s = sub.add_parser("smoke-test")
    s.add_argument("pair", help="DATASET:ALGO, e.g. GK_RS1:LOGREG")
    r = sub.add_parser("run")
    r.add_argument("--workers", type=int, default=3, help="parallel worker processes (performance only)")
    r.add_argument("--max-pairs-per-worker", type=int, default=3, help="recycle a worker after this many pairs")
    r.add_argument("--rss-limit-mb", type=float, default=2500, help="recycle a worker above this private memory")
    r.add_argument("--status-every", type=float, default=300, help="seconds between progress lines")
    sub.add_parser("stop")
    sub.add_parser("status")
    sub.add_parser("gate")
    sub.add_parser("phase-b")
    sub.add_parser("verify")
    sub.add_parser("validate")
    a = ap.parse_args()
    for d in (AUDIT, LOGS, OUT):
        d.mkdir(parents=True, exist_ok=True)
    return {"preflight": lambda _: 0 if preflight() else 1, "smoke-test": cmd_smoke, "run": cmd_run,
            "stop": cmd_stop, "status": cmd_status, "gate": cmd_gate, "phase-b": cmd_phase_b,
            "verify": cmd_verify, "validate": cmd_validate}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
