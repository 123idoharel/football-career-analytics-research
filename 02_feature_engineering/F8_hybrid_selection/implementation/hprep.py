# -*- coding: utf-8 -*-
"""Hybrid arm: pool loading and the APPROVED categorical / datetime representations.

Approved 2026-12-24. 23 non-numeric candidates: 15 ordinal, 5 unordered, 1 binary,
2 datetime -> elapsed days before the cutoff.

This module only RE-REPRESENTS candidates. It applies no statistical test, no
threshold and no selection rule; those live entirely in the two frozen classical
implementations (`clsfs.py`, `gsel.py`).
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))           # feature_engineering/
S3 = os.path.join(ROOT, 'stage_03_advanced')
POOLS = os.path.join(S3, 'outputs', 'selection', 'llm_select', 'data')
SRC = os.path.join(ROOT, 'stage_01_data_construction', 'data')
sys.path.insert(0, os.path.join(S3, 'implementation'))

import selection_scope as SCOPE                                   # noqa: E402

#: ordered level vocabularies -> integer codes, in the stated order.
ORDINAL = {
 'age_band_at_cutoff':             ['<=21', '22-24', '25-28', '>=29'],
 'age_career_phase':               ['pre_peak', 'peak', 'post_peak'],
 'age_career_stage':               ['development', 'ascending', 'prime', 'veteran'],
 'age_development_stage':          ['youth', 'early_prime', 'peak', 'late'],
 'career_stage_band':              ['<=20', '21-23', '24-26', '>=27'],
 'aerial_dominance_band':          ['<30', '30-45', '45-55', '>=55'],
 'card_discipline_band':           ['0', '>0 and <0.15', '0.15-0.30', '>=0.30'],
 'final_ball_precision_band':      ['<40%', '40-55%', '55-70%', '>=70%'],
 'finishing_quality_band':         ['<5%', '5-10%', '10-15%', '>=15%'],
 'key_pass_creation_band':         ['<0.15', '0.15-0.30', '0.30-0.50', '>=0.50'],
 'pass_completion_band':           ['<75', '75-85', '>=85'],
 'workload_role_band':             ['<900', '900-1799', '1800-2699', '>=2700'],
 'height_stature_band':            ['short', 'average', 'tall'],
 'low_vertical_accuracy_tail_flag': ['at_or_above', 'below_tier_p25'],
}
#: signed ordinal
SIGNED = {'competition_tier_step_s1_vs_s2': {'down': -1, 'same': 0, 'up': 1}}
#: `height_band` is TWO different features sharing a name - encode per unit.
HEIGHT_BAND = {
 'cB/DEF_s': ['short', 'average', 'tall', 'very_tall'],
 'mv/GK_m':  ['under_185', '185_to_191', 'over_191'],
}
#: 'unknown' in mv/GK_m height_band encodes a MISSING height -> restored to NaN
#: (cB/DEF_s has no 'unknown' level).
AS_MISSING = {'height_band': {'unknown'}}
UNORDERED = {'foot', 'pos_primary', 'pos_primary_s1',
             'career_phase_by_competitive_context', 'competition_context_cell'}
DATES = {'tm_prior_max_fee_date_s1', 'tm_prior_last_paid_date_s1'}

SRC_FILE = {'classification_A': 'classification_A', 'classification_B': 'classification_B',
            'market_value': 'market_value'}


def _cutoff_date(key: str, frame: pd.DataFrame) -> pd.Series:
    """One cutoff timestamp per row, from the cell's own source table.

    market_value carries an exact per-row `season_end` (mostly 30 June, 31 December
    for calendar-year leagues) and it is used verbatim. classification_A carries
    `cutoff_season` and classification_B `window_last`, both integer years with no
    season-end date in the table; for those the 30 June convention of the following
    year is used. That approximation is stated in the methodology: it shifts the
    reference by at most six months for calendar-year leagues, against an elapsed
    span that runs to twenty-five years.
    """
    o, p, st = key.split('/')
    f = os.path.join(SRC, SRC_FILE[o], '%s_%s.parquet' % (p, st))
    if o == 'market_value':
        d = pd.read_parquet(f, columns=['obs_id', 'season_end'])
        m = frame[['obs_id']].merge(d, on='obs_id', how='left')
        return pd.to_datetime(m['season_end'], errors='coerce')
    if o == 'classification_A':
        kcol = 'obs_id' if 'obs_id' in frame.columns else 'pid'
        d = pd.read_parquet(f, columns=[kcol, 'cutoff_season'])
        m = frame[[kcol]].merge(d.drop_duplicates(kcol), on=kcol, how='left')
        yr = m['cutoff_season']
    else:
        d = pd.read_parquet(f, columns=['pid', 'depth', 'window_last'])
        m = frame[['pid', 'depth']].merge(d, on=['pid', 'depth'], how='left')
        yr = m['window_last']
    return pd.to_datetime((yr.astype('Float64') + 1).astype('Int64').astype(str)
                          + '-06-30', errors='coerce')


def load_unit(key: str):
    """Return (frame, candidates, unordered, targets, recoding log) for one unit.

    `frame` carries the identity columns, every candidate in its approved
    representation, and the unit's targets. Development rows only - that is what the
    pool contains.
    """
    sub = SCOPE.sub(key)
    d = os.path.join(POOLS, sub)
    X = pd.read_parquet(os.path.join(d, 'candidates.parquet'))
    y = pd.read_parquet(os.path.join(d, 'targets.parquet'))
    idc = [c for c in X.columns if c in ('obs_id', 'pid', 'depth')]
    cands = [c for c in X.columns if c not in idc]
    log, unordered = [], []
    cut = None
    for c in list(cands):
        if c in DATES:
            if cut is None:
                cut = _cutoff_date(key, X)
            days = (cut - pd.to_datetime(X[c], errors='coerce')).dt.days
            X[c] = days.astype('float64')
            log.append(dict(feature=c, treatment='datetime -> elapsed days before cutoff',
                            levels='', n_valid=int(X[c].notna().sum()),
                            note='negative values clipped to NaN' ))
            X.loc[X[c] < 0, c] = np.nan
        elif c in SIGNED:
            s = X[c].astype('object')
            X[c] = s.map(SIGNED[c]).astype('float64')
            log.append(dict(feature=c, treatment='signed ordinal -> -1/0/+1',
                            levels=';'.join('%s=%d' % kv for kv in SIGNED[c].items()),
                            n_valid=int(X[c].notna().sum()), note=''))
        elif c == 'height_band':
            lv = HEIGHT_BAND[sub]
            s = X[c].astype('object')
            s = s.where(~s.isin(AS_MISSING[c]), other=np.nan)
            X[c] = s.map({v: i for i, v in enumerate(lv)}).astype('float64')
            log.append(dict(feature=c, treatment='ordinal -> integer code (per-unit vocabulary)',
                            levels=';'.join('%s=%d' % (v, i) for i, v in enumerate(lv)),
                            n_valid=int(X[c].notna().sum()),
                            note="'unknown' restored to MISSING"))
        elif c in ORDINAL:
            lv = ORDINAL[c]
            s = X[c].astype('object')
            X[c] = s.map({v: i for i, v in enumerate(lv)}).astype('float64')
            log.append(dict(feature=c, treatment='ordinal -> integer code',
                            levels=';'.join('%s=%d' % (v, i) for i, v in enumerate(lv)),
                            n_valid=int(X[c].notna().sum()), note=''))
        elif c in UNORDERED or X[c].dtype == object or str(X[c].dtype) == 'category':
            unordered.append(c)
            X[c] = X[c].astype('object')
            log.append(dict(feature=c, treatment='unordered categorical',
                            levels='%d levels' % X[c].nunique(dropna=True),
                            n_valid=int(X[c].notna().sum()), note=''))
    # every mapped ordinal must be fully recoded where it was observed
    for r in log:
        if 'ordinal' in r['treatment'] and r['n_valid'] == 0:
            raise AssertionError('%s: %s recoded to all-NaN - level vocabulary mismatch'
                                 % (key, r['feature']))
    tgts = [c for c in y.columns if c not in idc]
    frame = X.merge(y, on=idc, how='inner')
    assert len(frame) == len(X), '%s: target join changed the row count' % key
    return frame, cands, sorted(unordered), tgts, pd.DataFrame(log)


def units(objective: str = None):
    ks = SCOPE.cells('completed')
    return [k for k in ks if objective is None or k.startswith(objective)]
