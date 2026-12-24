# -*- coding: utf-8 -*-
"""a05 -- category retention for BOTH selectors on the IDENTICAL shared pool.

The definition-based taxonomy (hybrid/out/TAXONOMY_v2_assignments.csv and
TAXONOMY_dp_assignments.csv) covers all 3,857 candidates of the shared pool, so
joining it onto each selector's chosen set gives a like-for-like comparison:
same features, same category definitions, same counting unit (selected
variables).  Name-based gtax cannot read a generated feature, which is why the
definition-based taxonomy is used throughout -- see section F.5.

    T08  retention by nature x origin x selector
    T09  retention by professional/contextual category x selector
    T10  per-objective nature retention x selector
"""
from __future__ import annotations

import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.dirname(HERE)
FE = os.path.join(os.path.dirname(RDIR), 'feature_engineering')
HY = os.path.join(FE, 'hybrid')
LS = os.path.join(FE, 'stage_03_advanced', 'outputs', 'selection', 'llm_select')
TAB = os.path.join(RDIR, 'tables')

CODE = {'cA': 'classification_A', 'cB': 'classification_B',
        'mv': 'market_value', 'dp': 'destination_performance'}


def feat_col(d):
    return [c for c in d.columns if c.lower() in ('feature', 'variable', 'name')][0]


def main():
    TAX = pd.concat([pd.read_csv(os.path.join(HY, 'out', 'TAXONOMY_v2_assignments.csv')),
                     pd.read_csv(os.path.join(HY, 'out', 'TAXONOMY_dp_assignments.csv'))],
                    ignore_index=True)
    TAX['code'] = TAX['sub'].str.split('/').str[0]
    TAX['u'] = TAX['sub'].str.split('/').str[1]
    TAX['objective'] = TAX['code'].map(CODE)
    assert len(TAX) == 3857, len(TAX)

    # each selector's chosen set, per unit
    sel = {'llmselect': set(), 'hybrid': set()}
    for code in CODE:
        for pos in ('GK', 'DEF', 'MID', 'FWD'):
            for st in ('s', 'm'):
                u = '%s_%s' % (pos, st)
                lp = os.path.join(LS, 'final', code, u, 'selected_features.csv')
                hp = (os.path.join(HY, 'out', 'dp', 'selection', u, 'selected_features.csv')
                      if code == 'dp' else os.path.join(HY, 'out', code, u,
                                                        'selected_features.csv'))
                for key, p in (('llmselect', lp), ('hybrid', hp)):
                    if os.path.exists(p):
                        d = pd.read_csv(p)
                        sel[key] |= {('%s/%s' % (code, u), f) for f in d[feat_col(d)]}

    TAX['key'] = list(zip(TAX['sub'], TAX['feature']))
    for key in sel:
        TAX[key] = TAX['key'].isin(sel[key])

    pd.set_option('display.width', 240)
    print('pool rows %d | LLM SELECT %d | hybrid %d'
          % (len(TAX), int(TAX['llmselect'].sum()), int(TAX['hybrid'].sum())))
    print()

    # ------------------------------------------------------------------ T08 nature x origin
    T08 = TAX.groupby(['nature', 'origin']).agg(
        pool=('feature', 'size'), llmselect=('llmselect', 'sum'),
        hybrid=('hybrid', 'sum')).reset_index()
    T08['llm_pct'] = (T08['llmselect'] / T08['pool'] * 100).round(1)
    T08['hyb_pct'] = (T08['hybrid'] / T08['pool'] * 100).round(1)
    T08['gap_pp'] = (T08['llm_pct'] - T08['hyb_pct']).round(1)
    T08.to_csv(os.path.join(TAB, 'T08_nature_origin_retention.csv'), index=False,
               encoding='utf-8-sig')
    print('=== T08  retention by nature and origin, identical pool ===')
    print(T08.to_string(index=False))
    print()
    N = TAX.groupby('nature').agg(pool=('feature', 'size'),
                                  llmselect=('llmselect', 'sum'),
                                  hybrid=('hybrid', 'sum')).reset_index()
    N['llm_pct'] = (N['llmselect'] / N['pool'] * 100).round(1)
    N['hyb_pct'] = (N['hybrid'] / N['pool'] * 100).round(1)
    print(N.to_string(index=False))
    print()
    O = TAX.groupby('origin').agg(pool=('feature', 'size'),
                                  llmselect=('llmselect', 'sum'),
                                  hybrid=('hybrid', 'sum')).reset_index()
    O['llm_pct'] = (O['llmselect'] / O['pool'] * 100).round(1)
    O['hyb_pct'] = (O['hybrid'] / O['pool'] * 100).round(1)
    print(O.to_string(index=False))

    # ------------------------------------------------------------------ T09 category
    T09 = TAX.groupby(['nature', 'category']).agg(
        pool=('feature', 'size'), llmselect=('llmselect', 'sum'),
        hybrid=('hybrid', 'sum')).reset_index()
    T09['llm_pct'] = (T09['llmselect'] / T09['pool'] * 100).round(1)
    T09['hyb_pct'] = (T09['hybrid'] / T09['pool'] * 100).round(1)
    T09['gap_pp'] = (T09['llm_pct'] - T09['hyb_pct']).round(1)
    T09 = T09.sort_values(['nature', 'pool'], ascending=[True, False])
    T09.to_csv(os.path.join(TAB, 'T09_category_retention.csv'), index=False,
               encoding='utf-8-sig')
    print()
    print('=== T09  retention by category, identical pool ===')
    print(T09.to_string(index=False))

    # ------------------------------------------------------------------ T10 per objective
    T10 = TAX.groupby(['objective', 'nature']).agg(
        pool=('feature', 'size'), llmselect=('llmselect', 'sum'),
        hybrid=('hybrid', 'sum')).reset_index()
    T10['llm_pct'] = (T10['llmselect'] / T10['pool'] * 100).round(1)
    T10['hyb_pct'] = (T10['hybrid'] / T10['pool'] * 100).round(1)
    T10.to_csv(os.path.join(TAB, 'T10_objective_nature_retention.csv'), index=False,
               encoding='utf-8-sig')
    print()
    print('=== T10  nature retention by objective, identical pool ===')
    print(T10.to_string(index=False))

    # ------------------------------------------------------------------ disagreement by nature
    TAX['verdict'] = ['both' if l and h else 'llm_only' if l else 'hybrid_only' if h
                      else 'neither' for l, h in zip(TAX['llmselect'], TAX['hybrid'])]
    print()
    print('=== where the two selectors disagree, by nature and origin ===')
    X = TAX.pivot_table(index=['nature', 'origin'], columns='verdict', values='feature',
                        aggfunc='size', fill_value=0)
    print(X.to_string())
    X.to_csv(os.path.join(TAB, 'T11_disagreement_by_nature.csv'), encoding='utf-8-sig')
    print()
    print('=== the categories the two selectors disagree about most ===')
    Y = TAX.pivot_table(index='category', columns='verdict', values='feature',
                        aggfunc='size', fill_value=0)
    Y['disagree'] = Y.get('llm_only', 0) + Y.get('hybrid_only', 0)
    Y['n'] = Y.sum(axis=1) - Y['disagree']
    Y['disagree_pct'] = (Y['disagree'] / Y['n'] * 100).round(1)
    print(Y.sort_values('disagree', ascending=False).head(12).to_string())
    return TAX


if __name__ == '__main__':
    main()
