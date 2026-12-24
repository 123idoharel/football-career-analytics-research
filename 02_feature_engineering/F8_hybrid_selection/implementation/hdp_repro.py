# -*- coding: utf-8 -*-
"""Does the hybrid dp measurement reproduce the classical dp arm's own numbers?

The hybrid dp arm must differ from the classical dp arm ONLY in its candidate pool. That is
testable: wherever the two pools share a feature in the same unit, the measured association
against the same target must be the same number. Classical names are unsuffixed in the single
setting and `_s1`-suffixed in multi, so names are reconciled before comparison.
"""
from __future__ import annotations

import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
from hprep import ROOT

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                                   'out', 'dp', 'selection'))
CLS = os.path.join(ROOT, 'stage_02_classical', 'destination_performance', 'selection',
                   'evidence', 's01_measures.csv')
SLOT = re.compile(r'_s1$')
UNITS = {'GK_s': ('GK', 'single'), 'DEF_s': ('DEF', 'single'), 'MID_s': ('MID', 'single'),
         'FWD_s': ('FWD', 'single'), 'GK_m': ('GK', 'multi'), 'DEF_m': ('DEF', 'multi'),
         'MID_m': ('MID', 'multi'), 'FWD_m': ('FWD', 'multi')}


def main():
    A = pd.read_csv(CLS)
    H = pd.read_csv(os.path.join(OUT, 'DP_MEASURES.csv'))
    rows, detail = [], []
    for u, (pos, setting) in UNITS.items():
        h = H[H['unit'] == u].copy()
        h['base'] = h['variable'].str.replace(SLOT, '', regex=True)
        a = A[(A['pos'] == pos) & (A['setting'] == setting)].copy()
        a['base'] = a['variable'].str.replace(SLOT, '', regex=True)
        m = a.merge(h, on=['base', 'target'], suffixes=('_cls', '_hyb'))
        res = dict(unit=u, shared_variables=int(m['base'].nunique()), shared_rows=len(m))
        for c in ('abs_rho', 'eta'):
            x, y = m[c + '_cls'], m[c + '_hyb']
            ok = x.notna() & y.notna()
            res[c + '_compared'] = int(ok.sum())
            res[c + '_exact'] = int(np.isclose(x[ok], y[ok], rtol=0, atol=1e-9).sum())
            res[c + '_max_abs_diff'] = float((x[ok] - y[ok]).abs().max()) if ok.any() \
                else np.nan
            res[c + '_both_nan'] = int((x.isna() & y.isna()).sum())
        rows.append(res)
        d = m[['base', 'target', 'abs_rho_cls', 'abs_rho_hyb', 'eta_cls', 'eta_hyb']].copy()
        d.insert(0, 'unit', u)
        detail.append(d)
        print('  %-6s %3d vars %4d rows | rho exact %4d/%4d (max %.2e) | '
              'eta exact %4d/%4d (max %.2e)'
              % (u, res['shared_variables'], res['shared_rows'],
                 res['abs_rho_exact'], res['abs_rho_compared'],
                 res['abs_rho_max_abs_diff'] if res['abs_rho_compared'] else 0,
                 res['eta_exact'], res['eta_compared'],
                 res['eta_max_abs_diff'] if res['eta_compared'] else 0))
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(OUT, 'DP_MEASURE_REPRODUCTION.csv'), index=False,
             encoding='utf-8-sig')
    pd.concat(detail, ignore_index=True).to_csv(
        os.path.join(OUT, 'DP_MEASURE_REPRODUCTION_DETAIL.csv'), index=False,
        encoding='utf-8-sig')
    print()
    print('TOTAL shared (variable, target) rows: %d over %d dataset-variables'
          % (R['shared_rows'].sum(), R['shared_variables'].sum()))
    print('  abs_rho exact %d of %d   max abs diff %.2e'
          % (R['abs_rho_exact'].sum(), R['abs_rho_compared'].sum(),
             R['abs_rho_max_abs_diff'].max()))
    print('  eta     exact %d of %d   max abs diff %.2e'
          % (R['eta_exact'].sum(), R['eta_compared'].sum(), R['eta_max_abs_diff'].max()))
    return R


if __name__ == '__main__':
    main()
