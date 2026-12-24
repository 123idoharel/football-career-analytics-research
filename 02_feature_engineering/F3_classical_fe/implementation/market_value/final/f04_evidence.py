# -*- coding: utf-8 -*-
"""
f04 -- the association evidence for the final approved inventory.

Two statistics per feature per horizon, and nothing else:

  *  the SIGNED Spearman correlation with the target;
  *  the SIGNED partial Spearman after rank-residualising on age and log current market value.

No permutation floor, no significance threshold, no model contribution, no screening rule.  The
review restricted the feature-engineering justification to professional motivation plus these two
measurements, so these are the two that are computed.

It is measured on the DELIVERED datasets rather than on the source panels, so the table also
confirms that the shipped data reproduces the evidence the proposal was approved on.  Development
rows only.

A feature that is itself a function of current market value is residualised on AGE ONLY, because
residualising it on log market value would remove part of its own definition.  Those features are
labelled, not silently given a different number.

    python -u -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import f01_spec as S
import _mv as M
import _x as X

MIN_N = 200

#  features built from the player's own market value: the log-value control would be circular
MV_BASED = {'A1', 'A2', 'A5', 'C2', 'E4', 'HA1', 'HA3', 'HA5'}

rows = []
for setting in ('single', 'multi'):
    for pos in S.POS:
        nm = 'mv_%s_%s' % (pos, setting)
        d = pd.read_parquet(os.path.join(S.DATA, '%s.parquet' % nm))
        d = d[d.split == 'development'].reset_index(drop=True)
        reg = pd.read_csv(os.path.join(S.REG, 'REG_%s.csv' % nm)).set_index('column')

        age = pd.to_numeric(d['age'], errors='coerce').to_numpy(float)
        mv = pd.to_numeric(d['mv_season_end_eur'], errors='coerce').to_numpy(float)
        mvlog = np.log(np.where(mv > 0, mv, np.nan))

        #  the ENGINEERED features only: the raw inputs are the approved shared layer and are
        #  documented there, not re-justified here
        feats = [c for c in reg.index
                 if reg.loc[c, 'is_candidate_input']
                 and reg.loc[c, 'block'] != 'raw input']
        for c in feats:
            v = pd.to_numeric(d[c], errors='coerce').to_numpy(float)
            Z = [age] if c in MV_BASED else [age, mvlog]
            for h in S.HORIZONS:
                y = d['y_%d' % h].to_numpy(float)
                ok = np.isfinite(v) & np.isfinite(y)
                if ok.sum() < MIN_N:
                    continue
                rows.append(dict(
                    setting=setting, pos=pos, feature=c,
                    block=reg.loc[c, 'block'], group=reg.loc[c, 'group'],
                    metric=reg.loc[c, 'metric'], operator=reg.loc[c, 'operator'],
                    horizon=h, n=int(ok.sum()),
                    coverage=float(np.isfinite(v).mean()),
                    rho=M.spearman(v[ok], y[ok]),
                    partial=X.partial_rho(v[ok], y[ok], [z[ok] for z in Z]),
                    control='age' if c in MV_BASED else 'age + log market value'))
        del d
        print('   %-6s %-4s  %d engineered features' % (setting, pos, len(feats)))

R = pd.DataFrame(rows)
R.to_csv(os.path.join(S.EVID, 'f04_associations.csv'), index=False, encoding='utf-8')

#  the per-feature summary: the unit the inventory documents
G = R.groupby(['setting', 'pos', 'feature', 'block', 'group', 'metric', 'operator',
               'control'], dropna=False).agg(
    n_median=('n', 'median'), coverage=('coverage', 'first'),
    rho_h1=('rho', lambda s: s.iloc[0]),
    rho_min=('rho', 'min'), rho_max=('rho', 'max'),
    partial_min=('partial', 'min'), partial_max=('partial', 'max'),
    abs_rho_median=('rho', lambda s: s.abs().median()),
    abs_partial_median=('partial', lambda s: s.abs().median()),
    all_positive=('partial', lambda s: bool((s > 0).all())),
    all_negative=('partial', lambda s: bool((s < 0).all()))).reset_index()
G['one_sign'] = G.all_positive | G.all_negative
G.to_csv(os.path.join(S.EVID, 'f04_feature_summary.csv'), index=False, encoding='utf-8')

#  cross-check against the evidence the proposal was approved on
prior = []
for fn in ('m39_shared_evidence.csv', 'm27_hist_candidates.csv', 'm33_def_group_a.csv'):
    p = os.path.join(M.EVID, fn)
    if not os.path.exists(p):
        continue
    t = pd.read_csv(p)
    if 'block' in t.columns:
        t = t[t.block == 'professional']
    if 'id' in t.columns:
        t = t.rename(columns={'id': 'feature'})
    keep = [c for c in ('pos', 'feature', 'horizon', 'rho', 'partial_age_value') if c in t.columns]
    if len(keep) == 5:
        prior.append(t[keep].assign(source=fn))
CHK = pd.DataFrame()
if prior:
    P = pd.concat(prior, ignore_index=True).drop_duplicates(['pos', 'feature', 'horizon'],
                                                            keep='first')
    CHK = R[R.setting == 'multi'].merge(
        P.rename(columns={'rho': 'rho_prior', 'partial_age_value': 'partial_prior'}),
        on=['pos', 'feature', 'horizon'], how='inner')
    CHK['rho_agrees'] = (CHK.rho - CHK.rho_prior).abs() < 1e-9
    CHK['partial_agrees'] = (CHK.partial - CHK.partial_prior).abs() < 1e-9
    CHK.to_csv(os.path.join(S.EVID, 'f04_crosscheck.csv'), index=False, encoding='utf-8')

L = []
L.append('f04 -- association evidence for the final approved inventory')
L.append('=' * 100)
L.append('')
L.append('%d (setting, position, feature, horizon) cells over %d features.'
         % (len(R), R.groupby(['setting', 'pos', 'feature']).ngroups))
L.append('')
if len(CHK):
    L.append('CROSS-CHECK against the evidence the proposal was approved on:')
    L.append('  %d cells overlap. rho agrees on %d of %d; partial agrees on %d of %d.'
             % (len(CHK), int(CHK.rho_agrees.sum()), len(CHK),
                int(CHK.partial_agrees.sum()), len(CHK)))
    L.append('  largest deviation: rho %.3e, partial %.3e'
             % (float((CHK.rho - CHK.rho_prior).abs().max()),
                float((CHK.partial - CHK.partial_prior).abs().max())))
    dis = CHK[~CHK.partial_agrees]
    if len(dis):
        L.append('  cells where the partial differs (the control set changed for mv-based '
                 'features): %d' % len(dis))
        L.append('  ' + ', '.join(sorted(set(dis.feature))[:8]))
    L.append('')
L.append('PER-BLOCK SUMMARY (multi setting, median over horizons)')
t = G[G.setting == 'multi'].groupby(['pos', 'block']).agg(
    features=('feature', 'nunique'),
    abs_rho=('abs_rho_median', 'median'),
    abs_partial=('abs_partial_median', 'median'),
    one_sign=('one_sign', 'sum')).reset_index()
L.append(t.to_string(index=False, float_format=lambda v: '%.4f' % v))
L.append('')
L.append('PROFESSIONAL BLOCK BY OPERATOR (multi setting)')
pb = G[(G.setting == 'multi') & (G.block == 'B professional development')]
t2 = pb.groupby('operator').agg(
    constructions=('feature', 'nunique'),
    abs_rho=('abs_rho_median', 'median'),
    abs_partial=('abs_partial_median', 'median'),
    one_sign=('one_sign', 'sum')).reset_index()
L.append(t2.to_string(index=False, float_format=lambda v: '%.4f' % v))
L.append('')
L.append('f04 complete')
io.open(os.path.join(S.EVID, 'f04_log.txt'), 'w', encoding='utf-8').write('\n'.join(L))
print('')
print('\n'.join(L))
