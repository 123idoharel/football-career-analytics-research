# -*- coding: utf-8 -*-
"""
s10 -- the complete procedure end to end, producing the final dimensions.

INVESTIGATION ONLY. No model is fitted, no cross-validation is run, the test split is never read,
and no approved dataset is modified. The selections written here are exploratory.

This runs the full recommended procedure in order -- validity gate, categorical pooling, relevance
screening of numeric features and of pooled categorical variables, one-hot encoding of the selected
categoricals, then ONE redundancy pass over numeric and indicator columns together -- so the
reported dimensions are what the criteria actually produce rather than a sum of parts.

Running the indicators through the same redundancy stage matters: a two-level `foot` produces two
indicators correlated at exactly 1.000, and the stage retires one of them without any hand-written
reference-level rule.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C

OMEGA2_MIN = 0.010

LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


rows, sel_rows, drop_rows = [], [], []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            d = C.load(v, p, s)
            y = d.final_class.map(C.CLS).values.astype(float)
            pid = d.pid.values
            ok, npl = C.contrast_support(d)
            cand = C.candidates(v, p, s)
            reg = C.registry(v, p, s)
            blk = dict(zip(reg.column, reg.block.fillna('')))

            # ---- numeric: validity gate then relevance
            X, cov, keep = {}, {}, []
            n_parked = 0
            for c in C.numeric_candidates(d, v, p, s):
                x = pd.to_numeric(d[c], errors='coerce').astype(float).values
                X[c] = x
                cov[c] = float(np.isfinite(x).mean())
                st = C.feature_stats(x, y, pid, ok) if cov[c] >= C.MIN_COVERAGE else None
                if st is None:
                    n_parked += 1
                    continue
                if C.passes(st)[0]:
                    keep.append(c)
            n_num_rel = len(keep)

            # ---- categorical: POOL, then assess the pooled variable, then encode if selected
            cat_sel, enc_cols = [], []
            for var in C.UNORDERED:
                if var not in cand:
                    continue
                pooled, kept_lv, pooled_lv = C.pool_levels(d[var].values, pid)
                eff = C.group_effect(pooled.values, y)
                if not (np.isfinite(eff['omega2']) and eff['omega2'] >= OMEGA2_MIN):
                    continue
                cat_sel.append(var)
                for lv in sorted(pooled.dropna().unique(), key=str):
                    col = '%s=%s' % (var, lv)
                    xx = np.where(pooled.isna(), np.nan, (pooled == lv).astype(float))
                    X[col] = xx.astype(float)
                    cov[col] = float(np.isfinite(xx).mean())
                    blk[col] = 'categorical'
                    keep.append(col)
                    enc_cols.append(col)

            # ---- ONE redundancy pass over everything that survived relevance
            kept, dropped = C.redundancy(d, keep, X, y, cov,
                                         lambda m, pid=pid: pd.unique(pid[m]).size)
            for dr in dropped:
                dr.update(dict(dataset=key))
                drop_rows.append(dr)
            for c in kept:
                sel_rows.append(dict(dataset=key, setting=s, version=v, pos=p, feature=c,
                                     block=blk.get(c, '')))
            ind_kept = [c for c in kept if c in set(enc_cols)]
            rows.append(dict(
                dataset=key, setting=s, version=v, pos=p,
                candidates=len(cand), numeric=len(C.numeric_candidates(d, v, p, s)),
                categorical_vars=len([x for x in C.UNORDERED if x in cand]),
                parked=n_parked,
                numeric_relevant=n_num_rel, cat_selected=len(cat_sel),
                indicators_encoded=len(enc_cols), indicators_kept=len(ind_kept),
                relevant_total=len(keep), redundant=len(dropped), final=len(kept),
                final_numeric=len(kept) - len(ind_kept)))
            print('   %-22s %3d cand -> %3d relevant -> %3d final (%d indicators)'
                  % (key, len(cand), len(keep), len(kept), len(ind_kept)))

T = pd.DataFrame(rows)
T.to_csv(os.path.join(C.EV, 's10_final_counts.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(sel_rows).to_csv(os.path.join(C.EV, 's10_selected.csv'), index=False,
                              encoding='utf-8-sig')
pd.DataFrame(drop_rows).to_csv(os.path.join(C.EV, 's10_drops.csv'), index=False,
                               encoding='utf-8-sig')

P('=' * 100)
P('s10 -- the complete procedure, end to end')
P('=' * 100)
P()
P('1. FEATURE COUNTS AT EVERY STAGE, ALL 16 DATASETS')
P()
P('   %-20s %6s %6s %7s %9s %6s %7s %7s %7s'
  % ('dataset', 'cand', 'numer', 'parked', 'num rel', 'cat', 'indic', 'redun-', 'FINAL'))
P('   ' + '-' * 86)
for _, r in T.iterrows():
    P('   %-20s %6d %6d %7d %9d %6d %7d %7d %7d'
      % (r.dataset, r.candidates, r.numeric, r.parked, r.numeric_relevant, r.cat_selected,
         r.indicators_kept, r.redundant, r.final))
P('   ' + '-' * 86)
P('   %-20s %6d %6d %7d %9d %6d %7d %7d %7d'
  % ('TOTAL', T.candidates.sum(), T.numeric.sum(), T.parked.sum(), T.numeric_relevant.sum(),
     T.cat_selected.sum(), T.indicators_kept.sum(), T.redundant.sum(), T.final.sum()))
P()
P('   `cat` is how many of the (at most two) categorical VARIABLES were selected; `indic` is how')
P('   many one-hot indicator columns from them survive redundancy. `FINAL` counts numeric')
P('   features and surviving indicators together.')
P()
P('   Final dimensions range from %d to %d. No number was imposed.' % (T.final.min(), T.final.max()))

P()
P('2. WHAT THE REDUNDANCY STAGE DID TO THE INDICATORS')
P()
P('   %-20s %-12s %10s %10s' % ('dataset', 'variable', 'encoded', 'kept'))
P('   ' + '-' * 56)
DRp = pd.DataFrame(drop_rows)
for _, r in T[T.cat_selected > 0].iterrows():
    sel = pd.DataFrame(sel_rows)
    for var in C.UNORDERED:
        enc = [c for c in sel[sel.dataset == r.dataset].feature if c.startswith(var + '=')]
        tot = r.indicators_encoded
        if enc or any(str(x).startswith(var + '=') for x in DRp[DRp.dataset == r.dataset].dropped):
            nenc = len(enc) + sum(1 for x in DRp[DRp.dataset == r.dataset].dropped
                                  if str(x).startswith(var + '='))
            P('   %-20s %-12s %10d %10d' % (r.dataset, var, nenc, len(enc)))
P()
ind_drops = DRp[DRp.dropped.astype(str).str.contains('=')]
P('   %d indicator columns were pruned for redundancy. Every one is a `foot` indicator, and the'
  % len(ind_drops))
P('   correlations are %s -- a two-level variable gives exactly 1.000, a three-level variable'
  % ('%.3f to %.3f' % (ind_drops.r.min(), ind_drops.r.max()) if len(ind_drops) else 'n/a'))
P('   with one rare level gives slightly under it. No `pos_primary` indicator was pruned, which')
P('   is why their count had to be controlled by pooling instead.')
if len(ind_drops):
    P()
    for _, r in ind_drops.iterrows():
        P('      %-20s %-26s dropped for %-26s r %.3f'
          % (r.dataset, str(r.dropped)[:26], str(r.kept)[:26], r.r))

P()
P('3. THE SELECTED CATEGORICAL VARIABLES')
P()
sel = pd.DataFrame(sel_rows)
for _, r in T[T.cat_selected > 0].iterrows():
    cols = [c for c in sel[sel.dataset == r.dataset].feature if '=' in c]
    P('   %-20s %s' % (r.dataset, ', '.join(sorted(cols))))
P()
P('   %d variable-selections across %d datasets. Both variables concentrate on FORWARDS, with'
  % (T.cat_selected.sum(), int((T.cat_selected > 0).sum())))
P('   one goalkeeper and one midfield case. For defenders neither variable is selected anywhere.')

P()
P('4. BY FEATURE KIND IN THE FINAL SELECTION')
P()
hist = sel[sel.block.str.startswith('historical')]
P('   %-28s %8s' % ('kind', 'selected'))
P('   ' + '-' * 40)
P('   %-28s %8d' % ('current-season (numeric)',
                    len(sel) - len(hist) - int(T.indicators_kept.sum())))
P('   %-28s %8d' % ('historical constructions', len(hist)))
P('   %-28s %8d' % ('categorical indicators', int(T.indicators_kept.sum())))
P('   %-28s %8d' % ('TOTAL', len(sel)))
P()
P('   Historical by block:')
for b, g in hist.groupby('block'):
    P('      %-18s %3d' % (b, len(g)))

with open(os.path.join(C.EV, 's10_final.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s10_final_counts.csv, s10_selected.csv, s10_drops.csv, s10_final.txt')
