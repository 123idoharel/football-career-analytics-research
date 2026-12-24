# -*- coding: utf-8 -*-
"""
s12 -- the exact historical features retained under the current 2-of-3 rule.

INVENTORY ONLY. The methodology is unchanged, no threshold is varied, no model is fitted, the test
split is never read, and no approved dataset is modified. This re-runs the SAME pipeline as s10 and
records, for every historical candidate in the eight multi-season datasets, its three statistics,
which criteria it passed, and the exact stage at which it was retained or removed.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C

OMEGA2_MIN = 0.010
OPS = ['vs_mean_prior', 'vs_prev', 'vs_peak', 'slope']   # longest first: vs_mean_prior before vs_prev
BLOCK_NAME = {'A': 'economic', 'B': 'professional', 'C': 'contextual (league)',
              'D': 'contextual (time)', 'E': 'contextual (window)'}
LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


def decompose(col):
    """`BA_key_passes_vs_mean_prior` -> ('key_passes', 'vs_mean_prior'). Non-B -> (col, '')."""
    body = col.split('_', 1)[1] if '_' in col else col
    for op in OPS:
        if body.endswith('_' + op):
            return body[:-(len(op) + 1)], op
    return body, ''


rows = []
for v in C.VERS:
    for p in C.POS:
        s = 'multi'
        key = C.tag(v, p, s)
        d = C.load(v, p, s)
        y = d.final_class.map(C.CLS).values.astype(float)
        pid = d.pid.values
        ok, _ = C.contrast_support(d)
        cand = C.candidates(v, p, s)
        reg = C.registry(v, p, s)
        blk = dict(zip(reg.column, reg.block.fillna('')))
        met = dict(zip(reg.column, reg.metric.fillna('')))

        # ---------- identical pipeline to s10 ----------
        X, cov, keep = {}, {}, []
        stat, crit, fate = {}, {}, {}
        for c in C.numeric_candidates(d, v, p, s):
            x = pd.to_numeric(d[c], errors='coerce').astype(float).values
            X[c] = x
            cov[c] = float(np.isfinite(x).mean())
            st = C.feature_stats(x, y, pid, ok) if cov[c] >= C.MIN_COVERAGE else None
            if st is None:
                fate[c] = 'parked at the validity gate'
                continue
            sel, cr = C.passes(st)
            stat[c], crit[c] = st, cr
            if sel:
                keep.append(c)
                fate[c] = 'selected'
            else:
                fate[c] = 'rejected at relevance screening'

        for var in C.UNORDERED:                      # categoricals share the redundancy pass
            if var not in cand:
                continue
            pooled, _, _ = C.pool_levels(d[var].values, pid)
            if C.group_effect(pooled.values, y)['omega2'] < OMEGA2_MIN:
                continue
            for lv in sorted(pooled.dropna().unique(), key=str):
                col = '%s=%s' % (var, lv)
                xx = np.where(pooled.isna(), np.nan, (pooled == lv).astype(float))
                X[col], cov[col] = xx.astype(float), float(np.isfinite(xx).mean())
                keep.append(col)

        kept, dropped = C.redundancy(d, keep, X, y, cov,
                                     lambda m, pid=pid: pd.unique(pid[m]).size)
        killer = {dr['dropped']: dr for dr in dropped}
        for c in killer:
            fate[c] = 'removed at redundancy removal'

        # ---------- record the historical candidates only ----------
        for c in [x for x in cand if str(blk.get(x, '')).startswith('historical')]:
            b = str(blk[c]).split()[-1]
            st, cr = stat.get(c), crit.get(c, (False, False, False))
            dv = [abs(t) for t in (st[2:] if st else []) if np.isfinite(t)]
            m, op = decompose(c)
            k = killer.get(c, {})
            rows.append(dict(
                dataset=key, version=v, pos=p, feature=c, block=b, block_name=BLOCK_NAME[b],
                metric=m, operator=op, registry_metric=met.get(c, ''),
                coverage=cov.get(c, np.nan),
                eta2=st[0] if st else np.nan, rho=st[1] if st else np.nan,
                max_cliff=max(dv) if dv else np.nan,
                c_eta2=cr[0], c_rho=cr[1], c_cliff=cr[2], n_criteria=sum(cr),
                status=fate.get(c, 'selected'),
                kept_instead=k.get('kept', ''), r_with_keeper=k.get('r', np.nan),
                drop_reason=k.get('reason', '')))

T = pd.DataFrame(rows)
T.to_csv(os.path.join(C.EV, 's12_historical.csv'), index=False, encoding='utf-8-sig')
SEL = T[T.status == 'selected']

CRIT = lambda r: ''.join(['E' if r.c_eta2 else '-', 'S' if r.c_rho else '-',
                          'C' if r.c_cliff else '-'])

P('=' * 104)
P('s12 -- the exact historical features retained under the current 2-of-3 rule')
P('=' * 104)
P()
P('   Criteria column: E = eta^2 >= 0.010, S = |Spearman rho| >= 0.10, C = max|Cliff d| >= 0.147.')
P('   A dash is a criterion that did not pass. Selection requires at least two letters.')
P('   Historical features exist only in the eight MULTI-season datasets.')
P()
P('   %-20s %6s %7s %7s %7s %7s %7s %9s'
  % ('dataset', 'hist', 'parked', 'rej rel', 'rej red', 'SEL', 'A', 'B / C / D / E'))
P('   ' + '-' * 88)
for key, g in T.groupby('dataset', sort=False):
    sg = g[g.status == 'selected']
    P('   %-20s %6d %7d %7d %7d %7d %7d %9s'
      % (key, len(g), (g.status.str.startswith('parked')).sum(),
         (g.status.str.startswith('rejected')).sum(), (g.status.str.startswith('removed')).sum(),
         len(sg), (sg.block == 'A').sum(),
         '%d / %d / %d / %d' % ((sg.block == 'B').sum(), (sg.block == 'C').sum(),
                                (sg.block == 'D').sum(), (sg.block == 'E').sum())))
P('   ' + '-' * 88)
P('   %-20s %6d %7d %7d %7d %7d %7d %9s'
  % ('TOTAL', len(T), (T.status.str.startswith('parked')).sum(),
     (T.status.str.startswith('rejected')).sum(), (T.status.str.startswith('removed')).sum(),
     len(SEL), (SEL.block == 'A').sum(),
     '%d / %d / %d / %d' % ((SEL.block == 'B').sum(), (SEL.block == 'C').sum(),
                            (SEL.block == 'D').sum(), (SEL.block == 'E').sum())))

P()
P('=' * 104)
P('1. THE SELECTED HISTORICAL FEATURES, BY DATASET')
P('=' * 104)
for key, g in T.groupby('dataset', sort=False):
    sg = g[g.status == 'selected']
    P()
    P('   %s   --   %d of %d historical candidates selected' % (key, len(sg), len(g)))
    P('   %-30s %-20s %8s %8s %8s %6s' % ('feature', 'block', 'eta^2', 'rho', 'max|d|', 'crit'))
    P('   ' + '-' * 86)
    if not len(sg):
        P('      (none)')
    for b in ['A', 'B', 'C', 'D', 'E']:
        for _, r in sg[sg.block == b].sort_values('eta2', ascending=False).iterrows():
            P('   %-30s %-20s %8.4f %8.3f %8s %6s'
              % (r.feature, r.block_name, r.eta2, r.rho,
                 '%.3f' % r.max_cliff if np.isfinite(r.max_cliff) else 'n/s', CRIT(r)))

P()
P('=' * 104)
P('2. THE SELECTED PROFESSIONAL (BLOCK B) FEATURES -- ORIGINAL METRIC AND HISTORICAL OPERATOR')
P('=' * 104)
B = T[T.block == 'B']
BS = B[B.status == 'selected']
P()
P('   %-20s %-16s %-16s %8s %8s %8s %6s'
  % ('dataset', 'original metric', 'operator', 'eta^2', 'rho', 'max|d|', 'crit'))
P('   ' + '-' * 96)
for key, g in BS.groupby('dataset', sort=False):
    for _, r in g.sort_values(['metric', 'operator']).iterrows():
        P('   %-20s %-16s %-16s %8.4f %8.3f %8s %6s'
          % (key, r.metric, r.operator, r.eta2, r.rho,
             '%.3f' % r.max_cliff if np.isfinite(r.max_cliff) else 'n/s', CRIT(r)))
if not len(BS):
    P('      (none)')
P()
P('   Operator totals among selected professional features:')
for op, n in BS.operator.value_counts().items():
    P('      %-16s %3d   (of %d offered across the eight datasets)'
      % (op, n, int((B.operator == op).sum())))

P()
P('=' * 104)
P('3. WHICH PROFESSIONAL METRICS KEPT A HISTORICAL REPRESENTATION, AND WHICH LOST ALL OF THEM')
P('=' * 104)
P()
P('   A metric is "represented" in a dataset if at least one of its historical operators survived')
P('   to the final selection in that dataset.')
P()
for key, g in B.groupby('dataset', sort=False):
    rep, lost = [], []
    for m, mg in g.groupby('metric'):
        sm = mg[mg.status == 'selected']
        if len(sm):
            rep.append('%s (%s)' % (m, '+'.join(sorted(sm.operator))))
        else:
            lost.append('%s (%d)' % (m, len(mg)))
    P('   %s' % key)
    P('      kept  %2d/%2d: %s' % (len(rep), len(rep) + len(lost),
                                   ', '.join(rep) if rep else '(none)'))
    P('      lost  %2d/%2d: %s' % (len(lost), len(rep) + len(lost),
                                   ', '.join(lost) if lost else '(none)'))
    P()

P('   Across all eight datasets, metric-by-dataset cells:')
cells = B.groupby(['dataset', 'metric']).status.apply(lambda s: (s == 'selected').any())
P('      %d of %d metric-by-dataset cells kept at least one historical representation (%.1f%%)'
  % (int(cells.sum()), len(cells), 100 * cells.mean()))
P()
P('   By metric, pooled over the datasets that offer it:')
P('      %-16s %10s %10s %10s' % ('metric', 'datasets', 'kept in', 'lost in'))
P('      ' + '-' * 50)
for m, mg in B.groupby('metric'):
    ds = mg.dataset.nunique()
    kept_in = mg[mg.status == 'selected'].dataset.nunique()
    P('      %-16s %10d %10d %10d' % (m, ds, kept_in, ds - kept_in))

P()
P('=' * 104)
P('4. HOW THE REJECTED HISTORICAL FEATURES WERE REMOVED')
P('=' * 104)
P()
P('   %-34s %6s' % ('stage', 'count'))
P('   ' + '-' * 44)
for st, n in T.status.value_counts().items():
    P('   %-34s %6d' % (st, n))
P()
P('   By block:')
P('      %-6s %-22s %8s %8s %8s %8s' % ('block', 'name', 'parked', 'rej rel', 'rej red', 'SEL'))
P('      ' + '-' * 64)
for b in ['A', 'B', 'C', 'D', 'E']:
    g = T[T.block == b]
    if not len(g):
        continue
    P('      %-6s %-22s %8d %8d %8d %8d'
      % (b, BLOCK_NAME[b], (g.status.str.startswith('parked')).sum(),
         (g.status.str.startswith('rejected')).sum(), (g.status.str.startswith('removed')).sum(),
         (g.status == 'selected').sum()))
P()
RED = T[T.status.str.startswith('removed')]
P('   The %d historical features removed at REDUNDANCY -- each passed relevance first:' % len(RED))
P()
P('   %-20s %-30s %-30s %6s %5s'
  % ('dataset', 'dropped', 'kept instead', '|r|', 'crit'))
P('   ' + '-' * 96)
for _, r in RED.iterrows():
    P('   %-20s %-30s %-30s %6.3f %5s'
      % (r.dataset, r.feature, str(r.kept_instead)[:30], r.r_with_keeper, CRIT(r)))
if not len(RED):
    P('      (none)')
P()
PK = T[T.status.str.startswith('parked')]
if len(PK):
    P('   The %d historical features parked at the VALIDITY GATE (never screened):' % len(PK))
    for _, r in PK.iterrows():
        P('      %-20s %-30s coverage %.3f' % (r.dataset, r.feature, r.coverage))
P()
P('   Near misses -- rejected at relevance with exactly one criterion passed:')
NM = T[(T.status.str.startswith('rejected')) & (T.n_criteria == 1)]
P('      %d of %d relevance rejections passed exactly one criterion; %d passed none.'
  % (len(NM), int((T.status.str.startswith('rejected')).sum()),
     int(((T.status.str.startswith('rejected')) & (T.n_criteria == 0)).sum())))
P('      The single criterion passed was: %s'
  % ', '.join('%s %d' % (k, v) for k, v in
              NM.apply(CRIT, axis=1).value_counts().items()) if len(NM) else '      (none)')

with open(os.path.join(C.EV, 's12_historical.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s12_historical.csv, s12_historical.txt')
