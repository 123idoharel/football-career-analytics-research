# -*- coding: utf-8 -*-
"""
h01_spec -- the APPROVED historical feature specification, as data.

This module is the single source of truth for what the multi-season representation contains.
Every other script reads the inventory from here; nothing downstream redefines a construction.

THE SLOT CONVENTION
===================
The shared enriched panel stores each window as per-season slots `_s1` .. `_s5`, and `_s1` is the
MOST RECENT observed season for EVERY column family -- performance metrics, market value, minutes,
tier, club tier and the `tm_prior_*` transfer fees alike. `_s{depth}` is the OLDEST.

This is the convention the approved raw-input specification already documents ("`s1` being the
most recent slot", specification/APPROVED_METRIC_SETS.md), and it was re-verified against the
source research-season panel `data/_core/s05_classA_rs_panel.parquet`: matching every occupied
slot's stored minutes to the source minutes for the research season that `rs_s{N}` names gives
36,670 agreements and 0 disagreements, with `_s1` holding the most recent season in 12,261 of
12,261 rows. Across all four research objectives, 295,061 rows are strictly newest-first with 0
violations. The shared infrastructure is therefore correct and is NOT modified.

`chrono()` reverses the occupied prefix so that every construction sees time running forwards.
Reading the slots in file order would silently reverse the sign of every directional feature while
leaving peaks and totals untouched.

ONE REPRESENTATION ACROSS DEPTHS 2-5
====================================
Every construction below is one column, present for every row at every depth. At depth 2 the
`vs_prev`, `vs_mean_prior` and `slope` operators collapse to the same number exactly; that is a
documented structural equivalence, not a defect, and it does not justify a depth-specific schema.

METRIC DIRECTION
================
The reviewer directed that metric direction be respected WHEN DEFINING THE HISTORICAL PEAK, and
named conceded goals specifically. `DIRECTION[m] == -1` means lower is better, so that metric's
"peak" is its MINIMUM. `vs_peak` is signed so that 0 always means "at his own best" and negative
always means "short of it", whichever way the metric runs.

The other three operators are left in raw metric units, exactly as directed -- the instruction was
about the peak. For an inverted metric a POSITIVE `vs_prev` or `slope` therefore means the metric
rose, which for conceded goals is a DETERIORATION. This is recorded in the registry's
`higher_is_better` column so no downstream reader has to infer it.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

ROOT = os.path.join('research', 'academic_research', 'full_research', 'feature_engineering')
ENR = os.path.join(ROOT, 'stage_01_data_construction', 'enriched', 'data')
CORE = os.path.join(ROOT, 'stage_01_data_construction', 'data', '_core')
SPECDIR = os.path.join(ROOT, 'stage_02_classical', 'career_classification', 'specification')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'data')
EV = os.path.join(HERE, 'evidence')

VERSIONS = ['classification_A', 'classification_B']
# The repository sits 208 characters deep under a Hebrew path, so generated file names are kept
# short: Windows still refuses paths past 260 characters and the long form overran it.
TAG = {'classification_A': 'clsA', 'classification_B': 'clsB'}


def ds_path(version, pos, setting):
    return os.path.join(OUT, '%s_%s_%s.parquet' % (TAG[version], pos, setting))


def reg_path(version, pos, setting):
    return os.path.join(OUT, 'registry', 'REG_%s_%s_%s.csv' % (TAG[version], pos, setting))


def inp_path(version, pos, setting):
    return os.path.join(OUT, 'inputs', 'IN_%s_%s_%s.txt' % (TAG[version], pos, setting))
POSITIONS = ['GK', 'DEF', 'MID', 'FWD']
OUTFIELD = ['DEF', 'MID', 'FWD']
DEPTHS = [2, 3, 5]
CLASSES = ['Regular', 'Elite', 'Superstar']

# --------------------------------------------------------------------------- Block B metric sets
GROUP_A = {
    'GK':  ['Save rate, %', 'Prevented goals per 90', 'Conceded goals per 90'],
    'DEF': ['xG per 90', 'xA per 90', 'Goals per 90', 'Assists per 90',
            'Defensive duels won, %', 'Aerial duels won, %'],
    'MID': ['xG per 90', 'xA per 90', 'Goals per 90', 'Assists per 90',
            'Key passes per 90', 'Passes to final third per 90'],
    'FWD': ['xG per 90', 'xA per 90', 'Goals per 90', 'Assists per 90',
            'Touches in box per 90', 'Shots per 90', 'Offensive duels won, %'],
}
_OUT_B = ['Accurate passes, %', 'Accurate through passes, %',
          'Progressive passes per 90', 'Dribbles per 90']
GROUP_B = {'GK': ['Accurate passes, %'], 'DEF': _OUT_B, 'MID': _OUT_B, 'FWD': _OUT_B}

GROUP_C = {
    'GK':  ['Exits per 90', 'Forward passes per 90'],
    'DEF': ['Interceptions per 90'],
    'MID': ['Interceptions per 90', 'Duels per 90'],
    'FWD': [],
}
# combined measures: the components are summed WITHIN each season, then the peak is taken
GROUP_D = {
    'GK': [],
    'DEF': [('F001', 'xG per 90', 'xA per 90'), ('F009', 'Goals per 90', 'Assists per 90')],
    'MID': [('F001', 'xG per 90', 'xA per 90'), ('F009', 'Goals per 90', 'Assists per 90')],
    'FWD': [('F001', 'xG per 90', 'xA per 90'), ('F009', 'Goals per 90', 'Assists per 90')],
}

OPS_A = OPS_B = ['vs_prev', 'vs_mean_prior', 'vs_peak', 'slope']
OPS_C = ['vs_prev', 'slope']
OPS_D = ['vs_peak']

# lower is better
DIRECTION = {'Conceded goals per 90': -1, 'xG against per 90': -1}

SHORT = {
    'Save rate, %': 'save_pct', 'Prevented goals per 90': 'prevented',
    'Conceded goals per 90': 'conceded', 'xG per 90': 'xg', 'xA per 90': 'xa',
    'Goals per 90': 'goals', 'Assists per 90': 'assists',
    'Defensive duels won, %': 'def_duel_pct', 'Aerial duels won, %': 'aerial_pct',
    'Key passes per 90': 'key_passes', 'Passes to final third per 90': 'final_third',
    'Touches in box per 90': 'box_touches', 'Shots per 90': 'shots',
    'Offensive duels won, %': 'off_duel_pct', 'Accurate passes, %': 'pass_pct',
    'Accurate through passes, %': 'thru_pct', 'Progressive passes per 90': 'prog',
    'Dribbles per 90': 'dribbles', 'Exits per 90': 'exits',
    'Forward passes per 90': 'fwd_passes', 'Interceptions per 90': 'intercept',
    'Duels per 90': 'duels',
}


# ============================================================ slot readers
def load_multi(version, pos):
    return pd.read_parquet(os.path.join(ENR, version, '%s_multi.parquet' % pos))


def _depth(d):
    return pd.to_numeric(d['depth'], errors='coerce').values.astype(int)


def file_slots(d, base):
    """The stored slots in FILE order -- column i is `_s{i+1}`, NEWEST first -- masked beyond the
    row's depth so a structurally absent slot stays NaN."""
    out = np.full((len(d), 5), np.nan)
    for i in range(5):
        c = '%s_s%d' % (base, i + 1)
        if c in d.columns:
            v = d[c]
            if pd.api.types.is_datetime64_any_dtype(v):
                v = pd.Series(v).astype('int64').where(pd.Series(v).notna(), np.nan)
            out[:, i] = pd.to_numeric(v, errors='coerce').astype(float).values
    dep = _depth(d)
    for i in range(5):
        out[i + 1 > dep, i] = np.nan
    return out


def chrono(d, base):
    """The per-season values OLDEST FIRST. Every operator below assumes this orientation."""
    raw = file_slots(d, base)
    dep = _depth(d)
    out = np.full_like(raw, np.nan)
    for dd in np.unique(dep):
        m = dep == dd
        out[m, :dd] = raw[m, :dd][:, ::-1]
    return out


def chrono_sum(d, a, b):
    """The per-season SUM of two metrics -- combined within each season, as directed, before any
    historical operator touches it."""
    return chrono(d, a) + chrono(d, b)


def cutoff(d, base):
    """The most recent observed season: slot `_s1`, for every column family."""
    return file_slots(d, base)[:, 0]


def previous(d, base):
    """One observed season before the cutoff: slot `_s2`."""
    raw = file_slots(d, base)
    return np.where(_depth(d) >= 2, raw[:, 1], np.nan)


# ============================================================ operators
def op_vs_prev(series, dep):
    return series[np.arange(len(dep)), dep - 1] - series[np.arange(len(dep)), np.maximum(dep - 2, 0)]


def op_vs_mean_prior(series, dep):
    cur = series[np.arange(len(dep)), dep - 1]
    before = series.copy()
    before[np.arange(len(dep)), dep - 1] = np.nan
    with np.errstate(invalid='ignore'):
        return cur - np.nanmean(before, axis=1)


def op_vs_peak(series, dep, direction=1):
    """Signed so 0 means "at his own best" whichever way the metric runs."""
    cur = series[np.arange(len(dep)), dep - 1]
    best = np.nanmax(series, axis=1) if direction > 0 else np.nanmin(series, axis=1)
    return direction * (cur - best)


def op_slope(series, dep=None):
    """OLS slope against the observed-season index: sign is the direction of development,
    magnitude the average change per observed season. Closed form -- nothing is fitted."""
    n, k = series.shape
    x = np.arange(k, dtype=float)[None, :].repeat(n, axis=0)
    m = np.isfinite(series)
    cnt = m.sum(axis=1)
    xm, ym = np.where(m, x, np.nan), np.where(m, series, np.nan)
    with np.errstate(invalid='ignore'):
        dx = np.where(m, xm - np.nanmean(xm, axis=1, keepdims=True), 0.0)
        dy = np.where(m, ym - np.nanmean(ym, axis=1, keepdims=True), 0.0)
        den = (dx * dx).sum(axis=1)
        sl = (dx * dy).sum(axis=1) / den
    sl[(cnt < 2) | (den <= 0)] = np.nan
    return sl


OPFN = {'vs_prev': op_vs_prev, 'vs_mean_prior': op_vs_mean_prior, 'slope': op_slope}


def apply_op(series, dep, op, direction=1):
    if op == 'vs_peak':
        return op_vs_peak(series, dep, direction)
    if op == 'slope':
        return op_slope(series)
    return OPFN[op](series, dep)


def log1p_safe(v):
    v = np.asarray(v, float)
    out = np.full(v.shape, np.nan)
    ok = np.isfinite(v) & (v >= 0)
    out[ok] = np.log1p(v[ok])
    return out


# ============================================================ the inventory
def build_features(d, pos):
    """Every approved historical construction for one (version, position) frame.

    Returns an ordered dict of name -> values and a parallel list of registry records.
    """
    dep = _depth(d)
    idx = np.arange(len(d))
    F, REG = {}, []

    def add(name, values, block, formula, source, interp, hib=None, group=None, metric=None):
        F[name] = np.asarray(values, float)
        REG.append(dict(feature=name, block=block, group=group or '', position=pos,
                        formula=formula, source=source, interpretation=interp,
                        higher_is_better='' if hib is None else int(hib), metric=metric or ''))

    # ---------------- Block A: economic development (6)
    mv = chrono(d, 'mv_end_eur')
    mv_cut, mv_prev = cutoff(d, 'mv_end_eur'), previous(d, 'mv_end_eur')
    peak = np.nanmax(mv, axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        a1 = np.where(np.isfinite(peak) & (peak > 0), mv_cut / peak, np.nan)
    add('A1_mv_vs_peak', a1, 'A', 'mv_s1 / max(mv over observed seasons, current included)',
        'mv_end_eur_s1..s5', 'Standing against his own highest valuation; 1.0 means he is at it.',
        True)
    add('A2_mv_log_change', log1p_safe(mv_cut) - log1p_safe(mv_prev), 'A',
        'log1p(mv_s1) - log1p(mv_s2)', 'mv_end_eur_s1, mv_end_eur_s2',
        'Proportional change in valuation since the previous observed season.', True)
    add('A3_mv_log_slope', op_slope(log1p_safe(mv)), 'A',
        'OLS slope of log1p(mv) on the observed-season index', 'mv_end_eur_s1..s5',
        'Overall economic trajectory: sign is direction, magnitude is average proportional '
        'growth per observed season.', True)
    # TIE RULE: where the maximum valuation occurs in more than one season -- which happens in
    # 12.2% of rows, so the rule is not academic -- the MOST RECENT occurrence is taken. A player
    # who reached a value, dipped and returned to exactly that value is at his peak now, not
    # several seasons past it. `np.nanargmax` would return the EARLIEST occurrence, so the last
    # matching index is found explicitly.
    pk = np.full(len(d), np.nan)
    ok = np.isfinite(mv).any(axis=1)
    mx = np.where(ok, np.nanmax(np.where(np.isfinite(mv), mv, -np.inf), axis=1), np.nan)
    at_max = np.isfinite(mv) & np.isclose(mv, mx[:, None], rtol=0, atol=1e-6)
    last = (at_max.shape[1] - 1) - np.argmax(at_max[:, ::-1], axis=1)
    pk[ok] = last[ok]
    add('A4_seasons_since_peak', (dep - 1) - pk, 'A',
        '(depth - 1) - (LAST chronological index at which mv attains its maximum)',
        'mv_end_eur_s1..s5',
        'Observed seasons elapsed since his highest valuation; 0 means the peak is now. Where the '
        'maximum is attained in several seasons the most recent one is used.', False)
    maxfee = cutoff(d, 'tm_prior_max_fee_eur')
    add('A5_max_fee_log', log1p_safe(maxfee), 'A',
        'log1p(tm_prior_max_fee_eur_s1)', 'tm_prior_max_fee_eur_s1',
        'Largest fee ever documented for him before the cutoff. Zero is an EVENT -- no documented '
        'fee-paying transfer -- not a missing value.', True)
    fee_dt = cutoff(d, 'tm_prior_max_fee_date')
    yr = pd.to_datetime(pd.Series(fee_dt), unit='ns', errors='coerce').dt.year.values.astype(float)
    cut_year = pd.to_numeric(d['slot_rs1'], errors='coerce').values.astype(float)
    with np.errstate(invalid='ignore'):
        a6 = np.where(np.isfinite(yr), cut_year - yr, np.nan)
    add('A6_years_since_max_fee', a6, 'A',
        'cutoff calendar year - calendar year of tm_prior_max_fee_date_s1',
        'tm_prior_max_fee_date_s1, slot_rs1',
        'How long ago the market last committed its largest sum to him. Undefined where no fee '
        'is documented.', False)

    # ---------------- Block B: professional development
    for group, metrics, ops in (('A', GROUP_A[pos], OPS_A), ('B', GROUP_B[pos], OPS_B),
                                ('C', GROUP_C[pos], OPS_C)):
        for m in metrics:
            if ('%s_s1' % m) not in d.columns:
                raise KeyError('approved metric absent from panel: %s (%s)' % (m, pos))
            s = chrono(d, m)
            dirn = DIRECTION.get(m, 1)
            tag = SHORT[m]
            for op in ops:
                nm = 'B%s_%s_%s' % (group, tag, op)
                if op == 'vs_peak':
                    formula = ('%s(%s_s1 - %s(%s)) with best = %s'
                               % ('' if dirn > 0 else '-', m, 'max' if dirn > 0 else 'min', m,
                                  'maximum' if dirn > 0 else 'MINIMUM (lower is better)'))
                    interp = ('How far short of his own best season he currently is; 0 means at '
                              'his best.')
                elif op == 'vs_prev':
                    formula = '%s_s1 - %s_s2' % (m, m)
                    interp = 'Change since the previous observed season, in metric units.'
                elif op == 'vs_mean_prior':
                    formula = '%s_s1 - mean(%s over the earlier observed seasons)' % (m, m)
                    interp = 'Current season against his own normal level.'
                else:
                    formula = 'OLS slope of %s on the observed-season index' % m
                    interp = 'Direction and strength of development in this metric.'
                add(nm, apply_op(s, dep, op, dirn), 'B', formula, '%s_s1..s5' % m,
                    interp, dirn > 0, group=group, metric=m)

    # ---------------- Block B Group D: combined measures, peak only
    for tag, ca, cb in GROUP_D[pos]:
        s = chrono_sum(d, ca, cb)
        add('BD_%s_vs_peak' % tag, op_vs_peak(s, dep, 1), 'B',
            '(%s + %s)_s1 - max over observed seasons of (%s + %s), summed WITHIN each season '
            'before the maximum is taken' % (ca, cb, ca, cb),
            '%s_s1..s5, %s_s1..s5' % (ca, cb),
            'How far short of his best COMBINED season he is. Not redundant with the component '
            'peaks: max() is not linear, and his best combined season is usually not the season '
            'of both component bests.', True, group='D', metric='%s + %s' % (ca, cb))

    # ---------------- Block C: competitive level, LEAGUE TIER only (3)
    # Tiers are ORDINAL and lower is stronger. No construction subtracts one tier from another or
    # assumes equal distances; all three are membership or sign statements.
    t = chrono(d, 'tier')
    t_cut, t_prev = cutoff(d, 'tier'), previous(d, 'tier')
    best_tier = np.nanmin(t, axis=1)
    add('C1_league_at_best', np.where(np.isfinite(t_cut) & np.isfinite(best_tier),
                                      (t_cut <= best_tier).astype(float), np.nan), 'C',
        '1 if tier_s1 <= min(tier over observed seasons), else 0 (lower tier number is stronger)',
        'tier_s1..s5',
        'Whether he is currently at the strongest league level he has reached.', True)
    with np.errstate(invalid='ignore'):
        step = np.where(np.isfinite(t_cut) & np.isfinite(t_prev),
                        np.sign(t_prev - t_cut), np.nan)
    add('C2_league_step_vs_prev', step, 'C',
        'sign(tier_s2 - tier_s1): +1 stronger, 0 unchanged, -1 weaker', 'tier_s1, tier_s2',
        'Ordinal movement since the previous observed season. A sign, not a distance, because '
        'adjacent tiers are not equally far apart.', True)
    dif = np.diff(t, axis=1)
    with np.errstate(invalid='ignore'):
        net = np.nansum(dif < 0, axis=1) - np.nansum(dif > 0, axis=1)
    add('C3_league_net_progression', np.where(dep >= 2, net.astype(float), np.nan), 'C',
        '(number of moves to a stronger tier) - (number of moves to a weaker tier)',
        'tier_s1..s5',
        'Overall competitive progression across the window, counted in ordinal moves.', True)

    # ---------------- Block D: playing time (1)
    add('D1_minutes_vs_prev', cutoff(d, 'minutes') - previous(d, 'minutes'), 'D',
        'minutes_s1 - minutes_s2', 'minutes_s1, minutes_s2',
        'Change in playing time since the previous observed season.', True)

    # ---------------- Block E: historical-window information (2)
    add('E1_observed_seasons', dep.astype(float), 'E', 'depth', 'depth',
        'How many qualifying seasons the window actually contains.', None)
    oldest = np.array([pd.to_numeric(d['slot_rs%d' % i], errors='coerce').values[k]
                       for k, i in enumerate(np.clip(dep, 1, 5))], dtype=float)
    add('E2_calendar_span', cut_year - oldest, 'E',
        'cutoff calendar year - calendar year of the oldest observed season',
        'slot_rs1..slot_rs5',
        'Elapsed calendar time the window covers. Exceeds (observed seasons - 1) exactly when the '
        'player has a gap season, which is what keeps observed progression distinct from '
        'calendar time.', None)

    return F, REG


def expected_counts():
    """The approved candidate counts, recomputed from the metric sets rather than transcribed."""
    out = {}
    for p in POSITIONS:
        ga = len(GROUP_A[p]) * len(OPS_A)
        gb = len(GROUP_B[p]) * len(OPS_B)
        gc = len(GROUP_C[p]) * len(OPS_C)
        gd = len(GROUP_D[p]) * len(OPS_D)
        out[p] = dict(A=6, BA=ga, BB=gb, BC=gc, BD=gd, C=3, D=1, E=2,
                      total=6 + ga + gb + gc + gd + 3 + 1 + 2)
    return out


if __name__ == '__main__':
    print('approved historical additions per position')
    for p, c in expected_counts().items():
        print('  %-4s A %d  B-A %2d  B-B %2d  B-C %d  B-D %d  C %d  D %d  E %d   total %d'
              % (p, c['A'], c['BA'], c['BB'], c['BC'], c['BD'], c['C'], c['D'], c['E'], c['total']))
