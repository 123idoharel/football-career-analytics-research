# -*- coding: utf-8 -*-
"""
_hist -- the historical (multi-season) candidate constructions, defined once.

THE PANEL'S SLOT CONVENTION, VERIFIED AGAINST SOURCE RECORDS
===========================================================
The enriched multi-season panel stores each window as per-season slots `_s1` .. `_s5`. The
convention is UNIFORM across every column family -- metrics, market value, minutes, tier, club
tier and the `tm_prior_*` transfer fees alike:

    `_s1` is the CUTOFF (most recent observed season) and `_s{depth}` is the OLDEST.

Verified against `data/_core/s05_classA_rs_panel.parquet`, the source research-season panel, by
matching each occupied slot's stored minutes to the source minutes for the research season that
`rs_s{N}` claims the slot holds: 36,670 slot-observations agree, 0 disagree, across both
classification versions and all four positions. `_s1` holds the highest research-season index in
12,261 of 12,261 rows and the lowest in 0. In the source panel `rs` ascends with calendar time
(rs=1 is the player's first qualifying season), and `slot_rs{N}` descends in calendar year, both
consistent with the same reading.

AN EARLIER READING OF THIS FILE WAS WRONG, AND THE WAY IT WENT WRONG IS WORTH KEEPING.
It verified the convention by joining `_multi` to `_single` on `pid` alone and found that
`xG per 90_s{depth}` matched the single-season value at 1.000 for every depth. That match is real
but means the opposite of what it looks like: the single-season dataset's window is the player's
FIRST qualifying season, which is exactly the multi window's OLDEST slot, so the 1.000 agreement
identifies `_s{depth}` as the oldest, not the cutoff. A pid-only join cannot establish a slot
convention because the two row sets do not share a window. Only the source records can, which is
why `season_map_check()` below re-derives it from them.

Because the convention is uniform there is no family-specific accessor: `cut()` serves metrics and
fees alike.

DESIGN RULES THE REVIEWER MADE BINDING
=====================================
  R3  ONE representation per position, not one per depth. Every construction below is therefore
      a single column, defined for every row of the panel.
  R4  Computable at TWO observed seasons wherever mathematically meaningful.
  R5  Do not require three or five seasons. Where a shallow history makes two constructions
      equivalent, DOCUMENT the redundancy instead of splitting the representation. `EQUIV_AT_2`
      records exactly which pairs collapse at depth 2, and k14 measures it.
  R6  Observed-season progression is not elapsed calendar time; both are carried.

LINEARITY, AND THE AGGREGATE-TREND IDENTITY
===========================================
Every development operator here -- last-minus-previous, last-minus-mean, and the ordinary
least-squares slope over the observed seasons -- is LINEAR. For any linear operator L,

    L(xG + xA) == L(xG) + L(xA)   exactly.

So a trend of `F001` (= xG + xA) is the sum of the trends of its components and carries nothing
beyond them; the same holds for `F009` (= Goals + Assists). A trend of `F046` (= xG / Shots) is
NOT a function of the component trends, because division is not linear. This is why the sum
constructions get no historical treatment and the ratio does. k14 verifies the identity
numerically rather than trusting the algebra.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

ENR = os.path.join('research', 'academic_research', 'full_research', 'feature_engineering',
                   'stage_01_data_construction', 'enriched', 'data')
VERS = ['classification_A', 'classification_B']
POSS = ['GK', 'DEF', 'MID', 'FWD']
DEPTHS = [2, 3, 5]
# the fee family runs the other way
FEE_FAMILY = ('tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur', 'tm_prior_max_fee_date',
              'tm_prior_last_paid_fee_eur')


def load_multi(ver, pos):
    return pd.read_parquet(os.path.join(ENR, ver, '%s_multi.parquet' % pos))


def raw_slots(d, base):
    """The stored slots in FILE order: column i is `_s{i+1}`, i.e. NEWEST first. Masked to NaN
    beyond each row's depth."""
    out = np.full((len(d), 5), np.nan)
    for i in range(5):
        c = '%s_s%d' % (base, i + 1)
        if c in d.columns:
            v = d[c]
            if pd.api.types.is_datetime64_any_dtype(v):
                v = v.view('int64').where(v.notna(), np.nan)
            out[:, i] = pd.to_numeric(v, errors='coerce').astype(float).values
    dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
    for i in range(5):
        out[i + 1 > dep, i] = np.nan
    return out


def series(d, base):
    """The per-season values in CHRONOLOGICAL order, OLDEST FIRST, as a (n, 5) array with NaN
    beyond each row's depth.

    The file stores slots newest-first, so this reverses the occupied prefix of each row. Every
    construction downstream -- and `nan_slope` in particular, which regresses against the column
    index as if it were time -- depends on this orientation. Getting it backwards silently
    reverses the sign of every development feature while leaving peaks and totals untouched,
    which is exactly what happened once.
    """
    raw = raw_slots(d, base)
    dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
    out = np.full_like(raw, np.nan)
    for dd in np.unique(dep):
        m = dep == dd
        out[m, :dd] = raw[m, :dd][:, ::-1]
    return out


def cut(d, base):
    """The CUTOFF value -- the most recent observed season. It is slot `_s1` for EVERY family."""
    return raw_slots(d, base)[:, 0]


def prev(d, base):
    """The value one observed season before the cutoff: slot `_s2`."""
    raw = raw_slots(d, base)
    dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
    return np.where(dep >= 2, raw[:, 1], np.nan)


def fee_cut(d, base):
    """Retained for call-site compatibility. The fee family follows the same convention as every
    other family, so this is `cut()`."""
    if ('%s_s1' % base) not in d.columns:
        return np.full(len(d), np.nan)
    return cut(d, base)


def season_map_check(d, core_panel):
    """Re-derive the slot convention from SOURCE records. Returns (agree, disagree, s1_newest,
    s1_oldest). The convention is never assumed anywhere; k13 calls this and asserts on it."""
    key = {(p, int(r)): m for p, r, m in
           core_panel[['pid', 'rs', 'minutes']].itertuples(index=False)}
    agree = dis = s1n = s1o = 0
    for _, g in d.iterrows():
        dep = int(g['depth'])
        rss = []
        for i in range(1, dep + 1):
            r = g.get('rs_s%d' % i)
            if r is None or not np.isfinite(r):
                continue
            rss.append(int(r))
            src = key.get((g['pid'], int(r)))
            if src is None:
                continue
            if np.isclose(src, g['minutes_s%d' % i], atol=0.5, equal_nan=True):
                agree += 1
            else:
                dis += 1
        if rss:
            s1n += int(rss[0] == max(rss))
            s1o += int(rss[0] == min(rss))
    return agree, dis, s1n, s1o


def hist_before(d, base):
    """The observed seasons STRICTLY BEFORE the cutoff. In chronological order the cutoff is the
    LAST occupied column, at index depth-1."""
    s = series(d, base)
    dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
    out = s.copy()
    out[np.arange(len(d)), dep - 1] = np.nan
    return out


def nan_slope(y):
    """Ordinary least-squares slope of each row against the observed-season index.

    This is the 'direction and strength' quantity the reviewer asked for in place of a count of
    positive changes: its SIGN is the direction of development and its MAGNITUDE is the average
    change per observed season. It is linear, it is defined from two points (where it equals the
    single change), and it needs no fitting beyond closed form.
    """
    n, k = y.shape
    x = np.arange(k, dtype=float)[None, :].repeat(n, axis=0)
    m = np.isfinite(y)
    cnt = m.sum(axis=1)
    xm = np.where(m, x, np.nan)
    ym = np.where(m, y, np.nan)
    mx = np.nanmean(xm, axis=1, keepdims=True)
    my = np.nanmean(ym, axis=1, keepdims=True)
    dx = np.where(m, xm - mx, 0.0)
    dy = np.where(m, ym - my, 0.0)
    den = (dx * dx).sum(axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        sl = (dx * dy).sum(axis=1) / den
    sl[(cnt < 2) | (den <= 0)] = np.nan
    return sl


def log1p_safe(v):
    v = np.asarray(v, float)
    out = np.full(v.shape, np.nan)
    ok = np.isfinite(v) & (v >= 0)
    out[ok] = np.log1p(v[ok])
    return out


# ----------------------------------------------------------------- Block A, economic
def a_features(d):
    f = {}
    mv = series(d, 'mv_end_eur')
    mv_cut, mv_prev = cut(d, 'mv_end_eur'), prev(d, 'mv_end_eur')
    peak = np.nanmax(mv, axis=1)                       # INCLUDING the current season, as directed
    with np.errstate(invalid='ignore', divide='ignore'):
        f['A1_mv_vs_peak'] = np.where(np.isfinite(peak) & (peak > 0), mv_cut / peak, np.nan)
    # recent development: proportional, so it is comparable across valuation levels
    f['A2_mv_log_change_recent'] = log1p_safe(mv_cut) - log1p_safe(mv_prev)
    # longer-term development: direction AND strength in one quantity
    f['A3_mv_log_slope'] = nan_slope(log1p_safe(mv))
    # time since the peak, in OBSERVED seasons (R6: calendar span is carried separately)
    dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
    pk_idx = np.full(len(d), np.nan)
    ok = np.isfinite(mv).any(axis=1)
    pk_idx[ok] = np.nanargmax(np.where(np.isfinite(mv), mv, -np.inf), axis=1)[ok]
    f['A4_seasons_since_peak'] = (dep - 1) - pk_idx
    # fee history -- read from the REVERSE-indexed family
    mxf = fee_cut(d, 'tm_prior_max_fee_eur')
    lstf = fee_cut(d, 'tm_prior_last_paid_fee_eur')
    cnt = fee_cut(d, 'tm_prior_paid_transfer_count')
    f['A5_max_fee_log'] = log1p_safe(mxf)
    f['A6_last_fee_log'] = log1p_safe(lstf)
    f['A7_paid_transfer_count'] = cnt
    # the date arrives as nanoseconds since epoch (raw_slots numericises datetimes)
    dt = fee_cut(d, 'tm_prior_max_fee_date')
    yr = pd.to_datetime(pd.Series(dt), unit='ns', errors='coerce').dt.year.values.astype(float)
    cut_year = pd.to_numeric(d['slot_rs1'], errors='coerce').values   # calendar year of the cutoff
    with np.errstate(invalid='ignore'):
        f['A8_years_since_max_fee'] = np.where(np.isfinite(yr), cut_year - yr, np.nan)
    return f


# ----------------------------------------------------------------- Block B, performance
def b_features(d, metrics):
    f = {}
    for mname, short in metrics:
        if ('%s_s1' % mname) not in d.columns:
            continue
        s = series(d, mname)
        c, p = cut(d, mname), prev(d, mname)
        before = hist_before(d, mname)
        f['B1_%s_vs_prev' % short] = c - p
        f['B2_%s_vs_peak' % short] = c - np.nanmax(s, axis=1)
        f['B3_%s_vs_mean_prior' % short] = c - np.nanmean(before, axis=1)
        f['B4_%s_slope' % short] = nan_slope(s)
    return f


# ----------------------------------------------------------------- Block C, competitive
def c_features(d):
    """Tiers are ORDINAL and the reviewer forbade assuming equal distances between adjacent
    levels, so no construction here subtracts one tier from another. The admissible statements
    are membership ('is the player at the best level he has reached?'), accumulated exposure at
    his OWN best level, and the SIGN pattern of his movement."""
    f = {}
    dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(int)
    mins = series(d, 'minutes')
    for base, tag in [('tier', 'league'), ('club_tier', 'club')]:
        if ('%s_s1' % base) not in d.columns:
            continue
        t = series(d, base)
        tc = cut(d, base)
        best = np.nanmin(t, axis=1)                    # LOWER IS STRONGER
        f['C1_at_best_%s' % tag] = np.where(np.isfinite(tc) & np.isfinite(best),
                                            (tc <= best).astype(float), np.nan)
        # exposure accumulated at the player's OWN best level -- not at tier 1
        at_best = np.isfinite(t) & np.isfinite(best[:, None]) & (t <= best[:, None])
        num = np.nansum(np.where(at_best, mins, 0.0), axis=1)
        den = np.nansum(np.where(np.isfinite(mins), mins, 0.0), axis=1)
        with np.errstate(invalid='ignore', divide='ignore'):
            f['C2_minutes_share_at_best_%s' % tag] = np.where(den > 0, num / den, np.nan)
        f['C3_seasons_share_at_best_%s' % tag] = np.where(
            dep > 0, at_best.sum(axis=1) / dep.astype(float), np.nan)
        # direction, as a sign summary rather than a distance
        dif = np.diff(t, axis=1)
        imp = np.nansum(dif < 0, axis=1)               # moved to a STRONGER level
        dec = np.nansum(dif > 0, axis=1)
        f['C4_%s_net_direction' % tag] = np.where(dep >= 2, (imp - dec).astype(float), np.nan)
        f['C5_ever_improved_%s' % tag] = np.where(dep >= 2, (imp > 0).astype(float), np.nan)
    return f


# ----------------------------------------------------------------- Block D, exposure
def d_features(d):
    f = {}
    mins = series(d, 'minutes')
    c, p = cut(d, 'minutes'), prev(d, 'minutes')
    f['D1_minutes_vs_prev'] = c - p
    f['D2_minutes_vs_mean_prior'] = c - np.nanmean(hist_before(d, 'minutes'), axis=1)
    f['D3_minutes_slope'] = nan_slope(mins)
    f['D4_minutes_total'] = np.nansum(np.where(np.isfinite(mins), mins, 0.0), axis=1)
    f['D5_minutes_worst_season'] = np.nanmin(mins, axis=1)
    return f


# ----------------------------------------------------------------- depth / time bookkeeping (R6)
def depth_features(d):
    dep = pd.to_numeric(d['depth'], errors='coerce').values.astype(float)
    first = pd.to_numeric(d['slot_rs1'], errors='coerce').values
    idx = np.clip(dep.astype(int), 1, 5)
    oldest = np.array([pd.to_numeric(d['slot_rs%d' % i], errors='coerce').values[k]
                       for k, i in enumerate(idx)])
    span = first - oldest
    return {'Z1_observed_seasons': dep,
            'Z2_calendar_span': span,
            'Z3_has_gap': np.where(np.isfinite(span), (span > (dep - 1)).astype(float), np.nan)}


# pairs that become the SAME quantity when only two seasons are observed (R5)
EQUIV_AT_2 = [
    ('A2_mv_log_change_recent', 'A3_mv_log_slope',
     'with two seasons the slope IS the single log change'),
    ('B1_{m}_vs_prev', 'B3_{m}_vs_mean_prior',
     'with two seasons the prior mean is the single prior value'),
    ('B1_{m}_vs_prev', 'B4_{m}_slope',
     'with two seasons the slope IS the single change'),
    ('D1_minutes_vs_prev', 'D2_minutes_vs_mean_prior', 'same reason as B1/B3'),
    ('D1_minutes_vs_prev', 'D3_minutes_slope', 'same reason as B1/B4'),
]
