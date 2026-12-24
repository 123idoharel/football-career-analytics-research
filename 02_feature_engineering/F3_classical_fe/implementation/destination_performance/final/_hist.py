# -*- coding: utf-8 -*-
"""
_hist -- the approved HISTORICAL definitions. Side-effect free: importing this module computes
nothing and writes nothing, so the build script, the validator and the document generator can all
import it.

Approved 2026-12-24. Four professional operators per source metric -- `vs_mean_prior` excluded at
approval -- over the approved metric inventory, plus the two combined peak constructions, seven
economic constructions, three league-development constructions and three playing-time
constructions. Block E is excluded; `depth` is retained as metadata only.

Slot convention of the multi-season frames: `_s1` is the CUTOFF season (the source season, the
last before the move) and `_s2` ... `_s5` go back in time, with `depth` giving how many are
populated. Every construction here reads only those slots, so nothing is drawn from the
destination season.

    GK 49 · DEF 71 · MID 71 · FWD 59
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    'eda', 'scripts'))

import numpy as np

import _dp as D

MAXD = 5

#  the four approved professional operators, in a fixed order.  `vs_mean_prior` is NOT here:
#  it was excluded at approval, which keeps the four-operator structure of the previous two
#  objectives while substituting the multi-season mean for their `vs_mean_prior`.
OPS = ['mean', 'vs_prev', 'vs_peak', 'slope']

OP_FORMULA = {
    'mean': 'mean( v_s1 ... v_s<depth> )',
    'vs_prev': 'v_s1 - v_s2',
    'vs_peak': 'min( v_s1 - max(v_s1 ... v_s<depth>), 0 )',
    'slope': 'OLS slope of v on the observed-season index (chronological)',
}
OP_MEANING = {
    'mean': 'the multi-season average -- the best available estimate of the level',
    'vs_prev': 'the most recent step, in full, including its noise',
    'vs_peak': 'the cutoff season against the best the player has reached; 0 = at his own best',
    'slope': 'the direction and rate of change across the whole observed window',
}

#  the shared vocabularies.  Outfield: the market-value objective's output quartet, carried for
#  every outfield position whether or not it is that position's own scoring metric, so that a
#  feature means the same thing everywhere it appears.  Goalkeeper: the distribution trio, which
#  replaces the market-value shot-stopping pair because THIS objective scores keepers on
#  distribution and sweeping volume, not on shot-stopping.
QUARTET = ['xG per 90', 'xA per 90', 'Goals per 90', 'Assists per 90']
GKTRIO = ['Long passes per 90', 'Short / medium passes per 90', 'Vertical passes per 90']

#  the two combined peak-relative constructions, taken verbatim from the market-value objective
#  INCLUDING the order of operations: sum the components WITHIN each season, then take the peak
#  of the SUM.  A maximum is not linear, so this is not redundant with the parts.
COMBINED = [('HG_T1_vs_peak', 'xG + xA per 90', ['xG per 90', 'xA per 90']),
            ('HG_D2_vs_peak', 'Goals + Assists per 90', ['Goals per 90', 'Assists per 90'])]

EXPECTED = {'GK': 49, 'DEF': 71, 'MID': 71, 'FWD': 59}
SINGLE_VECTOR = {'GK': 46, 'DEF': 109, 'MID': 112, 'FWD': 107}
MULTI_VECTOR = {p: SINGLE_VECTOR[p] + EXPECTED[p] for p in ('GK', 'DEF', 'MID', 'FWD')}


def slots(name):
    return ['%s_s%d' % (name, i) for i in range(1, MAXD + 1)]


def inventory(pos):
    """(scoring metrics, shared vocabulary) for one position, in a fixed order.

    The scoring metrics are the position's own prediction targets -- the quantities the approved
    transfer structure scores that position on, and the stronger group in the metric screen at
    every position.  The shared vocabulary is carried only where it is not already a scoring
    metric, so no metric is ever counted twice.
    """
    scoring = [t[2:] for t in D.targets(pos, 'multi')]
    shared = GKTRIO if pos == 'GK' else [m for m in QUARTET if m not in scoring]
    return scoring, shared


def matrix(d, name):
    """(n, MAXD) array of one slotted field; column 0 is the cutoff season."""
    out = np.full((len(d), MAXD), np.nan)
    for i, c in enumerate(slots(name)):
        if c in d.columns:
            out[:, i] = D.num(d[c])
    return out


def _mean(A):
    n = np.isfinite(A).sum(axis=1)
    with np.errstate(invalid='ignore'):
        return np.where(n > 0, np.nanmean(np.where(np.isfinite(A), A, np.nan), axis=1), np.nan)


def _max(A):
    n = np.isfinite(A).sum(axis=1)
    with np.errstate(invalid='ignore'):
        v = np.where(n > 0, np.nanmax(np.where(np.isfinite(A), A, -np.inf), axis=1), np.nan)
    return np.where(np.isfinite(v), v, np.nan)


def _min(A):
    n = np.isfinite(A).sum(axis=1)
    with np.errstate(invalid='ignore'):
        v = np.where(n > 0, np.nanmin(np.where(np.isfinite(A), A, np.inf), axis=1), np.nan)
    return np.where(np.isfinite(v), v, np.nan)


def _slope(V):
    """OLS slope on the CHRONOLOGICAL observed-season index.

    Slots run newest-first, so the chronological index of slot j in a window of k observed
    seasons is k-1-j.  Windows may be non-contiguous in calendar years; the observed-season
    index is used, matching the market-value definition.
    """
    out = np.full(len(V), np.nan)
    for i in range(len(V)):
        m = np.isfinite(V[i])
        k = int(m.sum())
        if k < 2:
            continue
        y = V[i][m]
        x = (k - 1 - np.flatnonzero(m)).astype(float)
        xm, ym = x.mean(), y.mean()
        den = ((x - xm) ** 2).sum()
        if den > 0:
            out[i] = ((x - xm) * (y - ym)).sum() / den
    return out


def apply_ops(V):
    """The four approved operators on one slotted quantity."""
    cut = V[:, 0]
    return {'mean': _mean(V),
            'vs_prev': cut - V[:, 1],
            'vs_peak': np.minimum(cut - _max(V), 0.0),
            'slope': _slope(V)}


def _logmv(d):
    MV = matrix(d, 'mv_end_eur')
    with np.errstate(invalid='ignore'):
        return np.log1p(np.where(MV > 0, MV, np.nan))


def _seasons_since_peak(V):
    """Observed seasons between the peak season and the cutoff. 0 = the cutoff IS the peak."""
    out = np.full(len(V), np.nan)
    for i in range(len(V)):
        m = np.isfinite(V[i])
        if not m.any():
            continue
        idx = np.flatnonzero(m)
        out[i] = float(idx[np.argmax(V[i][idx])])
    return out


def _tier_steps(d):
    """Steps between consecutive observed seasons on league tier.

    A SMALLER tier number is a STRONGER division, so moving from slot j+1 to slot j is UPWARD
    when the tier number DECREASES.  Returns (at_best, last_direction, net_progression).
    """
    TV = matrix(d, 'tier')
    cut = TV[:, 0]
    best = _min(TV)                      # strongest division in the window
    at_best = np.where(np.isfinite(cut) & np.isfinite(best), (cut <= best).astype(float), np.nan)
    last = np.full(len(TV), np.nan)
    net = np.full(len(TV), np.nan)
    for i in range(len(TV)):
        obs = TV[i][np.isfinite(TV[i])]
        if obs.size < 2:
            continue
        chron = obs[::-1]                # oldest -> newest
        steps = np.diff(chron)           # negative = moved to a STRONGER division
        last[i] = float(np.sign(-steps[-1]))
        net[i] = float((steps < 0).sum() - (steps > 0).sum())
    return at_best, last, net


def historical(pos, d):
    """Every approved historical feature for one position.

    Returns an ordered list of (column, values, block, formula, source_fields).
    Reads only `_s1` ... `_s5` slots -- never the destination season.
    """
    n = len(d)
    out = []

    def add(col, v, block, formula, src):
        v = np.asarray(v, float)
        assert len(v) == n, '%s: %s returned %d values for %d rows' % (pos, col, len(v), n)
        out.append((col, v, block, formula, src))

    #  ---------------- block A: economic development -----------------------------------------
    LMV = _logmv(d)
    ops = apply_ops(LMV)
    add('HA1', np.minimum(LMV[:, 0] - _max(LMV), 0.0), 'A economic',
        'min( log1p(MV_s1) - max(log1p(MV) over the window), 0 )', ['mv_end_eur_s1..s5'])
    add('HA2', ops['vs_prev'], 'A economic',
        'log1p(MV_s1) - log1p(MV_s2)', ['mv_end_eur_s1', 'mv_end_eur_s2'])
    add('HA3', ops['slope'], 'A economic',
        'OLS slope of log1p(MV) on the observed-season index', ['mv_end_eur_s1..s5'])
    add('HA4', _seasons_since_peak(LMV), 'A economic',
        'observed seasons between the valuation peak and the cutoff season', ['mv_end_eur_s1..s5'])
    add('HA5', LMV[:, 0] - _mean(LMV[:, 1:]), 'A economic',
        'log1p(MV_s1) - mean( log1p(MV) over the prior observed seasons )', ['mv_end_eur_s1..s5'])
    fee = matrix(d, 'tm_prior_max_fee_eur')[:, 0]
    with np.errstate(invalid='ignore'):
        add('HA7', np.log1p(np.where(fee >= 0, fee, np.nan)), 'A economic',
            'log1p( largest transfer fee paid for the player before the cutoff season )',
            ['tm_prior_max_fee_eur_s1'])
    cnt = matrix(d, 'tm_prior_paid_transfer_count')[:, 0]
    add('HA9', np.where(cnt >= 0, cnt, np.nan), 'A economic',
        'count of fee-paying transfers completed before the cutoff season',
        ['tm_prior_paid_transfer_count_s1'])

    #  ---------------- block B: professional development ---------------------------------------
    scoring, shared = inventory(pos)
    for group, mets in (('B1 scoring metric', scoring), ('B2 shared vocabulary', shared)):
        for m in mets:
            if ('%s_s1' % m) not in d.columns:
                raise SystemExit('%s: metric %r has no history slots' % (pos, m))
            V = matrix(d, m)
            o = apply_ops(V)
            for op in OPS:
                add('HB[%s]%s' % (m, op), o[op], group,
                    OP_FORMULA[op].replace('v_s', '`%s`_s' % m), ['%s_s1..s5' % m])

    #  ---------------- block B3: the combined peak constructions -------------------------------
    if pos != 'GK':
        for col, label, parts in COMBINED:
            if not all(('%s_s1' % p) in d.columns for p in parts):
                raise SystemExit('%s: combined construction %s is missing a part' % (pos, col))
            SUM = matrix(d, parts[0]) + matrix(d, parts[1])
            add(col, np.minimum(SUM[:, 0] - _max(SUM), 0.0), 'B3 combined peak',
                'sum `%s` WITHIN each season, then min( sum_s1 - max(sum over the window), 0 )'
                % label, ['%s_s1..s5' % p for p in parts])

    #  ---------------- block C: competitive-level development ----------------------------------
    at_best, last, net = _tier_steps(d)
    add('HC1', at_best, 'C league level',
        '1 if the cutoff league tier is at least as strong as the best tier in the window, else 0',
        ['tier_s1..s5'])
    add('HC2', last, 'C league level',
        'sign of the most recent league-tier step; +1 = a move to a STRONGER division',
        ['tier_s1..s5'])
    add('HC3', net, 'C league level',
        'upward league-tier steps minus downward steps, counted chronologically', ['tier_s1..s5'])

    #  ---------------- block D: playing-time development ---------------------------------------
    MIN = matrix(d, 'minutes')
    add('HD1', np.minimum(MIN[:, 0] - _max(MIN), 0.0), 'D playing time',
        'min( minutes_s1 - max(minutes over the window), 0 )', ['minutes_s1..s5'])
    add('HD2', MIN[:, 0] - _mean(MIN[:, 1:]), 'D playing time',
        'minutes_s1 - mean( minutes over the prior observed seasons )', ['minutes_s1..s5'])
    add('HD3', _mean(MIN), 'D playing time',
        'mean( minutes over the observed seasons )', ['minutes_s1..s5'])

    return out


def cutoff_view(d):
    """A view of the multi-season frame in SINGLE-season column shape.

    The approved single-season definitions read unsuffixed names (`minutes`, `tier`, the metrics).
    In the multi frames those live in the `_s1` slot, so each `_s1` column is aliased to its
    unsuffixed name -- never overwriting a column that already exists unsuffixed, because the
    destination-side fields (`tier_d`, `comp_d`, `season_d`, `mv_pre_transfer_eur`) are already
    in that shape and must not be touched.

    Returns a NEW frame; `d` is not modified.
    """
    ren = {}
    for c in d.columns:
        if c.endswith('_s1'):
            base = c[:-3]
            if base not in d.columns and base not in ren.values():
                ren[c] = base
    v = d.rename(columns=ren)
    return v
