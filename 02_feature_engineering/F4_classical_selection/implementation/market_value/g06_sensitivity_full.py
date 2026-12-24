# -*- coding: utf-8 -*-
"""
g06 -- the complete per-dataset threshold sensitivity record.

For all four evaluated thresholds and all eight datasets: original and retained counts,
retention percentages and feature lists, by every feature category, with relevance screening
and redundancy removal reported separately.

Writes:
    SENSITIVITY_FULL.md                        the readable record
    evidence/g06_retention_by_category.csv     every (dataset, threshold, category) cell
    evidence/g06_feature_outcomes.csv          every (dataset, threshold, variable) outcome

Reuses `evidence/g01_measures.csv` and `evidence/g02_*.csv`.  Nothing is recomputed.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import re
import sys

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
from gtax import pro_category                       # the taxonomy, defined once

EVID = os.path.join(SEL, 'evidence')
R = pd.read_csv(os.path.join(EVID, 'g02_configurations.csv'))
V = pd.read_csv(os.path.join(EVID, 'g02_retained_variables.csv'))
MEAS = pd.read_csv(os.path.join(EVID, 'g01_measures.csv'))

T = [0.100, 0.085, 0.070, 0.050]
ADOPTED = 0.050
CFG = 'rho_or_eta'
KEY = ['setting', 'pos', 'variable']


def categorise(blk, grp, metric, operator):
    blk, grp = str(blk), str(grp)
    if blk == 'raw input' and grp == 'professional':
        return 'raw professional', pro_category(metric)
    if blk == 'raw input':
        return 'raw non-professional', grp
    if blk == 'single-season engineered':
        return 'single-season engineered', grp
    if blk.startswith('A '):
        return 'historical economic (A)', 'economic development'
    if blk.startswith('B '):
        cat = 'finishing' if grp == 'combined peak' else pro_category(metric)
        op = operator if isinstance(operator, str) else 'combined peak'
        return 'historical professional (B)', '%s / %s' % (cat, op)
    if blk.startswith('C '):
        return 'historical league-level (C)', 'league-level development'
    if blk.startswith('E '):
        return 'historical playing-time (E)', 'playing-time development'
    return 'unclassified', blk


#  ---------------------------------------------------------------------------------------------
#  the pool, categorised
#  ---------------------------------------------------------------------------------------------
pool = []
for setting in ('single', 'multi'):
    for pos in S.POS:
        reg = pd.read_csv(os.path.join(S.REG, 'REG_mv_%s_%s.csv' % (pos, setting)))
        for _, r in reg[reg.is_candidate_input].iterrows():
            fam, sub = categorise(r.block, r.group, r.metric, r.operator)
            pool.append(dict(setting=setting, pos=pos, variable=r.column, family=fam,
                             subcategory=sub, block=r.block, metric=r.metric,
                             operator=r.operator))
POOL = pd.DataFrame(pool)
if (POOL.family == 'unclassified').any() or POOL.subcategory.isna().any():
    raise SystemExit('unclassified candidates present')

#  relevance at each threshold, re-derived from the measurements (independent of g02)
BEST = MEAS.groupby(KEY).agg(best_rho=('abs_rho', 'max'), best_eta=('eta', 'max')).reset_index()
POOL = POOL.merge(BEST, on=KEY, how='left')
for t in T:
    POOL['relevant_%.3f' % t] = ((POOL.best_rho >= t) | (POOL.best_eta >= t)).fillna(False)

#  final survivors from the selection outputs
for t in T:
    kept = set(map(tuple, V[(V.config == CFG) & (V.threshold == t)][KEY].to_numpy()))
    POOL['final_%.3f' % t] = [tuple(x) in kept for x in POOL[KEY].to_numpy()]
    #  consistency: a variable cannot survive redundancy without being relevant
    bad = POOL[POOL['final_%.3f' % t] & ~POOL['relevant_%.3f' % t]]
    if len(bad):
        raise SystemExit('threshold %.3f: %d selected variables are not relevant -- the '
                         'independently re-derived relevance disagrees with g02' % (t, len(bad)))

POOL.to_csv(os.path.join(EVID, 'g06_feature_outcomes.csv'), index=False, encoding='utf-8')

#  the per-cell retention table
cells = []
for (setting, pos, fam, sub), g in POOL.groupby(['setting', 'pos', 'family', 'subcategory']):
    row = dict(setting=setting, pos=pos, family=fam, subcategory=sub, candidates=len(g))
    for t in T:
        row['relevant_%.3f' % t] = int(g['relevant_%.3f' % t].sum())
        row['final_%.3f' % t] = int(g['final_%.3f' % t].sum())
        row['pct_final_%.3f' % t] = round(100.0 * g['final_%.3f' % t].mean(), 1)
    cells.append(row)
CELLS = pd.DataFrame(cells)
CELLS.to_csv(os.path.join(EVID, 'g06_retention_by_category.csv'), index=False, encoding='utf-8')

#  ---------------------------------------------------------------------------------------------
OUT = []
A = OUT.append
FAMILIES = ['raw professional', 'raw non-professional', 'single-season engineered',
            'historical economic (A)', 'historical professional (B)',
            'historical league-level (C)', 'historical playing-time (E)']


def pct(a, b):
    return '%.1f%%' % (100.0 * a / b) if b else '-'


A('# Threshold sensitivity - complete per-dataset record')
A('')
A('*Generated by `final/selection/scripts/g06_sensitivity_full.py` from '
  '`evidence/g01_measures.csv` and `evidence/g02_*.csv`. Machine-readable equivalents: '
  '`evidence/g06_retention_by_category.csv` (every cell) and `evidence/g06_feature_outcomes.csv` '
  '(every variable at every threshold). Nothing is recomputed here.*')
A('')
A('**Adopted threshold: 0.050.** The other three are retained as the sensitivity record.')
A('')
A('Two quantities are reported throughout and must not be conflated:')
A('')
A('| | |')
A('|---|---|')
A('| **relevant** | passed `abs Spearman >= t` OR `eta >= t` at at least one of the three '
  'horizons. This is relevance screening alone. |')
A('| **final** | relevant AND survived `abs Pearson r >= 0.90` redundancy removal. This is what '
  'enters the selected datasets. |')
A('')
A('A variable can be relevant and not final; it cannot be final and not relevant. The generator '
  're-derives relevance from the raw measurements independently of the selection outputs and '
  'fails if that invariant is violated.')
A('')

#  ---- headline
A('## 1. Headline retention, all eight datasets')
A('')
A('| setting | position | candidates | %s |'
  % ' | '.join('rel / final @ %.3f' % t for t in T))
A('|---|---|---:|' + '---:|' * len(T))
for setting in ('single', 'multi'):
    for pos in S.POS:
        g = POOL[(POOL.setting == setting) & (POOL['pos'] == pos)]
        cs = ['%d / **%d**' % (g['relevant_%.3f' % t].sum(), g['final_%.3f' % t].sum())
              for t in T]
        A('| %s | %s | %d | %s |' % (setting, pos, len(g), ' | '.join(cs)))
g = POOL
A('| **all** | **all** | **%d** | %s |'
  % (len(g), ' | '.join('%d / **%d**' % (g['relevant_%.3f' % t].sum(),
                                         g['final_%.3f' % t].sum()) for t in T)))
A('')
A('Redundancy removal, stated separately:')
A('')
A('| threshold | relevant | removed as redundant | final | removal rate |')
A('|---:|---:|---:|---:|---:|')
for t in T:
    rel = int(POOL['relevant_%.3f' % t].sum())
    fin = int(POOL['final_%.3f' % t].sum())
    A('| %.3f | %d | %d | %d | %s |' % (t, rel, rel - fin, fin, pct(rel - fin, rel)))
A('')

#  ---- per dataset
A('## 2. Per dataset, by feature category')
A('')
for setting in ('single', 'multi'):
    for pos in S.POS:
        g = POOL[(POOL.setting == setting) & (POOL['pos'] == pos)]
        A('### 2.%d %s / %s - %d candidates'
          % (1 + list(('single', 'multi')).index(setting) * 4 + S.POS.index(pos),
             pos, setting, len(g)))
        A('')
        A('| family | subcategory | candidates | %s |'
          % ' | '.join('rel / final (%%) @ %.3f' % t for t in T))
        A('|---|---|---:|' + '---:|' * len(T))
        for fam in FAMILIES:
            sub = g[g.family == fam]
            if not len(sub):
                continue
            for s_ in sorted(sub.subcategory.unique()):
                h = sub[sub.subcategory == s_]
                cs = ['%d / %d (%s)' % (h['relevant_%.3f' % t].sum(),
                                        h['final_%.3f' % t].sum(),
                                        pct(h['final_%.3f' % t].sum(), len(h))) for t in T]
                A('| %s | %s | %d | %s |' % (fam, s_, len(h), ' | '.join(cs)))
            cs = ['%d / **%d** (%s)' % (sub['relevant_%.3f' % t].sum(),
                                        sub['final_%.3f' % t].sum(),
                                        pct(sub['final_%.3f' % t].sum(), len(sub))) for t in T]
            A('| **%s** | **all** | **%d** | %s |' % (fam, len(sub), ' | '.join(cs)))
        A('')
        selected = sorted(g[g['final_%.3f' % ADOPTED]].variable)
        A('**Selected at the adopted threshold (%d):** %s'
          % (len(selected), ', '.join('`%s`' % v for v in selected)))
        A('')
        gained = sorted(g[g['final_%.3f' % ADOPTED] & ~g['final_%.3f' % 0.070]].variable)
        if gained:
            A('**Recovered by relaxing 0.070 to 0.050 (%d):** %s'
              % (len(gained), ', '.join('`%s`' % v for v in gained)))
            A('')

#  ---- aggregated category view
A('## 3. Aggregated by category, all datasets pooled')
A('')
for fam in FAMILIES:
    sub = POOL[POOL.family == fam]
    if not len(sub):
        continue
    A('### %s' % fam)
    A('')
    A('| subcategory | candidates | %s |' % ' | '.join('rel / final (%%) @ %.3f' % t for t in T))
    A('|---|---:|' + '---:|' * len(T))
    for s_ in sorted(sub.subcategory.unique()):
        h = sub[sub.subcategory == s_]
        cs = ['%d / %d (%s)' % (h['relevant_%.3f' % t].sum(), h['final_%.3f' % t].sum(),
                                pct(h['final_%.3f' % t].sum(), len(h))) for t in T]
        A('| %s | %d | %s |' % (s_, len(h), ' | '.join(cs)))
    cs = ['%d / **%d** (%s)' % (sub['relevant_%.3f' % t].sum(), sub['final_%.3f' % t].sum(),
                               pct(sub['final_%.3f' % t].sum(), len(sub))) for t in T]
    A('| **total** | **%d** | %s |' % (len(sub), ' | '.join(cs)))
    A('')

txt = '\n'.join(OUT).replace('%%', '%')


def _cols(line):
    return line.replace('\\|', '').count('|')


_L = txt.split('\n')
_bad, _i = [], 0
while _i < len(_L):
    if _L[_i].startswith('|') and _i + 1 < len(_L) and re.match(r'^\|[\s\-:|]+\|$', _L[_i + 1]):
        _w, _j = _cols(_L[_i]), _i
        while _j < len(_L) and _L[_j].startswith('|'):
            if _cols(_L[_j]) != _w:
                _bad.append((_j + 1, _L[_j][:80]))
            _j += 1
        _i = _j
    else:
        _i += 1
if _bad:
    raise SystemExit('table column-count faults at lines %s' % _bad[:5])
if re.search(r'\|\s*(nan|None|NaN)\s*\||/ None', txt):
    raise SystemExit('placeholder leaked')

io.open(os.path.join(SEL, 'SENSITIVITY_FULL.md'), 'w', encoding='utf-8').write(txt + '\n')
print('wrote final/selection/SENSITIVITY_FULL.md (%d lines)' % (txt.count('\n') + 1))
print('wrote evidence/g06_retention_by_category.csv (%d cells)' % len(CELLS))
print('wrote evidence/g06_feature_outcomes.csv (%d variables)' % len(POOL))
print('')
print('relevance re-derived independently of g02 and consistent at all four thresholds.')
