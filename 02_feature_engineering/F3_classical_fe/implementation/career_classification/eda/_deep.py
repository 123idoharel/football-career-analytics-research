# -*- coding: utf-8 -*-
"""
Shared statistical instruments for the DEEP stage (g01..g08) of the single-season EDA.

It imports _common unchanged, so the loading rules are identical: development rows only, inputs
from INPUT_SPECIFICATION.json, the valid-value mask for placeholder zeros and availability flags,
no percentile construction and no general normalization of any PROPOSED feature.

WHAT IS NEW HERE, AND WHY
  Part I measured marginal separation. The questions in this stage -- complementary information and
  incremental contribution -- cannot be answered with a marginal statistic, so this module adds:

    * bootstrap confidence intervals for every effect size that is quoted
    * Benjamini-Hochberg FDR, because the metric x cell x contrast grid is large
    * a repeated stratified cross-validated DIAGNOSTIC model, used to compare NESTED information
      blocks by out-of-fold deviance and AUC
    * a permutation null for those comparisons, so a gain can be read against the gain that
      appears when the label carries no information at all

A NOTE ON THE DIAGNOSTIC MODELS -- READ THIS BEFORE QUOTING ANY NUMBER FROM THEM
  Fitting a penalised logistic regression inside cross-validation is used here as a MEASURING
  INSTRUMENT for how much information a block of variables carries once other blocks are present.
  It is not model development:
    - development rows only; the test split is never read
    - the regularisation strength is FIXED a priori (C = 1.0 on standardised inputs), never tuned;
      no architecture, no hyper-parameter search, no model selection
    - every number is out-of-fold, averaged over repeats, and reported with its spread
    - median imputation and a missingness indicator are applied INSIDE each training fold. This is a
      diagnostic device so the instrument can run at all. It is NOT a proposed imputation decision,
      which is explicitly out of scope for this stage.
  The standardisation inside these models is internal to the instrument. It is not a proposed
  feature transformation and no percentile or population reference is constructed anywhere.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

from _common import (BASE, EDA, EV, FIG, SPEC, POS, VER, CLASSES, CLASS_ORD,  # noqa: F401
                     CTX_CORE, CTX_PHYS, CTX_ECON, CTX_INJ, CTX_POS, NONMETRIC,  # noqa: F401
                     cell, inputs, metrics, load, valid, cov, cliffs_delta, auc,  # noqa: F401
                     spearman, ordinal_trend, fmt, Out)  # noqa: F401

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold

RNG = 20261219
# Club Tier joins the competitive-context block. It is RETROSPECTIVE by construction -- averaged
# over a window centred on the observed season, including the subsequent season -- so any finding
# that rests on it describes standing, not a forecast. Flagged at every use.
CTX_LEAGUE = ['tier', 'club_tier']

# information categories used throughout the deep stage
BLOCKS = {
    'AGE': ['age'],
    'ECON': ['mv_start_eur', 'mv_end_eur'],
    'CONTEXT': CTX_LEAGUE,
    'EXPOSURE': ['minutes', 'matches'],
    'PHYSICAL': ['height', 'foot'],
    'INJURY': ['inj_count', 'inj_days_out', 'inj_max_days'],
}

CONTRASTS = [('Regular', 'Elite'), ('Elite', 'Superstar'), ('Regular', 'Superstar')]


# ---------------------------------------------------------------- fast rank engine
# The full scan is 462 metric-cells x 3 contrasts, each wanting a bootstrap interval. The pandas
# ranking in _common.cliffs_delta is too slow for that, so these use scipy's C ranking. fast_delta
# is checked against cliffs_delta in g08 -- they must agree to 1e-9.
from scipy.stats import rankdata, mannwhitneyu  # noqa: E402


def fast_delta(a, b):
    n1, n2 = len(a), len(b)
    if n1 < 1 or n2 < 1:
        return np.nan
    r = rankdata(np.concatenate([a, b]))
    u = r[:n1].sum() - n1 * (n1 + 1) / 2.0
    return float(2.0 * u / (n1 * n2) - 1.0)


def clean2(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    return a[~np.isnan(a)], b[~np.isnan(b)]


def delta_ci_p(a, b, n_boot=1000, seed=RNG):
    """
    Cliff's delta, a percentile bootstrap interval, and a Mann-Whitney two-sided p-value.

    The p-value is asymptotic with a tie correction rather than a permutation count: at this scan
    size permutation is not affordable, and on these sample sizes the two agree closely. g08 checks
    that agreement on a sample of cells.
    """
    a, b = clean2(a, b)
    if len(a) < 3 or len(b) < 3:
        return dict(delta=np.nan, lo=np.nan, hi=np.nan, p=np.nan, n_a=len(a), n_b=len(b))
    pt = fast_delta(a, b)
    rs = np.random.default_rng(seed)
    out = np.empty(n_boot)
    ia, ib = len(a), len(b)
    for i in range(n_boot):
        out[i] = fast_delta(a[rs.integers(0, ia, ia)], b[rs.integers(0, ib, ib)])
    lo, hi = np.nanpercentile(out, [2.5, 97.5])
    try:
        p = float(mannwhitneyu(a, b, alternative='two-sided').pvalue)
    except ValueError:
        p = np.nan
    return dict(delta=pt, lo=float(lo), hi=float(hi), p=p, n_a=len(a), n_b=len(b))


def mcol(d, col):
    """The column's valid values as a float array, NaN elsewhere -- the analysis view of a field."""
    v = pd.to_numeric(d[col], errors='coerce').astype(float).copy()
    v[~valid(d, col)] = np.nan
    return v.values


# ---------------------------------------------------------------- uncertainty
def boot_delta(a, b, n_boot=2000, seed=RNG):
    """Cliff's delta with a percentile bootstrap interval, resampling both groups."""
    a = np.asarray(a, float)
    a = a[~np.isnan(a)]
    b = np.asarray(b, float)
    b = b[~np.isnan(b)]
    if len(a) < 3 or len(b) < 3:
        return np.nan, np.nan, np.nan, len(a), len(b)
    point = cliffs_delta(a, b)
    rs = np.random.default_rng(seed)
    out = np.empty(n_boot)
    for i in range(n_boot):
        out[i] = cliffs_delta(rs.choice(a, len(a), replace=True),
                             rs.choice(b, len(b), replace=True))
    lo, hi = np.nanpercentile(out, [2.5, 97.5])
    return float(point), float(lo), float(hi), len(a), len(b)


def boot_spearman(x, y, n_boot=2000, seed=RNG):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    m = ~np.isnan(x) & ~np.isnan(y)
    x, y = x[m], y[m]
    if len(x) < 10:
        return np.nan, np.nan, np.nan, len(x)
    point = spearman(x, y)
    rs = np.random.default_rng(seed)
    out = np.empty(n_boot)
    for i in range(n_boot):
        idx = rs.integers(0, len(x), len(x))
        out[i] = spearman(x[idx], y[idx])
    lo, hi = np.nanpercentile(out, [2.5, 97.5])
    return float(point), float(lo), float(hi), len(x)


def bh_fdr(p):
    """Benjamini-Hochberg adjusted p-values."""
    p = np.asarray(p, float)
    ok = ~np.isnan(p)
    q = np.full(p.shape, np.nan)
    pp = p[ok]
    n = len(pp)
    if n == 0:
        return q
    order = np.argsort(pp)
    ranked = pp[order]
    adj = ranked * n / (np.arange(n) + 1.0)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    adj = np.clip(adj, 0, 1)
    out = np.empty(n)
    out[order] = adj
    q[ok] = out
    return q


def perm_p_delta(a, b, n_perm=2000, seed=RNG):
    """Two-sided permutation p-value for Cliff's delta."""
    a = np.asarray(a, float)
    a = a[~np.isnan(a)]
    b = np.asarray(b, float)
    b = b[~np.isnan(b)]
    if len(a) < 3 or len(b) < 3:
        return np.nan
    obs = abs(cliffs_delta(a, b))
    pool = np.concatenate([a, b])
    rs = np.random.default_rng(seed)
    cnt = 0
    for _ in range(n_perm):
        rs.shuffle(pool)
        if abs(cliffs_delta(pool[:len(a)], pool[len(a):])) >= obs:
            cnt += 1
    return float((cnt + 1.0) / (n_perm + 1.0))


def min_detectable_delta(n1, n2, alpha=0.05):
    """
    Smallest |Cliff's delta| a two-sided rank test can detect at 80% power with these group sizes.
    Normal approximation on the Mann-Whitney statistic; a planning figure, not a test.
    """
    if n1 < 3 or n2 < 3:
        return np.nan
    from scipy.stats import norm
    za, zb = norm.ppf(1 - alpha / 2), norm.ppf(0.80)
    se = np.sqrt((n1 + n2 + 1.0) / (3.0 * n1 * n2))
    return float(min(1.0, (za + zb) * se))


# ---------------------------------------------------------------- diagnostic model
def _design(d, cols, fit_rows=None):
    """Numeric design matrix over the valid-value mask, with a missingness indicator per column."""
    X = []
    names = []
    for c in cols:
        if c not in d.columns:
            continue
        v = pd.to_numeric(d[c], errors='coerce').astype(float).copy()
        v[~valid(d, c)] = np.nan
        X.append(v.values)
        names.append(c)
        if v.isna().any():
            X.append(v.isna().astype(float).values)
            names.append(c + '__isna')
    if not X:
        return np.zeros((len(d), 0)), []
    return np.column_stack(X), names


def cv_block_score(d, cols, y, n_splits=5, n_repeats=10, seed=RNG, C=1.0):
    """
    Out-of-fold deviance and AUC of a FIXED penalised logistic regression on these columns.

    Imputation (training-fold median) and standardisation (training-fold mean/sd) happen inside the
    fold, so no information crosses the fold boundary. Returns per-repeat arrays so the spread can
    be reported rather than a single point.
    """
    X, names = _design(d, cols)
    y = np.asarray(y, int)
    if X.shape[1] == 0 or len(np.unique(y)) < 2 or min(np.bincount(y)) < n_splits:
        return None
    cvs = RepeatedStratifiedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=seed)
    oof = np.full((n_repeats, len(y)), np.nan)
    for k, (tr, te) in enumerate(cvs.split(X, y)):
        rep = k // n_splits
        Xtr, Xte = X[tr].copy(), X[te].copy()
        med = np.nanmedian(Xtr, axis=0)
        med = np.where(np.isnan(med), 0.0, med)
        for j in range(Xtr.shape[1]):
            Xtr[np.isnan(Xtr[:, j]), j] = med[j]
            Xte[np.isnan(Xte[:, j]), j] = med[j]
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd = np.where(sd < 1e-12, 1.0, sd)
        Xtr, Xte = (Xtr - mu) / sd, (Xte - mu) / sd
        m = LogisticRegression(C=C, max_iter=5000, solver='lbfgs')
        m.fit(Xtr, y[tr])
        oof[rep, te] = m.predict_proba(Xte)[:, 1]
    dev, aucs = [], []
    for r in range(n_repeats):
        p = np.clip(oof[r], 1e-6, 1 - 1e-6)
        dev.append(float(-2.0 * np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))))
        aucs.append(auc(p[y == 1], p[y == 0]))
    return {'deviance': np.array(dev), 'auc': np.array(aucs), 'n_features': X.shape[1],
            'names': names, 'n': len(y), 'n_pos': int(y.sum())}


def nested_gain(d, base_cols, add_cols, y, **kw):
    """
    Incremental contribution of add_cols OVER base_cols, out of fold and paired by repeat.

    Returns the mean deviance improvement and AUC gain with a paired 95% interval across repeats.
    A positive deviance gain means the larger block predicts better out of fold. The interval is a
    spread over CV repeats on ONE dataset -- it is not a confidence interval for a new sample, and
    it does not settle whether the gain generalises. That is what the confirmatory experiment in the
    report is for.
    """
    b = cv_block_score(d, base_cols, y, **kw)
    f = cv_block_score(d, list(base_cols) + list(add_cols), y, **kw)
    if b is None or f is None:
        return None
    ddev = b['deviance'] - f['deviance']          # positive = the addition helps
    dauc = f['auc'] - b['auc']
    return {'base_dev': float(b['deviance'].mean()), 'full_dev': float(f['deviance'].mean()),
            'd_dev': float(ddev.mean()), 'd_dev_lo': float(np.percentile(ddev, 2.5)),
            'd_dev_hi': float(np.percentile(ddev, 97.5)),
            'base_auc': float(np.nanmean(b['auc'])), 'full_auc': float(np.nanmean(f['auc'])),
            'd_auc': float(np.nanmean(dauc)), 'd_auc_lo': float(np.nanpercentile(dauc, 2.5)),
            'd_auc_hi': float(np.nanpercentile(dauc, 97.5)),
            'k_base': b['n_features'], 'k_full': f['n_features'],
            'n': b['n'], 'n_pos': b['n_pos'],
            'frac_repeats_positive': float((ddev > 0).mean())}


def perm_nested_gain(d, base_cols, add_cols, y, n_perm=20, seed=RNG, **kw):
    """
    The same comparison with add_cols PERMUTED, repeated a few times. This is the reference a gain
    must beat: adding noise columns to a small sample can improve out-of-fold deviance by chance,
    and the amount it does is what this measures.
    """
    rs = np.random.default_rng(seed)
    d2 = d.copy()
    out = []
    for _ in range(n_perm):
        idx = rs.permutation(len(d2))
        for c in add_cols:
            if c in d2.columns:
                d2[c] = d2[c].values[idx]
                if 'avail_' + c in d2.columns:
                    d2['avail_' + c] = d2['avail_' + c].values[idx]
        g = nested_gain(d2, base_cols, add_cols, y, **kw)
        if g:
            out.append(g['d_dev'])
    if not out:
        return np.nan, np.nan
    return float(np.mean(out)), float(np.percentile(out, 95))


def binary_target(d, positive, negative=None):
    """y=1 for `positive`, y=0 for `negative` (or everything else); rows outside both are dropped."""
    if negative is None:
        m = pd.Series(True, index=d.index)
        y = (d.final_class == positive).astype(int)
    else:
        m = d.final_class.isin([positive, negative])
        y = (d.final_class == positive).astype(int)
    return d[m].reset_index(drop=True), y[m].reset_index(drop=True).values


def tax():
    """The Part I metric taxonomy (position, metric, kind, area)."""
    return pd.read_csv(os.path.join(EV, 'f02_metric_taxonomy.csv'), encoding='utf-8-sig')
