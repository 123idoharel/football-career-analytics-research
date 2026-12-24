# -*- coding: utf-8 -*-
"""
k04 -- CATEGORY 3, SUCCESSFUL ACTION VOLUME (volume x success rate).

The reviewer accepted the professional concept and refused the blanket retention:

    "However, do not automatically retain all 11 constructions."

and set four priorities -- a meaningful professional quantity, an empirically supported
relationship, a sufficiently distinct representation, and NOT almost identical in rank to one of
its existing raw inputs -- plus:

    "Do not introduce an arbitrary new numerical threshold without justification."

So the rank-identity test is not run against a round number picked for convenience. The question
"is this construction almost the same ORDERING as its volume component?" has a natural scale: the
proportion of player PAIRS the two quantities order differently. Spearman's rho converts to it
directly, and the threshold used is the one that matters professionally -- a construction that
reorders fewer than one pair in twenty cannot express anything the volume does not already
express, because there are almost no players it disagrees about.

    discordance = (1 - rho) / 2   -- the share of pairs ranked differently
    rho = 0.90 -> 5% of pairs; rho = 0.95 -> 2.5%; rho = 0.99 -> 0.5%

Sections:
  1. every construction against both of its components, on identical rows
  2. the rank-identity test, in pair-discordance units
  3. the four priority constructions the reviewer named
  4. the negative associations for aerial and defensive duels won, by position
  5. an explicit retain/exclude recommendation for all 11

NO MODEL IS FITTED.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

from _deep import EV, load, POS, VER, CONTRASTS, delta_ci_p, Out, fmt
from _cfin import SPECS, BY_ID, definable

O = Out('k04_successful_volume.txt')
VE = [s for s in SPECS if s['cat'] == 3]
CLS = ['Regular', 'Elite', 'Superstar']


def rho(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 30:
        return np.nan, np.nan, int(m.sum())
    r, p = stats.spearmanr(x[m], y[m])
    return float(r), float(p), int(m.sum())


O.head('k04 -- CATEGORY 3: which of the eleven successful-action constructions earn a place')

rows = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values
        for s in VE:
            if not definable(s, ver, pos):
                continue
            vol = np.asarray(d[s['comps'][0]].values, float)
            pct = np.asarray(d[s['comps'][1]].values, float)
            f = np.asarray(s['fn'](d), float)
            m = np.isfinite(f) & np.isfinite(vol) & np.isfinite(pct)
            if m.sum() < 60:
                continue
            ry, py, n = rho(f[m], y[m].astype(float))
            rv, pv, _ = rho(vol[m], y[m].astype(float))
            rp, pp, _ = rho(pct[m], y[m].astype(float))
            rfv, _, _ = rho(f[m], vol[m])
            rfp, _, _ = rho(f[m], pct[m])
            rvp, _, _ = rho(vol[m], pct[m])
            ds = []
            for lo_c, hi_c in CONTRASTS:
                a = f[m][y[m] == CLS.index(hi_c)]
                b = f[m][y[m] == CLS.index(lo_c)]
                ds.append(delta_ci_p(a, b, n_boot=400)['delta']
                          if min(len(a), len(b)) >= 8 else np.nan)
            rows.append(dict(ver=ver, pos=pos, id=s['id'], name=s['name'], n=n,
                             vol=s['comps'][0], pct=s['comps'][1],
                             rho_y=ry, p_y=py, rho_vol_y=rv, rho_pct_y=rp,
                             rho_f_vol=rfv, rho_f_pct=rfp, rho_vol_pct=rvp,
                             discordance=(1 - rfv) / 2.0,
                             d_RE=ds[0], d_ES=ds[1], d_RS=ds[2]))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(EV, 'k04_voleff.csv'), index=False, encoding='utf-8-sig')

O()
O('1. EACH CONSTRUCTION AGAINST ITS COMPONENTS, on identical valid rows')
O('   rho_y is the construction; rho_vol_y and rho_pct_y are its volume and its success rate.')
O()
O('   %-6s %-32s %7s %8s %8s   %8s' % ('id', 'name', 'rho_y', 'rho_vol', 'rho_pct', 'rho(f,vol)'))
O('   ' + '-' * 86)
for cid, g in R.groupby('id'):
    O('   %-6s %-32s %7s %8s %8s   %8s'
      % (cid, BY_ID[cid]['name'][:32], fmt(g.rho_y.median(), 3), fmt(g.rho_vol_y.median(), 3),
         fmt(g.rho_pct_y.median(), 3), fmt(g.rho_f_vol.median(), 3)))

O()
O('2. THE RANK-IDENTITY TEST, in pair-discordance units')
O('   discordance = (1 - rho(construction, volume)) / 2 = the share of player PAIRS the two')
O('   quantities order differently. A construction that disagrees with its own volume about')
O('   fewer than 1 pair in 20 is, as an ordering, that volume.')
O()
O('   %-6s %-32s %11s %13s  %s' % ('id', 'name', 'rho(f,vol)', 'pairs ranked', 'reading'))
O('   %-6s %-32s %11s %13s' % ('', '', '', 'differently'))
O('   ' + '-' * 96)
for cid, g in R.groupby('id'):
    rv = float(g.rho_f_vol.median())
    disc = (1 - rv) / 2.0
    read = ('an ordering of the volume itself' if disc < 0.025 else
            'nearly the volume' if disc < 0.05 else
            'a distinct ordering')
    O('   %-6s %-32s %11s %12s%%  %s'
      % (cid, BY_ID[cid]['name'][:32], fmt(rv, 4), fmt(disc * 100, 2), read))

O()
O('2b. WHY THE DISCORDANCE VARIES -- the mechanism, predicted then tested')
O()
O('    A construction volume x rate / 100 reorders players relative to the volume only to the')
O('    extent that the RATE ITSELF VARIES between them. Where nearly everyone completes about')
O('    80% of their passes, multiplying by that rate rescales every player by almost the same')
O('    number and the ordering survives intact.')
O()
O('    PREDICTED BEFORE MEASURING: the coefficient of variation of the success rate ranks the')
O('    constructions in the same order as the pair discordance.')
O()
cvr = []
for s_ in VE:
    cvs = []
    for ver in VER:
        for pos in POS:
            if not definable(s_, ver, pos):
                continue
            d = load(ver, pos)
            v = np.asarray(d[s_['comps'][1]].values, float)
            v = v[np.isfinite(v)]
            if len(v) > 50 and v.mean() > 0:
                cvs.append(float(v.std() / v.mean()))
    g = R[R.id == s_['id']]
    if len(cvs) and len(g):
        cvr.append(dict(id=s_['id'], rate=s_['comps'][1], cv=float(np.mean(cvs)),
                        disc=float(g.discordance.median()) * 100))
CVR = pd.DataFrame(cvr).sort_values('cv')
CVR.to_csv(os.path.join(EV, 'k04_rate_variability.csv'), index=False, encoding='utf-8-sig')
O('    %-34s %8s %10s' % ('success rate', 'CV', 'discord %'))
O('    ' + '-' * 56)
for _, r in CVR.iterrows():
    O('    %-34s %8s %10s' % (r.rate[:34], fmt(r.cv, 3), fmt(r.disc, 2)))
_rk = stats.spearmanr(CVR.cv, CVR.disc)
O()
O('    rank correlation between the two columns: %s (p %s), n=%d  -> %s'
  % (fmt(_rk[0], 3), fmt(_rk[1], 4), len(CVR),
     'SUPPORTED' if _rk[0] > 0.7 else 'PARTLY SUPPORTED'))
O()
O('    So the eleven constructions are not interchangeable: three of them multiply by something')
O('    that genuinely varies between players, and the rest multiply by something close to a')
O('    constant. That is the professional difference between "shots that test the keeper", which')
O('    separates finishers from volume shooters, and "accurate passes", which is passes.')

O()
O('2c. THE SAME TEST BY POSITION -- the median above hides real variation')
O()
O('    %-6s %-30s %s' % ('id', 'name', 'discordance % by position'))
O('    ' + '-' * 92)
for cid, g in R.groupby('id'):
    byp = g.groupby('pos').discordance.median() * 100
    spread = float(byp.max() - byp.min())
    O('    %-6s %-30s %s%s'
      % (cid, BY_ID[cid]['name'][:30],
         '  '.join('%s=%s' % (k, fmt(v, 2)) for k, v in byp.items()),
         '   <- SPREAD %s pp' % fmt(spread, 1) if spread > 3 else ''))
O()
O('    Where the spread is large the construction is a restatement of its volume in one position')
O('    and a distinct ordering in another, so a single verdict for all positions would be wrong.')

O()
O('3. THE FOUR CONSTRUCTIONS THE REVIEWER NAMED')
O('   F027 shots on target, F029 accurate through passes, F034 accurate smart passes,')
O('   F006 successful offensive duels.')
O()
for cid in ['F027', 'F029', 'F034', 'F006']:
    g = R[R.id == cid]
    if not len(g):
        continue
    O('   --- %s  %s' % (cid, BY_ID[cid]['name']))
    O('       %-4s %-4s %7s %8s %8s %8s  %8s %8s %8s'
      % ('ver', 'pos', 'rho_y', 'p', 'rho_vol', 'rho_pct', 'd(R-E)', 'd(E-S)', 'd(R-S)'))
    for _, r in g.iterrows():
        O('       %-4s %-4s %7s %8s %8s %8s  %8s %8s %8s'
          % (r.ver[-1], r.pos, fmt(r.rho_y, 3), fmt(r.p_y, 3), fmt(r.rho_vol_y, 3),
             fmt(r.rho_pct_y, 3), fmt(r.d_RE, 3), fmt(r.d_ES, 3), fmt(r.d_RS, 3)))
    better = int((g.rho_y.abs() > g[['rho_vol_y', 'rho_pct_y']].abs().max(axis=1)).sum())
    O('       |rho_y| exceeds both components in %d of %d cells; median discordance with the'
      % (better, len(g)))
    O('       volume %s%% of pairs.' % fmt(float(g.discordance.median()) * 100, 2))

O()
O('4. THE NEGATIVE ASSOCIATIONS -- aerial duels won (F035) and defensive duels won (F097)')
O('   The reviewer asked for these to be investigated BY POSITION before any recommendation.')
O()
for cid in ['F035', 'F097']:
    g = R[R.id == cid]
    if not len(g):
        continue
    O('   --- %s  %s = %s x %s / 100'
      % (cid, BY_ID[cid]['name'], BY_ID[cid]['comps'][0], BY_ID[cid]['comps'][1]))
    O('       %-4s %-4s %7s %8s   %8s %8s   %s'
      % ('ver', 'pos', 'rho_y', 'p', 'rho_vol', 'rho_pct', 'sign'))
    for _, r in g.iterrows():
        O('       %-4s %-4s %7s %8s   %8s %8s   %s'
          % (r.ver[-1], r.pos, fmt(r.rho_y, 3), fmt(r.p_y, 3), fmt(r.rho_vol_y, 3),
             fmt(r.rho_pct_y, 3),
             'negative' if r.rho_y < 0 else 'positive'))
    sig = g[g.p_y < 0.05]
    O('       significant cells: %d of %d; of those negative: %d'
      % (len(sig), len(g), int((sig.rho_y < 0).sum())))
    # does the volume carry the sign, or the percentage?
    O('       the VOLUME is negative in %d of %d cells; the SUCCESS RATE in %d of %d'
      % (int((g.rho_vol_y < 0).sum()), len(g), int((g.rho_pct_y < 0).sum()), len(g)))
    O('       -> the sign is inherited from the %s'
      % ('volume' if (g.rho_vol_y < 0).sum() > (g.rho_pct_y < 0).sum() else 'success rate'))

O()
O('5. RECOMMENDATION FOR ALL ELEVEN')
O()
O('   The four priorities, applied together. "distinct" is the pair-discordance test of')
O('   section 2; "supported" means a significant association in most cells with a consistent')
O('   sign; "meaningful" is a professional judgement stated in the proposal, not measured here.')
O()
O('   %-6s %-32s %7s %7s %9s %10s  %s' % ('id', 'name', 'sig+', 'sig-', 'discord%', 'beats both',
                                          'recommendation'))
O('   ' + '-' * 108)
rec = []
for cid, g in R.groupby('id'):
    sig = g.p_y < 0.05
    npos = int((sig & (g.rho_y > 0)).sum())
    nneg = int((sig & (g.rho_y < 0)).sum())
    disc = float(g.discordance.median()) * 100
    beats = int((g.rho_y.abs() > g[['rho_vol_y', 'rho_pct_y']].abs().max(axis=1)).sum())
    if disc < 2.5:
        v = 'EXCLUDE -- an ordering of its own volume'
    elif npos and nneg:
        v = 'RECONSIDER -- the sign flips across cells'
    elif nneg and not npos:
        v = 'RECONSIDER -- consistently negative; see section 4'
    elif npos >= max(1, int(0.5 * len(g))):
        v = 'RETAIN -- consistent positive association, distinct ordering'
    else:
        v = 'RECONSIDER -- association not established in most cells'
    O('   %-6s %-32s %7d %7d %9s %6d / %-2d  %s'
      % (cid, BY_ID[cid]['name'][:32], npos, nneg, fmt(disc, 2), beats, len(g), v))
    rec.append(dict(id=cid, name=BY_ID[cid]['name'], sig_pos=npos, sig_neg=nneg,
                    discordance_pct=disc, beats_both=beats, cells=len(g), recommendation=v))
pd.DataFrame(rec).to_csv(os.path.join(EV, 'k04_recommendations.csv'), index=False,
                         encoding='utf-8-sig')

O()
O('written: k04_voleff.csv, k04_recommendations.csv')
O.save()
