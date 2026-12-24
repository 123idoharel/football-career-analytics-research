# -*- coding: utf-8 -*-
"""a04 -- how far the classical and hybrid candidate pools overlap, and where they do not.

The two arms do not use one naming convention for the cutoff season, so a raw
set intersection understates the overlap in the multi-season units:

    classical, classification and market value : the cutoff season carries the
        metric's BARE name ('Accurate passes, %') plus named historical
        constructions ('A1_mv_vs_peak', 'BA_conceded_vs_peak')
    classical, destination performance         : the cutoff season carries the
        '_s1' suffix, which is also the hybrid convention
    hybrid / LLM SELECT, every objective       : '_s1' throughout

This script reports the raw intersection AND the intersection after normalising
the slot-1 suffix, so the comparison in section F.4 rests on content rather than
on a label.  T07 carries both.
"""
from __future__ import annotations

import os
import re
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.dirname(HERE)
FE = os.path.join(os.path.dirname(RDIR), 'feature_engineering')
C2 = os.path.join(FE, 'stage_02_classical')
HY = os.path.join(FE, 'hybrid')
TAB = os.path.join(RDIR, 'tables')

CODE = {'classification_A': 'cA', 'classification_B': 'cB',
        'market_value': 'mv', 'destination_performance': 'dp'}
S1 = re.compile(r'_s1$')


def norm(s):
    """Drop a trailing slot-1 marker so the two conventions can be compared."""
    return {S1.sub('', x) for x in s}


def main():
    CC = pd.read_csv(os.path.join(C2, 'career_classification', 'feature_selection',
                                  'final', 'decide', 'relevance.csv'),
                     encoding='utf-8-sig')
    MV = pd.read_csv(os.path.join(C2, 'market_value', 'final', 'selection',
                                  'evidence', 'g01_measures.csv'))
    DP = pd.read_csv(os.path.join(C2, 'destination_performance', 'selection',
                                  'evidence', 's01_measures.csv'))

    def classical_pool(obj, pos, setting):
        if obj in ('classification_A', 'classification_B'):
            # decide/relevance.csv carries one row per CANDIDATE.  reg/REG_*.csv is the
            # registry of the FINAL dataset's columns, so its role=='candidate' rows are
            # the selected columns, not the pool -- do not use it here.
            tag = 'clsA' if obj.endswith('A') else 'clsB'
            ds = '%s_%s_%s' % (tag, pos, setting)
            return set(CC[CC['dataset'] == ds]['feature'])
        T = MV if obj == 'market_value' else DP
        f = [c for c in T.columns if c.lower() in ('feature', 'variable', 'name')][0]
        return set(T[(T['pos'] == pos) & (T['setting'] == setting)][f])

    rows = []
    for obj, code in CODE.items():
        for pos in ('GK', 'DEF', 'MID', 'FWD'):
            for setting in ('single', 'multi'):
                u = '%s_%s' % (pos, setting[0])
                hd = (os.path.join(HY, 'out', 'dp', 'selection', u) if code == 'dp'
                      else os.path.join(HY, 'out', code, u))
                H = pd.read_csv(os.path.join(hd, 'relevance.csv'))
                fh = [c for c in H.columns
                      if c.lower() in ('feature', 'variable', 'name')][0]
                h, c = set(H[fh]), classical_pool(obj, pos, setting)
                hn, cn = norm(h), norm(c)
                rows.append(dict(
                    objective=obj, position=pos, setting=setting, unit=u,
                    classical=len(c), hybrid=len(h),
                    shared_raw=len(c & h), shared_norm=len(cn & hn),
                    classical_only=len(cn - hn), hybrid_only=len(hn - cn),
                    union_norm=len(cn | hn)))
    D = pd.DataFrame(rows)
    D['jaccard_norm'] = (D['shared_norm'] / D['union_norm']).round(4)
    D.to_csv(os.path.join(TAB, 'T07_pool_nesting.csv'), index=False,
             encoding='utf-8-sig')

    pd.set_option('display.width', 240)
    cols = ['classical', 'hybrid', 'shared_raw', 'shared_norm',
            'classical_only', 'hybrid_only', 'union_norm']
    print('=== T07  classical vs hybrid candidate pools, by objective and setting ===')
    G = D.groupby(['objective', 'setting'])[cols].sum()
    G['jaccard_norm'] = (G['shared_norm'] / G['union_norm']).round(3)
    print(G.to_string())
    print()
    GO = D.groupby('objective')[cols].sum()
    GO['jaccard_norm'] = (GO['shared_norm'] / GO['union_norm']).round(4)
    print(GO.to_string())
    print()
    print('TOTAL  classical %d | hybrid %d | shared(raw) %d | shared(norm) %d'
          % (D['classical'].sum(), D['hybrid'].sum(),
             D['shared_raw'].sum(), D['shared_norm'].sum()))
    print('       classical-only %d | hybrid-only %d | union %d | Jaccard %.4f'
          % (D['classical_only'].sum(), D['hybrid_only'].sum(),
             D['union_norm'].sum(),
             D['shared_norm'].sum() / D['union_norm'].sum()))
    print()
    print('neither pool contains the other in any of the %d units: %s'
          % (len(D), bool(((D['classical_only'] > 0) & (D['hybrid_only'] > 0)).all())))
    return D


if __name__ == '__main__':
    main()
