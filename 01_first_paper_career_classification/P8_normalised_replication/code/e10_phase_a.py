"""
NORMALIZED E10 PHASE A -- steps (a)-(d). EXECUTION_FROM_POOLS.md E10; SAGI_E10_EXECUTION_INSTRUCTIONS.md 4, 5.

THIS MODULE CANNOT REACH THE SEALED TEST SET.
    * X is reduced to the manifest TRAIN rows immediately after parsing, before any value is used;
    * every id list it resolves is routed through TestGuard, which RAISES on a TEST id, so a leak is a crash,
      not a silent contamination;
    * it never predicts on anything but TRAIN rows (inner validation, and the reload check on TRAIN).

It is started as a worker process by run_e10.py and never by hand. One pair = (dataset_id, algorithm):

    (a) X_cand = ALL candidate columns, TRAIN rows; itr / iva READ from e05_folds/INNER_SPLIT_FINAL.csv
    (b) walk the FULL frozen grid of that algorithm (both arms), fit on itr, score macro ROC AUC OvR on iva,
        PERSIST every configuration; winner = min over (-score, tie_break_key, grid_position)
    (c) refit the winner on ALL TRAIN rows (the selector REFITS here); persist the fitted pipeline and prove
        it reloads to the same predictions (on TRAIN rows)
    (d) AUDIT 09-A against E07 - the ONLY read of E07, and it happens after (b) and (c) are complete
    then: bundle -> re-read from disk -> re-validate -> .done marker LAST (atomic)

Pipelines, fit_pipeline and the selector are IMPORTED UNCHANGED from the validated E06 code in
SAGI_NORMALIZED_E00_E07/code/. Nothing from E08/E09 is read.
"""
from __future__ import annotations

import os
import sys

sys.dont_write_bytecode = True          # never write __pycache__ into the read-only E00-E07 checkpoint

import argparse  # noqa: E402
import gc  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from pathlib import Path  # noqa: E402

CKPT = Path(__file__).resolve().parents[2] / "SAGI_NORMALIZED_E00_E07"
sys.path.insert(0, str(CKPT / "code"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import joblib  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

from e10_common import (LABELS, LOGS, MAX_ATTEMPTS, OUT, RUN_DIR, STOP_FILE, GRID_HEADER,  # noqa: E402
                        atomic_write_text, csv_text, delete_pair, failure_count, load_spec, parse_stem,
                        sha256_file, sha_ids, sha_names, stem_of, tie_break_key, utc_now, validate_pair)
from common import EXPECTED_CANDIDATES, HORIZONS, read_csv  # noqa: E402
from pipelines import Cfg, build_pipeline, fit_pipeline  # noqa: E402   # the validated E06 machinery

GLOBAL_SEED = 42
RF_RELOAD_TOL = 1e-12     # RF predict_proba sums trees across threads (n_jobs=-1): ~1e-16 run-to-run jitter


class TestIdLeak(AssertionError):
    pass


class TestGuard:
    """Every id list Phase A resolves passes through here. A TEST id is a crash."""

    def __init__(self, test_ids):
        self._test = {d: frozenset(int(i) for i in s) for d, s in test_ids.items()}
        self.n_checks = 0

    def check(self, ds, ids, what):
        self.n_checks += 1
        hit = self._test[ds].intersection(int(i) for i in ids)
        if hit:
            raise TestIdLeak(f"{ds}: {len(hit)} TEST id(s) reached Phase A via {what}")
        return ids


# ====================================================================== the frozen spec and grids
def frozen_grid(spec, algo):
    out = []
    for c in spec["grids"][algo]["configurations"]:
        hp = c["hyperparameters"]
        out.append({"grid_position": int(c["grid_position"]), "config_id": c["config_id"],
                    "imbalance": c["imbalance"], "hyperparameters": hp,
                    "key": tie_break_key(algo, hp, c["imbalance"], int(c["grid_position"]))})
    return out


def cfg_of(algo, c):
    params = dict(c["hyperparameters"])
    params.pop("epochs", None)              # fixed at 100 inside make_model (PLAN 12.4), not a grid axis
    return Cfg(algorithm=algo, imbalance=c["imbalance"], params=params)


# ====================================================================== frozen inputs (TRAIN only)
class Inputs:
    def __init__(self, spec):
        self.spec = spec
        self.datasets = spec["frozen_order"]["datasets"]
        sm = read_csv(CKPT / "e05_folds" / "smote_neighborhood.csv").set_index("dataset_id")
        self.k_d = {d: int(sm.loc[d, "k_neighbors"]) for d in self.datasets}
        man = read_csv(CKPT / "e04_split" / "SPLIT_MANIFEST.csv")
        test = {d: set(man[(man.dataset_id == d) & (man.split == "TEST")].wyscout_id.astype(int))
                for d in self.datasets}
        self.train_ids = {d: np.array(sorted(man[(man.dataset_id == d) & (man.split == "TRAIN")]
                                             .wyscout_id.astype(int)), dtype=np.int64) for d in self.datasets}
        self.guard = TestGuard(test)
        del man, test                                   # only the guard keeps the TEST ids, as a blacklist
        fin = read_csv(CKPT / "e05_folds" / "INNER_SPLIT_FINAL.csv")
        self.final_split = {}
        for d in self.datasets:
            f = fin[fin.dataset_id == d]
            pick = lambda role: np.array(sorted(f[f.role == role].wyscout_id.astype(int)), dtype=np.int64)
            self.final_split[d] = (pick("INNER_TRAIN"), pick("INNER_VAL"))
        self._data = {}

    def ids(self, ds):
        itr, iva = self.final_split[ds]
        tr = self.train_ids[ds]
        self.guard.check(ds, itr, "INNER_SPLIT_FINAL INNER_TRAIN")
        self.guard.check(ds, iva, "INNER_SPLIT_FINAL INNER_VAL")
        self.guard.check(ds, tr, "SPLIT_MANIFEST TRAIN")
        return itr, iva, tr

    def data(self, ds):
        """X (all candidate columns) and y on the manifest TRAIN rows only. TEST rows are discarded right after
        parsing, before any value is used; the kept index is then re-checked by the guard."""
        if ds not in self._data:
            self._data.clear()
            X = read_csv(CKPT / "e02_modeling_data" / "modeling" / f"{ds}_X.csv").set_index("wyscout_id")
            y = read_csv(CKPT / "e02_modeling_data" / "modeling" / f"{ds}_y.csv").set_index("wyscout_id")
            if not X.index.equals(y.index):
                raise AssertionError(f"{ds}: X and y row order differ")
            keep = X.index.isin(self.train_ids[ds])
            X, y = X[keep], y.final_class_encoded[keep].astype(int)
            self.guard.check(ds, X.index, "X rows retained after parsing")
            if set(X.index.astype(int)) != set(self.train_ids[ds]):
                raise AssertionError(f"{ds}: retained X rows != manifest TRAIN ids")
            self._data[ds] = (X, y)
        return self._data[ds]


# ====================================================================== AUDIT 09-A (the only E07 read)
def audit_09a(ds, selected):
    """EXECUTION_FROM_POOLS.md E10 (d). Reads E07 final_feature_sets.json + feature_set_checksums.txt.
    Called only AFTER tuning and the final refit are complete: Table B never influences (b) or (c)."""
    e07 = CKPT / "e07_feature_sets"
    sets = json.loads((e07 / "final_feature_sets.json").read_text(encoding="utf-8"))
    sums = {}
    for line in (e07 / "feature_set_checksums.txt").read_text(encoding="utf-8-sig").splitlines():
        tk = line.split()
        if len(tk) == 3 and not line.lstrip().startswith("#"):
            sums[tk[0]] = (int(tk[1]), tk[2])
    final_set = list(sets[ds])
    n_e07, e07_sha = sums[ds]
    final_sha = sha_names(selected)
    r = {"n_selected_final": len(selected), "n_selected_e07": len(final_set), "n_selected_e07_checksum_file": n_e07,
         "members_match": list(selected) == final_set,           # same members AND same order
         "checksum_match": final_sha == e07_sha, "final_sha256": final_sha, "e07_sha256": e07_sha,
         "e07_json_sha256_of_sorted": sha_names(final_set)}
    r["verdict"] = "PASS" if (r["members_match"] and r["checksum_match"] and n_e07 == len(final_set)
                              and r["e07_json_sha256_of_sorted"] == e07_sha) else "FAIL"
    return r


# ====================================================================== one pair
def run_pair(inp, ds, algo, out_dir, heartbeat=None):
    t0 = time.perf_counter()
    started = utc_now()
    spec = inp.spec
    stem = stem_of(ds, algo)
    k_d = inp.k_d[ds]
    pos, hz = ds.split("_", 1)
    X, y = inp.data(ds)
    feats = list(X.columns)
    itr, iva, tr = inp.ids(ds)

    checks = {
        "inner_union_equals_train": set(itr) | set(iva) == set(tr),
        "inner_train_val_disjoint": not (set(itr) & set(iva)),
        "all_ids_in_train_rows": set(tr) <= set(X.index.astype(int)),
        "ids_ascending": all(bool(np.all(np.diff(a) > 0)) for a in (itr, iva, tr)),
        "candidates_match_frozen_count":
            len(feats) == EXPECTED_CANDIDATES[pos][HORIZONS.index(hz)],
        "every_class_in_inner_val": set(y.loc[iva]) == set(LABELS),
        "test_guard_active": inp.guard.n_checks > 0,
    }
    bad = [k for k, v in checks.items() if not v]
    if bad:
        raise AssertionError(f"{stem}: structure/leakage assertion failed: {bad}")

    X_itr, y_itr = X.loc[itr], y.loc[itr].to_numpy()
    X_iva, y_iva = X.loc[iva], y.loc[iva].to_numpy()

    # ---- (b) tune: the FULL grid x BOTH arms, scored on the FINAL inner split ONLY
    grid = frozen_grid(spec, algo)
    grid_size = int(spec["grids"][algo]["grid_size"])
    scored = []
    inner_sets = set()
    is_mlp = algo == "MLP"
    if is_mlp:
        import keras
    last_hb = 0.0
    for i, c in enumerate(grid):
        cfg = cfg_of(algo, c)
        pipe = build_pipeline(cfg, k_d, feats)
        fit_pipeline(pipe, X_itr, y_itr, cfg)
        s = float(roc_auc_score(y_iva, pipe.predict_proba(X_iva), multi_class="ovr", average="macro",
                                labels=LABELS))
        if not math.isfinite(s):
            raise AssertionError(f"{stem}: non-finite inner score at {c['config_id']}")
        inner_sets.add(tuple(pipe.named_steps["select"].selected_))
        scored.append((-s, c["key"], c["grid_position"], c, s))
        del pipe
        if is_mlp:
            keras.backend.clear_session()
        if heartbeat and (time.perf_counter() - last_hb > 5 or i + 1 == len(grid)):
            heartbeat(stem, i + 1, grid_size)
            last_hb = time.perf_counter()

    if len(scored) != grid_size:                                      # structural: never a partial grid
        raise AssertionError(f"{stem}: GRID INCOMPLETE {len(scored)}/{grid_size}")
    best = min(scored, key=lambda t: (t[0], t[1], t[2]))              # min over the WHOLE collection
    bc, bs = best[3], best[4]
    n_tied = sum(1 for t in scored if t[4] == bs)
    tune_wall = time.perf_counter() - t0

    # ---- persist the COMPLETE tuning grid (mandatory at E10, a hard pre-TEST gate)
    grid_rel = f"final_tuning_grid/{stem}_grid_results.csv"
    atomic_write_text(out_dir / grid_rel, csv_text(GRID_HEADER, [
        [ds, algo, t[3]["config_id"], t[2], t[3]["imbalance"], json.dumps(t[3]["hyperparameters"], sort_keys=True),
         repr(t[4])] for t in sorted(scored, key=lambda t: t[2])]))

    # ---- (c) refit the winner on ALL TRAIN rows (the tuned arm is preserved; the selector REFITS here)
    X_tr, y_tr = X.loc[tr], y.loc[tr].to_numpy()
    final_cfg = cfg_of(algo, bc)
    final_pipe = build_pipeline(final_cfg, k_d, feats)
    fit_pipeline(final_pipe, X_tr, y_tr, final_cfg)
    est = final_pipe.named_steps["model"]
    classes_pipe = [int(c) for c in final_pipe.classes_]
    classes_est = [int(c) for c in est.classes_]
    classes_ok = classes_pipe == LABELS and classes_est == LABELS
    if not classes_ok:
        raise AssertionError(f"{stem}: classes_ {classes_pipe} / {classes_est} != [0, 1, 2]")
    selected = list(final_pipe.named_steps["select"].selected_)
    proba_mem = np.asarray(final_pipe.predict_proba(X_tr))           # TRAIN rows only
    pred_mem = np.asarray(final_pipe.predict(X_tr)).astype(int).ravel()

    # ---- persist the fitted pipeline, then prove it reloads (TRAIN rows only)
    model_rel = f"models/{stem}.joblib"
    mpath = out_dir / model_rel
    mpath.parent.mkdir(parents=True, exist_ok=True)
    tmp = mpath.with_name(mpath.name + ".tmp")
    with open(tmp, "wb") as fh:
        joblib.dump(final_pipe, fh)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, mpath)
    del final_pipe, est
    if is_mlp:
        keras.backend.clear_session()
    gc.collect()
    re = joblib.load(mpath)
    proba_re = np.asarray(re.predict_proba(X_tr))
    pred_re = np.asarray(re.predict(X_tr)).astype(int).ravel()
    dev = float(np.max(np.abs(proba_re - proba_mem)))
    reload = {"rows": "TRAIN", "n_rows": int(len(tr)), "dtype": str(proba_re.dtype),
              "max_abs_proba_diff": dev, "bit_identical": bool(np.array_equal(proba_re, proba_mem)),
              "predictions_identical": bool(np.array_equal(pred_re, pred_mem)),
              "selected_identical": list(re.named_steps["select"].selected_) == selected,
              "classes_identical": [int(c) for c in re.named_steps["model"].classes_] == LABELS,
              "max_abs_rowsum_dev_train": float(np.max(np.abs(proba_re.sum(axis=1) - 1.0))),
              "rule": "bit-identical" if algo != "RF" else f"max diff <= {RF_RELOAD_TOL} (threaded tree sum)"}
    if algo == "RF":
        reload["n_trees"] = len(re.named_steps["model"].estimators_)
        reload["pass"] = (dev <= RF_RELOAD_TOL and reload["predictions_identical"] and reload["selected_identical"]
                          and reload["classes_identical"])
    else:
        reload["pass"] = (reload["bit_identical"] and reload["predictions_identical"]
                          and reload["selected_identical"] and reload["classes_identical"])
    del re
    if is_mlp:
        keras.backend.clear_session()
    gc.collect()
    if not reload["pass"]:
        raise AssertionError(f"{stem}: persisted model does not reload faithfully {reload}")

    # ---- (d) AUDIT 09-A, hard
    a9 = audit_09a(ds, selected)
    if a9["verdict"] != "PASS":
        raise AssertionError(f"{stem}: AUDIT 09-A FAILED {a9}")

    digests = {grid_rel: sha256_file(out_dir / grid_rel), model_rel: sha256_file(mpath)}
    wall = time.perf_counter() - t0
    winner = {
        "dataset_id": ds, "algorithm": algo, "config_id": bc["config_id"], "grid_position": bc["grid_position"],
        "imbalance": bc["imbalance"], "hyperparameters": json.dumps(bc["hyperparameters"], sort_keys=True),
        "inner_score": bs, "n_tied_at_top": n_tied, "tie_break_applied": n_tied > 1,
        "n_configs_evaluated": len(scored), "grid_size": grid_size, "smote_k_neighbors": k_d,
        "n_candidates": len(feats), "n_selected": len(selected), "feature_set_sha": sha_names(selected),
    }
    bundle = {
        "schema": "sagi_e10_phaseA_bundle_v1", "stem": stem, "dataset_id": ds, "algorithm": algo,
        "position": pos, "horizon": hz, "utc_started": started, "utc_completed": utc_now(), "pid": os.getpid(),
        "winner": winner, "feature_set": selected,
        "inner_fit_selected_sets_distinct": len(inner_sets),
        "inner_fit_selected": list(next(iter(inner_sets))) if len(inner_sets) == 1 else None,
        "audit_09A": a9, "classes_ok": classes_ok, "classes_pipeline": classes_pipe, "classes_estimator": classes_est,
        "reload_check": reload, "leakage_checks": checks, "test_guard_checks": inp.guard.n_checks,
        "ids": {"n_inner_train": int(len(itr)), "n_inner_val": int(len(iva)), "n_train": int(len(tr)),
                "sha_inner_train": sha_ids(itr), "sha_inner_val": sha_ids(iva), "sha_train": sha_ids(tr)},
        "wall_seconds": round(wall, 3), "tune_wall_seconds": round(tune_wall, 3), "seed": GLOBAL_SEED,
        "files": digests,
    }
    bpath = out_dir / "checkpoints" / f"{stem}.json"
    atomic_write_text(bpath, json.dumps(bundle, indent=1) + "\n")
    ok, why = validate_pair(out_dir, stem, spec, require_marker=False)          # RE-READ from disk
    if not ok:
        raise AssertionError(f"{stem}: bundle failed re-validation from disk: {why}")
    atomic_write_text(out_dir / "checkpoints" / f"{stem}.done",                  # marker LAST
                      json.dumps({"bundle_sha256": sha256_file(bpath), "utc": utc_now()}) + "\n")
    return bundle


# ====================================================================== worker process
def rss_mb():
    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
                        ("PrivateUsage", ctypes.c_size_t)]
        k32 = ctypes.WinDLL("kernel32")
        psapi = ctypes.WinDLL("psapi")
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
        pmc = PMC()
        pmc.cb = ctypes.sizeof(PMC)
        if not psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb):
            return None
        return pmc.PrivateUsage / 2 ** 20
    except Exception:
        return None


def _environment():
    import importlib.metadata as md
    import platform
    import tensorflow as tf
    try:
        tf.config.experimental.enable_op_determinism()
        det = "success"
    except Exception as e:
        det = f"raised {type(e).__name__}: {e}"
    libs = {}
    for dist in ("numpy", "pandas", "scikit-learn", "scipy", "imbalanced-learn", "xgboost", "tensorflow",
                 "keras", "scikeras", "joblib", "matplotlib"):
        try:
            libs[dist] = md.version(dist)
        except Exception as e:
            libs[dist] = f"unavailable: {e}"
    return {
        "python": sys.version, "python_executable": sys.executable, "libraries": libs,
        "os": platform.platform(), "machine": platform.machine(), "logical_cores_os_cpu_count": os.cpu_count(),
        "n_jobs_in_force": {"RF": -1, "XGB": -1, "resolves_to": os.cpu_count()},
        "tf_intra_op_threads": tf.config.threading.get_intra_op_parallelism_threads(),
        "tf_inter_op_threads": tf.config.threading.get_inter_op_parallelism_threads(),
        "tf_threads_note": "not set (TensorFlow default), unchanged for the whole run",
        "tf_visible_gpus": [str(g) for g in tf.config.list_physical_devices("GPU")],
        "enable_op_determinism": det, "PYTHONHASHSEED": os.environ.get("PYTHONHASHSEED"),
        "CUDA_VISIBLE_DEVICES": os.environ.get("CUDA_VISIBLE_DEVICES"),
        "seeds": {"global": 42, "estimator_random_state": 42, "smote_random_state": 42,
                  "mlp_reseed_before_each_fit": 42},
    }


def worker_main(a):
    if os.environ.get("PYTHONHASHSEED") != "42" or os.environ.get("CUDA_VISIBLE_DEVICES") != "-1":
        raise SystemExit("worker must be started by run_e10.py (PYTHONHASHSEED=42, CUDA_VISIBLE_DEVICES=-1)")
    out_dir = Path(a.out_dir) if a.out_dir else OUT
    tag = f"w{a.worker_id}_{os.getpid()}"
    atomic_write_text(LOGS / "worker_env" / f"{tag}.json", json.dumps(_environment(), indent=1) + "\n")
    spec = load_spec()
    inp = Inputs(spec)
    hb_path = LOGS / "heartbeat" / f"w{a.worker_id}.json"

    def heartbeat(stem, done, total):
        try:                    # best effort: on Windows the rename fails while the supervisor reads the file
            atomic_write_text(hb_path, json.dumps({"pid": os.getpid(), "worker": a.worker_id, "pair": stem,
                                                   "configs_done": done, "grid_size": total, "utc": utc_now(),
                                                   "epoch": time.time(), "rss_mb": rss_mb()}) + "\n")
        except OSError:
            pass

    todo = a.only if a.only else a.queue
    n_done = 0
    for stem in todo:
        if not a.only:
            if STOP_FILE.exists():
                print(f"[{utc_now()}] STOP_REQUESTED found - exiting cleanly", flush=True)
                return 10
            if (out_dir / "checkpoints" / f"{stem}.done").exists():
                continue
            if failure_count(stem) >= MAX_ATTEMPTS:
                continue
        lock = out_dir / "checkpoints" / f"{stem}.lock"
        lock.parent.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
        except FileExistsError:
            if a.only:
                raise SystemExit(f"{stem} is locked by another worker")
            continue
        try:
            delete_pair(out_dir, stem)                       # never resume a partial pair
            heartbeat(stem, 0, None)
            print(f"[{utc_now()}] START {stem}", flush=True)
            b = run_pair(inp, *parse_stem(stem), out_dir, heartbeat)
            print(f"[{utc_now()}] DONE  {stem}  winner {b['winner']['config_id']} "
                  f"inner {b['winner']['inner_score']:.4f}  AUDIT 09-A {b['audit_09A']['verdict']}  "
                  f"{b['wall_seconds']:.0f}s", flush=True)
        except KeyboardInterrupt:
            delete_pair(out_dir, stem)
            lock.unlink(missing_ok=True)
            return 130
        except BaseException as e:                         # MemoryError, assertion, TestIdLeak, ...
            delete_pair(out_dir, stem)
            d = LOGS / "failures"
            d.mkdir(parents=True, exist_ok=True)
            n = failure_count(stem) + 1
            (d / f"{stem}__attempt{n}.txt").write_text(
                f"utc {utc_now()}\npid {os.getpid()}\n{type(e).__name__}: {e}\n\n{traceback.format_exc()}",
                encoding="utf-8")
            print(f"[{utc_now()}] FAIL  {stem}  attempt {n}: {type(e).__name__}: {e}", flush=True)
            lock.unlink(missing_ok=True)
            return 2                                        # recycle the process after any failure
        lock.unlink(missing_ok=True)
        n_done += 1
        r = rss_mb()
        if not a.only and (n_done >= a.max_pairs or (r is not None and r > a.rss_limit_mb)):
            print(f"[{utc_now()}] recycling worker after {n_done} pairs (private memory {r or 0:.0f} MB)", flush=True)
            return 3                                        # recycled BETWEEN pairs, never mid-pair
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="E10 Phase A worker - started by run_e10.py, not by hand")
    ap.add_argument("--worker-id", type=int, default=0)
    ap.add_argument("--max-pairs", type=int, default=3)
    ap.add_argument("--rss-limit-mb", type=float, default=2500)
    ap.add_argument("--queue", nargs="*", default=[], help="pair stems in execution order")
    ap.add_argument("--only", nargs="*", default=None, help="run exactly these pair stems")
    ap.add_argument("--out-dir", default=None)
    sys.exit(worker_main(ap.parse_args()))
