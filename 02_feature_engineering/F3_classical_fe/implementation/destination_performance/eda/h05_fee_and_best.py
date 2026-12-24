# -*- coding: utf-8 -*-
"""
h05 -- the career fee record and the best competitive level ever reached.

Two constructions remained untested after h01-h04, and both are the kind the other objectives
found strongest, so neither can be left out of the proposal on silence.

  * CAREER FEE RECORD.  `tm_prior_max_fee_eur_s*`, `tm_prior_last_paid_fee_eur_s*` and
    `tm_prior_paid_transfer_count_s*` carry, as at each observed season, what the market has
    actually PAID for this player before.  A valuation is an estimate; a fee is a realised price.
    The market-value study records that the equivalent construction was the single strongest
    feature in the career-classification historical representation.

  * BEST COMPETITIVE LEVEL EVER REACHED.  `tier_best_s*` is a recorded column, and it states the
    "has he ever played higher than he is now" question directly rather than through the
    `vs_peak` operator applied to `tier`.

Both are read at the CUTOFF slot `_s1`, which is a career-to-date summary as at the last season
before the move, and the trajectory operators are then applied across the window.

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
L = D.Log('h05')
L('h05 -- career fee record and best competitive level')
L('=' * 120)
L('')


def slots(name):
    return ['%s_s%d' % (name, i) for i in range(1, MAXD + 1)]


def load_multi(pos, extra):
    path = os.path.join(D.ENR, 'data', 'destination_performance', '%s_multi.parquet' % pos)
    have = set(pq.ParquetFile(path).schema.names)
    want = ['split', 'depth', 'age_s1', 'mv_end_eur_s1', 'tier_s1'] + list(D.targets(pos, 'multi'))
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


rows = []
for pos in D.POS:
    d = load_multi(pos, ['tm_prior_max_fee_eur', 'tm_prior_last_paid_fee_eur',
                         'tm_prior_paid_transfer_count', 'tier_best'])
    FEE = matrix(d, 'tm_prior_max_fee_eur')
    LAST = matrix(d, 'tm_prior_last_paid_fee_eur')
    CNT = matrix(d, 'tm_prior_paid_transfer_count')
    TB = matrix(d, 'tier_best')
    tier = D.num(d['tier_s1'])
    age = D.num(d['age_s1'])
    mv = np.log1p(np.where(D.num(d['mv_end_eur_s1']) > 0, D.num(d['mv_end_eur_s1']), np.nan))

    feats = {
        'HA7 largest prior fee (log)': (np.log1p(np.where(FEE[:, 0] >= 0, FEE[:, 0], np.nan)),
                                        [age, mv]),
        'HA8 most recent prior fee (log)': (np.log1p(np.where(LAST[:, 0] >= 0, LAST[:, 0],
                                                              np.nan)), [age, mv]),
        'HA9 paid transfers to date': (np.where(CNT[:, 0] >= 0, CNT[:, 0], np.nan), [age]),
        'HA10 fee record growth over the window':
            (np.log1p(np.where(FEE[:, 0] >= 0, FEE[:, 0], np.nan))
             - np.log1p(np.where(FEE[:, MAXD - 1] >= 0, FEE[:, MAXD - 1], np.nan)), [age, mv]),
        'HC4 best tier ever reached': (TB[:, 0], [tier]),
        'HC5 current tier against the best ever': (tier - TB[:, 0], [tier]),
    }
    for nm, (v, ctl) in feats.items():
        cov = float(np.isfinite(v).mean())
        for t in D.targets(pos, 'multi'):
            y = D.num(d[t])
            r, n = D.spearman(v, y)
            pr, pn = D.partial_rho(v, y, ctl)
            rows.append(dict(pos=pos, feature=nm, target=t[2:], rho=r, partial_rho=pr, n=pn,
                             coverage=cov))
    del d

H = pd.DataFrame(rows)
H.to_csv(D.out('h05_fee_and_best.csv'), index=False, encoding='utf-8')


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
S.to_csv(D.out('h05_summary.csv'), index=False, encoding='utf-8')

L('%-38s %-5s %8s %8s %8s %8s %7s  %s'
  % ('feature', 'pos', 'peak2', 'median', 'balanced', 'cover', 'n_pos', 'strongest positive'))
for nm in S.feature.unique():
    for pos in D.POS:
        r = S[(S.feature == nm) & (S['pos'] == pos)]
        if not len(r):
            continue
        r = r.iloc[0]
        L('%-38s %-5s %8.4f %8.4f %8.4f %8.4f %4d/%-2d  %s %+.4f'
          % (nm[:38], pos, r.partial_pos2, r.partial_median, r.balanced, r.coverage,
             r.n_pos_partial, r.n_targets, str(r.partial_t1)[:26], r.partial_v1))
    L('')

L('=' * 120)
L('h05 complete.')
L.save()
print('')
print('wrote out/h05_fee_and_best.csv, out/h05_summary.csv and _h05.log')
