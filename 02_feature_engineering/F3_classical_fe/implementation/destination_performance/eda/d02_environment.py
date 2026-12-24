# -*- coding: utf-8 -*-
"""
d02 -- what the change of competitive environment does to a metric.

The objective's backbone is same-metric persistence (d01). This script asks the next question:
once the source value of a metric is known, does the destination environment carry any further
information about its destination value, and in what form?

    1  does the destination environment add beyond the source value  (partial Spearman)
    2  the direction and size of the shift, by tier movement
    3  league-season norms -- are they estimable, and do they respect the cutoff
    4  the source and destination league-norm relationship
    5  the regression-to-the-environment effect, measured

Nothing is selected here. The statistics motivate construction; they are not a screen.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

L = D.Log('d02')
L('d02 -- the change of competitive environment')
L('=' * 108)
L('')

#  ---------------------------------------------------------------------------------------- 1
L('1. DOES THE DESTINATION ENVIRONMENT ADD BEYOND THE SOURCE VALUE?')
L('')
L('   For each (position, target): the plain Spearman of the destination descriptor with the')
L('   target, and the PARTIAL Spearman after rank-residualising on the source value of the same')
L('   metric. A destination descriptor that only restated the source value would partial to ~0.')
L('')
rows = []
for pos in D.POS:
    d = D.load(pos)
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        for desc in ('tier_d', 'club_tier_d', 'tier', 'club_tier'):
            if desc not in d.columns:
                continue
            z = D.num(d[desc])
            r, n = D.spearman(z, y)
            pr, pn = D.partial_rho(z, y, [x])
            rows.append(dict(pos=pos, target=base, descriptor=desc, rho=r, partial_rho=pr, n=pn))
    D.unload(pos)
E1 = pd.DataFrame(rows)
E1.to_csv(D.out('d02_descriptor_partials.csv'), index=False, encoding='utf-8')
piv = E1.pivot_table(index='descriptor', columns='pos',
                     values=['rho', 'partial_rho'], aggfunc=lambda s: np.nanmedian(np.abs(s)))
L('   median |rho| and median |partial rho| over each position\'s targets')
L(piv.to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   per target, the destination league tier (the single most important descriptor):')
sub = E1[E1.descriptor == 'tier_d']
for pos in D.POS:
    s = sub[sub['pos'] == pos].sort_values('partial_rho')
    L('   %s' % pos)
    L(s[['target', 'rho', 'partial_rho', 'n']].to_string(index=False,
                                                         float_format=lambda v: '%.4f' % v))
    L('')

#  ---------------------------------------------------------------------------------------- 2
L('2. THE SHIFT, BY TIER MOVEMENT')
L('')
L('   The ratio of the destination value to the source value, by direction of the league move.')
L('   Ratios are reported as the median over rows with a strictly positive source value, so a')
L('   zero source does not produce an undefined or infinite ratio.')
L('')
shift = []
for pos in D.POS:
    d = D.load(pos)
    ts, td = D.num(d['tier']), D.num(d['tier_d'])
    move = np.where(td < ts, 'up', np.where(td > ts, 'down', 'same'))
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        ok = np.isfinite(y) & np.isfinite(x) & (x > 0)
        for m in ('up', 'same', 'down'):
            sel = ok & (move == m)
            if sel.sum() < 50:
                continue
            shift.append(dict(pos=pos, target=base, move=m, n=int(sel.sum()),
                              median_ratio=float(np.median(y[sel] / x[sel])),
                              median_delta=float(np.median(y[sel] - x[sel]))))
    D.unload(pos)
SH = pd.DataFrame(shift)
SH.to_csv(D.out('d02_shift_by_move.csv'), index=False, encoding='utf-8')
pv = SH.pivot_table(index=['pos', 'target'], columns='move', values='median_ratio')
pv = pv[['up', 'same', 'down']]
pv['up_vs_down'] = pv['up'] / pv['down']
L(pv.to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   `up_vs_down` below 1 means the metric is SUPPRESSED by moving to a stronger league and')
L('   inflated by moving to a weaker one, relative to the player\'s own source value.')
L('   Across all %d (position, target) pairs: median %.4f, and %d of %d are below 1.'
  % (len(pv), pv.up_vs_down.median(), int((pv.up_vs_down < 1).sum()), len(pv)))
L('')

#  ---------------------------------------------------------------------------------------- 3
L('3. LEAGUE-SEASON NORMS -- ESTIMABLE, AND CUTOFF-RESPECTING?')
L('')
L('   A league norm must be built from seasons at or BEFORE the transfer cutoff, otherwise it')
L('   would carry information from the destination period itself. The source side of this very')
L('   dataset supplies such a panel: every row contributes its own source season, observed in')
L('   (comp_s, season_s) and dated before the cutoff by construction.')
L('')
norm = []
for pos in D.POS:
    d = D.load(pos)
    cs = d['comp_s'].astype(str) if 'comp_s' in d.columns else d['comp'].astype(str)
    cd = d['comp_d'].astype(str)
    ss = D.num(d['season_s']) if 'season_s' in d.columns else D.num(d['season'])
    sd = D.num(d['season_d'])
    comps_s, comps_d = set(cs.unique()), set(cd.unique())
    #  how often is the destination competition one the source panel has ever observed, and
    #  observed in a season strictly before the destination season?
    panel = pd.DataFrame({'comp': cs, 'season': ss}).dropna()
    first = panel.groupby('comp').season.min()
    seen = cd.isin(comps_s).to_numpy()
    earlier = np.array([bool(c in first.index and np.isfinite(s) and first[c] < s)
                        for c, s in zip(cd, sd)])
    norm.append(dict(pos=pos, rows=len(d),
                     n_comp_source=len(comps_s), n_comp_dest=len(comps_d),
                     dest_comp_in_source_panel=float(seen.mean()),
                     dest_comp_observed_earlier=float(earlier.mean()),
                     median_rows_per_comp_season=float(
                         panel.groupby(['comp', 'season']).size().median())))
    D.unload(pos)
NM = pd.DataFrame(norm)
NM.to_csv(D.out('d02_norm_feasibility.csv'), index=False, encoding='utf-8')
L(NM.to_string(index=False, float_format=lambda v: '%.4f' % v))
L('')
L('   NOTE the per-position panel is thin. A norm must therefore be POOLED ACROSS POSITIONS --')
L('   and the right panel for that is the full player-season table, not this transfer file.')
L('   Whether a league norm is worth building is tested in d03 against the tier descriptors,')
L('   which are already available and need no estimation.')
L('')

#  ---------------------------------------------------------------------------------------- 4
L('4. SOURCE AND DESTINATION ENVIRONMENT, RELATED')
L('')
rel = []
for pos in D.POS:
    d = D.load(pos)
    ts, td = D.num(d['tier']), D.num(d['tier_d'])
    cts, ctd = D.num(d['club_tier']), D.num(d['club_tier_d'])
    rel.append(dict(
        pos=pos,
        rho_tier=D.spearman(ts, td)[0], rho_club_tier=D.spearman(cts, ctd)[0],
        rho_tier_s_clubtier_s=D.spearman(ts, cts)[0],
        rho_tier_d_clubtier_d=D.spearman(td, ctd)[0],
        tier_change_sd=float(np.nanstd(td - ts)),
        club_tier_change_sd=float(np.nanstd(ctd - cts))))
    D.unload(pos)
RL = pd.DataFrame(rel)
RL.to_csv(D.out('d02_env_relation.csv'), index=False, encoding='utf-8')
L(RL.to_string(index=False, float_format=lambda v: '%.4f' % v))
L('')
L('   League tier is largely PRESERVED across a transfer (rho ~0.71-0.75): most moves are')
L('   within the same division level. Club tier is almost INDEPENDENT (rho ~-0.02 to 0.07):')
L('   the standing of the club a player joins is close to new information. The two descriptors')
L('   are therefore not substitutes, and within a tier they are nearly uncorrelated with each')
L('   other on the destination side as well.')
L('')

#  ---------------------------------------------------------------------------------------- 5
L('5. REGRESSION TOWARDS THE DESTINATION ENVIRONMENT')
L('')
L('   For each target, the source value is split into quintiles and the median destination')
L('   value reported per quintile, separately for upward and downward league moves. If the')
L('   destination environment pulls output towards its own level, the two curves separate at')
L('   the extremes rather than running parallel.')
L('')
reg = []
for pos in D.POS:
    d = D.load(pos)
    ts, td = D.num(d['tier']), D.num(d['tier_d'])
    move = np.where(td < ts, 'up', np.where(td > ts, 'down', 'same'))
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        ok = np.isfinite(y) & np.isfinite(x)
        if ok.sum() < 300:
            continue
        q = pd.qcut(pd.Series(x[ok]), 5, labels=False, duplicates='drop')
        fr = pd.DataFrame({'q': q, 'y': y[ok], 'x': x[ok], 'm': move[ok]})
        for m in ('up', 'down'):
            g = fr[fr.m == m]
            if len(g) < 100:
                continue
            for qq, h in g.groupby('q'):
                if len(h) < 20:
                    continue
                reg.append(dict(pos=pos, target=base, move=m, quintile=int(qq), n=len(h),
                                median_src=float(h.x.median()), median_dst=float(h.y.median()),
                                ratio=float(h.y.median() / h.x.median())
                                if h.x.median() > 0 else np.nan))
    D.unload(pos)
RG = pd.DataFrame(reg)
RG.to_csv(D.out('d02_regression_to_env.csv'), index=False, encoding='utf-8')
g = RG.pivot_table(index=['pos', 'quintile'], columns='move', values='ratio',
                   aggfunc='median')[['up', 'down']]
g['gap'] = g['down'] - g['up']
L('   median destination/source ratio by source quintile and move direction (pooled over')
L('   each position\'s targets)')
L(g.to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   A positive `gap` at every quintile means a downward move inflates the metric relative to')
L('   an upward move throughout the distribution; a gap that WIDENS with the quintile means the')
L('   effect is strongest for the highest performers, which is the signature of regression')
L('   towards the destination environment rather than a constant multiplicative shift.')
L('')

L('=' * 108)
L('d02 complete.')
L.save()
print('')
print('wrote out/d02_*.csv and _d02.log')
