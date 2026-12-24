# -*- coding: utf-8 -*-
"""a06 -- classical-arm retention by structural block, per objective.

The classical pools are organised by block (raw professional, engineered current,
professional development, economic development, ...), which is the classical
counterpart of the definition-based nature/category split used for the shared
pool in a05.  The blocks are NOT the same taxonomy and the pools are not nested,
so this table stands beside T08-T10 rather than merging into them.

    T12  classical candidates -> selected, by objective and block
"""
from __future__ import annotations

import glob
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.dirname(HERE)
FE = os.path.join(os.path.dirname(RDIR), 'feature_engineering')
C2 = os.path.join(FE, 'stage_02_classical')
TAB = os.path.join(RDIR, 'tables')


def feat_col(d, extra=()):
    names = ('feature', 'variable', 'name', 'column') + tuple(extra)
    return [c for c in d.columns if c.lower() in names][0]


def main():
    out = []

    # ---------------------------------------------------------------- classification
    d = pd.read_csv(os.path.join(C2, 'career_classification', 'feature_selection',
                                 'final', 'decide', 'relevance.csv'),
                    encoding='utf-8-sig')
    for obj, tag in (('classification_A', 'clsA'), ('classification_B', 'clsB')):
        s = d[d['version'] == tag]
        g = s.groupby('block6').agg(candidates=('feature', 'size'),
                                    selected=('final', 'sum')).reset_index()
        g.insert(0, 'objective', obj)
        out.append(g.rename(columns={'block6': 'block'}))

    # ---------------------------------------------------------------- market value
    # SELREG_mv_*.csv is the authoritative per-unit selection registry: one row per
    # candidate variable, carrying its block and its is_selected verdict.
    reg = []
    for p in glob.glob(os.path.join(C2, 'market_value', 'final', 'selection',
                                    'selected', 'registry', 'SELREG_mv_*.csv')):
        reg.append(pd.read_csv(p))
    M = pd.concat(reg, ignore_index=True)
    g = M.groupby('block').agg(candidates=('variable', 'size'),
                               selected=('is_selected', 'sum')).reset_index()
    g.insert(0, 'objective', 'market_value')
    out.append(g)

    # ---------------------------------------------------------------- destination performance
    S = pd.read_csv(os.path.join(C2, 'destination_performance', 'selection',
                                 'evidence', 's01_categories.csv'))
    dsel = set()
    for p in glob.glob(os.path.join(C2, 'destination_performance', 'selection',
                                    'selected', '*_selected.txt')):
        base = os.path.basename(p)[:-len('_selected.txt')]
        pos, setting = base.split('_')
        with open(p, encoding='utf-8') as fh:
            dsel |= {(pos, setting, ln.strip()) for ln in fh if ln.strip()}
    S['selected'] = [(p, s, v) in dsel for p, s, v in
                     zip(S['pos'], S['setting'], S['variable'])]
    g = S.groupby('category').agg(candidates=('variable', 'size'),
                                  selected=('selected', 'sum')).reset_index()
    g.insert(0, 'objective', 'destination_performance')
    out.append(g.rename(columns={'category': 'block'}))

    T = pd.concat(out, ignore_index=True)
    T['retention_pct'] = (T['selected'] / T['candidates'] * 100).round(1)
    T.to_csv(os.path.join(TAB, 'T12_classical_block_retention.csv'), index=False,
             encoding='utf-8-sig')

    pd.set_option('display.width', 220)
    print('=== T12  classical arm: candidates -> selected, by block ===')
    for obj in T['objective'].unique():
        s = T[T['objective'] == obj].sort_values('candidates', ascending=False)
        print()
        print('--- %s  (%d -> %d) ---'
              % (obj, s['candidates'].sum(), s['selected'].sum()))
        print(s[['block', 'candidates', 'selected', 'retention_pct']]
              .to_string(index=False))
    print()
    print('TOTAL %d candidates -> %d selected'
          % (T['candidates'].sum(), T['selected'].sum()))
    return T


if __name__ == '__main__':
    main()
