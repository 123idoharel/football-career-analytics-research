"""Step 4.3 — differentiation between professional performance levels (§9.4; decision E7).

Within cells, players are ranked by the equal-weight composite of standardised raw position-core indicators
(no fitted parameters; never either index). Evaluation core sample.
Outputs: PL_EVALUATION_STEP/4.3/  CELLS.csv, SUMMARY.csv, PAIRED.csv, INTERPRETABLE_PAIRS.csv,
STEP_4_3_REPORT.md, fig_4_3_*.png
"""
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr


from common import (C, APPROACHES, B, BANDS, COL, POSITIONS, RNG_SEED, core_composite, header, holm, load_eval, md,
                    outdir, plt_style, spearman_counts, verify_freezes)

LEVELS = {"league_season_pos": (["competition", "season", "position_group"], 8),
          "league_pos": (["competition", "position_group"], 15),
          "tier_pos": (["tier", "position_group"], 15),
          "band_pos": (["band", "position_group"], 15)}
FLAT = 3.0


def cell_stats(d, keys, min_n, sd_pos):
    rows = []
    for key, g in d.groupby(keys):
        g = g.dropna(subset=["comp", "score_classical"])
        if len(g) < min_n:
            continue
        lo, hi = g.comp.quantile(1 / 3), g.comp.quantile(2 / 3)
        r = dict(zip(keys, key if isinstance(key, tuple) else (key,)))
        r.update(n=len(g), band=g.band.iloc[0], position_group=g.position_group.iloc[0])
        for a, c in APPROACHES.items():
            s = g[c]
            r[f"rho_{a}"] = spearmanr(s, g.comp).statistic
            r[f"sd_{a}"] = s.std()
            r[f"iqr_{a}"] = s.quantile(.75) - s.quantile(.25)
            r[f"top_minus_bottom_{a}"] = s[g.comp >= hi].mean() - s[g.comp <= lo].mean()
            r[f"tmb_z_{a}"] = r[f"top_minus_bottom_{a}"] / sd_pos[a][r["position_group"]]
            r[f"flat_{a}"] = r[f"sd_{a}"] < FLAT
            r[f"flat_z_{a}"] = r[f"sd_{a}"] / sd_pos[a][r["position_group"]] < 0.2
        rows.append(r)
    return pd.DataFrame(rows)


def fast_rho(x, y):
    rx, ry = rankdata(x), rankdata(y)
    return np.corrcoef(rx, ry)[0, 1]


def boot_rho_diff(d, keys, min_n, b=B, seed=RNG_SEED + 3):
    """Mean within-cell Spearman, LLM − classical; observations resampled within cells (core = one row per
    player, so this is the player-clustered bootstrap)."""
    rng = np.random.default_rng(seed)
    cells = [g.dropna(subset=["comp", "score_classical"]) for _, g in d.groupby(keys)]
    cells = [g for g in cells if len(g) >= min_n]
    arrs = [(g.comp.to_numpy(), g.score_classical.to_numpy(), g.score_llm.to_numpy()) for g in cells]
    w = np.array([len(c[0]) for c in arrs], float)
    est = np.array([fast_rho(c, l) - fast_rho(c, k) for c, k, l in arrs])
    reps = np.empty(b)
    for s in range(0, b, 500):
        m = min(500, b - s)
        W = [np.empty((m, len(c[0]))) for c in arrs]
        for i in range(m):
            for a in W:
                a[i] = np.bincount(rng.integers(0, a.shape[1], a.shape[1]), minlength=a.shape[1])
        v = np.array([spearman_counts(a, c, l) - spearman_counts(a, c, k) for a, (c, k, l) in zip(W, arrs)])
        reps[s:s + m] = np.nansum(v * w[:, None], axis=0) / w.sum()
    e = (est * w).sum() / w.sum()
    return dict(diff=e, lo=np.percentile(reps, 2.5), hi=np.percentile(reps, 97.5),
                p_boot=min(1.0, 2 * min((reps <= 0).mean(), (reps >= 0).mean())), n_cells=len(arrs))


def main():
    fz = verify_freezes()
    out = outdir("4.3")
    d = load_eval()
    core = d[d.component == "core"].copy()
    core["comp"] = core_composite(core)
    sd_pos = {a: core.groupby("position_group")[c].std() for a, c in APPROACHES.items()}

    allc = []
    for lev, (keys, mn) in LEVELS.items():
        c = cell_stats(core, keys, mn, sd_pos)
        c.insert(0, "level", lev)
        allc.append(c)
    CELLS = pd.concat(allc, ignore_index=True)
    CELLS.to_csv(out / "CELLS.csv", index=False)

    summ = []
    for lev, g in CELLS.groupby("level", sort=False):
        for scope, h in [("all", g)] + [(b, g[g.band == b]) for b in BANDS] + [(p, g[g.position_group == p])
                                                                             for p in POSITIONS]:
            if len(h) == 0:
                continue
            r = dict(level=lev, scope=scope, n_cells=len(h), n_obs=int(h.n.sum()))
            for a in APPROACHES:
                r[f"rho_{a}"] = np.average(h[f"rho_{a}"], weights=h.n)
                r[f"median_sd_{a}"] = h[f"sd_{a}"].median()
                r[f"median_iqr_{a}"] = h[f"iqr_{a}"].median()
                r[f"tmb_{a}"] = np.average(h[f"top_minus_bottom_{a}"], weights=h.n)
                r[f"tmb_z_{a}"] = np.average(h[f"tmb_z_{a}"], weights=h.n)
                r[f"share_flat_{a}"] = h[f"flat_{a}"].mean()
                r[f"share_flat_z_{a}"] = h[f"flat_z_{a}"].mean()
            summ.append(r)
    S = pd.DataFrame(summ)
    S.to_csv(out / "SUMMARY.csv", index=False)

    # paired bootstrap of the within-cell Spearman difference, tier × position cells, by family (Holm)
    pr = []
    keys, mn = LEVELS["tier_pos"]
    for scope, g in [("all", core)] + [(b, core[core.band == b]) for b in BANDS] + \
                    [(p, core[core.position_group == p]) for p in POSITIONS]:
        r = boot_rho_diff(g, keys, mn)
        r["scope"] = scope
        pr.append(r)
    PR = pd.DataFrame(pr)[["scope", "n_cells", "diff", "lo", "hi", "p_boot"]]
    PR["family"] = ["all"] + ["band"] * 4 + ["position"] * 4
    PR["p_holm"] = np.nan
    for f, g in PR.groupby("family"):
        PR.loc[g.index, "p_holm"] = holm(g.p_boot)
    PR.to_csv(out / "PAIRED.csv", index=False)

    # interpretable pairs: per band × position cell, the 5 pairs with the largest score gap per approach
    pairs = []
    for (b, p), g in core.groupby(["band", "position_group"]):
        g = g.dropna(subset=["score_classical", "comp"])
        for a, c in APPROACHES.items():
            s = g[c].to_numpy()
            iu = np.triu_indices(len(g), 1)
            gap = np.abs(s[iu[0]] - s[iu[1]])
            top = np.argsort(gap)[::-1][:5]
            for t in top:
                hi_, lo_ = (iu[0][t], iu[1][t]) if s[iu[0][t]] >= s[iu[1][t]] else (iu[1][t], iu[0][t])
                H, L = g.iloc[hi_], g.iloc[lo_]
                r = dict(approach=a, band=b, position=p, gap=gap[t], high_obs=H.obs, high_comp=H.competition,
                         high_score=H[c], high_raw_composite=H.comp, low_obs=L.obs, low_comp=L.competition,
                         low_score=L[c], low_raw_composite=L.comp,
                         raw_agrees=bool(H.comp > L.comp))
                for m in C.CORE_INDICATORS[p]:
                    r[f"high:{m}"] = H[m]
                    r[f"low:{m}"] = L[m]
                pairs.append(r)
    IP = pd.DataFrame(pairs)
    IP.to_csv(out / "INTERPRETABLE_PAIRS.csv", index=False)

    # figure: within-cell score vs raw-composite decile, by band
    plt = plt_style()
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.4), sharey=True)
    for ax, b in zip(axes, BANDS):
        g = core[core.band == b].dropna(subset=["comp", "score_classical"]).copy()
        g["dec"] = g.groupby(["tier", "position_group"]).comp.transform(
            lambda x: np.ceil(x.rank(pct=True) * 10).clip(1, 10))
        for a, c in APPROACHES.items():
            z = (g[c] - g.groupby(["tier", "position_group"])[c].transform("mean")) / \
                g.position_group.map(sd_pos[a])
            m = z.groupby(g.dec).mean()
            ax.plot(m.index, m.values, marker="o", ms=4, color=COL[a], label=a)
        ax.axhline(0, color="#999999", lw=0.8)
        ax.set_title(b)
        ax.set_xlabel("raw-composite decile within tier × position")
    axes[0].set_ylabel("score − cell mean (within-position SD units)")
    axes[0].legend()
    fig.suptitle("§9.4  Within-cell score against the equal-weight raw ranking", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_4_3_score_vs_raw_decile.png")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    tp = CELLS[CELLS.level == "tier_pos"]
    for ax, (lab, col) in zip(axes, [("within-cell SD (points)", "sd"), ("within-cell Spearman with raw ranking", "rho")]):
        data = [tp[f"{col}_{a}"] for a in APPROACHES]
        bp = ax.boxplot(data, widths=0.5, patch_artist=True, medianprops=dict(color="white"))
        for patch, a in zip(bp["boxes"], APPROACHES):
            patch.set_facecolor(COL[a])
            patch.set_edgecolor(COL[a])
        ax.set_xticks([1, 2], list(APPROACHES))
        ax.set_title(lab + " — 32 tier × position cells")
    fig.tight_layout()
    fig.savefig(out / "fig_4_3_cell_spread.png")
    plt.close(fig)

    cols = ["level", "scope", "n_cells", "n_obs", "rho_classical", "rho_llm", "median_sd_classical", "median_sd_llm",
            "tmb_classical", "tmb_llm", "tmb_z_classical", "tmb_z_llm", "share_flat_classical", "share_flat_llm",
            "share_flat_z_classical", "share_flat_z_llm"]
    agree = IP.groupby("approach").raw_agrees.mean()
    rep = header("Step 4.3 — differentiation between performance levels (§9.4)", fz)
    rep += ["Raw ranking: equal-weight mean of the standardised position-core indicators "
            f"({'; '.join(f'{p}: ' + ', '.join(v) for p, v in C.CORE_INDICATORS.items())}), standardised within "
            "position on the evaluation core, ≥ 4 of 5 present. Computed once, applied identically to both.", "",
            "Cell levels (core sample, one season per player): (league, season, position) ≥ 8 obs; (league, "
            "position) ≥ 15; tier × position ≥ 15; tier band × position ≥ 15. Flat = within-cell SD < 3 points "
            "(or < 0.2 within-position SD). tmb = mean score of the top third minus bottom third of the raw "
            "ranking (tmb_z in within-position SD units).", "",
            md(S[cols].round(3)), "",
            "## Paired difference in within-cell Spearman, LLM − classical (tier × position cells)", "",
            "Bootstrap 10,000 (observations resampled within cells; one season per player, so player-clustered); "
            "Holm within the band and position families.", "", md(PR.round(4)), "",
            "## Professional interpretability of large gaps", "",
            "For each tier band × position, the 5 within-cell pairs with the largest score gap per approach, with "
            "the five core metrics of both players (`INTERPRETABLE_PAIRS.csv`). Share of these pairs in which the "
            f"higher-scored player also has the higher raw composite: classical {agree.get('classical', np.nan):.2f}, "
            f"LLM {agree.get('llm', np.nan):.2f}.", "",
            "Figures: `fig_4_3_score_vs_raw_decile.png`, `fig_4_3_cell_spread.png`.", "",
            "**Reading.** Construct coherence, not independent validation: the raw metrics are inputs to both indices, "
            "so agreement is expected and its absence would be the informative outcome."]
    (out / "STEP_4_3_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
