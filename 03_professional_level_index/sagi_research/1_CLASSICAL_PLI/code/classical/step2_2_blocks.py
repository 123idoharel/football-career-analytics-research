"""Step 2.2 — professional ability blocks (methodology §4.3; decisions D4-D9).

Inputs : PL_CLASSICAL_DEVELOPMENT_STEP/2.1/INDICATORS_T.parquet, 2.2/BLOCKS.csv
Outputs: PL_CLASSICAL_DEVELOPMENT_STEP/2.2/
    CAPS.csv                     per (position, metric): cap bounds, global reference mean/sd, median attempts
    STANDARDISATION_CELLS.parquet per (position, metric|block, competition, season): reference mean/sd, pooling
    BLOCK_SCORES.parquet         block scores (within + global), block coverage, for development + calibration
    CFA_FIT.csv, CFA_LOADINGS.csv, CFA_FACTOR_CORR.csv, EFA_LOADINGS.csv, BLOCK_CORRELATIONS.csv
    STEP_2_2_REPORT.md
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.metrics import adjusted_rand_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import data_access as D   # noqa: E402
import config as C        # noqa: E402

IN = D.DEV_ROOT / "2.1"
OUT = D.DEV_ROOT / "2.2"
REF_MIN = C.PCTL_REF_MINUTES      # 900
MIN_CELL = C.PCTL_MIN_CELL        # 20
POSITIONS = ["GK", "DEF", "MID", "FWD"]


def md(df, index=True, floatfmt=3):
    d = df.reset_index() if index else df
    f = lambda v: "" if (isinstance(v, float) and np.isnan(v)) else (f"{v:.{floatfmt}f}" if isinstance(v, float) else str(v))
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * len(d.columns)] +
                     ["| " + " | ".join(f(v) for v in r) + " |" for r in d.itertuples(index=False)])


# -------------------------------------------------------------------------------------------------
def cell_standardise(V, comp, season, ref, names, pos, kind):
    """z within (competition, season) using reference rows, pooled per the §6.5 rule (D7)."""
    gm = np.nanmean(V[ref], axis=0)
    gs = np.nanstd(V[ref], axis=0)
    Z = np.full_like(V, np.nan)
    params = []
    for c in np.unique(comp):
        rc = np.where(comp == c)[0]
        s_c = season[rc]
        refc = rc[ref[rc]]
        s_ref = season[refc]
        for t in np.unique(s_c):
            tgt = rc[s_c == t]
            r = refc[s_ref == t]
            lev = "cell"
            if len(r) < MIN_CELL:
                r, lev = refc[np.abs(s_ref - t) <= 1], "adjacent_seasons"
            if len(r) < MIN_CELL:
                r, lev = refc, "full_history"
            R = V[r]
            cnt = np.sum(~np.isnan(R), axis=0)
            with np.errstate(invalid="ignore", divide="ignore"):
                mu = np.where(cnt >= 1, np.nanmean(R, axis=0) if len(r) else gm, gm)
                sd = np.where(cnt >= 2, np.nanstd(R, axis=0) if len(r) else gs, gs)
            mu = np.where(np.isnan(mu), gm, mu)
            sd = np.where(np.isnan(sd) | (sd < 1e-6), gs, sd)
            Z[tgt] = (V[tgt] - mu) / sd
            for j, nm in enumerate(names):
                params.append((pos, kind, nm, c, int(t), lev, len(r), float(mu[j]), float(sd[j])))
    return Z, params


def global_standardise(V, ref):
    gm = np.nanmean(V[ref], axis=0)
    gs = np.nanstd(V[ref], axis=0)
    return (V - gm) / gs, gm, gs


# -------------------------------------------------------------------------------------------------
def nearest_pd_corr(R, eps=1e-4):
    w, v = np.linalg.eigh((R + R.T) / 2)
    R2 = (v * np.maximum(w, eps)) @ v.T
    d = np.sqrt(np.diag(R2))
    return R2 / np.outer(d, d), int((w < eps).sum())


def cfa(R, assign, N):
    """ML confirmatory factor analysis on a correlation matrix, simple structure, correlated factors."""
    p = len(assign)
    k = int(max(assign)) + 1
    counts = np.bincount(assign, minlength=k)
    single = counts[assign] == 1
    tri = np.tril_indices(k, -1)
    n_l = len(tri[0])
    free_psi = ~single

    def unpack(th):
        lam = th[:p]
        psi = np.full(p, 0.01)
        psi[free_psi] = np.exp(th[p:p + free_psi.sum()])
        L = np.eye(k)
        L[tri] = th[p + free_psi.sum():]
        L = L / np.linalg.norm(L, axis=1, keepdims=True)
        Phi = L @ L.T
        Lam = np.zeros((p, k))
        Lam[np.arange(p), assign] = lam
        return Lam, Phi, psi

    _, logdetR = np.linalg.slogdet(R)

    def F(th):
        Lam, Phi, psi = unpack(th)
        S = Lam @ Phi @ Lam.T + np.diag(psi)
        sign, logdet = np.linalg.slogdet(S)
        if sign <= 0:
            return 1e6
        return logdet + np.trace(np.linalg.solve(S, R)) - logdetR - p

    th0 = np.concatenate([np.full(p, 0.6), np.full(free_psi.sum(), np.log(0.64)), np.zeros(n_l)])
    res = minimize(F, th0, method="L-BFGS-B", options={"maxiter": 5000, "maxfun": 10 ** 6})
    Lam, Phi, psi = unpack(res.x)
    S = Lam @ Phi @ Lam.T + np.diag(psi)
    q = p + free_psi.sum() + n_l
    df = p * (p + 1) / 2 - q
    chi2 = (N - 1) * res.fun
    chi2_0 = (N - 1) * (-logdetR)
    df0 = p * (p - 1) / 2
    cfi = 1 - max(chi2 - df, 0) / max(chi2_0 - df0, chi2 - df, 1e-12)
    rmsea = np.sqrt(max((chi2 - df) / (df * (N - 1)), 0)) if df > 0 else np.nan
    iu = np.triu_indices(p)
    srmr = np.sqrt(np.mean((R - S)[iu] ** 2))
    std_load = Lam[np.arange(p), assign] / np.sqrt(np.diag(S))
    return dict(converged=bool(res.success), F=res.fun, chi2=chi2, df=df, CFI=cfi, RMSEA=rmsea, SRMR=srmr,
                loadings=std_load, Phi=Phi)


def efa_paf_varimax(R, nf, iters=200):
    h = 1 - 1 / np.diag(np.linalg.inv(R))
    for _ in range(iters):
        Rr = R.copy()
        np.fill_diagonal(Rr, h)
        w, v = np.linalg.eigh(Rr)
        idx = np.argsort(w)[::-1][:nf]
        L = v[:, idx] * np.sqrt(np.maximum(w[idx], 0))
        h_new = np.clip((L ** 2).sum(1), 0.005, 0.995)
        if np.max(np.abs(h_new - h)) < 1e-6:
            h = h_new
            break
        h = h_new
    # varimax
    p, k = L.shape
    Rot = np.eye(k)
    d = 0
    for _ in range(500):
        Lr = L @ Rot
        u, s, vt = np.linalg.svd(L.T @ (Lr ** 3 - Lr @ np.diag((Lr ** 2).sum(0)) / p))
        Rot = u @ vt
        if s.sum() < d * (1 + 1e-8):
            break
        d = s.sum()
    return L @ Rot


# -------------------------------------------------------------------------------------------------
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    T = pd.read_parquet(IN / "INDICATORS_T.parquet")
    blocks = pd.read_csv(OUT / "BLOCKS.csv")
    rep = ["# Step 2.2 — professional ability blocks", "",
           f"Rows: {len(T):,} (development {int((T.partition == 'development').sum()):,}, calibration "
           f"{int((T.partition == 'calibration').sum()):,}). All parameters fitted on development rows; "
           f"reference rows for standardisation and the factor check = development rows with ≥{REF_MIN} minutes.",
           "Decisions applied: D4 (cap), D3 (direction), D6 (GK team outcomes as descriptors), D7 (standardisation), "
           "D8 (within-block weights), D9 (factor check).", ""]

    caps_rows, cell_params, fit_rows, load_rows, phi_rows, efa_rows, bcorr_rows = [], [], [], [], [], [], []
    score_cols = {}
    meta = T[["pid", "season", "partition", "position_group", "competition", "tier", "Minutes played"]].copy()

    for pos in POSITIONS:
        rows = np.where(T.position_group.to_numpy() == pos)[0]
        sub = T.iloc[rows]
        dev = (sub.partition == "development").to_numpy()
        ref = dev & (sub["Minutes played"].to_numpy() >= REF_MIN)
        comp = sub.competition.to_numpy()
        season = sub.season.to_numpy()
        bl = blocks[(blocks.position_group == pos) & (blocks.block != "(descriptor)")].reset_index(drop=True)
        mets = bl.metric.tolist()
        V = np.column_stack([sub[f"T:{m}"].to_numpy(float) * d for m, d in zip(bl.metric, bl.direction)])

        # ---- D4 cap ------------------------------------------------------------------------------
        lo = np.nanpercentile(V[dev], 0.5, axis=0)
        hi = np.nanpercentile(V[dev], 99.5, axis=0)
        n_capped = (np.sum(V < lo, axis=0) + np.sum(V > hi, axis=0))
        V = np.clip(V, lo, hi)

        # ---- D7 standardisation -----------------------------------------------------------------
        Zw, prm = cell_standardise(V, comp, season, ref, mets, pos, "indicator")
        cell_params += prm
        Zg, gm, gs = global_standardise(V, ref)

        # ---- D8 within-block weights ------------------------------------------------------------
        W = np.ones_like(V)
        nmed = {}
        for j, m in enumerate(mets):
            col = f"N:{m}"
            if col in sub.columns and sub[col].notna().any():
                n = sub[col].to_numpy(float)
                med = np.nanmedian(n[dev & (n > 0)])
                nmed[m] = med
                W[:, j] = np.where(np.isnan(n) | (n <= 0), 0.0, np.minimum(1.0, n / med))
        W = np.where(np.isnan(Zw), 0.0, W)
        for j, m in enumerate(mets):
            caps_rows.append(dict(position_group=pos, metric=m, block=bl.block[j], direction=bl.direction[j],
                                  cap_low=lo[j], cap_high=hi[j], share_capped_rows=n_capped[j] / len(V),
                                  global_ref_mean=gm[j], global_ref_sd=gs[j],
                                  median_attempts_dev=nmed.get(m, np.nan)))

        bnames = list(dict.fromkeys(bl.block))
        Bw = np.full((len(V), len(bnames)), np.nan)
        Bg = np.full_like(Bw, np.nan)
        Wsum = np.zeros_like(Bw)
        for b_i, b in enumerate(bnames):
            j = np.where(bl.block.to_numpy() == b)[0]
            w = W[:, j]
            sw = w.sum(1)
            Wsum[:, b_i] = sw
            ok = sw >= 0.5
            with np.errstate(invalid="ignore", divide="ignore"):
                Bw[:, b_i] = np.where(ok, np.nansum(w * np.nan_to_num(Zw[:, j]), 1) / sw, np.nan)
                wg = np.where(np.isnan(Zg[:, j]), 0, w)
                swg = wg.sum(1)
                Bg[:, b_i] = np.where(swg >= 0.5, np.nansum(wg * np.nan_to_num(Zg[:, j]), 1) / swg, np.nan)
        Bw, prm = cell_standardise(Bw, comp, season, ref, bnames, pos, "block")
        cell_params += prm
        Bg, _, _ = global_standardise(Bg, ref)
        for b_i, b in enumerate(bnames):
            for kind, M in (("B_within", Bw), ("B_global", Bg), ("W", Wsum)):
                key = f"{kind}:{b}"
                if key not in score_cols:
                    score_cols[key] = np.full(len(T), np.nan, dtype="float32")
                score_cols[key][rows] = M[:, b_i]

        # ---- block correlations (development reference rows) -------------------------------------
        bc = pd.DataFrame(Bw[ref], columns=bnames).corr()
        for a in bnames:
            for b in bnames:
                bcorr_rows.append(dict(position_group=pos, block_a=a, block_b=b, r=bc.loc[a, b]))

        # ---- D9 factor check ---------------------------------------------------------------------
        Zr = pd.DataFrame(Zw[ref], columns=mets)
        R_raw = Zr.corr(min_periods=50).to_numpy()
        R_raw = np.where(np.isnan(R_raw), 0, R_raw)
        np.fill_diagonal(R_raw, 1)
        R, n_clip = nearest_pd_corr(R_raw)
        N = int(ref.sum())
        assign = np.array([bnames.index(b) for b in bl.block])
        res = cfa(R, assign, N)
        res1 = cfa(R, np.zeros(len(mets), dtype=int), N)
        for name, r_ in (("blocks", res), ("one_factor", res1)):
            fit_rows.append(dict(position_group=pos, model=name, n_indicators=len(mets),
                                 n_factors=len(bnames) if name == "blocks" else 1, N=N,
                                 converged=r_["converged"], chi2=r_["chi2"], df=r_["df"], CFI=r_["CFI"],
                                 RMSEA=r_["RMSEA"], SRMR=r_["SRMR"], eigen_clipped=n_clip))
        for j, m in enumerate(mets):
            load_rows.append(dict(position_group=pos, block=bl.block[j], metric=m,
                                  loading_blocks=res["loadings"][j], loading_one_factor=res1["loadings"][j]))
        for a_i, a in enumerate(bnames):
            for b_i, b in enumerate(bnames):
                if a_i < b_i:
                    phi_rows.append(dict(position_group=pos, factor_a=a, factor_b=b, phi=res["Phi"][a_i, b_i]))
        eig = np.sort(np.linalg.eigvalsh(R))[::-1]
        mp_edge = (1 + np.sqrt(len(mets) / N)) ** 2
        Le = efa_paf_varimax(R, len(bnames))
        efa_assign = np.abs(Le).argmax(1)
        ari = adjusted_rand_score(assign, efa_assign)
        for j, m in enumerate(mets):
            efa_rows.append(dict(position_group=pos, block=bl.block[j], metric=m, efa_factor=int(efa_assign[j]),
                                 max_abs_loading=float(np.abs(Le[j]).max()),
                                 **{f"F{f}": float(Le[j, f]) for f in range(len(bnames))}))
        fit_rows[-2]["ARI_efa_vs_blocks"] = ari
        fit_rows[-2]["kaiser_factors"] = int((eig > 1).sum())
        fit_rows[-2]["parallel_factors"] = int((eig > mp_edge).sum())
        fit_rows[-2]["first_eigen_share"] = float(eig[0] / len(mets))
        print(f"{pos}: CFA blocks CFI {res['CFI']:.3f} RMSEA {res['RMSEA']:.3f} SRMR {res['SRMR']:.3f} | "
              f"1-factor CFI {res1['CFI']:.3f} | ARI {ari:.2f}", flush=True)

    # ---- write ---------------------------------------------------------------------------------------
    caps = pd.DataFrame(caps_rows)
    caps.to_csv(OUT / "CAPS.csv", index=False)
    cp = pd.DataFrame(cell_params, columns=["position_group", "kind", "name", "competition", "season",
                                            "pooling", "ref_n", "mean", "sd"])
    cp.to_parquet(OUT / "STANDARDISATION_CELLS.parquet", index=False)
    scores = pd.concat([meta.reset_index(drop=True), pd.DataFrame(score_cols)], axis=1)
    scores.to_parquet(OUT / "BLOCK_SCORES.parquet", index=False)
    fit = pd.DataFrame(fit_rows)
    fit.to_csv(OUT / "CFA_FIT.csv", index=False)
    loads = pd.DataFrame(load_rows)
    loads.to_csv(OUT / "CFA_LOADINGS.csv", index=False)
    phi = pd.DataFrame(phi_rows)
    phi.to_csv(OUT / "CFA_FACTOR_CORR.csv", index=False)
    pd.DataFrame(efa_rows).to_csv(OUT / "EFA_LOADINGS.csv", index=False)
    bcorr = pd.DataFrame(bcorr_rows)
    bcorr.to_csv(OUT / "BLOCK_CORRELATIONS.csv", index=False)

    # ---- report --------------------------------------------------------------------------------------
    rep += ["## 1. Indicators and cap (D4)", "",
            md(caps.groupby("position_group").agg(level_indicators=("metric", "size"),
                                                  mean_share_capped=("share_capped_rows", "mean"),
                                                  max_share_capped=("share_capped_rows", "max"))), "",
            "## 2. Standardisation pooling (D7), indicator level", "",
            md(cp[cp.kind == "indicator"].drop_duplicates(["position_group", "competition", "season"])
               .groupby(["position_group", "pooling"]).size().unstack(fill_value=0)), "",
            "## 3. Block coverage — share of rows with a block score", ""]
    cov = []
    for pos in POSITIONS:
        s = scores[scores.position_group == pos]
        for c in [c for c in scores.columns if c.startswith("B_within:")]:
            if s[c].notna().any():
                cov.append(dict(position_group=pos, block=c.split(":", 1)[1], coverage=s[c].notna().mean(),
                                mean_weight=s[c.replace("B_within", "W")].mean()))
    rep += [md(pd.DataFrame(cov), index=False), "",
            "## 4. Confirmatory factor analysis (D9) — a check, not a source", "",
            md(fit[["position_group", "model", "n_indicators", "n_factors", "N", "converged", "CFI", "RMSEA", "SRMR"]],
               index=False), "",
            "Conventional guides: CFI ≥ 0.90 (≥ 0.95 good), RMSEA ≤ 0.08 (≤ 0.06 good), SRMR ≤ 0.08. "
            "χ² is not interpreted at these sample sizes.", "",
            "### Indicators with standardised loading < 0.30 on their own block", ""]
    weak = loads[loads.loading_blocks.abs() < 0.30]
    rep += [md(weak[["position_group", "block", "metric", "loading_blocks"]], index=False) if len(weak) else "None.", "",
            "### Block pairs with factor correlation > 0.90 (blocks may not be distinct)", ""]
    hp = phi[phi.phi.abs() > 0.90]
    rep += [md(hp, index=False) if len(hp) else "None.", "",
            "## 5. Exploratory comparison", "",
            md(fit[fit.model == "blocks"][["position_group", "n_factors", "kaiser_factors", "parallel_factors",
                                           "first_eigen_share", "ARI_efa_vs_blocks"]], index=False), "",
            "ARI = adjusted Rand index between each indicator's strongest EFA factor and its block "
            "(1 = identical grouping, 0 = chance).", "",
            "## 6. Block score correlations (within-standardised, development reference rows)", ""]
    for pos in POSITIONS:
        m = bcorr[bcorr.position_group == pos].pivot(index="block_a", columns="block_b", values="r")
        rep += [f"**{pos}**", "", md(m.round(2)), ""]
    (OUT / "STEP_2_2_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
