# -*- coding: utf-8 -*-
"""
d12b -- proposal 5, final form: the panel and the transfer rows used together.

d12 showed the player-season panel gives a much better-supported estimate (GK cells at n>=10
rise from 1.9% to 11.3%, DEF from 15.2% to 48.5%) and a stronger association, but its coverage
plateaus near 0.87 whatever the support gate.  The binding constraint is not support -- it is
which competitions appear in the panel at all.  The market-value population requires valuation
data, so it covers a different, slightly narrower set of competitions than the transfer source
rows do.

The two resources are therefore complementary, and the estimate is taken from the best available
source for each row, in a fixed and auditable order:

    tier 1   per-position median from the PLAYER-SEASON PANEL        (gate 5)
    tier 2   per-position median from the TRANSFER SOURCE ROWS       (gate 5)
    tier 3   pooled median from the PLAYER-SEASON PANEL              (gate 10)
    tier 4   pooled median from the TRANSFER SOURCE ROWS             (gate 10)
    else     missing

A hierarchy rather than a union, because a transferring player's source season also appears in
the panel; pooling the two row sets would double-count those players.  Every tier keeps the
strict-prior season rule and the development-only restriction.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

MVDIR = os.path.join(D.ENR, 'data', 'market_value')
GP, GT = 5, 10

L = D.Log('d12b')
L('d12b -- proposal 5, panel and transfer rows combined')
L('=' * 116)
L('')

need = {}
for pos in D.POS:
    for t, base in D.pairs(pos):
        need.setdefault(base, set()).add(pos)


def agg(frame, keys):
    return frame.groupby(keys).agg(
        {**{b: 'median' for b in need}, 'comp': 'size'}).rename(columns={'comp': 'n'})


#  ---- tier 1/3 source: the full player-season panel, development rows only -------------------
rows = []
for pos in D.POS:
    d = pd.read_parquet(os.path.join(MVDIR, '%s_single.parquet' % pos))
    d = d[d['split'] == 'development']
    fr = pd.DataFrame({'comp': d['comp'].astype(str).to_numpy(),
                       'season': D.num(d['season']), 'pos': pos})
    for base in need:
        fr[base] = D.num(d[base]) if base in d.columns else np.nan
    rows.append(fr)
    del d
PANEL = pd.concat(rows, ignore_index=True)

#  ---- tier 2/4 source: the transfer source rows ---------------------------------------------
rows = []
for pos in D.POS:
    d = D.load(pos)
    fr = pd.DataFrame({
        'comp': (d['comp_s'] if 'comp_s' in d.columns else d['comp']).astype(str).to_numpy(),
        'season': (D.num(d['season_s']) if 'season_s' in d.columns else D.num(d['season'])),
        'pos': pos})
    for base in need:
        fr[base] = D.num(d[base]) if base in d.columns else np.nan
    rows.append(fr)
    D.unload(pos)
TRANS = pd.concat(rows, ignore_index=True)

TIERS = [('panel, per-position', agg(PANEL, ['comp', 'pos', 'season']), GP, True),
         ('transfer, per-position', agg(TRANS, ['comp', 'pos', 'season']), GP, True),
         ('panel, pooled', agg(PANEL, ['comp', 'season']), GT, False),
         ('transfer, pooled', agg(TRANS, ['comp', 'season']), GT, False)]

L('1. THE FOUR TIERS')
L('')
L('   %-26s %10s %10s %8s' % ('tier', 'cells', 'median n', 'gate'))
for nm, tb, g, _ in TIERS:
    L('   %-26s %10d %10.0f %8d' % (nm, len(tb), tb.n.median(), g))
L('')


def lookup(tb, base, gate, bypos, pos):
    t = tb.xs(pos, level='pos') if bypos else tb
    col, cnt = t[base], t.n
    by = {}
    for key, v in col.items():
        c, s = key
        if np.isfinite(v) and cnt.get(key, 0) >= gate:
            by.setdefault(c, []).append((s, v))
    for c in by:
        by[c].sort()
    return by


def build(pos, d, base):
    tabs = [lookup(tb, base, g, bp, pos) for _, tb, g, bp in TIERS]
    cd = d['comp_d'].astype(str).to_numpy()
    sd = D.num(d['season_d'])
    out = np.full(len(d), np.nan)
    src = np.zeros(len(d), int)
    for i, (c, s) in enumerate(zip(cd, sd)):
        if not np.isfinite(s):
            continue
        for k, by in enumerate(tabs):
            lst = by.get(c)
            if lst:
                pr = [v for ssn, v in lst if ssn < s]
                if pr:
                    out[i], src[i] = pr[-1], k + 1
                    break
    return out, src


res = []
for pos in D.POS:
    d = D.load(pos)
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        v, src = build(pos, d, base)
        r, n = D.spearman(v, y)
        pr, pn = D.partial_rho(v, y, [x])
        rec = dict(pos=pos, target=base, rho=r, partial_rho=pr, n=pn,
                   coverage=float(np.isfinite(v).mean()), r_const=D.pearson(v, x)[0])
        for k in range(1, 5):
            rec['tier%d' % k] = float((src == k).mean())
        res.append(rec)
    D.unload(pos)

V = pd.DataFrame(res)
V.to_csv(D.out('d12b_norm_combined.csv'), index=False, encoding='utf-8')

OLD = pd.read_csv(D.out('d10b_norm_variants.csv'))
oldC = OLD[OLD.variant == 'C per-position gate 5 + pooled fallback'].set_index(['pos', 'target'])
P = pd.read_csv(D.out('d12_norm_panel.csv'))
p5f = P[P.variant == 'P5f panel, per-position, gate 5 + fallback']

L('2. THE COMBINED ESTIMATOR AGAINST THE ALTERNATIVES')
L('')
L('   %-44s %9s %9s %11s' % ('definition', 'coverage', '|rho|', '|partial|'))
L('   %-44s %9.4f %9.4f %11.4f'
  % ('C   transfer rows, gate 5 + pooled fallback', oldC.coverage.median(),
     oldC.rho.abs().median(), oldC.partial_rho.abs().median()))
L('   %-44s %9.4f %9.4f %11.4f'
  % ('P5f panel, gate 5 + pooled fallback', p5f.coverage.median(),
     p5f.rho.abs().median(), p5f.partial_rho.abs().median()))
L('   %-44s %9.4f %9.4f %11.4f'
  % ('D   panel + transfer, four tiers (this)', V.coverage.median(),
     V.rho.abs().median(), V.partial_rho.abs().median()))
L('')

L('3. WHICH TIER SERVED EACH POSITION  (median share of rows)')
L('')
L('   %-6s %12s %12s %12s %12s %10s' % ('pos', 'panel/pos', 'transfer/pos', 'panel/pool',
                                        'trans/pool', 'coverage'))
for pos in D.POS:
    s = V[V['pos'] == pos]
    L('   %-6s %11.1f%% %11.1f%% %11.1f%% %11.1f%% %10.4f'
      % (pos, 100 * s.tier1.median(), 100 * s.tier2.median(),
         100 * s.tier3.median(), 100 * s.tier4.median(), s.coverage.median()))
L('')
L('   position-specific information serves %.1f%% of rows overall (tiers 1 and 2).'
  % (100 * (V.tier1 + V.tier2).median()))
L('')

B = V.set_index(['pos', 'target'])
L('4. PER TARGET, AGAINST VARIANT C')
L('')
L('   %-5s %-30s %9s %9s %9s %9s %8s' % ('pos', 'target', 'rho', 'partial', 'C rho', 'delta',
                                         'cover'))
wins = 0
for pos in D.POS:
    for t, base in D.pairs(pos):
        r, o = B.loc[(pos, base)], oldC.loc[(pos, base)]
        dl = abs(r.rho) - abs(o.rho)
        wins += dl > 0
        L('   %-5s %-30s %+9.4f %+9.4f %+9.4f %+9.4f %8.4f'
          % (pos, base[:30], r.rho, r.partial_rho, o.rho, dl, r.coverage))
L('')
L('   stronger than variant C on %d of 36 pairs; all signs positive: %s'
  % (wins, bool((V.rho > 0).all())))
L('')

L('=' * 116)
L('d12b complete.')
L.save()
print('')
print('wrote out/d12b_norm_combined.csv and _d12b.log')
print('combined: coverage %.4f  |rho| %.4f  |partial| %.4f  position-specific %.1f%%'
      % (V.coverage.median(), V.rho.abs().median(), V.partial_rho.abs().median(),
         100 * (V.tier1 + V.tier2).median()))
