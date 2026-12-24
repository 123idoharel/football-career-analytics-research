# -*- coding: utf-8 -*-
"""
F01 -- POPULATION AND DATA STRUCTURE.

WHAT IS INVESTIGATED AND WHY
  Before any professional question can be asked, the shape of the learning problem has to be known,
  because it determines which feature representations are admissible at all. Three things are
  established here: (1) how many development observations and how many minority-class events exist
  per cell, (2) whether Versions A and B are independent problems or two views of one player set,
  and (3) where the raw information is actually present, since a metric that is absent on half the
  rows cannot carry a feature regardless of how well it separates classes.

METHOD
  Counts and rates over development rows only. Coverage is computed over the valid-value mask
  (NULL excluded, 0 excluded for height/foot, availability flag respected) rather than over
  non-NULL, so the placeholder zeros cannot inflate it.

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import _common as C

O = C.Out('f01_population.txt')

O.head('F01 -- POPULATION AND DATA STRUCTURE (development observations only)')

# ---------------------------------------------------------------- 1. the learning problem
O.head('1. THE LEARNING PROBLEM -- events per candidate input')
O('   The binding constraint is not the row count but the SUPERSTAR count: with 7-34 positives the')
O('   number of candidate inputs per minority event decides what can be fitted.')
O()
O('%-4s %-4s %7s %7s %7s %8s %8s %8s %9s %11s'
  % ('ver', 'pos', 'dev', 'Regular', 'Elite', 'Superst', 'p_SS', 'inputs', 'p/n', 'inputs/SS'))
O('-' * 104)
POP = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        k = len(C.inputs(v, p))
        n = len(d)
        vc = d.final_class.value_counts()
        ss = int(vc.get('Superstar', 0))
        O('%-4s %-4s %7d %7d %7d %8d %8.4f %8d %9.3f %11.1f'
          % (v[-1], p, n, int(vc.get('Regular', 0)), int(vc.get('Elite', 0)), ss,
             ss / n, k, k / n, k / max(ss, 1)))
        POP.append({'version': v[-1], 'position': p, 'dev': n,
                    'Regular': int(vc.get('Regular', 0)), 'Elite': int(vc.get('Elite', 0)),
                    'Superstar': ss, 'p_superstar': ss / n, 'inputs': k,
                    'p_over_n': k / n, 'inputs_per_superstar': k / max(ss, 1)})
pd.DataFrame(POP).to_csv(C.EV + '/f01_population.csv', index=False, encoding='utf-8-sig')
O()
O('   IMPLICATION. Every cell has FEWER THAN SIX candidate inputs per Superstar, and Version B GK,')
O('   DEF and FWD have fewer than three. No representation that spends one parameter per raw metric')
O('   is estimable here. Feature engineering must REDUCE dimension, not expand it: professionally')
O('   motivated composites that pool several correlated metrics into one interpretable quantity are')
O('   the only direction that improves this ratio rather than worsening it.')

# ---------------------------------------------------------------- 2. A versus B
O.head('2. ARE VERSIONS A AND B TWO PROBLEMS OR TWO VIEWS OF ONE PLAYER SET?')
O('   If B largely contains A, findings transfer and a shared feature family is justified; if they')
O('   are disjoint, each version needs its own evidence. Measured by player identity (pid).')
O()
O('%-4s %8s %8s %9s %9s %9s %12s %14s'
  % ('pos', 'A_players', 'B_players', 'shared', 'of_A', 'of_B', 'label_agree', 'A_rows_per_pid'))
O('-' * 104)
AB = []
for p in C.POS:
    a = C.load('classification_A', p)
    b = C.load('classification_B', p)
    pa, pb = set(a.pid), set(b.pid)
    sh = pa & pb
    m = a[['pid', 'final_class']].merge(b[['pid', 'final_class']], on='pid',
                                        suffixes=('_a', '_b'))
    ag = float((m.final_class_a == m.final_class_b).mean()) if len(m) else np.nan
    O('%-4s %8d %8d %9d %9.4f %9.4f %12s %14.3f'
      % (p, len(pa), len(pb), len(sh), len(sh) / len(pa), len(sh) / len(pb),
         C.fmt(ag), len(a) / len(pa)))
    AB.append({'position': p, 'A_players': len(pa), 'B_players': len(pb), 'shared': len(sh),
               'share_of_A': len(sh) / len(pa), 'share_of_B': len(sh) / len(pb),
               'label_agreement_on_shared': ag})
pd.DataFrame(AB).to_csv(C.EV + '/f01_version_overlap.csv', index=False, encoding='utf-8-sig')

# where they disagree, in which direction?
O()
O('   Where a shared player is labelled differently, which version is more generous?')
O('%-4s %10s %10s %10s %26s' % ('pos', 'shared', 'A>B', 'B>A', 'most common disagreement'))
O('-' * 104)
for p in C.POS:
    a = C.load('classification_A', p)
    b = C.load('classification_B', p)
    m = a[['pid', 'y', 'final_class']].merge(b[['pid', 'y', 'final_class']], on='pid',
                                             suffixes=('_a', '_b'))
    if not len(m):
        continue
    dis = m[m.y_a != m.y_b]
    pair = (dis.final_class_a + ' -> ' + dis.final_class_b).value_counts()
    top = '%s (%d)' % (pair.index[0], pair.iloc[0]) if len(pair) else '-'
    O('%-4s %10d %10d %10d %26s'
      % (p, len(m), int((m.y_a > m.y_b).sum()), int((m.y_b > m.y_a).sum()), top))

# ---------------------------------------------------------------- 3. coverage
O.head('3. WHERE THE RAW INFORMATION ACTUALLY IS (valid-value coverage, development)')
O('   Coverage below 1.0000 is a feature-construction constraint: a composite built from a metric')
O('   with 0.85 coverage inherits that coverage multiplicatively unless the composite is defined to')
O('   degrade gracefully. Imputation is NOT decided here.')
O()
COV = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        mets = C.metrics(v, p)
        cv = pd.Series({m: C.cov(d, m) for m in mets})
        nm = pd.Series({c: C.cov(d, c) for c in C.NONMETRIC if c in d.columns})
        O('%-4s %-4s  metrics n=%2d  min %.4f  q10 %.4f  median %.4f  max %.4f  |  complete(1.0) %d/%d'
          % (v[-1], p, len(mets), cv.min(), cv.quantile(.10), cv.median(), cv.max(),
             int((cv >= 0.99995).sum()), len(cv)))
        for c in C.NONMETRIC:
            if c in d.columns:
                COV.append({'version': v[-1], 'position': p, 'field': c, 'kind': 'non-metric',
                            'coverage': C.cov(d, c)})
        for m in mets:
            COV.append({'version': v[-1], 'position': p, 'field': m, 'kind': 'metric',
                        'coverage': cv[m]})
        worst = cv.sort_values().head(4)
        O('        lowest-coverage metrics: ' + ' | '.join('%s %.3f' % (k, x)
                                                           for k, x in worst.items()))
        O('        non-metric: ' + ' '.join('%s %.3f' % (c, nm[c]) for c in C.NONMETRIC
                                            if c in nm.index))
        O()
pd.DataFrame(COV).to_csv(C.EV + '/f01_coverage.csv', index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 4. the zero question
O.head('4. ZERO-INFLATION -- a structural zero is not a small value')
O('   A metric whose distribution piles up at exactly zero cannot be log-transformed or ratioed')
O('   naively, and its mean is not interpretable. Reported as the share of VALID rows equal to 0.')
O()
O('%-4s %-4s %34s %9s %9s %9s'
  % ('ver', 'pos', 'metric', 'zero_sh', 'cover', 'trend_y'))
O('-' * 104)
Z = []
for v in C.VER:
    for p in C.POS:
        d = C.load(v, p)
        for m in C.metrics(v, p):
            msk = C.valid(d, m)
            if msk.sum() < 20:
                continue
            zs = float((d.loc[msk, m] == 0).mean())
            Z.append({'version': v[-1], 'position': p, 'metric': m, 'zero_share': zs,
                      'coverage': float(msk.mean()), 'ordinal_trend': C.ordinal_trend(d, m)})
ZD = pd.DataFrame(Z)
ZD.to_csv(C.EV + '/f01_zero_inflation.csv', index=False, encoding='utf-8-sig')
for v in ['A', 'B']:
    sub = ZD[(ZD.version == v) & (ZD.zero_share > 0.20)].sort_values('zero_share',
                                                                     ascending=False)
    O('   Version %s: %d of %d metric-cells are >20%% exact zeros' % (v, len(sub), (ZD.version == v).sum()))
    for _, r in sub.head(8).iterrows():
        O('%-4s %-4s %34s %9.4f %9.4f %9s'
          % (v, r.position, r.metric[:34], r.zero_share, r.coverage, C.fmt(r.ordinal_trend)))
    O()

O.head('SUMMARY OF F01')
O('   1. The problem is SMALL-n, SEVERELY IMBALANCED: 7-34 Superstars per cell, 2.3-5.3 candidate')
O('      inputs per Superstar. Dimension reduction through professional composites is the only')
O('      feature direction that improves the ratio.')
O('   2. Versions A and B are largely the SAME PLAYERS under different eligibility windows, so')
O('      professional findings transfer between them, but their labels disagree on a measurable')
O('      share of shared players -- the versions are not interchangeable as targets.')
O('   3. Coverage is near-complete for the professional metrics and for age/minutes/matches/tier,')
O('      and materially incomplete for the economic and physical fields. Any composite that mixes')
O('      blocks must be defined so that it degrades gracefully rather than vanishing.')
O('   4. A substantial minority of metrics are strongly zero-inflated, which rules out naive logs')
O('      and naive ratios and argues for additive composites or explicit zero indicators.')
O.save()
