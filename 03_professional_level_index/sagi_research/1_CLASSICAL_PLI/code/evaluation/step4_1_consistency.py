"""Step 4.1 — consistency (§9.1; decisions E4, E5).

(a) repeated LLM assessment: the frozen 3.6 result, carried by reference (+ classical interval width as analogue).
(b) consistency between similar profiles, both approaches, on the same neighbour pairs (core sample).
Outputs: PL_EVALUATION_STEP/4.1/  NEIGHBOUR_PAIRS.parquet, NEIGHBOUR_SUMMARY.csv, LARGEST_GAPS.csv,
REPEAT_LLM.csv, STEP_4_1_REPORT.md, fig_4_1_*.png
"""
import numpy as np
import pandas as pd

from common import (APPROACHES, icc21, BANDS, COL, INK2, LLM_DIR, POSITIONS, core_composite, header, load_eval,
                    mean_diff_bootstrap, md, metric_names, outdir, plt_style, verify_freezes)

K = 10
EXP_ORDER = ["450-900", "900-1800", "1800-2700", "2700+"]
AGE_ORDER = ["<=21", "22-25", "26-29", "30+"]


def neighbours(d):
    rows = []
    for (pos, band), g in d.groupby(["position_group", "band"]):
        mets = metric_names(pos)
        X = g[mets].astype(float)
        X = ((X - X.mean()) / X.std(ddof=0).replace(0, np.nan)).fillna(0).to_numpy()
        D = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(-1))
        e = g.exposure_band.map(EXP_ORDER.index).to_numpy()
        a = g.age_band.map(AGE_ORDER.index).to_numpy()
        D[np.abs(e[:, None] - e[None, :]) > 1] = np.inf
        D[np.abs(a[:, None] - a[None, :]) > 1] = np.inf
        np.fill_diagonal(D, np.inf)
        nn = np.argsort(D, axis=1)[:, :K]
        ok = np.isfinite(np.take_along_axis(D, nn, 1))
        idx = g.index.to_numpy()
        for i in range(len(g)):
            for j, good in zip(nn[i], ok[i]):
                if good:
                    rows.append((idx[i], idx[j], D[i, j]))
    return pd.DataFrame(rows, columns=["i", "j", "dist"])


def main():
    fz = verify_freezes()
    out = outdir("4.1")
    d = load_eval()
    core = d[d.component == "core"].copy()
    sd = {a: core.groupby("position_group")[c].std() for a, c in APPROACHES.items()}

    P = neighbours(core)
    for a, c in APPROACHES.items():
        si, sj = core.loc[P.i, c].to_numpy(), core.loc[P.j, c].to_numpy()
        P[f"abs_{a}"] = np.abs(si - sj)
        P[f"absz_{a}"] = P[f"abs_{a}"] / core.loc[P.i, "position_group"].map(sd[a]).to_numpy()
    P["pid"] = core.loc[P.i, "pid"].to_numpy()
    P["position_group"] = core.loc[P.i, "position_group"].to_numpy()
    P["band"] = core.loc[P.i, "band"].to_numpy()
    P = P.dropna(subset=["abs_classical", "abs_llm"])
    P.to_parquet(out / "NEIGHBOUR_PAIRS.parquet", index=False)

    # per-observation mean |Δ| → paired bootstrap clustered by player
    per = P.groupby("i").agg(pid=("pid", "first"), position_group=("position_group", "first"),
                             band=("band", "first"), n_nb=("j", "size"),
                             **{f"{m}_{a}": (f"{m}_{a}", "mean") for a in APPROACHES for m in ("abs", "absz")})
    rows = []
    for scope, g in [("all", per)] + [(f"pos {p}", per[per.position_group == p]) for p in POSITIONS] + \
                    [(f"band {b}", per[per.band == b]) for b in BANDS]:
        pp = P[P.i.isin(g.index)]
        r = dict(scope=scope, n_obs=len(g), n_pairs=len(pp))
        for a in APPROACHES:
            r[f"mean_abs_{a}"] = pp[f"abs_{a}"].mean()
            r[f"gt10_{a}"] = (pp[f"abs_{a}"] > 10).mean()
            r[f"gt20_{a}"] = (pp[f"abs_{a}"] > 20).mean()
            r[f"mean_absz_{a}"] = pp[f"absz_{a}"].mean()
        bz = mean_diff_bootstrap(g.absz_llm - g.absz_classical, g.pid)
        br = mean_diff_bootstrap(g.abs_llm - g.abs_classical, g.pid)
        r.update(diff_raw_llm_minus_cl=br["estimate"], diff_raw_lo=br["lo"], diff_raw_hi=br["hi"],
                 diff_z_llm_minus_cl=bz["estimate"], diff_z_lo=bz["lo"], diff_z_hi=bz["hi"], p_boot_z=bz["p_boot"])
        rows.append(r)
    S = pd.DataFrame(rows)
    S.to_csv(out / "NEIGHBOUR_SUMMARY.csv", index=False)

    # largest unexplained gaps (25 per approach), with profiles
    comp = core_composite(core)
    gaps = []
    for a in APPROACHES:
        t = P.sort_values(f"abs_{a}", ascending=False).drop_duplicates(
            subset=["i", "j"]).head(25)
        for r in t.itertuples():
            gi, gj = core.loc[r.i], core.loc[r.j]
            gaps.append(dict(approach=a, position=gi.position_group, band=gi.band, gap=getattr(r, f"abs_{a}"),
                             dist=r.dist, obs_i=gi.obs, comp_i=gi.competition, min_i=gi["Minutes played"],
                             age_i=gi.Age, score_i=gi[APPROACHES[a]], core_comp_i=comp[r.i], obs_j=gj.obs,
                             comp_j=gj.competition, min_j=gj["Minutes played"], age_j=gj.Age,
                             score_j=gj[APPROACHES[a]], core_comp_j=comp[r.j],
                             other_approach_gap=abs(gi[APPROACHES['llm' if a == 'classical' else 'classical']]
                                                    - gj[APPROACHES['llm' if a == 'classical' else 'classical']])))
    G = pd.DataFrame(gaps)
    G.to_csv(out / "LARGEST_GAPS.csv", index=False)

    # (a) carried from 3.6 + classical interval width
    R = pd.read_csv(LLM_DIR / "3.6" / "CONSISTENCY.csv")
    R.to_csv(out / "REPEAT_LLM.csv", index=False)
    d["ci90_width"] = d.score_hi90 - d.score_lo90
    W = d[d.component == "core"].groupby("band").ci90_width.describe()[["mean", "25%", "50%", "75%"]].round(1)
    icc2 = None
    ev = pd.read_csv(LLM_DIR / "3.5" / "EVAL_SCORES.csv", usecols=["obs", "rep", "score"])
    Y = ev.pivot_table(index="obs", columns="rep", values="score").to_numpy()
    icc2 = icc21(Y)
    rel_mean2 = 2 * icc2 / (1 + icc2)

    # figures
    plt = plt_style()
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    for ax, unit, lab in [(axes[0], "abs", "points"), (axes[1], "absz", "within-position SD units")]:
        hi = np.nanpercentile(P[[f"{unit}_classical", f"{unit}_llm"]].to_numpy(), 99)
        for a in APPROACHES:
            x = np.sort(P[f"{unit}_{a}"].to_numpy())
            ax.plot(x, np.arange(1, len(x) + 1) / len(x), color=COL[a], drawstyle="steps-post",
                    label=f"{a} (mean {x.mean():.2f})")
        ax.set_xlim(0, hi)
        ax.set_xlabel(f"|score difference| to a raw-metric neighbour ({lab})")
        ax.set_ylabel("cumulative share of pairs")
        ax.legend()
    fig.suptitle("§9.1b  Score differences between similar profiles (k = 10, same position / tier band)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_4_1_neighbour_differences.png")
    plt.close(fig)

    reps = pd.read_csv(LLM_DIR / "3.6" / "CONSISTENCY_SCORES.csv") if (LLM_DIR / "3.6" / "CONSISTENCY_SCORES.csv").exists() else None
    if reps is not None and {"obs", "score"} <= set(reps.columns):
        w = reps.groupby("obs").score.agg(["mean", "std"])
        fig, ax = plt.subplots(figsize=(5, 3.4))
        ax.scatter(w["mean"], w["std"], s=10, color=COL["llm"], alpha=0.6, edgecolor="white", linewidth=0.4)
        ax.set_xlabel("mean of 5 LLM repeats")
        ax.set_ylabel("SD across repeats")
        ax.set_title("§9.1a  LLM repeat spread vs level (250 × 5)")
        fig.tight_layout()
        fig.savefig(out / "fig_4_1_llm_repeat_spread.png")
        plt.close(fig)

    s0 = S.iloc[0]
    rep = header("Step 4.1 — consistency (§9.1)", fz)
    rep += ["## (a) Repeated LLM assessment (frozen step 3.6, 250 evaluation observations × 5)", "",
            md(R.round(3)), "",
            f"- Two-pass agreement on the full evaluation sample: ICC(2,1) = {icc2:.3f}; reliability of the "
            f"two-pass mean (Spearman–Brown) = **{rel_mean2:.3f}** → correlation ceiling √ = {np.sqrt(rel_mean2):.3f}"
            " (used for attenuation correction in 4.5 / 5.1).",
            "- Classical analogue — width of the 90% score interval (core sample), by tier band:", "",
            md(W, index=True), "",
            "## (b) Consistency between similar profiles (core sample, same neighbour pairs for both)", "",
            f"Neighbours: k = {K} in the approved metric set of the position (z-standardised), same position and "
            "tier band, exposure and age band equal or adjacent (E4). "
            f"{len(P):,} pairs from {per.shape[0]:,} observations (mean {per.n_nb.mean():.1f} neighbours).", "",
            md(S[["scope", "n_obs", "n_pairs", "mean_abs_classical", "mean_abs_llm", "gt10_classical", "gt10_llm",
                  "gt20_classical", "gt20_llm"]].round(3)), "",
            "Paired difference LLM − classical in per-observation mean |Δ| (bootstrap 10,000, clustered by player):",
            "", md(S[["scope", "diff_raw_llm_minus_cl", "diff_raw_lo", "diff_raw_hi", "mean_absz_classical",
                      "mean_absz_llm", "diff_z_llm_minus_cl", "diff_z_lo", "diff_z_hi", "p_boot_z"]].round(3)), "",
            f"**Reading.** On the raw 0–100 scale the LLM's neighbour gaps are smaller ({s0.mean_abs_llm:.2f} vs "
            f"{s0.mean_abs_classical:.2f} points) — partly because its scores span a narrower range. In "
            f"within-position SD units the gaps are {s0.mean_absz_llm:.3f} (LLM) vs {s0.mean_absz_classical:.3f} "
            f"(classical), difference {s0.diff_z_llm_minus_cl:+.3f} [{s0.diff_z_lo:+.3f}, {s0.diff_z_hi:+.3f}]. "
            "A consistency assessment, not a correctness claim: similar raw profiles can differ in ways the metric "
            "distance does not capture.", "",
            "The 25 largest gaps per approach are in `LARGEST_GAPS.csv` (with the other approach's gap for the same "
            "pair and the §9.4 raw composite of each side).", "",
            "Figures: `fig_4_1_neighbour_differences.png`, `fig_4_1_llm_repeat_spread.png`."]
    (out / "STEP_4_1_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
