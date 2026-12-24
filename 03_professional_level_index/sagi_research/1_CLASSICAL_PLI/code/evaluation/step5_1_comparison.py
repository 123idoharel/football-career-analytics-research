"""Step 5.1 — comparing the two approaches (§9.7; decision E11).

Runs on the shared evaluation observations (5,633 complete pairs). Agreement is reported descriptively: both
indices draw on the same Wyscout metrics, so agreement is not evidence that either is correct.
Outputs: PL_EVALUATION_STEP/5.1/  AGREEMENT.csv, BLAND_ALTMAN.csv, TOST.csv, DISAGREEMENTS.csv,
STEP_5_1_REPORT.md, fig_5_1_*.png
"""
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

from common import (APPROACHES, B, BANDS, C, COL, INK2, POSITIONS, RNG_SEED, ROOT, header, holm, load_eval, md,
                    mean_diff_bootstrap, outdir, plt_style, spearman_counts, verify_freezes)

MARGIN = 0.2


def frho(x, y):
    return np.corrcoef(rankdata(x), rankdata(y))[0, 1]


def boot_spearman(g, b=B, seed=RNG_SEED + 7):
    rng = np.random.default_rng(seed)
    grp = g.groupby("pid").indices
    keys = list(grp)
    code = np.empty(len(g), int)
    for j, k in enumerate(keys):
        code[grp[k]] = j
    x, y = g.score_classical.to_numpy(), g.score_llm.to_numpy()
    reps = np.empty(b)
    for s in range(0, b, 250):
        W = np.array([np.bincount(rng.integers(0, len(keys), len(keys)), minlength=len(keys))
                      for _ in range(min(250, b - s))], float)[:, code]
        reps[s:s + len(W)] = spearman_counts(W, x, y)
    return frho(x, y), np.percentile(reps, 2.5), np.percentile(reps, 97.5)


def bland_altman(diff, mean):
    m, s = diff.mean(), diff.std(ddof=1)
    slope = np.polyfit(mean, diff, 1)[0]
    return dict(mean_diff=m, sd_diff=s, loa_lo=m - 1.96 * s, loa_hi=m + 1.96 * s, prop_bias_slope=slope)


def main():
    fz = verify_freezes()
    out = outdir("5.1")
    d = load_eval(identity=False).dropna(subset=["score_classical"]).reset_index(drop=True)
    core = d[d.component == "core"]
    mu = {a: core.groupby("position_group")[c].mean() for a, c in APPROACHES.items()}
    sd = {a: core.groupby("position_group")[c].std() for a, c in APPROACHES.items()}
    for a, c in APPROACHES.items():
        d[f"z_{a}"] = (d[c] - d.position_group.map(mu[a])) / d.position_group.map(sd[a])
    d["diff_raw"] = d.score_llm - d.score_classical
    d["mean_raw"] = (d.score_llm + d.score_classical) / 2
    d["diff_z"] = d.z_llm - d.z_classical
    d["mean_z"] = (d.z_llm + d.z_classical) / 2

    scopes = [("all", "all", d)] + [("band", b, d[d.band == b]) for b in BANDS] + \
             [("position", p, d[d.position_group == p]) for p in POSITIONS]

    # agreement
    AG = []
    for fam, s, g in scopes:
        r, lo, hi = boot_spearman(g)
        within = []
        for _, h in g.groupby(["tier", "position_group"]):
            if len(h) >= 15:
                within.append((len(h), spearmanr(h.score_classical, h.score_llm).statistic))
        w = np.array(within)
        AG.append(dict(family=fam, scope=s, n=len(g), spearman=r, lo=lo, hi=hi,
                       within_tier_pos_spearman=np.average(w[:, 1], weights=w[:, 0]) if len(w) else np.nan,
                       pearson_z=np.corrcoef(g.z_classical, g.z_llm)[0, 1]))
    AG = pd.DataFrame(AG)
    AG.to_csv(out / "AGREEMENT.csv", index=False)

    # Bland–Altman (raw and z), with clustered CI of the mean difference
    BA = []
    for fam, s, g in scopes:
        for unit in ("raw", "z"):
            r = bland_altman(g[f"diff_{unit}"], g[f"mean_{unit}"])
            bt = mean_diff_bootstrap(g[f"diff_{unit}"], g.pid)
            r.update(family=fam, scope=s, unit=unit, n=len(g), mean_diff_lo=bt["lo"], mean_diff_hi=bt["hi"],
                     p_boot=bt["p_boot"])
            BA.append(r)
    BA = pd.DataFrame(BA)
    BA["p_holm"] = np.nan
    for _, g in BA.groupby(["family", "unit"]):
        BA.loc[g.index, "p_holm"] = holm(g.p_boot)
    BA.to_csv(out / "BLAND_ALTMAN.csv", index=False)

    # TOST on standardised differences, by tier band × position (90% CI within ±0.2 SD)
    TO = []
    for (b, p), g in d.groupby(["band", "position_group"]):
        bt = mean_diff_bootstrap(g.diff_z, g.pid)
        rng = np.random.default_rng(RNG_SEED + 9)
        # 90% CI from the same bootstrap scheme
        s = g.groupby("pid").diff_z.agg(["sum", "count"])
        n = len(s)
        w = rng.multinomial(n, np.full(n, 1 / n), size=B).astype(float)
        reps = (w @ s["sum"].to_numpy()) / (w @ s["count"].to_numpy(float))
        lo90, hi90 = np.percentile(reps, [5, 95])
        TO.append(dict(band=b, position=p, n=len(g), mean_diff_z=bt["estimate"], ci90_lo=lo90, ci90_hi=hi90,
                       equivalent=bool(lo90 > -MARGIN and hi90 < MARGIN)))
    TO = pd.DataFrame(TO)
    TO.to_csv(out / "TOST.csv", index=False)

    # disagreement catalogue (z-scale), 50 each direction, with profile and LLM text
    prof = load_eval(identity=False)[["obs"] + sorted(set(sum(C.CORE_INDICATORS.values(), [])))]
    cat = []
    for direction, part in [("LLM higher", d.nlargest(50, "diff_z")), ("classical higher", d.nsmallest(50, "diff_z"))]:
        for r in part.itertuples():
            row = dict(direction=direction, obs=r.obs, position=r.position_group, competition=r.competition,
                       tier=r.tier, season=r.season, age=r.Age, minutes=d.loc[r.Index, "Minutes played"], classical=r.score_classical, llm=r.score_llm,
                       z_classical=r.z_classical, z_llm=r.z_llm, diff_z=r.diff_z,
                       llm_confidence=r.confidence, llm_limiting_factor=r.limiting_factor,
                       llm_reasoning=r.reasoning)
            p = prof[prof.obs == r.obs].iloc[0]
            for m in C.CORE_INDICATORS[r.position_group]:
                row[f"core: {m}"] = p[m]
            cat.append(row)
    CAT = pd.DataFrame(cat)
    CAT.to_csv(out / "DISAGREEMENTS.csv", index=False)
    pos_mix = CAT.groupby(["direction", "position"]).size().unstack(fill_value=0)
    tier_mix = CAT.groupby(["direction", "tier"]).size().unstack(fill_value=0)

    # collect the paired between-approach differences from steps 4.1 / 4.3 / 4.5
    coll = []
    for f, label, cols in [("4.1/NEIGHBOUR_SUMMARY.csv", "§9.1b neighbour abs. gap (SD units), LLM − classical",
                            ("diff_z_llm_minus_cl", "diff_z_lo", "diff_z_hi")),
                           ("4.3/PAIRED.csv", "§9.4 within-cell Spearman, LLM − classical", ("diff", "lo", "hi")),
                           ("4.5/ACROSS.csv", "§9.3 Spearman with log mv, LLM − classical",
                            ("diff_llm_minus_classical", "diff_lo", "diff_hi"))]:
        p = ROOT / f
        if p.exists():
            t = pd.read_csv(p)
            for r in t.itertuples():
                coll.append(dict(analysis=label, scope=r.scope, estimate=getattr(r, cols[0]),
                                 lo=getattr(r, cols[1]), hi=getattr(r, cols[2])))
    COLL = pd.DataFrame(coll)
    COLL.to_csv(out / "PAIRED_DIFFERENCES_ALL.csv", index=False)

    # figures
    plt = plt_style()
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, unit, lab in [(axes[0], "raw", "0–100 points"), (axes[1], "z", "within-position SD units")]:
        r = BA[(BA.scope == "all") & (BA.unit == unit)].iloc[0]
        ax.scatter(d[f"mean_{unit}"], d[f"diff_{unit}"], s=5, alpha=0.35, color=INK2, edgecolor="none")
        for v, ls in [(r.mean_diff, "-"), (r.loa_lo, "--"), (r.loa_hi, "--")]:
            ax.axhline(v, color=COL["llm"], ls=ls, lw=1.5)
        xs = np.linspace(d[f"mean_{unit}"].min(), d[f"mean_{unit}"].max(), 10)
        cf = np.polyfit(d[f"mean_{unit}"], d[f"diff_{unit}"], 1)
        ax.plot(xs, np.polyval(cf, xs), color=COL["classical"], lw=1.5, label=f"slope {cf[0]:.2f}")
        ax.set_xlabel(f"mean of the two scores ({lab})")
        ax.set_ylabel("LLM − classical")
        ax.set_title(f"mean diff {r.mean_diff:.2f}, LoA [{r.loa_lo:.1f}, {r.loa_hi:.1f}]")
        ax.legend(loc="upper left")
    fig.suptitle("§9.7  Bland–Altman, evaluation sample (5,633 pairs)", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_5_1_bland_altman.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    ax.scatter(d.score_classical, d.score_llm, s=5, alpha=0.35, color=INK2, edgecolor="none")
    ax.set_xlabel("classical score")
    ax.set_ylabel("LLM score")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.plot([0, 100], [0, 100], color="#bbbbbb", lw=1)
    ax.set_title(f"Spearman {AG.iloc[0].spearman:.3f}  [{AG.iloc[0].lo:.3f}, {AG.iloc[0].hi:.3f}]")
    fig.tight_layout()
    fig.savefig(out / "fig_5_1_scatter.png")
    plt.close(fig)

    rep = header("Step 5.1 — comparing the two approaches (§9.7)", fz)
    rep += ["Shared evaluation observations: 5,633 complete pairs (core 4,499 + trajectory 1,134). Bootstrap "
            "10,000 resamples clustered by player; Holm within families; results exploratory. **Agreement "
            "between the approaches is not evidence that either is correct.**", "",
            "## Agreement", "", md(AG.round(3)), "",
            "## Bland–Altman (raw 0–100, no alignment; and within-position z-scale)", "",
            md(BA[["family", "scope", "unit", "n", "mean_diff", "mean_diff_lo", "mean_diff_hi", "loa_lo", "loa_hi",
                   "prop_bias_slope", "p_holm"]].round(3)), "",
            f"## Equivalence (TOST) on standardised differences, margin ±{MARGIN} SD, by tier band × position", "",
            "Each approach z-scored within position on the core; mean difference 0 overall by construction, so "
            "TOST asks whether the two place each tier band × position at the same relative level.", "",
            md(TO.round(3)), "",
            f"Equivalent in {int(TO.equivalent.sum())} of {len(TO)} cells.", "",
            "## Paired between-approach differences from the analyses (95% CI)", "", md(COLL.round(3)), "",
            "## Disagreement catalogue", "",
            "The 50 largest disagreements in each direction on the z-scale, with context, the five core metrics, "
            "and the LLM's reasoning and limiting factor: `DISAGREEMENTS.csv`.", "",
            "By position:", "", md(pos_mix, index=True), "", "By tier:", "", md(tier_mix, index=True), "",
            "Figures: `fig_5_1_bland_altman.png`, `fig_5_1_scatter.png`."]
    (out / "STEP_5_1_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
