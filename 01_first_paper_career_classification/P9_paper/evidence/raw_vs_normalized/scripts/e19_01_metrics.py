# -*- coding: utf-8 -*-
"""E19 stage 01 - the pre-registered metric comparisons (PLAN 19.3, 19.4).

Direction, fixed once and used everywhere:   DELTA = NORMALIZED - RAW
    positive -> NORMALIZED higher      negative -> RAW higher      0 -> exactly tied

READ-ONLY on both freezes. Writes only into E19_RAW_VS_NORMALIZED/{tables,data}.
Usage:  python -I e19_01_metrics.py "<Final Data root>"
"""
import io, os, sys
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
RAW = os.path.join(ROOT, "research", "academic_research", "04_raw_E11_E18", "e18_freeze", "results")
NRM = os.path.join(ROOT, "sagi_pool", "SAGI_NORMALIZED_E10_E18", "e18_freeze", "results")
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
T = os.path.join(OUT, "tables")
D = os.path.join(OUT, "data")

DIRECTION = "DELTA = NORMALIZED - RAW"
POS = ["GK", "DEF", "MID", "FWD"]
HOR = ["RS1", "RS1_2", "RS1_3", "RS1_5"]
ALG = ["LOGREG", "RF", "XGB", "MLP"]

R = pd.read_csv(os.path.join(RAW, "results_long.csv"))
N = pd.read_csv(os.path.join(NRM, "results_long.csv"))


def sgn(x):
    if pd.isna(x):
        return "NA"
    if x > 0:
        return "+"
    if x < 0:
        return "-"
    return "0"


def order(df, cols):
    out = df.copy()
    for c, seq in cols.items():
        if c in out.columns:
            out[c] = pd.Categorical(out[c], categories=seq, ordered=True)
    return out.sort_values(list(cols.keys())).reset_index(drop=True)


LONG = []   # machine-readable master of every paired comparison


def add_long(level, stage, canonical, display, route, keys, raw, nrm, extra=None):
    row = {"comparison_level": level, "source_stage": stage, "canonical_metric_id": canonical,
           "display_name": display, "metric_route": route,
           "raw_value": raw, "normalized_value": nrm,
           "delta_normalized_minus_raw": (nrm - raw) if (pd.notna(raw) and pd.notna(nrm)) else np.nan,
           "sign": sgn((nrm - raw) if (pd.notna(raw) and pd.notna(nrm)) else np.nan),
           "direction_definition": DIRECTION}
    row.update(keys)
    if extra:
        row.update(extra)
    LONG.append(row)


# =====================================================================================
# 1. CO-PRIMARY - 64 matched position x horizon x algorithm cells (PLAN 14.2, route 13.1)
# =====================================================================================
def e10_macro(d, metric):
    x = d[(d.step == 'E10') & (d['class'] == 'macro') & (d.metric == metric) & (d.scope == 'FINAL')]
    return x.set_index(['dataset_id', 'algorithm'])['value']


rows = []
for metric, display in [("roc_auc", "Macro ROC AUC"), ("average_precision", "Macro Average Precision")]:
    sr, sn = e10_macro(R, metric), e10_macro(N, metric)
    assert len(sr) == 64 and len(sn) == 64 and set(sr.index) == set(sn.index)
    for (ds, alg) in sr.index:
        pos, hor = ds.split('_', 1)
        a, b = float(sr.loc[(ds, alg)]), float(sn.loc[(ds, alg)])
        rows.append({"metric": metric, "display_name": display, "dataset_id": ds, "position": pos,
                     "horizon": hor, "algorithm": alg, "scope": "FINAL", "metric_route": "13.1",
                     "class": "macro", "raw": a, "normalized": b, "delta": b - a, "sign": sgn(b - a),
                     "direction_definition": DIRECTION,
                     "raw_source": "04_raw_E11_E18/e18_freeze/results/results_long.csv step=E10",
                     "normalized_source": "SAGI_NORMALIZED_E10_E18/e18_freeze/results/results_long.csv step=E10",
                     "crosswalk_mapping": "none - identical metric identity"})
        add_long("CO-PRIMARY matched cell", "E10", metric, display, "13.1",
                 {"dataset_id": ds, "position": pos, "horizon": hor, "algorithm": alg, "class": "macro"},
                 a, b)
J1 = order(pd.DataFrame(rows), {"metric": ["roc_auc", "average_precision"], "position": POS, "horizon": HOR, "algorithm": ALG})
J1.to_csv(os.path.join(T, "TABLE_J1_coprimary_matched_cells.csv"), index=False, encoding='utf-8')
print("TABLE_J1  %d rows (64 cells x 2 co-primary metrics)" % len(J1))

# =====================================================================================
# 2. CO-PRIMARY - 16 overall-horizon cells (PLAN 14.3 routes 2,3) via mappings E11-05/06/07
# =====================================================================================
E11MAP = [("roc_auc_strat", "Position-stratified Macro ROC AUC", "13.2.2",
           "roc_auc_macro_stratified", "macro_roc_auc_strat", "E11-05", "CO-PRIMARY"),
          ("average_precision_strat", "Position-stratified Macro AP", "13.2.3",
           "average_precision_macro_stratified", "macro_average_precision_strat", "E11-06", "CO-PRIMARY"),
          ("average_precision_baseline_strat", "Position-stratified Macro AP prevalence baseline", "13.2.3",
           "average_precision_macro_baseline", "macro_average_precision_baseline_strat", "E11-07", "CO-PRIMARY baseline"),
          ("pooled_f1", "Pooled Macro F1", "13.2.1",
           "f1", "pooled_f1", "E11-03", "SECONDARY")]


def e11(d, metric, route):
    x = d[(d.step == 'E11') & (d.metric == metric) & (d['class'] == 'macro')
          & (d.metric_route == route) & (d.scope == 'OVERALL')]
    return x.set_index(['horizon', 'algorithm'])['value']


rows = []
for canon, display, route, rawname, nrmname, mid, tier in E11MAP:
    sr, sn = e11(R, rawname, route), e11(N, nrmname, route)
    assert len(sr) == 16 and len(sn) == 16 and set(sr.index) == set(sn.index), canon
    for (hor, alg) in sr.index:
        a, b = float(sr.loc[(hor, alg)]), float(sn.loc[(hor, alg)])
        rows.append({"tier": tier, "canonical_metric_id": canon, "display_name": display,
                     "metric_route": route, "horizon": hor, "algorithm": alg, "class": "macro",
                     "scope": "OVERALL", "raw": a, "normalized": b, "delta": b - a, "sign": sgn(b - a),
                     "direction_definition": DIRECTION, "crosswalk_mapping": mid,
                     "raw_metric_name": rawname, "normalized_metric_name": nrmname,
                     "raw_source": "04_raw_E11_E18/e18_freeze/results/results_long.csv step=E11",
                     "normalized_source": "SAGI_NORMALIZED_E10_E18/e18_freeze/results/results_long.csv step=E11"})
        add_long("CO-PRIMARY overall horizon" if tier.startswith("CO-PRIMARY") else "SECONDARY overall horizon",
                 "E11", canon, display, route, {"horizon": hor, "algorithm": alg, "class": "macro"}, a, b,
                 {"crosswalk_mapping": mid})
J2 = order(pd.DataFrame(rows), {"canonical_metric_id": [m[0] for m in E11MAP], "horizon": HOR, "algorithm": ALG})
J2.to_csv(os.path.join(T, "TABLE_J2_coprimary_overall_horizon.csv"), index=False, encoding='utf-8')
print("TABLE_J2  %d rows (16 overall-horizon cells x 4 harmonized quantities)" % len(J2))

# AP lift above baseline at the overall-horizon level (descriptive, both representations)
ap = J2[J2.canonical_metric_id == "average_precision_strat"].set_index(['horizon', 'algorithm'])
bl = J2[J2.canonical_metric_id == "average_precision_baseline_strat"].set_index(['horizon', 'algorithm'])
rows = []
for k in ap.index:
    ar, an = float(ap.loc[k, 'raw']), float(ap.loc[k, 'normalized'])
    br, bn = float(bl.loc[k, 'raw']), float(bl.loc[k, 'normalized'])
    rows.append({"horizon": k[0], "algorithm": k[1], "metric_route": "13.2.3",
                 "raw_ap": ar, "normalized_ap": an, "delta_ap": an - ar, "sign_ap": sgn(an - ar),
                 "raw_ap_baseline": br, "normalized_ap_baseline": bn,
                 "baseline_delta": bn - br,
                 "baselines_identical_exact": bool(br == bn),
                 "baselines_identical_to_1e-9": bool(abs(bn - br) < 1e-9),
                 "raw_ap_lift": ar - br, "normalized_ap_lift": an - bn,
                 "delta_ap_lift_descriptive": (an - bn) - (ar - br),
                 "sign_ap_lift": sgn((an - bn) - (ar - br)), "direction_definition": DIRECTION})
J2b = order(pd.DataFrame(rows), {"horizon": HOR, "algorithm": ALG})
J2b.to_csv(os.path.join(T, "TABLE_J2b_ap_baseline_and_lift.csv"), index=False, encoding='utf-8')
print("TABLE_J2b %d rows (AP with mandatory baseline and descriptive lift); baselines identical to 1e-9 in %d/16, "
      "max |baseline difference| = %.3g (floating-point serialization only - the prevalence baseline is a "
      "property of the shared population and labels)"
      % (len(J2b), int(J2b["baselines_identical_to_1e-9"].sum()), J2b.baseline_delta.abs().max()))

# =====================================================================================
# 3. PLAN 19.4 descriptive summaries, both co-primary metrics, both comparison sets
# =====================================================================================
def summarise(df, label, metric_label, group=None):
    g = {"comparison_set": label, "metric": metric_label,
         "grouping": "ALL" if group is None else group[0], "group_value": "ALL" if group is None else group[1]}
    d = df.delta.astype(float)
    g.update({"n": int(len(d)), "mean_delta": d.mean(), "median_delta": d.median(),
              "sd_delta": d.std(ddof=1) if len(d) > 1 else np.nan,
              "min_delta": d.min(), "max_delta": d.max(),
              "n_positive": int((d > 0).sum()), "n_zero": int((d == 0).sum()), "n_negative": int((d < 0).sum()),
              "proportion_positive": float((d > 0).mean()),
              "direction_definition": DIRECTION})
    return g


summ = []
for metric, mlabel in [("roc_auc", "Macro ROC AUC"), ("average_precision", "Macro Average Precision")]:
    sub = J1[J1.metric == metric]
    summ.append(summarise(sub, "64 matched cells", mlabel))
    for col, name in [("position", "position"), ("horizon", "horizon"), ("algorithm", "algorithm")]:
        for v in (POS if col == "position" else HOR if col == "horizon" else ALG):
            summ.append(summarise(sub[sub[col] == v], "64 matched cells", mlabel, (name, v)))
    for p in POS:
        for h in HOR:
            s = sub[(sub.position == p) & (sub.horizon == h)]
            summ.append(summarise(s, "64 matched cells", mlabel, ("position x horizon", "%s_%s" % (p, h))))
for canon, mlabel in [("roc_auc_strat", "Position-stratified Macro ROC AUC"),
                      ("average_precision_strat", "Position-stratified Macro AP"),
                      ("pooled_f1", "Pooled Macro F1 (secondary)")]:
    sub = J2[J2.canonical_metric_id == canon]
    summ.append(summarise(sub, "16 overall-horizon cells", mlabel))
    for col, name, seq in [("horizon", "horizon", HOR), ("algorithm", "algorithm", ALG)]:
        for v in seq:
            summ.append(summarise(sub[sub[col] == v], "16 overall-horizon cells", mlabel, (name, v)))
J3 = pd.DataFrame(summ)
J3.to_csv(os.path.join(T, "TABLE_J3_delta_summaries.csv"), index=False, encoding='utf-8')
print("TABLE_J3  %d summary rows" % len(J3))

# =====================================================================================
# 4. Co-primary agreement / disagreement (PLAN 19.4 item 8)
# =====================================================================================
a = J1[J1.metric == "roc_auc"].set_index(['dataset_id', 'algorithm'])
b = J1[J1.metric == "average_precision"].set_index(['dataset_id', 'algorithm'])
rows = []
for k in a.index:
    da, db = float(a.loc[k, 'delta']), float(b.loc[k, 'delta'])
    sa, sb = sgn(da), sgn(db)
    if sa == sb:
        verd = "both favour NORMALIZED" if sa == "+" else ("both favour RAW" if sa == "-" else "both tied")
    else:
        verd = "co-primary metrics disagree"
    rows.append({"dataset_id": k[0], "position": k[0].split('_', 1)[0], "horizon": k[0].split('_', 1)[1],
                 "algorithm": k[1], "delta_roc_auc": da, "sign_roc_auc": sa,
                 "delta_average_precision": db, "sign_average_precision": sb,
                 "agreement": verd, "direction_definition": DIRECTION})
J4 = order(pd.DataFrame(rows), {"position": POS, "horizon": HOR, "algorithm": ALG})
J4.to_csv(os.path.join(T, "TABLE_J4_coprimary_agreement_cells.csv"), index=False, encoding='utf-8')
print("TABLE_J4  %d rows; agreement = %s" % (len(J4), J4.agreement.value_counts().to_dict()))

a = J2[J2.canonical_metric_id == "roc_auc_strat"].set_index(['horizon', 'algorithm'])
b = J2[J2.canonical_metric_id == "average_precision_strat"].set_index(['horizon', 'algorithm'])
rows = []
for k in a.index:
    da, db = float(a.loc[k, 'delta']), float(b.loc[k, 'delta'])
    sa, sb = sgn(da), sgn(db)
    rows.append({"horizon": k[0], "algorithm": k[1], "delta_roc_auc_strat": da, "sign_roc_auc_strat": sa,
                 "delta_average_precision_strat": db, "sign_average_precision_strat": sb,
                 "agreement": "both favour NORMALIZED" if sa == sb == "+" else
                              "both favour RAW" if sa == sb == "-" else
                              "both tied" if sa == sb == "0" else "co-primary metrics disagree",
                 "direction_definition": DIRECTION})
J4b = order(pd.DataFrame(rows), {"horizon": HOR, "algorithm": ALG})
J4b.to_csv(os.path.join(T, "TABLE_J4b_coprimary_agreement_overall.csv"), index=False, encoding='utf-8')
print("TABLE_J4b %d rows; agreement = %s" % (len(J4b), J4b.agreement.value_counts().to_dict()))

# direction consistency across algorithms at each horizon (PLAN 19.4 item 6)
rows = []
for canon in ["roc_auc_strat", "average_precision_strat"]:
    sub = J2[J2.canonical_metric_id == canon]
    for h in HOR:
        s = sub[sub.horizon == h]
        signs = list(s.sign)
        rows.append({"canonical_metric_id": canon, "horizon": h,
                     "signs_by_algorithm": " ".join("%s:%s" % (r.algorithm, r.sign) for r in s.itertuples()),
                     "n_positive": signs.count("+"), "n_negative": signs.count("-"), "n_zero": signs.count("0"),
                     "all_four_agree": len(set(signs)) == 1,
                     "mean_delta": float(s.delta.mean()), "direction_definition": DIRECTION})
for canon in ["roc_auc", "average_precision"]:
    sub = J1[J1.metric == canon]
    for h in HOR:
        s = sub[sub.horizon == h]
        rows.append({"canonical_metric_id": canon + " (16 cells per horizon)", "horizon": h,
                     "signs_by_algorithm": "n/a - 4 positions x 4 algorithms",
                     "n_positive": int((s.delta > 0).sum()), "n_negative": int((s.delta < 0).sum()),
                     "n_zero": int((s.delta == 0).sum()), "all_four_agree": bool(len(set(s.sign)) == 1),
                     "mean_delta": float(s.delta.mean()), "direction_definition": DIRECTION})
J5 = pd.DataFrame(rows)
J5.to_csv(os.path.join(T, "TABLE_J5_direction_consistency.csv"), index=False, encoding='utf-8')
print("TABLE_J5  %d rows (direction consistency across algorithms per horizon)" % len(J5))

# =====================================================================================
# 5. CV comparison (PLAN 19.3 CV row) - E09 CV_AGGREGATE, shared folds
# =====================================================================================
def cvagg(d, metric, cls='macro'):
    x = d[(d.step == 'E09') & (d.scope == 'CV_AGGREGATE') & (d['class'] == cls) & (d.metric == metric)]
    return x.set_index(['dataset_id', 'algorithm'])['value']


rows = []
for base, display in [("roc_auc", "CV Macro ROC AUC"), ("average_precision", "CV Macro Average Precision"),
                      ("f1", "CV Macro F1")]:
    mr, mn = cvagg(R, base + "_mean"), cvagg(N, base + "_mean")
    dr, dn = cvagg(R, base + "_sd"), cvagg(N, base + "_sd")
    for k in mr.index:
        ds, alg = k
        pos, hor = ds.split('_', 1)
        a, b = float(mr.loc[k]), float(mn.loc[k])
        rows.append({"metric": base, "display_name": display, "dataset_id": ds, "position": pos,
                     "horizon": hor, "algorithm": alg, "class": "macro", "scope": "CV_AGGREGATE",
                     "metric_route": "13.1",
                     "raw_cv_mean": a, "normalized_cv_mean": b, "delta_cv_mean": b - a, "sign": sgn(b - a),
                     "raw_cv_sd": float(dr.loc[k]), "normalized_cv_sd": float(dn.loc[k]),
                     "delta_cv_sd": float(dn.loc[k]) - float(dr.loc[k]),
                     "direction_definition": DIRECTION})
        if base in ("roc_auc", "average_precision"):
            add_long("CV matched cell", "E09", base + "_mean", display, "13.1",
                     {"dataset_id": ds, "position": pos, "horizon": hor, "algorithm": alg, "class": "macro"}, a, b)
J6 = order(pd.DataFrame(rows), {"metric": ["roc_auc", "average_precision", "f1"], "position": POS, "horizon": HOR, "algorithm": ALG})
J6.to_csv(os.path.join(T, "TABLE_J6_cv_comparison.csv"), index=False, encoding='utf-8')
print("TABLE_J6  %d rows (64 cells x 3 CV metrics, mean and SD)" % len(J6))

summ = []
for base, mlabel in [("roc_auc", "CV Macro ROC AUC"), ("average_precision", "CV Macro Average Precision")]:
    sub = J6[J6.metric == base].rename(columns={"delta_cv_mean": "delta"})
    summ.append(summarise(sub, "64 matched cells - CV", mlabel))
    for col, name, seq in [("position", "position", POS), ("horizon", "horizon", HOR), ("algorithm", "algorithm", ALG)]:
        for v in seq:
            summ.append(summarise(sub[sub[col] == v], "64 matched cells - CV", mlabel, (name, v)))
J6s = pd.DataFrame(summ)
J6s.to_csv(os.path.join(T, "TABLE_J6b_cv_delta_summaries.csv"), index=False, encoding='utf-8')
print("TABLE_J6b %d CV summary rows" % len(J6s))

# CV vs TEST agreement per cell, both co-primary metrics
rows = []
for metric in ["roc_auc", "average_precision"]:
    t = J1[J1.metric == metric].set_index(['dataset_id', 'algorithm'])
    c = J6[J6.metric == metric].set_index(['dataset_id', 'algorithm'])
    for k in t.index:
        dt, dc = float(t.loc[k, 'delta']), float(c.loc[k, 'delta_cv_mean'])
        rows.append({"metric": metric, "dataset_id": k[0], "position": k[0].split('_', 1)[0],
                     "horizon": k[0].split('_', 1)[1], "algorithm": k[1],
                     "delta_test": dt, "sign_test": sgn(dt), "delta_cv": dc, "sign_cv": sgn(dc),
                     "cv_test_agree": sgn(dt) == sgn(dc), "direction_definition": DIRECTION})
J7 = order(pd.DataFrame(rows), {"metric": ["roc_auc", "average_precision"], "position": POS, "horizon": HOR, "algorithm": ALG})
J7.to_csv(os.path.join(T, "TABLE_J7_cv_vs_test_agreement.csv"), index=False, encoding='utf-8')
print("TABLE_J7  %d rows; CV/TEST sign agreement = %s" % (len(J7), J7.groupby('metric').cv_test_agree.sum().to_dict()))

# =====================================================================================
# 6. SECONDARY matched cells - Precision / Recall / F1, macro and per class (PLAN 19.3)
# =====================================================================================
def e10_any(d, metric, cls):
    x = d[(d.step == 'E10') & (d.scope == 'FINAL') & (d.metric == metric) & (d['class'] == cls)]
    return x.set_index(['dataset_id', 'algorithm'])[['value', 'n_support']]


rows = []
for metric in ["precision", "recall", "f1", "accuracy"]:
    for cls in ["macro", "Regular", "Elite", "Superstar"]:
        xr, xn = e10_any(R, metric, cls), e10_any(N, metric, cls)
        if len(xr) == 0 or len(xn) == 0:
            continue
        for k in xr.index:
            if k not in xn.index:
                continue
            a, b = float(xr.loc[k, 'value']), float(xn.loc[k, 'value'])
            sup = xr.loc[k, 'n_support']
            rows.append({"tier": "SECONDARY", "metric": metric, "class": cls, "dataset_id": k[0],
                         "position": k[0].split('_', 1)[0], "horizon": k[0].split('_', 1)[1],
                         "algorithm": k[1], "metric_route": "13.1",
                         "raw": a, "normalized": b, "delta": b - a, "sign": sgn(b - a),
                         "n_support_test": (float(sup) if pd.notna(sup) else np.nan),
                         "direction_definition": DIRECTION,
                         "crosswalk_mapping": "none - identical metric identity"})
            add_long("SECONDARY matched cell", "E10", metric, metric + " (" + cls + ")", "13.1",
                     {"dataset_id": k[0], "position": k[0].split('_', 1)[0], "horizon": k[0].split('_', 1)[1],
                      "algorithm": k[1], "class": cls}, a, b)
J8 = order(pd.DataFrame(rows), {"metric": ["precision", "recall", "f1", "accuracy"], "position": POS, "horizon": HOR, "algorithm": ALG})
J8.to_csv(os.path.join(T, "TABLE_J8_secondary_matched_cells.csv"), index=False, encoding='utf-8')
print("TABLE_J8  %d rows (secondary TEST metrics, macro and per class)" % len(J8))

# =====================================================================================
# 7. PER-CLASS comparison - ROC AUC, AP, Precision, Recall, F1 by class (PLAN 19.3)
# =====================================================================================
rows = []
for metric in ["roc_auc", "average_precision", "precision", "recall", "f1"]:
    for cls in ["Regular", "Elite", "Superstar"]:
        xr, xn = e10_any(R, metric, cls), e10_any(N, metric, cls)
        for k in xr.index:
            a, b = float(xr.loc[k, 'value']), float(xn.loc[k, 'value'])
            sup = xr.loc[k, 'n_support']
            supn = xn.loc[k, 'n_support']
            rows.append({"metric": metric, "class": cls, "dataset_id": k[0],
                         "position": k[0].split('_', 1)[0], "horizon": k[0].split('_', 1)[1],
                         "algorithm": k[1], "metric_route": "13.1",
                         "raw": a, "normalized": b, "delta": b - a, "sign": sgn(b - a),
                         "n_support_test_raw": (float(sup) if pd.notna(sup) else np.nan),
                         "n_support_test_normalized": (float(supn) if pd.notna(supn) else np.nan),
                         "support_identical": (bool(sup == supn) if pd.notna(sup) and pd.notna(supn) else None),
                         "small_support_caveat": bool(pd.notna(sup) and float(sup) <= 5),
                         "direction_definition": DIRECTION})
J9 = order(pd.DataFrame(rows), {"metric": ["roc_auc", "average_precision", "precision", "recall", "f1"],
                                "class": ["Regular", "Elite", "Superstar"], "position": POS, "horizon": HOR, "algorithm": ALG})
J9.to_csv(os.path.join(T, "TABLE_J9_perclass_comparison.csv"), index=False, encoding='utf-8')
print("TABLE_J9  %d rows (per-class comparison with TEST support)" % len(J9))

summ = []
for metric in ["roc_auc", "average_precision", "f1", "precision", "recall"]:
    for cls in ["Regular", "Elite", "Superstar"]:
        sub = J9[(J9.metric == metric) & (J9['class'] == cls)]
        summ.append(summarise(sub, "64 matched cells - per class", "%s (%s)" % (metric, cls)))
        for col, name, seq in [("position", "position", POS), ("horizon", "horizon", HOR), ("algorithm", "algorithm", ALG)]:
            for v in seq:
                summ.append(summarise(sub[sub[col] == v], "64 matched cells - per class", "%s (%s)" % (metric, cls), (name, v)))
J9s = pd.DataFrame(summ)
J9s.to_csv(os.path.join(T, "TABLE_J9b_perclass_delta_summaries.csv"), index=False, encoding='utf-8')
print("TABLE_J9b %d per-class summary rows" % len(J9s))

# =====================================================================================
# 8. Algorithm leadership changes (descriptive)
# =====================================================================================
rows = []
for metric, label in [("roc_auc", "Macro ROC AUC"), ("average_precision", "Macro Average Precision")]:
    sub = J1[J1.metric == metric]
    for ds in sorted(sub.dataset_id.unique()):
        s = sub[sub.dataset_id == ds]
        lr = s.loc[s.raw.idxmax()]
        ln = s.loc[s.normalized.idxmax()]
        tied_r = sorted(s[s.raw == s.raw.max()].algorithm.astype(str))
        tied_n = sorted(s[s.normalized == s.normalized.max()].algorithm.astype(str))
        rows.append({"level": "dataset", "key": ds, "metric": metric, "display_name": label,
                     "raw_leader": str(lr.algorithm), "raw_best": float(lr.raw),
                     "normalized_leader": str(ln.algorithm), "normalized_best": float(ln.normalized),
                     "leader_changed": str(lr.algorithm) != str(ln.algorithm),
                     "raw_tied_leaders": "|".join(tied_r), "normalized_tied_leaders": "|".join(tied_n),
                     "delta_of_best": float(ln.normalized) - float(lr.raw),
                     "direction_definition": DIRECTION})
for canon, label in [("roc_auc_strat", "Position-stratified Macro ROC AUC"),
                     ("average_precision_strat", "Position-stratified Macro AP")]:
    sub = J2[J2.canonical_metric_id == canon]
    for h in HOR:
        s = sub[sub.horizon == h]
        lr = s.loc[s.raw.idxmax()]
        ln = s.loc[s.normalized.idxmax()]
        rows.append({"level": "overall horizon", "key": h, "metric": canon, "display_name": label,
                     "raw_leader": str(lr.algorithm), "raw_best": float(lr.raw),
                     "normalized_leader": str(ln.algorithm), "normalized_best": float(ln.normalized),
                     "leader_changed": str(lr.algorithm) != str(ln.algorithm),
                     "raw_tied_leaders": str(lr.algorithm), "normalized_tied_leaders": str(ln.algorithm),
                     "delta_of_best": float(ln.normalized) - float(lr.raw),
                     "direction_definition": DIRECTION})
J10 = pd.DataFrame(rows)
J10.to_csv(os.path.join(T, "TABLE_J10_algorithm_leaders.csv"), index=False, encoding='utf-8')
print("TABLE_J10 %d rows; leaders changed = %d of %d"
      % (len(J10), int(J10.leader_changed.sum()), len(J10)))

# =====================================================================================
# 9. machine-readable master long table
# =====================================================================================
L = pd.DataFrame(LONG)
cols = ["comparison_level", "source_stage", "canonical_metric_id", "display_name", "metric_route",
        "dataset_id", "position", "horizon", "algorithm", "class",
        "raw_value", "normalized_value", "delta_normalized_minus_raw", "sign",
        "crosswalk_mapping", "direction_definition"]
for c in cols:
    if c not in L.columns:
        L[c] = np.nan
L = L[cols]
L.insert(0, "representation_pair", "NORMALIZED vs RAW")
L.insert(0, "stage", "E19")
L.to_csv(os.path.join(D, "E19_COMPARISON_LONG.csv"), index=False, encoding='utf-8')
print("E19_COMPARISON_LONG.csv  %d paired rows" % len(L))

# key uniqueness of the E19 long table
k = ["comparison_level", "canonical_metric_id", "metric_route", "dataset_id", "position",
     "horizon", "algorithm", "class"]
dup = int(L.duplicated(subset=k, keep=False).sum())
print("duplicate E19 scientific keys: %d" % dup)
assert dup == 0

print("\nstage 01 complete")
