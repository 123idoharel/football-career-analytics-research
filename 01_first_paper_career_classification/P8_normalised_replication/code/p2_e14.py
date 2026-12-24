"""
E14 - SHAP for the 48 RF / XGB / MLP final models (E11-E18 instructions section 5, PLAN 17).

Per model: TRAIN and TEST candidate rows are pushed through the ALREADY-FITTED imputer -> selector -> [scaler]
of that pipeline, skipping every resampler (transform_preprocessing, the validated E06 helper), into the final
feature space; AUDIT 13-A then requires the columns to equal the E07 final set (members AND order) and its
checksum BEFORE anything else is produced. The explainer is shap.Explainer(final_estimator.predict_proba,
X_train_finalspace) with SHAP's own dispatch (Exact <=10 features, Permutation otherwise, recorded never
overridden), seed 42; AUDIT 13-B checks additivity against predict_proba. Nothing is refitted.

Expensive, so checkpointed per model with the E08/E10 discipline: npz + bundle json, re-read, marker LAST;
on restart only a model whose bundle re-validates is skipped. `worker` runs a slice of the queue; `consolidate`
writes the stage tables, the figures and the gates.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from p2_common import (AUDIT, CKPT, CLASSES, D14, E10_OUT, MODELING, Gates, atomic_write_text, feature_set_checksums,  # noqa: E402
                       final_sets, fmt, mpl, read_rows, savefig, sha256_file, sha_names, spec_lists, split_manifest,
                       stem_of, utc_now, write_csv, write_json)

sys.path.insert(0, str(CKPT / "code"))
CK = D14 / "checkpoints"
HARD = dict(atol=1e-2, rtol=1e-2)
DIAG = dict(atol=1e-6, rtol=1e-5)
MAX_EVALS = 500


def queue(spec):
    _, _, DS, _, SH = spec_lists(spec)
    return [(d, a) for d in DS for a in SH]


def bundle_ok(stem):
    b, m = CK / f"{stem}.json", CK / f"{stem}.done"
    if not (b.exists() and m.exists()):
        return False
    try:
        if json.loads(m.read_text(encoding="utf-8"))["bundle_sha256"] != sha256_file(b):
            return False
        bd = json.loads(b.read_text(encoding="utf-8"))
        npz = D14 / "shap_values" / f"{stem}.npz"
        return (npz.exists() and sha256_file(npz) == bd["npz_sha256"] and bd["audit_13A"]["verdict"] == "PASS"
                and bd["audit_13B"]["hard_gate_pass"] is True)
    except Exception:
        return False


def transform_preprocessing(final_pipe, X):
    """Already-fitted steps only, in pipeline order: imputer -> selector -> (skip any sampler) -> scaler; stops
    before the estimator; one transformed row per input row. (The E06-validated helper, plus the row check.)"""
    from pipelines import transform_preprocessing as _tp
    Z = _tp(final_pipe, X)
    if Z.shape[0] != len(X):
        raise RuntimeError(f"transform returned {Z.shape[0]} rows for {len(X)}")
    return Z


def explain_one(d, a, man, fsets, cks):
    import joblib
    import numpy as np
    import pandas as pd
    import shap
    stem = stem_of(d, a)
    t0 = time.perf_counter()
    pipe = joblib.load(E10_OUT / "models" / f"{stem}.joblib")
    bundle10 = json.loads((E10_OUT / "checkpoints" / f"{stem}.json").read_text(encoding="utf-8"))
    if sha256_file(E10_OUT / "models" / f"{stem}.joblib") != bundle10["files"][f"models/{stem}.joblib"]:
        raise RuntimeError(f"{stem}: model file differs from its E10 bundle")
    est = pipe.named_steps["model"]
    X = pd.read_csv(MODELING / f"{d}_X.csv").set_index("wyscout_id")
    md = man[man.dataset_id == d]
    tr = sorted(int(i) for i in md[md.split == "TRAIN"].wyscout_id)
    te = sorted(int(i) for i in md[md.split == "TEST"].wyscout_id)
    if list(X.columns) != list(pipe.named_steps["select"].feature_names_in_):
        raise RuntimeError(f"{stem}: candidate columns differ from the fitted pipeline")
    names = list(pipe.named_steps["select"].selected_)
    Xtr = pd.DataFrame(np.asarray(transform_preprocessing(pipe, X.loc[tr]), dtype=float), columns=names, index=tr)
    Xte = pd.DataFrame(np.asarray(transform_preprocessing(pipe, X.loc[te]), dtype=float), columns=names, index=te)

    # ---- AUDIT 13-A, hard, before anything else
    want = fsets[d]
    a13 = {"n_cols": len(names), "names_match_e07": sorted(Xtr.columns) == sorted(want),
           "order_match_e07": list(Xtr.columns) == list(Xte.columns) == list(want),
           "checksum_match": sha_names(list(Xtr.columns)) == cks[d][1], "final_sha256": sha_names(list(Xtr.columns)),
           "e07_sha256": cks[d][1]}
    a13["verdict"] = "PASS" if (a13["names_match_e07"] and a13["order_match_e07"] and a13["checksum_match"]) else "FAIL"
    if a13["verdict"] != "PASS":
        return {"stem": stem, "audit_13A": a13, "fatal": "AUDIT 13-A failed - nothing produced"}

    # ---- explainer: SHAP's own dispatch, recorded. The callable IS final_estimator.predict_proba; it receives
    # the masked rows as a plain float array (the estimators were fitted on arrays, so column labels are dropped
    # - values, order and the function are unchanged).
    def predict_proba(Z):
        return est.predict_proba(np.asarray(Z, dtype=float))

    explainer = shap.Explainer(predict_proba, Xtr, seed=42)
    resolved = type(explainer).__name__
    sv = (explainer(Xte, max_evals=MAX_EVALS, silent=True) if resolved == "PermutationExplainer"
          else explainer(Xte, silent=True))
    vals = np.asarray(sv.values, dtype=float)                   # (n_test, n_feat, 3)
    base = np.asarray(sv.base_values, dtype=float)              # (n_test, 3)
    if vals.shape != (len(te), len(names), 3):
        raise RuntimeError(f"{stem}: SHAP values shape {vals.shape}")
    ref = np.asarray(est.predict_proba(Xte.to_numpy()), dtype=float)
    rec = base + vals.sum(axis=1)
    diff = np.abs(rec - ref)
    wi, wc = np.unravel_index(int(np.argmax(diff)), diff.shape)
    rel = diff / np.maximum(np.abs(ref), 1e-12)
    a13b = {"max_abs_diff": float(diff.max()), "max_rel_diff": float(rel.max()), "worst_row": int(te[wi]),
            "worst_class": CLASSES[wc], "hard_gate_pass": bool(np.allclose(rec, ref, **HARD)),
            "diagnostic_band_pass": bool(np.allclose(rec, ref, **DIAG))}
    masker = explainer.masker
    reg = {"resolved_explainer_class": resolved, "masker_shape": list(masker.shape),
           "background_rows": int(masker.data.shape[0]),
           "max_evals": MAX_EVALS if resolved == "PermutationExplainer" else "",
           "npermutations": (MAX_EVALS // (2 * len(names) + 1)) if resolved == "PermutationExplainer" else "",
           "npermutations_rule": "shap PermutationExplainer: max_evals // (2 * n_varying_features + 1)"}
    imp = np.mean(np.abs(vals), axis=0)                         # (features, 3)
    npz = D14 / "shap_values" / f"{stem}.npz"
    npz.parent.mkdir(parents=True, exist_ok=True)
    tmp = npz.with_name(npz.stem + ".tmp.npz")
    np.savez_compressed(tmp, values=vals, base_values=base, feature_names=np.array(names, dtype=object).astype(str),
                        row_ids=np.array(te, dtype=np.int64), classes=np.array(CLASSES))
    os.replace(tmp, npz)
    bundle = {"stem": stem, "utc": utc_now(), "audit_13A": a13, "audit_13B": a13b, "registry": reg,
              "n_train_background_source": len(tr), "n_test": len(te), "features": names,
              "importance": [[names[j]] + [float(imp[j, c]) for c in range(3)] for j in range(len(names))],
              "npz_sha256": sha256_file(npz), "wall_seconds": round(time.perf_counter() - t0, 1),
              "refit": False}
    bpath = CK / f"{stem}.json"
    write_json(bpath, bundle)
    if json.loads(bpath.read_text(encoding="utf-8"))["npz_sha256"] != sha256_file(npz):     # re-read
        raise RuntimeError(f"{stem}: bundle did not re-validate")
    write_json(CK / f"{stem}.done", {"bundle_sha256": sha256_file(bpath), "utc": utc_now()})
    if a == "MLP":
        import keras
        keras.backend.clear_session()
    return bundle


def worker(worker_id, n_workers):
    from e10_common import load_spec
    spec = load_spec()
    man = split_manifest()
    fsets, cks = final_sets(), feature_set_checksums()
    CK.mkdir(parents=True, exist_ok=True)
    q = queue(spec)[worker_id::n_workers]
    for d, a in q:
        stem = stem_of(d, a)
        if bundle_ok(stem):
            continue
        for p in (CK / f"{stem}.json", CK / f"{stem}.done", D14 / "shap_values" / f"{stem}.npz"):
            p.unlink(missing_ok=True)
        print(f"[{utc_now()}] w{worker_id} START {stem}", flush=True)
        b = explain_one(d, a, man, fsets, cks)
        if "fatal" in b:
            write_json(CK / f"{stem}.FATAL.json", b)
            print(f"[{utc_now()}] w{worker_id} STOP {stem}: {b['fatal']}", flush=True)
            sys.exit(2)
        print(f"[{utc_now()}] w{worker_id} DONE {stem} {b['registry']['resolved_explainer_class']} "
              f"max|add diff| {b['audit_13B']['max_abs_diff']:.2e} {b['wall_seconds']}s", flush=True)
        if not b["audit_13B"]["hard_gate_pass"]:
            print(f"[{utc_now()}] w{worker_id} STOP {stem}: AUDIT 13-B HARD gate failed {b['audit_13B']}", flush=True)
            sys.exit(2)


def validate_helper(spec):
    """5.2: the helper against the literal final_pipe[:-1].transform(X) on every arm where that call is legal
    (bit-identical required); illegal arms are logged as such. Covers all 64 fitted pipelines."""
    import joblib
    import numpy as np
    import pandas as pd
    _, _, DS, ALG, _ = spec_lists(spec)
    lines = [f"transform_preprocessing validation  {utc_now()}",
             "rule: helper == final_pipe[:-1].transform(X) bit-for-bit wherever the literal slice is legal"]
    n_legal = n_ok = n_illegal = 0
    for d in DS:
        X = pd.read_csv(MODELING / f"{d}_X.csv").set_index("wyscout_id")
        for a in ALG:
            stem = stem_of(d, a)
            pipe = joblib.load(E10_OUT / "models" / f"{stem}.joblib")
            sl = pipe[:-1]
            legal = hasattr(sl, "transform") and not hasattr(sl.steps[-1][1], "fit_resample")
            arm = "smote" if "smote" in pipe.named_steps else "weight"
            if not legal:
                n_illegal += 1
                lines.append(f"{stem:18s} {a}|{arm}: literal slice ILLEGAL (ends in the sampler) - helper only")
                continue
            n_legal += 1
            h = np.asarray(transform_preprocessing(pipe, X))
            s = np.asarray(sl.transform(X))
            same = h.shape == s.shape and np.array_equal(h, s)
            n_ok += same
            lines.append(f"{stem:18s} {a}|{arm}: legal, bit-identical {same}  shape {h.shape}")
            if a == "MLP":
                import keras
                keras.backend.clear_session()
    lines.append(f"SUMMARY legal {n_legal}, bit-identical {n_ok}, illegal (helper only) {n_illegal}")
    atomic_write_text(D14 / "transform_preprocessing_validation.log", "\n".join(lines) + "\n")
    return n_legal, n_ok, n_illegal


def consolidate():
    from e10_common import load_spec
    import numpy as np
    spec = load_spec()
    POS, HOR, DS, _, SH = spec_lists(spec)
    G = Gates("E14")
    fatal = list(CK.glob("*.FATAL.json"))
    G.check("no AUDIT 13-A failure recorded by any worker", not fatal, [p.name for p in fatal], [])
    q = queue(spec)
    ok = [stem_of(d, a) for d, a in q if bundle_ok(stem_of(d, a))]
    G.check("all 48 models explained, bundles re-validated", len(ok) == 48, len(ok), 48)
    if len(ok) != 48:
        G.finish()
    B = {s: json.loads((CK / f"{s}.json").read_text(encoding="utf-8")) for s in ok}
    imp, fa, reg, add = [], [], [], []
    for d, a in q:
        b = B[stem_of(d, a)]
        x = b["audit_13A"]
        fa.append([d, a, x["n_cols"], x["names_match_e07"], x["order_match_e07"], x["checksum_match"], x["verdict"]])
        r = b["registry"]
        reg.append([d, a, r["resolved_explainer_class"], "x".join(map(str, r["masker_shape"])), r["background_rows"],
                    r["max_evals"], r["npermutations"]])
        y = b["audit_13B"]
        add.append([d, a, y["max_abs_diff"], y["max_rel_diff"], y["worst_row"], y["worst_class"], y["hard_gate_pass"],
                    y["diagnostic_band_pass"]])
        for f, r0, r1, r2 in b["importance"]:
            imp.append([d, a, f, r0, r1, r2, r0 + r1 + r2])
    write_csv(D14 / "shap_feature_name_audit.csv", ["dataset_id", "algorithm", "n_cols", "names_match_e07",
                                                    "order_match_e07", "checksum_match", "verdict"], fa)
    G.check("AUDIT 13-A passes for all 48 (before any ranking or figure)", all(r[6] == "PASS" for r in fa),
            sum(r[6] == "PASS" for r in fa), 48)
    write_csv(D14 / "shap_explainer_registry.csv", ["dataset_id", "algorithm", "resolved_explainer_class",
                                                    "masker_shape", "background_rows", "max_evals", "npermutations"],
              reg)
    write_csv(D14 / "shap_additivity_audit.csv", ["dataset_id", "algorithm", "max_abs_diff", "max_rel_diff",
                                                  "worst_row", "worst_class", "hard_gate_pass",
                                                  "diagnostic_band_pass"], add)
    write_csv(D14 / "shap_importance.csv", ["dataset_id", "algorithm", "feature", "mean_abs_Regular",
                                            "mean_abs_Elite", "mean_abs_Superstar", "importance_sum"], imp)
    G.check("AUDIT 13-B hard gate passes for all 48", all(r[6] for r in add), sum(bool(r[6]) for r in add), 48)
    nb = sum(not r[7] for r in add)
    G.check("AUDIT 13-B diagnostic band (warning only)", nb == 0, f"{nb} breaches", 0, hard=False)
    G.check("the registry records the resolved class for all 48", all(r[2] for r in reg), len(reg), 48)
    G.check("importance_sum equals the sum of the three class columns",
            all(abs(r[6] - (r[3] + r[4] + r[5])) <= 1e-12 for r in imp), "ok")
    G.check("no model refitted", all(b["refit"] is False for b in B.values()), "refit False on all 48")
    n_legal, n_ok, n_ill = validate_helper(spec)
    G.check("helper validated against the literal slice on every legal arm", n_legal == n_ok and n_legal > 0,
            f"{n_ok}/{n_legal} (illegal arms {n_ill})", f"{n_legal}/{n_legal}")
    classes = {}
    for r in reg:
        classes[r[2]] = classes.get(r[2], 0) + 1
    G.record("resolved explainer classes", classes)

    # ---- figures: Top-3 per cell, stacked by class, panelled by horizon
    plt = mpl()
    by = {}
    for r in imp:
        by.setdefault((r[0], r[1]), []).append(r)
    colors = ["#4C72B0", "#DD8452", "#C44E52"]
    for a in SH:
        for p in POS:
            fig, axes = plt.subplots(1, 4, figsize=(18, 3.4))
            for ax, h in zip(axes, HOR):
                rows = sorted(by[(f"{p}_{h}", a)], key=lambda r: (-r[6], r[2]))[:3][::-1]
                left = np.zeros(len(rows))
                for c in range(3):
                    v = [r[3 + c] for r in rows]
                    ax.barh([r[2][:34] for r in rows], v, left=left, color=colors[c], label=CLASSES[c])
                    left += v
                ax.set_title(f"{p}_{h} {a}", fontsize=9)
                ax.tick_params(axis="y", labelsize=7)
                ax.set_xlabel("mean |SHAP|, stacked by class", fontsize=7)
            axes[-1].legend(fontsize=7)
            savefig(fig, D14 / "figures" / f"F_shap_top3_{a}_{p}.png")
    write_json(AUDIT / "E14_AUDITS.json", {
        "utc": utc_now(), "models_explained": len(ok), "audit_13A_pass": sum(r[6] == "PASS" for r in fa),
        "audit_13B_hard_pass": sum(bool(r[6]) for r in add), "diagnostic_band_breaches": nb,
        "resolved_explainer_classes": classes, "helper_legal_arms": n_legal, "helper_bit_identical": n_ok,
        "helper_illegal_arms": n_ill,
        "worst_additivity": max(add, key=lambda r: r[2])[:6],
        "total_wall_seconds": round(sum(b["wall_seconds"] for b in B.values()), 1)})
    G.finish()


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["worker", "consolidate"])
    ap.add_argument("--worker-id", type=int, default=0)
    ap.add_argument("--n-workers", type=int, default=1)
    args = ap.parse_args()
    if args.cmd == "worker":
        worker(args.worker_id, args.n_workers)
    else:
        consolidate()
