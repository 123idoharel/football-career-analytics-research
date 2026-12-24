"""Step 2.4 — competitive-context adjustment (methodology §4.4; decision D13).

First-difference model on dev-fit adjacent-season pairs (player ability cancels):
    z_B - z_A = delta_A - delta_B + age_band(A) + b*dlog(minutes) + g*z_A + e,   weights 1/(nu(m_A)+nu(m_B))
Outputs (PL_CLASSICAL_DEVELOPMENT_STEP/2.4/):
  CONTEXT_EFFECTS.csv   per (position, block, competition, period): C1, C2, C3 (+se), C4 (+se), composition
  CONTEXT_DIAGNOSTICS.csv  up vs down, raw vs conditioned, composition share, per (position, block)
  STEP_2_4_REPORT.md
"""
import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from common import ROOT, POSITIONS, blocks_of, load_scores, adjacent_pairs, md
import data_access as D

OUT = ROOT / "2.4"
LAM_ETA = 50.0
LAM_DELTA = 1e-2
PERIODS = ["P1", "P2", "P3"]


def solve(X, y, w, penalty):
    Xw = X.multiply(w[:, None]).tocsr() if sp.issparse(X) else X * w[:, None]
    A = (X.T @ Xw)
    A = A.toarray() if sp.issparse(A) else A
    A = A + np.diag(penalty)
    rhs = X.T @ (w * y)
    beta = np.linalg.solve(A, rhs)
    resid = y - X @ beta
    s2 = float(np.sum(w * resid ** 2) / max(len(y) - X.shape[1], 1))
    cov = s2 * np.linalg.inv(A)
    return beta, np.sqrt(np.clip(np.diag(cov), 0, None)), cov


def centred_se(G, a, cov):
    """SE of centred effects (G·beta − a'G·beta). Only contrasts are identified by the first-difference
    design, so the common-shift direction (pinned only by the tiny ridge) must be removed from the variance."""
    H = G - np.outer(np.ones(G.shape[0]), a @ G)
    return np.sqrt(np.clip(np.einsum("ij,jk,ik->i", H, cov[:G.shape[1], :G.shape[1]], H), 0, None))


def design(p, leagues, mode, covariates=True):
    """mode 'league_period' (C3) or 'tier' (C1). Returns X, penalty, index maps."""
    n = len(p)
    rows, cols, vals = [], [], []
    col = 0
    if mode == "league_period":
        li = {c: i for i, c in enumerate(leagues)}
        nL = len(leagues)
        for side, sgn in (("A", 1.0), ("B", -1.0)):
            ci = p[f"competition_{side}"].map(li).to_numpy()
            pi = p[f"period_{side}"].map({q: j for j, q in enumerate(PERIODS)}).to_numpy()
            rows += [np.arange(n), np.arange(n)]
            cols += [ci, nL + ci * 3 + pi]
            vals += [np.full(n, sgn), np.full(n, sgn)]
        k_ctx = nL + nL * 3
        penalty = np.r_[np.full(nL, LAM_DELTA), np.full(nL * 3, LAM_ETA)]
    else:
        for side, sgn in (("A", 1.0), ("B", -1.0)):
            ti = p[f"tier_{side}"].to_numpy().astype(int) - 1
            rows.append(np.arange(n))
            cols.append(ti)
            vals.append(np.full(n, sgn))
        k_ctx = 8
        penalty = np.full(8, LAM_DELTA)
    Xc = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, k_ctx))
    cov = [np.ones(n)]
    names = ["intercept"]
    if covariates:
        for a in ["<=21", "26-29", "30+", "unknown"]:
            cov.append((p.age_band_A == a).to_numpy(float))
            names.append(f"age_{a}")
        cov.append(np.log(p["Minutes played_B"].to_numpy(float)) - np.log(p["Minutes played_A"].to_numpy(float)))
        names.append("dlog_minutes")
        cov.append(p.z_A.to_numpy(float))
        names.append("z_A")
    Xv = sp.csr_matrix(np.column_stack(cov))
    X = sp.hstack([Xc, Xv]).tocsr()
    penalty = np.r_[penalty, np.zeros(len(names))]
    return X, penalty, k_ctx, names


def league_period_effects(beta, leagues):
    nL = len(leagues)
    d = beta[:nL]
    eta = beta[nL:nL * 4].reshape(nL, 3)
    return {(c, q): d[i] + eta[i, j] for i, c in enumerate(leagues) for j, q in enumerate(PERIODS)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = load_scores()
    rel = pd.read_csv(ROOT / "2.3" / "RELIABILITY.csv").set_index(["position_group", "block"])
    leagues = sorted(s.competition.unique())
    tier_of = s.drop_duplicates("competition").set_index("competition").tier

    # league-period descriptors (C2) and composition (§4.4.2), development + calibration rows
    pop = D.load(("development", "calibration"),
                 columns=["pid", "season", "competition", "position_group", "scoreable", "Minutes played", "Age",
                          "Goals per 90", "Passes per 90", "Accurate passes, %", "Duels per 90",
                          "Aerial duels per 90"])
    pop["period"] = np.select([pop.season <= 2018, pop.season <= 2021], ["P1", "P2"], "P3")
    desc = pop.groupby(["competition", "period"]).agg(
        goals90=("Goals per 90", "mean"), passes90=("Passes per 90", "mean"), passacc=("Accurate passes, %", "mean"),
        duels90=("Duels per 90", "mean"), aerial90=("Aerial duels per 90", "mean"), mean_age=("Age", "mean"),
        share_u21=("Age", lambda a: (a <= 21).mean()), mean_minutes=("Minutes played", "mean"))
    comp_pos = pop.groupby(["position_group", "competition", "period"]).agg(
        comp_mean_age=("Age", "mean"), comp_mean_minutes=("Minutes played", "mean"),
        comp_share_u21=("Age", lambda a: (a <= 21).mean()), n_rows=("pid", "size"))

    eff_rows, diag_rows = [], []
    for pos in POSITIONS:
        base = adjacent_pairs(s[s.split == "dev-fit"], pos)
        base["mover"] = base.competition_A != base.competition_B
        base["dir"] = np.sign(base.tier_A - base.tier_B)        # +1 = up (to a lower tier number)
        dev_rows = s[(s.split == "dev-fit") & (s.position_group == pos)]
        for b in blocks_of(pos):
            r = rel.loc[(pos, b)]
            nu = lambda m: r.sigma2_true * (1 / (m / (m + r.k)) - 1)
            c = f"B_within:{b}"
            p = base.dropna(subset=[f"{c}_A", f"{c}_B"]).copy()
            p["z_A"] = p[f"{c}_A"]
            y = (p[f"{c}_B"] - p[f"{c}_A"]).to_numpy(float)
            w = 1 / (nu(p["Minutes played_A"].to_numpy(float)) + nu(p["Minutes played_B"].to_numpy(float)))

            fits = {}
            for name, subset, covs in (("cond", np.ones(len(p), bool), True),
                                       ("raw", np.ones(len(p), bool), False),
                                       ("up", (~p.mover | (p.dir > 0)).to_numpy(), True),
                                       ("down", (~p.mover | (p.dir < 0)).to_numpy(), True)):
                X, pen, k_ctx, names = design(p[subset], leagues, "league_period", covs)
                beta, se, cov = solve(X, y[subset], w[subset], pen)
                fits[name] = (league_period_effects(beta, leagues), beta, se, cov)
            # C1 tier offsets
            X1, pen1, _, _ = design(p, leagues, "tier", True)
            b1, _, cov1 = solve(X1, y, w, pen1)

            # centred standard errors, centring weights = dev-fit player-season shares
            nL = len(leagues)
            cnt_lp = dev_rows.groupby(["competition", "period"]).size()
            a3 = np.array([cnt_lp.get((cc, pp), 0) for cc in leagues for pp in PERIODS], float)
            a3 /= a3.sum()
            G3 = np.zeros((nL * 3, nL * 4))
            for i in range(nL):
                for j in range(3):
                    G3[i * 3 + j, i] = 1.0
                    G3[i * 3 + j, nL + i * 3 + j] = 1.0
            se3 = centred_se(G3, a3, fits["cond"][3])
            cnt_t = dev_rows.groupby("tier").size()
            a1 = np.array([cnt_t.get(t, 0) for t in range(1, 9)], float)
            a1 /= a1.sum()
            se1 = centred_se(np.eye(8), a1, cov1)

            # centre all to zero mean over dev-fit player-seasons of this position
            def centre(eff_fn):
                v = np.array([eff_fn(cc, pp) for cc, pp in zip(dev_rows.competition, dev_rows.period)])
                return float(np.nanmean(v))

            e3 = fits["cond"][0]
            m3 = centre(lambda cc, pp: e3[(cc, pp)])
            m1 = centre(lambda cc, pp: b1[int(tier_of[cc]) - 1])

            rows = []
            for i, cc in enumerate(leagues):
                for j, pp in enumerate(PERIODS):
                    rows.append(dict(position_group=pos, block=b, competition=cc, period=pp, tier=int(tier_of[cc]),
                                     C1=b1[int(tier_of[cc]) - 1] - m1, C1_se=se1[int(tier_of[cc]) - 1],
                                     C3=e3[(cc, pp)] - m3, C3_se=float(se3[i * 3 + j]),
                                     C3_raw=fits["raw"][0][(cc, pp)], C3_up=fits["up"][0][(cc, pp)],
                                     C3_down=fits["down"][0][(cc, pp)],
                                     movers_out=int(((p.competition_A == cc) & p.mover).sum()),
                                     movers_in=int(((p.competition_B == cc) & p.mover).sum())))
            e = pd.DataFrame(rows)
            for v in ("C3_raw", "C3_up", "C3_down"):
                e[v] = e[v] - e[v].mean()
            # C2: league-period descriptors -> C3, leave-one-league-out
            e = e.merge(desc.reset_index(), on=["competition", "period"], how="left")
            feats = ["goals90", "passes90", "passacc", "duels90", "aerial90", "mean_age", "share_u21", "mean_minutes"]
            have = e[feats].notna().all(1)
            e["C2"] = np.nan
            for cc in leagues:
                tr = have & (e.competition != cc)
                te = have & (e.competition == cc)
                if te.any():
                    sc = StandardScaler().fit(e.loc[tr, feats])
                    mdl = Ridge(alpha=1.0).fit(sc.transform(e.loc[tr, feats]), e.loc[tr, "C3"])
                    e.loc[te, "C2"] = mdl.predict(sc.transform(e.loc[te, feats]))
            e["C2"] = e.C2.fillna(e.C3)
            tau2 = max(float(np.mean((e.C3 - e.C2) ** 2) - np.mean(e.C3_se ** 2)), 1e-4)
            prec3, prec2 = 1 / e.C3_se ** 2, 1 / tau2
            e["C4"] = (e.C3 * prec3 + e.C2 * prec2) / (prec3 + prec2)
            e["C4_se"] = np.sqrt(1 / (prec3 + prec2))
            e = e.merge(comp_pos.loc[pos].reset_index(), on=["competition", "period"], how="left")
            eff_rows.append(e)

            # diagnostics
            lv = e.groupby("competition").agg(tier=("tier", "first"), C3=("C3", "mean"), raw=("C3_raw", "mean"),
                                              up=("C3_up", "mean"), down=("C3_down", "mean"))
            slope = lambda col: float(np.polyfit(lv.tier, lv[col], 1)[0])
            sl_c, sl_r = slope("C3"), slope("raw")
            ok = e.comp_mean_age.notna()
            Xc = StandardScaler().fit_transform(e.loc[ok, ["comp_mean_age", "comp_mean_minutes", "comp_share_u21"]])
            r2 = Ridge(alpha=1e-6).fit(Xc, e.loc[ok, "C3"]).score(Xc, e.loc[ok, "C3"])
            diag_rows.append(dict(position_group=pos, block=b, n_pairs=len(p), n_movers=int(p.mover.sum()),
                                  tier_slope_conditioned=sl_c, tier_slope_raw=sl_r,
                                  share_surviving_conditioning=sl_c / sl_r if sl_r else np.nan,
                                  tier_slope_up=slope("up"), tier_slope_down=slope("down"),
                                  corr_up_down=float(lv.up.corr(lv.down)),
                                  T1_minus_T8_C3=float(lv[lv.tier == 1].C3.mean() - lv[lv.tier == 8].C3.mean()),
                                  T1_minus_T8_C1=float(e[e.tier == 1].C1.mean() - e[e.tier == 8].C1.mean()),
                                  composition_R2=r2, tau2_C2=tau2,
                                  corr_C3_C1=float(e.C3.corr(e.C1)), corr_C3_C2=float(e.C3.corr(e.C2)),
                                  coef_z_A=float(fits["cond"][1][-1])))
            d = diag_rows[-1]
            print(f"{pos} {b:18s} T1-T8 C3={d['T1_minus_T8_C3']:.2f} C1={d['T1_minus_T8_C1']:.2f} "
                  f"surviving={d['share_surviving_conditioning']:.2f} up/down slope={d['tier_slope_up']:.3f}/"
                  f"{d['tier_slope_down']:.3f} compR2={r2:.2f}", flush=True)

    eff = pd.concat(eff_rows, ignore_index=True)
    eff.to_csv(OUT / "CONTEXT_EFFECTS.csv", index=False)
    dg = pd.DataFrame(diag_rows)
    dg.to_csv(OUT / "CONTEXT_DIAGNOSTICS.csv", index=False)

    rep = ["# Step 2.4 — competitive-context adjustment (D13)", "",
           "Units: within-league standard deviations of each block. δ > 0 = a stronger environment (a player's "
           "within-league score falls when he moves into it). Estimated on dev-fit adjacent-season pairs; player "
           "ability cancels in the first difference.", "",
           "## Size of the environment effect: tier 1 minus tier 8", "",
           md(dg[["position_group", "block", "n_movers", "T1_minus_T8_C1", "T1_minus_T8_C3", "corr_C3_C1",
                  "corr_C3_C2"]], index=False), "",
           "## §4.4.1 — how much survives conditioning, and up- vs down-moves", "",
           "Tier slope = change in δ per tier step (negative = lower tiers weaker). 'Surviving' = conditioned slope / "
           "raw slope. Up and down slopes come from separate fits using only upward or only downward movers (plus "
           "stayers); their divergence measures residual selection.", "",
           md(dg[["position_group", "block", "tier_slope_raw", "tier_slope_conditioned", "share_surviving_conditioning",
                  "tier_slope_up", "tier_slope_down", "corr_up_down", "coef_z_A"]], index=False), "",
           "## §4.4.2 — composition", "",
           "R² of league-period offsets (C3) on league-period composition (mean age, mean minutes, share ≤21):", "",
           md(dg[["position_group", "block", "composition_R2"]], index=False), ""]
    (OUT / "STEP_2_4_REPORT.md").write_text("\n".join(rep), encoding="utf-8")


if __name__ == "__main__":
    main()
