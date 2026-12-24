# -*- coding: utf-8 -*-
"""
The TRANSFER candidates: constructions approved for career classification that this objective
never built.

The comparison in `COMPARISON_CLASSIFICATION.md` identifies exactly which of the fifteen agreed
classification definitions have no market-value counterpart.  Four were never constructed here at
all, and one was constructed at a different scope.  They are measured with the round-two
instrument so the decision rests on this objective's own development data, not on the fact that
another objective approved them -- which is the instruction the review gave at the start of this
work and repeats now.

    T1 = F001  xG per 90 + xA per 90                     (outfield)
    T2 = F005  Offensive duels per 90 / Duels per 90      (outfield)
    T3 = F086  Smart passes per 90 / Passes per 90        (outfield)
    T4 = F087  Through passes per 90 / Passes per 90      (outfield)
    T5 = F024  Forward passes per 90 / Passes per 90      (GOALKEEPERS ONLY)

T5 is the one scope difference.  Market value measured the forward-pass share pooled over all four
positions as `V1` and held it; classification approved it for goalkeepers alone.  A pooled verdict
does not settle a restricted one, so it is re-measured here at the restricted scope.

The two classification quadratics (`Q_XG`, `Q_SH`) are deliberately NOT re-measured.  Section 4 of
`REPORT_EXTENDED.md` already measured rank-space curvature against the target for every metric
clearing the partial floor, including `xG per 90` and `Shots per 90` for forwards, and found the
largest curvature anywhere to be 0.00449 on a relationship whose own rho is under half the noise
floor.  Measuring the squares again would not add evidence; it would re-ask a question this
objective has answered.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
from _cand2 import _n, _ratio


def t1(d, p):
    return _n(d, 'xG per 90') + _n(d, 'xA per 90')


def t2(d, p):
    return _ratio(_n(d, 'Offensive duels per 90'), _n(d, 'Duels per 90'))


def t3(d, p):
    return _ratio(_n(d, 'Smart passes per 90'), _n(d, 'Passes per 90'))


def t4(d, p):
    return _ratio(_n(d, 'Through passes per 90'), _n(d, 'Passes per 90'))


def t5(d, p):
    return _ratio(_n(d, 'Forward passes per 90'), _n(d, 'Passes per 90'))


CANDIDATES = [
    dict(id='T1', name='expected involvement per 90', fn=t1, family='finishing',
         classification_id='F001', scope=M.OUTFIELD, needs_ref=False,
         comp=['xG per 90', 'xA per 90']),
    dict(id='T2', name='offensive share of contests', fn=t2, family='duels',
         classification_id='F005', scope=M.OUTFIELD, needs_ref=False,
         comp=['Offensive duels per 90', 'Duels per 90']),
    dict(id='T3', name='smart-pass share of passing', fn=t3, family='creation',
         classification_id='F086', scope=M.OUTFIELD, needs_ref=False,
         comp=['Smart passes per 90', 'Passes per 90']),
    dict(id='T4', name='through-pass share of passing', fn=t4, family='progression',
         classification_id='F087', scope=M.OUTFIELD, needs_ref=False,
         comp=['Through passes per 90', 'Passes per 90']),
    dict(id='T5', name='forward share of goalkeeper distribution', fn=t5, family='passing profile',
         classification_id='F024', scope=['GK'], needs_ref=False,
         comp=['Forward passes per 90', 'Passes per 90']),
]


def applicable(cand, pos):
    if pos not in cand['scope']:
        return False
    return all(c in set(M.inputs(pos, 'single')) for c in cand['comp'])


def build(d, pos, cand):
    try:
        v = cand['fn'](d, pos)
    except (KeyError, ValueError, TypeError):
        return pd.Series(np.nan, index=d.index)
    return pd.to_numeric(v, errors='coerce').replace([np.inf, -np.inf], np.nan)
