"""
E11 - overall horizon results (E11-E18 instructions section 2, PLAN 14.3).

Per (horizon, algorithm): the four position models' persisted E10 predictions are pooled for the HARD-LABEL
route 13.2.1 only; ROC AUC (13.2.2) and AP (13.2.3) are computed WITHIN each position on that position's own
probability column and combined by the frozen weights. No probability vector spanning more than one position
model ever reaches roc_auc_score / average_precision_score: within_position_score() refuses it, and a
synthetic unit test proves the refusal (cross_position_guard_test.log).
"""
from __future__ import annotations

import math

import numpy as np

from p2_common import (CLASSES, D11, LABELS, Gates, atomic_write_text, fmt, load_pred, spec_lists, split_manifest,
                       utc_now, write_csv, write_json, AUDIT)

PROBA = ["p_Regular", "p_Elite", "p_Superstar"]


class CrossPositionError(ValueError):
    pass


def within_position_score(part, c):
    """(yb, score) for class c from ONE position's predictions. Refuses a frame spanning >1 position."""
    pos = set(part["position"])
    if len(pos) != 1:
        raise CrossPositionError(f"refused: the probability vector spans {len(pos)} position models {sorted(pos)}")
    yb = (part["y_true"].to_numpy() == c).astype(int)
    return yb, part[PROBA[c]].to_numpy(dtype=float)


def guarded_auc_ap(part, c):
    from sklearn.metrics import average_precision_score, roc_auc_score
    yb, score = within_position_score(part, c)           # sliced BEFORE any metric call
    n_pos = int(yb.sum())
    n_neg = int(len(yb) - n_pos)
    if n_pos >= 1 and n_neg >= 1:
        return n_pos, n_neg, float(roc_auc_score(yb, score)), float(average_precision_score(yb, score))
    return n_pos, n_neg, float("nan"), float("nan")


def guard_test():
    """Builds a synthetic two-position vector and asserts the metric code path REFUSES it."""
    import pandas as pd
    rng = np.random.default_rng(42)
    n = 20
    p = rng.dirichlet([1, 1, 1], size=n)
    df = pd.DataFrame({"wyscout_id": range(n), "position": ["DEF"] * 10 + ["MID"] * 10,
                       "y_true": [0, 1, 2, 0] * 5, "y_pred": [0] * n,
                       "p_Regular": p[:, 0], "p_Elite": p[:, 1], "p_Superstar": p[:, 2]})
    lines = [f"cross-position guard test  {utc_now()}",
             "input: a synthetic 20-row probability vector spanning TWO position models (DEF x10, MID x10)"]
    refused = {}
    for c in LABELS:
        try:
            guarded_auc_ap(df, c)
            refused[c] = False
            lines.append(f"class {CLASSES[c]}: NOT refused  <- DEFECT")
        except CrossPositionError as e:
            refused[c] = True
            lines.append(f"class {CLASSES[c]}: refused - {e}")
    one = df[df.position == "DEF"]
    try:
        guarded_auc_ap(one, 1)
        ok_single = True
        lines.append("control: a single-position (DEF) slice is accepted")
    except CrossPositionError:
        ok_single = False
        lines.append("control: a single-position slice was refused  <- DEFECT")
    passed = all(refused.values()) and ok_single
    lines.append(f"VERDICT: {'PASS - the code path refuses a mixed vector' if passed else 'FAIL'}")
    atomic_write_text(D11 / "cross_position_guard_test.log", "\n".join(lines) + "\n")
    return passed


def run():
    import pandas as pd
    from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
    from e10_common import load_spec
    spec = load_spec()
    POS, HOR, _, ALG, _ = spec_lists(spec)
    G = Gates("E11")
    man = split_manifest()
    test = man[man.split == "TEST"]
    test_ids = set(int(i) for i in test.wyscout_id)
    n_unique = test.wyscout_id.nunique()
    G.check("guard test refuses a two-position probability vector", guard_test(), "refused", "refused")

    asserts, hard, auc_rows, ap_rows, macro_rows, d2 = [], [], [], [], [], []
    for h in HOR:
        tman = test[test.horizon == h]
        man_cls = tman.groupby("final_class").wyscout_id.nunique().reindex(CLASSES, fill_value=0)
        for m in ALG:
            parts = {p: load_pred(f"{p}_{h}", m) for p in POS}
            for p, df in parts.items():
                G.check(f"{h} {m} {p}: file is one position, one horizon, one algorithm",
                        set(df.position) == {p} and set(df.horizon) == {h} and set(df.algorithm) == {m},
                        f"{sorted(set(df.position))}/{sorted(set(df.horizon))}/{sorted(set(df.algorithm))}")
            pooled = pd.concat([parts[p] for p in POS], ignore_index=True)
            pooled = pooled.sort_values("wyscout_id", kind="mergesort").reset_index(drop=True)
            ids = pooled.wyscout_id.astype(int)
            cls_tot = pooled.y_true.value_counts().reindex(LABELS, fill_value=0)
            checks = [("10-A", "pooled wyscout_id is unique", ids.is_unique, int(ids.duplicated().sum()), 0),
                      ("10-B", "set(pooled ids) == TEST id set in SPLIT_MANIFEST", set(ids) == test_ids,
                       len(set(ids) ^ test_ids), 0),
                      ("10-C", "len(pooled) == number of unique TEST ids", len(pooled) == n_unique,
                       len(pooled), n_unique),
                      ("10-D", "pooled class totals == manifest TEST class totals",
                       [int(v) for v in cls_tot] == [int(v) for v in man_cls],
                       [int(v) for v in cls_tot], [int(v) for v in man_cls])]
            for code, txt, ok, obs, exp in checks:
                asserts.append([h, m, f"ASSERT {code}: {txt}", "PASS" if ok else "FAIL", obs, exp])
                G.check(f"{h} {m} ASSERT {code}", ok, obs, exp)
            out = pooled[["wyscout_id", "position", "y_true", "y_pred"] + PROBA]
            write_csv(D11 / "pooled_predictions" / f"{h}__{m}.csv", list(out.columns),
                      [[int(r.wyscout_id), r.position, int(r.y_true), int(r.y_pred)]
                       + [repr(float(getattr(r, c))) for c in PROBA] for r in out.itertuples()])

            # ---- route 13.2.1: hard labels, pooled directly
            yt, yp = pooled.y_true.to_numpy(), pooled.y_pred.to_numpy()
            pr, rc, f1, sup = precision_recall_fscore_support(yt, yp, labels=LABELS, average=None, zero_division=0)
            pm, rm, fm, _ = precision_recall_fscore_support(yt, yp, labels=LABELS, average="macro",
                                                            zero_division=0)
            for name, vals, mac in (("pooled_precision", pr, pm), ("pooled_recall", rc, rm), ("pooled_f1", f1, fm)):
                for j, cn in enumerate(CLASSES):
                    hard.append([h, m, name, cn, float(vals[j]), int(sup[j]), "13.2.1"])
                hard.append([h, m, name, "macro", float(mac), len(pooled), "13.2.1"])
                macro_rows.append([h, m, name, float(mac), "13.2.1"])
            acc = float(accuracy_score(yt, yp))
            hard.append([h, m, "pooled_accuracy", "macro", acc, len(pooled), "13.2.1"])
            macro_rows.append([h, m, "pooled_accuracy", acc, "13.2.1"])
            cm = confusion_matrix(yt, yp, labels=LABELS)
            write_csv(D11 / "overall_confusion_matrices" / f"{h}__{m}.csv",
                      ["true_class", "pred_Regular_pooled_13.2.1", "pred_Elite_pooled_13.2.1",
                       "pred_Superstar_pooled_13.2.1"],
                      [[CLASSES[j]] + [int(v) for v in cm[j]] for j in range(3)])

            # ---- routes 13.2.2 / 13.2.3: WITHIN position only
            auc_s, ap_s, base_s, lift_s = [], [], [], []
            for c in LABELS:
                per = []
                for p in POS:
                    n_pos, n_neg, auc, ap = guarded_auc_ap(parts[p], c)
                    per.append((p, n_pos, n_neg, auc, ap, n_pos / len(parts[p])))
                w = [(r[1] * r[2]) for r in per]
                inc_auc = [i for i, r in enumerate(per) if w[i] > 0 and math.isfinite(r[3])]
                inc_ap = [i for i, r in enumerate(per) if r[1] >= 1 and r[2] >= 1 and math.isfinite(r[4])]
                a_s = (sum(w[i] * per[i][3] for i in inc_auc) / sum(w[i] for i in inc_auc)) if inc_auc else math.nan
                sp = sum(per[i][1] for i in inc_ap)
                p_s = (sum(per[i][1] * per[i][4] for i in inc_ap) / sp) if inc_ap else math.nan
                b_s = (sum(per[i][1] * per[i][5] for i in inc_ap) / sp) if inc_ap else math.nan
                l_s = p_s / b_s if inc_ap and b_s > 0 else math.nan
                auc_s.append(a_s); ap_s.append(p_s); base_s.append(b_s); lift_s.append(l_s)
                for i, (p, n_pos, n_neg, auc, ap, prev) in enumerate(per):
                    auc_rows.append([h, m, CLASSES[c], p, n_pos, n_neg, n_pos * n_neg, auc, i in inc_auc, a_s,
                                     "13.2.2"])
                    ap_rows.append([h, m, CLASSES[c], p, n_pos, n_neg, prev, ap, i in inc_ap, p_s, b_s, l_s,
                                    "13.2.3"])
            mac_auc = float(np.mean(auc_s))                  # UNWEIGHTED over the three classes
            mac_ap = float(np.mean(ap_s))
            mac_base = float(np.mean(base_s))
            macro_rows += [[h, m, "macro_roc_auc_strat", mac_auc, "13.2.2"],
                           [h, m, "macro_average_precision_strat", mac_ap, "13.2.3"],
                           [h, m, "macro_average_precision_baseline_strat", mac_base, "13.2.3"]]
            look = {(r[2], r[3]): r[4] for r in hard if r[0] == h and r[1] == m}
            for j, cn in enumerate(CLASSES + ["macro"]):
                s = int(sup[j]) if j < 3 else len(pooled)
                d2.append([h, m, cn, look[("pooled_precision", cn)], look[("pooled_recall", cn)],
                           look[("pooled_f1", cn)],
                           auc_s[j] if j < 3 else mac_auc, ap_s[j] if j < 3 else mac_ap,
                           base_s[j] if j < 3 else mac_base, lift_s[j] if j < 3 else (mac_ap / mac_base), s])

    write_csv(D11 / "assert_10A_10D.csv", ["horizon", "algorithm", "assertion", "verdict", "observed", "expected"],
              asserts)
    write_csv(D11 / "pooled_hardlabel_metrics.csv",
              ["horizon", "algorithm", "metric", "class", "value", "n_support", "route"], hard)
    write_csv(D11 / "position_stratified_auc.csv",
              ["horizon", "algorithm", "class", "position", "n_pos", "n_neg", "w", "AUC", "included", "AUC_strat",
               "route"], auc_rows)
    write_csv(D11 / "position_stratified_ap.csv",
              ["horizon", "algorithm", "class", "position", "n_pos", "n_neg", "prevalence", "AP", "included",
               "AP_strat", "baseline_strat", "lift_strat", "route"], ap_rows)
    write_csv(D11 / "overall_horizon_metrics_macro.csv", ["horizon", "algorithm", "metric", "value", "route"],
              macro_rows)
    write_csv(D11 / "TABLE_D2_overall_horizon_performance.csv",
              ["horizon", "algorithm", "class", "precision_pooled_13.2.1", "recall_pooled_13.2.1",
               "f1_pooled_13.2.1", "roc_auc_strat_13.2.2", "average_precision_strat_13.2.3",
               "ap_baseline_strat_13.2.3", "ap_lift_strat_13.2.3_descriptive", "n_support"], d2)

    combos = {(r[0], r[1]) for r in asserts}
    G.check("ASSERT 10-A..10-D recorded for all 16 (horizon, algorithm) combinations", len(combos) == 16,
            len(combos), 16)
    G.check("every ASSERT 10-A..10-D passed", all(r[3] == "PASS" for r in asserts),
            sum(r[3] == "PASS" for r in asserts), len(asserts))
    G.check("pooled_predictions holds 16 files", len(list((D11 / "pooled_predictions").glob("*.csv"))) == 16,
            len(list((D11 / "pooled_predictions").glob("*.csv"))), 16)
    G.check("every AP_strat row carries its baseline_strat",
            all(isinstance(r[10], float) and math.isfinite(r[10]) for r in ap_rows), len(ap_rows), len(ap_rows))
    G.check("routes: hard labels 13.2.1, AUC 13.2.2, AP 13.2.3, never mixed inside one file",
            {r[6] for r in hard} == {"13.2.1"} and {r[10] for r in auc_rows} == {"13.2.2"}
            and {r[12] for r in ap_rows} == {"13.2.3"}, "ok")
    G.check("w == n_pos * n_neg in every AUC row", all(r[6] == r[4] * r[5] for r in auc_rows), "ok")
    n_undef = sum(1 for r in auc_rows if not math.isfinite(r[7]))
    G.record("per-position AUC/AP undefined (n_pos or n_neg == 0), excluded from the strata", n_undef)
    write_json(AUDIT / "E11_ASSERTS.json", {"utc": utc_now(), "n_combinations": len(combos),
                                            "n_assertions": len(asserts),
                                            "n_pass": sum(r[3] == "PASS" for r in asserts),
                                            "guard_test_refused_mixed_vector": True,
                                            "ap_rows_with_baseline": len(ap_rows), "ap_rows": len(ap_rows),
                                            "records": [dict(zip(["horizon", "algorithm", "assertion", "verdict",
                                                                  "observed", "expected"], map(str, r)))
                                                        for r in asserts]})
    G.finish()
