# -*- coding: utf-8 -*-
"""
d04 -- empirical association of each proposed construction with the targets.

d03 established two things that together determine the design:

    *  a per-90 rate is a NOISY estimate of a player's rate, and the noise matters: persistence
       rises with source minutes on 35 of 36 (position, target) pairs;
    *  RESCALING the source value by a league norm DESTROYS information -- the ratio inherits the
       norm's estimation error -- while the destination norm on its own is informative.

So the two constructions worth measuring are SHRINKAGE (which uses the norm as a prior without
dividing by it) and ADDITIVE environment descriptors (which leave the source value alone).

Every environment construction is measured twice: plain Spearman, and PARTIAL Spearman after
rank-residualising on the source value of the same metric. The partial is the quantity that
matters -- it asks what the construction adds once the dominant predictor is already present.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

L = D.Log('d04')
L('d04 -- empirical association of the proposed constructions')
L('=' * 112)
L('')

MIN_NORM = 10

#  ---------------------------------------------------------------------------------------------
#  the pooled, cutoff-respecting league-season norm panel (as built and justified in d03)
#  ---------------------------------------------------------------------------------------------
need = set()
for pos in D.POS:
    for _, base in D.pairs(pos):
        need.add(base)
panel = []
for pos in D.POS:
    d = D.load(pos)
    fr = pd.DataFrame({'comp': (d['comp_s'] if 'comp_s' in d.columns else d['comp']).astype(str),
                       'season': D.num(d['season_s'] if 'season_s' in d.columns else d['season'])})
    for b in need:
        fr[b] = D.num(d[b]) if b in d.columns else np.nan
    panel.append(fr)
    D.unload(pos)
PAN = pd.concat(panel, ignore_index=True)
G = PAN.groupby(['comp', 'season'])
NORM = G.agg({b: 'median' for b in need})
CNT = G.size()
NORM = NORM.where(pd.DataFrame({b: CNT for b in need}) >= MIN_NORM)
L('norm panel: %d competition-seasons, %d with at least %d source observations'
  % (len(CNT), int((CNT >= MIN_NORM).sum()), MIN_NORM))
L('')

#  per competition, the ordered list of (season, norm) for the prior-season lookup
PRIOR = {}
for b in need:
    col = NORM[b].dropna()
    by = {}
    for (c, s), v in col.items():
        by.setdefault(c, []).append((s, v))
    PRIOR[b] = {c: sorted(v) for c, v in by.items()}


def norm_at(base, comps, seasons):
    col = NORM[base]
    return np.array([col.get((c, s), np.nan) if np.isfinite(s) else np.nan
                     for c, s in zip(comps, seasons)], float)


def norm_prior(base, comps, seasons):
    """The latest norm of `comps` STRICTLY BEFORE `seasons` -- known at the transfer cutoff."""
    tb = PRIOR[base]
    out = np.full(len(comps), np.nan)
    for i, (c, s) in enumerate(zip(comps, seasons)):
        lst = tb.get(c)
        if not lst or not np.isfinite(s):
            continue
        p = [v for ssn, v in lst if ssn < s]
        if p:
            out[i] = p[-1]
    return out


#  ---------------------------------------------------------------------------------------------
L('THE CONSTRUCTIONS MEASURED')
L('')
L('   S1  shrunk source value   (minutes * x + K * norm_s) / (minutes + K),  K = 900 minutes')
L('   S2  source value relative to its league norm          x - norm_s      (difference, not')
L('                                                                          a ratio)')
L('   E1  destination league norm of the same metric        norm_prior(comp_d, season_d)')
L('   E2  league tier change                                tier_d - tier')
L('   E3  club tier change                                  club_tier_d - club_tier')
L('   E4  destination club tier                             club_tier_d')
L('   E5  norm gap between the environments                 norm_prior(comp_d) - norm_s')
L('   R1  minutes per match                                 minutes / matches')
L('   R2  playing-time share of a full season               minutes / (matches * 90)')
L('')
L('   K = 900 minutes is ten full matches: the shrinkage weight is the playing time at which a')
L('   player\'s own rate and his league norm are given equal credit. It is a stated constant,')
L('   not a fitted one -- no model is involved.')
L('')

K = 900.0
rows = []
for pos in D.POS:
    d = D.load(pos)
    comps_s = (d['comp_s'] if 'comp_s' in d.columns else d['comp']).astype(str).to_numpy()
    seas_s = D.num(d['season_s'] if 'season_s' in d.columns else d['season'])
    comps_d = d['comp_d'].astype(str).to_numpy()
    seas_d = D.num(d['season_d'])
    mins, mch = D.num(d['minutes']), D.num(d['matches'])
    ts, td = D.num(d['tier']), D.num(d['tier_d'])
    cts, ctd = D.num(d['club_tier']), D.num(d['club_tier_d'])

    with np.errstate(invalid='ignore', divide='ignore'):
        r1 = np.where(mch > 0, mins / mch, np.nan)
        r2 = np.where(mch > 0, mins / (mch * 90.0), np.nan)
    e2, e3, e4 = td - ts, ctd - cts, ctd

    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        ns = norm_at(base, comps_s, seas_s)
        nd = norm_prior(base, comps_d, seas_d)
        with np.errstate(invalid='ignore'):
            s1 = np.where(np.isfinite(ns) & np.isfinite(x),
                          (mins * x + K * ns) / (mins + K), np.nan)
            s2 = x - ns
            e5 = nd - ns
        for name, v in (('S1 shrunk source', s1), ('S2 source minus norm', s2),
                        ('E1 destination norm', nd), ('E2 league tier change', e2),
                        ('E3 club tier change', e3), ('E4 destination club tier', e4),
                        ('E5 norm gap', e5), ('R1 minutes per match', r1),
                        ('R2 playing-time share', r2)):
            r, n = D.spearman(v, y)
            pr, pn = D.partial_rho(v, y, [x])
            rows.append(dict(pos=pos, target=base, construction=name, rho=r, partial_rho=pr,
                             n=pn, coverage=float(np.isfinite(v).mean())))
        #  the reference the constructions are judged against
        rows.append(dict(pos=pos, target=base, construction='-- raw source value (reference)',
                         rho=D.spearman(x, y)[0], partial_rho=np.nan,
                         n=int((np.isfinite(x) & np.isfinite(y)).sum()),
                         coverage=float(np.isfinite(x).mean())))
    D.unload(pos)

C = pd.DataFrame(rows)
C.to_csv(D.out('d04_constructions.csv'), index=False, encoding='utf-8')

L('1. SUMMARY -- median over each position\'s targets')
L('')
piv = C.pivot_table(index='construction', columns='pos', values='rho',
                    aggfunc=lambda s: np.nanmedian(np.abs(s)))
L('   median |Spearman| with the target')
L(piv[D.POS].to_string(float_format=lambda v: '%.4f' % v))
L('')
pp = C[C.construction != '-- raw source value (reference)'].pivot_table(
    index='construction', columns='pos', values='partial_rho',
    aggfunc=lambda s: np.nanmedian(np.abs(s)))
L('   median |PARTIAL Spearman|, controlling for the source value of the same metric')
L(pp[D.POS].to_string(float_format=lambda v: '%.4f' % v))
L('')
cv = C.pivot_table(index='construction', columns='pos', values='coverage', aggfunc='median')
L('   coverage')
L(cv[D.POS].to_string(float_format=lambda v: '%.4f' % v))
L('')

L('2. DOES SHRINKAGE BEAT THE RAW SOURCE VALUE?')
L('')
ref = C[C.construction == '-- raw source value (reference)'].set_index(['pos', 'target']).rho
s1 = C[C.construction == 'S1 shrunk source'].set_index(['pos', 'target']).rho
cmp_ = pd.DataFrame({'raw': ref, 'shrunk': s1})
cmp_['gain'] = cmp_.shrunk - cmp_.raw
L(cmp_.to_string(float_format=lambda v: '%.4f' % v))
L('')
L('   shrinkage improves on the raw source value for %d of %d pairs; median gain %+.4f, '
  'best %+.4f' % (int((cmp_.gain > 0).sum()), len(cmp_), cmp_.gain.median(), cmp_.gain.max()))
L('')

L('3. THE ENVIRONMENT CONSTRUCTIONS, PER TARGET (partial, controlling the source value)')
L('')
for pos in D.POS:
    s = C[(C['pos'] == pos) & C.construction.str.startswith('E')]
    pv = s.pivot_table(index='target', columns='construction', values='partial_rho')
    L('   %s' % pos)
    L(pv.to_string(float_format=lambda v: '%.4f' % v))
    L('')

L('4. WHERE THE ENVIRONMENT MATTERS MOST')
L('')
e = C[C.construction.str.startswith('E')].copy()
e['abs_partial'] = e.partial_rho.abs()
top = e.nlargest(15, 'abs_partial')[['pos', 'target', 'construction', 'rho', 'partial_rho', 'n']]
L(top.to_string(index=False, float_format=lambda v: '%.4f' % v))
L('')

L('=' * 112)
L('d04 complete.')
L.save()
print('')
print('wrote out/d04_constructions.csv and _d04.log')
