# -*- coding: utf-8 -*-
"""
Shared helpers for the EXTENDED round (m11 onward).

Kept separate from `_mv.py` so that the first round's verified measurements are not disturbed.
Three things live here:

  * `discordant_exact`  -- the true discordant-pair proportion in the presence of ties, which
    `(1 - tau_b)/2` is NOT.  The first round used that expression and called it a discordant
    share; with the heavy tie mass in this data (a coarse valuation grid, zero-inflated metrics)
    the two differ materially.  Both are reported from here on.
  * `league_reference`  -- the per-league reference valuation, with the trailing-window rule that
    keeps it temporally valid.
  * `ols_slope`         -- a descriptive least-squares slope, used only to separate genuine
    reversion from the coupling the target definition introduces.  Nothing is fitted for
    prediction and nothing is evaluated out of sample.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

import _mv as M


# ---------------------------------------------------------------------------------------------
#  ties
# ---------------------------------------------------------------------------------------------
def _tiepairs(counts):
    c = np.asarray(counts, dtype=float)
    return float((c * (c - 1) / 2).sum())


def discordant_exact(x, y):
    """Return (discordant share of ALL pairs, share of pairs that are comparable, tau_b).

    tau_b = (C - D) / sqrt((n0 - n1)(n0 - n2)), and the pair budget decomposes as
        n0 = C + D + n1 + n2 - n3
    with n1 the pairs tied in x, n2 the pairs tied in y and n3 the pairs tied in both.  Those
    three tie counts are computable in O(n log n), so C and D follow exactly without forming
    the O(n^2) pair matrix.

    `(1 - tau_b)/2` equals D/(C+D) only when there are no ties at all.  Here it does not.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    n = x.size
    if n < 3:
        return np.nan, np.nan, np.nan
    tau = stats.kendalltau(x, y, variant='b').statistic
    if not np.isfinite(tau):
        return np.nan, np.nan, np.nan
    n0 = n * (n - 1) / 2.0
    n1 = _tiepairs(pd.Series(x).value_counts().to_numpy())
    n2 = _tiepairs(pd.Series(y).value_counts().to_numpy())
    n3 = _tiepairs(pd.DataFrame({'x': x, 'y': y}).groupby(['x', 'y']).size().to_numpy())
    cmd = tau * np.sqrt(max(n0 - n1, 0.0) * max(n0 - n2, 0.0))   # C - D
    cpd = n0 - n1 - n2 + n3                                      # C + D
    d = (cpd - cmd) / 2.0
    return float(d / n0), float(cpd / n0), float(tau)


def tie_mass(v):
    """Share of all pairs that are tied in v -- how much of the ordering the field cannot see."""
    v = np.asarray(v, dtype=float)
    v = v[np.isfinite(v)]
    n = v.size
    if n < 2:
        return np.nan
    n0 = n * (n - 1) / 2.0
    return float(_tiepairs(pd.Series(v).value_counts().to_numpy()) / n0)


# ---------------------------------------------------------------------------------------------
#  the league reference
# ---------------------------------------------------------------------------------------------
LEAGUE = 'mv_anchor_comp'      # the competition the valuation is anchored in (supporting field)


LEAGUE_LEVELS = ('league_window', 'league_all_prior', 'tier_season', 'tier')
LEAGUE_ONLY = ('league_window', 'league_all_prior')


def league_reference(d, value='mv_season_end_eur', window=None, min_n=30, log=True,
                     levels=LEAGUE_LEVELS):
    """Median reference valuation of the player's own league, and which rule supplied it.

    The reference for a row in season Y is the median over OTHER DEVELOPMENT ROWS of the same
    league in seasons <= Y (a trailing window of `window` seasons, or all prior seasons when
    `window` is None).  Seasons after Y are never consulted, so the quantity is temporally
    valid: a row from 2016 is referenced only against 2015-2016.

    Leagues too thin to support a median fall back, in order:
        league trailing window  ->  league, all seasons at or before Y  ->  tier x season  ->  tier
    `min_n` is the floor each level must clear.  The level actually used is returned alongside,
    so the fallback rate is a measured quantity rather than an assumption.

    `levels` restricts which of the four rules may supply a reference.  Passing `LEAGUE_ONLY`
    removes the two League-Tier levels entirely, so a row whose own league cannot support a
    median is left UNDEFINED rather than silently referenced against a different quantity.  That
    is the rule the round-four review fixed for A5: the reference is the actual league, and where
    there is no league reference there is no feature value.  The default keeps the four-level
    behaviour so earlier measurements reproduce unchanged.

    Returns (reference Series, rule Series).
    """
    v = M.valid(d, value)
    lv = np.log(d[value].to_numpy(dtype=float), where=v.to_numpy(),
                out=np.full(len(d), np.nan)) if log else d[value].to_numpy(dtype=float)
    lv = pd.Series(np.where(v.to_numpy(), lv, np.nan), index=d.index)

    seasons = np.sort(d['season'].unique())
    ref = pd.Series(np.nan, index=d.index, dtype=float)
    rule = pd.Series('', index=d.index, dtype=object)

    tier_ok = M.valid(d, 'tier')
    for s in seasons:
        lo = -np.inf if window is None else s - window + 1
        hist = (d['season'] <= s) & (d['season'] >= lo)
        rows = d.index[d['season'] == s]
        if not len(rows):
            continue
        #  level 1 and 2: the player's own league
        g1 = lv[hist].groupby(d.loc[hist, LEAGUE], observed=True)
        m1, c1 = g1.median(), g1.size()
        hist_all = d['season'] <= s
        g2 = lv[hist_all].groupby(d.loc[hist_all, LEAGUE], observed=True)
        m2, c2 = g2.median(), g2.size()
        #  level 3 and 4: the approved context ordinal
        g3 = lv[hist_all & tier_ok].groupby(
            [d.loc[hist_all & tier_ok, 'tier'], d.loc[hist_all & tier_ok, 'season']],
            observed=True)
        m3, c3 = g3.median(), g3.size()
        g4 = lv[hist_all & tier_ok].groupby(d.loc[hist_all & tier_ok, 'tier'], observed=True)
        m4, c4 = g4.median(), g4.size()

        comp = d.loc[rows, LEAGUE]
        tr = d.loc[rows, 'tier']
        take = pd.Series(np.nan, index=rows, dtype=float)
        rl = pd.Series('', index=rows, dtype=object)

        for level, (med, cnt, key, tag) in enumerate([
                (m1, c1, comp, 'league_window'),
                (m2, c2, comp, 'league_all_prior'),
                (m3, c3, pd.MultiIndex.from_arrays([tr, pd.Series(s, index=rows)]),
                 'tier_season'),
                (m4, c4, tr, 'tier')]):
            if tag not in levels:
                continue
            need = take.isna()
            if not need.any():
                break
            k = key[need] if not isinstance(key, pd.MultiIndex) else key[need.to_numpy()]
            got = pd.Series(med.reindex(k).to_numpy(), index=take.index[need])
            n_ok = pd.Series(cnt.reindex(k).to_numpy(), index=take.index[need])
            use = got.notna() & (n_ok >= min_n)
            take.loc[use.index[use]] = got[use]
            rl.loc[use.index[use]] = tag
        ref.loc[rows] = take
        rule.loc[rows] = rl
    return ref, rule


def group_reference(d, by, value='mv_season_end_eur', min_n=10, log=True, trailing=True):
    """Median of `value` within each level of `by`, over development rows of seasons <= Y.

    The companion of `league_reference` for a grouping that needs no fallback ladder.  With
    `trailing=False` the reference is taken over every development row regardless of season,
    which is what round one did and what the round-four review corrected: a reference computed
    over all seasons lets a 2016 row be positioned against 2021 prices, which is information the
    row could not have had.  Both forms are produced here so the size of that leak is measured
    rather than asserted.

    Returns (reference Series, usable-count Series).
    """
    v = M.valid(d, value) & M.valid(d, by)
    lv = pd.Series(np.where(v.to_numpy(),
                            np.log(d[value].to_numpy(dtype=float),
                                   where=v.to_numpy(), out=np.full(len(d), np.nan))
                            if log else d[value].to_numpy(dtype=float), np.nan), index=d.index)
    key = d[by].astype('Int64').astype(str)
    ref = pd.Series(np.nan, index=d.index, dtype=float)
    cnt = pd.Series(0, index=d.index, dtype=float)
    if not trailing:
        g = lv.groupby(key, observed=True)
        m, c = g.median(), g.size()
        return (pd.Series(m.reindex(key).to_numpy(), index=d.index),
                pd.Series(c.reindex(key).to_numpy(), index=d.index).astype(float))
    for s in np.sort(d['season'].unique()):
        hist = d['season'] <= s
        rows = d.index[d['season'] == s]
        if not len(rows):
            continue
        g = lv[hist].groupby(key[hist], observed=True)
        m, c = g.median(), g.size()
        k = key.loc[rows]
        got = pd.Series(m.reindex(k).to_numpy(), index=rows)
        n_ok = pd.Series(c.reindex(k).to_numpy(), index=rows).astype(float)
        ref.loc[rows] = got.where(n_ok >= min_n)
        cnt.loc[rows] = n_ok
    return ref, cnt


# ---------------------------------------------------------------------------------------------
#  descriptive slope
# ---------------------------------------------------------------------------------------------
def ols_slope(x, y):
    """Least-squares slope of y on x, as a descriptive summary. NaNs dropped jointly."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        return np.nan
    x, y = x[ok], y[ok]
    xm, ym = x.mean(), y.mean()
    den = ((x - xm) ** 2).sum()
    return float(((x - xm) * (y - ym)).sum() / den) if den > 0 else np.nan


# ---------------------------------------------------------------------------------------------
#  the professional vocabulary, grouped
# ---------------------------------------------------------------------------------------------
FAMILY = {
    'progression': [
        'Progressive passes per 90', 'Accurate progressive passes, %', 'Progressive runs per 90',
        'Dribbles per 90', 'Successful dribbles, %', 'Accelerations per 90',
        'Passes to final third per 90', 'Accurate passes to final third, %',
        'Through passes per 90', 'Accurate through passes, %',
        'Smart passes per 90', 'Accurate smart passes, %', 'Deep completions per 90'],
    'creation': [
        'xA per 90', 'Key passes per 90', 'Shot assists per 90', 'Assists per 90',
        'Second assists per 90', 'Third assists per 90', 'Deep completed crosses per 90',
        'Passes to penalty area per 90', 'Accurate passes to penalty area, %',
        'Crosses per 90', 'Accurate crosses, %', 'Crosses from left flank per 90',
        'Accurate crosses from left flank, %', 'Crosses from right flank per 90',
        'Accurate crosses from right flank, %', 'Crosses to goalie box per 90'],
    'finishing': [
        'xG per 90', 'Goals per 90', 'Non-penalty goals per 90', 'Shots per 90',
        'Shots on target, %', 'Goal conversion, %', 'Touches in box per 90',
        'Head goals per 90', 'Penalties taken', 'Penalty conversion, %',
        'Successful attacking actions per 90'],
    'passing': [
        'Passes per 90', 'Accurate passes, %', 'Forward passes per 90',
        'Accurate forward passes, %', 'Back passes per 90', 'Accurate back passes, %',
        'Long passes per 90', 'Accurate long passes, %', 'Short / medium passes per 90',
        'Accurate short / medium passes, %', 'Vertical passes per 90',
        'Accurate vertical passes, %', 'Average pass length, m', 'Average long pass length, m',
        'Received passes per 90', 'Received long passes per 90'],
    'defending': [
        'Successful defensive actions per 90', 'Interceptions per 90', 'PAdj Interceptions',
        'Sliding tackles per 90', 'PAdj Sliding tackles', 'Shots blocked per 90',
        'Defensive duels per 90', 'Defensive duels won, %', 'Fouls per 90',
        'Yellow cards per 90'],
    'duels': [
        'Duels per 90', 'Duels won, %', 'Aerial duels per 90', 'Aerial duels won, %',
        'Offensive duels per 90', 'Offensive duels won, %', 'Fouls suffered per 90'],
    'goalkeeping': [
        'Save rate, %', 'Prevented goals per 90', 'Conceded goals per 90', 'xG against per 90',
        'Shots against per 90', 'clean_sheet_rate', 'Exits per 90',
        'Back passes received as GK per 90'],
}
OF_FAMILY = {m: f for f, ms in FAMILY.items() for m in ms}


def rank(v):
    return pd.Series(v).rank().to_numpy(float)


def partial_rho(x, y, Z):
    """Spearman of x and y after removing, in rank space, the linear part of each covariate.

    Z is a list of covariate arrays.  Non-finite rows are dropped jointly first: lstsq raises
    on any NaN, which is how this was first discovered.
    """
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    Z = [np.asarray(z, float) for z in Z]
    ok = np.isfinite(x) & np.isfinite(y)
    for z in Z:
        ok &= np.isfinite(z)
    if ok.sum() < 50:
        return np.nan
    rx, ry = rank(x[ok]), rank(y[ok])
    A = np.column_stack([np.ones(int(ok.sum()))] + [rank(z[ok]) for z in Z])
    bx = np.linalg.lstsq(A, rx, rcond=None)[0]
    by = np.linalg.lstsq(A, ry, rcond=None)[0]
    return M.pearson(rx - A @ bx, ry - A @ by)
