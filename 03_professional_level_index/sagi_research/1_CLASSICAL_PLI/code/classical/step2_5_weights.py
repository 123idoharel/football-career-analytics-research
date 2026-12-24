"""Step 2.5 — aggregation and weighting (§4.6; D14), and configuration selection (§2.7 a; D15).

All 5 context alternatives x 5 weighting schemes are built; selection metrics on dev-holdout only.
Outputs (PL_CLASSICAL_DEVELOPMENT_STEP/2.5/):
  WEIGHTS.csv, CONFIG_METRICS.csv, PERTURBATION.csv, SELECTED.json, STEP_2_5_REPORT.md
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.neighbors import NearestNeighbors

from common import ROOT, POSITIONS, blocks_of, md
from composite import CONTEXTS, SCHEMES, scheme_weights, context_lookup, build_composite

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config as C  # noqa: E402

OUT = ROOT / "2.5"
SIMPLER = {c: i for i, c in enumerate(CONTEXTS)}


def pairs_of(df, lat):
    d = df[["pid", "season", "position_group", "competition", "tier", "age_band", "split"]].copy()
    d["lat"] = lat
    b = d.copy()
    b["season"] -= 1
    p = d.merge(b, on=["pid", "season", "position_group"], suffixes=("_A", "_B"))
    p["delta"] = p.lat_B - p.lat_A
    p["mover"] = p.competition_A != p.competition_B
    p["dir"] = np.sign(p.tier_A - p.tier_B)
    return p


def metrics(df, lat, nbr, core):
    p = pairs_of(df, lat)
    fit = p[(p.split_A == "dev-fit") & ~p.mover]
    exp = fit.groupby(["position_group", "age_band_A"]).delta.mean()
    ho = p[p.split_A == "dev-holdout"].copy()
    ho["resid"] = ho.delta - pd.MultiIndex.from_frame(ho[["position_group", "age_band_A"]]).map(exp).to_numpy(float)
    mv = ho[ho.mover]
    st = ho[~ho.mover]
    pers = []
    for pos in POSITIONS:
        g = st[st.position_group == pos].dropna(subset=["lat_A", "lat_B"])
        pers.append((spearmanr(g.lat_A, g.lat_B).statistic, len(g)))
    persistence = sum(r * n for r, n in pers) / sum(n for _, n in pers)
    h = df.assign(lat=lat)[df.split == "dev-holdout"]
    cell = h.groupby(["competition", "season", "position_group"]).lat
    sizes = cell.transform("size")
    floor = float(h[sizes >= 5].groupby(["competition", "season", "position_group"]).lat.std().median())
    # §9.4 (reported, not maximised): within-cell Spearman with the raw core-indicator composite
    hh = h.assign(core=core.reindex(h.index))[sizes >= 5]
    sp94 = hh.groupby(["competition", "season", "position_group"]).apply(
        lambda g: spearmanr(g.lat, g.core).statistic if g.core.notna().sum() >= 5 else np.nan).median()
    # §9.1(b) (reported): mean |difference| to 10 nearest raw-profile neighbours, in units of the SD
    i, j = nbr
    sd = np.nanstd(lat[i])
    nb = float(np.nanmean(np.abs(lat[i] - lat[j])) / sd)
    return dict(mover_mse=float(np.nanmean(mv.resid ** 2)), mover_bias_up=float(mv[mv.dir > 0].resid.mean()),
                mover_bias_down=float(mv[mv.dir < 0].resid.mean()), n_movers=len(mv),
                stayer_persistence=float(persistence), within_cell_sd=floor, spearman_core_9_4=float(sp94),
                neighbour_gap_9_1b=nb)


def neighbour_graph(df):
    T = pd.read_parquet(ROOT / "2.1" / "INDICATORS_T.parquet")
    T = T.set_index(["pid", "season"]).reindex(pd.MultiIndex.from_frame(df[["pid", "season"]]))
    blocks = pd.read_csv(ROOT / "2.2" / "BLOCKS.csv")
    tierband = (df.tier.to_numpy() + 1) // 2
    I, J = [], []
    for pos in POSITIONS:
        mets = blocks[(blocks.position_group == pos) & (blocks.block != "(descriptor)")].metric
        X = T[[f"T:{m}" for m in mets]].to_numpy(float)
        dv = (df.split == "dev-fit").to_numpy() & (df.position_group == pos).to_numpy()
        mu, sd = np.nanmean(X[dv], 0), np.nanstd(X[dv], 0)
        X = np.nan_to_num((X - mu) / sd)
        h = (df.split == "dev-holdout").to_numpy() & (df.position_group == pos).to_numpy()
        keys = pd.DataFrame(dict(t=tierband, e=df.exposure.to_numpy(), a=df.age_band.to_numpy()))
        for _, g in keys[h].groupby(["t", "e", "a"]):
            idx = g.index.to_numpy()
            if len(idx) < 12:
                continue
            nn = NearestNeighbors(n_neighbors=11).fit(X[idx])
            _, nb = nn.kneighbors(X[idx])
            I.append(np.repeat(idx, 10))
            J.append(idx[nb[:, 1:]].ravel())
    return np.concatenate(I), np.concatenate(J)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(ROOT / "2.3" / "SHRUNK_BLOCKS.parquet")
    bs = pd.read_parquet(ROOT / "2.2" / "BLOCK_SCORES.parquet")
    ref = bs[(df.split == "dev-fit").to_numpy() & (bs["Minutes played"] >= 900).to_numpy()]
    W = scheme_weights(ref)
    W.to_csv(OUT / "WEIGHTS.csv", index=False)

    pct = pd.read_parquet(C.DATA / "PERCENTILES.parquet")
    pct = pct.set_index(["pid", "season"]).reindex(pd.MultiIndex.from_frame(df[["pid", "season"]]))
    core = pd.Series(np.nan, index=df.index)
    for pos in POSITIONS:
        m = (df.position_group == pos).to_numpy()
        cols = [f"{c} [pctl]" for c in C.CORE_INDICATORS[pos]]
        core[m] = np.nanmean(pct[cols].to_numpy(float)[m], 1)
    print("building neighbour graph ...", flush=True)
    nbr = neighbour_graph(df)

    rows, lat_cache = [], {}
    for ctx in CONTEXTS:
        lk = context_lookup(df, ctx)
        for sc in SCHEMES:
            lat, se = build_composite(df, W, ctx, sc, lk)
            lat_cache[(ctx, sc)] = (lat, lk)
            r = dict(context=ctx, scheme=sc, **metrics(df, lat, nbr, core))
            rows.append(r)
            print(f"{ctx} {sc:18s} moverMSE={r['mover_mse']:.4f} persist={r['stayer_persistence']:.3f} "
                  f"cellSD={r['within_cell_sd']:.3f} sp94={r['spearman_core_9_4']:.3f} nb={r['neighbour_gap_9_1b']:.3f}",
                  flush=True)
    M = pd.DataFrame(rows)
    M.to_csv(OUT / "CONFIG_METRICS.csv", index=False)

    # ---- D15 selection ----------------------------------------------------------------------------
    w3 = M[M.scheme == "W3_prior_corr_adj"].copy()
    best = w3.mover_mse.min()
    tied = w3[w3.mover_mse <= best * 1.02].copy()
    ctx_sel = tied.sort_values("context", key=lambda s: s.map(SIMPLER)).iloc[0].context
    cand = M[(M.context == ctx_sel) & (M.within_cell_sd >= 0.25)]
    top = cand.sort_values("stayer_persistence", ascending=False).iloc[0]
    w3p = cand[cand.scheme == "W3_prior_corr_adj"]
    if len(w3p) and top.stayer_persistence - w3p.stayer_persistence.iloc[0] <= 0.01:
        sch_sel, why = "W3_prior_corr_adj", "W3 within 0.01 of the best persistence (pre-registered default)"
    else:
        sch_sel, why = top.scheme, "highest holdout stayer persistence among schemes passing the §9.4 floor"
    sel = dict(context=ctx_sel, scheme=sch_sel, context_rule=f"lowest W3 mover MSE (ties within 2% -> simpler); "
               f"best {best:.4f}; tied set {sorted(tied.context.tolist())}", scheme_rule=why,
               context_by_position={"GK": "C1"},
               context_by_position_rule="D17 (post-freeze correction, 2026-12-23): goalkeeper league offsets rest on too "
                                        "few league changers; tier offsets used instead")
    (OUT / "SELECTED.json").write_text(json.dumps(sel, indent=2), encoding="utf-8")
    print("SELECTED:", sel, flush=True)

    # ---- perturbation under the selected context ------------------------------------------------------
    rng = np.random.default_rng(C.SEED)
    lk = lat_cache[(ctx_sel, SCHEMES[0])][1]
    h = (df.split == "dev-holdout").to_numpy()
    pert = []
    for pos in POSITIONS:
        bl = blocks_of(pos)
        rows_ = lk[(pos, bl[0])][0]
        keep = h[rows_]
        A = np.column_stack([df[f"S:{b}"].to_numpy(float)[rows_] + lk[(pos, b)][1] for b in bl])[keep]
        tiers = df.tier.to_numpy()[rows_][keep]
        ok = ~np.isnan(A)
        A0 = np.nan_to_num(A)
        for sc in SCHEMES:
            w = W[(W.position_group == pos) & (W.scheme == sc)].set_index("block").weight.reindex(bl).to_numpy()
            base = (A0 @ w) / (ok @ w)
            sd = np.nanstd(base)
            tm0 = pd.Series(base).groupby(tiers).mean()
            rs, shifts = [], []
            for _ in range(500):
                wp = rng.dirichlet(50 * w)
                v = (A0 @ wp) / (ok @ wp)
                rs.append(spearmanr(base, v, nan_policy="omit").statistic)
                shifts.append(float(np.max(np.abs(pd.Series(v).groupby(tiers).mean() - tm0)) / sd))
            pert.append(dict(context=ctx_sel, position_group=pos, scheme=sc, median_spearman=float(np.median(rs)),
                             p05_spearman=float(np.percentile(rs, 5)), median_max_tier_shift_sd=float(np.median(shifts)),
                             p95_max_tier_shift_sd=float(np.percentile(shifts, 95))))
    P = pd.DataFrame(pert)
    P.to_csv(OUT / "PERTURBATION.csv", index=False)

    rep = ["# Step 2.5 — aggregation, weighting and configuration selection (D14, D15)", "",
           "All metrics on dev-holdout players (never evaluation, never market value).", "",
           "- **mover_mse**: mean squared change of the composite for players who change league, after removing the "
           "dev-fit stayers' expected change for their age band — lower = scores more consistent across environments.",
           "- **stayer_persistence**: Spearman of the composite between adjacent seasons in the same league.",
           "- **within_cell_sd**: median SD of the composite within (league, season, position) — §9.4 floor 0.25.",
           "- **spearman_core_9_4**, **neighbour_gap_9_1b**: reported, not maximised.", "",
           "## Weights", "", md(W.pivot_table(index=["position_group", "block"], columns="scheme", values="weight").round(3)), "",
           "## All configurations", "", md(M.round(4), index=False), "",
           "## Selection", "", f"- Context: **{ctx_sel}** — {sel['context_rule']}",
           f"- Scheme: **{sch_sel}** — {why}", "",
           "## Perturbation (selected context; 500 Dirichlet draws, concentration 50·w)", "",
           md(P.round(3), index=False)]
    (OUT / "STEP_2_5_REPORT.md").write_text("\n".join(rep), encoding="utf-8")


if __name__ == "__main__":
    main()
