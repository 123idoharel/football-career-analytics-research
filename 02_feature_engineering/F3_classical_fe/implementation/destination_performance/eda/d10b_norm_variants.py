# -*- coding: utf-8 -*-
"""
d10b -- resolving the coverage cost of the per-position norm.

d10 established the tension: per-position medians are the stronger feature (25 of 36 pairs) but
goalkeeper coverage falls from ~0.94 to 0.1861, because only 1.9% of competition-season cells
hold ten goalkeepers.  A competition fields one or two keepers per club; the support simply is
not there.

Three variants are measured so the choice is made on evidence:

    A  per-position, gate 10          -- d10, the literal revision
    B  per-position, gate 5           -- a relaxed support requirement
    C  per-position, gate 5, FALLING BACK to the pooled norm where the positional cell does
       not qualify  -- position-specific information where it exists, the pooled league level
       where it does not

All three stay strictly before the destination season and use source-side rows only.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

L = D.Log('d10b')
L('d10b -- per-position norm variants: resolving the goalkeeper coverage cost')
L('=' * 116)
L('')

need = {}
for pos in D.POS:
    for t, base in D.pairs(pos):
        need.setdefault(base, set()).add(pos)

panel = []
for pos in D.POS:
    d = D.load(pos)
    fr = pd.DataFrame({
        'comp': (d['comp_s'] if 'comp_s' in d.columns else d['comp']).astype(str).to_numpy(),
        'season': (D.num(d['season_s']) if 'season_s' in d.columns else D.num(d['season'])),
        'pos': pos})
    for base in need:
        fr[base] = D.num(d[base]) if base in d.columns else np.nan
    panel.append(fr)
    D.unload(pos)
PAN = pd.concat(panel, ignore_index=True)

BYPOS = PAN.groupby(['comp', 'pos', 'season']).agg(
    {**{b: 'median' for b in need}, 'comp': 'size'}).rename(columns={'comp': 'n'})
POOL = PAN.groupby(['comp', 'season']).agg(
    {**{b: 'median' for b in need}, 'comp': 'size'}).rename(columns={'comp': 'n'})


def prior_lookup(col, cnt, gate):
    """{competition: sorted [(season, value)]} for cells meeting the support gate."""
    by = {}
    for key, v in col.items():
        c, s = key
        if np.isfinite(v) and cnt.get(key, 0) >= gate:
            by.setdefault(c, []).append((s, v))
    for c in by:
        by[c].sort()
    return by


def build(pos, d, base, gate, fallback):
    try:
        sub = BYPOS.xs(pos, level='pos')
    except KeyError:
        sub = None
    bp = prior_lookup(sub[base], sub.n, gate) if sub is not None else {}
    pl = prior_lookup(POOL[base], POOL.n, 10) if fallback else {}
    cd = d['comp_d'].astype(str).to_numpy()
    sd = D.num(d['season_d'])
    out = np.full(len(d), np.nan)
    src = np.zeros(len(d), int)          # 1 = positional cell, 2 = pooled fallback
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


VARIANTS = [('A per-position gate 10', 10, False),
            ('B per-position gate 5', 5, False),
            ('C per-position gate 5 + pooled fallback', 5, True)]

rows = []
for pos in D.POS:
    d = D.load(pos)
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        for nm, gate, fb in VARIANTS:
            v, src = build(pos, d, base, gate, fb)
            r, n = D.spearman(v, y)
            pr, pn = D.partial_rho(v, y, [x])
            rows.append(dict(pos=pos, target=base, variant=nm, rho=r, partial_rho=pr, n=pn,
                             coverage=float(np.isfinite(v).mean()),
                             share_positional=float((src == 1).mean()),
                             r_const=D.pearson(v, x)[0]))
    D.unload(pos)

V = pd.DataFrame(rows)
V.to_csv(D.out('d10b_norm_variants.csv'), index=False, encoding='utf-8')

NR = pd.read_csv(D.out('d03_league_norm.csv'))
pooled = NR.set_index(['pos', 'target']).rho_dest_norm

L('1. THE THREE VARIANTS')
L('')
L('   %-42s %8s %10s %10s %12s' % ('variant', 'cover', '|rho|', '|partial|', 'positional'))
for nm, _, _ in VARIANTS:
    s = V[V.variant == nm]
    L('   %-42s %8.4f %10.4f %10.4f %11.1f%%'
      % (nm, s.coverage.median(), s.rho.abs().median(), s.partial_rho.abs().median(),
         100.0 * s.share_positional.median()))
L('   %-42s %8.4f %10.4f %10s %11s'
  % ('pooled (round two, for reference)', 0.9430, pooled.abs().median(), 'n/a', '0.0%'))
L('')
L('   `positional` is the share of rows served by a position-specific cell rather than the')
L('   pooled fallback.')
L('')

L('2. COVERAGE BY POSITION')
L('')
L('   %-6s %22s %22s %22s' % ('pos', 'A gate 10', 'B gate 5', 'C gate 5 + fallback'))
for pos in D.POS:
    s = V[V['pos'] == pos]
    L('   %-6s %22.4f %22.4f %22.4f'
      % (pos, *[s[s.variant == nm].coverage.median() for nm, _, _ in VARIANTS]))
L('')

L('3. ASSOCIATION BY POSITION  (median |rho| / median |partial rho|)')
L('')
L('   %-6s %18s %18s %18s %12s' % ('pos', 'A', 'B', 'C', 'pooled |rho|'))
for pos in D.POS:
    s = V[V['pos'] == pos]
    cell = []
    for nm, _, _ in VARIANTS:
        t = s[s.variant == nm]
        cell.append('%.4f / %.4f' % (t.rho.abs().median(), t.partial_rho.abs().median()))
    L('   %-6s %18s %18s %18s %12.4f'
      % (pos, cell[0], cell[1], cell[2], pooled.loc[pos].abs().median()))
L('')

C = V[V.variant == VARIANTS[2][0]].set_index(['pos', 'target'])
L('4. VARIANT C AGAINST THE POOLED NORM, PER TARGET')
L('')
L('   %-5s %-32s %9s %9s %9s %9s %8s' % ('pos', 'target', 'rho', 'partial', 'pooled', 'delta',
                                         'cover'))
wins = 0
for pos in D.POS:
    for t, base in D.pairs(pos):
        r = C.loc[(pos, base)]
        p = pooled.loc[(pos, base)]
        dl = abs(r.rho) - abs(p)
        wins += dl > 0
        L('   %-5s %-32s %+9.4f %+9.4f %+9.4f %+9.4f %8.4f'
          % (pos, base[:32], r.rho, r.partial_rho, p, dl, r.coverage))
L('')
L('   variant C is the stronger of the two on %d of 36 (position, target) pairs' % wins)
L('   all signs positive: %s' % bool((C.rho > 0).all()))
L('')

L('=' * 116)
L('d10b complete.')
L.save()
print('')
print('wrote out/d10b_norm_variants.csv and _d10b.log')
for nm, _, _ in VARIANTS:
    s = V[V.variant == nm]
    print('%-42s cover %.4f  |rho| %.4f  |partial| %.4f'
          % (nm, s.coverage.median(), s.rho.abs().median(), s.partial_rho.abs().median()))
