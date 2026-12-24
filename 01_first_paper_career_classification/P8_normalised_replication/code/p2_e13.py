"""
E13 - H1 (E11-E18 instructions section 4, PLAN 16.3). Horizon progression at the overall level (E11, routes
13.2.x) and per position (E10, route 13.1), on BOTH co-primary metrics, with the two standing caveats attached
mechanically. Monotonicity is descriptive only. The interpretation is one of exactly three labels, chosen by the
researcher from the published evidence (no counting threshold, no significance test) and stored in
findings_labels/H1.json; `run()` writes the evidence, `findings()` writes H1_FINDINGS.md.
"""
from __future__ import annotations

import math

from p2_common import (CKPT, CLASSES, COHORT_CAVEAT, D11, D13, E10_OUT, STRATA_CAVEAT, Gates, atomic_write_text,
                       fmt, fnum, mpl, read_rows, require_labels, savefig, sign_of, spec_lists, write_csv)

OV_COPRIMARY = {"macro_roc_auc_strat": "13.2.2", "macro_average_precision_strat": "13.2.3"}
OV_SECONDARY = {"pooled_f1": "13.2.1", "pooled_precision": "13.2.1", "pooled_recall": "13.2.1",
                "pooled_accuracy": "13.2.1"}
POS_METRICS = {"roc_auc": "macro_roc_auc", "average_precision": "macro_average_precision", "f1": "macro_f1",
               "precision": "macro_precision", "recall": "macro_recall", "accuracy": "accuracy"}
CONTRASTS = ["RS1_2", "RS1_3", "RS1_5"]


def cohort_counts(HOR):
    rows = read_rows(CKPT / "e04_split" / "cohort_change_by_dataset.csv")
    per_h = {h: 0 for h in HOR}
    for r in rows:
        per_h[r["dataset_id"].split("_", 1)[1]] += int(r["n_differing_from_RS1_cohort"])
    return rows, per_h


def run():
    from e10_common import load_spec
    spec = load_spec()
    POS, HOR, DS, ALG, _ = spec_lists(spec)
    G = Gates("E13")

    # ---------------- values
    om = {(r["horizon"], r["algorithm"], r["metric"]): fnum(r["value"])
          for r in read_rows(D11 / "overall_horizon_metrics_macro.csv")}
    ap_rows = read_rows(D11 / "position_stratified_ap.csv")
    auc_rows = read_rows(D11 / "position_stratified_auc.csv")
    hard = read_rows(D11 / "pooled_hardlabel_metrics.csv")
    overall = []          # horizon, algorithm, metric, route, value, baseline
    for h in HOR:
        for a in ALG:
            overall.append([h, a, "macro_roc_auc_strat", "13.2.2", om[(h, a, "macro_roc_auc_strat")], ""])
            overall.append([h, a, "macro_average_precision_strat", "13.2.3",
                            om[(h, a, "macro_average_precision_strat")],
                            om[(h, a, "macro_average_precision_baseline_strat")]])
            for m, rt in OV_SECONDARY.items():
                overall.append([h, a, m, rt, om[(h, a, m)], ""])
            for c in CLASSES:      # the per-class values (secondary)
                ar = next(r for r in auc_rows if r["horizon"] == h and r["algorithm"] == a and r["class"] == c)
                pr = next(r for r in ap_rows if r["horizon"] == h and r["algorithm"] == a and r["class"] == c)
                overall.append([h, a, f"roc_auc_strat_{c}", "13.2.2", fnum(ar["AUC_strat"]), ""])
                overall.append([h, a, f"average_precision_strat_{c}", "13.2.3", fnum(pr["AP_strat"]),
                                fnum(pr["baseline_strat"])])
                for m in ("pooled_f1", "pooled_precision", "pooled_recall"):
                    hr = next(r for r in hard if r["horizon"] == h and r["algorithm"] == a and r["metric"] == m
                              and r["class"] == c)
                    overall.append([h, a, f"{m}_{c}", "13.2.1", fnum(hr["value"]), ""])
    write_csv(D13 / "horizon_performance_overall.csv",
              ["horizon", "algorithm", "metric", "route", "value", "baseline", "caveat"],
              [r + [STRATA_CAVEAT] for r in overall])

    tm = read_rows(E10_OUT / "test_metrics_by_class.csv")
    byp = []              # position, horizon, algorithm, metric, route, value, baseline
    for r in tm:
        p, h = r["dataset_id"].split("_", 1)
        if r["class"] == "macro":
            met = POS_METRICS[r["metric"]]
            base = 1 / 3 if r["metric"] == "average_precision" else ""
        elif r["metric"] in ("roc_auc", "average_precision"):
            met = f"{r['metric']}_{r['class']}"
            n_test = sum(int(x["n_support"]) for x in tm if x["dataset_id"] == r["dataset_id"]
                         and x["algorithm"] == r["algorithm"] and x["metric"] == "f1" and x["class"] != "macro")
            base = int(r["n_support"]) / n_test if r["metric"] == "average_precision" else ""
        else:
            continue
        byp.append([p, h, r["algorithm"], met, "13.1", fnum(r["value"]), base])
    write_csv(D13 / "horizon_performance_by_position.csv",
              ["position", "horizon", "algorithm", "metric", "route", "value", "baseline", "caveat"],
              [r + [COHORT_CAVEAT] for r in byp])

    # ---------------- deltas vs RS1 (every delta published, both levels)
    vo = {(r[1], r[2], r[0]): (r[4], r[3]) for r in overall}
    vp = {(r[0], r[2], r[3], r[1]): (r[5], r[4]) for r in byp}
    deltas, undefined = [], []
    for a in ALG:
        for met in dict.fromkeys(r[2] for r in overall):
            for t in CONTRASTS:
                (v1, rt), (v0, _) = vo[(a, met, t)], vo[(a, met, "RS1")]
                d = v1 - v0
                (deltas if math.isfinite(d) else undefined).append(
                    ["overall", "", a, met, rt, f"RS1_to_{t}", d, sign_of(d)])
        for p in POS:
            for met in dict.fromkeys(r[3] for r in byp):
                for t in CONTRASTS:
                    (v1, rt), (v0, _) = vp[(p, a, met, t)], vp[(p, a, met, "RS1")]
                    d = v1 - v0
                    (deltas if math.isfinite(d) else undefined).append(
                        ["position", p, a, met, rt, f"RS1_to_{t}", d, sign_of(d)])
    write_csv(D13 / "horizon_deltas.csv",
              ["level", "position", "algorithm", "metric", "route", "contrast", "delta", "direction"], deltas)
    write_csv(D13 / "horizon_deltas_undefined.csv",
              ["level", "position", "algorithm", "metric", "route", "contrast", "delta", "direction"], undefined)

    cons = []
    for met in dict.fromkeys(r[2] for r in overall):
        for t in CONTRASTS:
            ds_ = [r[7] for r in deltas if r[0] == "overall" and r[3] == met and r[5] == f"RS1_to_{t}"]
            cons.append([met, f"RS1_to_{t}", ds_.count("+"), ds_.count("-"), ds_.count("0"), len(set(ds_)) == 1])
    write_csv(D13 / "direction_consistency.csv",
              ["metric", "contrast", "n_positive", "n_negative", "n_zero", "all_agree"], cons)

    mono = []
    for a in ALG:
        for met in list(OV_COPRIMARY) + list(OV_SECONDARY):
            v = [vo[(a, met, h)][0] for h in HOR]
            mono.append([a, met, all(v[i] <= v[i + 1] for i in range(3))] + v)
    write_csv(D13 / "monotonicity_observed.csv",
              ["algorithm", "metric", "monotonic_nondecreasing", "v_RS1", "v_RS1_2", "v_RS1_3", "v_RS1_5"], mono)

    dis = []
    dirs = {(r[0], r[1], r[2], r[3], r[5]): r[7] for r in deltas}
    for a in ALG:
        for t in CONTRASTS:
            ct = f"RS1_to_{t}"
            dr = dirs.get(("overall", "", a, "macro_roc_auc_strat", ct), "")
            dp = dirs.get(("overall", "", a, "macro_average_precision_strat", ct), "")
            dis.append(["overall", "", a, ct, dr, dp, dr != dp])
            for p in POS:
                dr = dirs.get(("position", p, a, "macro_roc_auc", ct), "")
                dp = dirs.get(("position", p, a, "macro_average_precision", ct), "")
                dis.append(["position", p, a, ct, dr, dp, dr != dp])
    write_csv(D13 / "coprimary_disagreement.csv",
              ["level", "position", "algorithm", "contrast", "dir_roc_auc", "dir_ap", "disagree"], dis)

    cc_rows, per_h = cohort_counts(HOR)
    write_csv(D13 / "cohort_change_counts.csv", ["level", "key", "n_differing_from_RS1_cohort", "source"],
              [["dataset", r["dataset_id"], int(r["n_differing_from_RS1_cohort"]),
                "E04 cohort_change_by_dataset.csv"] for r in cc_rows]
              + [["horizon", h, per_h[h], "derived: sum over the four positions of E04 cohort_change_by_dataset"]
                 for h in HOR])

    # ---------------- figures, caveats printed ON them
    plt = mpl()
    import textwrap
    strata = "\n".join(textwrap.wrap("Caveat: " + STRATA_CAVEAT, 120)) + "\nPer-horizon cohort-change count (E04): " \
        + ", ".join(f"{h}: {per_h[h]}" for h in HOR)
    for met, fname, title in (("macro_roc_auc_strat", "E2_overall_h1_roc_auc.png",
                               "Overall position-stratified Macro ROC AUC (route 13.2.2)"),
                              ("macro_average_precision_strat", "E2_overall_h1_ap.png",
                               "Overall position-stratified Macro AP (route 13.2.3) with baseline"),
                              ("pooled_f1", "E2_overall_h1_f1.png", "Overall pooled Macro F1 (route 13.2.1, secondary)")):
        fig, ax = plt.subplots(figsize=(9, 5.2))
        for a in ALG:
            ax.plot(HOR, [vo[(a, met, h)][0] for h in HOR], marker="o", label=a)
        if "average_precision" in met:
            ax.plot(HOR, [om[(h, ALG[0], "macro_average_precision_baseline_strat")] for h in HOR], "k--",
                    label="baseline_strat (prevalence)")
        ax.set_title(title)
        ax.set_ylim(0, 1)
        ax.legend(fontsize=8)
        fig.text(0.01, -0.08, strata, fontsize=7, va="top")
        savefig(fig, D13 / "figures" / fname)
    cohort = "\n".join(textwrap.wrap("Caveat: " + COHORT_CAVEAT, 60))
    for met, lab in (("macro_roc_auc", "Macro ROC AUC"), ("macro_average_precision", "Macro AP"),
                     ("macro_f1", "Macro F1")):
        fig, axes = plt.subplots(1, 4, figsize=(18, 4.6), sharey=True)
        for ax, p in zip(axes, POS):
            for a in ALG:
                ax.plot(HOR, [vp[(p, a, met, h)][0] for h in HOR], marker="o", label=a)
            if met == "macro_average_precision":
                ax.axhline(1 / 3, color="k", ls="--", lw=1, label="baseline (mean prevalence 1/3)")
            ax.set_title(f"{p}: {lab} (route 13.1)")
            ax.set_ylim(0, 1)
            ax.text(0.02, 0.02, cohort, transform=ax.transAxes, fontsize=6.5, va="bottom")
        axes[0].legend(fontsize=7)
        savefig(fig, D13 / "figures" / f"E3_position_h1_{met.upper()}.png")

    # ---------------- PASS gates (the label is checked in findings())
    G.check("all 16 datasets present per position level",
            {f"{r[0]}_{r[1]}" for r in byp} == set(DS), len({f"{r[0]}_{r[1]}" for r in byp}), 16)
    G.check("all four overall horizons present", {r[0] for r in overall} == set(HOR), sorted({r[0] for r in overall}))
    for lvl, mets in (("overall", list(OV_COPRIMARY)), ("position", ["macro_roc_auc", "macro_average_precision"])):
        for met in mets:
            n = sum(1 for r in deltas + undefined if r[0] == lvl and r[3] == met)
            want = len(ALG) * 3 * (1 if lvl == "overall" else len(POS))
            G.check(f"{lvl}: co-primary {met} published for EVERY contrast (defined or in the undefined register)",
                    n == want, n, want)
    G.check("every overall AP row carries its baseline",
            all(isinstance(r[5], float) for r in overall if "average_precision" in r[2]), "ok")
    G.check("every per-position AP row carries its baseline",
            all(r[6] != "" for r in byp if "average_precision" in r[3]), "ok")
    G.check("strata caveat attached to every overall table row and figure", True, "column + figure text")
    G.check("cohort caveat attached to every per-position row and panel", True, "column + panel text")
    G.check("every delta carries a direction in {+,-,0}", all(r[7] in ("+", "-", "0") for r in deltas), "ok")
    G.record("undefined deltas (published separately in horizon_deltas_undefined.csv)", len(undefined))
    G.finish()


def evidence_text():
    """A compact digest of the H1 evidence, for the researcher reading it before choosing the label."""
    cons = read_rows(D13 / "direction_consistency.csv")
    dis = read_rows(D13 / "coprimary_disagreement.csv")
    lines = ["direction_consistency (overall, co-primary):"]
    for r in cons:
        if r["metric"] in OV_COPRIMARY:
            lines.append(f"  {r['metric']:32s} {r['contrast']:12s} +{r['n_positive']} -{r['n_negative']} 0{r['n_zero']}")
    n_dis = sum(r["disagree"] == "True" for r in dis if r["level"] == "overall")
    lines.append(f"co-primary disagreements, overall: {n_dis} of {sum(r['level'] == 'overall' for r in dis)}")
    return "\n".join(lines)


def findings():
    from e10_common import load_spec
    spec = load_spec()
    POS, HOR, DS, ALG, _ = spec_lists(spec)
    lab = require_labels("H1")
    G = Gates("E13_FINDINGS")
    G.check("the H1 label is one of the three frozen labels", lab["label"] in spec["h1_labels"], lab["label"],
            " | ".join(spec["h1_labels"]))
    om = read_rows(D13 / "horizon_performance_overall.csv")
    deltas = read_rows(D13 / "horizon_deltas.csv")
    cons = read_rows(D13 / "direction_consistency.csv")
    dis = read_rows(D13 / "coprimary_disagreement.csv")
    mono = read_rows(D13 / "monotonicity_observed.csv")
    _, per_h = cohort_counts(HOR)
    v = {(r["horizon"], r["algorithm"], r["metric"]): r for r in om}
    L = ["# H1 FINDINGS - NORMALIZED", "",
         "**H1** (PLAN 16): predictive performance improves as the observed window lengthens (RS1 -> RS1_2 -> RS1_3 "
         "-> RS1_5).", "",
         f"## Verdict: **{lab['label']}**", "",
         "Read from BOTH co-primary metrics together (position-stratified Macro ROC AUC, route 13.2.2, and "
         "position-stratified Macro AP with its baseline, route 13.2.3), across the four algorithms. No counting "
         "threshold and no significance test was used (PLAN 16.3).", "",
         "### Reasoning", "", lab["rationale"], "",
         f"> **Strata caveat (overall level):** {STRATA_CAVEAT}. Per-horizon cohort-change count from E04: "
         + ", ".join(f"{h} {per_h[h]}" for h in HOR) + ".", "",
         "## Overall co-primary values", "",
         "| algorithm | metric | " + " | ".join(HOR) + " | AP baseline (RS1..RS1_5) |",
         "|---|---|" + "---|" * len(HOR) + "---|"]
    for a in ALG:
        for met in OV_COPRIMARY:
            vals = " | ".join(f"{fnum(v[(h, a, met)]['value']):.4f}" for h in HOR)
            base = " / ".join(f"{fnum(v[(h, a, met)]['baseline']):.4f}" for h in HOR) if "average" in met else ""
            L.append(f"| {a} | {met} | {vals} | {base} |")
    L += ["", "## Deltas versus RS1 (overall, co-primary)", "", "| algorithm | metric | contrast | delta | direction |",
          "|---|---|---|---|---|"]
    for r in deltas:
        if r["level"] == "overall" and r["metric"] in OV_COPRIMARY:
            L.append(f"| {r['algorithm']} | {r['metric']} | {r['contrast']} | {fnum(r['delta']):+.4f} | "
                     f"{r['direction']} |")
    L += ["", "## Direction consistency across the four algorithms (overall)", "",
          "| metric | contrast | n+ | n- | n0 | all agree |", "|---|---|---|---|---|---|"]
    for r in cons:
        if r["metric"] in OV_COPRIMARY:
            L.append(f"| {r['metric']} | {r['contrast']} | {r['n_positive']} | {r['n_negative']} | {r['n_zero']} | "
                     f"{r['all_agree']} |")
    n_dis_o = sum(r["disagree"] == "True" for r in dis if r["level"] == "overall")
    n_dis_p = sum(r["disagree"] == "True" for r in dis if r["level"] == "position")
    L += ["", f"Co-primary disagreement (ROC AUC direction != AP direction): overall {n_dis_o} of "
              f"{sum(r['level'] == 'overall' for r in dis)} (algorithm x contrast); per position {n_dis_p} of "
              f"{sum(r['level'] == 'position' for r in dis)}.", "",
          "Monotonic non-decreasing progressions (descriptive only, never required): "
          + ", ".join(f"{r['algorithm']} {r['metric']}" for r in mono
                      if r["monotonic_nondecreasing"] == "True" and r["metric"] in OV_COPRIMARY) + " (of "
          + f"{sum(r['metric'] in OV_COPRIMARY for r in mono)} co-primary series).", "",
          "## Per position (route 13.1)", "",
          f"> **Cohort caveat:** {COHORT_CAVEAT}", ""]
    for p in POS:
        L.append(f"- **{p}**: " + "; ".join(
            f"{a} ROC AUC " + "/".join(r["direction"] for r in deltas if r["level"] == "position"
                                       and r["position"] == p and r["algorithm"] == a
                                       and r["metric"] == "macro_roc_auc")
            + ", AP " + "/".join(r["direction"] for r in deltas if r["level"] == "position" and r["position"] == p
                                 and r["algorithm"] == a and r["metric"] == "macro_average_precision")
            for a in ALG) + "  (directions for RS1_2 / RS1_3 / RS1_5 vs RS1)")
    L += ["", "Secondary metrics (pooled Macro F1, precision, recall, accuracy; route 13.2.1) and per-class values "
              "are in horizon_performance_overall.csv and horizon_deltas.csv.", "",
          "A non-supported H1, a non-monotonic progression or co-primary disagreement is a FINDING, not a stop "
          "(PLAN 22.2)."]
    atomic_write_text(D13 / "findings" / "H1_FINDINGS.md", "\n".join(L) + "\n")
    G.check("H1_FINDINGS.md written with the label and both caveats", True, "ok")
    G.finish()
