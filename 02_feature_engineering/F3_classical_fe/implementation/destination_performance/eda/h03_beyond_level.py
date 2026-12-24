# -*- coding: utf-8 -*-
"""
h03 -- does anything add beyond the multi-season level?

h02 settled that the window mean of a target metric is the strongest historical construction
available: it beats the cutoff season on 36 of 36 pairs and keeps a positive partial of +0.35
once the cutoff season is controlled.  Three questions remain before the blocks can be proposed.

    1. How redundant is the window mean with the cutoff-season value already in the
       single-season vector?
    2. Does the window PEAK add anything once the window mean is also controlled?
    3. Does any TRAJECTORY form -- slope, vs_peak, vs_prev -- add anything once both the cutoff
       season and the window mean are controlled?  If not, the change operators have no place in
       this objective's block B, whatever they did for market value.

The same level-versus-difference question is then put to the economic, league-level and
playing-time blocks.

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
L = D.Log('h03')
L('h03 -- what adds beyond the multi-season level')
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


def rmean(A):
    n = np.isfinite(A).sum(axis=1)
    with np.errstate(invalid='ignore'):
        return np.where(n > 0, np.nanmean(np.where(np.isfinite(A), A, np.nan), axis=1), np.nan)


def rmax(A):
    n = np.isfinite(A).sum(axis=1)
    with np.errstate(invalid='ignore'):
        v = np.where(n > 0, np.nanmax(np.where(np.isfinite(A), A, -np.inf), axis=1), np.nan)
    return np.where(np.isfinite(v), v, np.nan)


def rslope(V):
    out = np.full(len(V), np.nan)
    for i in range(len(V)):
        m = np.isfinite(V[i])
        k = int(m.sum())
        if k < 2:
            continue
        y = V[i][m]
        x = (k - 1 - np.flatnonzero(m)).astype(float)
        xm, ym = x.mean(), y.mean()
        den = ((x - xm) ** 2).sum()
        if den > 0:
            out[i] = ((x - xm) * (y - ym)).sum() / den
    return out


rows = []
for pos in D.POS:
    tm = [t[2:] for t in D.targets(pos, 'multi')]
    d = load_multi(pos, tm)
    for m in tm:
        V = matrix(d, m)
        if not np.isfinite(V).any():
            continue
        cut, mean_, peak = V[:, 0], rmean(V), rmax(V)
        sl, vp = rslope(V), np.minimum(cut - peak, 0.0)
        vpr = cut - V[:, 1]
        y = D.num(d['y_' + m])
        rows.append(dict(
            pos=pos, metric=m,
            r_mean_cut=D.pearson(mean_, cut)[0], rho_mean_cut=D.spearman(mean_, cut)[0],
            r_peak_mean=D.pearson(peak, mean_)[0],
            p_mean_given_cut=D.partial_rho(mean_, y, [cut])[0],
            p_peak_given_cut_mean=D.partial_rho(peak, y, [cut, mean_])[0],
            p_slope_given_cut_mean=D.partial_rho(sl, y, [cut, mean_])[0],
            p_vspeak_given_cut_mean=D.partial_rho(vp, y, [cut, mean_])[0],
            p_vsprev_given_cut_mean=D.partial_rho(vpr, y, [cut, mean_])[0]))
    del d

R = pd.DataFrame(rows)
R.to_csv(D.out('h03_beyond_level.csv'), index=False, encoding='utf-8')

L('1. BLOCK B -- redundancy and incremental value')
L('')
L('   %-5s %8s %9s %9s   %10s %10s %10s %10s %10s'
  % ('pos', 'r(mean,', 'rho(mean,', 'r(peak,', 'mean|cut', 'peak|c,m', 'slope|c,m', 'vspeak|c,m',
     'vsprev|c,m'))
L('   %-5s %8s %9s %9s   %10s %10s %10s %10s %10s'
  % ('', 'cutoff)', 'cutoff)', 'mean)', '', '', '', '', ''))
for pos in D.POS:
    s = R[R['pos'] == pos]
    L('   %-5s %8.3f %9.3f %9.3f   %+10.4f %+10.4f %+10.4f %+10.4f %+10.4f'
      % (pos, s.r_mean_cut.median(), s.rho_mean_cut.median(), s.r_peak_mean.median(),
         s.p_mean_given_cut.median(), s.p_peak_given_cut_mean.median(),
         s.p_slope_given_cut_mean.median(), s.p_vspeak_given_cut_mean.median(),
         s.p_vsprev_given_cut_mean.median()))
L('')
L('   median |partial| once BOTH the cutoff season and the window mean are controlled:')
for c, nm in [('p_peak_given_cut_mean', 'window peak'),
              ('p_slope_given_cut_mean', 'slope'),
              ('p_vspeak_given_cut_mean', 'vs_peak'),
              ('p_vsprev_given_cut_mean', 'vs_prev')]:
    L('      %-14s %.4f   (positive on %d of %d pairs)'
      % (nm, R[c].abs().median(), int((R[c] > 0).sum()), len(R)))
L('')

#  ---- the same question for the economic, league and playing-time blocks --------------------
rows2 = []
for pos in D.POS:
    tm = [t[2:] for t in D.targets(pos, 'multi')]
    d = load_multi(pos, tm + ['mv_end_eur', 'tier', 'club_tier', 'minutes', 'matches'])
    srcs = {'market value (log)': np.log1p(np.where(matrix(d, 'mv_end_eur') > 0,
                                                    matrix(d, 'mv_end_eur'), np.nan)),
            'league tier': matrix(d, 'tier'),
            'club tier': matrix(d, 'club_tier'),
            'minutes': matrix(d, 'minutes')}
    for nm, V in srcs.items():
        if not np.isfinite(V).any():
            continue
        cut, mean_, peak = V[:, 0], rmean(V), rmax(V)
        sl = rslope(V)
        for t in D.targets(pos, 'multi'):
            y = D.num(d[t])
            rows2.append(dict(pos=pos, source=nm, target=t[2:],
                              rho_mean=D.spearman(mean_, y)[0],
                              p_mean_given_cut=D.partial_rho(mean_, y, [cut])[0],
                              p_slope_given_cut_mean=D.partial_rho(sl, y, [cut, mean_])[0],
                              p_peak_given_cut_mean=D.partial_rho(peak, y, [cut, mean_])[0],
                              coverage=float(np.isfinite(mean_).mean())))
    del d

R2 = pd.DataFrame(rows2)
R2.to_csv(D.out('h03_context_levels.csv'), index=False, encoding='utf-8')

L('2. THE OTHER BLOCKS -- level against trajectory, median over the target vector')
L('')
L('   %-20s %-5s %10s %11s %12s %12s %8s'
  % ('source', 'pos', 'rho(mean)', 'mean|cutoff', 'slope|c,m', 'peak|c,m', 'cover'))
for nm in ['market value (log)', 'league tier', 'club tier', 'minutes']:
    for pos in D.POS:
        s = R2[(R2.source == nm) & (R2['pos'] == pos)]
        if not len(s):
            continue
        L('   %-20s %-5s %+10.4f %+11.4f %+12.4f %+12.4f %8.4f'
          % (nm, pos, s.rho_mean.median(), s.p_mean_given_cut.median(),
             s.p_slope_given_cut_mean.median(), s.p_peak_given_cut_mean.median(),
             s.coverage.median()))
    L('')

L('   summary of |partial| over all positions and targets:')
for c, nm in [('p_mean_given_cut', 'window mean | cutoff'),
              ('p_slope_given_cut_mean', 'slope | cutoff + mean'),
              ('p_peak_given_cut_mean', 'window peak | cutoff + mean')]:
    L('      %-30s %s' % (nm, ', '.join(
        '%s %.4f' % (s, R2[R2.source == s][c].abs().median())
        for s in ['market value (log)', 'league tier', 'club tier', 'minutes'])))
L('')

L('=' * 120)
L('h03 complete.')
L.save()
print('')
print('wrote out/h03_beyond_level.csv, out/h03_context_levels.csv and _h03.log')
