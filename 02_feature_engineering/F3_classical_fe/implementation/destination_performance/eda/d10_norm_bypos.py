# -*- coding: utf-8 -*-
"""
d10 -- proposal 5 under the REVISED definition: destination-league reference medians computed
separately for each positional group.

The approved round-two version pooled the four positions when forming each competition-season
median. The review has approved the construction with per-position medians instead, which is
professionally the right call -- the typical number of aerial duels in a competition means
something different for a centre-back than for a winger -- but it divides each cell's sample by
roughly four, so coverage is the thing that has to be verified rather than assumed.

Definition (revised):

    norm(c, p, s)   = median of metric M over observed SOURCE player-seasons of positional
                      group p in competition c, season s, where that cell has at least
                      MIN_NORM observations
    feature         = norm(comp_d, p, s*) where s* is the latest season of comp_d with a
                      qualifying cell for p, STRICTLY BEFORE season_d

Everything is taken from source-side rows and from seasons strictly before the destination
season, so the feature is knowable at `transfer_cutoff`.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _dp as D

GATES = [10, 5, 3]
MAIN = 10

L = D.Log('d10')
L('d10 -- proposal 5 with per-position destination-league norms')
L('=' * 116)
L('')

#  ---- the source-side panel, keyed by (competition, season, POSITION) ------------------------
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

NORM = PAN.groupby(['comp', 'pos', 'season']).agg(
    {**{b: 'median' for b in need}, 'comp': 'size'}).rename(columns={'comp': 'n'})

L('1. THE NORM PANEL')
L('')
L('   pooled (round two)      : %d competition-seasons' % PAN.groupby(['comp', 'season']).ngroups)
L('   per-position (revised)  : %d competition-season-positions' % len(NORM))
L('')
L('   cells by position and the share meeting each support gate:')
L('')
L('   %-6s %8s %10s %s' % ('pos', 'cells', 'median n',
                           ' '.join('n>=%-2d' % g for g in GATES)))
for pos in D.POS:
    sub = NORM.xs(pos, level='pos')
    L('   %-6s %8d %10.0f %s'
      % (pos, len(sub), sub.n.median(),
         ' '.join('%5.1f%%' % (100.0 * (sub.n >= g).mean()) for g in GATES)))
L('')
L('   The pooled panel had 1,145 cells with a median of 7 source observations and 36.7%% at')
L('   n >= 10. Splitting by position multiplies the cells and divides the observations, so the')
L('   support gate is where the cost of the revision shows up.')
L('')


def norm_feature(pos, d, base, gate):
    """norm(comp_d, pos, s*) -- the latest qualifying season of the destination competition
    strictly before the destination season, for THIS positional group."""
    try:
        sub = NORM.xs(pos, level='pos')
    except KeyError:
        return np.full(len(d), np.nan)
    col, cnt = sub[base], sub.n
    by_comp = {}
    for (c, s), v in col.items():
        if np.isfinite(v) and cnt.get((c, s), 0) >= gate:
            by_comp.setdefault(c, []).append((s, v))
    for c in by_comp:
        by_comp[c].sort()
    cd = d['comp_d'].astype(str).to_numpy()
    sd = D.num(d['season_d'])
    out = np.full(len(d), np.nan)
    for i, (c, s) in enumerate(zip(cd, sd)):
        lst = by_comp.get(c)
        if not lst or not np.isfinite(s):
            continue
        prior = [v for ssn, v in lst if ssn < s]
        if prior:
            out[i] = prior[-1]
    return out


#  ---- measure ---------------------------------------------------------------------------
rows = []
for pos in D.POS:
    d = D.load(pos)
    for t, base in D.pairs(pos):
        y, x = D.num(d[t]), D.num(d[base])
        rec = dict(pos=pos, target=base)
        for gate in GATES:
            v = norm_feature(pos, d, base, gate)
            rec['cov_g%d' % gate] = float(np.isfinite(v).mean())
            if gate == MAIN:
                r, n = D.spearman(v, y)
                pr, pn = D.partial_rho(v, y, [x])
                rec.update(rho=r, partial_rho=pr, n=pn,
                           rho_src=D.spearman(x, y)[0],
                           r_const=D.pearson(v, x)[0])
        rows.append(rec)
    D.unload(pos)

R = pd.DataFrame(rows)
R.to_csv(D.out('d10_norm_bypos.csv'), index=False, encoding='utf-8')

#  the pooled comparison, from d03
NR = pd.read_csv(D.out('d03_league_norm.csv'))
R = R.merge(NR[['pos', 'target', 'rho_dest_norm']], on=['pos', 'target'], how='left')
R['delta'] = R.rho.abs() - R.rho_dest_norm.abs()

L('2. COVERAGE UNDER THE REVISED DEFINITION')
L('')
L('   %-6s %12s %12s %12s   %s' % ('pos', 'n>=10', 'n>=5', 'n>=3', 'pooled (n>=10)'))
for pos in D.POS:
    s = R[R['pos'] == pos]
    L('   %-6s %11.4f %12.4f %12.4f   %s'
      % (pos, s.cov_g10.median(), s.cov_g5.median(), s.cov_g3.median(), '0.9400-0.9463'))
L('')
L('   overall median coverage at n>=10: %.4f  (pooled was ~0.943)' % R.cov_g10.median())
L('')

L('3. ASSOCIATION -- per position and target, at n>=10')
L('')
L('   %-5s %-32s %9s %9s %9s %9s %7s' % ('pos', 'target', 'rho', 'partial', 'pooled', 'delta',
                                         'r_const'))
for pos in D.POS:
    for _, r in R[R['pos'] == pos].iterrows():
        L('   %-5s %-32s %+9.4f %+9.4f %+9.4f %+9.4f %+7.3f'
          % (pos, r.target[:32], r.rho, r.partial_rho, r.rho_dest_norm, r.delta, r.r_const))
L('')
L('   median |rho| revised %.4f vs pooled %.4f;  median |partial rho| revised %.4f'
  % (R.rho.abs().median(), R.rho_dest_norm.abs().median(), R.partial_rho.abs().median()))
L('   the revised norm is the stronger of the two on %d of %d (position, target) pairs'
  % (int((R.delta > 0).sum()), len(R)))
L('')

L('4. PER-POSITION MEDIANS')
L('')
L('   %-6s %10s %10s %10s %10s' % ('pos', '|rho|', '|partial|', 'pooled', 'coverage'))
for pos in D.POS:
    s = R[R['pos'] == pos]
    L('   %-6s %10.4f %10.4f %10.4f %10.4f'
      % (pos, s.rho.abs().median(), s.partial_rho.abs().median(),
         s.rho_dest_norm.abs().median(), s.cov_g10.median()))
L('')

L('=' * 116)
L('d10 complete.')
L.save()
print('')
print('wrote out/d10_norm_bypos.csv and _d10.log')
print('median coverage at n>=10: %.4f   median |rho|: %.4f   median |partial|: %.4f'
      % (R.cov_g10.median(), R.rho.abs().median(), R.partial_rho.abs().median()))
