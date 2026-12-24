# -*- coding: utf-8 -*-
"""
d03 -- reliability, metric structure, and whether a league norm beats the tier descriptors.

Three tests that decide which feature families are worth proposing.

    1  RELIABILITY       does the sample size behind a per-90 metric moderate its persistence?
    2  STRUCTURE         how the source metrics relate to each other, and to playing time
    3  LEAGUE NORM       does the source value expressed relative to its own league-season
                         peers, and rescaled to the destination league, carry more about the
                         destination value than the raw source value does?

The norm is built ONLY from seasons at or before the transfer cutoff, pooled across the four
positions, so it never sees the destination period.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

L = D.Log('d03')
L('d03 -- reliability, metric structure, and the league-norm test')
L('=' * 108)
L('')

#  ---------------------------------------------------------------------------------------- 1
L('1. RELIABILITY -- DOES PLAYING TIME MODERATE PERSISTENCE?')
L('')
L('   A per-90 rate computed from 400 minutes is a noisier estimate of a player\'s true rate')
L('   than the same rate from 3,000 minutes. If that matters, persistence should rise with')
L('   source minutes. Measured per target, within quartiles of source minutes.')
L('')
rows = []
for pos in D.POS:
    d = D.load(pos)
    mins = D.num(d['minutes'])
    qs = pd.qcut(pd.Series(mins), 4, labels=False, duplicates='drop')
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        for q in sorted(pd.Series(qs).dropna().unique()):
            sel = (qs == q).to_numpy()
            r, n = D.spearman(x[sel], y[sel])
            rows.append(dict(pos=pos, target=base, minutes_quartile=int(q), rho=r, n=n,
                             median_minutes=float(np.nanmedian(mins[sel]))))
    D.unload(pos)
RB = pd.DataFrame(rows)
RB.to_csv(D.out('d03_reliability.csv'), index=False, encoding='utf-8')
pv = RB.pivot_table(index='pos', columns='minutes_quartile', values='rho', aggfunc='median')
mm = RB.pivot_table(index='pos', columns='minutes_quartile', values='median_minutes',
                    aggfunc='median')
L('   median persistence by source-minutes quartile (Q0 fewest minutes)')
L(pv.to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   median source minutes in each quartile')
L(mm.to_string(float_format=lambda v: '%.0f' % v))
L('')
gain = (pv[pv.columns[-1]] - pv[pv.columns[0]])
L('   persistence gain from the lowest to the highest minutes quartile:')
for p in D.POS:
    L('      %-4s %+.4f  (%.4f -> %.4f)' % (p, gain[p], pv.loc[p, pv.columns[0]],
                                           pv.loc[p, pv.columns[-1]]))
L('')
per_t = RB.pivot_table(index=['pos', 'target'], columns='minutes_quartile', values='rho')
per_t['gain'] = per_t[per_t.columns[-1]] - per_t[per_t.columns[0]]
L('   the eight targets where playing time matters most, and the four where it matters least:')
L(per_t.sort_values('gain', ascending=False).head(8).to_string(
    float_format=lambda v: '%.4f' % v))
L('   ...')
L(per_t.sort_values('gain').head(4).to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   %d of %d (position, target) pairs show higher persistence in the top minutes quartile.'
  % (int((per_t.gain > 0).sum()), len(per_t)))
L('')

#  ---------------------------------------------------------------------------------------- 2
L('2. STRUCTURE OF THE SOURCE BLOCK')
L('')
L('   (a) playing time against the professional metrics')
pt = []
for pos in D.POS:
    d = D.load(pos)
    mins, mch = D.num(d['minutes']), D.num(d['matches'])
    per_match = np.where(mch > 0, mins / mch, np.nan)
    for m in D.metrics(pos):
        v = D.num(d[m])
        pt.append(dict(pos=pos, metric=m,
                       rho_minutes=D.spearman(mins, v)[0],
                       rho_min_per_match=D.spearman(per_match, v)[0]))
    D.unload(pos)
PT = pd.DataFrame(pt)
PT.to_csv(D.out('d03_playingtime.csv'), index=False, encoding='utf-8')
L(PT.groupby('pos')[['rho_minutes', 'rho_min_per_match']].agg(
    lambda s: np.nanmedian(np.abs(s))).to_string(float_format=lambda v: '%.4f' % v))
L('   (median |rho| over each position\'s professional metrics)')
L('')
L('   `minutes per match` separates a regular starter from a rotation player at equal total')
L('   minutes, and is not itself a candidate input -- `minutes` and `matches` are.')
L('')

L('   (b) how redundant is the source metric block?')
for pos in D.POS:
    d = D.load(pos)
    mt = D.metrics(pos)
    X = d[mt].apply(pd.to_numeric, errors='coerce')
    C = X.corr(method='pearson').abs()
    np.fill_diagonal(C.values, np.nan)
    hi = (C >= 0.90).sum().sum() / 2
    L('      %-4s %3d metrics | pairs with |Pearson r| >= 0.90: %3d | >= 0.80: %3d | '
      'median |r| %.4f'
      % (pos, len(mt), int(hi), int((C >= 0.80).sum().sum() / 2),
         float(np.nanmedian(C.values))))
    D.unload(pos)
L('')
L('   The source block is already highly collinear. This is an argument AGAINST adding')
L('   further within-source transformations of the same metrics, and FOR features that')
L('   introduce information the block does not contain -- the environment change.')
L('')

#  ---------------------------------------------------------------------------------------- 3
L('3. THE LEAGUE-NORM TEST')
L('')
L('   Construction, for a target metric M:')
L('      norm(c, s)     = the median of M over all observed SOURCE seasons in competition c,')
L('                       season s, pooled across the four positions')
L('      rel_src        = M_source / norm(comp_s, season_s)')
L('      norm_d_prior   = norm(comp_d, s*) where s* is the latest season of comp_d STRICTLY')
L('                       BEFORE season_d -- so the destination norm is known at the cutoff')
L('      transplanted   = rel_src * norm_d_prior')
L('')
L('   Each is compared against the raw source value on Spearman with the destination value.')
L('')

#  pooled source-side panel for every metric that is a target base somewhere
need = {}
for pos in D.POS:
    for t, base in D.pairs(pos):
        need.setdefault(base, set()).add(pos)

panel = []
for pos in D.POS:
    d = D.load(pos)
    cs = d['comp_s'].astype(str) if 'comp_s' in d.columns else d['comp'].astype(str)
    ss = D.num(d['season_s']) if 'season_s' in d.columns else D.num(d['season'])
    fr = pd.DataFrame({'comp': cs, 'season': ss})
    for base in need:
        fr[base] = D.num(d[base]) if base in d.columns else np.nan
    panel.append(fr)
    D.unload(pos)
PAN = pd.concat(panel, ignore_index=True)
NORM = PAN.groupby(['comp', 'season']).agg(
    {**{b: 'median' for b in need}, 'comp': 'size'}).rename(columns={'comp': 'n'})
L('   pooled norm panel: %d competition-seasons, median %.0f source observations each'
  % (len(NORM), NORM.n.median()))
L('   competition-seasons with at least 10 observations: %d (%.1f%%)'
  % (int((NORM.n >= 10).sum()), 100.0 * (NORM.n >= 10).mean()))
L('')

MIN_NORM = 10
res = []
for pos in D.POS:
    d = D.load(pos)
    cs = (d['comp_s'] if 'comp_s' in d.columns else d['comp']).astype(str).to_numpy()
    ss = D.num(d['season_s']) if 'season_s' in d.columns else D.num(d['season'])
    cd = d['comp_d'].astype(str).to_numpy()
    sd = D.num(d['season_d'])
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        col = NORM[base]
        cnt = NORM.n
        ns = np.array([col.get((c, s), np.nan)
                       if cnt.get((c, s), 0) >= MIN_NORM else np.nan
                       for c, s in zip(cs, ss)], float)
        #  the destination norm from the latest season of comp_d STRICTLY BEFORE season_d
        nd = np.full(len(d), np.nan)
        by_comp = {}
        for (c, s), v in col.items():
            if np.isfinite(v) and cnt.get((c, s), 0) >= MIN_NORM:
                by_comp.setdefault(c, []).append((s, v))
        for i, (c, s) in enumerate(zip(cd, sd)):
            lst = by_comp.get(c)
            if not lst or not np.isfinite(s):
                continue
            prior = [vv for ssn, vv in lst if ssn < s]
            if prior:
                nd[i] = prior[-1] if len(prior) == 1 else [vv for ssn, vv in
                                                           sorted(lst) if ssn < s][-1]
        with np.errstate(invalid='ignore', divide='ignore'):
            rel = np.where(np.isfinite(ns) & (ns > 0), x / ns, np.nan)
            trans = rel * nd
        r_raw = D.spearman(x, y)
        r_rel = D.spearman(rel, y)
        r_tra = D.spearman(trans, y)
        r_nd = D.spearman(nd, y)
        #  on the SAME rows, so the comparison is not a coverage artefact
        common = np.isfinite(x) & np.isfinite(y) & np.isfinite(trans)
        res.append(dict(
            pos=pos, target=base,
            rho_raw=r_raw[0], rho_rel=r_rel[0], rho_transplanted=r_tra[0], rho_dest_norm=r_nd[0],
            rho_raw_common=D.spearman(np.where(common, x, np.nan), y)[0],
            rho_trans_common=D.spearman(np.where(common, trans, np.nan), y)[0],
            n_common=int(common.sum()), coverage=float(common.mean())))
    D.unload(pos)
NR = pd.DataFrame(res)
NR['gain'] = NR.rho_trans_common - NR.rho_raw_common
NR.to_csv(D.out('d03_league_norm.csv'), index=False, encoding='utf-8')
L('   per (position, target), compared ON COMMON ROWS')
L(NR[['pos', 'target', 'rho_raw_common', 'rho_trans_common', 'gain', 'rho_dest_norm',
      'coverage']].to_string(index=False, float_format=lambda v: '%.4f' % v))
L('')
L('   the transplanted construction beats the raw source value on %d of %d pairs; median gain '
  '%+.4f' % (int((NR.gain > 0).sum()), len(NR), NR.gain.median()))
L('   norm coverage: median %.4f of rows (a destination competition with no prior season of at '
  'least %d observations yields no value)' % (NR.coverage.median(), MIN_NORM))
L('')
L('   the destination norm ALONE against the target: median |rho| %.4f -- it is informative in'
  % np.nanmedian(np.abs(NR.rho_dest_norm)))
L('   its own right, which the tier descriptors in d02 were not to anything like this degree.')
L('')

L('=' * 108)
L('d03 complete.')
L.save()
print('')
print('wrote out/d03_*.csv and _d03.log')
