# -*- coding: utf-8 -*-
"""
h02 -- level forms against difference forms.

h01 produced a result that inverts the market-value template and has to be resolved before any
historical block is proposed.  Applying the approved operators to a target metric gives a
near-zero DIRECT correlation with the destination value of that metric but a large NEGATIVE
partial once the cutoff-season value is controlled -- median |partial| 0.28, reaching 0.39.

Algebraically that is not mysterious.  With `v_cut` controlled, the only variation left in
`v_cut - mean(prior)` is minus the variation in `mean(prior)`, so

    partial(v_cut - mean_prior, y | v_cut)  =  -partial(mean_prior, y | v_cut)

and a large negative value means the PRIOR-SEASONS LEVEL predicts the destination value over and
above the cutoff season.  If so, the informative historical construction for this objective is the
level of a player's history, not the change in it -- the opposite of the market-value objective,
where the target IS a change and change features were therefore the point.

This script measures the level forms directly so the proposal rests on evidence rather than on
the algebra.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

import _dp as D

MAXD = 5
L = D.Log('h02')
L('h02 -- level forms against difference forms')
L('=' * 120)
L('')


def slots(name):
    return ['%s_s%d' % (name, i) for i in range(1, MAXD + 1)]


def load_multi(pos, extra):
    path = os.path.join(D.ENR, 'data', 'destination_performance', '%s_multi.parquet' % pos)
    have = set(pq.ParquetFile(path).schema.names)
    want = ['split', 'depth', 'pid'] + list(D.targets(pos, 'multi')) + slots('slot')
    for nm in extra:
        want += [c for c in slots(nm) if c in have]
    want = [c for c in dict.fromkeys(want) if c in have]
    d = pq.read_table(path, columns=want).to_pandas()
    return d[d['split'] == 'development'].reset_index(drop=True)


def matrix(d, name):
    out = np.full((len(d), MAXD), np.nan)
    for i, c in enumerate(slots(name)):
        if c in d.columns:
            out[:, i] = D.num(d[c])
    return out


def nanmean_rows(A):
    n = np.isfinite(A).sum(axis=1)
    with np.errstate(invalid='ignore'):
        return np.where(n > 0, np.nanmean(np.where(np.isfinite(A), A, np.nan), axis=1), np.nan)


def nanmax_rows(A):
    n = np.isfinite(A).sum(axis=1)
    with np.errstate(invalid='ignore'):
        return np.where(n > 0, np.nanmax(np.where(np.isfinite(A), A, -np.inf), axis=1), np.nan)


FORMS = ['window mean (incl. cutoff)', 'prior mean (excl. cutoff)', 'window peak',
         'prior best', 'cutoff vs prior mean (difference)']
rows = []
for pos in D.POS:
    tm = [t[2:] for t in D.targets(pos, 'multi')]
    d = load_multi(pos, tm)
    L('%-4s %6d development rows' % (pos, len(d)))
    for m in tm:
        V = matrix(d, m)
        if not np.isfinite(V).any():
            continue
        cut = V[:, 0]
        prior = V[:, 1:]
        f = {'window mean (incl. cutoff)': nanmean_rows(V),
             'prior mean (excl. cutoff)': nanmean_rows(prior),
             'window peak': nanmax_rows(V),
             'prior best': nanmax_rows(prior),
             'cutoff vs prior mean (difference)': cut - nanmean_rows(prior)}
        y = D.num(d['y_' + m])
        r_cut, n_cut = D.spearman(cut, y)
        for nm, v in f.items():
            r, n = D.spearman(v, y)
            pr, pn = D.partial_rho(v, y, [cut])
            rows.append(dict(pos=pos, metric=m, form=nm, rho=r, partial_rho=pr, n=pn,
                             rho_cutoff=r_cut,
                             coverage=float(np.isfinite(v).mean())))
    del d

R = pd.DataFrame(rows)
R.to_csv(D.out('h02_levels.csv'), index=False, encoding='utf-8')

L('')
L('1. OWN-METRIC ASSOCIATION BY FORM  (signed; partial controls the cutoff-season value)')
L('')
L('   %-36s %-5s %9s %9s %9s %8s' % ('form', 'pos', 'rho', 'partial', 'cutoff rho', 'cover'))
for nm in FORMS:
    for pos in D.POS:
        s = R[(R.form == nm) & (R['pos'] == pos)]
        if not len(s):
            continue
        L('   %-36s %-5s %+9.4f %+9.4f %+9.4f %8.4f'
          % (nm, pos, s.rho.median(), s.partial_rho.median(), s.rho_cutoff.median(),
             s.coverage.median()))
    L('')

L('2. THE COMPARISON THAT DECIDES THE BLOCK')
L('')
L('   %-36s %9s %9s %9s' % ('form', 'median rho', 'median |p|', 'sign of p'))
for nm in FORMS:
    s = R[R.form == nm]
    L('   %-36s %+9.4f %9.4f %9s'
      % (nm, s.rho.median(), s.partial_rho.abs().median(),
         'positive' if s.partial_rho.median() > 0 else 'negative'))
L('')
wm = R[R.form == 'window mean (incl. cutoff)']
cu = R[R.form == 'cutoff vs prior mean (difference)']
L('   The window mean beats the cutoff season alone on %d of %d (position, metric) pairs'
  % (int((wm.rho.to_numpy() > wm.rho_cutoff.to_numpy()).sum()), len(wm)))
L('   median direct rho: window mean %+.4f against cutoff season %+.4f'
  % (wm.rho.median(), wm.rho_cutoff.median()))
L('')

L('3. PER POSITION AND METRIC -- window mean against the cutoff season')
L('')
L('   %-5s %-30s %10s %10s %9s %9s' % ('pos', 'metric', 'window', 'cutoff', 'gain', 'partial'))
for pos in D.POS:
    s = wm[wm['pos'] == pos]
    for _, r in s.iterrows():
        L('   %-5s %-30s %+10.4f %+10.4f %+9.4f %+9.4f'
          % (pos, r.metric[:30], r.rho, r.rho_cutoff, r.rho - r.rho_cutoff, r.partial_rho))
    L('')

L('=' * 120)
L('h02 complete.')
L.save()
print('')
print('wrote out/h02_levels.csv and _h02.log')
for nm in FORMS:
    s = R[R.form == nm]
    print('%-36s median rho %+.4f  median |partial| %.4f'
          % (nm, s.rho.median(), s.partial_rho.abs().median()))
