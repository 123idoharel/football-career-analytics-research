# -*- coding: utf-8 -*-
"""E19 stage 06 - publication figures. Every figure is built only from an E19 table.

Usage:  python -I e19_06_figures.py "<Final Data root>"
"""
import io, json, os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(ROOT, "research", "academic_research", "E19_RAW_VS_NORMALIZED")
T = os.path.join(OUT, "tables")
F = os.path.join(OUT, "figures")
os.makedirs(F, exist_ok=True)

POS = ["GK", "DEF", "MID", "FWD"]
HOR = ["RS1", "RS1_2", "RS1_3", "RS1_5"]
ALG = ["LOGREG", "RF", "XGB", "MLP"]
AC = {"LOGREG": "#4477AA", "RF": "#228833", "XGB": "#CCBB44", "MLP": "#EE6677"}
PC = {"GK": "#4477AA", "DEF": "#228833", "MID": "#CCBB44", "FWD": "#EE6677"}
DIR = "$\\Delta$ = NORMALIZED $-$ RAW"

plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})

J1 = pd.read_csv(os.path.join(T, "TABLE_J1_coprimary_matched_cells.csv"))
J2 = pd.read_csv(os.path.join(T, "TABLE_J2_coprimary_overall_horizon.csv"))
J2b = pd.read_csv(os.path.join(T, "TABLE_J2b_ap_baseline_and_lift.csv"))
J6 = pd.read_csv(os.path.join(T, "TABLE_J6_cv_comparison.csv"))
J11 = pd.read_csv(os.path.join(T, "TABLE_J11_feature_set_overlap.csv"))
J15 = pd.read_csv(os.path.join(T, "TABLE_J15_shap_cell_agreement.csv"))
J17b = pd.read_csv(os.path.join(T, "TABLE_J17b_family_standing_overall.csv"))
J17 = pd.read_csv(os.path.join(T, "TABLE_J17_family_standing_by_position.csv"))

MET = [("roc_auc", "Macro ROC AUC"), ("average_precision", "Macro Average Precision")]
prov = []


def save(fig, name, src, what):
    p = os.path.join(F, name)
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    prov.append({"figure": name, "source_table": src, "what_it_shows": what,
                 "direction_definition": "DELTA = NORMALIZED - RAW"})
    print("  %s" % name)


# ---- J1: paired sealed-TEST performance, both co-primary metrics --------------------
fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.6))
for ax, (metric, label) in zip(axes, MET):
    s = J1[J1.metric == metric]
    lo = min(s.raw.min(), s.normalized.min()) - 0.02
    hi = max(s.raw.max(), s.normalized.max()) + 0.02
    ax.plot([lo, hi], [lo, hi], color="0.5", lw=1, ls="--", zorder=1)
    for a in ALG:
        ss = s[s.algorithm == a]
        ax.scatter(ss.raw, ss.normalized, s=26, alpha=0.85, label=a, color=AC[a],
                   edgecolor="white", linewidth=0.5, zorder=3)
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
    ax.set_xlabel("RAW"); ax.set_ylabel("NORMALIZED")
    ax.set_title("%s\n64 matched sealed-TEST cells" % label)
    n_up = int((s.delta > 0).sum())
    ax.text(0.03, 0.95, "above line (NORMALIZED higher): %d/64" % n_up, transform=ax.transAxes,
            va="top", fontsize=8)
axes[0].legend(frameon=False, fontsize=8, loc="lower right", title="algorithm", title_fontsize=8)
fig.suptitle("E19 Figure J1 - paired RAW vs NORMALIZED sealed-TEST performance", y=1.01)
save(fig, "J1_paired_test_performance.png", "TABLE_J1_coprimary_matched_cells.csv",
     "paired RAW vs NORMALIZED sealed-TEST macro ROC AUC and macro AP for all 64 matched cells, "
     "with the identity line; points above the line are cells where NORMALIZED is higher")

# ---- J2: delta by horizon, algorithms distinguished --------------------------------
fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True)
panels = [("matched cells", J1, "roc_auc", "delta", "Macro ROC AUC"),
          ("matched cells", J1, "average_precision", "delta", "Macro Average Precision"),
          ("overall horizon", J2, "roc_auc_strat", "delta", "Position-stratified Macro ROC AUC"),
          ("overall horizon", J2, "average_precision_strat", "delta", "Position-stratified Macro AP")]
for ax, (lvl, df, key, dcol, label) in zip(axes.ravel(), panels):
    s = df[(df.metric == key)] if "metric" in df.columns and key in set(df.get("metric", [])) \
        else df[df.canonical_metric_id == key]
    ax.axhline(0, color="0.3", lw=1)
    for a in ALG:
        ss = s[s.algorithm == a]
        g = ss.groupby("horizon")[dcol].mean().reindex(HOR)
        ax.plot(range(4), g.values, marker="o", ms=5, color=AC[a], label=a, lw=1.6)
    ax.set_xticks(range(4)); ax.set_xticklabels(HOR)
    ax.set_ylabel(DIR)
    ax.set_title("%s - %s" % (lvl, label), fontsize=9)
axes[0, 0].legend(frameon=False, fontsize=8, ncol=4, loc="upper center")
fig.suptitle("E19 Figure J2 - representation delta across horizons, by algorithm", y=0.995)
fig.tight_layout()
save(fig, "J2_delta_by_horizon.png",
     "TABLE_J1_coprimary_matched_cells.csv, TABLE_J2_coprimary_overall_horizon.csv",
     "the representation delta on both co-primary metrics across the four horizons, one line per "
     "algorithm, at the matched-cell level (mean over the four positions) and at the overall-horizon level")

# ---- J3: delta by position ---------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4.3))
for ax, (metric, label) in zip(axes, MET):
    s = J1[J1.metric == metric]
    w = 0.2
    for i, a in enumerate(ALG):
        g = s[s.algorithm == a].groupby("position").delta.mean().reindex(POS)
        ax.bar(np.arange(4) + (i - 1.5) * w, g.values, width=w, color=AC[a], label=a, edgecolor="white", lw=0.4)
    ax.axhline(0, color="0.3", lw=1)
    ax.set_xticks(range(4)); ax.set_xticklabels(POS)
    ax.set_ylabel(DIR); ax.set_title("%s - mean delta by position" % label, fontsize=9)
axes[0].legend(frameon=False, fontsize=8, ncol=2)
fig.suptitle("E19 Figure J3 - representation delta by position and algorithm (64 matched cells)", y=1.01)
fig.tight_layout()
save(fig, "J3_delta_by_position.png", "TABLE_J1_coprimary_matched_cells.csv",
     "mean representation delta by position and algorithm on both co-primary metrics")

# ---- J4: 64-cell delta distributions ----------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
for ax, (metric, label) in zip(axes, MET):
    s = J1[J1.metric == metric].sort_values("delta")
    cols = ["#BB5566" if v < 0 else ("#004488" if v > 0 else "0.6") for v in s.delta]
    ax.bar(range(64), s.delta.values, color=cols, width=0.85)
    ax.axhline(0, color="0.3", lw=1)
    ax.axhline(s.delta.mean(), color="black", lw=1, ls=":",
               label="mean %+.4f" % s.delta.mean())
    ax.axhline(s.delta.median(), color="black", lw=1, ls="--",
               label="median %+.4f" % s.delta.median())
    ax.set_xlabel("the 64 matched cells, sorted by delta")
    ax.set_ylabel(DIR)
    ax.set_title("%s\n%d positive / %d negative" % (label, int((s.delta > 0).sum()), int((s.delta < 0).sum())),
                 fontsize=9)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
fig.suptitle("E19 Figure J4 - distribution of the 64 paired deltas", y=1.02)
fig.tight_layout()
save(fig, "J4_delta_distribution_64_cells.png", "TABLE_J1_coprimary_matched_cells.csv",
     "every one of the 64 paired deltas, sorted, for each co-primary metric, with mean and median")

# ---- J5: H3 heatmap ----------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
for ax, (metric, label) in zip(axes, MET):
    s = J1[J1.metric == metric]
    M = np.full((4, 16), np.nan)
    for i, a in enumerate(ALG):
        for j, p in enumerate(POS):
            for k, h in enumerate(HOR):
                v = s[(s.algorithm == a) & (s.position == p) & (s.horizon == h)].delta
                if len(v):
                    M[i, j * 4 + k] = float(v.iloc[0])
    lim = np.nanmax(np.abs(M))
    im = ax.imshow(M, cmap="RdBu", vmin=-lim, vmax=lim, aspect="auto")
    ax.set_yticks(range(4)); ax.set_yticklabels(ALG)
    ax.set_xticks(range(16)); ax.set_xticklabels(HOR * 4, rotation=90, fontsize=7)
    for j, p in enumerate(POS):
        ax.text(j * 4 + 1.5, -0.75, p, ha="center", fontsize=9, fontweight="bold")
        if j:
            ax.axvline(j * 4 - 0.5, color="black", lw=1)
    ax.set_title(label, fontsize=9, pad=24)
    ax.grid(False)
    plt.colorbar(im, ax=ax, fraction=0.03, pad=0.02, label="NORMALIZED $-$ RAW")
fig.suptitle("E19 Figure J5 - H3 heatmap: representation delta for every position x horizon x algorithm cell\n"
             "blue = NORMALIZED higher, red = RAW higher", y=1.08)
fig.tight_layout()
save(fig, "J5_h3_heatmap.png", "TABLE_J1_coprimary_matched_cells.csv",
     "the full 64-cell H3 landscape: representation delta for every position x horizon x algorithm cell, "
     "one panel per co-primary metric")

# ---- J6: overall-horizon paired curves with AP baseline ---------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
for ax, (canon, label) in zip(axes, [("roc_auc_strat", "Position-stratified Macro ROC AUC"),
                                     ("average_precision_strat", "Position-stratified Macro AP")]):
    s = J2[J2.canonical_metric_id == canon]
    for a in ALG:
        ss = s[s.algorithm == a].set_index("horizon").reindex(HOR)
        ax.plot(range(4), ss.raw.values, marker="s", ms=4, color=AC[a], ls="--", lw=1.2, alpha=0.75)
        ax.plot(range(4), ss.normalized.values, marker="o", ms=5, color=AC[a], ls="-", lw=1.6, label=a)
    if canon == "average_precision_strat":
        b = J2b.groupby("horizon").raw_ap_baseline.mean().reindex(HOR)
        ax.plot(range(4), b.values, color="0.4", lw=1.2, ls=":", label="AP baseline (identical in both arms)")
    ax.set_xticks(range(4)); ax.set_xticklabels(HOR)
    ax.set_ylabel(label); ax.set_title("%s\nsolid = NORMALIZED, dashed = RAW" % label, fontsize=9)
    ax.legend(frameon=False, fontsize=7, ncol=2)
fig.suptitle("E19 Figure J6 - overall-horizon co-primary performance, both representations", y=1.02)
fig.tight_layout()
save(fig, "J6_overall_horizon_paired.png",
     "TABLE_J2_coprimary_overall_horizon.csv, TABLE_J2b_ap_baseline_and_lift.csv",
     "the 16 overall-horizon co-primary values for both representations across the four horizons, "
     "with the mandatory AP prevalence baseline")

# ---- J7: CV vs TEST delta agreement -----------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.5))
for ax, (metric, label) in zip(axes, MET):
    t = J1[J1.metric == metric].set_index(["dataset_id", "algorithm"]).delta
    c = J6[J6.metric == metric].set_index(["dataset_id", "algorithm"]).delta_cv_mean
    j = pd.concat([t.rename("test"), c.rename("cv")], axis=1).dropna()
    for a in ALG:
        k = [i for i in j.index if i[1] == a]
        ax.scatter(j.loc[k, "cv"], j.loc[k, "test"], s=26, color=AC[a], label=a,
                   edgecolor="white", linewidth=0.5)
    lim = max(j.abs().max()) * 1.1
    ax.plot([-lim, lim], [-lim, lim], color="0.5", lw=1, ls="--")
    ax.axhline(0, color="0.3", lw=0.8); ax.axvline(0, color="0.3", lw=0.8)
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal")
    ax.set_xlabel("CV delta (shared outer folds)"); ax.set_ylabel("sealed-TEST delta")
    agree = int((np.sign(j.cv) == np.sign(j.test)).sum())
    ax.set_title("%s\nsign agreement %d/64" % (label, agree), fontsize=9)
axes[0].legend(frameon=False, fontsize=8, loc="lower right")
fig.suptitle("E19 Figure J7 - CV versus sealed-TEST representation delta (robustness, never mixed)", y=1.02)
fig.tight_layout()
save(fig, "J7_cv_vs_test_delta.png",
     "TABLE_J1_coprimary_matched_cells.csv, TABLE_J6_cv_comparison.csv",
     "per-cell CV delta against sealed-TEST delta for both co-primary metrics; the two estimators are "
     "shown side by side and never combined")

# ---- J8: feature-set overlap -------------------------------------------------------
fig, ax = plt.subplots(figsize=(8.6, 4))
s = J11.copy()
s["pos"] = s.dataset_id.str.split("_").str[0]
ax.bar(range(len(s)), s.jaccard, color=[PC[p] for p in s.pos], edgecolor="white", lw=0.5)
for i, r in enumerate(s.itertuples()):
    ax.text(i, r.jaccard + 0.004, "%d/%d" % (r.intersection, r.union), ha="center", fontsize=6.5)
ax.set_ylim(0.8, 1.02)
ax.set_xticks(range(len(s))); ax.set_xticklabels(s.dataset_id, rotation=90, fontsize=7)
ax.set_ylabel("Jaccard similarity of the final feature sets")
ax.set_title("E19 Figure J8 - final feature-set overlap between the two representations\n"
             "labels show |intersection| / |union|; 8 of 16 datasets select identical sets", fontsize=9)
save(fig, "J8_feature_set_overlap.png", "TABLE_J11_feature_set_overlap.csv",
     "Jaccard similarity of the RAW and NORMALIZED final feature sets for each of the 16 datasets")

# ---- J9: family prominence comparison (rank-percentile only) ----------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
o = J17b.dropna(subset=["mean_raw", "mean_nrm"]).sort_values("mean_raw", ascending=False)
y = np.arange(len(o))
axes[0].barh(y - 0.2, o.mean_raw, height=0.38, color="#BB5566", label="RAW", edgecolor="white", lw=0.4)
axes[0].barh(y + 0.2, o.mean_nrm, height=0.38, color="#004488", label="NORMALIZED", edgecolor="white", lw=0.4)
axes[0].axvline(0.5, color="0.3", lw=1, ls="--")
axes[0].text(0.5, len(o) - 0.3, " scale midpoint", fontsize=7, color="0.3")
axes[0].set_yticks(y); axes[0].set_yticklabels([f.replace("_", "\n") for f in o.family], fontsize=7)
axes[0].invert_yaxis()
axes[0].set_xlabel("mean within-cell SHAP rank percentile")
axes[0].set_title("Six-family landscape, pooled\n(family order unchanged in both arms)", fontsize=9)
axes[0].legend(frameon=False, fontsize=8, loc="lower right")
p = J17[J17.position.isin(POS)].dropna(subset=["delta_mean"])
fams = sorted(p.family.unique())
w = 0.2
for i, ps in enumerate(POS):
    g = p[p.position == ps].set_index("family").reindex(fams)
    axes[1].bar(np.arange(len(fams)) + (i - 1.5) * w, g.delta_mean.values, width=w,
                color=PC[ps], label=ps, edgecolor="white", lw=0.4)
axes[1].axhline(0, color="0.3", lw=1)
axes[1].set_xticks(range(len(fams)))
axes[1].set_xticklabels([f.replace("_", "\n") for f in fams], fontsize=7)
axes[1].set_ylabel("$\\Delta$ mean rank percentile\n(NORMALIZED $-$ RAW)")
axes[1].set_title("Change in family prominence, by position", fontsize=9)
axes[1].legend(frameon=False, fontsize=8, ncol=4)
fig.suptitle("E19 Figure J9 - explanatory prominence by feature family (rank-percentile scale only;\n"
             "raw SHAP magnitudes are never compared across representations)", y=1.08)
fig.tight_layout()
save(fig, "J9_family_prominence.png",
     "TABLE_J17b_family_standing_overall.csv, TABLE_J17_family_standing_by_position.csv",
     "six-family explanatory prominence in both representations on the scale-free rank-percentile "
     "metric, pooled and by position")

# ---- J10: SHAP rank agreement per cell --------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
axes[0].hist(J15.spearman_rho_of_rank_percentiles.dropna(), bins=np.arange(0, 1.05, 0.05),
             color="#004488", edgecolor="white")
axes[0].axvline(J15.spearman_rho_of_rank_percentiles.mean(), color="black", ls=":",
                label="mean %.3f" % J15.spearman_rho_of_rank_percentiles.mean())
axes[0].set_xlabel("Spearman $\\rho$ of within-cell rank percentiles")
axes[0].set_ylabel("SHAP cells"); axes[0].legend(frameon=False, fontsize=8)
axes[0].set_title("Rank agreement across the 48 SHAP cells", fontsize=9)
vals = [J15.top3_overlap.value_counts().reindex(range(4), fill_value=0),
        J15.top5_overlap.value_counts().reindex(range(6), fill_value=0)]
axes[1].bar(np.arange(4) - 0.2, vals[0].values, width=0.38, color="#004488", label="Top-3 overlap",
            edgecolor="white", lw=0.4)
axes[1].bar(np.arange(6) + 0.2, vals[1].values, width=0.38, color="#DDAA33", label="Top-5 overlap",
            edgecolor="white", lw=0.4)
axes[1].set_xlabel("number of shared features"); axes[1].set_ylabel("SHAP cells")
axes[1].legend(frameon=False, fontsize=8)
axes[1].set_title("Top-k overlap across the 48 SHAP cells", fontsize=9)
fig.suptitle("E19 Figure J10 - explanation stability between the two representations", y=1.02)
fig.tight_layout()
save(fig, "J10_shap_rank_agreement.png", "TABLE_J15_shap_cell_agreement.csv",
     "distribution of Spearman rank agreement and Top-3 / Top-5 overlap across the 48 SHAP cells")

pd.DataFrame(prov).to_csv(os.path.join(OUT, "provenance", "FIGURE_PROVENANCE.csv"),
                          index=False, encoding='utf-8')
print("\n%d figures written; every figure traced to an E19 table in provenance/FIGURE_PROVENANCE.csv" % len(prov))
print("stage 06 complete")
