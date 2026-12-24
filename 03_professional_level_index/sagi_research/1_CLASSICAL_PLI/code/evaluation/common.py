"""Shared helpers for Phase 4–5 evaluation (methodology §9, §11.1 steps 20–24).

Both indices are frozen before anything here runs: `verify_freezes()` recomputes the output hashes and refuses to
continue on any mismatch. Market value is read ONLY by step4_5_market_value.py (§9.3), after the freeze check, and
its result is never fed back to either index.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PLI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLI))
import config as C                                  # noqa: E402
from build_population import SETS                   # noqa: E402

PROJ = PLI.parent
ROOT = PROJ / "PL_EVALUATION_STEP"
CLASSICAL_DIR = PROJ / "PL_CLASSICAL_DEVELOPMENT_STEP"
LLM_DIR = PROJ / "PL_LLM_DEVELOPMENT_STEP"
POSITIONS = C.POSITIONS
TIER_BAND = {1: "T1-2", 2: "T1-2", 3: "T3-4", 4: "T3-4", 5: "T5-6", 6: "T5-6", 7: "T7-8", 8: "T7-8"}
BANDS = ["T1-2", "T3-4", "T5-6", "T7-8"]
APPROACHES = {"classical": "score_classical", "llm": "score_llm"}
B = 10_000                                          # bootstrap resamples (§9.7)
RNG_SEED = C.SEED + 400

# chart colours: reference palette (dataviz skill), slot 1 = classical, slot 2 = LLM; tiers = one-hue blue ramp
COL = {"classical": "#257de0", "llm": "#f47230"}
TIER_RAMP = ["#0b3a75", "#134f99", "#1d64b8", "#2f7bd1", "#5b98de", "#86b4e8", "#b0cff1", "#d6e6f8"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_freezes():
    """Recompute both frozen output hashes. Returns a dict to be recorded in every results file."""
    cf = json.loads((CLASSICAL_DIR / "FREEZE.json").read_text(encoding="utf-8"))
    lf = json.loads((LLM_DIR / "LLM_FREEZE.json").read_text(encoding="utf-8"))
    c_out = sha(CLASSICAL_DIR / "2.7" / "PLI_CLASSICAL.parquet")
    l_out = sha(LLM_DIR / "PLI_LLM.parquet")
    assert c_out == cf["output_sha256"], "classical output differs from its freeze"
    assert l_out == lf["files"]["PLI_LLM.parquet"], "LLM output differs from its freeze"
    return dict(classical_sha256=cf["classical_sha256"], classical_output_sha256=c_out,
                classical_frozen_on=cf["frozen_on"], llm_sha256=lf["llm_sha256"], llm_output_sha256=l_out,
                llm_frozen_on=lf["frozen_on"], llm_configuration=lf["configuration"], llm_model=lf["model"])


def metric_names(pos):
    return [m for m, _ in SETS[pos]]


def all_metrics():
    out = []
    for pos in POSITIONS:
        out += [m for m in metric_names(pos) if m not in out]
    return out


def load_classical(cols=("pid", "season", "competition", "tier", "position_group", "Minutes played", "score",
                         "score_lo90", "score_hi90", "partition")):
    return pd.read_parquet(CLASSICAL_DIR / "2.7" / "PLI_CLASSICAL.parquet", columns=list(cols))


def load_eval(metrics=True, identity=False):
    """The shared evaluation sample (5,634) with both scores, design variables and (optionally) raw metrics."""
    s = pd.read_parquet(C.DATA / "SAMPLE.parquet")
    llm = pd.read_parquet(LLM_DIR / "PLI_LLM.parquet",
                          columns=["pid", "season", "score", "score_pass1", "score_pass2", "confidence",
                                   "reasoning", "limiting_factor", "llm_believes_recognises",
                                   "llm_recognition_correct"]).rename(columns={"score": "score_llm"})
    cl = load_classical(("pid", "season", "score", "score_lo90", "score_hi90")).rename(
        columns={"score": "score_classical"})
    d = s.merge(llm, on=["pid", "season"], how="left").merge(cl, on=["pid", "season"], how="left")
    # the classical index leaves 52 of 427,558 rows unscored (insufficient data); one is in the sample (E3)
    assert len(d) == len(s) and d.score_llm.notna().all() and d.score_classical.isna().sum() <= 1
    extra = []
    if metrics:
        extra += [m for m in all_metrics() if m not in d.columns]
    if identity:
        extra += ["Player", "Full name", "club_top"]
    if extra:
        pop = pd.read_parquet(C.DATA / "POPULATION.parquet", columns=["pid", "season"] + extra)
        d = d.merge(pop, on=["pid", "season"], how="left")
    d["band"] = d.tier.map(TIER_BAND)
    d["obs"] = d.pid.astype(str) + "_" + d.season.astype(str)
    return d


def core_composite(df, by="position_group"):
    """Equal-weight composite of standardised raw position-core indicators (§9.4) — no fitted parameters.
    Standardised within position over the frame passed in."""
    out = pd.Series(np.nan, index=df.index)
    for pos, g in df.groupby(by):
        X = g[C.CORE_INDICATORS[pos]].astype(float)
        Z = (X - X.mean()) / X.std(ddof=0)
        out.loc[g.index] = Z.mean(axis=1, skipna=True).where(Z.notna().sum(axis=1) >= 4)
    return out


def icc21(Y):
    """Two-way random, absolute agreement, single measurement ICC(2,1); rows with any NaN dropped."""
    Y = np.asarray(Y, float)
    Y = Y[~np.isnan(Y).any(axis=1)]
    n, k = Y.shape
    gm = Y.mean()
    msr = k * ((Y.mean(1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((Y.mean(0) - gm) ** 2).sum() / (k - 1)
    sse = ((Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm) ** 2).sum()
    mse = sse / ((n - 1) * (k - 1))
    return float((msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n))


# ---- clustered (player) bootstrap ------------------------------------------------------------------------------
def cluster_bootstrap(df, stat, cluster="pid", b=B, seed=RNG_SEED, chunk=500):
    """Percentile CI for stat(frame) with players resampled with replacement. `stat` returns a float.
    For speed, resampling is done on cluster indices and the frame is rebuilt per replicate (use only for
    statistics that are cheap on ~5,600 rows); see `mean_diff_bootstrap` for the vectorised common case."""
    rng = np.random.default_rng(seed)
    groups = df.groupby(cluster).indices
    keys = np.array(list(groups))
    idx = [groups[k] for k in keys]
    est = stat(df)
    reps = np.empty(b)
    for i in range(b):
        pick = rng.integers(0, len(keys), len(keys))
        rows = np.concatenate([idx[j] for j in pick])
        reps[i] = stat(df.iloc[rows])
    return est, np.nanpercentile(reps, 2.5), np.nanpercentile(reps, 97.5), reps


def mean_diff_bootstrap(values, clusters, b=B, seed=RNG_SEED, chunk=1000):
    """Mean of `values` (e.g. paired per-observation differences) with a player-clustered percentile CI and a
    two-sided bootstrap p-value for mean = 0. Vectorised via per-cluster sums and multinomial counts."""
    v = pd.Series(np.asarray(values, float))
    ok = v.notna().to_numpy()
    s = pd.DataFrame({"v": v[ok].to_numpy(), "c": np.asarray(clusters)[ok]}).groupby("c").v.agg(["sum", "count"])
    sums, cnts = s["sum"].to_numpy(), s["count"].to_numpy(float)
    n = len(s)
    rng = np.random.default_rng(seed)
    reps = []
    for start in range(0, b, chunk):
        m = min(chunk, b - start)
        w = rng.multinomial(n, np.full(n, 1 / n), size=m).astype(float)
        reps.append((w @ sums) / (w @ cnts))
    reps = np.concatenate(reps)
    est = sums.sum() / cnts.sum()
    p = min(1.0, 2 * min((reps <= 0).mean(), (reps >= 0).mean()))
    return dict(estimate=est, lo=np.percentile(reps, 2.5), hi=np.percentile(reps, 97.5), p_boot=p, n_obs=int(ok.sum()),
                n_players=n)


def spearman_counts(W, x, y):
    """Spearman of (x, y) for every row of W, where W[i, j] = how often observation j is drawn in replicate i.
    Identical to rankdata + corrcoef on the resampled rows (mid-ranks for ties), without building them."""
    def ranks(v):
        _, g = np.unique(v, return_inverse=True)
        o = np.argsort(g, kind="stable")
        starts = np.r_[0, np.flatnonzero(np.diff(g[o])) + 1]
        c = np.add.reduceat(W[:, o], starts, axis=1)
        return (np.cumsum(c, axis=1) - c + (c + 1) / 2)[:, g]
    n = W.sum(1)
    rx, ry = ranks(np.asarray(x)), ranks(np.asarray(y))
    rx -= ((n + 1) / 2)[:, None]
    ry -= ((n + 1) / 2)[:, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        return (W * rx * ry).sum(1) / np.sqrt((W * rx * rx).sum(1) * (W * ry * ry).sum(1))


def holm(pvals):
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


# ---- weights (§8.6) -------------------------------------------------------------------------------------------
def wquantile(x, w, q):
    x, w = np.asarray(x, float), np.asarray(w, float)
    o = np.argsort(x)
    x, w = x[o], w[o]
    c = (np.cumsum(w) - 0.5 * w) / w.sum()
    return np.interp(q, c, x)


def wmean(x, w):
    x, w = np.asarray(x, float), np.asarray(w, float)
    ok = ~np.isnan(x)
    return float((x[ok] * w[ok]).sum() / w[ok].sum())


# ---- output helpers --------------------------------------------------------------------------------------------
def md(df, index=False, digits=3):
    d = df.reset_index() if index else df
    out = ["| " + " | ".join(str(c) for c in d.columns) + " |", "|" + "---|" * len(d.columns)]
    for r in d.itertuples(index=False):
        cells = []
        for v in r:
            if isinstance(v, (float, np.floating)):
                cells.append("" if np.isnan(v) else f"{v:.{digits}f}".rstrip("0").rstrip(".") if abs(v) < 1e6
                             else f"{v:,.0f}")
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def outdir(step):
    p = ROOT / step
    p.mkdir(parents=True, exist_ok=True)
    return p


def plt_style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 150, "font.size": 9, "axes.edgecolor": INK2,
                         "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
                         "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titlesize": 10, "axes.titlecolor": INK,
                         "legend.frameon": False, "lines.linewidth": 2})
    return plt


def header(title, freeze, extra=""):
    return [f"# {title}", "",
            f"Frozen indices — classical `{freeze['classical_sha256'][:16]}…` (output `{freeze['classical_output_sha256'][:12]}…`), "
            f"LLM `{freeze['llm_sha256'][:16]}…` ({freeze['llm_configuration']}, `{freeze['llm_model']}`). "
            "Hashes re-verified at run time." + (" " + extra if extra else ""), ""]
