# -*- coding: utf-8 -*-
"""
h04 -- multi-output profiles for the constructions the evidence supports, and the temporal check.

h01 measured the difference operators against the full target vector; h02 and h03 then established
that for this objective the informative form is the LEVEL, not the change.  The level form
therefore still needs the multi-output profile the review requires: the two strongest positive
associations on distinct targets, the broader summary across the target vector, and the strongest
professionally meaningful negative association.

This script also checks the one thing that would invalidate the whole block: that every slot the
window mean averages over is a season STRICTLY BEFORE the destination season.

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
L = D.Log('h04')
L('h04 -- multi-output profiles for the level forms')
L('=' * 120)
L('')


def slots(name):
    return ['%s_s%d' % (name, i) for i in range(1, MAXD + 1)]


def load_multi(pos, extra):
    path = os.path.join(D.ENR, 'data', 'destination_performance', '%s_multi.parquet' % pos)
    have = set(pq.ParquetFile(path).schema.names)
    want = (['split', 'depth', 'pid', 'season_d', 'season'] + list(D.targets(pos, 'multi'))
            + slots('slot'))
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


L('1. TEMPORAL CHECK -- every averaged slot must precede the destination season')
L('')
rows, temporal = [], []
for pos in D.POS:
    tm = [t[2:] for t in D.targets(pos, 'multi')]
    d = load_multi(pos, tm + ['minutes'])
    SL = matrix(d, 'slot')
    if 'season_d' in d.columns:
        sd = D.num(d['season_d']).reshape(-1, 1)
        bad = int(np.nansum(SL >= sd))
        worst = np.nanmax(np.where(np.isfinite(SL), SL - sd, -np.inf))
        temporal.append((pos, bad, float(worst), int(np.isfinite(SL).sum())))
        L('   %-4s %6d populated slots, %d at or after the destination season, '
          'largest (slot - season_d) %+.0f' % (pos, int(np.isfinite(SL).sum()), bad, worst))
    #  also: is the cutoff slot the source season?
    if 'season' in d.columns:
        s1 = D.num(d['slot_s1'])
        same = float(np.nanmean(s1 == D.num(d['season'])))
        L('        slot_s1 equals the source season on %.4f of rows' % same)

    #  ---- profiles ---------------------------------------------------------------------------
    feats = {}
    for m in tm:
        V = matrix(d, m)
        if np.isfinite(V).any():
            feats['hist_mean | %s' % m] = rmean(V)
    MV = matrix(d, 'minutes')
    feats['hist_mean | minutes'] = rmean(MV)
    cut_of = {('hist_mean | %s' % m): m + '_s1' for m in tm}
    cut_of['hist_mean | minutes'] = 'minutes_s1'

    for fname, v in feats.items():
        ctl = cut_of[fname]
        x = D.num(d[ctl]) if ctl in d.columns else None
        for t in D.targets(pos, 'multi'):
            y = D.num(d[t])
            r, n = D.spearman(v, y)
            pr, pn = (D.partial_rho(v, y, [x]) if x is not None else (np.nan, n))
            rows.append(dict(pos=pos, feature=fname, target=t[2:], rho=r, partial_rho=pr, n=pn,
                             coverage=float(np.isfinite(v).mean())))
    del d
L('')

H = pd.DataFrame(rows)
H.to_csv(D.out('h04_profiles.csv'), index=False, encoding='utf-8')


def summarise(g):
    out = {'coverage': g.coverage.iloc[0], 'n_targets': len(g)}
    for tag, col in [('rho', 'rho'), ('partial', 'partial_rho')]:
        v = g[['target', col]].dropna()
        p = (v[v[col] > 0].sort_values(col, ascending=False)
             .drop_duplicates(subset=['target']).head(2))
        out['n_pos_' + tag] = int((v[col] > 0).sum())
        for k in (1, 2):
            out['%s_t%d' % (tag, k)] = p.iloc[k - 1]['target'] if len(p) >= k else ''
            out['%s_v%d' % (tag, k)] = float(p.iloc[k - 1][col]) if len(p) >= k else np.nan
        out['%s_pos2' % tag] = float(p[col].head(2).mean()) if len(p) else np.nan
        out['%s_median' % tag] = float(v[col].abs().median()) if len(v) else np.nan
        neg = v[v[col] < 0].nsmallest(1, col)
        out['%s_neg_t' % tag] = neg.iloc[0]['target'] if len(neg) else ''
        out['%s_neg_v' % tag] = float(neg.iloc[0][col]) if len(neg) else np.nan
    return pd.Series(out)


S = H.groupby(['pos', 'feature']).apply(summarise).reset_index()
S['balanced'] = (S.partial_pos2 + S.partial_median) / 2.0
S.to_csv(D.out('h04_summary.csv'), index=False, encoding='utf-8')

L('2. BLOCK B -- the window mean, multi-output profile per position and metric')
L('')
L('   %-5s %-30s %8s %8s %8s %6s  %s'
  % ('pos', 'metric', 'peak2', 'median', 'balanc', 'n_pos', 'two strongest positive targets'))
for pos in D.POS:
    s = S[(S['pos'] == pos) & (S.feature != 'hist_mean | minutes')]
    for _, r in s.iterrows():
        L('   %-5s %-30s %8.4f %8.4f %8.4f %4d/%-2d  %s %+.4f; %s %+.4f'
          % (pos, r.feature.split(' | ')[1][:30], r.partial_pos2, r.partial_median, r.balanced,
             r.n_pos_partial, r.n_targets, str(r.partial_t1)[:22], r.partial_v1,
             str(r.partial_t2)[:22], r.partial_v2))
    L('')

L('3. SUMMARY BY POSITION')
L('')
L('   %-5s %8s %8s %8s %8s %8s'
  % ('pos', 'peak2', 'median', 'balanced', 'cover', 'n_pos'))
for pos in D.POS:
    s = S[(S['pos'] == pos) & (S.feature != 'hist_mean | minutes')]
    L('   %-5s %8.4f %8.4f %8.4f %8.4f %6.1f/%d'
      % (pos, s.partial_pos2.median(), s.partial_median.median(), s.balanced.median(),
         s.coverage.median(), s.n_pos_partial.median(), s.n_targets.iloc[0]))
L('')
L('   hist_mean | minutes (block D level form):')
for pos in D.POS:
    r = S[(S['pos'] == pos) & (S.feature == 'hist_mean | minutes')].iloc[0]
    L('      %-5s peak2 %.4f  median %.4f  balanced %.4f  (%s %+.4f; %s %+.4f)'
      % (pos, r.partial_pos2, r.partial_median, r.balanced, str(r.partial_t1)[:24], r.partial_v1,
         str(r.partial_t2)[:24], r.partial_v2))
L('')

L('4. STRONGEST NEGATIVE PARTIALS -- block B, for the role reading')
L('')
L('   %-5s %-28s %-28s %9s' % ('pos', 'metric', 'target', 'partial'))
nb = S[S.feature != 'hist_mean | minutes']
for _, r in nb.reindex(nb.partial_neg_v.sort_values().index).head(10).iterrows():
    L('   %-5s %-28s %-28s %+9.4f'
      % (r['pos'], r.feature.split(' | ')[1][:28], str(r.partial_neg_t)[:28], r.partial_neg_v))
L('')

L('=' * 120)
L('h04 complete.')
L.save()
print('')
print('wrote out/h04_profiles.csv, out/h04_summary.csv and _h04.log')
