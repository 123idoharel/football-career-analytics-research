"""
E17 - Friedman / Holm / Nemenyi (E11-E18 instructions section 8). Two independent metric families (Macro F1,
Macro ROC AUC) on the PERSISTED E08 outer validation folds: per dataset a K x 4 block matrix (rows = folds
ascending by fold_index, columns LOGREG RF XGB MLP - the same fold rows for all four), the frozen NaN row rule,
the Friedman omnibus, a Holm step-down over the computable datasets of THAT family only, and the Nemenyi
post-hoc (alpha 0.10) where p_holm < 0.05.
"""
from __future__ import annotations

import math

from p2_common import D17, E08_CV, CKPT, Gates, fnum, mpl, read_rows, savefig, spec_lists, write_csv

FAMILIES = {"Macro F1": ("f1", "macro_f1"), "Macro ROC AUC": ("roc_auc", "macro_roc_auc")}
ALPHA_HOLM, ALPHA_NEMENYI = 0.05, 0.10


def holm(pvals):
    """{dataset: p} for the computable datasets of ONE family -> {dataset: adjusted p}; order by (p, frozen index)."""
    m = len(pvals)
    order = sorted(pvals, key=lambda k: (pvals[k][0], pvals[k][1]))
    adj, run = {}, 0.0
    for i, k in enumerate(order, 1):
        raw = min((m - i + 1) * pvals[k][0], 1.0)
        run = max(run, raw)
        adj[k] = run
    return adj


def run():
    import numpy as np
    import pandas as pd
    import scikit_posthocs as sp
    from scipy.stats import friedmanchisquare
    from e10_common import load_spec
    spec = load_spec()
    _, _, DS, ALG, _ = spec_lists(spec)
    G = Gates("E17")
    ofm = read_rows(E08_CV / "outer_fold_metrics.csv")
    plan = {r["dataset_id"]: int(r["K"]) for r in read_rows(CKPT / "e05_folds" / "cv_plan.csv")}
    val = {(r["dataset_id"], r["algorithm"], int(r["fold_index"]), r["metric"]): fnum(r["value"])
           for r in ofm if r["class"] == "macro"}
    results, table = [], []
    plt = mpl()
    for fam, (met, tok) in FAMILIES.items():
        pv, rec = {}, {}
        for di, d in enumerate(DS):
            folds = sorted({k[2] for k in val if k[0] == d and k[3] == met})
            G.check(f"{tok} {d}: blocks are the persisted outer folds 0..K-1 (K={plan[d]})",
                    folds == list(range(plan[d])), folds, list(range(plan[d])))
            M = np.array([[val[(d, a, f, met)] for a in ALG] for f in folds], dtype=float)
            keep = ~np.isnan(M).any(axis=1)
            used = M[keep]
            dropped = [folds[i] for i in range(len(folds)) if not keep[i]]
            write_csv(D17 / "friedman_input" / f"{tok}__{d}.csv", ["fold_index"] + ALG,
                      [[folds[i]] + [float(x) for x in M[i]] for i in range(len(folds)) if keep[i]])
            if len(used) < 3:
                rec[d] = dict(n=len(used), drop=dropped, stat=math.nan, p=math.nan, computable=False,
                              reason=f"{len(used)} usable rows < 3")
                continue
            stat, p = friedmanchisquare(*[used[:, j] for j in range(4)])
            if not math.isfinite(p):          # e.g. every block identical across algorithms
                rec[d] = dict(n=len(used), drop=dropped, stat=float(stat), p=math.nan, computable=False,
                              reason="the omnibus is undefined (no within-block variation)")
                continue
            rec[d] = dict(n=len(used), drop=dropped, stat=float(stat), p=float(p), computable=True, reason="")
            pv[d] = (float(p), di)
        adj = holm(pv)
        for d in DS:
            r = rec[d]
            pa = adj.get(d, math.nan)
            sig = bool(r["computable"] and pa < ALPHA_HOLM)
            results.append([fam, d, r["n"], len(r["drop"]), r["stat"], r["p"], pa, r["computable"], sig,
                            ";".join(map(str, r["drop"])), r["reason"]])
            if sig:
                df = pd.read_csv(D17 / "friedman_input" / f"{tok}__{d}.csv")[ALG]
                nm = sp.posthoc_nemenyi_friedman(df)
                write_csv(D17 / "nemenyi_matrices" / f"{tok}__{d}.csv", ["algorithm"] + ALG,
                          [[a] + [float(nm.loc[a, b]) for b in ALG] for a in ALG])
                ranks = df.rank(axis=1, ascending=False).mean()
                fig, ax = plt.subplots(figsize=(7, 2.4))
                sp.critical_difference_diagram(ranks, nm, ax=ax, alpha=ALPHA_NEMENYI)
                ax.set_title(f"{fam} {d}: mean rank (1 = best), Nemenyi alpha {ALPHA_NEMENYI}", fontsize=9)
                savefig(fig, D17 / "figures" / f"I_critical_difference_{tok}__{d}.png")
            table.append([fam, d, r["n"], len(r["drop"]), r["stat"], r["p"], pa, r["computable"], sig,
                          "yes" if sig else ""])
        G.check(f"{fam}: Holm over the computable datasets of this family only", set(adj) == set(pv),
                f"{len(pv)} computable", len(pv))

    write_csv(D17 / "friedman_results.csv",
              ["metric", "dataset_id", "n_blocks_used", "n_rows_dropped", "statistic", "p_raw", "p_holm_adjusted",
               "computable", "significant_at_0_05", "dropped_fold_indices", "not_computable_reason"], results)
    write_csv(D17 / "TABLE_I_statistical_comparison.csv",
              ["metric_family", "dataset_id", "n_blocks_used", "n_rows_dropped", "friedman_statistic", "p_raw",
               "p_holm_adjusted", "computable", "significant_at_0_05", "nemenyi_reported"], table)
    # the figure I summary: always written, so Table I has a figure even when nothing is significant
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.5), sharey=True)
    for ax, fam in zip(axes, FAMILIES):
        rows = [r for r in results if r[0] == fam]
        x = np.arange(len(rows))
        ax.bar(x - 0.2, [-math.log10(r[5]) if r[7] else 0 for r in rows], 0.4, label="-log10 p raw")
        ax.bar(x + 0.2, [-math.log10(r[6]) if r[7] else 0 for r in rows], 0.4, label="-log10 p Holm")
        ax.axhline(-math.log10(ALPHA_HOLM), color="k", ls="--", lw=1, label="alpha 0.05")
        ax.set_xticks(x, [r[1] for r in rows], rotation=60, ha="right", fontsize=7)
        ax.set_title(f"Friedman per dataset - {fam} (Holm within this family)")
        ax.legend(fontsize=7)
    savefig(fig, D17 / "figures" / "I_friedman_summary.png")

    G.check("exactly two metric families, corrected separately", {r[0] for r in results} == set(FAMILIES),
            sorted({r[0] for r in results}))
    G.check("all 16 datasets appear in each family",
            all(len({r[1] for r in results if r[0] == f}) == 16 for f in FAMILIES), "ok")
    G.check("raw and adjusted p reported for every computable dataset",
            all(math.isfinite(r[5]) and math.isfinite(r[6]) for r in results if r[7]), "ok")
    G.check("every non-computable dataset records its reason", all(r[10] for r in results if not r[7]), "ok")
    G.check("every adjusted p >= its raw p", all(r[6] >= r[5] - 1e-15 for r in results if r[7]), "ok")
    G.record("rows dropped for NaN", sum(r[3] for r in results))
    G.record("significant after Holm at 0.05", {f: sum(r[8] for r in results if r[0] == f) for f in FAMILIES})
    G.record("no additional primary family of tests introduced", "two families only")
    G.finish()
