"""Step 4.2 — professional level score distributions (§9.2; decision E6).

Classical: full scoreable population (427,506 scored). Both approaches: evaluation core (4,500), weighted (§8.6)
for population-level statements. League-level results for both only where the evaluation sample holds ≥ 60
observations (§8.5).
Outputs: PL_EVALUATION_STEP/4.2/  DIST_*.csv, OVERLAP.csv, VARIANCE_DECOMPOSITION.csv, LEAGUE_*.csv,
STEP_4_2_REPORT.md, fig_4_2_*.png
"""
import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde, spearmanr

from common import (APPROACHES, COL, INK2, POSITIONS, TIER_RAMP, header, load_classical, load_eval, md, outdir,
                    plt_style, verify_freezes, wmean, wquantile)

Q = [0.05, 0.25, 0.5, 0.75, 0.95]


def describe(x, w=None):
    x = np.asarray(x, float)
    w = np.ones_like(x) if w is None else np.asarray(w, float)
    ok = ~np.isnan(x)
    x, w = x[ok], w[ok]
    q = wquantile(x, w, Q)
    m = (x * w).sum() / w.sum()
    sd = np.sqrt((w * (x - m) ** 2).sum() / w.sum())
    return dict(n=len(x), mean=m, sd=sd, p5=q[0], p25=q[1], median=q[2], p75=q[3], p95=q[4], iqr=q[3] - q[1],
                min=x.min(), max=x.max())


def dist_table(frames, by):
    rows = []
    for label, df, col, w in frames:
        groups = [("all", df)] if by is None else list(df.groupby(by))
        for key, g in groups:
            r = dict(source=label, group=key)
            r.update(describe(g[col], None if w is None else g[w]))
            rows.append(r)
    return pd.DataFrame(rows)


def overlap(df, col, w=None):
    rows = []
    for t in range(2, 9):
        up = df[df.tier == t - 1]
        cur = df[df.tier == t]
        wu = None if w is None else up[w]
        wc = np.ones(len(cur)) if w is None else cur[w].to_numpy()
        q25, q75 = wquantile(up[col], np.ones(len(up)) if wu is None else wu, [0.25, 0.75])
        x = cur[col].to_numpy()
        ok = ~np.isnan(x)
        r = dict(tier=t, share_in_iqr_of_tier_above=float((wc[ok] * ((x[ok] >= q25) & (x[ok] <= q75))).sum()
                                                            / wc[ok].sum()))
        if t >= 3:
            up2 = df[df.tier == t - 2]
            med2 = wquantile(up2[col], np.ones(len(up2)) if w is None else up2[w], 0.5)
            above = x[ok] > med2
            r.update(n_above_median_two_tiers_up=int(above.sum()),
                     share_above_median_two_tiers_up=float((wc[ok] * above).sum() / wc[ok].sum()))
        rows.append(r)
    return pd.DataFrame(rows)


def eta2(df, col, group, w=None):
    d = df.dropna(subset=[col])
    w = np.ones(len(d)) if w is None else d[w].to_numpy()
    x = d[col].to_numpy()
    gm = (w * x).sum() / w.sum()
    tot = (w * (x - gm) ** 2).sum()
    g = pd.DataFrame({"x": x * w, "w": w, "k": d[group].astype(str).agg("|".join, axis=1) if isinstance(group, list)
                      else d[group].to_numpy()}).groupby("k")[["x", "w"]].sum()
    between = (g.w * (g.x / g.w - gm) ** 2).sum()
    return float(between / tot)


def main():
    fz = verify_freezes()
    out = outdir("4.2")
    pop = load_classical(("pid", "season", "competition", "tier", "position_group", "score")).dropna(subset=["score"])
    d = load_eval(metrics=False)
    core = d[d.component == "core"].copy()

    frames = [("classical — population", pop, "score", None),
              ("classical — eval core (weighted)", core, "score_classical", "weight"),
              ("LLM — eval core (weighted)", core, "score_llm", "weight")]
    D0 = dist_table(frames, None)
    Dp = dist_table(frames, "position_group")
    Dt = dist_table(frames, "tier")
    for n, t in [("DIST_OVERALL", D0), ("DIST_BY_POSITION", Dp), ("DIST_BY_TIER", Dt)]:
        t.to_csv(out / f"{n}.csv", index=False)

    O = []
    for label, df, col, w in frames:
        o = overlap(df, col, w)
        o.insert(0, "source", label)
        O.append(o)
    O = pd.concat(O)
    O.to_csv(out / "OVERLAP.csv", index=False)

    V = []
    for label, df, col, w in frames:
        V.append(dict(source=label, scope="all", eta2_competition=eta2(df, col, "competition", w),
                      eta2_competition_season=eta2(df, col, ["competition", "season"], w),
                      eta2_tier=eta2(df, col, "tier", w)))
        for p, g in df.groupby("position_group"):
            V.append(dict(source=label, scope=p, eta2_competition=eta2(g, col, "competition", w),
                          eta2_competition_season=eta2(g, col, ["competition", "season"], w),
                          eta2_tier=eta2(g, col, "tier", w)))
    V = pd.DataFrame(V)
    V.to_csv(out / "VARIANCE_DECOMPOSITION.csv", index=False)

    # league mean vs hand-assigned tier — classical, full population, all 131 leagues
    Lc = pop.groupby(["competition", "tier"]).score.agg(["mean", "size"]).reset_index()
    rho_c = spearmanr(Lc["mean"], -Lc.tier).statistic
    Lc["tier_mean_of_leagues"] = Lc.groupby("tier")["mean"].transform("mean")
    Lc["dev_from_tier"] = Lc["mean"] - Lc.tier_mean_of_leagues
    Lc["rank_mean"] = Lc["mean"].rank(ascending=False)
    Lc["expected_rank_by_tier"] = (-Lc.tier).rank(ascending=False)
    Lc["rank_gap"] = Lc.rank_mean - Lc.expected_rank_by_tier
    Lc.sort_values("dev_from_tier").to_csv(out / "LEAGUE_CLASSICAL_POPULATION.csv", index=False)
    cat = pd.concat([Lc.nsmallest(10, "dev_from_tier"), Lc.nlargest(10, "dev_from_tier")])

    # both approaches, leagues with >= 60 evaluation observations (§8.5)
    big = d.groupby("competition").size()
    big = big[big >= 60].index
    Le = (d[d.competition.isin(big)].groupby(["competition", "tier"])
          .agg(n=("obs", "size"), classical=("score_classical", "mean"), llm=("score_llm", "mean"),
               classical_pop=("competition", lambda s: np.nan)).reset_index())
    Le["classical_pop"] = Le.competition.map(Lc.set_index("competition")["mean"])
    rho_e = {a: spearmanr(Le[a], -Le.tier).statistic for a in ("classical", "llm", "classical_pop")}
    rho_cl_llm = spearmanr(Le.classical, Le.llm).statistic
    for a in ("classical", "llm"):
        Le[f"rank_{a}"] = Le[a].rank(ascending=False)
    Le["rank_tier"] = (-Le.tier).rank(ascending=False)
    Le.sort_values("tier").to_csv(out / "LEAGUE_EVAL_GE60.csv", index=False)

    # ---- figures ---------------------------------------------------------------------------------------------
    plt = plt_style()
    grid = np.linspace(0, 100, 301)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=False)
    for ax, (label, df, col, w) in zip(axes, [frames[0], frames[2]]):
        for t in range(1, 9):
            g = df[df.tier == t]
            x = g[col].dropna().to_numpy()
            k = gaussian_kde(x, weights=None if w is None else g.loc[g[col].notna(), w].to_numpy())
            ax.plot(grid, k(grid), color=TIER_RAMP[t - 1], lw=1.6, label=f"T{t}")
        ax.set_title(label)
        ax.set_xlabel("score (0–100)")
        ax.set_ylabel("density")
    axes[1].legend(ncol=2, fontsize=8)
    fig.suptitle("§9.2  Score distribution by competitive tier (dark = tier 1)", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_4_2_density_by_tier.png")
    plt.close(fig)

    fig, axes = plt.subplots(1, 4, figsize=(11, 3.4), sharey=True)
    for ax, p in zip(axes, POSITIONS):
        g = core[core.position_group == p]
        data = [g.score_classical.dropna(), g.score_llm]
        bp = ax.boxplot(data, widths=0.55, patch_artist=True, showfliers=False, medianprops=dict(color="white"))
        for patch, a in zip(bp["boxes"], APPROACHES):
            patch.set_facecolor(COL[a])
            patch.set_edgecolor(COL[a])
        ax.set_xticks([1, 2], ["classical", "LLM"])
        ax.set_title(p)
    axes[0].set_ylabel("score (evaluation core)")
    fig.suptitle("§9.2  Score distribution by position (boxes = IQR, whiskers 1.5 IQR)", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_4_2_box_by_position.png")
    plt.close(fig)

    Le_sorted = Le.sort_values(["tier", "classical_pop"], ascending=[True, False]).reset_index(drop=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 0.42 * len(Le_sorted) + 1.4), sharey=True)
    for ax, (a, col) in zip(axes, APPROACHES.items()):
        for i, r in Le_sorted.iterrows():
            x = d.loc[d.competition == r.competition, col].dropna().to_numpy()
            k = gaussian_kde(x)
            yy = k(grid)
            yy = yy / yy.max() * 0.85
            ax.fill_between(grid, -i, -i + yy, color=COL[a], alpha=0.35, lw=0)
            ax.plot(grid, -i + yy, color=COL[a], lw=1)
        ax.set_title(f"{a}")
        ax.set_xlabel("score")
        ax.set_yticks([-i for i in range(len(Le_sorted))],
                      [f"T{r.tier}  {r.competition} (n={r.n})" for r in Le_sorted.itertuples()], fontsize=7)
        ax.grid(axis="y", visible=False)
    fig.suptitle("§9.2  Leagues with ≥ 60 evaluation observations (§8.5), ordered by tier", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_4_2_ridgeline_leagues.png")
    plt.close(fig)

    def short(t):
        return t[["source", "group", "n", "mean", "sd", "p5", "p25", "median", "p75", "p95", "iqr"]].round(1)

    rep = header("Step 4.2 — score distributions (§9.2)", fz)
    rep += ["Population-level rows for the evaluation core use the §8.6 weights. Differences between the two "
            "approaches are reported **without alignment** — the two scales are separately calibrated.", "",
            "## Overall", "", md(short(D0)), "",
            "## By position", "", md(short(Dp).sort_values(["group", "source"])), "",
            "## By tier", "", md(short(Dt).sort_values(["group", "source"])), "",
            "## Overlap between competitive environments", "",
            "Share of tier t inside the interquartile range of tier t − 1; player-seasons above the median of tier "
            "t − 2.", "", md(O.round(3)), "",
            "## Variance decomposition (descriptive, not a threshold)", "",
            "η² = share of score variance between competitions (or competition × season, or tier); the rest is "
            "within-competition between players.", "", md(V.round(3)), "",
            "## League mean vs hand-assigned tier", "",
            f"- Classical, full population, 131 leagues: Spearman(league mean, tier) = **{rho_c:.3f}**.",
            f"- {len(Le)} leagues with ≥ 60 evaluation observations: classical {rho_e['classical']:.3f}, "
            f"LLM {rho_e['llm']:.3f} (classical on the full population for the same leagues "
            f"{rho_e['classical_pop']:.3f}); agreement between the two approaches' league means ρ = {rho_cl_llm:.3f}.",
            "", "Largest disagreements with the tier assignment (classical, full population — league mean minus the "
            "mean of league means in its tier):", "",
            md(cat[["competition", "tier", "size", "mean", "tier_mean_of_leagues", "dev_from_tier"]].round(1)), "",
            "Leagues with ≥ 60 evaluation observations:", "",
            md(Le_sorted[["competition", "tier", "n", "classical", "llm", "classical_pop", "rank_tier",
                          "rank_classical", "rank_llm"]].round(1)), "",
            "Figures: `fig_4_2_density_by_tier.png`, `fig_4_2_box_by_position.png`, `fig_4_2_ridgeline_leagues.png`.",
            "", "**Reading.** Positional distributions are not evidence of cross-position comparability (the scale is "
            "defined within position). No particular distribution or degree of tier separation is required.",
            "",
            "- **η² by competition × season on the evaluation core is inflated by sparse cells** (most core cells "
            "hold 1–3 observations, so between-cell variance absorbs individual variance); the population figure "
            "(classical) and the by-competition figures are the interpretable ones.",
            "- **The LLM scores cluster on a few typical values** (see the density and ridgeline figures): the main "
            "peak is near 39 in every tier; tiers 1-4 have a second peak near 50 and tiers 7-8 a smaller one near 33, "
            "that is, one typical value inside each verbal band. This is the compression flagged in the pilot (L18/L19)."]
    (out / "STEP_4_2_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
