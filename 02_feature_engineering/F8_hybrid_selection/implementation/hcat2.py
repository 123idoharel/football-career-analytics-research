# -*- coding: utf-8 -*-
"""Refined category retention, on the definition-based taxonomy."""
from __future__ import annotations
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hprep
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))

T = pd.read_csv(os.path.join(OUT, 'TAXONOMY_v2_assignments.csv'))
SEL = pd.read_csv(os.path.join(OUT, 'HYBRID_SELECTED_FEATURES.csv'))
S = pd.read_csv(os.path.join(OUT, 'HYBRID_SUMMARY.csv'))
sub2unit = dict(zip(S['dir'], S['unit']))
T['unit'] = T['sub'].map(sub2unit)
T['objective'] = T['unit'].str.split('/').str[0]
chosen = set(zip(SEL['unit'], SEL['feature']))
T['selected'] = [(u, f) in chosen for u, f in zip(T['unit'], T['feature'])]
assert T['unit'].notna().all()
assert int(T['selected'].sum()) == len(SEL), (int(T['selected'].sum()), len(SEL))
T.to_csv(os.path.join(OUT, 'CATEGORY_DETAIL_v2.csv'), index=False, encoding='utf-8-sig')


def agg(df, by):
    g = df.groupby(by).agg(candidates=('selected', 'size'),
                           selected=('selected', 'sum')).reset_index()
    g['retention'] = (g['selected'] / g['candidates']).round(4)
    return g


nat = agg(T, ['nature', 'origin'])
cat = agg(T, ['category', 'origin'])
cao = agg(T, ['objective', 'category'])
unit = agg(T, ['unit', 'nature'])
unitcat = agg(T, ['unit', 'category'])
for n, d in (('CATEGORY_RETENTION_v2_by_nature.csv', nat),
             ('CATEGORY_RETENTION_v2_by_category.csv', cat),
             ('CATEGORY_RETENTION_v2_by_objective.csv', cao),
             ('CATEGORY_RETENTION_v2_by_unit_nature.csv', unit),
             ('CATEGORY_RETENTION_v2_by_unit_category.csv', unitcat)):
    d.to_csv(os.path.join(OUT, n), index=False, encoding='utf-8-sig')

pd.set_option('display.width', 220)
print('=== retention by NATURE and origin ===')
print(nat.to_string(index=False))
print()
print('overall professional retention %.3f | contextual %.3f'
      % (T[T.nature == 'professional']['selected'].mean(),
         T[T.nature == 'contextual']['selected'].mean()))
print()
print('=== retention by CATEGORY and origin ===')
p = cat.pivot(index='category', columns='origin', values=['candidates', 'selected', 'retention'])
p.columns = ['%s %s' % (b, a) for a, b in p.columns]
cols = [c for c in ['orig candidates', 'orig selected', 'orig retention',
                    'gen candidates', 'gen selected', 'gen retention'] if c in p.columns]
print(p[cols].fillna('-').to_string())
print()
print('=== retention by nature, per experimental unit ===')
u = unit.pivot(index='unit', columns='nature', values='retention')
c = unit.pivot(index='unit', columns='nature', values='candidates')
u.columns = ['%s retention' % x for x in u.columns]
c.columns = ['%s candidates' % x for x in c.columns]
print(pd.concat([c, u], axis=1).to_string())
