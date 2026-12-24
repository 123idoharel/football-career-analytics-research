# -*- coding: utf-8 -*-
"""Audit: does every figure in HYBRID_SUMMARY.csv match the artefacts it claims to describe?"""
from __future__ import annotations
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hprep, hrun, gsel
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
S = pd.read_csv(os.path.join(OUT, 'HYBRID_SUMMARY.csv'))
SEL = pd.read_csv(os.path.join(OUT, 'HYBRID_SELECTED_FEATURES.csv'))
rows = []
for _, r in S.iterrows():
    d = os.path.join(OUT, r['dir']); u = r['unit']
    sf = pd.read_csv(os.path.join(d, 'selected_features.csv'))
    red = pd.read_csv(os.path.join(d, 'redundancy.csv'))
    rel = pd.read_csv(os.path.join(d, 'relevance.csv'))
    X = pd.read_parquet(os.path.join(d, 'selected.parquet'))
    idc = [c for c in X.columns if c in ('obs_id', 'pid', 'depth')]
    feats = [c for c in X.columns if c not in idc]
    cl = pd.read_csv(os.path.join(hprep.POOLS, r['dir'], 'candidates.csv'))
    pk = (len(pd.read_csv(os.path.join(d, 'parked.csv')))
          if os.path.exists(os.path.join(d, 'parked.csv')) else 0)
    pooled = SEL[SEL['unit'] == u]
    e = dict(unit=u,
        vars_summary=int(r['selected_variables']), vars_file=len(sf), vars_pooled=len(pooled),
        cols_summary=int(r['feature_columns']), cols_parquet=len(feats),
        orig_summary=int(r['orig']), orig_file=int((sf['origin'] == 'orig').sum()),
        gen_summary=int(r['gen']), gen_file=int((sf['origin'] == 'gen').sum()),
        removed_summary=int(r['removed_redundant']), removed_file=len(red),
        parked_summary=int(r['parked']), parked_file=pk,
        cand_summary=int(r['candidates']), cand_pool=len(cl),
        rows_summary=int(r['rows']), rows_parquet=len(X),
        relevance_rows=len(rel))
    rows.append(e)
A = pd.DataFrame(rows)
pairs = [('vars_summary','vars_file'),('vars_summary','vars_pooled'),
         ('cols_summary','cols_parquet'),('orig_summary','orig_file'),
         ('gen_summary','gen_file'),('removed_summary','removed_file'),
         ('parked_summary','parked_file'),('cand_summary','cand_pool'),
         ('rows_summary','rows_parquet')]
print('=== summary vs artefact, 24 units ===')
bad = False
for a, b in pairs:
    m = (A[a] != A[b])
    print('  %-22s vs %-16s  mismatches: %d' % (a, b, int(m.sum())))
    if m.any():
        bad = True
        print(A.loc[m, ['unit', a, b]].to_string(index=False))
print()
print('ALL CONSISTENT:', not bad)
A.to_csv(os.path.join(OUT, 'AUDIT_summary_vs_artefacts.csv'), index=False, encoding='utf-8-sig')
print()
print('=== cross-check: orig+gen == selected vars, per unit ===')
print('  mismatches:', int(((A['orig_file'] + A['gen_file']) != A['vars_file']).sum()))
print()
print('=== mv: candidates never measured (no horizon reached MIN_N=%d) ===' % gsel.MIN_N)
tot = 0
for key in hprep.units('market_value'):
    sub = hprep.SCOPE.sub(key)
    meas = pd.read_csv(os.path.join(OUT, sub, 'measures.csv'))
    cl = pd.read_csv(os.path.join(hprep.POOLS, sub, 'candidates.csv'))
    miss = sorted(set(cl['feature']) - set(meas['variable']))
    tot += len(miss)
    print('  %-26s %3d of %3d  %s' % (key, len(miss), len(cl),
          (';'.join(miss)[:70] + ('...' if len(';'.join(miss)) > 70 else '')) if miss else ''))
print('  TOTAL never measured:', tot)
