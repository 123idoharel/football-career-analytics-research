# -*- coding: utf-8 -*-
"""
h01 -- the historical extension: measurement pass.

The multi-season frames carry each observed season in a reverse-chronological slot: `_s1` is the
CUTOFF season and `_sN` goes back in time, with `depth` giving how many slots are populated
(2 to 5).  The single-season representation is the `_s1` column set, so the historical layer adds
nothing about the cutoff season itself -- only about the trajectory that led to it.

The market-value objective's approved historical representation supplies the operator set, which
is adopted unchanged so that the three objectives stay comparable:

    vs_prev         v_cutoff - v_previous
    vs_mean_prior   v_cutoff - mean(prior observed seasons)
    vs_peak         v_cutoff - max(all observed seasons), bounded above at zero
    slope           OLS slope of v on the observed-season index (chronological)

The adaptation to THIS objective is which source metrics the operators are applied to.  Because
every target is the destination value of a same-named source metric, the professionally sharp
question is whether a player's trajectory IN THAT METRIC predicts his destination value of it
beyond his cutoff-season value.  Block B therefore runs the operators over the TARGET METRICS --
6 for goalkeepers, 10 for each outfield position -- and not over the full 71-metric block.

Every partial correlation controls the cutoff-season value of the same metric, exactly as in the
single-season stage.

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
OPS = ['vs_prev', 'vs_mean_prior', 'vs_peak', 'slope']

L = D.Log('h01')
L('h01 -- historical extension: measurement')
L('=' * 120)
L('')


def slots(name):
    return ['%s_s%d' % (name, i) for i in range(1, MAXD + 1)]


def load_multi(pos, extra):
    """Development rows and only the columns needed, read column-wise."""
    path = os.path.join(D.ENR, 'data', 'destination_performance', '%s_multi.parquet' % pos)
    have = set(pq.ParquetFile(path).schema.names)
    tgt = list(D.targets(pos, 'multi'))
    want = ['split', 'depth', 'pid'] + tgt + slots('slot')
    for nm in extra:
        want += [c for c in slots(nm) if c in have]
    want = [c for c in dict.fromkeys(want) if c in have]
    d = pq.read_table(path, columns=want).to_pandas()
    return d[d['split'] == 'development'].reset_index(drop=True)


def matrix(d, name):
    """(n, MAXD) array of the metric by slot; column 0 is the cutoff season."""
    out = np.full((len(d), MAXD), np.nan)
    for i, c in enumerate(slots(name)):
        if c in d.columns:
            out[:, i] = D.num(d[c])
    return out


def operators(V):
    """The four operators. V column 0 is the cutoff; later columns go back in time."""
    cut = V[:, 0]
    with np.errstate(invalid='ignore'):
        prev = V[:, 1]
        prior = V[:, 1:]
        n_prior = np.isfinite(prior).sum(axis=1)
        pm = np.where(n_prior > 0, np.nanmean(np.where(np.isfinite(prior), prior, np.nan),
                                              axis=1), np.nan)
        allfin = np.isfinite(V).sum(axis=1)
        pk = np.where(allfin > 0, np.nanmax(np.where(np.isfinite(V), V, -np.inf), axis=1), np.nan)
        pk = np.where(np.isfinite(pk), pk, np.nan)
        #  OLS slope on the chronological observed-season index.  Slot order is reversed, so the
        #  chronological index of slot j (0-based) in a window of k observed seasons is k-1-j.
        slope = np.full(len(V), np.nan)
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
                slope[i] = ((x - xm) * (y - ym)).sum() / den
        return {'vs_prev': cut - prev,
                'vs_mean_prior': cut - pm,
                'vs_peak': np.minimum(cut - pk, 0.0),
                'slope': slope}


def seasons_since_peak(V):
    out = np.full(len(V), np.nan)
    for i in range(len(V)):
        m = np.isfinite(V[i])
        if not m.any():
            continue
        idx = np.flatnonzero(m)
        j = idx[np.argmax(V[i][idx])]
        out[i] = float(j)           # 0 = the cutoff season is the peak
    return out


rows = []


def record(pos, block, feature, v, d, control=None):
    """Signed direct and partial Spearman against every target of the position."""
    cov = float(np.isfinite(v).mean())
    for t, base in D.pairs(pos, 'multi') if False else [(t, t[2:]) for t in D.targets(pos, 'multi')]:
        y = D.num(d[t])
        ctl = control if control is not None else base + '_s1'
        x = D.num(d[ctl]) if ctl in d.columns else None
        r, n = D.spearman(v, y)
        if x is None:
            pr, pn = np.nan, n
        else:
            pr, pn = D.partial_rho(v, y, [x])
        rows.append(dict(pos=pos, block=block, feature=feature, target=base,
                         rho=r, partial_rho=pr, n=pn, coverage=cov))


for pos in D.POS:
    tmetrics = [t[2:] for t in D.targets(pos, 'multi')]
    extra = ['mv_end_eur', 'tier', 'club_tier', 'minutes', 'matches', 'age', 'n_comps',
             'club_key'] + tmetrics
    d = load_multi(pos, extra)
    L('%-4s %6d development rows, depth %s'
      % (pos, len(d), d.depth.value_counts().sort_index().to_dict()))

    #  ---- block A: economic development --------------------------------------------------
    MV = np.log1p(np.where(matrix(d, 'mv_end_eur') > 0, matrix(d, 'mv_end_eur'), np.nan))
    o = operators(MV)
    record(pos, 'A economic', 'HA1 valuation vs own peak', o['vs_peak'], d,
           control='mv_end_eur_s1')
    record(pos, 'A economic', 'HA3 valuation trajectory', o['slope'], d, control='mv_end_eur_s1')
    record(pos, 'A economic', 'HA4 seasons since valuation peak', seasons_since_peak(MV), d,
           control='mv_end_eur_s1')
    record(pos, 'A economic', 'HA5 valuation vs prior mean', o['vs_mean_prior'], d,
           control='mv_end_eur_s1')

    #  ---- block B: professional development ----------------------------------------------
    for m in tmetrics:
        V = matrix(d, m)
        if not np.isfinite(V).any():
            continue
        o = operators(V)
        for op in OPS:
            record(pos, 'B professional', '%s | %s' % (m, op), o[op], d)

    #  ---- block C: league-level development -----------------------------------------------
    TV = matrix(d, 'tier')
    o = operators(TV)
    for op in OPS:
        record(pos, 'C league level', 'tier | %s' % op, o[op], d, control='tier_s1')
    CV = matrix(d, 'club_tier')
    o = operators(CV)
    for op in ('vs_prev', 'vs_mean_prior', 'slope'):
        record(pos, 'C league level', 'club_tier | %s' % op, o[op], d, control='club_tier_s1')

    #  ---- block D: playing-time development ------------------------------------------------
    PV = matrix(d, 'minutes')
    o = operators(PV)
    for op in OPS:
        record(pos, 'D playing time', 'minutes | %s' % op, o[op], d, control='minutes_s1')
    MM = matrix(d, 'minutes')
    MT = matrix(d, 'matches')
    with np.errstate(invalid='ignore', divide='ignore'):
        MPM = np.where(MT > 0, MM / MT, np.nan)
    o = operators(MPM)
    for op in ('vs_prev', 'vs_mean_prior', 'slope'):
        record(pos, 'D playing time', 'minutes per match | %s' % op, o[op], d,
               control='minutes_s1')

    #  ---- block E: additional history -------------------------------------------------------
    record(pos, 'E other', 'observed seasons in the window', D.num(d['depth']), d,
           control='minutes_s1')
    ck = [c for c in slots('club_key') if c in d.columns]
    if ck:
        arr = d[ck].astype(str).to_numpy()
        nclub = np.array([len({x for x in row if x not in ('nan', 'None', '<NA>', '')})
                          for row in arr], float)
        record(pos, 'E other', 'distinct clubs in the window', nclub, d, control='minutes_s1')
    AV = matrix(d, 'age')
    record(pos, 'E other', 'age at the first observed season',
           np.where(np.isfinite(AV).any(axis=1),
                    AV[np.arange(len(AV)), np.nanargmax(np.where(np.isfinite(AV),
                                                                 np.arange(MAXD), -1), axis=1)],
                    np.nan), d, control='age_s1')
    NC = matrix(d, 'n_comps')
    o = operators(NC)
    record(pos, 'E other', 'competitions per season | vs_mean_prior', o['vs_mean_prior'], d,
           control='n_comps_s1')
    del d

H = pd.DataFrame(rows)
H.to_csv(D.out('h01_historical.csv'), index=False, encoding='utf-8')


def summarise(g):
    out = {'n_targets': len(g), 'coverage': g.coverage.iloc[0]}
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
        out['%s_mean' % tag] = float(v[col].abs().mean()) if len(v) else np.nan
        neg = v[v[col] < 0].nsmallest(1, col)
        out['%s_neg_t' % tag] = neg.iloc[0]['target'] if len(neg) else ''
        out['%s_neg_v' % tag] = float(neg.iloc[0][col]) if len(neg) else np.nan
    return pd.Series(out)


S = H.groupby(['pos', 'block', 'feature']).apply(summarise).reset_index()
S['balanced'] = (S.partial_pos2 + S.partial_median) / 2.0
S.to_csv(D.out('h01_summary.csv'), index=False, encoding='utf-8')

L('')
L('%d (position, feature) profiles over %d features and %d measurements'
  % (len(S), S.feature.nunique(), len(H)))
L('')

L('1. BLOCK SUMMARY -- median over the features of each block')
L('')
L('   %-18s %-5s %7s %9s %9s %9s %8s' % ('block', 'pos', 'feats', 'peak2', 'median', 'balanced',
                                        'cover'))
for blk in sorted(S.block.unique()):
    for pos in D.POS:
        s = S[(S.block == blk) & (S['pos'] == pos)]
        if not len(s):
            continue
        L('   %-18s %-5s %7d %9.4f %9.4f %9.4f %8.4f'
          % (blk, pos, len(s), s.partial_pos2.median(), s.partial_median.median(),
             s.balanced.median(), s.coverage.median()))
L('')

L('2. BLOCK B -- by operator, median over the target metrics')
L('')
L('   %-5s %-16s %7s %9s %9s %9s' % ('pos', 'operator', 'feats', 'peak2', 'median', 'balanced'))
B = S[S.block == 'B professional'].copy()
B['op'] = B.feature.str.split(' | ', regex=False).str[-1]
for pos in D.POS:
    for op in OPS:
        s = B[(B['pos'] == pos) & (B.op == op)]
        if not len(s):
            continue
        L('   %-5s %-16s %7d %9.4f %9.4f %9.4f'
          % (pos, op, len(s), s.partial_pos2.median(), s.partial_median.median(),
             s.balanced.median()))
L('')

L('3. BLOCK B -- does a metric\'s own trajectory predict its own destination value?')
L('')
L('   The professionally sharp question. Partial controls the cutoff-season value of the')
L('   same metric, so a non-zero value is trajectory information the single-season vector')
L('   does not already carry.')
L('')
own = H[H.block == 'B professional'].copy()
own['metric'] = own.feature.str.split(' | ', regex=False).str[0]
own['op'] = own.feature.str.split(' | ', regex=False).str[-1]
own = own[own.metric == own.target]
L('   %-5s %-30s %-15s %9s %9s' % ('pos', 'metric', 'operator', 'rho', 'partial'))
for pos in D.POS:
    s = own[own['pos'] == pos].reindex(
        own[own['pos'] == pos].partial_rho.abs().sort_values(ascending=False).index).head(6)
    for _, r in s.iterrows():
        L('   %-5s %-30s %-15s %+9.4f %+9.4f'
          % (pos, r.metric[:30], r.op, r.rho, r.partial_rho))
L('')
L('   median |partial| of a metric trajectory on its own target: %.4f'
  % own.partial_rho.abs().median())
L('   per operator: %s'
  % ', '.join('%s %.4f' % (op, own[own.op == op].partial_rho.abs().median()) for op in OPS))
L('')

L('4. THE STRONGEST FEATURES OVERALL, by balanced summary')
L('')
L('   %-18s %-5s %-34s %9s %9s %9s' % ('block', 'pos', 'feature', 'peak2', 'median', 'balanced'))
for _, r in S.nlargest(22, 'balanced').iterrows():
    L('   %-18s %-5s %-34s %9.4f %9.4f %9.4f'
      % (r.block, r['pos'], r.feature[:34], r.partial_pos2, r.partial_median, r.balanced))
L('')

L('=' * 120)
L('h01 complete.')
L.save()
print('')
print('wrote out/h01_historical.csv, out/h01_summary.csv and _h01.log')
