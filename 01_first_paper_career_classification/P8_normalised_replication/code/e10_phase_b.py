"""
NORMALIZED E10 PHASE B -- steps (e)-(f). EXECUTION_FROM_POOLS.md E10; SAGI_E10_EXECUTION_INSTRUCTIONS.md 4, 5, 6.2.

A SEPARATE module from Phase A. Before anything else it RE-RUNS the pre-TEST gate itself (e10_gate.run_gate) and
refuses to proceed on anything but a fresh PASS. Only then does it open the sealed TEST rows.

    for each of the 64 pairs, in the frozen order:
        refuse if test_evaluation_log.csv already has a row for the pair (WRITE-ONCE: never a 2nd evaluation)
        load the PERSISTED Phase A pipeline (its sha256 must equal the bundle's)
        y_pred  = pipe.predict(X_cand[TEST])
        y_proba = pipe.predict_proba(X_cand[TEST])          # ONE evaluation, ever
        the dtype-aware numerical-integrity gate (never renormalizes, clips or rounds)
        persist the predictions, then append ONE row to test_evaluation_log.csv

    then, FROM THE PERSISTED PREDICTIONS ONLY: every PLAN 14.2 metric, the confusion matrices, TABLE_D, the
    undefined-metric register, and the post-TEST verification (audit/E10_POSTTEST_VERIFICATION.json).

Resume rule: a pair with a log row is never touched again. A prediction file WITHOUT a log row means an
evaluation happened but was not logged -> STOP and diagnose (never re-evaluate).
"""
from __future__ import annotations

import os
import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

CKPT = Path(__file__).resolve().parents[2] / "SAGI_NORMALIZED_E00_E07"
sys.path.insert(0, str(CKPT / "code"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from e10_common import (AUDIT, CLASSES, LABELS, LOGS, OUT, RUN_DIR, all_pairs, atomic_write_text,  # noqa: E402
                        csv_text, load_spec, read_rows, sha256_file, stem_of, utc_now, write_json)
from e10_gate import run_gate  # noqa: E402

LOG_PATH = OUT / "test_evaluation_log.csv"
LOG_HEADER = ["utc", "dataset_id", "algorithm", "config_id", "n_test_rows", "sha256_of_predictions"]
PRED_HEADER = ["wyscout_id", "position", "horizon", "algorithm", "y_true", "y_pred",
               "p_Regular", "p_Elite", "p_Superstar"]
PROV_PATH = AUDIT / "E10_GATE_PROVENANCE.json"


class SealStop(Exception):
    pass


def logged_pairs():
    if not LOG_PATH.exists():
        return []
    return [(r["dataset_id"], r["algorithm"]) for r in read_rows(LOG_PATH)]


def append_log(row):
    """WRITE-ONCE log: append one row, fsync. Never rewritten."""
    new = not LOG_PATH.exists()
    with open(LOG_PATH, "a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        if new:
            w.writerow(LOG_HEADER)
        w.writerow(row)
        fh.flush()
        os.fsync(fh.fileno())


def probability_gate(proba, classes_):
    import numpy as np
    tol = max(1e-9, 10 * float(np.finfo(proba.dtype).eps))
    finite = bool(np.isfinite(proba).all())
    dev = float(np.max(np.abs(proba.sum(axis=1) - 1.0))) if finite else float("inf")
    g = {"dtype": str(proba.dtype), "tol": tol, "all_finite": finite,
         "min_ok": bool(finite and proba.min() >= -tol), "max_ok": bool(finite and proba.max() <= 1.0 + tol),
         "max_abs_rowsum_dev": dev if finite else None, "rowsum_ok": bool(finite and dev <= tol),
         "classes_ok": [int(c) for c in classes_] == LABELS}
    g["pass"] = all(g[k] for k in ("all_finite", "min_ok", "max_ok", "rowsum_ok", "classes_ok"))
    return g


# ====================================================================== (e) the single TEST evaluation
def evaluate(spec, gate_rows):
    import joblib
    import numpy as np
    from common import read_csv

    pairs = all_pairs(spec)
    done = logged_pairs()
    if len(done) != len(set(done)):
        raise SealStop(f"test_evaluation_log.csv already holds a duplicate row: {done}")
    man = read_csv(CKPT / "e04_split" / "SPLIT_MANIFEST.csv")
    test_ids = {d: np.array(sorted(man[(man.dataset_id == d) & (man.split == "TEST")].wyscout_id.astype(int)),
                            dtype=np.int64) for d in spec["frozen_order"]["datasets"]}

    if not PROV_PATH.exists():
        n_pre = len(gate_rows)
        write_json(PROV_PATH, {
            "utc_pretest_gate_passed": utc_now(),
            "n_assertions_before_seal_broke": n_pre,
            "n_pass_before_seal_broke": sum(r["verdict"] == "PASS" for r in gate_rows),
            "n_fail_before_seal_broke": sum(r["verdict"] == "FAIL" for r in gate_rows),
            "seal_state_assertions": [r["assertion"] for r in gate_rows if r["group"] == "SEAL"],
            "utc_first_test_read": utc_now(),
            "note": "written ONCE, immediately before the first TEST row was read, and never overwritten. "
                    "audit/E10_PRETEST_GATE.json is regenerated on every gate run and, after the seal is broken, "
                    "shows the SEAL assertions correctly flipping; this file preserves the historical count.",
            "assertions_before_seal_broke": gate_rows})

    data = {}
    n_new = 0
    for d, a in pairs:
        stem = stem_of(d, a)
        if (d, a) in done:
            continue
        pred_path = OUT / "predictions" / f"{stem}_test_pred.csv"
        if pred_path.exists():
            raise SealStop(f"{stem}: a prediction file exists without a log row - an unlogged evaluation. "
                           f"STOP and diagnose; it is NEVER re-evaluated.")
        bundle = json.loads((OUT / "checkpoints" / f"{stem}.json").read_text(encoding="utf-8"))
        mpath = OUT / "models" / f"{stem}.joblib"
        if sha256_file(mpath) != bundle["files"][f"models/{stem}.joblib"]:
            raise SealStop(f"{stem}: persisted model differs from the Phase A bundle")
        pipe = joblib.load(mpath)
        est = pipe.named_steps["model"]
        if [int(c) for c in pipe.classes_] != LABELS or [int(c) for c in est.classes_] != LABELS:
            raise SealStop(f"{stem}: classes_ != [0, 1, 2]")

        if d not in data:
            data.clear()
            X = read_csv(CKPT / "e02_modeling_data" / "modeling" / f"{d}_X.csv").set_index("wyscout_id")
            y = read_csv(CKPT / "e02_modeling_data" / "modeling" / f"{d}_y.csv").set_index("wyscout_id")
            if not X.index.equals(y.index):
                raise SealStop(f"{d}: X and y row order differ")
            te = test_ids[d]
            if not set(te) <= set(X.index.astype(int)):
                raise SealStop(f"{d}: manifest TEST ids missing from X")
            data[d] = (X.loc[te], y.final_class_encoded.loc[te].astype(int).to_numpy(), te)
        X_te, y_te, te = data[d]
        if list(X_te.columns) != list(pipe.named_steps["select"].feature_names_in_):
            raise SealStop(f"{stem}: TEST columns differ from the fitted candidate columns")

        t0 = time.perf_counter()
        y_pred = np.asarray(pipe.predict(X_te)).astype(int).ravel()            # ONE predict
        y_proba = np.asarray(pipe.predict_proba(X_te))                         # ONE predict_proba
        wall = time.perf_counter() - t0
        gate = probability_gate(y_proba, est.classes_)
        pos, hz = d.split("_", 1)
        rows = [["%d" % i, pos, hz, a, int(t), int(p)] + [repr(float(v)) for v in pr]
                for i, t, p, pr in zip(te, y_te, y_pred, y_proba)]
        atomic_write_text(pred_path, csv_text(PRED_HEADER, rows))
        append_log([utc_now(), d, a, bundle["winner"]["config_id"], len(te), sha256_file(pred_path)])
        write_json(LOGS / "test_records" / f"{stem}.json", {
            "utc": utc_now(), "stem": stem, "n_test_rows": int(len(te)), "probability_integrity": gate,
            "classes_pipeline": [int(c) for c in pipe.classes_], "classes_estimator": [int(c) for c in est.classes_],
            "predict_wall_seconds": round(wall, 3)})
        n_new += 1
        print(f"[{utc_now()}] TEST {stem}: {len(te)} rows, dtype {gate['dtype']}, "
              f"max|rowsum-1| {gate['max_abs_rowsum_dev']:.3e}, integrity {'PASS' if gate['pass'] else 'FAIL'}",
              flush=True)
        del pipe, est
        if a == "MLP":
            import keras
            keras.backend.clear_session()
        if not gate["pass"]:
            raise SealStop(f"{stem}: NUMERICAL-INTEGRITY GATE FAILED {gate} - recorded, never renormalized. STOP.")
    return n_new


# ====================================================================== (f) metrics from PERSISTED predictions
def cell_metrics(y_true, y_pred, proba):
    from sklearn.metrics import (accuracy_score, average_precision_score, precision_recall_fscore_support,
                                 roc_auc_score)
    from sklearn.preprocessing import label_binarize
    n = len(y_true)
    p, r, f, sup = precision_recall_fscore_support(y_true, y_pred, labels=LABELS, average=None, zero_division=0)
    pm, rm, fm, _ = precision_recall_fscore_support(y_true, y_pred, labels=LABELS, average="macro", zero_division=0)
    present = [bool((y_true == c).any()) for c in LABELS]
    undefined = []
    if all(present):
        roc_c = list(roc_auc_score(y_true, proba, multi_class="ovr", average=None, labels=LABELS))
        roc_m = float(roc_auc_score(y_true, proba, multi_class="ovr", average="macro", labels=LABELS))
        Y = label_binarize(y_true, classes=LABELS)
        ap_c = list(average_precision_score(Y, proba, average=None))
        ap_m = float(average_precision_score(Y, proba, average="macro"))
    else:                                      # a class absent from TEST: NaN, counted, written to the register
        roc_c, ap_c = [], []
        for j, c in enumerate(LABELS):
            yb = (y_true == c).astype(int)
            if present[j]:
                roc_c.append(float(roc_auc_score(yb, proba[:, j])))
                ap_c.append(float(average_precision_score(yb, proba[:, j])))
            else:
                roc_c.append(float("nan"))
                ap_c.append(float("nan"))
                for m in ("roc_auc", "average_precision"):
                    undefined.append((m, CLASSES[j], f"no {CLASSES[j]} positive in TEST"))
        roc_m = ap_m = float("nan")
        for m in ("roc_auc", "average_precision"):
            undefined.append((m, "macro", "a per-class value is undefined on TEST"))
    per = {"precision": (list(p), pm), "recall": (list(r), rm), "f1": (list(f), fm),
           "roc_auc": (roc_c, roc_m), "average_precision": (ap_c, ap_m)}
    rows = []
    for m in ("precision", "recall", "f1", "roc_auc", "average_precision"):
        vals, mac = per[m]
        for j, cname in enumerate(CLASSES):
            rows.append((m, cname, float(vals[j]), int(sup[j])))
        rows.append((m, "macro", float(mac), int(n)))
    rows.append(("accuracy", "macro", float(accuracy_score(y_true, y_pred)), int(n)))
    return rows, undefined


def fmt(v):
    return "NaN" if not math.isfinite(v) else repr(v)


def read_pred(path):
    import numpy as np
    rows = read_rows(path)
    ids = [int(r["wyscout_id"]) for r in rows]
    yt = np.array([int(r["y_true"]) for r in rows])
    yp = np.array([int(r["y_pred"]) for r in rows])
    pr = np.array([[float(r["p_Regular"]), float(r["p_Elite"]), float(r["p_Superstar"])] for r in rows])
    return ids, yt, yp, pr, rows


def consolidate(spec):
    from sklearn.metrics import confusion_matrix
    pairs = all_pairs(spec)
    by_class, macro, table_d, undef = [], [], [], []
    for d, a in pairs:
        stem = stem_of(d, a)
        ids, yt, yp, pr, _ = read_pred(OUT / "predictions" / f"{stem}_test_pred.csv")
        rows, und = cell_metrics(yt, yp, pr)
        for m, c, v, n in rows:
            by_class.append([d, a, m, c, fmt(v), n])
            if c == "macro":
                macro.append([d, a, m, fmt(v)])
        for m, c, r in und:
            undef.append([d, a, m, c, r])
        look = {(m, c): (v, n) for m, c, v, n in rows}
        for c in CLASSES:
            table_d.append([d, a, c] + [fmt(look[(m, c)][0]) for m in
                                        ("precision", "recall", "f1", "roc_auc", "average_precision")]
                           + [look[("f1", c)][1]])
        cm = confusion_matrix(yt, yp, labels=LABELS)
        atomic_write_text(OUT / "confusion_matrices" / f"{stem}.csv", csv_text(
            ["true_class", "pred_Regular", "pred_Elite", "pred_Superstar"],
            [[CLASSES[j]] + [int(v) for v in cm[j]] for j in range(3)]))
    atomic_write_text(OUT / "test_metrics_by_class.csv",
                      csv_text(["dataset_id", "algorithm", "metric", "class", "value", "n_support"], by_class))
    atomic_write_text(OUT / "test_metrics_macro.csv", csv_text(["dataset_id", "algorithm", "metric", "value"], macro))
    atomic_write_text(OUT / "TABLE_D_test_performance.csv", csv_text(
        ["dataset_id", "algorithm", "class", "precision", "recall", "f1", "roc_auc", "average_precision",
         "n_support"], table_d))
    atomic_write_text(OUT / "undefined_metric_folds_e10.csv",              # written even when empty
                      csv_text(["dataset_id", "algorithm", "metric", "class", "reason"], undef))
    return len(by_class), len(undef)


# ====================================================================== post-TEST verification (6.2)
def verify(spec, verbose=True):
    import numpy as np
    res = []

    def check(name, ok, observed, expected=""):
        res.append({"assertion": name, "expected": str(expected), "observed": str(observed),
                    "verdict": "PASS" if ok else "FAIL"})
        if verbose:
            print(f"  [{'PASS' if ok else 'FAIL'}] {name} | observed: {observed}"
                  + (f" | expected: {expected}" if expected != "" else ""))

    pairs = all_pairs(spec)
    test = {}
    for r in read_rows(CKPT / "e04_split" / "SPLIT_MANIFEST.csv"):
        if r["split"] == "TEST":
            test.setdefault(r["dataset_id"], set()).add(int(r["wyscout_id"]))
    log = read_rows(LOG_PATH) if LOG_PATH.exists() else []
    logk = [(r["dataset_id"], r["algorithm"]) for r in log]
    check("test_evaluation_log.csv holds EXACTLY one row per (dataset, algorithm) - 64 rows",
          len(log) == 64 and sorted(logk) == sorted(pairs) and len(set(logk)) == 64, f"{len(log)} rows, "
          f"{len(set(logk))} distinct", "64")
    logd = {(r["dataset_id"], r["algorithm"]): r for r in log}
    fc = {(r["dataset_id"], r["algorithm"]): r for r in read_rows(OUT / "final_configurations.csv")}

    idset, once, sha_ok, n_ok, cfg_ok, schema_ok = 0, 0, 0, 0, 0, 0
    integ, cls_ok = 0, 0
    per_algo = {}
    integrity_records = []
    for d, a in pairs:
        stem = stem_of(d, a)
        p = OUT / "predictions" / f"{stem}_test_pred.csv"
        if not p.exists():
            continue
        with open(p, encoding="utf-8", newline="") as fh:
            schema_ok += next(csv.reader(fh)) == PRED_HEADER
        ids, yt, yp, pr, rows = read_pred(p)
        idset += set(ids) == test[d]
        once += len(ids) == len(set(ids)) == len(test[d])
        L = logd.get((d, a))
        sha_ok += bool(L) and L["sha256_of_predictions"] == sha256_file(p)
        n_ok += bool(L) and int(L["n_test_rows"]) == len(ids)
        cfg_ok += bool(L) and L["config_id"] == fc[(d, a)]["config_id"]
        rec = json.loads((LOGS / "test_records" / f"{stem}.json").read_text(encoding="utf-8"))
        g0 = rec["probability_integrity"]
        # recompute the gate FROM THE PERSISTED VALUES at the tolerance of the estimator's own dtype
        tol = max(1e-9, 10 * float(np.finfo(np.dtype(g0["dtype"])).eps))
        dev = float(np.max(np.abs(pr.sum(axis=1) - 1.0)))
        ok = bool(np.isfinite(pr).all() and pr.min() >= -tol and pr.max() <= 1 + tol and dev <= tol
                  and rec["classes_estimator"] == LABELS and rec["classes_pipeline"] == LABELS)
        integ += ok and g0["pass"]
        cls_ok += rec["classes_estimator"] == LABELS and rec["classes_pipeline"] == LABELS
        per_algo.setdefault(a, {"dtype": set(), "max_abs_rowsum_dev": 0.0})
        per_algo[a]["dtype"].add(g0["dtype"])
        per_algo[a]["max_abs_rowsum_dev"] = max(per_algo[a]["max_abs_rowsum_dev"], dev)
        integrity_records.append({"pair": stem, "dtype": g0["dtype"], "tol": tol, "max_abs_rowsum_dev_persisted": dev,
                                  "max_abs_rowsum_dev_at_evaluation": g0["max_abs_rowsum_dev"],
                                  "min": float(pr.min()), "max": float(pr.max()), "pass": ok and g0["pass"]})
    check("64 prediction files with the exact frozen schema", schema_ok == 64, f"{schema_ok}/64", "64/64")
    check("the evaluated id set equals the manifest TEST id set of that dataset", idset == 64, f"{idset}/64", "64/64")
    check("every test row predicted exactly once (no duplicate, none missing)", once == 64, f"{once}/64", "64/64")
    check("every prediction file re-reads and its sha256 equals the log row", sha_ok == 64, f"{sha_ok}/64", "64/64")
    check("log n_test_rows equals the persisted row count", n_ok == 64, f"{n_ok}/64", "64/64")
    check("log config_id equals final_configurations.csv", cfg_ok == 64, f"{cfg_ok}/64", "64/64")
    check("numerical-integrity gate (dtype-aware) recomputed from the PERSISTED probabilities", integ == 64,
          f"{integ}/64", "64/64")
    check("every estimator reported classes_ == [0, 1, 2]", cls_ok == 64, f"{cls_ok}/64", "64/64")

    tmb = read_rows(OUT / "test_metrics_by_class.csv") if (OUT / "test_metrics_by_class.csv").exists() else []
    per_class = [r for r in tmb if r["class"] != "macro"]
    check("per-class support recorded beside every per-class metric",
          bool(per_class) and all(r["n_support"] not in ("", None) for r in per_class), len(per_class), 64 * 15)
    sup_bad = 0
    for d, a in pairs:
        s = sum(int(r["n_support"]) for r in per_class if r["dataset_id"] == d and r["algorithm"] == a
                and r["metric"] == "f1")
        sup_bad += s != len(test[d])
    check("per-class n_support sums to the TEST size in every cell", sup_bad == 0, f"{sup_bad} violations", 0)
    td = read_rows(OUT / "TABLE_D_test_performance.csv") if (OUT / "TABLE_D_test_performance.csv").exists() else []
    look = {(r["dataset_id"], r["algorithm"], r["metric"], r["class"]): r["value"] for r in per_class}
    td_bad = sum(1 for r in td for m in ("precision", "recall", "f1", "roc_auc", "average_precision")
                 if look.get((r["dataset_id"], r["algorithm"], m, r["class"])) != r[m])
    check("TABLE_D reconciles exactly with test_metrics_by_class", len(td) == 192 and td_bad == 0,
          f"{len(td)} rows, {td_bad} mismatches", "192 rows, 0")
    n_cm = len(list((OUT / "confusion_matrices").glob("*.csv"))) if (OUT / "confusion_matrices").exists() else 0
    check("64 confusion matrices", n_cm == 64, n_cm, 64)
    check("undefined_metric_folds_e10.csv written (empty is the expected result)",
          (OUT / "undefined_metric_folds_e10.csv").exists(),
          f"{len(read_rows(OUT / 'undefined_metric_folds_e10.csv'))} rows"
          if (OUT / "undefined_metric_folds_e10.csv").exists() else "MISSING")
    check("pre-TEST gate provenance preserved", PROV_PATH.exists(), "present" if PROV_PATH.exists() else "MISSING")

    n_fail = sum(r["verdict"] == "FAIL" for r in res)
    verdict = "PASS" if n_fail == 0 else "FAIL"
    write_json(AUDIT / "E10_POSTTEST_VERIFICATION.json", {
        "utc": utc_now(), "verdict": verdict, "n_assertions": len(res), "n_failures": n_fail,
        "source": "recomputed from the PERSISTED prediction files, the write-once log and the per-pair test records",
        "probability_integrity_by_algorithm": {a: {"dtype": sorted(v["dtype"]),
                                                   "max_abs_rowsum_dev": v["max_abs_rowsum_dev"]}
                                               for a, v in per_algo.items()},
        "probability_integrity_records": integrity_records, "assertions": res})
    lines = ["E10 POST-TEST VERIFICATION  (verdict | assertion | observed | expected)"]
    lines += [f"[{r['verdict']}] {r['assertion']} | observed: {r['observed']}"
              + (f" | expected: {r['expected']}" if r["expected"] else "") for r in res]
    lines.append(f"E10 POST-TEST: {len(res) - n_fail} PASS, {n_fail} FAIL -> {verdict}")
    atomic_write_text(RUN_DIR / "logs" / "E10_posttest.log", "\n".join(lines) + "\n")
    return verdict, res


# ====================================================================== entry point
def main(a):
    if os.environ.get("PYTHONHASHSEED") != "42" or os.environ.get("CUDA_VISIBLE_DEVICES") != "-1":
        raise SystemExit("start Phase B through run_e10.py (PYTHONHASHSEED=42, CUDA_VISIBLE_DEVICES=-1)")
    spec = load_spec()
    if a.verify_only:
        v, _ = verify(spec)
        return 0 if v == "PASS" else 1

    print("PHASE B: re-running the pre-TEST gate itself (fresh)...")
    verdict, rows = run_gate(verbose=False, write=True)
    non_seal_fail = [r for r in rows if r["verdict"] == "FAIL" and r["group"] != "SEAL"]
    seal_fail = [r for r in rows if r["verdict"] == "FAIL" and r["group"] == "SEAL"]
    if verdict != "PASS":
        resumable = PROV_PATH.exists() and not non_seal_fail and \
            json.loads(PROV_PATH.read_text(encoding="utf-8"))["n_fail_before_seal_broke"] == 0
        if not resumable:
            print(f"PRE-TEST GATE: FAIL ({len(non_seal_fail)} failures) - REFUSING to open the TEST set.")
            for r in non_seal_fail + (seal_fail if not PROV_PATH.exists() else []):
                print(f"    FAIL {r['assertion']} | {r['observed']}")
            return 1
        print(f"PRE-TEST GATE: every non-seal assertion PASS; the seal was already broken by an earlier Phase B "
              f"session that passed the gate (provenance preserved). Resuming the remaining pairs only.")
    else:
        print(f"PRE-TEST GATE: PASS ({len(rows)} assertions). Breaking the seal.")

    try:
        n_new = evaluate(spec, rows)
    except SealStop as e:
        print(f"\nSTOP: {e}")
        return 1
    n_logged = len(logged_pairs())
    print(f"\n{n_new} TEST evaluations in this session; {n_logged}/64 logged in total.")
    if n_logged != 64:
        return 1
    nrows, nund = consolidate(spec)
    print(f"metrics written from the persisted predictions: {nrows} rows; undefined register {nund} rows")
    v, _ = verify(spec)
    print(f"\nE10 POST-TEST VERIFICATION: {v}")
    return 0 if v == "PASS" else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="E10 Phase B - start through run_e10.py")
    ap.add_argument("--verify-only", action="store_true")
    sys.exit(main(ap.parse_args()))
