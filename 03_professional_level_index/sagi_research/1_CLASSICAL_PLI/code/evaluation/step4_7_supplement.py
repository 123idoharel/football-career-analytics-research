"""Step 4.7 — supplementary results asked for by PLI_FLAWS_REGISTER.md (decision E17). Post-hoc, descriptive.

Headline results with and without goalkeepers, tier eta2 by LLM configuration, recognition, award counts, like-for-like
weighting, and descriptives of the researcher's reference ratings. Output: 4.7/STEP_4_7_REPORT.md + SUPPLEMENT.json
"""
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from common import (APPROACHES, B, C, LLM_DIR, POSITIONS, RNG_SEED, ROOT, core_composite, header, load_classical, load_eval,
                    outdir, verify_freezes, wmean)


def eta2(x, g, w=None):
    d = pd.DataFrame(dict(x=np.asarray(x, float), g=np.asarray(g), w=1.0 if w is None else np.asarray(w, float))).dropna()
    m = np.average(d.x, weights=d.w)
    gm = d.assign(xw=d.x * d.w).groupby("g")[["xw", "w"]].sum()
    return float((gm.w * (gm.xw / gm.w - m) ** 2).sum() / (d.w * (d.x - m) ** 2).sum())


def boot_rho(d, b=B):
    """Spearman with player-clustered bootstrap CI (ranks fixed on the full frame, Pearson of ranks per replicate)."""
    d = d.dropna(subset=["score_classical", "score_llm"])
    x, y = d.score_classical.rank().to_numpy(), d.score_llm.rank().to_numpy()
    code, _ = pd.factorize(d.pid)
    n = code.max() + 1
    S = np.column_stack([np.bincount(code, v, n) for v in (np.ones(len(d)), x, y, x * x, y * y, x * y)])
    rng, reps = np.random.default_rng(RNG_SEED + 7), []
    for _ in range(b // 500):
        s, sx, sy, xx, yy, xy = (rng.multinomial(n, np.full(n, 1 / n), size=500) @ S).T
        reps.append((xy - sx * sy / s) / np.sqrt((xx - sx ** 2 / s) * (yy - sy ** 2 / s)))
    return [float(spearmanr(x, y).statistic)] + [float(v) for v in np.percentile(np.concatenate(reps), [2.5, 97.5])]


def main():
    fz = verify_freezes()
    out = outdir("4.7")
    d = load_eval()
    core = d[d.component == "core"].copy()
    core["comp"] = core_composite(core)
    mv = pd.read_parquet(ROOT / "4.5" / "MV_END_EUR.parquet")
    core = core.merge(mv, on=["pid", "season"], how="left")
    core["lmv"] = np.log10(core.mv_end_eur.where(core.mv_end_eur > 0))
    R = {}
    for name, a, c in (("all", d, core), ("without_GK", d[d.position_group != "GK"], core[core.position_group != "GK"]),
                       ("GK_only", d[d.position_group == "GK"], core[core.position_group == "GK"])):
        r = dict(n_all=int(a.score_classical.notna().sum()), n_core=len(c), agreement_all=boot_rho(a), agreement_core=boot_rho(c))
        for k, col in APPROACHES.items():
            w = c.weight.to_numpy(float)
            m = wmean(c[col], w)
            r[f"mean_w_{k}"] = m
            r[f"sd_w_{k}"] = float(np.sqrt(wmean((c[col] - m) ** 2, w)))
            r[f"mean_unw_{k}"], r[f"sd_unw_{k}"] = float(a[col].mean()), float(a[col].std())
            r[f"eta2_tier_w_{k}"] = eta2(c[col], c.tier, w)
            g = [(spearmanr(x[col], x.comp).statistic, len(x)) for _, x in
                 c.dropna(subset=["comp", "score_classical"]).groupby(["tier", "position_group"])]
            r[f"within_cell_rho_{k}"] = float(np.average([q[0] for q in g], weights=[q[1] for q in g]))
            v = c.dropna(subset=["lmv", "score_classical"])
            r[f"mv_rho_{k}"] = float(spearmanr(v[col], v.lmv).statistic)
        R[name] = r
    # LLM configurations on the 1,200 configuration-development observations
    dev = pd.read_parquet(C.DATA / "DEV_SAMPLES.parquet").query("set == 'configuration_development'")
    dev = dev.assign(obs=dev.pid + "_" + dev.season.astype(int).astype(str)).merge(
        load_classical(("pid", "season", "score")), on=["pid", "season"], how="left").set_index("obs")
    cf = lambda p: pd.read_csv(p, encoding="utf-8-sig").groupby(["config", "obs"]).score.mean().unstack(0)
    new, old = cf(LLM_DIR / "3.4/CONFIG_SCORES.csv"), cf(LLM_DIR / "_v1_archive_claude_refs/3.4/CONFIG_SCORES.csv")
    j = dev.join(new).join(old[["E1"]].rename(columns={"E1": "E1_version1"}))
    R["eta2_tier_by_configuration"] = {k: eta2(j[k], j.tier) for k in ("baseline", "E1", "E1_version1", "E2")}
    R["eta2_tier_by_configuration"]["classical_same_rows"] = eta2(j.score, j.tier)
    # recognition
    res = d.score_llm - d.groupby(["position_group", "tier"]).score_llm.transform("mean")
    bel, cor = d.llm_believes_recognises.astype(bool), d.llm_recognition_correct.fillna(False).astype(bool)
    R["recognition"] = dict(believes=float(bel.mean()), believes_n=int(bel.sum()), believes_t1=float(bel[d.tier == 1].mean()),
                            correct=float(cor.mean()), correct_n=int(cor.sum()), correct_t1=float(cor[d.tier == 1].mean()),
                            resid_believed=float(res[bel].mean()), resid_correct=float(res[cor].mean()),
                            rho_with_without_believed=[float(spearmanr(d.score_llm, d.score_classical, nan_policy="omit").statistic),
                                                       float(spearmanr(d[~bel].score_llm, d[~bel].score_classical, nan_policy="omit").statistic)])
    # goalkeepers on the full population
    P = load_classical(("pid", "season", "competition", "tier", "position_group", "score"))
    g = P[P.position_group == "GK"]
    lm = g.groupby("competition").score.mean().sort_values()
    R["gk_population"] = dict(eta2_competition=eta2(g.score, g.competition), eta2_tier=eta2(g.score, g.tier), uzbek=float(lm["Uzbek Super League"]),
                              min_league=[lm.index[0], float(lm.iloc[0])], max_league=[lm.index[-1], float(lm.iloc[-1])],
                              tier_means=g.groupby("tier").score.mean().round(1).tolist(), n_ge90=int((g.score >= 90).sum()))
    # reference ratings
    q = pd.read_csv(LLM_DIR / "3.1/RATING_R1_NORMALIZED.csv", encoding="utf-8-sig").merge(
        pd.read_csv(LLM_DIR / "3.1/SELECTED_PROFILES.csv", encoding="utf-8-sig")[["ref_code", "slot"]], on="ref_code")

    def r2(cols):
        y = q.score_normalized.to_numpy(float)
        X = np.column_stack([np.ones(len(q))] + [pd.get_dummies(q[c], drop_first=True).to_numpy(float) for c in cols])
        return float(1 - ((y - X @ np.linalg.lstsq(X, y, rcond=None)[0]) ** 2).sum() / ((y - y.mean()) ** 2).sum())
    R["reference_ratings"] = dict(n=len(q), r2_tier=r2(["tier"]), r2_slot=r2(["slot"]), r2_tier_slot=r2(["tier", "slot"]))
    # share of scores at the commonest single values, by tier (shape of the LLM distribution)
    p1 = pd.concat([core.score_pass1, core.score_pass2])
    R["llm_shape"] = dict(top_single_pass_values=(p1.value_counts(normalize=True).head(6).round(3)).to_dict(),
                          share_35_50=float(core.score_llm.between(35, 50).mean()), iqr_unw=[float(x) for x in core.score_llm.quantile([.25, .75])],
                          hist_by_tier={int(t): np.histogram(x.score_llm, bins=range(20, 75, 3))[0].tolist() for t, x in core.groupby("tier")})
    # awards
    aw = pd.read_csv(ROOT / "4.6" / "AWARD_ROWS.csv", encoding="utf-8-sig")
    R["award_columns"] = list(aw.columns)
    (out / "SUPPLEMENT.json").write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    rep = header("Step 4.7 — supplementary results (E17, post-hoc)", fz) + [
        "Headline results with and without goalkeepers, tier reliance by configuration, recognition, goalkeeper scores by league "
        "and reference-rating descriptives. `agreement` = Spearman between indices [95% CI, 10,000 player-clustered resamples]; "
        "suffix `_w` = weighted core, `_unw` = unweighted full sample.", "", "```json", json.dumps(R, indent=1, ensure_ascii=False), "```"]
    (out / "STEP_4_7_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print(json.dumps(R, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
