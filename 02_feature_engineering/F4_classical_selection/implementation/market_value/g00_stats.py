# -*- coding: utf-8 -*-
"""
g00 -- the two relevance statistics that are defined here rather than imported.

Kept in a module of their own so the measurement pass and the comparison use the same
code and neither has to execute the other as an import side effect.
"""
import numpy as np
import pandas as pd

BINS = 10
MIN_GROUP = 10          # the classification pooling floor for categorical levels


def eta_corrected(groups, y):
    """Bias-corrected correlation ratio of `y` across `groups`, on the correlation scale.

        eta2 = SS_between / SS_total
        eps2 = (SS_between - (k - 1) * MS_within) / SS_total      <- the bias correction
        eta  = sqrt(max(eps2, 0))

    `eps2` is the standard small-sample correction (Kelley 1935): under independence the
    uncorrected eta2 has expectation (k-1)/(n-1) rather than zero, which at ten bins and these
    sample sizes is not negligible relative to the thresholds under discussion.  Returning the
    square root puts it on the same scale as a correlation coefficient, which is what makes one
    threshold vector meaningful for both measures.

    Returns (eta, eta2, eps2, k).
    """
    y = np.asarray(y, float)
    n = len(y)
    if n < 3 * BINS:
        return (np.nan,) * 4
    gm = y.mean()
    sst = float(((y - gm) ** 2).sum())
    if sst <= 0:
        return (np.nan,) * 4
    ssb, k = 0.0, 0
    for g in pd.unique(groups):
        m = groups == g
        c = int(m.sum())
        if c < 2:
            continue
        ssb += c * (y[m].mean() - gm) ** 2
        k += 1
    if k < 2:
        return (np.nan,) * 4
    ssw = sst - ssb
    msw = ssw / max(n - k, 1)
    eta2 = ssb / sst
    eps2 = (ssb - (k - 1) * msw) / sst
    return (float(np.sqrt(max(eps2, 0.0))), float(eta2), float(eps2), k)


def feature_groups(v, is_cat):
    """Groups of the FEATURE: its own categories, its distinct values, or deciles.

    Three cases, in order:

      unordered categorical      its own levels, with thin levels pooled.

      few DISTINCT VALUES        the distinct values themselves.  Quantile grouping a discrete
      (<= BINS)                  feature is wrong in two ways: it merges adjacent levels of an
                                 ordinal arbitrarily, and where one value holds most of the mass
                                 it collapses to a SINGLE bin, which makes the correlation ratio
                                 undefined for a feature on which it is perfectly well defined --
                                 a binary feature has two groups, not none.

      otherwise                  deciles, with duplicate edges dropped; if that still yields
                                 fewer than two groups, fall back to the distinct values.
    """
    if is_cat:
        s = pd.Series(v).astype('object')
        cnt = s.value_counts()
        keep = set(cnt[cnt >= MIN_GROUP].index)
        return s.where(s.isin(keep), other='__pooled__').to_numpy()
    s = pd.Series(v)
    if s.nunique(dropna=True) <= BINS:
        return s.astype(str).to_numpy()
    try:
        g = pd.qcut(s, BINS, duplicates='drop').astype(str).to_numpy()
    except (ValueError, IndexError):
        return s.astype(str).to_numpy()
    if len(pd.unique(g)) < 2:
        return s.astype(str).to_numpy()
    return g


