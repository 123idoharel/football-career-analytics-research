# -*- coding: utf-8 -*-
"""Does the hybrid measures builder reproduce the classical arm's measurement exactly?

The hybrid market-value arm must differ from the classical one ONLY in its candidate pool.
That claim is testable: wherever the two pools share a feature, the measured association must
be the same number. Classical names carry no slot suffix; hybrid latest-season names end
`_s1`, so names are reconciled before comparison (the two are bit-identical columns - verified
earlier for classification).
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
CLS = os.path.join(hprep.ROOT, 'stage_02_classical', 'market_value', 'final', 'selection',
                   'evidence', 'g01_measures.csv')

A = pd.read_csv(CLS)
rows, detail = [], []
for key in hprep.units('market_value'):
    _, pos, setting = key.split('/')
    sub = hprep.SCOPE.sub(key)
    H = pd.read_csv(os.path.join(OUT, sub, 'measures.csv'))
    H['base'] = H['variable'].str.replace(r'_s1$', '', regex=True)
    cl = A[(A['pos'] == pos) & (A['setting'] == setting)].copy()
    cl['base'] = cl['variable']
    m = cl.merge(H, on=['base', 'horizon'], suffixes=('_cls', '_hyb'))
    same_n = np.isclose(m['n_cls'], m['n_hyb'], rtol=0, atol=0)
    comp = m[same_n]
    res = dict(unit=key, shared_variables=int(m['base'].nunique()),
               shared_rows=len(m), rows_same_support=int(same_n.sum()),
               vars_support_differs=';'.join(sorted(m.loc[~same_n, 'base'].unique())))
    for c in ('abs_rho', 'eta'):
        x, y = comp[c + '_cls'], comp[c + '_hyb']
        ok = x.notna() & y.notna()
        res[c + '_compared'] = int(ok.sum())
        res[c + '_exact'] = int(np.isclose(x[ok], y[ok], rtol=0, atol=1e-9).sum())
        res[c + '_max_abs_diff'] = (float((x[ok] - y[ok]).abs().max()) if ok.any() else np.nan)
    rows.append(res)
    d = m[['base', 'horizon', 'n_cls', 'n_hyb', 'coverage_cls', 'coverage_hyb',
           'abs_rho_cls', 'abs_rho_hyb', 'eta_cls', 'eta_hyb']].copy()
    d.insert(0, 'unit', key)
    detail.append(d)
    print('  %-26s %3d vars  %3d rows  support-identical %3d  rho exact %3d/%3d  '
          'eta exact %3d/%3d  (differs: %s)'
          % (key, res['shared_variables'], res['shared_rows'], res['rows_same_support'],
             res['abs_rho_exact'], res['abs_rho_compared'],
             res['eta_exact'], res['eta_compared'], res['vars_support_differs'] or 'none'))

R = pd.DataFrame(rows)
R.to_csv(os.path.join(OUT, 'VALIDATION_mv_measure_reproduction.csv'), index=False,
         encoding='utf-8-sig')
pd.concat(detail, ignore_index=True).to_csv(
    os.path.join(OUT, 'VALIDATION_mv_measure_reproduction_detail.csv'), index=False,
    encoding='utf-8-sig')
print()
print('TOTAL shared rows with identical support: %d' % R['rows_same_support'].sum())
print('  abs_rho exact: %d of %d   (max abs diff %.2e)'
      % (R['abs_rho_exact'].sum(), R['abs_rho_compared'].sum(), R['abs_rho_max_abs_diff'].max()))
print('  eta     exact: %d of %d   (max abs diff %.2e)'
      % (R['eta_exact'].sum(), R['eta_compared'].sum(), R['eta_max_abs_diff'].max()))
