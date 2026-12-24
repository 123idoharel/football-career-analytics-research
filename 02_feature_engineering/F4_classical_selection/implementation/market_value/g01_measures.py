# -*- coding: utf-8 -*-
"""
g01 -- relevance measures for every candidate variable in the eight delivered datasets.

Four statistics per (dataset, variable, horizon), and the coverage they are computed on:

  abs_rho    |Spearman rho| with the continuous target.  Monotone association only.  UNDEFINED
             for an unordered categorical, which is a property of the statistic, not a gap.

  eta        the bias-corrected CORRELATION RATIO on the correlation scale: the share of the
             TARGET's variance that lies between groups of the FEATURE, square-rooted.  The
             target is NOT discretized -- the FEATURE is, into deciles, and an unordered
             categorical uses its own categories as the groups.  Sees any shape of dependence,
             monotone or not.

  dcor       distance correlation -- the ALTERNATIVE under consideration.  Zero only under
             independence.  Subsampled, so its seed sensitivity is measured too.

  abs_partial  |partial Spearman| after rank-residualising on age and log current market value.
             Carried as a COMPARISON configuration, not as a proposed criterion.

No model is fitted, no feature is selected and no threshold is applied here.  Development rows
only.

    python -u -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SEL = os.path.dirname(HERE)
FINAL = os.path.dirname(SEL)
MV = os.path.dirname(FINAL)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(FINAL, 'scripts'))
sys.path.insert(0, os.path.join(MV, 'eda', 'scripts'))

import numpy as np
import pandas as pd

import f01_spec as S
import _mv as M
import _x as X
from g00_stats import eta_corrected, feature_groups, BINS, MIN_GROUP

EVID = os.path.join(SEL, 'evidence')
if not os.path.isdir(EVID):
    os.makedirs(EVID)

DCOR_CAP = 4000
MIN_N = 200
MV_BASED = {'A1', 'A2', 'A5', 'C2', 'E4', 'HA1', 'HA3', 'HA5', 'mv_season_end_eur',
            'mv_season_start_eur'}


rows, stab = [], []
t0 = time.time()
for setting in ('single', 'multi'):
    for pos in S.POS:
        nm = 'mv_%s_%s' % (pos, setting)
        d = pd.read_parquet(os.path.join(S.DATA, '%s.parquet' % nm))
        d = d[d.split == 'development'].reset_index(drop=True)
        reg = pd.read_csv(os.path.join(S.REG, 'REG_%s.csv' % nm)).set_index('column')
        cands = [c for c in reg.index if reg.loc[c, 'is_candidate_input']]

        age = pd.to_numeric(d['age'], errors='coerce').to_numpy(float)
        mvv = pd.to_numeric(d['mv_season_end_eur'], errors='coerce').to_numpy(float)
        mvlog = np.log(np.where(mvv > 0, mvv, np.nan))

        for c in cands:
            is_cat = c in M.CATEGORICAL
            raw = d[c]
            v_num = pd.to_numeric(raw, errors='coerce').to_numpy(float) if not is_cat else None
            present = raw.notna().to_numpy() if is_cat else np.isfinite(v_num)
            for h in S.HORIZONS:
                y = d['y_%d' % h].to_numpy(float)
                ok = present & np.isfinite(y)
                nn = int(ok.sum())
                if nn < MIN_N:
                    continue
                yo = y[ok]
                g = feature_groups(raw[ok].to_numpy() if is_cat else v_num[ok], is_cat)
                eta, eta2, eps2, k = eta_corrected(g, yo) if g is not None else (np.nan,) * 4
                if is_cat:
                    arho = apar = dc = np.nan
                else:
                    x = v_num[ok]
                    arho = abs(M.spearman(x, yo))
                    Z = [age[ok]] if c in MV_BASED else [age[ok], mvlog[ok]]
                    apar = abs(X.partial_rho(x, yo, Z))
                    dc = M.dcor(x, yo, cap=DCOR_CAP)
                rows.append(dict(
                    setting=setting, pos=pos, variable=c, horizon=h,
                    block=reg.loc[c, 'block'], group=reg.loc[c, 'group'],
                    metric=reg.loc[c, 'metric'], operator=reg.loc[c, 'operator'],
                    is_categorical=is_cat, n=nn, coverage=float(present.mean()),
                    abs_rho=arho, eta=eta, eta2=eta2, eps2=eps2, bins=k,
                    abs_partial=apar, dcor=dc))
        #  seed sensitivity of the subsampled statistic, on a fixed slice of this dataset
        for c in cands[:20]:
            if c in M.CATEGORICAL:
                continue
            x = pd.to_numeric(d[c], errors='coerce').to_numpy(float)
            y = d['y_1'].to_numpy(float)
            ok = np.isfinite(x) & np.isfinite(y)
            if ok.sum() < MIN_N:
                continue
            vals = [M.dcor(x[ok], y[ok], cap=DCOR_CAP, seed=sd)
                    for sd in (20261222, 777, 4242)]
            stab.append(dict(setting=setting, pos=pos, variable=c, n=int(ok.sum()),
                             d1=vals[0], d2=vals[1], d3=vals[2],
                             spread=float(np.nanmax(vals) - np.nanmin(vals))))
        print('   %-6s %-4s  %3d candidate variables   (%.1f min elapsed)'
              % (setting, pos, len(cands), (time.time() - t0) / 60.0))
        del d

R = pd.DataFrame(rows)
R.to_csv(os.path.join(EVID, 'g01_measures.csv'), index=False, encoding='utf-8')
ST = pd.DataFrame(stab)
ST.to_csv(os.path.join(EVID, 'g01_dcor_stability.csv'), index=False, encoding='utf-8')

L = ['g01 -- relevance measures', '=' * 80, '']
L.append('%d (dataset, variable, horizon) cells over %d candidate variables in 8 datasets.'
         % (len(R), R.groupby(['setting', 'pos', 'variable']).ngroups))
L.append('')
L.append('MEASURE DISTRIBUTIONS (all cells)')
L.append(R[['abs_rho', 'eta', 'dcor', 'abs_partial']].describe(
    percentiles=[0.5, 0.9, 0.99]).to_string(float_format=lambda v: '%.4f' % v))
L.append('')
L.append('UNORDERED CATEGORICALS -- Spearman is undefined, the correlation ratio is not')
cat = R[R.is_categorical]
L.append('  %d cells over %d variables: %s'
         % (len(cat), cat.variable.nunique(), ', '.join(sorted(cat.variable.unique()))))
L.append(cat.groupby(['pos', 'setting', 'variable']).eta.max().to_string())
L.append('')
L.append('DISTANCE CORRELATION -- sensitivity to the subsample seed')
if len(ST):
    L.append('  %d variables measured at three seeds. Median spread %.4f, 90th percentile %.4f, '
             'max %.4f.' % (len(ST), ST.spread.median(), ST.spread.quantile(0.9),
                            ST.spread.max()))
    L.append('  For reference, the threshold steps under consideration are 0.015 apart '
             '(0.085 / 0.070 / 0.050).')
L.append('')
io.open(os.path.join(EVID, 'g01_log.txt'), 'w', encoding='utf-8').write('\n'.join(L))
print('')
print('\n'.join(L))
