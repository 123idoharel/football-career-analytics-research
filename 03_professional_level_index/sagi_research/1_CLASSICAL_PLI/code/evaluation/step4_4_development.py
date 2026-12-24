"""Step 4.4 — professional development over time (§9.5; decision E8).

The 300 longitudinal trajectories (1,434 player-seasons incl. their core season). Δ = change between consecutive
seasons of a trajectory. Displayed cases are chosen by the §8.2 strata only, never by scores.
Outputs: PL_EVALUATION_STEP/4.4/  DELTAS.csv, DECOMPOSITION.csv, AGE_PROFILE.csv, LARGE_CHANGES.csv,
LEAGUE_MOVES.csv, SHAPE_AGREEMENT.csv, STEP_4_4_REPORT.md, fig_4_4_*.png
"""
from itertools import permutations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from common import (APPROACHES, BANDS, COL, INK2, POSITIONS, core_composite, header, load_eval, md, outdir,
                    plt_style, verify_freezes)

AGE_BINS = [(0, 21, "<=21"), (22, 25, "22-25"), (26, 29, "26-29"), (30, 99, "30+")]


def r2(y, X):
    if X.shape[1] == 0:
        return 0.0
    X1 = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    res = y - X1 @ beta
    return 1 - (res ** 2).sum() / ((y - y.mean()) ** 2).sum()


def shapley(y, groups):
    """Shapley R² share of each predictor group (dict name -> 2D array)."""
    names = list(groups)
    val = {}
    for k in range(len(names) + 1):
        for perm in permutations(names, k):
            key = frozenset(perm)
            if key not in val:
                X = np.column_stack([groups[n] for n in key]) if key else np.empty((len(y), 0))
                val[key] = r2(y, X)
    out = {n: 0.0 for n in names}
    perms = list(permutations(names))
    for perm in perms:
        seen = frozenset()
        for n in perm:
            out[n] += val[seen | {n}] - val[seen]
            seen = seen | {n}
    return {n: v / len(perms) for n, v in out.items()}, val[frozenset(names)]


def main():
    fz = verify_freezes()
    out = outdir("4.4")
    d = load_eval()
    d["comp"] = core_composite(d[d.component == "core"]).reindex(d.index)
    # composite on all trajectory rows, standardised with the core's position means/SDs (one fixed frame)
    from common import C
    core = d[d.component == "core"]
    for p in POSITIONS:
        m = C.CORE_INDICATORS[p]
        mu, sd = core.loc[core.position_group == p, m].mean(), core.loc[core.position_group == p, m].std(ddof=0)
        idx = d.position_group == p
        Z = (d.loc[idx, m] - mu) / sd
        d.loc[idx, "comp"] = Z.mean(axis=1).where(Z.notna().sum(axis=1) >= 4)
    sd_pos = {a: core.groupby("position_group")[c].std() for a, c in APPROACHES.items()}

    t = d[d.trajectory].sort_values(["pid", "season"]).copy()
    t["traj_pos"] = t.groupby("pid").position_group.transform("first")
    rows = []
    for pid, g in t.groupby("pid"):
        g = g.reset_index(drop=True)
        for i in range(1, len(g)):
            a, b = g.iloc[i - 1], g.iloc[i]
            if b.season - a.season != 1:
                continue
            r = dict(pid=pid, season=b.season, position_group=a.traj_pos, age=b.Age, tier_from=a.tier,
                     tier_to=b.tier, d_tier=b.tier - a.tier, league_change=a.competition != b.competition,
                     comp_from=a.competition, comp_to=b.competition, d_comp=b.comp - a.comp,
                     traj_pattern=a.traj_pattern, traj_league_change=a.traj_league_change,
                     band_from=a.band, min_to=b["Minutes played"])
            for k, c in APPROACHES.items():
                r[f"d_{k}"] = b[c] - a[c]
                r[f"dz_{k}"] = r[f"d_{k}"] / sd_pos[k][a.traj_pos]
            rows.append(r)
    Dl = pd.DataFrame(rows)
    Dl["age_band"] = pd.cut(Dl.age, [-1, 21, 25, 29, 99], labels=[x[2] for x in AGE_BINS])
    Dl.to_csv(out / "DELTAS.csv", index=False)

    # 1. distribution of Δ
    dist = []
    for scope, g in [("all", Dl)] + [(f"age {a}", Dl[Dl.age_band == a]) for a in Dl.age_band.cat.categories] + \
                    [(f"band {b}", Dl[Dl.band_from == b]) for b in BANDS] + \
                    [(f"pos {p}", Dl[Dl.position_group == p]) for p in POSITIONS]:
        r = dict(scope=scope, n=len(g))
        for k in APPROACHES:
            x = g[f"d_{k}"].dropna()
            r.update({f"mean_{k}": x.mean(), f"sd_{k}": x.std(), f"mean_abs_{k}": x.abs().mean(),
                      f"p90_abs_{k}": x.abs().quantile(.9), f"sd_z_{k}": g[f"dz_{k}"].std()})
        dist.append(r)
    DIST = pd.DataFrame(dist)

    # 2. decomposition (Shapley R²)
    dec = []
    ok = Dl.dropna(subset=["d_comp", "d_classical", "d_llm"])
    for scope, g in [("all", ok)] + [(p, ok[ok.position_group == p]) for p in POSITIONS]:
        for k in APPROACHES:
            y = g[f"d_{k}"].to_numpy(float)
            sh, tot = shapley(y, {"raw": g[["d_comp"]].to_numpy(float),
                                  "environment": g[["d_tier"]].assign(lc=g.league_change.astype(float)).to_numpy(float)})
            dec.append(dict(scope=scope, approach=k, n=len(g), r2_total=tot, raw=sh["raw"],
                            environment=sh["environment"], residual=1 - tot,
                            corr_d_score_d_raw=np.corrcoef(y, g.d_comp)[0, 1]))
    DEC = pd.DataFrame(dec)
    DEC.to_csv(out / "DECOMPOSITION.csv", index=False)

    # 3. age profile
    AGE = Dl.groupby("age_band", observed=True).agg(n=("pid", "size"), d_classical=("d_classical", "mean"),
                                                   d_llm=("d_llm", "mean"), dz_classical=("dz_classical", "mean"),
                                                   dz_llm=("dz_llm", "mean"), d_raw=("d_comp", "mean")).reset_index()
    AGE.to_csv(out / "AGE_PROFILE.csv", index=False)

    # 4. large changes without corresponding raw/environment change
    quiet = (Dl.d_comp.abs() < 0.5) & (~Dl.league_change)
    lc = []
    for k in APPROACHES:
        big = Dl[f"d_{k}"].abs() > 15
        bigz = Dl[f"dz_{k}"].abs() > 1
        lc.append(dict(approach=k, share_gt15=big.mean(), n_gt15=int(big.sum()),
                       share_gt15_unexplained=(big & quiet).mean(), n_gt15_unexplained=int((big & quiet).sum()),
                       share_gt1sd=bigz.mean(), share_gt1sd_unexplained=(bigz & quiet).mean(),
                       n_gt1sd_unexplained=int((bigz & quiet).sum())))
    LC = pd.DataFrame(lc)
    LC.to_csv(out / "LARGE_CHANGES.csv", index=False)

    # 5. league moves
    mv = Dl[Dl.league_change]
    st = Dl[~Dl.league_change]
    lm = []
    for k in APPROACHES:
        lm.append(dict(approach=k, n_moves=len(mv), mean_abs_dz_move=mv[f"dz_{k}"].abs().mean(),
                       mean_abs_dz_stay=st[f"dz_{k}"].abs().mean(),
                       corr_dz_with_d_tier_move=mv[f"dz_{k}"].corr(mv.d_tier.astype(float)),
                       corr_dz_with_d_raw_move=mv[f"dz_{k}"].corr(mv.d_comp),
                       mean_d_up_moves=mv[mv.d_tier < 0][f"d_{k}"].mean(),
                       mean_d_down_moves=mv[mv.d_tier > 0][f"d_{k}"].mean()))
    LM = pd.DataFrame(lm)
    LM.to_csv(out / "LEAGUE_MOVES.csv", index=False)

    # 6. shape agreement
    sa = []
    for pid, g in Dl.groupby("pid"):
        if len(g) >= 3:
            sa.append(dict(pid=pid, n_deltas=len(g), rho=spearmanr(g.d_classical, g.d_llm).statistic,
                           sign_agree=(np.sign(g.d_classical) == np.sign(g.d_llm)).mean()))
    SA = pd.DataFrame(sa)
    SA.to_csv(out / "SHAPE_AGREEMENT.csv", index=False)
    pooled = spearmanr(Dl.d_classical, Dl.d_llm, nan_policy="omit").statistic

    # displayed cases: 24, by strata only (position × pattern × league change), first in sample order
    first = t.groupby("pid").first()
    pick = []
    for p in POSITIONS:
        f = first[first.traj_pos == p]
        for pat in ["improving", "declining", "stable", "variable"]:
            for lch in (True, False):
                c = f[(f.traj_pattern == pat) & (f.traj_league_change == lch)]
                if len(c):
                    pick.append(c.index[0])
    pick = pick[:24] if len(pick) <= 24 else [x for i, x in enumerate(pick) if i % (len(pick) / 24) < 1][:24]
    plt = plt_style()
    fig, axes = plt.subplots(6, 4, figsize=(12, 14), sharey=False)
    for ax, pid in zip(axes.ravel(), pick):
        g = t[t.pid == pid]
        ax.plot(g.season, g.score_classical, color=COL["classical"], marker="o", ms=3, label="classical")
        ax.plot(g.season, g.score_llm, color=COL["llm"], marker="o", ms=3, label="LLM")
        ax2 = ax.twinx()
        ax2.plot(g.season, g.comp, color=INK2, ls=":", lw=1.2)
        ax2.set_ylim(-2, 2)
        ax2.set_yticks([])
        from matplotlib.ticker import MaxNLocator
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax2.grid(False)
        for s_, tr in zip(g.season, g.tier):
            ax.annotate(f"T{tr}", (s_, 2), fontsize=6, color=INK2, ha="center")
        f0 = first.loc[pid]
        ax.set_title(f"{f0.traj_pos} · {f0.traj_pattern} · {'move' if f0.traj_league_change else 'stay'}",
                     fontsize=8)
        ax.set_ylim(0, 100)
        ax.tick_params(labelsize=7)
    axes[0, 0].legend(fontsize=7)
    for ax in axes.ravel()[len(pick):]:
        ax.axis("off")
    fig.suptitle("§9.5  Trajectories chosen by §8.2 strata (not by score). Lines: classical, LLM; dotted: raw "
                 "composite (fixed axis −2…+2 SD); T = tier each season", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_4_4_trajectories.png")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
    for k in APPROACHES:
        x = np.sort(Dl[f"dz_{k}"].dropna())
        axes[0].plot(x, np.arange(1, len(x) + 1) / len(x), color=COL[k], label=k)
        axes[1].plot(AGE.age_band.astype(str), AGE[f"dz_{k}"], marker="o", color=COL[k], label=k)
    axes[1].plot(AGE.age_band.astype(str), AGE.d_raw, marker="s", color=INK2, ls=":", label="raw composite")
    axes[0].set_xlabel("season-to-season change (within-position SD units)")
    axes[0].set_ylabel("cumulative share")
    axes[0].set_xlim(-2.5, 2.5)
    axes[1].axhline(0, color="#999999", lw=0.8)
    axes[1].set_xlabel("age band (second season)")
    axes[1].set_ylabel("mean change (SD units)")
    for ax in axes:
        ax.legend(fontsize=8)
    fig.suptitle("§9.5  Change distribution and age profile", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_4_4_change_and_age.png")
    plt.close(fig)

    rep = header("Step 4.4 — professional development over time (§9.5)", fz)
    rep += [f"{Dl.pid.nunique()} trajectories, {len(Dl):,} consecutive-season changes "
            f"({int(Dl.league_change.sum())} with a league change).", "",
            "## 1. Change distribution", "", md(DIST.round(2)), "",
            "## 2. Decomposition of change (Shapley R² of Δscore on Δraw composite and environment change)", "",
            md(DEC.round(3)), "",
            "## 3. Age profile (mean change by age band of the second season)", "", md(AGE.round(2)), "",
            "## 4. Large changes", "",
            "> 15 points (or > 1 within-position SD) with |Δ raw composite| < 0.5 and no league change = "
            "unexplained.", "", md(LC.round(3)), "",
            "## 5. League changes", "", md(LM.round(3)), "",
            "## 6. Agreement on trajectory shape", "",
            f"- pooled Spearman of season-to-season changes: **{pooled:.3f}**",
            f"- per-trajectory Spearman (≥ 3 changes, n = {len(SA)}): median {SA.rho.median():.2f}, "
            f"IQR {SA.rho.quantile(.25):.2f} to {SA.rho.quantile(.75):.2f}",
            f"- sign agreement of changes: {SA.sign_agree.mean():.2f}", "",
            "Figures: `fig_4_4_trajectories.png` (24 cases by strata), `fig_4_4_change_and_age.png`.", "",
            "**Reading.** Not assumed: stability, age-driven improvement or decline, unchanged scores after a move. "
            "No individual trajectory can be shown correct; segments of 4–5 seasons are not career arcs."]
    (out / "STEP_4_4_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
