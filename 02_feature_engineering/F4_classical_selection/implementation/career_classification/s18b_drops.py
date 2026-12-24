# -*- coding: utf-8 -*-
"""
s18b -- the redundancy decisions at the ADOPTED configuration, with their reasons.

The earlier round recorded drop reasons at the literature benchmarks (s10_drops.csv, 126 decisions).
The adopted configuration admits more features, so it makes more redundancy decisions. This records
them, so section 4.5 of PROPOSAL.md quotes measured figures rather than carried-over ones.

Nothing is changed: same redundancy procedure, same five-step rule, only the relevance thresholds
are the adopted ones.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C
import s05b_prune as FP

ETA2, RHO, DELTA = 0.0085, 0.085, 0.12495
OMEGA2_MIN = 0.010
LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


store = dict(np.load(os.path.join(C.EV, 's13_rmatrix.npz')))
rows, pairs = [], []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            S = C.dataset_stats(v, p, s, 0, 0)
            d, y, pid, X = S['d'], S['y'], S['pid'], S['X']
            used, obs, cov = S['used'], S['obs'], S['coverage']
            cand = C.candidates(v, p, s)

            enc_cols = []
            for var in [x for x in C.UNORDERED if x in cand]:
                pooled, _, _ = C.pool_levels(d[var].values, pid)
                if C.group_effect(pooled.values, y)['omega2'] < OMEGA2_MIN:
                    continue
                for lv in sorted(pooled.dropna().unique(), key=str):
                    col = '%s=%s' % (var, lv)
                    xx = np.where(pooled.isna(), np.nan, (pooled == lv).astype(float))
                    X[col] = xx.astype(float)
                    cov[col] = float(np.isfinite(xx).mean())
                    enc_cols.append(col)

            ext_R, ext_names = FP.extend(store[key], used, enc_cols, X, pid)
            rel = [c for i, c in enumerate(used) if C.passes(obs[i], ETA2, RHO, DELTA)[0]]
            kept, dropped = FP.redundancy_fast(rel + enc_cols, X, y, cov, ext_R, ext_names)
            for r in dropped:
                r = dict(r)
                r['dataset'] = key
                r['dropped_is_indicator'] = '=' in r['dropped']
                r['kept_is_indicator'] = '=' in r['kept']
                rows.append(r)

            # the pair floor, measured on the pairs the adopted configuration actually offers
            names = rel + enc_cols
            mn_rows, mn_pl, blocked = 10 ** 9, 10 ** 9, 0
            for i in range(len(names)):
                for j in range(i + 1, len(names)):
                    m = np.isfinite(X[names[i]]) & np.isfinite(X[names[j]])
                    nr = int(m.sum())
                    npl = int(pd.unique(pid[m]).size)
                    mn_rows, mn_pl = min(mn_rows, nr), min(mn_pl, npl)
                    if nr < C.MIN_PAIR_ROWS or npl < C.MIN_PAIR_PLAYERS:
                        blocked += 1
            pairs.append(dict(dataset=key, min_rows=mn_rows, min_players=mn_pl,
                              blocked_pairs=blocked, n_offered=len(names)))
            print('   %-22s %3d relevant  %3d dropped  min pair %d rows / %d players'
                  % (key, len(rel) + len(enc_cols), len(dropped), mn_rows, mn_pl))

D = pd.DataFrame(rows)
PF = pd.DataFrame(pairs)
D.to_csv(os.path.join(C.EV, 's18b_drops.csv'), index=False, encoding='utf-8-sig')
PF.to_csv(os.path.join(C.EV, 's18b_pair_floor.csv'), index=False, encoding='utf-8-sig')


def bucket(w):
    if w.startswith('fewer criteria'):
        return 'criteria count on common rows'
    if w.startswith('lower eta2 on common'):
        return 'eta2 on common rows, material margin'
    if w.startswith('lower coverage'):
        return 'coverage'
    if w.startswith('lower eta2, immaterial'):
        return 'eta2 on common rows, immaterial margin'
    return 'lexicographic'


D['bucket'] = D.reason.map(bucket)

P('=' * 100)
P('s18b -- redundancy decisions at the adopted configuration (eta2 0.0085 / rho 0.085 / d 0.12495)')
P('=' * 100)
P()
P('   %d decisions in total.' % len(D))
P()
P('   %-42s %8s' % ('resolved by', 'count'))
P('   ' + '-' * 54)
for b in ['criteria count on common rows', 'eta2 on common rows, material margin',
          'coverage', 'eta2 on common rows, immaterial margin', 'lexicographic']:
    P('   %-42s %8d' % (b, int((D.bucket == b).sum())))
P()
P('   Step 4 (the immaterial-margin tie-break, an ORDERING DEVICE and not a claim of')
P('   significance) is what keeps %d decisions off the alphabet. Without it, %d of %d would fall'
  % (int((D.bucket == 'eta2 on common rows, immaterial margin').sum()),
     int((D.bucket.isin(['eta2 on common rows, immaterial margin', 'lexicographic'])).sum()),
     len(D)))
P('   through to lexicographic order; with it, %d do, and those are exact statistical ties.'
  % int((D.bucket == 'lexicographic').sum()))

P()
P('   UNEQUAL COVERAGE. %d of %d decisions involve a pair whose two features have different'
  % (int((D.reason.str.startswith('lower coverage')).sum()
         + sum(1 for _, r in D.iterrows()
               if not r.reason.startswith('lower coverage') and r.rows < 0)), len(D)))
P('   coverage and would therefore be at risk under the null-only approximation. The exact count')
P('   that the approximation could reorder is reported in the verification script.')

P()
P('   INDICATOR COLUMNS PRUNED')
P()
ind = D[D.dropped_is_indicator]
if len(ind):
    for _, r in ind.iterrows():
        P('      %-28s dropped for %-28s r = %.3f   (%s)'
          % (r['dropped'], r['kept'], r['r'], r['dataset']))
else:
    P('      none')
P()
P('   %d indicator columns pruned, all from the variable(s): %s'
  % (len(ind), ', '.join(sorted({c.split('=')[0] for c in ind['dropped']})) or 'none'))

P()
P('   THE PAIR FLOOR')
P()
P('   %-22s %10s %12s %14s' % ('dataset', 'min rows', 'min players', 'blocked pairs'))
P('   ' + '-' * 62)
for _, r in PF.iterrows():
    P('   %-22s %10d %12d %14d'
      % (r['dataset'], r['min_rows'], r['min_players'], r['blocked_pairs']))
P('   ' + '-' * 62)
P('   %-22s %10d %12d %14d'
  % ('MINIMUM / TOTAL', PF.min_rows.min(), PF.min_players.min(), PF.blocked_pairs.sum()))
P()
P('   Blocking a pair does not drop a feature -- it keeps BOTH -- so the floor can only make the')
P('   selection larger, never smaller.')

with open(os.path.join(C.EV, 's18b_drops.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s18b_drops.csv, s18b_pair_floor.csv, s18b_drops.txt')
