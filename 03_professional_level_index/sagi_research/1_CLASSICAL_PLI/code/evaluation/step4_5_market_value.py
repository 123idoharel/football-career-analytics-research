"""Step 4.5 — relationship with market value (§9.3; decision E9). STRICT PROTOCOL.

Runs only after both indices are frozen: `verify_freezes()` re-checks the output hashes, and the hashes are written
into the results file. Nothing here may be used to select a configuration, adjust weights or recalibrate a scale.
`mv_end_eur` is read from Combined Data at run time (never `mv_start_eur`), aggregated to (pid, season) with the
population's identity and highest-minutes-spell rules, and stored only inside PL_EVALUATION_STEP/4.5.

Usage: python step4_5_market_value.py "<path to Combined Data_2026-09-01>"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

from common import (APPROACHES, B, BANDS, C, COL, POSITIONS, RNG_SEED, TIER_RAMP, header, holm, icc21, load_classical,
                    load_eval, md, outdir, plt_style, spearman_counts, verify_freezes)

MV_BANDS = [(0, 1e5, "<0.1M"), (1e5, 5e5, "0.1-0.5M"), (5e5, 2e6, "0.5-2M"), (2e6, 1e7, "2-10M"),
            (1e7, 1e12, ">=10M")]
REL_LLM = None                      # reliability of the two-pass mean, computed from the frozen index in main()


def two_pass_reliability():
    p = load_eval(metrics=False)[["score_pass1", "score_pass2"]].to_numpy(float)
    r = icc21(p)
    return 2 * r / (1 + r)



def extract_mv(src):
    """(pid, season) -> mv_end_eur, by the population's identity rule and highest-minutes spell."""
    src = Path(src)
    windows = pd.read_csv(C.REF / "season_windows.csv")
    leagues = pd.read_csv(C.REF / "leagues.csv")
    exc = pd.read_csv(C.REF / "identity_exceptions.csv")
    windows = windows[(windows["in_scope"].astype(str) == "True") & windows.competition.isin(leagues.competition)]
    assert len(windows) == 1290
    cols = ["Wyscout id", "tm_id", "Team within selected timeframe", "Team", "Minutes played", "Matches played",
            "mv_end_eur"]
    fr = []
    for _, w in windows.iterrows():
        df = pd.read_csv(src / w["file"], encoding="utf-8-sig", usecols=lambda c: c in cols, low_memory=False)
        df["competition"] = w["competition"]
        df["season"] = int(w["season"])
        fr.append(df)
    raw = pd.concat(fr, ignore_index=True)
    del fr
    raw["Wyscout id"] = raw["Wyscout id"].astype("int64")
    tm_by_wy = raw.dropna(subset=["tm_id"]).groupby("Wyscout id")["tm_id"].first().astype("float64") \
        .astype("int64").astype(str)
    wy = raw["Wyscout id"]
    raw["pid"] = np.where(wy.map(tm_by_wy).notna(), "TM" + wy.map(tm_by_wy).fillna(""), "WY" + wy.astype(str))
    remap = exc[exc["status"] == "REMAP"].set_index("wyscout_id")["production_player_id"]
    m = wy.isin(remap.index)
    raw.loc[m, "pid"] = wy[m].map(remap).values
    raw = raw[~raw["Wyscout id"].isin(set(exc.loc[exc["status"] == "EXCLUDE", "wyscout_id"]))]
    raw["club"] = raw["Team within selected timeframe"].where(raw["Team within selected timeframe"].notna(),
                                                              raw["Team"])
    raw = raw.sort_values(["Minutes played", "Matches played"], ascending=False, kind="mergesort")
    sp = raw.drop_duplicates(["pid", "season", "competition", "club"], keep="first")
    top = sp.drop_duplicates(["pid", "season"], keep="first")
    return top[["pid", "season", "mv_end_eur"]].reset_index(drop=True)


def band_of(v):
    for lo, hi, lab in MV_BANDS:
        if lo <= v < hi:
            return lab
    return np.nan


def frho(x, y):
    return np.corrcoef(rankdata(x), rankdata(y))[0, 1]


def boot_rho(df, cols, b=B, seed=RNG_SEED + 5):
    """Spearman(score, log mv) per approach and LLM − classical difference; player-clustered (core: one row per
    player, so rows are resampled)."""
    rng = np.random.default_rng(seed)
    x = df.lmv.to_numpy()
    k = df[cols[0]].to_numpy()
    l_ = df[cols[1]].to_numpy()
    est = (frho(k, x), frho(l_, x))
    reps = np.empty((b, 2))
    for s in range(0, b, 250):
        W = np.array([np.bincount(rng.integers(0, len(x), len(x)), minlength=len(x))
                      for _ in range(min(250, b - s))], float)
        reps[s:s + len(W), 0] = spearman_counts(W, k, x)
        reps[s:s + len(W), 1] = spearman_counts(W, l_, x)
    dif = reps[:, 1] - reps[:, 0]
    return dict(n=len(df), rho_classical=est[0], rho_classical_lo=np.percentile(reps[:, 0], 2.5),
                rho_classical_hi=np.percentile(reps[:, 0], 97.5), rho_llm=est[1],
                rho_llm_lo=np.percentile(reps[:, 1], 2.5), rho_llm_hi=np.percentile(reps[:, 1], 97.5),
                rho_llm_corrected=est[1] / np.sqrt(REL_LLM), diff_llm_minus_classical=est[1] - est[0],
                diff_lo=np.percentile(dif, 2.5), diff_hi=np.percentile(dif, 97.5),
                p_boot=min(1.0, 2 * min((dif <= 0).mean(), (dif >= 0).mean())))


def within_cells(df, keys, cols, min_n=8):
    rows = []
    for key, g in df.groupby(keys):
        g = g.dropna(subset=["lmv"] + cols)
        if len(g) >= min_n and g.lmv.nunique() > 2:
            r = dict(n=len(g))
            for c in cols:
                r[c] = spearmanr(g[c], g.lmv).statistic
            rows.append(r)
    R = pd.DataFrame(rows)
    if R.empty:
        return {c: np.nan for c in cols} | {"n_cells": 0, "n_obs": 0}
    return {c: np.average(R[c].dropna(), weights=R.loc[R[c].notna(), "n"]) for c in cols} | \
        {"n_cells": len(R), "n_obs": int(R.n.sum()) if len(R) else 0}


def concordance(df, keys, cols, ratio=4.0, min_n=2):
    """Share of same-cell pairs with mv ratio >= `ratio` where the higher-valued player also scores higher."""
    out = {c: [0, 0] for c in cols}
    for _, g in df.groupby(keys):
        g = g.dropna(subset=["mv"] + cols)
        if len(g) < min_n:
            continue
        v = g.mv.to_numpy()
        iu = np.triu_indices(len(g), 1)
        hi = np.where(v[iu[0]] >= v[iu[1]], iu[0], iu[1])
        lo = np.where(v[iu[0]] >= v[iu[1]], iu[1], iu[0])
        sel = v[hi] >= ratio * np.maximum(v[lo], 1)
        for c in cols:
            s = g[c].to_numpy()
            out[c][0] += int((s[hi][sel] > s[lo][sel]).sum())
            out[c][1] += int(sel.sum())
    return {c: (a / n if n else np.nan) for c, (a, n) in out.items()} | {"n_pairs": out[cols[0]][1]}


def main(src):
    global REL_LLM
    fz = verify_freezes()
    REL_LLM = two_pass_reliability()
    out = outdir("4.5")
    mvf = out / "MV_END_EUR.parquet"
    if not mvf.exists():
        extract_mv(src).to_parquet(mvf, index=False)
    mv = pd.read_parquet(mvf)

    pop = load_classical(("pid", "season", "competition", "tier", "position_group", "score")) \
        .merge(mv, on=["pid", "season"], how="left")
    cov_t = pop.groupby("tier").mv_end_eur.apply(lambda s: s.notna().mean())
    cov = pop.mv_end_eur.notna().mean()
    gate_ok = abs(cov - 0.776) <= 0.005
    pop = pop.rename(columns={"mv_end_eur": "mv"})
    pop["lmv"] = np.log10(pop.mv.where(pop.mv > 0))
    pop["band"] = pop.tier.map({1: "T1-2", 2: "T1-2", 3: "T3-4", 4: "T3-4", 5: "T5-6", 6: "T5-6", 7: "T7-8",
                                8: "T7-8"})

    d = load_eval(metrics=False).merge(mv, on=["pid", "season"], how="left").rename(columns={"mv_end_eur": "mv"})
    d["lmv"] = np.log10(d.mv.where(d.mv > 0))
    d["mv_band"] = d.mv.map(lambda v: band_of(v) if pd.notna(v) else np.nan)
    pop["mv_band"] = pop.mv.map(lambda v: band_of(v) if pd.notna(v) else np.nan)
    core = d[d.component == "core"].copy()
    cv = core.dropna(subset=["lmv", "score_classical"])
    cols = ["score_classical", "score_llm"]

    # coverage
    COV = pd.DataFrame({"population_coverage": cov_t,
                        "eval_core_coverage": core.groupby("tier").mv.apply(lambda s: s.notna().mean())})
    COV.loc["all"] = [cov, core.mv.notna().mean()]
    COV.to_csv(out / "COVERAGE.csv")

    # 1. market value distributions across tiers and leagues (population)
    MVT = pop.dropna(subset=["mv"]).groupby("tier").mv.describe(percentiles=[.25, .5, .75])[
        ["count", "25%", "50%", "75%"]]
    MVL = pop.dropna(subset=["mv"]).groupby(["competition", "tier"]).mv.agg(["size", "median"]).reset_index() \
        .sort_values("median", ascending=False)
    MVL.to_csv(out / "MV_BY_LEAGUE.csv", index=False)

    # 2. score by market-value band (× tier band)
    SB = []
    for (b, mb), g in core.dropna(subset=["mv_band"]).groupby(["band", "mv_band"]):
        SB.append(dict(band=b, mv_band=mb, n=len(g), classical_median=g.score_classical.median(),
                       llm_median=g.score_llm.median()))
    SB = pd.DataFrame(SB)
    order = [x[2] for x in MV_BANDS]
    SB["o"] = SB.mv_band.map(order.index)
    SB = SB.sort_values(["band", "o"]).drop(columns="o")
    SB.to_csv(out / "SCORE_BY_MV_BAND.csv", index=False)

    # 3. within competitive environments
    W = []
    w = within_cells(pop, ["competition", "season", "position_group"], ["score"])
    W.append(dict(sample="classical — population", cells="league × season × position (≥ 8)",
                  classical=w["score"], llm=np.nan, n_cells=w["n_cells"], n_obs=w["n_obs"]))
    for lab, keys in [("league × season × position (≥ 8)", ["competition", "season", "position_group"]),
                      ("league × position (≥ 8) — supplementary", ["competition", "position_group"])]:
        w = within_cells(core, keys, cols)
        W.append(dict(sample="both — eval core", cells=lab, classical=w["score_classical"], llm=w["score_llm"],
                      n_cells=w["n_cells"], n_obs=w["n_obs"]))
    W = pd.DataFrame(W)
    W.to_csv(out / "WITHIN_ENVIRONMENT.csv", index=False)

    # 4. across leagues and tiers (+ 8. positions, ages) — paired bootstrap, Holm per family
    A = []
    for fam, scope, g in [("all", "all", cv)] + [("band", b, cv[cv.band == b]) for b in BANDS] + \
                         [("position", p, cv[cv.position_group == p]) for p in POSITIONS] + \
                         [("age", a, cv[cv.age_band == a]) for a in ["<=21", "22-25", "26-29", "30+"]]:
        r = boot_rho(g, cols)
        r.update(family=fam, scope=scope)
        A.append(r)
    A = pd.DataFrame(A)
    A["p_holm"] = np.nan
    for f, g in A.groupby("family"):
        A.loc[g.index, "p_holm"] = holm(g.p_boot)
    A.to_csv(out / "ACROSS.csv", index=False)
    PT = pop.dropna(subset=["lmv", "score"]).groupby("tier").apply(
        lambda g: spearmanr(g.score, g.lmv).statistic).rename("classical_population_rho").reset_index()
    rho_pop = spearmanr(pop.dropna(subset=["lmv", "score"]).score, pop.dropna(subset=["lmv", "score"]).lmv).statistic

    # 5. same league, very different market value
    c5 = [dict(sample="classical — population", cells="league × season × position", ratio=4,
               **{"classical": (cc := concordance(pop, ["competition", "season", "position_group"], ["score"]))["score"],
                  "llm": np.nan, "n_pairs": cc["n_pairs"]})]
    cc = concordance(core, ["competition", "position_group"], cols)
    c5.append(dict(sample="both — eval core", cells="league × position (seasons pooled)", ratio=4,
                   classical=cc["score_classical"], llm=cc["score_llm"], n_pairs=cc["n_pairs"]))
    C5 = pd.DataFrame(c5)
    C5.to_csv(out / "CASE5_CONCORDANCE.csv", index=False)

    # 6 / 7. catalogues (eval core), within position and tier band
    sd_pos = {a: core.groupby("position_group")[c].std() for a, c in APPROACHES.items()}
    cat6, cat7 = [], []
    for (p, b), g in cv.groupby(["position_group", "band"]):
        g = g.reset_index(drop=True)
        iu = np.triu_indices(len(g), 1)
        mvv = g.mv.to_numpy()
        ratio = np.maximum(mvv[iu[0]], mvv[iu[1]]) / np.maximum(np.minimum(mvv[iu[0]], mvv[iu[1]]), 1)
        for a, c in APPROACHES.items():
            s = g[c].to_numpy()
            dz = np.abs(s[iu[0]] - s[iu[1]]) / sd_pos[a][p]
            sel6 = (dz <= 0.1) & (ratio >= 10)
            for t in np.argsort(-np.where(sel6, ratio, -1))[:25]:
                if not sel6[t]:
                    break
                i, j = iu[0][t], iu[1][t]
                cat6.append(dict(approach=a, position=p, band=b, mv_ratio=ratio[t], dz=dz[t], obs_i=g.obs[i],
                                 comp_i=g.competition[i], age_i=g.Age[i], mv_i=mvv[i], score_i=s[i],
                                 obs_j=g.obs[j], comp_j=g.competition[j], age_j=g.Age[j], mv_j=mvv[j], score_j=s[j]))
            sel7 = ratio <= 1.25
            for t in np.argsort(-np.where(sel7, dz, -1))[:25]:
                if not sel7[t]:
                    break
                i, j = iu[0][t], iu[1][t]
                cat7.append(dict(approach=a, position=p, band=b, dz=dz[t], mv_ratio=ratio[t], obs_i=g.obs[i],
                                 comp_i=g.competition[i], age_i=g.Age[i], mv_i=mvv[i], score_i=s[i],
                                 obs_j=g.obs[j], comp_j=g.competition[j], age_j=g.Age[j], mv_j=mvv[j], score_j=s[j]))
    C6 = pd.DataFrame(cat6).sort_values(["approach", "mv_ratio"], ascending=[True, False])
    C7 = pd.DataFrame(cat7).sort_values(["approach", "dz"], ascending=[True, False])
    C6.groupby("approach").head(25).to_csv(out / "CASE6_SIMILAR_SCORE_DIFFERENT_MV.csv", index=False)
    C7.groupby("approach").head(25).to_csv(out / "CASE7_SIMILAR_MV_DIFFERENT_SCORE.csv", index=False)

    # figures
    plt = plt_style()
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharex=True)
    for ax, (a, c) in zip(axes, APPROACHES.items()):
        for t in range(8, 0, -1):
            g = cv[cv.tier == t]
            ax.scatter(g.lmv, g[c], s=6, color=TIER_RAMP[t - 1], alpha=0.5, edgecolor="none")
        for t in range(1, 9):
            g = cv[cv.tier == t]
            bins = pd.qcut(g.lmv, 6, duplicates="drop")
            m = g.groupby(bins, observed=True).agg(x=("lmv", "mean"), y=(c, "mean"))
            ax.plot(m.x, m.y, color=TIER_RAMP[t - 1], lw=1.6, label=f"T{t}")
        ax.set_title(f"{a}")
        ax.set_xlabel("log10 market value (€, end of season)")
        ax.set_ylabel("score")
    axes[1].legend(ncol=2, fontsize=7, title="tier (binned means)")
    fig.suptitle(f"§9.3  Score vs market value — evaluation core, valued rows only "
                 f"(coverage {core.mv.notna().mean():.1%})", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_4_5_score_vs_mv.png")
    plt.close(fig)

    fig, axes = plt.subplots(1, 4, figsize=(12, 3.4), sharey=True)
    for ax, b in zip(axes, BANDS):
        g = core[core.band == b].dropna(subset=["mv_band", "score_classical"])
        pos = 0
        ticks = []
        for mb in order:
            h = g[g.mv_band == mb]
            if len(h) < 5:
                continue
            for k, (a, c) in enumerate(APPROACHES.items()):
                bp = ax.boxplot([h[c]], positions=[pos + k * 0.38], widths=0.32, patch_artist=True,
                                showfliers=False, medianprops=dict(color="white"))
                bp["boxes"][0].set_facecolor(COL[a])
                bp["boxes"][0].set_edgecolor(COL[a])
            ticks.append((pos + 0.19, mb))
            pos += 1
        ax.set_xticks([t[0] for t in ticks], [t[1] for t in ticks], rotation=40, fontsize=7)
        ax.set_title(f"{b} (cov. {core[core.band == b].mv.notna().mean():.0%})")
    axes[0].set_ylabel("score (blue classical, orange LLM)")
    fig.suptitle("§9.3  Score by market-value band within tier band", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "fig_4_5_score_by_mv_band.png")
    plt.close(fig)

    a0 = A.iloc[0]
    rep = header("Step 4.5 — relationship with market value (§9.3, strict protocol)", fz,
                 "Market value read only after both freezes; no result here feeds back into either index.")
    rep += [f"`mv_end_eur` only (never `mv_start_eur`). Coverage on the scoreable population: **{cov:.1%}** "
            f"(documented 77.6% — gate {'PASSED' if gate_ok else 'NOT MET, see coverage table'}). Every figure "
            "below is on valued rows only.", "",
            md(COV.round(3), index=True), "",
            "## 1. Market value across tiers (population, valued rows, €)", "", md(MVT.round(0), index=True), "",
            "Per-league medians: `MV_BY_LEAGUE.csv`.", "",
            "## 2. Score by market-value band (evaluation core, medians)", "", md(SB.round(1)), "",
            "## 3. Within competitive environments (Spearman score vs log mv, n-weighted mean over cells)", "",
            md(W.round(3)), "",
            "## 4. Across leagues and tiers, positions and ages (evaluation core; bootstrap 10,000; Holm within "
            f"family; LLM also attenuation-corrected with reliability {REL_LLM:.3f})", "",
            md(A[["family", "scope", "n", "rho_classical", "rho_classical_lo", "rho_classical_hi", "rho_llm",
                  "rho_llm_lo", "rho_llm_hi", "rho_llm_corrected", "diff_llm_minus_classical", "diff_lo", "diff_hi",
                  "p_holm"]].round(3)), "",
            f"Classical on the full population: Spearman {rho_pop:.3f} overall; by tier:", "",
            md(PT.round(3)), "",
            "## 5. Same environment, market values differing ≥ 4×: does the higher-valued player score higher?", "",
            md(C5.round(3)), "",
            "## 6–7. Catalogues", "",
            f"- Case 6 (score within 0.1 SD, same position and tier band, market value ≥ 10× apart): "
            f"{len(C6)} qualifying pairs; the 25 largest ratios per approach are in "
            "`CASE6_SIMILAR_SCORE_DIFFERENT_MV.csv`.",
            f"- Case 7 (market value within 25%, largest score gaps): `CASE7_SIMILAR_MV_DIFFERENT_SCORE.csv`.", "",
            "Figures: `fig_4_5_score_vs_mv.png`, `fig_4_5_score_by_mv_band.png`.", "",
            f"**Reading.** Overall on the evaluation core, Spearman with log market value is {a0.rho_classical:.3f} "
            f"(classical) and {a0.rho_llm:.3f} (LLM), difference {a0.diff_llm_minus_classical:+.3f} "
            f"[{a0.diff_lo:+.3f}, {a0.diff_hi:+.3f}]. A substantial but imperfect association is convergent "
            "validity; a near-perfect one would be a negative result. Disagreement cannot be adjudicated: market "
            "value reflects age, contract, nationality, league visibility and club wealth, and is not a "
            "professional-level measure."]
    (out / "STEP_4_5_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main(sys.argv[1])
