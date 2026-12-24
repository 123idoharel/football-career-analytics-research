# -*- coding: utf-8 -*-
"""
The ROUND-TWO candidate definitions, one module so a definition exists exactly once.

Every candidate here was chosen from a measurement, not from a list of plausible football ideas:

  * the weighted volumes come only from volume/rate pairs whose product was shown in m13 to
    reorder more than 8% of player pairs against its own volume -- the screen D6 failed and D7
    passed in round one, applied in advance this time;
  * the progression family avoids the share form that round one's D5 used, because m13 showed
    that share is 0.61-0.64 correlated with the LONG-PASS share and so measures directness by
    long ball rather than progression;
  * the within-stratum residuals are proposed only where m12 showed the stratum median actually
    moves (ratio of the median's spread to the metric's own spread at or above 0.25); A6 failed
    in round one precisely because that ratio was near zero for the valuation.

Each entry carries: id, name, fn, comp (its components, for the gain measurement), positions it
is restricted to beyond component availability, family, needs_ref.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M


# ---------------------------------------------------------------------------------------------
#  helpers -- x/0 is NaN, never zero, and never silently an input of its own
# ---------------------------------------------------------------------------------------------
def _n(d, c):
    """A metric as floats, with the cell's own validity mask applied."""
    return pd.Series(np.where(M.valid(d, c).to_numpy(), d[c].to_numpy(dtype=float), np.nan),
                     index=d.index)


def _ratio(a, b):
    return pd.Series(np.where(np.isfinite(b.to_numpy()) & (b.to_numpy() != 0),
                              a.to_numpy() / np.where(b.to_numpy() == 0, np.nan, b.to_numpy()),
                              np.nan), index=a.index)


def _wv(d, vol, rate):
    """volume x rate/100 -- the accuracy-weighted volume form."""
    return _n(d, vol) * _n(d, rate) / 100.0


def _resid(x, key, min_n=50):
    """x minus the median of x within the stratum named by key, development rows only."""
    med = x.groupby(key, observed=True).transform('median')
    cnt = x.groupby(key, observed=True).transform('size')
    return pd.Series(np.where(cnt.to_numpy() >= min_n, x.to_numpy() - med.to_numpy(), np.nan),
                     index=x.index)


def _age(d):
    return pd.Series(np.where(M.valid(d, 'age').to_numpy(), d['age'].to_numpy(float), np.nan),
                     index=d.index)


def _logv(d):
    ok = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    return pd.Series(np.where(ok.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)),
                              np.nan), index=d.index)


def _vdec(d):
    return pd.qcut(_logv(d), 10, duplicates='drop', labels=False)


# ---------------------------------------------------------------------------------------------
#  R -- progression and carrying
# ---------------------------------------------------------------------------------------------
def r1(d, p):
    return _n(d, 'Progressive passes per 90') + _n(d, 'Progressive runs per 90')


def r2(d, p):
    return _ratio(_n(d, 'Progressive runs per 90'), r1(d, p))


def r3(d, p):
    return _wv(d, 'Dribbles per 90', 'Successful dribbles, %')


def r4(d, p):
    return _ratio(_n(d, 'Accelerations per 90'), _n(d, 'Dribbles per 90'))


def r5(d, p):
    return _n(d, 'Accurate progressive passes, %') - _n(d, 'Accurate passes, %')


def r6(d, p):
    return _wv(d, 'Through passes per 90', 'Accurate through passes, %')


# ---------------------------------------------------------------------------------------------
#  N -- penetration and chance creation
# ---------------------------------------------------------------------------------------------
def n1(d, p):
    return _wv(d, 'Passes to penalty area per 90', 'Accurate passes to penalty area, %')


def n2(d, p):
    return _wv(d, 'Smart passes per 90', 'Accurate smart passes, %')


def n3(d, p):
    return _wv(d, 'Crosses per 90', 'Accurate crosses, %')


def n4(d, p):
    return _n(d, 'Assists per 90') - _n(d, 'xA per 90')


# ---------------------------------------------------------------------------------------------
#  S -- shooting and finishing
# ---------------------------------------------------------------------------------------------
def s1(d, p):
    return _wv(d, 'Shots per 90', 'Shots on target, %')


def s2(d, p):
    return _ratio(_n(d, 'xG per 90'), _n(d, 'Shots per 90'))


def s3(d, p):
    return _n(d, 'Non-penalty goals per 90') - _n(d, 'xG per 90')


def s4(d, p):
    return ((_n(d, 'Goals per 90') + _n(d, 'Assists per 90'))
            - (_n(d, 'xG per 90') + _n(d, 'xA per 90')))


# ---------------------------------------------------------------------------------------------
#  U -- duels and physical contest
# ---------------------------------------------------------------------------------------------
def u1(d, p):
    return _wv(d, 'Aerial duels per 90', 'Aerial duels won, %')


def u2(d, p):
    return _wv(d, 'Offensive duels per 90', 'Offensive duels won, %')


def u3(d, p):
    return _wv(d, 'Defensive duels per 90', 'Defensive duels won, %')


def u4(d, p):
    return _ratio(_n(d, 'Defensive duels per 90'), _n(d, 'Duels per 90'))


def u5(d, p):
    h = _n(d, 'height')
    dec = pd.qcut(h, 10, duplicates='drop', labels=False)
    return _resid(_n(d, 'Aerial duels won, %'), dec)


# ---------------------------------------------------------------------------------------------
#  V -- passing profile
# ---------------------------------------------------------------------------------------------
def v1(d, p):
    return _ratio(_n(d, 'Forward passes per 90'), _n(d, 'Passes per 90'))


def v2(d, p):
    return _ratio(_n(d, 'Long passes per 90'), _n(d, 'Passes per 90'))


def v3(d, p):
    return _ratio(_n(d, 'Passes to final third per 90'), _n(d, 'Passes per 90'))


def v4(d, p):
    return _n(d, 'Accurate forward passes, %') - _n(d, 'Accurate passes, %')


def v5(d, p):
    return _n(d, 'Accurate long passes, %') - _n(d, 'Accurate passes, %')


def v6(d, p):
    return _ratio(_n(d, 'Passes per 90'), _n(d, 'Received passes per 90'))


# ---------------------------------------------------------------------------------------------
#  W -- defensive contribution
# ---------------------------------------------------------------------------------------------
def w1(d, p):
    return _n(d, 'PAdj Interceptions') + _n(d, 'PAdj Sliding tackles')


def w2(d, p):
    return _ratio(_n(d, 'Fouls per 90'), _n(d, 'Defensive duels per 90'))


def w3(d, p):
    return _ratio(_n(d, 'Yellow cards per 90'), _n(d, 'Fouls per 90'))


# ---------------------------------------------------------------------------------------------
#  G -- goalkeeping
# ---------------------------------------------------------------------------------------------
def g1(d, p):
    return _ratio(_n(d, 'Prevented goals per 90'), _n(d, 'Shots against per 90'))


def g2(d, p):
    expected_save_rate = 1.0 - _ratio(_n(d, 'xG against per 90'), _n(d, 'Shots against per 90'))
    return _n(d, 'Save rate, %') / 100.0 - expected_save_rate


def g3(d, p):
    return _ratio(_n(d, 'Long passes per 90'), _n(d, 'Passes per 90'))


def g4(d, p):
    return _n(d, 'Accurate long passes, %') - _n(d, 'Accurate passes, %')


# ---------------------------------------------------------------------------------------------
#  X -- cross-category residuals, only where the stratum median was shown to move
# ---------------------------------------------------------------------------------------------
def x1(d, p):
    return _resid(_n(d, 'Progressive runs per 90'), _age(d))


def x2(d, p):
    return _resid(_n(d, 'Smart passes per 90'), _vdec(d))


def x3(d, p):
    return _resid(_n(d, 'Accurate progressive passes, %'), _vdec(d))


def x4(d, p):
    return _resid(_n(d, 'Progressive passes per 90'), _age(d))


CANDIDATES = [
    dict(id='R1', name='total ball progression per 90', fn=r1, family='progression',
         comp=['Progressive passes per 90', 'Progressive runs per 90'], needs_ref=False),
    dict(id='R2', name='carry share of progression', fn=r2, family='progression',
         comp=['Progressive passes per 90', 'Progressive runs per 90'], needs_ref=False),
    dict(id='R3', name='successful dribbles per 90', fn=r3, family='progression',
         comp=['Dribbles per 90', 'Successful dribbles, %'], needs_ref=False),
    dict(id='R4', name='accelerations per dribble', fn=r4, family='progression',
         comp=['Accelerations per 90', 'Dribbles per 90'], needs_ref=False),
    dict(id='R5', name='progressive accuracy premium', fn=r5, family='progression',
         comp=['Accurate progressive passes, %', 'Accurate passes, %'], needs_ref=False),
    dict(id='R6', name='accurate through passes per 90', fn=r6, family='progression',
         comp=['Through passes per 90', 'Accurate through passes, %'], needs_ref=False),

    dict(id='N1', name='accurate passes to the box per 90', fn=n1, family='creation',
         comp=['Passes to penalty area per 90', 'Accurate passes to penalty area, %'],
         needs_ref=False),
    dict(id='N2', name='accurate smart passes per 90', fn=n2, family='creation',
         comp=['Smart passes per 90', 'Accurate smart passes, %'], needs_ref=False),
    dict(id='N3', name='accurate crosses per 90', fn=n3, family='creation',
         comp=['Crosses per 90', 'Accurate crosses, %'], needs_ref=False),
    dict(id='N4', name='assists over expectation', fn=n4, family='creation',
         comp=['Assists per 90', 'xA per 90'], needs_ref=False),

    dict(id='S1', name='shots on target per 90', fn=s1, family='finishing',
         comp=['Shots per 90', 'Shots on target, %'], needs_ref=False),
    dict(id='S2', name='expected goals per shot', fn=s2, family='finishing',
         comp=['xG per 90', 'Shots per 90'], needs_ref=False),
    dict(id='S3', name='non-penalty finishing over expectation', fn=s3, family='finishing',
         comp=['Non-penalty goals per 90', 'xG per 90'], needs_ref=False),
    dict(id='S4', name='involvement over expectation', fn=s4, family='finishing',
         comp=['Goals per 90', 'Assists per 90', 'xG per 90', 'xA per 90'], needs_ref=False),

    dict(id='U1', name='aerial duels won per 90', fn=u1, family='duels',
         comp=['Aerial duels per 90', 'Aerial duels won, %'], needs_ref=False),
    dict(id='U2', name='offensive duels won per 90', fn=u2, family='duels',
         comp=['Offensive duels per 90', 'Offensive duels won, %'], needs_ref=False),
    dict(id='U3', name='defensive duels won per 90', fn=u3, family='duels',
         comp=['Defensive duels per 90', 'Defensive duels won, %'], needs_ref=False),
    dict(id='U4', name='defensive share of contests', fn=u4, family='duels',
         comp=['Defensive duels per 90', 'Duels per 90'], needs_ref=False),
    dict(id='U5', name='aerial success above height cohort', fn=u5, family='duels',
         comp=['Aerial duels won, %', 'height'], needs_ref=True),

    dict(id='V1', name='forward share of passing', fn=v1, family='passing profile',
         comp=['Forward passes per 90', 'Passes per 90'], needs_ref=False),
    dict(id='V2', name='long share of passing', fn=v2, family='passing profile',
         comp=['Long passes per 90', 'Passes per 90'], needs_ref=False),
    dict(id='V3', name='final-third share of passing', fn=v3, family='passing profile',
         comp=['Passes to final third per 90', 'Passes per 90'], needs_ref=False),
    dict(id='V4', name='forward accuracy premium', fn=v4, family='passing profile',
         comp=['Accurate forward passes, %', 'Accurate passes, %'], needs_ref=False),
    dict(id='V5', name='long accuracy premium', fn=v5, family='passing profile',
         comp=['Accurate long passes, %', 'Accurate passes, %'], needs_ref=False),
    dict(id='V6', name='passes given per pass received', fn=v6, family='passing profile',
         comp=['Passes per 90', 'Received passes per 90'], needs_ref=False),

    dict(id='W1', name='possession-adjusted defensive volume', fn=w1, family='defending',
         comp=['PAdj Interceptions', 'PAdj Sliding tackles'], needs_ref=False),
    dict(id='W2', name='fouls per defensive duel', fn=w2, family='defending',
         comp=['Fouls per 90', 'Defensive duels per 90'], needs_ref=False),
    dict(id='W3', name='cards per foul', fn=w3, family='defending',
         comp=['Yellow cards per 90', 'Fouls per 90'], needs_ref=False),

    dict(id='G1', name='goals prevented per shot faced', fn=g1, family='goalkeeping',
         comp=['Prevented goals per 90', 'Shots against per 90'], needs_ref=False),
    dict(id='G2', name='save rate above shot quality', fn=g2, family='goalkeeping',
         comp=['Save rate, %', 'xG against per 90', 'Shots against per 90'], needs_ref=False),
    dict(id='G3', name='long share of goalkeeper distribution', fn=g3, family='goalkeeping',
         comp=['Long passes per 90', 'Passes per 90'], needs_ref=False),
    dict(id='G4', name='goalkeeper long accuracy premium', fn=g4, family='goalkeeping',
         comp=['Accurate long passes, %', 'Accurate passes, %'], needs_ref=False),

    dict(id='X1', name='progressive runs above age cohort', fn=x1, family='cross-category',
         comp=['Progressive runs per 90', 'age'], needs_ref=True),
    dict(id='X2', name='smart passes above valuation cohort', fn=x2, family='cross-category',
         comp=['Smart passes per 90', 'mv_season_end_eur'], needs_ref=True),
    dict(id='X3', name='progressive accuracy above valuation cohort', fn=x3,
         family='cross-category',
         comp=['Accurate progressive passes, %', 'mv_season_end_eur'], needs_ref=True),
    dict(id='X4', name='progressive passes above age cohort', fn=x4, family='cross-category',
         comp=['Progressive passes per 90', 'age'], needs_ref=True),
]

#  G3 and G4 are defined from fields every position has, but they are goalkeeper constructions:
#  the outfield versions are V2 and V5 and would duplicate them.
ONLY = {'G1': ['GK'], 'G2': ['GK'], 'G3': ['GK'], 'G4': ['GK'],
        'V2': M.OUTFIELD, 'V5': M.OUTFIELD}


def applicable(cand, pos):
    """True when the cell's approved vocabulary holds every component AND the candidate is not
    restricted away from that position."""
    if cand['id'] in ONLY and pos not in ONLY[cand['id']]:
        return False
    return all(c in set(M.inputs(pos, 'single')) for c in cand['comp'])


def build(d, pos, cand):
    try:
        v = cand['fn'](d, pos)
    except (KeyError, ValueError, TypeError):
        return pd.Series(np.nan, index=d.index)
    v = pd.to_numeric(v, errors='coerce')
    return v.replace([np.inf, -np.inf], np.nan)
