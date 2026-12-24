# -*- coding: utf-8 -*-
"""
m02 -- the three targets: distribution, shape, and their relationship to each other and to the
current season-end valuation that is their own baseline.

This is the first thing a market-value study has to get right, because the target is a LOG RATIO
whose denominator is itself a candidate input.  Development rows only.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

L = M.Log('_m02.log')
L.head('m02  --  THE TARGETS')

# ---------------------------------------------------------------------------------------------
L.sec('0  STRUCTURE OF THE SINGLE-SEASON POPULATION')
# ---------------------------------------------------------------------------------------------
for pos in M.POS:
    d = M.load(pos, 'single')
    L('  %-4s rows %6d · distinct players %6d · rows per player %.3f · depth values %s'
      % (pos, len(d), d.pid.nunique(), len(d) / float(d.pid.nunique()),
         sorted(d.depth.unique()) if 'depth' in d.columns else 'n/a'))
L('')
L('  The single-season setting is the DEPTH-1 stratum: one observed season per player, so each')
L('  row is a distinct player and the repeated-player clustering of the multi-season setting')
L('  does not arise here.')

# ---------------------------------------------------------------------------------------------
L.sec('1  DISTRIBUTION OF EACH TARGET')
# ---------------------------------------------------------------------------------------------
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for h in M.HORIZONS:
        m = M.target_mask(d, h)
        y = d.loc[m, 'y_%d' % h].to_numpy(float)
        s = M.describe(y)
        s.update(pos=pos, horizon=h)
        s['share_exactly_zero'] = float((y == 0).mean())
        s['share_negative'] = float((y < 0).mean())
        s['share_positive'] = float((y > 0).mean())
        s['mad'] = float(np.median(np.abs(y - np.median(y))))
        s['iqr'] = float(np.quantile(y, 0.75) - np.quantile(y, 0.25))
        rows.append(s)
D = pd.DataFrame(rows)[['pos', 'horizon', 'n', 'mean', 'median', 'sd', 'iqr', 'mad', 'skew',
                        'p01', 'p25', 'p75', 'p99', 'share_exactly_zero', 'share_negative',
                        'share_positive']]
M.out('m02_distribution.csv', D)
L(D.round(4).to_string(index=False))

L('')
L('  Read that table from the centre outwards. The MEDIAN of y_1 is exactly 0.000 in every')
L('  position: the modal outcome at one year is that the valuation does not move at all.')
for pos in M.POS:
    r = D[(D.pos == pos)]
    L('    %-4s exactly zero: +1y %.3f · +2y %.3f · +3y %.3f'
      % (pos, r[r.horizon == 1].share_exactly_zero.iloc[0],
         r[r.horizon == 2].share_exactly_zero.iloc[0],
         r[r.horizon == 3].share_exactly_zero.iloc[0]))

# ---------------------------------------------------------------------------------------------
L.sec('2  HOW THE HORIZONS DIFFER')
# ---------------------------------------------------------------------------------------------
L('  Dispersion grows with the horizon while the centre barely moves, so the three horizons')
L('  are not three difficulties of one problem -- they are three different signal-to-noise')
L('  regimes over the same inputs.')
L('')
grow = []
for pos in M.POS:
    r = D[D.pos == pos].set_index('horizon')
    grow.append(dict(pos=pos,
                     sd_1=r.sd[1], sd_2=r.sd[2], sd_3=r.sd[3],
                     sd_ratio_3_1=r.sd[3] / r.sd[1],
                     iqr_1=r.iqr[1], iqr_3=r.iqr[3],
                     mean_1=r['mean'][1], mean_3=r['mean'][3]))
G = pd.DataFrame(grow)
M.out('m02_horizon_growth.csv', G)
L(G.round(4).to_string(index=False))

L('')
L('  Agreement between horizons, on rows carrying both:')
pairs = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for a, b in [(1, 2), (2, 3), (1, 3)]:
        m = M.target_mask(d, a) & M.target_mask(d, b)
        x = d.loc[m, 'y_%d' % a].to_numpy(float)
        y = d.loc[m, 'y_%d' % b].to_numpy(float)
        pairs.append(dict(pos=pos, pair='+%dy vs +%dy' % (a, b), n=int(m.sum()),
                          pearson=M.pearson(x, y), spearman=M.spearman(x, y),
                          same_sign=float(np.mean(np.sign(x) == np.sign(y)))))
PR = pd.DataFrame(pairs)
M.out('m02_horizon_agreement.csv', PR)
L(PR.round(4).to_string(index=False))

L('')
L('  Decomposition y_2 = y_1 + (y_2 - y_1): how much of the +2y movement is new?')
for pos in M.POS:
    d = M.load(pos, 'single')
    m = M.target_mask(d, 1) & M.target_mask(d, 2)
    y1 = d.loc[m, 'y_1'].to_numpy(float)
    y2 = d.loc[m, 'y_2'].to_numpy(float)
    inc = y2 - y1
    L('    %-4s var(y_1) %.4f · var(increment) %.4f · cov share of var(y_2) %.3f · corr %.4f'
      % (pos, y1.var(), inc.var(),
         (2 * np.cov(y1, inc)[0, 1]) / y2.var(), M.pearson(y1, inc)))

# ---------------------------------------------------------------------------------------------
L.sec('3  THE TARGET AGAINST ITS OWN BASELINE -- mean reversion')
# ---------------------------------------------------------------------------------------------
L('  y_H = log(MV[Y+H]) - log(MV_end[Y]), and MV_end is the candidate input')
L('  `mv_season_end_eur`.  A negative association between y_H and log(MV_end) is mean')
L('  reversion; it is also the single largest structural relationship in this objective.')
L('')
rev = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for h in M.HORIZONS:
        m = M.target_mask(d, h) & (d.mv_season_end_eur > 0)
        lv = np.log(d.loc[m, 'mv_season_end_eur'].to_numpy(float))
        y = d.loc[m, 'y_%d' % h].to_numpy(float)
        rev.append(dict(pos=pos, horizon=h, n=int(m.sum()),
                        pearson=M.pearson(lv, y), spearman=M.spearman(lv, y),
                        curvature=M.curvature(lv, y)))
RV = pd.DataFrame(rev)
M.out('m02_mean_reversion.csv', RV)
L(RV.round(4).to_string(index=False))

L('')
L('  Profile of y_1 across deciles of the season-end valuation (MID):')
d = M.load('MID', 'single')
m = M.target_mask(d, 1) & (d.mv_season_end_eur > 0)
prof = M.binned(np.log(d.loc[m, 'mv_season_end_eur'].to_numpy(float)),
                d.loc[m, 'y_1'].to_numpy(float), q=10)
if prof is not None:
    for xm, ym, nn in zip(*prof):
        L('    log MV %.2f (EUR %9.0f)   mean y_1 %+.4f   n %5d'
          % (xm, np.exp(xm), ym, nn))

# ---------------------------------------------------------------------------------------------
L.sec('4  TIME VARIATION -- the target is not stationary across anchor seasons')
# ---------------------------------------------------------------------------------------------
sea = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for s in sorted(d.season.unique()):
        for h in M.HORIZONS:
            m = M.target_mask(d, h) & (d.season == s)
            if m.sum() < 30:
                continue
            y = d.loc[m, 'y_%d' % h].to_numpy(float)
            sea.append(dict(pos=pos, season=int(s), horizon=h, n=int(m.sum()),
                            mean=float(y.mean()), median=float(np.median(y)),
                            sd=float(y.std(ddof=1))))
S = pd.DataFrame(sea)
M.out('m02_by_season.csv', S)
piv = S[S.horizon == 1].pivot_table(index='season', columns='pos', values='mean')
L('  Mean y_1 by anchor season and position:')
L(piv.round(4).to_string())
L('')
L('  Spread of the per-season mean (y_1): %s'
  % ' · '.join('%s %.4f' % (p, piv[p].max() - piv[p].min()) for p in piv.columns))
L('  The anchor season therefore acts as a common shock. It is NOT a candidate input and must')
L('  not become one through the back door; what this measures is a limitation to record, not a')
L('  feature to build.')

# ---------------------------------------------------------------------------------------------
L.sec('5  THE TARGET BY AGE BAND -- the strongest single description in the objective')
# ---------------------------------------------------------------------------------------------
bands = [(0, 19), (20, 21), (22, 23), (24, 25), (26, 27), (28, 29), (30, 31), (32, 99)]
ab = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for lo, hi in bands:
        for h in M.HORIZONS:
            m = M.target_mask(d, h) & d.age.between(lo, hi)
            if m.sum() < 30:
                continue
            y = d.loc[m, 'y_%d' % h].to_numpy(float)
            ab.append(dict(pos=pos, band='%d-%d' % (lo, hi), horizon=h, n=int(m.sum()),
                           mean=float(y.mean()), median=float(np.median(y)),
                           sd=float(y.std(ddof=1)), share_negative=float((y < 0).mean())))
A = pd.DataFrame(ab)
M.out('m02_by_age.csv', A)
for h in M.HORIZONS:
    L('  mean y_%d by age band:' % h)
    L(A[A.horizon == h].pivot_table(index='band', columns='pos', values='mean')
      .round(4).to_string())
    L('')

# ---------------------------------------------------------------------------------------------
L.sec('6  WHAT A NAIVE RULE ACHIEVES -- the reference every feature is implicitly measured against')
# ---------------------------------------------------------------------------------------------
L('  Predicting "no change" (y_H = 0) is the null forecast. Reported as a description of the')
L('  target, NOT as a model: no parameter is fitted and nothing is evaluated out of sample.')
L('')
nv = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for h in M.HORIZONS:
        m = M.target_mask(d, h)
        y = d.loc[m, 'y_%d' % h].to_numpy(float)
        nv.append(dict(pos=pos, horizon=h, n=len(y),
                       mean_abs_log=float(np.mean(np.abs(y))),
                       median_abs_log=float(np.median(np.abs(y))),
                       median_abs_pct=float(np.median(np.abs(np.expm1(y)))) * 100,
                       rmse_log=float(np.sqrt(np.mean(y ** 2))),
                       var=float(y.var())))
NV = pd.DataFrame(nv)
M.out('m02_naive.csv', NV)
L(NV.round(4).to_string(index=False))

L('')
L('=' * 104)
L('   m02 complete')
L('=' * 104)
L.save()
