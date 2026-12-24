# -*- coding: utf-8 -*-
"""Hybrid arm: run the APPROVED classical selection on the MALMAS-augmented pools.

Classification -> clsfs.fit (frozen, approved 2026-12-22).
Market value    -> gsel.select (frozen, approved 2026-12-23) over a measurements frame
                   built with the SAME g00_stats primitives the classical arm used.

No stage, test, threshold or optimisation is added. The only difference from the
classical arm is the candidate pool.
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy import stats

import hprep
from hprep import ROOT

CLS = os.path.join(ROOT, 'stage_02_classical', 'career_classification',
                   'feature_selection', 'final', 'select')
MVS = os.path.join(ROOT, 'stage_02_classical', 'market_value', 'final', 'selection', 'scripts')
for p in (CLS, MVS):
    if p not in sys.path:
        sys.path.insert(0, p)

import clsfs                                                     # noqa: E402
import gsel                                                      # noqa: E402
from g00_stats import eta_corrected, feature_groups              # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
HOR = [1, 2, 3]


# ------------------------------------------------------------------ market value
def mv_measures(frame, cands, unordered, id_col='pid'):
    """One row per (variable, horizon) with abs_rho and eta.

    Reproduces g01_measures.py for the two measures the ADOPTED rule uses. The
    partial correlation and distance correlation that g01 also recorded are not
    computed: `gsel.select` screens on ('abs_rho', 'eta') only, so they would be
    measured and discarded.
    """
    rows = []
    for c in cands:
        is_cat = c in unordered
        raw = frame[c]
        v = None if is_cat else pd.to_numeric(raw, errors='coerce').to_numpy(float)
        present = raw.notna().to_numpy() if is_cat else np.isfinite(v)
        cov = float(present.mean())
        for h in HOR:
            y = frame['y_%d' % h].to_numpy(float)
            ok = present & np.isfinite(y)
            n = int(ok.sum())
            if n < gsel.MIN_N:
                continue
            yo = y[ok]
            g = feature_groups(raw[ok].to_numpy() if is_cat else v[ok], is_cat)
            eta, eta2, eps2, k = eta_corrected(g, yo) if g is not None else (np.nan,) * 4
            arho = np.nan if is_cat else abs(stats.spearmanr(v[ok], yo).statistic)
            rows.append(dict(variable=c, horizon=h, is_categorical=is_cat, n=n,
                             coverage=cov, abs_rho=arho, eta=eta, eta2=eta2,
                             eps2=eps2, bins=k))
    return pd.DataFrame(rows)


def run_mv(key):
    frame, cands, unordered, tgts, log = hprep.load_unit(key)
    t0 = time.time()
    meas = mv_measures(frame, cands, unordered)
    res = gsel.select(frame, cands, meas, target_cols=['y_%d' % h for h in HOR],
                      categorical=unordered, id_col='pid')
    dt = time.time() - t0
    sel = sorted(res['selected'])
    n_cols, cat_detail = gsel.encoded_columns(sel, res['pooling'],
                                              categorical=unordered, drop_first=True)
    return dict(key=key, frame=frame, cands=cands, unordered=unordered, targets=tgts,
                recode=log, measures=meas, result=res, selected=sel,
                n_columns=int(n_cols), cat_detail=cat_detail, seconds=dt)


# ---------------------------------------------------------------- classification
def run_cls(key):
    frame, cands, unordered, tgts, log = hprep.load_unit(key)
    t0 = time.time()
    sel = clsfs.fit(frame, cands, unordered=unordered, config=clsfs.APPROVED)
    dt = time.time() - t0
    return dict(key=key, frame=frame, cands=cands, unordered=unordered, targets=tgts,
                recode=log, selection=sel, selected=list(sel.variables),
                columns=list(sel.columns), n_columns=len(sel.columns), seconds=dt)


def run(key):
    return run_mv(key) if key.startswith('market_value') else run_cls(key)
