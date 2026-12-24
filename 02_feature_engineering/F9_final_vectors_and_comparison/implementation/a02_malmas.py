# -*- coding: utf-8 -*-
"""a02 -- MALMAS production results over all 32 cells, from the preserved run artefacts.

Reads outputs/REGISTRY.csv, each cell's candidates.csv, provenance.csv and manifest.json.
Writes tables/T02_malmas_production.csv and prints the per-objective and per-round summaries.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.dirname(HERE)
FE = os.path.join(os.path.dirname(RDIR), 'feature_engineering')
S3 = os.path.join(FE, 'stage_03_advanced')
TAB = os.path.join(RDIR, 'tables')


def main():
    R = pd.read_csv(os.path.join(S3, 'outputs', 'REGISTRY.csv'))
    rows = []
    for _, r in R.iterrows():
        d = os.path.join(S3, str(r['path']).replace('\\', os.sep))
        rec = dict(cell=r['cell'], objective=r['objective'], position=r['position'],
                   setting=r['setting'], rows=int(r['rows']),
                   features=int(r['features']), definitions=int(r['definitions']),
                   calls=int(r['calls']), spend_usd=float(r['spend_usd']))
        # every candidate evaluated, accepted or not
        cp = os.path.join(d, 'candidates.csv')
        if os.path.exists(cp):
            C = pd.read_csv(cp)
            rec['candidates'] = len(C)
            acc = [c for c in C.columns if c.lower() in
                   ('accepted', 'is_accepted', 'accept', 'status', 'outcome')]
            if acc:
                a = C[acc[0]]
                rec['accepted'] = int(a.sum()) if a.dtype == bool else \
                    int(a.astype(str).str.lower().isin(['true', 'accepted', '1']).sum())
            g = [c for c in C.columns if c.lower() == 'gain']
            if g:
                rec['accepted_gain_pos'] = int((pd.to_numeric(C[g[0]],
                                                              errors='coerce') > 0).sum())
                rec['median_gain_accepted'] = float(
                    pd.to_numeric(C.loc[pd.to_numeric(C[g[0]], errors='coerce') > 0, g[0]],
                                  errors='coerce').median())
            rd = [c for c in C.columns if c.lower() in ('round', 'round_index', 'r')]
            if rd:
                rec['rounds_observed'] = int(pd.to_numeric(C[rd[0]],
                                                           errors='coerce').nunique())
        # manifest: configuration and measured effective run
        mp = os.path.join(d, 'manifest.json')
        if os.path.exists(mp):
            M = json.load(open(mp, encoding='utf-8'))
            for k in ('wall_seconds', 'wall_hours', 'input_tokens', 'output_tokens',
                      'rounds', 'targets'):
                v = M.get(k)
                if v is None and isinstance(M.get('measured'), dict):
                    v = M['measured'].get(k)
                if v is None and isinstance(M.get('config'), dict):
                    v = M['config'].get(k)
                if v is not None and not isinstance(v, (dict, list)):
                    rec[k] = v
        # duplicate-equivalence removal
        fi = os.path.join(d, 'feature_identity.csv')
        if os.path.exists(fi):
            F = pd.read_csv(fi)
            rec['identity_rows'] = len(F)
            dg = [c for c in F.columns if 'dup' in c.lower() or 'group' in c.lower()]
            if dg:
                rec['identity_dup_col'] = dg[0]
        rows.append(rec)
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(TAB, 'T02_malmas_production.csv'), index=False,
             encoding='utf-8-sig')

    pd.set_option('display.width', 250)
    num = lambda c: c in T.columns
    print('=== MALMAS production, all %d cells ===' % len(T))
    agg = {}
    for c in ('candidates', 'accepted', 'accepted_gain_pos', 'features', 'definitions',
              'calls', 'spend_usd', 'input_tokens', 'output_tokens', 'wall_hours'):
        if num(c):
            agg[c] = (c, 'sum')
    G = T.groupby('objective').agg(cells=('cell', 'size'), **agg).reset_index()
    if 'accepted' in G and 'candidates' in G:
        G['acceptance'] = (G['accepted'] / G['candidates']).round(3)
    print(G.to_string(index=False))
    print()
    print('TOTALS')
    for c in agg:
        print('  %-22s %s' % (c, format(T[c].sum(), ',.4f' if 'spend' in c or
                                        'hours' in c else ',.0f')))
    print()
    print('=== acceptance against target count ===')
    if 'targets' in T.columns and 'accepted' in T.columns:
        K = T.groupby('targets').agg(cells=('cell', 'size'),
                                     candidates=('candidates', 'sum'),
                                     accepted=('accepted', 'sum')).reset_index()
        K['acceptance'] = (K['accepted'] / K['candidates']).round(3)
        print(K.to_string(index=False))
    print()
    print('=== features per cell: range ===')
    print(T[['cell', 'features']].sort_values('features').head(3).to_string(index=False))
    print(T[['cell', 'features']].sort_values('features').tail(3).to_string(index=False))
    return T


if __name__ == '__main__':
    main()
