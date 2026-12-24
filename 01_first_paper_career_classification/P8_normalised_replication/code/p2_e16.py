"""
E16 - misclassification analysis (E11-E18 instructions section 7). Strictly post-hoc and descriptive: the extreme
error shapes A / B / C are exported from the persisted E10 predictions of all 64 cells (C overlaps A by
construction; rows are labelled, never de-duplicated across shapes), with the player's final-set feature values
and, for RF / XGB / MLP, the top-3 SHAP drivers for the TRUE class from E14. Logistic Regression carries the
literal "SHAP = N/A". Rates are over the REALIZED test size of each dataset. A case-study section, not a
statistical one.
"""
from __future__ import annotations

from p2_common import (CLASSES, D14, D16, DESCRIPTIVE, E10_OUT, MODELING, Gates, atomic_write_text, final_sets,
                       load_pred, mpl, savefig, spec_lists, stem_of, write_csv)

SHAPES = {"A": "y_true == Superstar AND y_pred == Regular", "B": "y_true == Regular AND y_pred == Superstar",
          "C": "y_true == Superstar AND y_pred != Superstar"}


def shape_mask(df, s):
    if s == "A":
        return (df.y_true == 2) & (df.y_pred == 0)
    if s == "B":
        return (df.y_true == 0) & (df.y_pred == 2)
    return (df.y_true == 2) & (df.y_pred != 2)


def run():
    import numpy as np
    import pandas as pd
    from e10_common import load_spec
    spec = load_spec()
    POS, HOR, DS, ALG, SH = spec_lists(spec)
    G = Gates("E16")
    fsets = final_sets()
    cases, rates, untraced = [], [], 0
    case_files = {}
    for d in DS:
        X = pd.read_csv(MODELING / f"{d}_X.csv").set_index("wyscout_id")
        keys = pd.read_csv(MODELING / f"{d}_keys.csv").set_index("wyscout_id")
        p, h = d.split("_", 1)
        for a in ALG:
            pr = load_pred(d, a)
            n_test = len(pr)
            sv = None
            if a in SH:
                z = np.load(D14 / "shap_values" / f"{stem_of(d, a)}.npz", allow_pickle=False)
                sv = {"values": z["values"], "names": [str(x) for x in z["feature_names"]],
                      "row": {int(i): k for k, i in enumerate(z["row_ids"])}}
            for s in "ABC":
                sel = pr[shape_mask(pr, s)]
                rates.append([d, a, s, len(sel), n_test, 100.0 * len(sel) / n_test])
                for r in sel.itertuples():
                    wid = int(r.wyscout_id)
                    if sv is None:
                        drivers = "SHAP = N/A"
                    else:
                        k = sv["row"][wid]
                        v = sv["values"][k, :, int(r.y_true)]
                        top = sorted(range(len(v)), key=lambda j: (-abs(v[j]), sv["names"][j]))[:3]
                        drivers = "; ".join(f"{sv['names'][j]}({v[j]:+.6f})" for j in top)
                    feats = {f: X.at[wid, f] for f in fsets[d]}
                    cases.append({"shape": s, "wyscout_id": wid, "player": keys.at[wid, "player"], "position": p,
                                  "horizon": h, "algorithm": a, "dataset_id": d, "true_class": CLASSES[int(r.y_true)],
                                  "predicted_class": CLASSES[int(r.y_pred)], "p_Regular": r.p_Regular,
                                  "p_Elite": r.p_Elite, "p_Superstar": r.p_Superstar, "features": feats,
                                  "shap_drivers": drivers})
                    case_files.setdefault((wid, d, a), []).append(cases[-1])

    # extreme_errors.csv: the frozen columns, then one column per final-set feature value (union, blank where the
    # feature is not in that dataset's final set)
    allf = sorted({f for c in cases for f in c["features"]})
    base = ["shape", "wyscout_id", "player", "position", "horizon", "algorithm", "dataset_id", "true_class",
            "predicted_class", "p_Regular", "p_Elite", "p_Superstar", "shap_drivers", "final_feature_set"]
    rows = []
    for c in cases:
        rows.append([c["shape"], c["wyscout_id"], c["player"], c["position"], c["horizon"], c["algorithm"],
                     c["dataset_id"], c["true_class"], c["predicted_class"], c["p_Regular"], c["p_Elite"],
                     c["p_Superstar"], c["shap_drivers"], ";".join(fsets[c["dataset_id"]])]
                    + [c["features"].get(f, "") for f in allf])
    write_csv(D16 / "extreme_errors.csv", base + [f"value__{f}" for f in allf], rows)
    write_csv(D16 / "error_rates.csv", ["dataset_id", "algorithm", "shape", "n_cases", "n_test", "pct_of_test"], rates)
    for (wid, d, a), cs in case_files.items():
        c0 = cs[0]
        L = [f"# Case {wid} - {c0['player']} - {d} - {a}", "",
             f"*{DESCRIPTIVE}: a post-hoc case record, not a causal or inferential statement.*", "",
             f"- shapes: {', '.join(c['shape'] for c in cs)}  ({'; '.join(SHAPES[c['shape']] for c in cs)})",
             f"- true class: {c0['true_class']} · predicted: {c0['predicted_class']}",
             f"- probabilities: Regular {c0['p_Regular']:.4f} · Elite {c0['p_Elite']:.4f} · "
             f"Superstar {c0['p_Superstar']:.4f}",
             f"- top SHAP drivers for the true class: {c0['shap_drivers']}", "",
             "| feature (final set) | value |", "|---|---|"]
        L += [f"| {f} | {v} |" for f, v in c0["features"].items()]
        atomic_write_text(D16 / "error_case_files" / f"{wid}__{d}__{a}.md", "\n".join(L) + "\n")
    th = [[r[0], r[1]] + [x for s in "ABC" for x in
                          next(([q[3], q[5]] for q in rates if q[0] == r[0] and q[1] == r[1] and q[2] == s))] + [r[4]]
          for r in rates if r[2] == "A"]
    write_csv(D16 / "TABLE_H_misclassification.csv",
              ["dataset_id", "algorithm", "n_A", "pct_A", "n_B", "pct_B", "n_C", "pct_C", "n_test"], th)

    plt = mpl()
    fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=True)
    for ax, s in zip(axes, "ABC"):
        m = np.array([[next(q[5] for q in rates if q[0] == d and q[1] == a and q[2] == s) for a in ALG] for d in DS])
        n = np.array([[next(q[3] for q in rates if q[0] == d and q[1] == a and q[2] == s) for a in ALG] for d in DS])
        im = ax.imshow(m, cmap="Reds", aspect="auto", vmin=0)
        for i in range(len(DS)):
            for j in range(len(ALG)):
                ax.text(j, i, f"{n[i, j]}\n{m[i, j]:.1f}%", ha="center", va="center", fontsize=6.5)
        ax.set_xticks(range(len(ALG)), ALG)
        ax.set_yticks(range(len(DS)), DS)
        ax.set_title(f"shape {s}: {SHAPES[s]}\ncount and % of the realized test set", fontsize=9)
        fig.colorbar(im, ax=ax, shrink=0.6)
    fig.suptitle(f"E16 extreme errors per algorithm x dataset ({DESCRIPTIVE})")
    savefig(fig, D16 / "figures" / "H2_error_counts.png")

    tot = {s: sum(q[3] for q in rates if q[2] == s) for s in "ABC"}
    by_a = {a: {s: sum(q[3] for q in rates if q[1] == a and q[2] == s) for s in "ABC"} for a in ALG}
    by_p = {p: {s: sum(q[3] for q in rates if q[0].startswith(p + "_") and q[2] == s) for s in "ABC"} for p in POS}
    L = ["# MISCLASSIFICATION NOTES - E16 (NORMALIZED)", "",
         f"*{DESCRIPTIVE}.* This is a CASE-STUDY section, not a statistical one: the realized per-dataset held-out "
         "minority counts are small (2-5 Superstars per dataset), so no rate here supports inference.", "",
         f"*{DESCRIPTIVE}.* Shapes: A = {SHAPES['A']}; B = {SHAPES['B']}; C = {SHAPES['C']}. C overlaps A by "
         "construction; every row carries its shape and rows are never de-duplicated across shapes.", "",
         f"*{DESCRIPTIVE}.* Totals over the 64 cells: A {tot['A']}, B {tot['B']}, C {tot['C']} case-rows "
         f"({len(case_files)} distinct player x dataset x algorithm case files).", "",
         f"*{DESCRIPTIVE}.* By algorithm: " + "; ".join(f"{a} A {v['A']} / B {v['B']} / C {v['C']}"
                                                         for a, v in by_a.items()) + ".", "",
         f"*{DESCRIPTIVE}.* By position: " + "; ".join(f"{p} A {v['A']} / B {v['B']} / C {v['C']}"
                                                        for p, v in by_p.items()) + ".", "",
         f"*{DESCRIPTIVE}.* SHAP drivers are the top-3 features by absolute SHAP value for the player's TRUE class, "
         "from the E14 explanation of the already-fitted model; Logistic Regression rows carry 'SHAP = N/A' because "
         "LOGREG is excluded from the SHAP comparison (PLAN 17.2). Drivers describe the model's attribution, not a "
         "cause of the player's career outcome.", "",
         f"*{DESCRIPTIVE}.* Percentages are computed against the REALIZED test size of each dataset "
         "(error_rates.csv, TABLE_H). Few or zero extreme errors in a cell is a finding, not a defect."]
    atomic_write_text(D16 / "MISCLASSIFICATION_NOTES.md", "\n".join(L) + "\n")

    # trace: re-read each persisted prediction file and match (id, true, predicted, probabilities)
    for d in DS:
        for a in ALG:
            pr = load_pred(d, a).set_index("wyscout_id")
            for c in (c for c in cases if c["dataset_id"] == d and c["algorithm"] == a):
                w = c["wyscout_id"]
                if (w not in pr.index or CLASSES[int(pr.at[w, "y_true"])] != c["true_class"]
                        or CLASSES[int(pr.at[w, "y_pred"])] != c["predicted_class"]
                        or float(pr.at[w, "p_Superstar"]) != float(c["p_Superstar"])):
                    untraced += 1
    G.check("every case traces to an existing E10 prediction row", untraced == 0, untraced, 0)
    G.check("LOGREG rows carry exactly 'SHAP = N/A'",
            all(c["shap_drivers"] == "SHAP = N/A" for c in cases if c["algorithm"] == "LOGREG"),
            sum(c["algorithm"] == "LOGREG" for c in cases))
    G.check("RF/XGB/MLP rows carry non-empty SHAP drivers",
            all(c["shap_drivers"] and c["shap_drivers"] != "SHAP = N/A" for c in cases if c["algorithm"] in SH),
            sum(c["algorithm"] in SH for c in cases))
    G.check("percentages over the realized test size", all(abs(q[5] - 100.0 * q[3] / q[4]) < 1e-12 for q in rates),
            "ok")
    G.check("every interpretation paragraph carries a 'descriptive only' marker",
            all(DESCRIPTIVE in par for par in "\n".join(L[2:]).split("\n\n") if par.strip()), "ok")
    G.check("shape C rows include every shape A row (overlap kept, never de-duplicated)",
            {(c["wyscout_id"], c["dataset_id"], c["algorithm"]) for c in cases if c["shape"] == "A"}
            <= {(c["wyscout_id"], c["dataset_id"], c["algorithm"]) for c in cases if c["shape"] == "C"}, "ok")
    G.record("no model refitted, altered or re-evaluated", "reads persisted predictions and E14 SHAP only")
    G.record("cases exported (rows)", len(cases))
    G.finish()
