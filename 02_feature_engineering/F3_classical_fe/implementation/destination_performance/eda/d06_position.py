# -*- coding: utf-8 -*-
"""
d06 -- cross-metric substitution and the position-specific constructions.

d01 established that every target has a source-side metric of the same name, and that this
same-metric persistence is the dominant relationship. This script asks whether, for particular
targets, a DIFFERENT source metric is a better predictor than the same-named one -- which is the
only honest basis for proposing a position-specific feature.

Three professionally motivated claims are tested:

    FWD  an expected-output metric is a more reliable estimate of a player's finishing volume
         than his realised output, because realised goals carry conversion variance.  Does source
         `xG per 90` predict destination `Goals per 90` better than source `Goals per 90` does?

    FWD  finishing overperformance (`Goals per 90` - `xG per 90`) is widely held not to persist.
         Does it?

    GK   `Conceded goals per 90` is a team outcome, not a keeper skill (d01: persistence 0.145;
         d03: persistence FALLS with more minutes).  Shot-stopping skill is isolated by
         `Prevented goals per 90` and exposure by `xG against per 90`.  Do those predict the
         destination conceding rate better than the conceded rate itself?

    OUTFIELD  duel and defensive-action composites, as workload measures that individual duel
         families do not capture on their own.  The defensive composite turns out NOT to be an
         outfield-wide construction: `Interceptions per 90`, `Sliding tackles per 90` and
         `Shots blocked per 90` are not in the approved FWD metric set at all, so it is available
         for DEF and MID only.  That is where the position boundary actually falls, and it is
         read off the approved metric sets rather than assumed.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

L = D.Log('d06')
L('d06 -- cross-metric substitution and position-specific constructions')
L('=' * 104)
L('')


def comp(pos, target, candidates, controls=None):
    """Compare candidate source predictors of one target, on common rows."""
    d = D.load(pos)
    y = D.num(d[target])
    base = target[2:]
    out = []
    vals = {}
    for nm, expr in candidates.items():
        vals[nm] = expr(d)
    ok = np.isfinite(y)
    for v in vals.values():
        ok &= np.isfinite(v)
    for nm, v in vals.items():
        r, n = D.spearman(np.where(ok, v, np.nan), y)
        pr = np.nan
        if controls:
            Z = [controls(d)]
            pr = D.partial_rho(np.where(ok, v, np.nan), y, Z)[0]
        out.append(dict(pos=pos, target=base, predictor=nm, rho=r,
                        partial_rho=pr, n=int(ok.sum())))
    D.unload(pos)
    return out


rows = []

#  ---------------------------------------------------------------------------------------- 1
L('1. FWD -- EXPECTED VERSUS REALISED OUTPUT')
L('')
L('   Compared on COMMON rows, so the ranking is not a coverage artefact.')
L('')
for tgt in ('y_Goals per 90', 'y_xG per 90'):
    rows += comp('FWD', tgt, {
        'source Goals per 90': lambda d: D.num(d['Goals per 90']),
        'source xG per 90': lambda d: D.num(d['xG per 90']),
        'source Non-penalty goals per 90': lambda d: D.num(d['Non-penalty goals per 90']),
        'source Shots per 90': lambda d: D.num(d['Shots per 90']),
        'source Goal conversion, %': lambda d: D.num(d['Goal conversion, %']),
        'overperformance (Goals - xG)': lambda d: (D.num(d['Goals per 90'])
                                                   - D.num(d['xG per 90'])),
    })
F = pd.DataFrame(rows)
for tgt in ('Goals per 90', 'xG per 90'):
    s = F[(F['pos'] == 'FWD') & (F.target == tgt)].sort_values('rho', ascending=False)
    L('   destination `%s`' % tgt)
    L(s[['predictor', 'rho', 'n']].to_string(index=False, float_format=lambda v: '%.4f' % v))
    L('')

#  does overperformance persist?
d = D.load('FWD')
op_s = D.num(d['Goals per 90']) - D.num(d['xG per 90'])
op_d = D.num(d['y_Goals per 90']) - D.num(d['y_xG per 90'])
r_op, n_op = D.spearman(op_s, op_d)
r_g, _ = D.spearman(D.num(d['Goals per 90']), D.num(d['y_Goals per 90']))
r_x, _ = D.spearman(D.num(d['xG per 90']), D.num(d['y_xG per 90']))
L('   PERSISTENCE of each quantity across the transfer:')
L('      Goals per 90              %.4f' % r_g)
L('      xG per 90                 %.4f' % r_x)
L('      overperformance Goals-xG  %.4f   on %d rows' % (r_op, n_op))
L('')
L('   Finishing overperformance barely persists, while the expected-output metric persists')
L('   far better than the realised one. The professional reading is standard: conversion')
L('   variance does not travel with the player, chance creation does.')
D.unload('FWD')
L('')

#  ---------------------------------------------------------------------------------------- 2
L('2. GK -- TEAM OUTCOME VERSUS KEEPER SKILL')
L('')
grows = []
for tgt in ('y_Conceded goals per 90', 'y_Shots against per 90'):
    grows += comp('GK', tgt, {
        'source Conceded goals per 90': lambda d: D.num(d['Conceded goals per 90']),
        'source xG against per 90': lambda d: D.num(d['xG against per 90']),
        'source Shots against per 90': lambda d: D.num(d['Shots against per 90']),
        'source Prevented goals per 90': lambda d: D.num(d['Prevented goals per 90']),
        'source Save rate, %': lambda d: D.num(d['Save rate, %']),
        'source clean_sheet_rate': lambda d: D.num(d['clean_sheet_rate']),
        'destination club tier': lambda d: D.num(d['club_tier_d']),
    })
G = pd.DataFrame(grows)
for tgt in ('Conceded goals per 90', 'Shots against per 90'):
    s = G[G.target == tgt].copy()
    s['a'] = s.rho.abs()
    s = s.sort_values('a', ascending=False)
    L('   destination `%s`' % tgt)
    L(s[['predictor', 'rho', 'n']].to_string(index=False, float_format=lambda v: '%.4f' % v))
    L('')
rows += grows

#  the normalised skill construction
d = D.load('GK')
prev, xga = D.num(d['Prevented goals per 90']), D.num(d['xG against per 90'])
with np.errstate(invalid='ignore', divide='ignore'):
    skill = np.where(xga > 0, prev / xga, np.nan)
y = D.num(d['y_Conceded goals per 90'])
L('   normalised shot-stopping  = Prevented goals per 90 / xG against per 90')
L('      against destination Conceded goals per 90:  rho %.4f  (coverage %.4f)'
  % (D.spearman(skill, y)[0], float(np.isfinite(skill).mean())))
L('      partial, controlling source Conceded goals per 90:  %.4f'
  % D.partial_rho(skill, y, [D.num(d['Conceded goals per 90'])])[0])
L('      partial, controlling destination club tier:         %.4f'
  % D.partial_rho(skill, y, [D.num(d['club_tier_d'])])[0])
D.unload('GK')
L('')

#  ---------------------------------------------------------------------------------------- 3
L('3. OUTFIELD -- WORKLOAD COMPOSITES')
L('')
L('   B1  total duel volume        Defensive + Offensive + Aerial duels per 90   (all outfield)')
L('   B2  defensive action volume  Interceptions + Sliding tackles + Shots blocked per 90')
L('                                                                             (DEF and MID only')
L('                                -- the three components are not in the approved FWD set)')
L('   B3  possession involvement   Received passes + Passes per 90               (all outfield)')
L('   Each measured against every target of the position, plain and partial on the')
L('   same-named source metric.')
L('')
orows = []
for pos in D.OUTFIELD:
    d = D.load(pos)
    have = set(D.metrics(pos))
    cons = {
        'B1 total duel volume': (D.num(d['Defensive duels per 90'])
                                 + D.num(d['Offensive duels per 90'])
                                 + D.num(d['Aerial duels per 90'])),
        'B3 possession involvement': (D.num(d['Received passes per 90'])
                                      + D.num(d['Passes per 90'])),
    }
    #  built only where every component is an approved metric of this position
    b2 = ['Interceptions per 90', 'Sliding tackles per 90', 'Shots blocked per 90']
    if all(c in have for c in b2):
        cons['B2 defensive action volume'] = sum(D.num(d[c]) for c in b2)
    for t, base in D.pairs(pos):
        yy, xx = D.num(d[t]), D.num(d[base])
        for nm, v in cons.items():
            orows.append(dict(pos=pos, target=base, predictor=nm,
                              rho=D.spearman(v, yy)[0],
                              partial_rho=D.partial_rho(v, yy, [xx])[0],
                              n=int((np.isfinite(v) & np.isfinite(yy)).sum())))
    D.unload(pos)
O = pd.DataFrame(orows)
L('   median |partial rho| over each position\'s targets')
L(O.pivot_table(index='predictor', columns='pos', values='partial_rho',
                aggfunc=lambda s: np.nanmedian(np.abs(s)))[D.OUTFIELD].to_string(
    float_format=lambda v: '%.4f' % v))
L('')
O['a'] = O.partial_rho.abs()
L('   the eight strongest:')
L(O.nlargest(8, 'a')[['pos', 'target', 'predictor', 'rho', 'partial_rho']].to_string(
    index=False, float_format=lambda v: '%.4f' % v))
L('')
rows += orows

pd.DataFrame(rows).to_csv(D.out('d06_position.csv'), index=False, encoding='utf-8')
O.drop(columns=['a']).to_csv(D.out('d06_outfield.csv'), index=False, encoding='utf-8')

L('=' * 104)
L('d06 complete.')
L.save()
print('')
print('wrote out/d06_position.csv, out/d06_outfield.csv and _d06.log')
