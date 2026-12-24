# -*- coding: utf-8 -*-
"""
f01 -- THE APPROVED SPECIFICATION for the market-value feature representation.

This module is the single authority for what the representation contains.  Every other script in
`final/` reads the sets from here; nothing re-states them.  It is definition only -- it reads no
data, measures nothing and fits nothing.

The historical design approved at round eight:

  *  FOUR operators for every approved professional source metric: `vs_prev`, `vs_mean_prior`,
     `vs_peak` (the historical best INCLUDING the cutoff season) and `slope`.
  *  ELEVEN shared professional metrics, identical for DEF, MID and FWD -> 44 features each.
  *  TWO goalkeeper metrics -> 8 features.
  *  TWO combined peak-relative constructions per outfield position, each summed WITHIN a season
     before its historical maximum is taken.
  *  Blocks A (5), C (3) and E (5) exactly as approved.

Earlier rounds proposed other structures.  Those remain in `eda/` as supporting research records;
this file is the adopted specification and the two are not to be confused.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FINAL = os.path.dirname(HERE)
MV = os.path.dirname(FINAL)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(MV, 'eda', 'scripts'))

import numpy as np         # noqa: E402
import pandas as pd        # noqa: E402

import _mv as M            # noqa: E402
import _hist as H          # noqa: E402
import _hcand as C         # noqa: E402

DATA = os.path.join(FINAL, 'data')
REG = os.path.join(DATA, 'registry')
INP = os.path.join(DATA, 'inputs')
EVID = os.path.join(FINAL, 'evidence')
for _p in (DATA, REG, INP, EVID):
    if not os.path.isdir(_p):
        os.makedirs(_p)

POS = list(M.POS)
OUTFIELD = list(M.OUTFIELD)
HORIZONS = list(M.HORIZONS)
FAMILY = 'market_value'

#  =============================================================================================
#  PART 1 -- the approved single-season representation.  UNCHANGED.  Carried verbatim.
#  =============================================================================================
SINGLE = [
    dict(id='A1', name='log season-end market value',
         formula='log(mv_season_end_eur)',
         block='A economic', scope=POS, needs_ref=False, src='_cand'),
    dict(id='A2', name='within-season log change in market value',
         formula='log(mv_season_end_eur) - log(mv_season_start_eur)',
         block='A economic', scope=POS, needs_ref=False, src='_cand'),
    dict(id='A5', name="market value relative to the typical valuation in the player's own league",
         formula='log(mv_season_end_eur) - median[log(mv_season_end_eur)] over DEVELOPMENT rows '
                 'of the SAME league (mv_anchor_comp) in seasons <= Y; UNDEFINED where that '
                 'league has fewer than 10 such rows',
         block='A economic', scope=POS, needs_ref=True, src='f01'),
    dict(id='B1', name='minutes per appearance', formula='minutes / matches',
         block='B exposure', scope=POS, needs_ref=False, src='_cand'),
    dict(id='C2', name='market value relative to the Club Tier median',
         formula='log(mv_season_end_eur) - median[log(mv_season_end_eur)] within club_tier over '
                 'DEVELOPMENT rows of seasons <= Y',
         block='C context', scope=POS, needs_ref=True, src='f01'),
    dict(id='D2', name='goals and assists per 90',
         formula='`Goals per 90` + `Assists per 90`',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand'),
    dict(id='D3', name='finishing over expectation per 90',
         formula='`Goals per 90` - `xG per 90`',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand'),
    dict(id='D7', name='successful duels per 90',
         formula='`Duels per 90` x `Duels won, %` / 100',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand'),
    dict(id='E4', name='log market value interacted with age',
         formula='log(mv_season_end_eur) x age',
         block='E cross', scope=POS, needs_ref=False, src='_cand'),
    dict(id='R2', name='progressive-run share of ball progression',
         formula='`Progressive runs per 90` / (`Progressive passes per 90` + '
                 '`Progressive runs per 90`)',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand2'),
    dict(id='R3', name='successful dribbles per 90',
         formula='`Dribbles per 90` x `Successful dribbles, %` / 100',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand2'),
    dict(id='R6', name='successful through passes per 90',
         formula='`Through passes per 90` x `Accurate through passes, %` / 100',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand2'),
    dict(id='S1', name='shots on target per 90',
         formula='`Shots per 90` x `Shots on target, %` / 100',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand2'),
    dict(id='U1', name='aerial duels won per 90',
         formula='`Aerial duels per 90` x `Aerial duels won, %` / 100',
         block='D professional', scope=POS, needs_ref=False, src='_cand2'),
    dict(id='U2', name='offensive duels won per 90',
         formula='`Offensive duels per 90` x `Offensive duels won, %` / 100',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand2'),
    dict(id='U3', name='defensive duels won per 90',
         formula='`Defensive duels per 90` x `Defensive duels won, %` / 100',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand2'),
    dict(id='T1', name='expected involvement per 90',
         formula='`xG per 90` + `xA per 90`',
         block='D professional', scope=OUTFIELD, needs_ref=False, src='_cand3'),
]
SINGLE_BY_ID = {s['id']: s for s in SINGLE}


def single_ids(pos):
    return [s['id'] for s in SINGLE if pos in s['scope']]


#  =============================================================================================
#  PART 2 -- the approved historical representation
#  =============================================================================================
OPERATORS = ['vs_prev', 'vs_mean_prior', 'vs_peak', 'slope']

OPERATOR_DEF = {
    'vs_prev': ('v_k - v_{k-1}',
                'the cutoff season against the previous OBSERVED season'),
    'vs_mean_prior': ('v_k - mean(v_1 ... v_{k-1})',
                      "the cutoff season against the player's own prior normal"),
    'vs_peak': ('v_k - max(v_1 ... v_k), bounded above at zero',
                'the cutoff season against its historical best, the current season INCLUDED, so '
                'zero means the player is at his own best'),
    'slope': ('OLS slope of v on the observed-season index',
              'the direction and rate of development across the whole observed window'),
}

#  the eleven shared professional metrics -- identical definitions in DEF, MID and FWD
SHARED = [
    'xG per 90',
    'xA per 90',
    'Goals per 90',
    'Assists per 90',
    'Progressive passes per 90',
    'Progressive runs per 90',
    'Accurate passes, %',
    'Duels won, %',
    'Aerial duels won, %',
    'Key passes per 90',
    'Touches in box per 90',
]

#  the goalkeeper metrics
GK_METRICS = [
    'Prevented goals per 90',
    'Save rate, %',
]

#  the combined peak-relative constructions.  vs_peak ONLY -- no other operator is applied.
COMBINED = [
    dict(id='HG_T1', name='expected involvement against its historical peak',
         components=['xG per 90', 'xA per 90'], single_id='T1', scope=OUTFIELD),
    dict(id='HG_D2', name='goal involvement against its historical peak',
         components=['Goals per 90', 'Assists per 90'], single_id='D2', scope=OUTFIELD),
]

#  Blocks A, C and E, by the register the earlier rounds closed
BLOCK_A = ['HA1', 'HA3', 'HA4', 'HA5', 'HA7']
BLOCK_C = ['HC1', 'HC2', 'HC3']
BLOCK_E = ['HE1', 'HE2', 'HE5', 'HE7', 'HE8']

#  the built-column name for each retained id, as the block builders key them
A_KEY = {'HA1': 'HA1_mv_vs_peak', 'HA3': 'HA3_mv_slope', 'HA4': 'HA4_seasons_since_mv_peak',
         'HA5': 'HA5_mv_vs_mean_prior', 'HA7': 'HA7_max_fee_log'}
C_KEY = {'HC1': 'HC1_at_best', 'HC2': 'HC2_step_vs_prev', 'HC3': 'HC3_net_progression'}
E_KEY = {'HE1': 'HE1_minutes_vs_prev', 'HE2': 'HE2_minutes_slope', 'HE5': 'HE5_minutes_vs_peak',
         'HE7': 'HE7_mpa_vs_prev', 'HE8': 'HE8_mpa_slope'}

#  the window-structure columns: PRESERVED AS METADATA, never candidate inputs
WINDOW_META = ['depth', 'span_years', 'n_gap_years']


def hist_metrics(pos):
    """The approved professional source metrics for one position."""
    return list(GK_METRICS) if pos == 'GK' else list(SHARED)


def hist_professional(pos):
    """[(column, metric, operator)] -- the professional historical block for one position."""
    out = [('HB[%s]%s' % (m, o), m, o) for m in hist_metrics(pos) for o in OPERATORS]
    out += [('%s_vs_peak' % a['id'], a['single_id'], 'vs_peak')
            for a in COMBINED if pos in a['scope']]
    return out


def hist_ids(pos):
    """Every historical column for one position, in block order."""
    return (list(BLOCK_A) + [c for c, _, _ in hist_professional(pos)]
            + list(BLOCK_C) + list(BLOCK_E))


def counts(pos):
    """The approved dimensions for one position."""
    raw = len(M.inputs(pos, 'single'))
    eng = len(single_ids(pos))
    prof = len(hist_professional(pos))
    return dict(raw=raw, engineered=eng, single=raw + eng,
                hist_A=len(BLOCK_A), hist_B=prof, hist_C=len(BLOCK_C), hist_E=len(BLOCK_E),
                historical=len(BLOCK_A) + prof + len(BLOCK_C) + len(BLOCK_E),
                multi=raw + eng + len(BLOCK_A) + prof + len(BLOCK_C) + len(BLOCK_E))


#  the dimensions this specification is approved to produce.  f03 asserts the build against them.
APPROVED_DIMS = {
    'GK': dict(raw=33, engineered=7, single=40, hist_A=5, hist_B=8, hist_C=3, hist_E=5,
               historical=21, multi=61),
    'DEF': dict(raw=84, engineered=17, single=101, hist_A=5, hist_B=46, hist_C=3, hist_E=5,
                historical=59, multi=160),
    'MID': dict(raw=84, engineered=17, single=101, hist_A=5, hist_B=46, hist_C=3, hist_E=5,
                historical=59, multi=160),
    'FWD': dict(raw=81, engineered=17, single=98, hist_A=5, hist_B=46, hist_C=3, hist_E=5,
                historical=59, multi=157),
}

#  =============================================================================================
#  PART 3 -- what is NOT in the representation, so the absence is checkable
#  =============================================================================================
EXCLUDED = [
    ('HA8', 'years since the largest transfer fee', 'removed by review decision'),
    ('HA2 HA6 HA9 HA10 HA11 HA12', 'the remaining economic constructions',
     'withdrawn or not proposed; HA2 duplicates the approved single-season A2'),
    ('HK1 ... HK5', 'the Club-Tier history family', 'excluded by review decision'),
    ('HI1 ... HI4', 'the injury history block', 'excluded in full by review decision'),
    ('HW1 HW2 HW3', 'the window-structure block as PREDICTORS',
     'excluded as candidate inputs; the three columns are preserved as structural metadata'),
    ('HC4 HC5', 'the level-share constructions', 'not proposed'),
    ('HE3 HE4 HE6 HE9', 'the playing-time level and share constructions', 'not proposed'),
    ('cross-block', 'products of two blocks', 'never proposed; a modelling choice'),
    ('position-specific professional metrics',
     'interceptions, successful defensive actions, shots',
     'removed by review decision in favour of one shared outfield vocabulary'),
    ('passing volume', 'Passes per 90', 'excluded by review decision'),
    ('progressive-pass accuracy', 'Accurate progressive passes, %',
     'excluded by review decision'),
    ('offensive-duel success', 'Offensive duels won, %', 'excluded by review decision'),
    ('goalkeeper passing accuracy', 'Accurate passes, % for GK', 'excluded by review decision'),
]

BANNED_HIST_IDS = ['HA2', 'HA6', 'HA8', 'HA9', 'HA10', 'HA11', 'HA12',
                   'HK1', 'HK2', 'HK3', 'HK4', 'HK5',
                   'HI1', 'HI2', 'HI3', 'HI4', 'HW1', 'HW2', 'HW3',
                   'HC4', 'HC5', 'HE3', 'HE4', 'HE6', 'HE9']
BANNED_METRICS = ['Interceptions per 90', 'Successful defensive actions per 90', 'Shots per 90',
                  'Passes per 90', 'Accurate progressive passes, %', 'Offensive duels won, %',
                  'PAdj Interceptions', 'Smart passes per 90', 'Average long pass length, m',
                  'Forward passes per 90', 'Exits per 90', 'Conceded goals per 90',
                  'Successful attacking actions per 90', 'Defensive duels won, %']


#  ---------------------------------------------------------------------------------------
#  The population-reference rule.  It is part of the APPROVED DEFINITION of `A5` and `C2`,
#  not an implementation detail, so it lives with the specification and is imported by both
#  the build and the validation rather than being written twice.
#  ---------------------------------------------------------------------------------------
MIN_REF_A5 = 10


def _num(f, c):
    if c not in f.columns:
        return pd.Series(np.nan, index=f.index, dtype=float)
    v = pd.to_numeric(f[c], errors='coerce')
    return v.where(M.valid(f, c))


def _log(v):
    return np.log(v.where(v > 0))


def trailing_median(frame, key, dev, min_n):
    """Median of log market value by `key`, over DEVELOPMENT rows of seasons <= the row's season.

    Returns (reference Series, group-size Series).  A row whose key has fewer than `min_n`
    development rows at or before its season gets NaN -- no fallback, no substitution.
    """
    lv = _log(_num(frame, 'mv_season_end_eur'))
    kk = frame[key].astype('object').where(frame[key].notna())
    out = pd.Series(np.nan, index=frame.index, dtype=float)
    cnt = pd.Series(np.nan, index=frame.index, dtype=float)
    seasons = np.sort(frame['season'].dropna().unique())
    for s in seasons:
        hist = dev & (frame['season'] <= s) & lv.notna() & kk.notna()
        if not hist.any():
            continue
        g = lv[hist].groupby(kk[hist], observed=True)
        med, siz = g.median(), g.size()
        rows = frame.index[frame['season'] == s]
        k = kk.loc[rows]
        m = k.map(med)
        n = k.map(siz)
        out.loc[rows] = m.where(n >= min_n)
        cnt.loc[rows] = n
    return out, cnt



def metadata_cols(setting):
    """Identifier, target and structural columns.  Never candidate inputs."""
    base = ['pid', 'player_name', 'obs_id', 'season', 'season_end', 'split', 'mv_anchor_comp',
            'y_1', 'y_2', 'y_3', 'has_t1', 'has_t2', 'has_t3']
    return base + (list(WINDOW_META) if setting == 'multi' else [])


if __name__ == '__main__':
    print('APPROVED SPECIFICATION -- market-value feature engineering')
    print('=' * 92)
    print('operators: %s' % ', '.join(OPERATORS))
    print('shared outfield metrics (%d): %s' % (len(SHARED), ', '.join(SHARED)))
    print('goalkeeper metrics (%d): %s' % (len(GK_METRICS), ', '.join(GK_METRICS)))
    print('combined peak constructions: %s' % ', '.join(a['id'] for a in COMBINED))
    print('')
    hdr = ['raw', 'engineered', 'single', 'hist_A', 'hist_B', 'hist_C', 'hist_E', 'historical',
           'multi']
    print('%-5s %s' % ('', ' '.join('%10s' % h for h in hdr)))
    ok = True
    for p in POS:
        c = counts(p)
        print('%-5s %s' % (p, ' '.join('%10d' % c[h] for h in hdr)))
        if c != APPROVED_DIMS[p]:
            ok = False
            print('      MISMATCH against the approved table: %s'
                  % {k: (c[k], APPROVED_DIMS[p][k]) for k in hdr if c[k] != APPROVED_DIMS[p][k]})
    print('')
    print('derived dimensions match the approved table: %s' % ('YES' if ok else 'NO'))
    sys.exit(0 if ok else 1)
