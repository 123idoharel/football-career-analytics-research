# -*- coding: utf-8 -*-
"""
Historical-window machinery for the market-value multi-season setting.

Three facts this module encodes, each of which is VERIFIED by `m26_hist_structure.py` before any
construction is measured, rather than assumed:

  1.  `_s1` is the CUTOFF season and `_s{depth}` the oldest, for every column family -- metrics,
      market value, minutes, tier, club tier and the `tm_prior_*` transfer fields alike.  The
      career-classification study published a specification claiming two opposing conventions,
      withdrew it, and had to invert the sign of every directional result.  Nothing here reads a
      slot until m26 has matched the slots against the single-season frame.

  2.  The market-value panel carries depths 2, 3, 4 and 5.  Classification had no depth-4 window.
      Any construction defined here must be a single column present at every depth; it is the
      VALUES that thin out, never the column set.

  3.  Time runs from `_s{depth}` to `_s1`.  `chrono()` reverses the occupied prefix so every
      directional construction sees it that way.  Reading slots in file order silently inverts
      the sign of every change, slope and recency feature while leaving peaks and totals
      untouched -- which is precisely the failure mode that is hard to notice.

No model is fitted here, nothing is imputed and nothing is selected.  The slope is closed-form.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

MAX_SLOTS = 5
SLOTS = list(range(1, MAX_SLOTS + 1))


def slot_cols(base, n=MAX_SLOTS):
    return ['%s_s%d' % (base, k) for k in range(1, n + 1)]


def present(d, base):
    """True where the family exists in the frame at all."""
    return all(c in d.columns for c in slot_cols(base))


def raw(d, base, numeric=True):
    """The slot matrix in FILE order: column k-1 is `_s{k}`, so column 0 is the cutoff season.

    Values are masked by the family's own availability indicator wherever the frame carries one,
    through the same `M.valid` rule the single-season work uses.
    """
    cols = slot_cols(base)
    out = np.full((len(d), MAX_SLOTS), np.nan)
    for j, c in enumerate(cols):
        if c not in d.columns:
            continue
        ok = M.valid(d, c).to_numpy()
        v = pd.to_numeric(d[c], errors='coerce').to_numpy(float) if numeric \
            else d[c].to_numpy()
        out[:, j] = np.where(ok, v, np.nan)
    return out


def chrono(d, base, numeric=True):
    """The slot matrix in CHRONOLOGICAL order, left-padded with NaN.

    Column `MAX_SLOTS-1` is always the cutoff season; column `MAX_SLOTS-depth` is the oldest
    observed season; everything to the left of that is NaN.  A construction that reads this
    matrix sees time running forwards and cannot invert a sign by accident.
    """
    return raw(d, base, numeric)[:, ::-1]


def depth(d):
    return pd.to_numeric(d['depth'], errors='coerce').to_numpy(float)


#  ---------------------------------------------------------------------------------------------
#  The operators.  Each takes a CHRONOLOGICAL matrix and returns one column.
#  ---------------------------------------------------------------------------------------------

def cur(V):
    """The cutoff season's value."""
    return V[:, -1].copy()


def prev(V):
    """The previous OBSERVED season's value -- the last non-NaN before the cutoff column."""
    out = np.full(V.shape[0], np.nan)
    body = V[:, :-1]
    ok = np.isfinite(body)
    has = ok.any(axis=1)
    idx = body.shape[1] - 1 - np.argmax(ok[:, ::-1], axis=1)
    out[has] = body[np.arange(V.shape[0])[has], idx[has]]
    return out


def vs_prev(V):
    return cur(V) - prev(V)


def mean_prior(V):
    body = V[:, :-1]
    with np.errstate(invalid='ignore'):
        return np.where(np.isfinite(body).any(axis=1), np.nanmean(body, axis=1), np.nan)


def vs_mean_prior(V):
    return cur(V) - mean_prior(V)


def peak(V, higher_is_better=True):
    with np.errstate(invalid='ignore'):
        return np.nanmax(V, axis=1) if higher_is_better else np.nanmin(V, axis=1)


def vs_peak(V, higher_is_better=True):
    """Signed distance from the player's own best season; 0 means he is at it.

    Direction is respected: for a metric where lower is better the peak is the minimum and the
    construction is negated, so 0 always means "at his own best" and negative "short of it".
    """
    sign = 1.0 if higher_is_better else -1.0
    return sign * (cur(V) - peak(V, higher_is_better))


def trough(V, higher_is_better=True):
    with np.errstate(invalid='ignore'):
        return np.nanmin(V, axis=1) if higher_is_better else np.nanmax(V, axis=1)


def slope(V):
    """Closed-form OLS slope of the series on the OBSERVED-SEASON index.

    The index counts observed seasons, not calendar years, so a gap season does not stretch the
    denominator.  `E2_calendar_span` is what records elapsed time; keeping them separate is the
    same decision the classification specification took.
    """
    n, k = V.shape
    out = np.full(n, np.nan)
    ok = np.isfinite(V)
    cnt = ok.sum(axis=1)
    #  chronological position among the OBSERVED seasons: 0, 1, 2, ... left to right
    pos = np.cumsum(ok, axis=1) - 1.0
    use = cnt >= 2
    X = np.where(ok, pos, np.nan)
    Y = np.where(ok, V, np.nan)
    with np.errstate(invalid='ignore'):
        xm = np.nanmean(X, axis=1)
        ym = np.nanmean(Y, axis=1)
        dx = X - xm[:, None]
        dy = Y - ym[:, None]
        num = np.nansum(dx * dy, axis=1)
        den = np.nansum(dx * dx, axis=1)
    good = use & (den > 0)
    out[good] = num[good] / den[good]
    return out


def seasons_since_peak(V, higher_is_better=True):
    """Observed seasons elapsed since the player's own best season; 0 means the peak is now.

    Where the extremum is attained in several seasons the MOST RECENT occurrence is used.  A
    player who reached a level, dipped and returned to exactly it is at his peak now, not several
    seasons past it -- and `numpy.nanargmax` returns the earliest occurrence, so the last matching
    position is located explicitly.
    """
    n = V.shape[0]
    out = np.full(n, np.nan)
    ok = np.isfinite(V)
    cnt = ok.sum(axis=1)
    best = peak(V, higher_is_better)
    at = ok & np.isclose(V, best[:, None], rtol=0, atol=0, equal_nan=False)
    has = cnt >= 1
    #  position among observed seasons, counting from the cutoff backwards
    pos_from_end = np.cumsum(ok[:, ::-1], axis=1)[:, ::-1] - 1.0
    big = np.where(at, pos_from_end, np.nan)
    with np.errstate(invalid='ignore'):
        out = np.where(has, np.nanmin(big, axis=1), np.nan)
    return out


def share_at(V, flag):
    """Share of observed seasons satisfying a boolean condition (NaN-aware)."""
    ok = np.isfinite(V)
    cnt = ok.sum(axis=1)
    hit = (flag & ok).sum(axis=1)
    return np.where(cnt > 0, hit / np.maximum(cnt, 1), np.nan)


def weighted_share(V, weight, flag):
    """Share of a window total (e.g. minutes) accumulated in the seasons satisfying `flag`."""
    ok = np.isfinite(V) & np.isfinite(weight)
    tot = np.where(ok, weight, 0.0).sum(axis=1)
    hit = np.where(ok & flag, weight, 0.0).sum(axis=1)
    return np.where(tot > 0, hit / tot, np.nan)


#  ---------------------------------------------------------------------------------------------
#  The cutoff season, in single-season shape
#  ---------------------------------------------------------------------------------------------
META = ['pid', 'season', 'season_end', 'split', 'depth', 'n_gap_years', 'span_years',
        'mv_anchor_comp', 'y_1', 'y_2', 'y_3', 'has_t1', 'has_t2', 'has_t3', 'obs_id']


def cutoff_frame(d, pos):
    """A single-season-shaped frame holding the CUTOFF season of every multi-season row.

    This is what makes "preserve the approved single-season representation as the current-season
    component" a mechanical fact rather than a promise: the approved engineered definitions and
    the approved raw inputs are rebuilt from `_s1` by exactly the code that built them in the
    single-season round, so a historical construction can be screened against the same approved
    vocabulary it would have to complement.

    Availability masking is applied here, so the result carries no `avail_` columns and `M.valid`
    on it reduces to "not null", which is correct for an already-masked frame.
    """
    out = {}
    for c in M.inputs(pos, 'single'):
        s1 = '%s_s1' % c
        if s1 in d.columns:
            ok = M.valid(d, s1).to_numpy()
            v = d[s1]
            out[c] = v.where(pd.Series(ok, index=d.index))
        elif c in d.columns:
            ok = M.valid(d, c).to_numpy()
            out[c] = d[c].where(pd.Series(ok, index=d.index))
    for c in META:
        if c in d.columns:
            out[c] = d[c]
        elif '%s_s1' % c in d.columns:
            out[c] = d['%s_s1' % c]
    f = pd.DataFrame(out, index=d.index)
    return f


def logm(V):
    """Elementwise natural log, with non-positive values treated as absent rather than -inf."""
    return np.log(np.where(np.isfinite(V) & (V > 0), V, np.nan))
