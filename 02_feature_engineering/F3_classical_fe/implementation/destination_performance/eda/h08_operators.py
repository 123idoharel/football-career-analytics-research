# -*- coding: utf-8 -*-
"""
h08 -- the revised block B: five operators over the revised metric inventory, plus HA8.

The revision asks for the professional-development block to follow the operator set the previous
two objectives approved, rather than the historical mean alone:

    mean            mean( v_s1 ... v_s<depth> )                 the multi-season average
    vs_prev         v_cut - v_prev                              against the previous season
    vs_peak         min( v_cut - max(v_s1..s<depth>), 0 )        against the historical peak
    vs_mean_prior   v_cut - mean( v_s2 ... v_s<depth> )          against the historical average
    slope           OLS slope of v on the observed-season index  the development trajectory

The metric inventory is chosen on PROFESSIONAL grounds and the measurements are reported as
evidence, not used as a selector -- no statistical screen decides membership at this stage.

    position scoring metrics   each position's own target metrics (6 GK / 10 outfield)
    shared output quartet      xG, xA, Goals, Assists per 90 -- the market-value objective's
                               output vocabulary, carried for every OUTFIELD position whether or
                               not it is that position's target, exactly as that objective
                               carries one vocabulary for all three
    GK distribution trio       Long passes, Short / medium passes, Vertical passes per 90 -- the
                               one genuinely necessary departure, because this objective scores
                               goalkeepers on distribution and sweeping volume, not on
                               shot-stopping

Two partials are reported for every construction: controlling the cutoff-season value of the same
metric (the primary reading, consistent with the single-season stage and with the other two
objectives), and controlling the cutoff value AND the multi-season mean (the incremental reading).
The second is reported for completeness and is explicitly NOT used to exclude anything.

    python -X utf8 -W ignore -I <this file>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

import _dp as D

MAXD = 5
OPS = ['mean', 'vs_prev', 'vs_peak', 'vs_mean_prior', 'slope']
QUARTET = ['xG per 90', 'xA per 90', 'Goals per 90', 'Assists per 90']
GKTRIO = ['Long passes per 90', 'Short / medium passes per 90', 'Vertical passes per 90']

L = D.Log('h08')
L('h08 -- five operators over the revised metric inventory')
L('=' * 120)
L('')


def slots(name):
    return ['%s_s%d' % (name, i) for i in range(1, MAXD + 1)]


def inventory(pos):
    """The professional metric inventory for this position, in a fixed order."""
    tg = [t[2:] for t in D.targets(pos, 'multi')]
    extra = GKTRIO if pos == 'GK' else [m for m in QUARTET if m not in tg]
    return tg, [m for m in extra]


def load_multi(pos, extra):
    path = os.path.join(D.ENR, 'data', 'destination_performance', '%s_multi.parquet' % pos)
    have = set(pq.ParquetFile(path).schema.names)
    want = ['split', 'depth', 'age_s1', 'mv_end_eur_s1', 'slot_s1'] + list(D.targets(pos, 'multi'))
    for nm in extra:
        want += [c for c in slots(nm) if c in have]
    want = [c for c in dict.fromkeys(want) if c in have]
    d = pq.read_table(path, columns=want).to_pandas()
    return d[d['split'] == 'development'].reset_index(drop=True), have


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


def operators(V):
    cut = V[:, 0]
    mean_ = rmean(V)
    return {'mean': mean_,
            'vs_prev': cut - V[:, 1],
            'vs_peak': np.minimum(cut - rmax(V), 0.0),
            'vs_mean_prior': cut - rmean(V[:, 1:]),
            'slope': rslope(V)}, cut, mean_


rows = []


def record(pos, block, metric, op, v, d, cut, mean_):
    cov = float(np.isfinite(v).mean())
    for t in D.targets(pos, 'multi'):
        y = D.num(d[t])
        r, n = D.spearman(v, y)
        p1, _ = D.partial_rho(v, y, [cut]) if cut is not None else (np.nan, n)
        p2, _ = (D.partial_rho(v, y, [cut, mean_]) if (cut is not None and op != 'mean')
                 else (np.nan, n))
        rows.append(dict(pos=pos, block=block, metric=metric, op=op, target=t[2:],
                         rho=r, partial_rho=p1, partial_given_mean=p2, n=n, coverage=cov))


for pos in D.POS:
    tg, extra = inventory(pos)
    need = list(dict.fromkeys(tg + extra + QUARTET))
    d, have = load_multi(pos, need + ['tm_prior_max_fee_date', 'tm_prior_max_fee_eur'])
    L('%-4s %6d rows | %d scoring metrics + %d shared = %d, x %d operators = %d features%s'
      % (pos, len(d), len(tg), len(extra), len(tg) + len(extra), len(OPS),
         (len(tg) + len(extra)) * len(OPS),
         ' + 2 combined peaks' if pos != 'GK' else ''))

    for m in tg + extra:
        if ('%s_s1' % m) not in d.columns:
            L('     MISSING: %s' % m)
            continue
        V = matrix(d, m)
        if not np.isfinite(V).any():
            L('     EMPTY: %s' % m)
            continue
        ops, cut, mean_ = operators(V)
        blk = 'B1 scoring metric' if m in tg else 'B2 shared vocabulary'
        for op in OPS:
            record(pos, blk, m, op, ops[op], d, cut, mean_)

    #  --- the two combined peak-relative constructions, outfield only ------------------------
    if pos != 'GK':
        for nm, parts in [('xG + xA per 90', ['xG per 90', 'xA per 90']),
                          ('Goals + Assists per 90', ['Goals per 90', 'Assists per 90'])]:
            if not all(('%s_s1' % p) in d.columns for p in parts):
                L('     MISSING combined: %s' % nm)
                continue
            #  sum WITHIN each season first, then take the maximum of the SUM
            SUM = matrix(d, parts[0]) + matrix(d, parts[1])
            if not np.isfinite(SUM).any():
                continue
            v = np.minimum(SUM[:, 0] - rmax(SUM), 0.0)
            record(pos, 'B3 combined peak', nm, 'vs_peak', v, d, SUM[:, 0], rmean(SUM))
    del d

H = pd.DataFrame(rows)
H.to_csv(D.out('h08_operators.csv'), index=False, encoding='utf-8')


def summarise(g):
    out = {'coverage': g.coverage.iloc[0], 'n_t': len(g)}
    for tag, col in [('rho', 'rho'), ('partial', 'partial_rho'), ('incr', 'partial_given_mean')]:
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


S = H.groupby(['pos', 'block', 'metric', 'op']).apply(summarise).reset_index()
S['balanced'] = (S.partial_pos2 + S.partial_median) / 2.0
S.to_csv(D.out('h08_summary.csv'), index=False, encoding='utf-8')

L('')
L('1. BY OPERATOR -- median over the metrics of each position')
L('')
L('   %-5s %-15s %6s %9s %9s %9s %11s %8s'
  % ('pos', 'operator', 'feats', 'peak2', 'median', 'balanced', 'incr|cut+mean', 'cover'))
for pos in D.POS:
    for op in OPS:
        s = S[(S['pos'] == pos) & (S.op == op) & (S.block != 'B3 combined peak')]
        if not len(s):
            continue
        L('   %-5s %-15s %6d %9.4f %9.4f %9.4f %11.4f %8.4f'
          % (pos, op, len(s), s.partial_pos2.median(), s.partial_median.median(),
             s.balanced.median(),
             s.incr_median.median() if np.isfinite(s.incr_median).any() else float('nan'),
             s.coverage.median()))
    L('')

L('2. BY BLOCK PART')
L('')
L('   %-5s %-22s %6s %9s %9s %9s'
  % ('pos', 'part', 'feats', 'peak2', 'median', 'balanced'))
for pos in D.POS:
    for blk in ['B1 scoring metric', 'B2 shared vocabulary', 'B3 combined peak']:
        s = S[(S['pos'] == pos) & (S.block == blk)]
        if not len(s):
            continue
        L('   %-5s %-22s %6d %9.4f %9.4f %9.4f'
          % (pos, blk, len(s), s.partial_pos2.median(), s.partial_median.median(),
             s.balanced.median()))
    L('')

L('3. THE STRONGEST 25 CONSTRUCTIONS, by balanced summary')
L('')
L('   %-5s %-30s %-15s %9s %9s %9s'
  % ('pos', 'metric', 'operator', 'peak2', 'median', 'balanced'))
for _, r in S.nlargest(25, 'balanced').iterrows():
    L('   %-5s %-30s %-15s %9.4f %9.4f %9.4f'
      % (r['pos'], r.metric[:30], r.op, r.partial_pos2, r.partial_median, r.balanced))
L('')

L('4. COMBINED PEAK CONSTRUCTIONS')
L('')
L('   %-5s %-26s %9s %9s %9s  %s' % ('pos', 'construction', 'peak2', 'median', 'balanced',
                                     'strongest positive target'))
for _, r in S[S.block == 'B3 combined peak'].iterrows():
    L('   %-5s %-26s %9.4f %9.4f %9.4f  %s %+.4f'
      % (r['pos'], r.metric[:26], r.partial_pos2, r.partial_median, r.balanced,
         str(r.partial_t1)[:24], r.partial_v1))
L('')

#  ---------------------------------------------------------------- HA8
L('5. HA8 -- seasons since the largest prior fee (the construction h07 could not read)')
L('')
ha8 = []
for pos in D.POS:
    path = os.path.join(D.ENR, 'data', 'destination_performance', '%s_multi.parquet' % pos)
    have = set(pq.ParquetFile(path).schema.names)
    cols = (['split', 'age_s1', 'mv_end_eur_s1', 'slot_s1', 'tm_prior_max_fee_date_s1']
            + list(D.targets(pos, 'multi')))
    cols = [c for c in cols if c in have]
    d = pq.read_table(path, columns=cols).to_pandas()
    d = d[d['split'] == 'development'].reset_index(drop=True)
    raw = d['tm_prior_max_fee_date_s1'].astype(str)
    yr = raw.str.extract(r'(\d{4})')[0]
    yr = pd.to_numeric(yr, errors='coerce').to_numpy(dtype=float)
    v = D.num(d['slot_s1']) - yr
    mv = np.log1p(np.where(D.num(d['mv_end_eur_s1']) > 0, D.num(d['mv_end_eur_s1']), np.nan))
    cov = float(np.isfinite(v).mean())
    prs, rhs = [], []
    for t in D.targets(pos, 'multi'):
        y = D.num(d[t])
        r, _ = D.spearman(v, y)
        p, _ = D.partial_rho(v, y, [D.num(d['age_s1']), mv])
        rhs.append((t[2:], r))
        prs.append((t[2:], p))
        ha8.append(dict(pos=pos, feature='HA8 seasons since the largest prior fee',
                        target=t[2:], rho=r, partial_rho=p, coverage=cov))
    pp = sorted([(p, t) for t, p in prs if np.isfinite(p) and p > 0], reverse=True)
    seen, top = set(), []
    for p, t in pp:
        if t not in seen:
            top.append((t, p))
            seen.add(t)
        if len(top) == 2:
            break
    allp = [p for _, p in prs if np.isfinite(p)]
    L('   %-5s coverage %.4f  peak2 %.4f  median %.4f  (%s)'
      % (pos, cov, np.mean([p for _, p in top]) if top else float('nan'),
         np.median(np.abs(allp)) if allp else float('nan'),
         '; '.join('%s %+.4f' % (t, p) for t, p in top) if top else 'no positive associations'))
    del d
pd.DataFrame(ha8).to_csv(D.out('h08_ha8.csv'), index=False, encoding='utf-8')
L('')

L('=' * 120)
L('h08 complete.')
L.save()
print('')
print('wrote out/h08_operators.csv, out/h08_summary.csv, out/h08_ha8.csv and _h08.log')
