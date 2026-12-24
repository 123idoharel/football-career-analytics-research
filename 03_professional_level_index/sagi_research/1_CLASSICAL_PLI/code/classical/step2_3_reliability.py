"""Step 2.3 — exposure and measurement reliability (methodology §4.5; decision D12).

Outputs (PL_CLASSICAL_DEVELOPMENT_STEP/2.3/):
  RELIABILITY.csv          per (position, block): rho, k, sigma2_true, R at 450/900/1800/2700, n pairs, fit error
  PRIOR_MEANS.csv          per (position, block, exposure band): empirical-Bayes prior mean
  SHRUNK_BLOCKS.parquet    shrunk block scores and posterior SD for development + calibration rows
  STEP_2_3_REPORT.md
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize

from common import ROOT, POSITIONS, blocks_of, load_scores, adjacent_pairs, md

OUT = ROOT / "2.3"


def fit_reliability(z1, z2, m1, m2):
    q1 = pd.qcut(m1, 6, labels=False, duplicates="drop")
    q2 = pd.qcut(m2, 6, labels=False, duplicates="drop")
    cells = pd.DataFrame(dict(z1=z1, z2=z2, m1=m1, m2=m2, q1=q1, q2=q2))
    stats = []
    for (a, b), g in cells.groupby(["q1", "q2"]):
        if len(g) >= 200:
            stats.append((g.z1.corr(g.z2), len(g), g.m1.to_numpy(), g.m2.to_numpy()))

    def loss(th):
        rho, logk = th
        k = np.exp(logk)
        err = 0.0
        for r, n, a, b in stats:
            pred = rho * np.mean(np.sqrt(a / (a + k) * b / (b + k)))
            err += n * (r - pred) ** 2
        return err / sum(n for _, n, _, _ in stats)

    best = min((minimize(loss, [r0, np.log(k0)], method="L-BFGS-B",
                         bounds=[(0.01, 1.0), (np.log(10), np.log(1e6))])
                for r0 in (0.5, 0.9) for k0 in (300, 3000)), key=lambda r: r.fun)
    return best.x[0], float(np.exp(best.x[1])), float(np.sqrt(best.fun)), len(stats)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = load_scores()
    rel_rows, prior_rows = [], []
    out_cols = {}
    for pos in POSITIONS:
        pairs = adjacent_pairs(s[s.split == "dev-fit"], pos)
        rows = np.where(s.position_group == pos)[0]
        sub = s.iloc[rows]
        ref = (sub.split == "dev-fit") & (sub["Minutes played"] >= 900)
        med_ref_m = sub.loc[ref, "Minutes played"].median()
        for b in blocks_of(pos):
            col = f"B_within:{b}"
            p = pairs[[f"{col}_A", f"{col}_B", "Minutes played_A", "Minutes played_B"]].dropna()
            rho, k, rmse, ncells = fit_reliability(p.iloc[:, 0].to_numpy(), p.iloc[:, 1].to_numpy(),
                                                   p.iloc[:, 2].to_numpy(), p.iloc[:, 3].to_numpy())
            R = lambda m: m / (m + k)
            s2t = R(med_ref_m) * float(sub.loc[ref, col].var())
            rel_rows.append(dict(position_group=pos, block=b, rho=rho, k=k, sigma2_true=s2t,
                                 R_450=R(450), R_900=R(900), R_1800=R(1800), R_2700=R(2700),
                                 n_pairs=len(p), n_cells=ncells, fit_rmse=rmse))
            m = sub["Minutes played"].to_numpy(float)
            z = sub[col].to_numpy(float)
            prior = sub[sub.split == "dev-fit"].groupby("exposure")[col].mean()
            for e, v in prior.items():
                prior_rows.append(dict(position_group=pos, block=b, exposure=e, prior_mean=v))
            mu = sub.exposure.map(prior).to_numpy(float)
            Rm = R(m)
            shr = mu + Rm * (z - mu)
            psd = np.sqrt(s2t * (1 - Rm))
            for name, v in ((f"S:{b}", shr), (f"SD:{b}", psd), (f"R:{b}", Rm)):
                if name not in out_cols:
                    out_cols[name] = np.full(len(s), np.nan, dtype="float32")
                out_cols[name][rows] = np.where(np.isnan(z), np.nan, v)
            print(f"{pos} {b:18s} rho={rho:.3f} k={k:7.0f} R(900)={R(900):.2f} R(1800)={R(1800):.2f} "
                  f"pairs={len(p):,}", flush=True)

    rel = pd.DataFrame(rel_rows)
    rel.to_csv(OUT / "RELIABILITY.csv", index=False)
    pr = pd.DataFrame(prior_rows)
    pr.to_csv(OUT / "PRIOR_MEANS.csv", index=False)
    keep = ["pid", "season", "partition", "split", "position_group", "competition", "tier", "period",
            "Minutes played", "exposure", "Age", "age_band"]
    out = pd.concat([s[keep].reset_index(drop=True), pd.DataFrame(out_cols)], axis=1)
    out.to_parquet(OUT / "SHRUNK_BLOCKS.parquet", index=False)

    rep = ["# Step 2.3 — exposure and measurement reliability (D12)", "",
           "Fitted on dev-fit adjacent-season pairs (same player, same position). R(m) = m/(m+k) is the share of "
           "a block score's variance that is signal at m minutes; ρ is the year-to-year stability of the true "
           "score. Shrinkage: shrunk = μ_exposure + R(m)·(z − μ_exposure).", "",
           md(rel.round(3), index=False), "",
           "## Empirical-Bayes prior means by exposure band (within-standardised units)", "",
           md(pr.pivot_table(index=["position_group", "block"], columns="exposure", values="prior_mean")
              [["450-900", "900-1800", "1800-2700", "2700+"]].round(3)), "",
           "## Reading", "",
           f"- Median R at 900 minutes across blocks: {rel.R_900.median():.2f}; at 1,800: {rel.R_1800.median():.2f}.",
           f"- Least reliable blocks at 900 minutes: " +
           ", ".join(f"{r.position_group} {r.block} ({r.R_900:.2f})" for r in rel.nsmallest(5, 'R_900').itertuples()),
           f"- Most reliable: " +
           ", ".join(f"{r.position_group} {r.block} ({r.R_900:.2f})" for r in rel.nlargest(5, 'R_900').itertuples()),
           "- Prior means rise with exposure: low-minute player-seasons are below the regular-player reference on "
           "average, so shrinking toward the exposure-band mean rather than toward 0 avoids flattering them."]
    (OUT / "STEP_2_3_REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep[-6:]))


if __name__ == "__main__":
    main()
