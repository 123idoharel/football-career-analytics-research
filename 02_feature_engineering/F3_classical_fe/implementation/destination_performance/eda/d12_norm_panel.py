# -*- coding: utf-8 -*-
"""
d12 -- proposal 5 built from the FULL player-season resource rather than transfer rows only.

The norm is reference information about a competition-season, so there is no reason to estimate
it only from players who happened to move.  The shared enriched layer carries the full
player-season panel under `market_value/`, which holds every approved metric this objective needs
and roughly 3.5x the observations:

    transfer source rows   GK  1,150   DEF  5,807   MID  4,546   FWD  4,507   (development)
    player-season panel    GK  3,993   DEF 16,420   MID 13,815   FWD 12,249   (development)

Two safeguards, both enforced here rather than argued:

    1. ONLY `split == 'development'` rows of the panel are used, so the test split of neither
       objective is touched.
    2. The strict-prior season rule is unchanged -- a row's norm comes from the latest
       qualifying season of its destination competition STRICTLY BEFORE the destination season,
       so nothing contemporaneous or later enters.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

GATES = [10, 5]
MVDIR = os.path.join(D.ENR, 'data', 'market_value')

L = D.Log('d12')
L('d12 -- proposal 5 from the full player-season panel')
L('=' * 116)
L('')

need = {}
for pos in D.POS:
    for t, base in D.pairs(pos):
        need.setdefault(base, set()).add(pos)

#  ---- the panel: full player-seasons, development split only --------------------------------
rows, kept = [], {}
for pos in D.POS:
    d = pd.read_parquet(os.path.join(MVDIR, '%s_single.parquet' % pos))
    d = d[d['split'] == 'development']
    kept[pos] = len(d)
    fr = pd.DataFrame({'comp': d['comp'].astype(str).to_numpy(),
                       'season': D.num(d['season']), 'pos': pos})
    for base in need:
        fr[base] = D.num(d[base]) if base in d.columns else np.nan
    rows.append(fr)
    del d
PAN = pd.concat(rows, ignore_index=True)

BYPOS = PAN.groupby(['comp', 'pos', 'season']).agg(
    {**{b: 'median' for b in need}, 'comp': 'size'}).rename(columns={'comp': 'n'})
POOL = PAN.groupby(['comp', 'season']).agg(
    {**{b: 'median' for b in need}, 'comp': 'size'}).rename(columns={'comp': 'n'})

L('1. THE PANEL')
L('')
L('   development player-seasons used: %s  (total %d)'
  % (', '.join('%s %d' % (p, kept[p]) for p in D.POS), sum(kept.values())))
L('   transfer source rows previously used: GK 1,150, DEF 5,807, MID 4,546, FWD 4,507 (16,010)')
L('')
L('   %-6s %8s %10s %9s %9s' % ('pos', 'cells', 'median n', 'n>=10', 'n>=5'))
for pos in D.POS:
    sub = BYPOS.xs(pos, level='pos')
    L('   %-6s %8d %10.0f %8.1f%% %8.1f%%'
      % (pos, len(sub), sub.n.median(),
         100.0 * (sub.n >= 10).mean(), 100.0 * (sub.n >= 5).mean()))
L('')
L('   from transfer rows only, the same table read:')
L('   GK      515          1       1.9%      9.5%')
L('   DEF     984          3      15.2%     34.2%')
L('   MID     895          2      12.6%     28.8%')
L('   FWD     930          3      12.0%     28.7%')
L('')


def prior_lookup(col, cnt, gate):
    by = {}
    for key, v in col.items():
        c, s = key
        if np.isfinite(v) and cnt.get(key, 0) >= gate:
            by.setdefault(c, []).append((s, v))
    for c in by:
        by[c].sort()
    return by


def build(pos, d, base, gate, fallback):
    sub = BYPOS.xs(pos, level='pos')
    bp = prior_lookup(sub[base], sub.n, gate)
    pl = prior_lookup(POOL[base], POOL.n, 10) if fallback else {}
    cd = d['comp_d'].astype(str).to_numpy()
    sd = D.num(d['season_d'])
    out = np.full(len(d), np.nan)
    src = np.zeros(len(d), int)
    for i, (c, s) in enumerate(zip(cd, sd)):
        if not np.isfinite(s):
            continue
        lst = bp.get(c)
        if lst:
            pr = [v for ssn, v in lst if ssn < s]
            if pr:
                out[i], src[i] = pr[-1], 1
                continue
        if fallback:
            lst = pl.get(c)
            if lst:
                pr = [v for ssn, v in lst if ssn < s]
                if pr:
                    out[i], src[i] = pr[-1], 2
    return out, src


VARIANTS = [('P10 panel, per-position, gate 10', 10, False),
            ('P10f panel, per-position, gate 10 + fallback', 10, True),
            ('P5 panel, per-position, gate 5', 5, False),
            ('P5f panel, per-position, gate 5 + fallback', 5, True),
            ('P3f panel, per-position, gate 3 + fallback', 3, True)]

res = []
for pos in D.POS:
    d = D.load(pos)
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        for nm, gate, fb in VARIANTS:
            v, src = build(pos, d, base, gate, fb)
            r, n = D.spearman(v, y)
            pr, pn = D.partial_rho(v, y, [x])
            res.append(dict(pos=pos, target=base, variant=nm, rho=r, partial_rho=pr, n=pn,
                            coverage=float(np.isfinite(v).mean()),
                            share_positional=float((src == 1).mean()),
                            r_const=D.pearson(v, x)[0]))
    D.unload(pos)

V = pd.DataFrame(res)
V.to_csv(D.out('d12_norm_panel.csv'), index=False, encoding='utf-8')

OLD = pd.read_csv(D.out('d10b_norm_variants.csv'))
oldC = OLD[OLD.variant == 'C per-position gate 5 + pooled fallback'].set_index(['pos', 'target'])

L('2. THE VARIANTS, BUILT FROM THE PANEL')
L('')
L('   %-46s %8s %9s %10s %11s' % ('variant', 'cover', '|rho|', '|partial|', 'positional'))
for nm, _, _ in VARIANTS:
    s = V[V.variant == nm]
    L('   %-46s %8.4f %9.4f %10.4f %10.1f%%'
      % (nm, s.coverage.median(), s.rho.abs().median(), s.partial_rho.abs().median(),
         100.0 * s.share_positional.median()))
L('   %-46s %8.4f %9.4f %10.4f %10.1f%%'
  % ('C  transfer rows, gate 5 + fallback (previous)', oldC.coverage.median(),
     oldC.rho.abs().median(), oldC.partial_rho.abs().median(),
     100.0 * oldC.share_positional.median()))
L('')

L('3. COVERAGE BY POSITION')
L('')
L('   %-6s %26s %26s %12s' % ('pos', VARIANTS[0][0], VARIANTS[2][0], 'previous C'))
for pos in D.POS:
    s = V[V['pos'] == pos]
    L('   %-6s %26.4f %26.4f %12.4f'
      % (pos, s[s.variant == VARIANTS[0][0]].coverage.median(),
         s[s.variant == VARIANTS[2][0]].coverage.median(),
         oldC.loc[pos].coverage.median()))
L('')

BEST = 'P5f panel, per-position, gate 5 + fallback'
B = V[V.variant == BEST].set_index(['pos', 'target'])
L('4. %s AGAINST THE PREVIOUS VARIANT C, PER TARGET' % BEST)
L('')
L('   %-5s %-30s %9s %9s %9s %9s %8s' % ('pos', 'target', 'rho', 'partial', 'prev rho',
                                         'delta', 'cover'))
wins = 0
for pos in D.POS:
    for t, base in D.pairs(pos):
        r, o = B.loc[(pos, base)], oldC.loc[(pos, base)]
        dl = abs(r.rho) - abs(o.rho)
        wins += dl > 0
        L('   %-5s %-30s %+9.4f %+9.4f %+9.4f %+9.4f %8.4f'
          % (pos, base[:30], r.rho, r.partial_rho, o.rho, dl, r.coverage))
L('')
L('   stronger than the previous variant C on %d of 36 pairs; all signs positive: %s'
  % (wins, bool((B.rho > 0).all())))
L('   median positional share %.1f%% -- the fallback is now needed on %.1f%% of rows'
  % (100.0 * V[V.variant == BEST].share_positional.median(),
     100.0 * (1 - V[V.variant == BEST].share_positional.median())))
L('')

L('=' * 116)
L('d12 complete.')
L.save()
print('')
print('wrote out/d12_norm_panel.csv and _d12.log')
for nm, _, _ in VARIANTS:
    s = V[V.variant == nm]
    print('%-46s cover %.4f  |rho| %.4f  positional %.1f%%'
          % (nm, s.coverage.median(), s.rho.abs().median(),
             100.0 * s.share_positional.median()))
