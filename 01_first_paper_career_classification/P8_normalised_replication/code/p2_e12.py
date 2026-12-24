"""
E12 - algorithm comparison (E11-E18 instructions section 3). Descriptive ranking of the four algorithms on the
already-frozen test results; nothing is retrained or re-selected. Per-dataset rankings use route 13.1 (E10),
overall-horizon rankings use 13.2.2 / 13.2.3 for the co-primary metrics and 13.2.1 for the pooled secondaries.
Rank 1 = largest value; exact ties share the mean rank.
"""
from __future__ import annotations

import json
import math

from p2_common import (CLASSES, D11, D12, E10_OUT, Gates, fnum, mean_rank_desc, mpl, read_rows, savefig, spec_lists,
                       write_csv)

E10_METRICS = {"roc_auc": "macro_roc_auc", "average_precision": "macro_average_precision", "f1": "macro_f1",
               "precision": "macro_precision", "recall": "macro_recall", "accuracy": "accuracy"}
COPRIMARY_DS = ["macro_roc_auc", "macro_average_precision"]
COPRIMARY_OV = ["macro_roc_auc_strat", "macro_average_precision_strat"]


def run():
    from e10_common import load_spec
    spec = load_spec()
    POS, HOR, DS, ALG, _ = spec_lists(spec)
    G = Gates("E12")

    # ---- per dataset, route 13.1, from E10 test_metrics_macro
    tm = read_rows(E10_OUT / "test_metrics_macro.csv")
    val = {(r["dataset_id"], r["algorithm"], E10_METRICS[r["metric"]]): fnum(r["value"]) for r in tm}
    by_ds = []
    for d in DS:
        for met in E10_METRICS.values():
            v = [val[(d, a, met)] for a in ALG]
            rk, nt = mean_rank_desc(v)
            by_ds += [[d, met, "13.1", a, v[i], rk[i], nt[i]] for i, a in enumerate(ALG)]
    write_csv(D12 / "algorithm_ranking_by_dataset.csv",
              ["dataset_id", "metric", "route", "algorithm", "value", "rank", "n_tied"], by_ds)

    # ---- per class, route 13.1, from E10 TABLE_D (co-primary + secondary per-class metrics)
    td = read_rows(E10_OUT / "TABLE_D_test_performance.csv")
    tdv = {(r["dataset_id"], r["algorithm"], r["class"]): r for r in td}
    by_cls = []
    for d in DS:
        for c in CLASSES:
            for met in ("roc_auc", "average_precision", "f1", "precision", "recall"):
                v = [fnum(tdv[(d, a, c)][met]) for a in ALG]
                rk, nt = mean_rank_desc(v)
                by_cls += [[d, met, "13.1", a, v[i], rk[i], nt[i], c] for i, a in enumerate(ALG)]
    write_csv(D12 / "algorithm_ranking_by_class.csv",
              ["dataset_id", "metric", "route", "algorithm", "value", "rank", "n_tied", "class"], by_cls)

    # ---- overall horizon, from E11
    om = read_rows(D11 / "overall_horizon_metrics_macro.csv")
    ov = {(r["horizon"], r["algorithm"], r["metric"]): (fnum(r["value"]), r["route"]) for r in om}
    ov_metrics = [m for m in dict.fromkeys(r["metric"] for r in om) if "baseline" not in m]
    by_ov = []
    for h in HOR:
        for met in ov_metrics:
            v = [ov[(h, a, met)][0] for a in ALG]
            route = ov[(h, ALG[0], met)][1]
            rk, nt = mean_rank_desc(v)
            by_ov += [[h, met, route, a, v[i], rk[i], nt[i]] for i, a in enumerate(ALG)]
    write_csv(D12 / "algorithm_ranking_overall_horizon.csv",
              ["horizon", "metric", "route", "algorithm", "value", "rank", "n_tied"], by_ov)

    # ---- leaders and wins (a shared first place counts for every algorithm sharing it)
    lead = {}
    for r in by_ds:
        if r[1] in COPRIMARY_DS and r[5] == min(x[5] for x in by_ds if x[0] == r[0] and x[1] == r[1]):
            lead.setdefault((r[0], r[1]), []).append(r[3])
    grid = []
    for d in DS:
        la, lp = lead[(d, COPRIMARY_DS[0])], lead[(d, COPRIMARY_DS[1])]
        grid.append([d, "|".join(la), "|".join(lp), bool(set(la) & set(lp))])
    write_csv(D12 / "best_algorithm_grid.csv", ["dataset_id", "leader_roc_auc", "leader_ap", "agree"], grid)
    wins = []
    for a in ALG:
        led_r = [d for d in DS if a in lead[(d, COPRIMARY_DS[0])]]
        led_p = [d for d in DS if a in lead[(d, COPRIMARY_DS[1])]]
        both = [d for d in led_r if d in led_p]
        by_pos = {p: {"roc_auc": sum(d.startswith(p + "_") for d in led_r), "ap": sum(d.startswith(p + "_") for d in led_p),
                      "both": sum(d.startswith(p + "_") for d in both)} for p in POS}
        by_hor = {h: {"roc_auc": sum(d.split("_", 1)[1] == h for d in led_r),
                      "ap": sum(d.split("_", 1)[1] == h for d in led_p),
                      "both": sum(d.split("_", 1)[1] == h for d in both)} for h in HOR}
        wins.append([a, len(led_r), len(led_p), len(both), json.dumps(by_pos), json.dumps(by_hor)])
    write_csv(D12 / "win_summary.csv", ["algorithm", "n_led_roc_auc", "n_led_ap", "n_led_both", "by_position",
                                        "by_horizon"], wins)

    # ---- TABLE E1: values side by side, both levels, both co-primary metrics, route stated
    e1 = []
    for d in DS:
        for met in COPRIMARY_DS:
            rows = [r for r in by_ds if r[0] == d and r[1] == met]
            e1.append(["dataset", d, met, "13.1"] + [r[4] for r in rows] + [r[5] for r in rows]
                      + ["|".join(lead[(d, met)])])
    for h in HOR:
        for met in COPRIMARY_OV:
            rows = [r for r in by_ov if r[0] == h and r[1] == met]
            best = min(r[5] for r in rows)
            e1.append(["overall_horizon", h, met, rows[0][2]] + [r[4] for r in rows] + [r[5] for r in rows]
                      + ["|".join(r[3] for r in rows if r[5] == best)])
    write_csv(D12 / "TABLE_E1_algorithm_comparison.csv",
              ["level", "key", "metric", "route"] + [f"value_{a}" for a in ALG] + [f"rank_{a}" for a in ALG]
              + ["leader"], e1)

    # ---- figures
    plt = mpl()
    import numpy as np
    for met, ovm, fname, lab in ((COPRIMARY_DS[0], COPRIMARY_OV[0], "algo_comparison_roc_auc.png",
                                  "Macro ROC AUC"),
                                 (COPRIMARY_DS[1], COPRIMARY_OV[1], "algo_comparison_ap.png", "Macro AP")):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5), gridspec_kw={"width_ratios": [4, 1.3]})
        x = np.arange(len(DS))
        wdt = 0.2
        for i, a in enumerate(ALG):
            ax1.bar(x + (i - 1.5) * wdt, [val[(d, a, met)] for d in DS], wdt, label=a)
            ax2.bar(np.arange(len(HOR)) + (i - 1.5) * wdt, [ov[(h, a, ovm)][0] for h in HOR], wdt, label=a)
        ax1.set_xticks(x, DS, rotation=60, ha="right")
        ax1.set_title(f"{lab} per dataset (route 13.1, E10 test)")
        ax2.set_xticks(np.arange(len(HOR)), HOR)
        ax2.set_title(f"{lab} overall horizon\n(position-stratified, route "
                      f"{'13.2.2' if 'roc' in met else '13.2.3'})")
        if "average_precision" in met:
            ax2.plot(np.arange(len(HOR)), [ov[(h, ALG[0], 'macro_average_precision_baseline_strat')][0]
                                           for h in HOR], "k--", lw=1, label="baseline_strat")
            ax1.axhline(1 / 3, color="k", ls="--", lw=1, label="baseline (mean prevalence = 1/3)")
        for ax in (ax1, ax2):
            ax.set_ylim(0, 1)
            ax.legend(fontsize=7)
        savefig(fig, D12 / "figures" / fname)

    # ---- PASS gates: rankings reproduce Tables D / D2 exactly; routes
    tbm = {(r["dataset_id"], r["algorithm"], r["metric"]): r["value"] for r in tm}
    inv = {v: k for k, v in E10_METRICS.items()}
    bad = [r for r in by_ds if fmt_eq(r[4], tbm[(r[0], r[3], inv[r[1]])]) is False]
    G.check("per-dataset ranking values reproduce E10 test_metrics_macro exactly", not bad, len(bad), 0)
    bad = [r for r in by_cls if fmt_eq(r[4], tdv[(r[0], r[3], r[7])][r[1]]) is False]
    G.check("per-class ranking values reproduce TABLE_D exactly", not bad, len(bad), 0)
    d2 = read_rows(D11 / "TABLE_D2_overall_horizon_performance.csv")
    d2v = {(r["horizon"], r["algorithm"]): r for r in d2 if r["class"] == "macro"}
    col = {"macro_roc_auc_strat": "roc_auc_strat_13.2.2", "macro_average_precision_strat": "average_precision_strat_13.2.3",
           "pooled_f1": "f1_pooled_13.2.1", "pooled_precision": "precision_pooled_13.2.1",
           "pooled_recall": "recall_pooled_13.2.1"}
    bad = [r for r in by_ov if r[1] in col and fmt_eq(r[4], d2v[(r[0], r[3])][col[r[1]]]) is False]
    G.check("overall-horizon ranking values reproduce TABLE_D2 exactly", not bad, len(bad), 0)
    G.check("per-dataset rankings use route 13.1 only", {r[2] for r in by_ds} == {"13.1"}, {r[2] for r in by_ds})
    G.check("co-primary overall rankings use 13.2.2 / 13.2.3",
            all(r[2] == ("13.2.2" if r[1] == COPRIMARY_OV[0] else "13.2.3") for r in by_ov if r[1] in COPRIMARY_OV),
            "ok")
    mixed = [m for m in {r[1] for r in by_ov} if len({r[2] for r in by_ov if r[1] == m}) > 1]
    G.check("no metric mixes routes", not mixed, mixed)
    G.check("every rank lies in [1,4]", all(1 <= r[5] <= 4 for r in by_ds + by_ov + by_cls), "ok")
    G.record("no model retrained or re-selected", "E12 reads persisted E10/E11 tables only")
    G.finish()


def fmt_eq(v, s):
    """Exact reproduction: the value written equals the source cell, NaN == NaN."""
    a, b = float(v), fnum(s)
    if math.isnan(a) and math.isnan(b):
        return True
    return a == b
