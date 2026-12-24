"""Do the version 3 weights remove the selection bias? Tested on DEVELOPMENT players with existing classical scores only
(no evaluation score is read). Development rows are drawn with the version 3 mix of tier x value range, then compared."""
import numpy as np
import pandas as pd

import build_evaluation_sample_v3 as b

p = b.load()
D = p[p.usable & (p.partition == "development")].merge(
    pd.read_parquet(b.PROJ / "PL_CLASSICAL_DEVELOPMENT_STEP/2.7/PLI_CLASSICAL.parquet", columns=["pid", "season", "score"]),
    on=["pid", "season"]).dropna(subset=["score"]).reset_index(drop=True)
M = pd.read_csv(b.OUT / "MAIN_SAMPLE.csv", low_memory=False)
want = M.groupby(["position", "tier", "market_value_range"]).size()
groups = {k: g.index.to_numpy() for k, g in D.groupby(["position_group", "tier", "band"])}
V = D[D.band != "missing"]


def spear(x, y, w):
    def rank(v):
        t = pd.Series(w).groupby(v).sum()
        return pd.Series(v).map(t.cumsum() - t / 2).to_numpy()
    c = np.cov(rank(x), rank(y), aweights=w)
    return c[0, 1] / np.sqrt(c[0, 0] * c[1, 1])


true = [V.score.corr(V.mv_end_eur, method="spearman"), D.score.mean(), V.score.mean()]
rng, out = np.random.default_rng(3), []
for _ in range(12):
    s = D.loc[np.concatenate([rng.choice(groups[k], min(n, len(groups[k])), replace=False) for k, n in want.items() if k in groups])]
    sv = s[s.band != "missing"]
    wa, wv = b.rake(s, D), b.rake(sv, V)
    x, y = sv.score.to_numpy(), sv.mv_end_eur.to_numpy()
    out.append([spear(x, y, np.ones(len(x))), spear(x, y, wv), s.score.mean(), np.average(s.score, weights=wa), sv.score.mean(), np.average(x, weights=wv)])
o, sd = np.mean(out, axis=0), np.std(out, axis=0)
T = pd.DataFrame([[n, f"{t:.{d}f}", f"{o[i]:.{d}f}", f"{o[i + 1]:.{d}f} (±{sd[i + 1]:.{d}f})"] for n, t, i, d in (
    ("Correlation of classical score with market value", true[0], 0, 3), ("Average classical score, all players", true[1], 2, 1),
    ("Average classical score, players with a value", true[2], 4, 1))], columns=["measure", "true value", "unweighted", "weighted (spread between draws)"])
txt = ["# Do the weights remove the selection bias?", "", "Test on development players, with existing classical scores only: 12 random draws with the "
       "version 3 mix of position, tier and value range. No evaluation score was read.", "", b.v2.md(T)]
(b.OUT / "BIAS_CHECK.md").write_text("\n".join(txt), encoding="utf-8")
print("\n".join(txt))
