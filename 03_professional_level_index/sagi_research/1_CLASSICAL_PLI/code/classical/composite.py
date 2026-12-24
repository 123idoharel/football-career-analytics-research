"""Composite construction shared by steps 2.5-2.7 (decision D14)."""
import numpy as np
import pandas as pd

from common import ROOT, POSITIONS, blocks_of

CONTEXTS = ["C0", "C1", "C2", "C3", "C4"]
SCHEMES = ["W1_equal", "W2_prior", "W3_prior_corr_adj", "W4_reliability", "W5_one_factor"]

PRIOR = {
    "GK": {"Shot-stopping": .55, "Command of area": .20, "Distribution": .25},
    "DEF": {"Defending": .22, "Duelling": .22, "Circulation": .12, "Progression": .14, "Chance creation": .08,
            "Carrying and 1v1": .06, "Finishing": .06, "Discipline": .10},
    "MID": {"Circulation": .16, "Progression": .18, "Chance creation": .16, "Carrying and 1v1": .10,
            "Defending": .12, "Duelling": .10, "Finishing": .10, "Discipline": .08},
    "FWD": {"Finishing": .32, "Chance creation": .18, "Carrying and 1v1": .14, "Circulation": .08,
            "Progression": .10, "Duelling": .08, "Defending": .05, "Discipline": .05},
}


def scheme_weights(block_scores_devfit_ref):
    """All five schemes per position. Input: dev-fit reference rows (>=900 min) of BLOCK_SCORES."""
    rel = pd.read_csv(ROOT / "2.3" / "RELIABILITY.csv").set_index(["position_group", "block"])
    out = []
    for pos in POSITIONS:
        bl = blocks_of(pos)
        R = block_scores_devfit_ref[block_scores_devfit_ref.position_group == pos][
            [f"B_within:{b}" for b in bl]].corr().to_numpy()
        w = {}
        w["W1_equal"] = np.ones(len(bl))
        w["W2_prior"] = np.array([PRIOR[pos][b] for b in bl])
        w["W3_prior_corr_adj"] = w["W2_prior"] / np.maximum(R, 0).sum(1)
        w["W4_reliability"] = np.array([rel.loc[(pos, b), "R_1800"] for b in bl])
        ev, evec = np.linalg.eigh(R)
        w["W5_one_factor"] = np.abs(evec[:, -1])
        for k, v in w.items():
            v = v / v.sum()
            for b, x in zip(bl, v):
                out.append(dict(position_group=pos, scheme=k, block=b, weight=float(x)))
    return pd.DataFrame(out)


def position_contexts(sel):
    """Context per position from SELECTED.json; `context_by_position` holds exceptions (D17: GK uses C1)."""
    return {p: sel.get("context_by_position", {}).get(p, sel["context"]) for p in POSITIONS}


def context_lookup(df, ctx):
    """Per-row, per-block offsets (and se). ctx is one context or a dict per position. df needs position_group,
    competition, period."""
    by_pos = ctx if isinstance(ctx, dict) else {p: ctx for p in POSITIONS}
    eff = pd.read_csv(ROOT / "2.4" / "CONTEXT_EFFECTS.csv")
    res = {}
    for pos in POSITIONS:
        ctx = by_pos[pos]
        rows = np.where(df.position_group.to_numpy() == pos)[0]
        sub = df.iloc[rows][["competition", "period"]]
        for b in blocks_of(pos):
            if ctx == "C0":
                d = np.zeros(len(rows))
                se = np.zeros(len(rows))
            else:
                e = eff[(eff.position_group == pos) & (eff.block == b)].set_index(["competition", "period"])
                key = pd.MultiIndex.from_frame(sub)
                d = e[ctx].reindex(key).to_numpy(float)
                sec = {"C1": "C1_se", "C2": "C3_se", "C3": "C3_se", "C4": "C4_se"}[ctx]
                se = e[sec].reindex(key).to_numpy(float)
            res[(pos, b)] = (rows, np.nan_to_num(d), np.nan_to_num(se))
    return res


def build_composite(df, weights, ctx, scheme, lookup=None):
    """latent = sum_b w_b (S_b + delta_b), weights renormalised over available blocks; SE from D16."""
    lookup = lookup if lookup is not None else context_lookup(df, ctx)
    latent = np.full(len(df), np.nan)
    se = np.full(len(df), np.nan)
    for pos in POSITIONS:
        bl = blocks_of(pos)
        wv = weights[(weights.position_group == pos) & (weights.scheme == scheme)].set_index("block").weight
        rows = lookup[(pos, bl[0])][0]
        num = np.zeros(len(rows))
        wsum = np.zeros(len(rows))
        var = np.zeros(len(rows))
        for b in bl:
            _, d, sed = lookup[(pos, b)]
            s = df[f"S:{b}"].to_numpy(float)[rows]
            sd = df[f"SD:{b}"].to_numpy(float)[rows]
            ok = ~np.isnan(s)
            w = wv[b]
            num += np.where(ok, w * (s + d), 0)
            wsum += np.where(ok, w, 0)
            var += np.where(ok, w ** 2 * (sd ** 2 + sed ** 2), 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            latent[rows] = np.where(wsum > 0, num / wsum, np.nan)
            se[rows] = np.where(wsum > 0, np.sqrt(var) / wsum, np.nan)
    return latent, se


# ---- 0-100 mapping (D16) ---------------------------------------------------------------------------
ANCHOR_SCORES = [30.0, 52.5, 67.5, 90.0]


def map_scores(latent, anchors_latent):
    """Monotone PCHIP through the four anchors, linear extrapolation by the end-segment slopes, clip [0,100]."""
    from scipy.interpolate import PchipInterpolator
    x = np.asarray(anchors_latent, float)
    y = np.asarray(ANCHOR_SCORES)
    f = PchipInterpolator(x, y, extrapolate=False)
    v = np.asarray(latent, float)
    out = f(v)
    lo_slope = (y[1] - y[0]) / (x[1] - x[0])
    hi_slope = (y[-1] - y[-2]) / (x[-1] - x[-2])
    out = np.where(v < x[0], y[0] + (v - x[0]) * lo_slope, out)
    out = np.where(v > x[-1], y[-1] + (v - x[-1]) * hi_slope, out)
    return np.clip(out, 0, 100)
