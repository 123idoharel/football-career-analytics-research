"""Reliability and coherence measures for the LLM index (§9.1, §9.4; decision L15)."""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from common import C

TIER_BAND = {1: "1-2", 2: "1-2", 3: "3-4", 4: "3-4", 5: "5-6", 6: "5-6", 7: "7-8", 8: "7-8"}


def icc21(Y):
    """Two-way random, absolute agreement, single measurement ICC(2,1). Y: n x k array (rows complete)."""
    Y = np.asarray(Y, float)
    Y = Y[~np.isnan(Y).any(axis=1)]
    n, k = Y.shape
    gm = Y.mean()
    msr = k * ((Y.mean(1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((Y.mean(0) - gm) ** 2).sum() / (k - 1)
    sse = ((Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm) ** 2).sum()
    mse = sse / ((n - 1) * (k - 1))
    return float((msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n))


def repeat_stats(Y):
    Y = np.asarray(Y, float)
    Y = Y[~np.isnan(Y).any(axis=1)]
    mad = np.abs(Y - Y.mean(1, keepdims=True)).mean()
    sd = Y.std(1, ddof=1).mean()
    span10 = float(((Y.max(1) - Y.min(1)) > 10).mean())
    rhos = [spearmanr(Y[:, a], Y[:, b]).statistic for a in range(Y.shape[1]) for b in range(a + 1, Y.shape[1])]
    return dict(n=len(Y), icc21=icc21(Y), mad=float(mad), mean_sd=float(sd), share_span_gt10=span10,
                mean_pairwise_spearman=float(np.mean(rhos)))


def core_composite(df):
    """Equal-weight composite of standardised raw position-core indicators, standardised within position (§9.4)."""
    out = pd.Series(np.nan, index=df.index)
    for pos, g in df.groupby("position_group"):
        X = g[C.CORE_INDICATORS[pos]].astype(float)
        Z = (X - X.mean()) / X.std(ddof=0)
        out.loc[g.index] = Z.mean(axis=1, skipna=True)
    return out


def within_cell_spearman(df, score="score", min_n=15):
    comp = core_composite(df)
    rows = []
    for (pos, tier), g in df.assign(_c=comp).groupby(["position_group", "tier"]):
        g = g.dropna(subset=[score, "_c"])
        if len(g) >= min_n:
            rows.append(dict(position_group=pos, tier=tier, n=len(g), rho=spearmanr(g[score], g._c).statistic,
                             sd=g[score].std(), top_minus_bottom=g[g._c >= g._c.quantile(2 / 3)][score].mean()
                             - g[g._c <= g._c.quantile(1 / 3)][score].mean()))
    return pd.DataFrame(rows)


def neighbour_deviation(df, score="score", k=10):
    """Mean |score_i - score_j| over the k nearest neighbours in standardised raw core-indicator space,
    within position x tier band (§9.1b, adapted to sample size: L15)."""
    devs = []
    for (pos, band), g in df.assign(band=df.tier.map(TIER_BAND)).groupby(["position_group", "band"]):
        g = g.dropna(subset=[score])
        if len(g) <= k:
            continue
        X = g[C.CORE_INDICATORS[pos]].astype(float)
        X = ((X - X.mean()) / X.std(ddof=0)).fillna(0).to_numpy()
        s = g[score].to_numpy(float)
        D = ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1)
        np.fill_diagonal(D, np.inf)
        nn = np.argsort(D, axis=1)[:, :k]
        devs.append(np.abs(s[:, None] - s[nn]).mean(1))
    return float(np.concatenate(devs).mean())
