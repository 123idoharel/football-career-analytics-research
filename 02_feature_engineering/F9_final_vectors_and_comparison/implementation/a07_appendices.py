# -*- coding: utf-8 -*-
"""a07 -- the research-ready selected-feature inventories.

APP_A1  every selected variable in every arm, one row per (arm, unit, feature),
        carrying origin, nature and category where the taxonomy covers it, and
        the two selectors' joint verdict on the shared pool.
APP_A2  the pool inventory: every candidate of the shared pool with its taxonomy
        and each selector's verdict (the full 3,857 x 32-unit record).
APP_A3  per-unit dimensions for all three arms (a flat view of T01/T04).
"""
from __future__ import annotations

import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.dirname(HERE)
FE = os.path.join(os.path.dirname(RDIR), 'feature_engineering')
C2 = os.path.join(FE, 'stage_02_classical')
HY = os.path.join(FE, 'hybrid')
LS = os.path.join(FE, 'stage_03_advanced', 'outputs', 'selection', 'llm_select')
APP = os.path.join(RDIR, 'appendices')
TAB = os.path.join(RDIR, 'tables')

CODE = {'cA': 'classification_A', 'cB': 'classification_B',
        'mv': 'market_value', 'dp': 'destination_performance'}


def fc(d):
    return [c for c in d.columns if c.lower() in ('feature', 'variable', 'name', 'column')][0]


def main():
    os.makedirs(APP, exist_ok=True)
    TAX = pd.concat([pd.read_csv(os.path.join(HY, 'out', 'TAXONOMY_v2_assignments.csv')),
                     pd.read_csv(os.path.join(HY, 'out', 'TAXONOMY_dp_assignments.csv'))],
                    ignore_index=True)
    TAX['code'] = TAX['sub'].str.split('/').str[0]
    TAX['unit'] = TAX['sub'].str.split('/').str[1]
    TAX['objective'] = TAX['code'].map(CODE)

    rows = []
    for code, obj in CODE.items():
        for pos in ('GK', 'DEF', 'MID', 'FWD'):
            for st, setting in (('s', 'single'), ('m', 'multi')):
                u = '%s_%s' % (pos, st)
                # --- innovative
                p = os.path.join(LS, 'final', code, u, 'selected_features.csv')
                if os.path.exists(p):
                    d = pd.read_csv(p)
                    for f in d[fc(d)]:
                        rows.append(('llm_select', obj, pos, setting, u, f))
                # --- hybrid
                p = (os.path.join(HY, 'out', 'dp', 'selection', u, 'selected_features.csv')
                     if code == 'dp'
                     else os.path.join(HY, 'out', code, u, 'selected_features.csv'))
                if os.path.exists(p):
                    d = pd.read_csv(p)
                    for f in d[fc(d)]:
                        rows.append(('hybrid', obj, pos, setting, u, f))
                # --- classical
                if code in ('cA', 'cB'):
                    tag = 'clsA' if code == 'cA' else 'clsB'
                    d = pd.read_csv(os.path.join(C2, 'career_classification',
                                                 'feature_selection', 'final', 'decide',
                                                 'relevance.csv'), encoding='utf-8-sig')
                    d = d[(d['dataset'] == '%s_%s_%s' % (tag, pos, setting))
                          & (d['final'].astype(bool))]
                    for f in d['feature']:
                        rows.append(('classical', obj, pos, setting, u, f))
                elif code == 'mv':
                    p = os.path.join(C2, 'market_value', 'final', 'selection', 'selected',
                                     'registry', 'SELREG_mv_%s_%s.csv' % (pos, setting))
                    if os.path.exists(p):
                        d = pd.read_csv(p)
                        for f in d[d['is_selected'].astype(bool)]['variable']:
                            rows.append(('classical', obj, pos, setting, u, f))
                else:
                    p = os.path.join(C2, 'destination_performance', 'selection', 'selected',
                                     '%s_%s_selected.txt' % (pos, setting))
                    if os.path.exists(p):
                        with open(p, encoding='utf-8') as fh:
                            for ln in fh:
                                if ln.strip():
                                    rows.append(('classical', obj, pos, setting, u,
                                                 ln.strip()))

    A1 = pd.DataFrame(rows, columns=['approach', 'objective', 'position', 'setting',
                                     'unit', 'feature'])
    key = TAX.set_index(['objective', 'unit', 'feature'])[
        ['origin', 'nature', 'category', 'contextual_component', 'basis']]
    A1 = A1.join(key, on=['objective', 'unit', 'feature'])
    A1.to_csv(os.path.join(APP, 'APP_A1_selected_inventory.csv'), index=False,
              encoding='utf-8-sig')

    pd.set_option('display.width', 220)
    print('=== APP_A1  selected-feature inventory ===')
    g = A1.groupby(['approach', 'objective']).size().unstack(fill_value=0)
    print(g.to_string())
    print()
    print('rows %d | taxonomy-covered %d (%.1f%%)'
          % (len(A1), A1['nature'].notna().sum(),
             A1['nature'].notna().sum() / len(A1) * 100))
    print('  (the classical arm is a DIFFERENT pool, so the shared-pool taxonomy'
          ' covers only the features the two pools share -- see F.4)')

    # ------------------------------------------------------------------ APP_A2 pool record
    sel = {}
    for arm, root in (('llmselect', LS), ('hybrid', HY)):
        s = set()
        for code in CODE:
            for pos in ('GK', 'DEF', 'MID', 'FWD'):
                for st in ('s', 'm'):
                    u = '%s_%s' % (pos, st)
                    p = (os.path.join(LS, 'final', code, u, 'selected_features.csv')
                         if arm == 'llmselect' else
                         (os.path.join(HY, 'out', 'dp', 'selection', u,
                                       'selected_features.csv') if code == 'dp'
                          else os.path.join(HY, 'out', code, u, 'selected_features.csv')))
                    if os.path.exists(p):
                        d = pd.read_csv(p)
                        s |= {('%s/%s' % (code, u), f) for f in d[fc(d)]}
        sel[arm] = s
    A2 = TAX.copy()
    A2['key'] = list(zip(A2['sub'], A2['feature']))
    A2['llm_select'] = A2['key'].isin(sel['llmselect'])
    A2['hybrid'] = A2['key'].isin(sel['hybrid'])
    A2['verdict'] = ['both' if l and h else 'llm_only' if l else 'hybrid_only' if h
                     else 'neither' for l, h in zip(A2['llm_select'], A2['hybrid'])]
    A2 = A2.drop(columns=['key'])
    A2.to_csv(os.path.join(APP, 'APP_A2_shared_pool_record.csv'), index=False,
              encoding='utf-8-sig')
    print()
    print('=== APP_A2  shared-pool record ===')
    print('rows %d' % len(A2))
    print(A2['verdict'].value_counts().to_string())

    # ------------------------------------------------------------------ APP_A3 dimensions
    A3 = pd.read_csv(os.path.join(TAB, 'T04_three_approaches.csv'))
    A3.to_csv(os.path.join(APP, 'APP_A3_unit_dimensions.csv'), index=False,
              encoding='utf-8-sig')
    print()
    print('=== APP_A3  per-unit dimensions === rows %d' % len(A3))
    return A1, A2


if __name__ == '__main__':
    main()
