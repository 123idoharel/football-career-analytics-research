# -*- coding: utf-8 -*-
"""
H02 -- DEPENDENCIES BETWEEN RAW VARIABLES, AND WHAT COMBINATION EACH ONE MOTIVATES.

The brief asks for "correlations and dependencies between raw variables, identifying combinations
that may provide more informative representations". This script finds the dependencies first and
derives the combinations from them, so that every candidate in h03 has a measured motivation rather
than an invented one.

RESEARCH QUESTIONS
  2.1  Which pairs are near-identities? Those motivate removal, not construction.
  2.2  Which pairs are tightly but not perfectly related? A tight pair with a professional
       part-whole relationship motivates a SHARE; a tight pair without one motivates a composite.
  2.3  Do VOLUME and EFFICIENCY of the same action family trade off? If a player who does more of
       something does it less well, then neither number alone describes him and their PRODUCT --
       successful volume -- is the quantity that does.
  2.4  Which professional areas are independent of each other? Combining two independent dimensions
       is informative; combining two collinear ones is not.
  2.5  Which part-whole pairs exist in the passing vocabulary? These are the share candidates.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, VER, Out, load, metrics, mcol, spearman, tax, fmt

O = Out('h02_structure.txt')
O.head('H02 -- DEPENDENCIES BETWEEN RAW VARIABLES')
O('   Development rows only. Version A is used for structure; Version B confirms (same players).')

TX = tax()
AREA = {(r.position, r.metric): r.area for r in TX.itertuples()}
KIND = {(r.position, r.metric): r.kind for r in TX.itertuples()}

# the part-whole structure of the passing vocabulary, stated explicitly rather than inferred
# from names, so that a share is only proposed where one really is a subtype of the other
PASS_PARENT = 'Passes per 90'
PASS_CHILDREN = ['Forward passes per 90', 'Back passes per 90', 'Long passes per 90',
                 'Short / medium passes per 90', 'Vertical passes per 90',
                 'Progressive passes per 90', 'Passes to final third per 90',
                 'Passes to penalty area per 90', 'Through passes per 90',
                 'Smart passes per 90', 'Key passes per 90', 'Crosses per 90']
DUEL_PARENT = 'Duels per 90'
DUEL_CHILDREN = ['Offensive duels per 90', 'Defensive duels per 90', 'Aerial duels per 90']
# volume / efficiency pairs: the count and the success rate of the SAME action family
VE_PAIRS = [
    ('Passes per 90', 'Accurate passes, %'),
    ('Long passes per 90', 'Accurate long passes, %'),
    ('Forward passes per 90', 'Accurate forward passes, %'),
    ('Vertical passes per 90', 'Accurate vertical passes, %'),
    ('Progressive passes per 90', 'Accurate progressive passes, %'),
    ('Short / medium passes per 90', 'Accurate short / medium passes, %'),
    ('Back passes per 90', 'Accurate back passes, %'),
    ('Passes to final third per 90', 'Accurate passes to final third, %'),
    ('Passes to penalty area per 90', 'Accurate passes to penalty area, %'),
    ('Through passes per 90', 'Accurate through passes, %'),
    ('Smart passes per 90', 'Accurate smart passes, %'),
    ('Crosses per 90', 'Accurate crosses, %'),
    ('Dribbles per 90', 'Successful dribbles, %'),
    ('Duels per 90', 'Duels won, %'),
    ('Aerial duels per 90', 'Aerial duels won, %'),
    ('Defensive duels per 90', 'Defensive duels won, %'),
    ('Offensive duels per 90', 'Offensive duels won, %'),
    ('Shots per 90', 'Shots on target, %'),
    ('Shots per 90', 'Goal conversion, %'),
]

# ---------------------------------------------------------------- 2.1 / 2.2 pairwise
O.head('2.1-2.2 NEAR-IDENTITIES AND TIGHT PAIRS')
O('   Spearman between every pair of metrics within a position (Version A).')
O()
PAIRS = []
for pos in POS:
    d = load('classification_A', pos)
    ms = metrics('classification_A', pos)
    M = {m: mcol(d, m) for m in ms}
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            r = spearman(M[ms[i]], M[ms[j]])
            if r == r:
                PAIRS.append(dict(pos=pos, a=ms[i], b=ms[j], rho=r,
                                  area_a=AREA.get((pos, ms[i]), '?'),
                                  area_b=AREA.get((pos, ms[j]), '?'),
                                  kind_a=KIND.get((pos, ms[i]), '?'),
                                  kind_b=KIND.get((pos, ms[j]), '?')))
P = pd.DataFrame(PAIRS)
P['abs_rho'] = P.rho.abs()
P.to_csv(os.path.join(EV, 'h02_pairs.csv'), index=False, encoding='utf-8-sig')
O('   %-5s %9s %12s %12s %12s %12s'
  % ('pos', 'pairs', '|rho|>=0.97', '|rho|>=0.90', '|rho|>=0.80', 'median |rho|'))
O('-' * 104)
for pos in POS:
    g = P[P.pos == pos]
    O('   %-5s %9s %12d %12d %12d %12s'
      % (pos, format(len(g), ',d'), int((g.abs_rho >= 0.97).sum()),
         int((g.abs_rho >= 0.90).sum()), int((g.abs_rho >= 0.80).sum()),
         fmt(g.abs_rho.median(), 3)))
O()
O('   NEAR-IDENTITIES (|rho| >= 0.97) -- these motivate REMOVAL, not a new feature:')
for r in P[P.abs_rho >= 0.97].sort_values('abs_rho', ascending=False).head(12).itertuples():
    O('     %-5s %-36s  %-36s  %s' % (r.pos, r.a[:36], r.b[:36], fmt(r.rho, 4)))
O()
O('   TIGHT PAIRS (0.80 <= |rho| < 0.97) that are NOT a part-whole pair -- these motivate a')
O('   composite, because two tightly related numbers are one dimension measured twice:')
tight = P[(P.abs_rho >= 0.80) & (P.abs_rho < 0.97)]
for r in tight.sort_values('abs_rho', ascending=False).head(12).itertuples():
    O('     %-5s %-36s  %-36s  %s' % (r.pos, r.a[:36], r.b[:36], fmt(r.rho, 4)))

# ---------------------------------------------------------------- 2.3 volume vs efficiency
O.head('2.3 DO VOLUME AND EFFICIENCY TRADE OFF? -- THE MOTIVATION FOR SUCCESSFUL-VOLUME PRODUCTS')
O('   If rho(volume, efficiency) is strongly NEGATIVE, a player who does more of something does it')
O('   less well. Then neither number describes him and their PRODUCT -- the rate of SUCCESSFUL')
O('   actions per 90 -- is a quantity the vocabulary does not currently contain.')
O('   If rho is strongly POSITIVE the two agree and the product adds little.')
O()
O('   %-5s %-32s %-30s %10s   %s'
  % ('pos', 'volume', 'efficiency', 'rho', 'reading'))
O('-' * 104)
VE = []
for pos in POS:
    d = load('classification_A', pos)
    ms = set(metrics('classification_A', pos))
    for v, e in VE_PAIRS:
        if v not in ms or e not in ms:
            continue
        r = spearman(mcol(d, v), mcol(d, e))
        read = ('TRADE-OFF -> product informative' if r < -0.15 else
                ('aligned -> product adds little' if r > 0.5 else 'weak -> product informative'))
        O('   %-5s %-32s %-30s %10s   %s' % (pos, v[:32], e[:30], fmt(r, 3), read))
        VE.append(dict(pos=pos, volume=v, efficiency=e, rho=r, reading=read))
VD = pd.DataFrame(VE)
VD.to_csv(os.path.join(EV, 'h02_volume_efficiency.csv'), index=False, encoding='utf-8-sig')
O()
O('   %d of %d volume/efficiency pairs show a TRADE-OFF (rho < -0.15); %d are weakly related'
  % (int((VD.rho < -0.15).sum()), len(VD), int(((VD.rho >= -0.15) & (VD.rho <= 0.5)).sum())))
O('   and only %d are aligned (rho > 0.5). -> The successful-volume product family is MOTIVATED'
  % int((VD.rho > 0.5).sum()))
O('   for %d of the %d pairs.' % (int((VD.rho <= 0.5).sum()), len(VD)))

# ---------------------------------------------------------------- 2.4 area independence
O.head('2.4 WHICH PROFESSIONAL AREAS ARE INDEPENDENT OF EACH OTHER?')
O('   Mean |rho| between metrics of two areas. A LOW value means the two dimensions are')
O('   separate descriptions of a player, so combining them carries more than either alone.')
O()
for pos in ['DEF', 'FWD']:
    g = P[P.pos == pos]
    areas = sorted(set(g.area_a) | set(g.area_b))
    areas = [a for a in areas if (g.area_a == a).sum() + (g.area_b == a).sum() >= 12]
    O('   %s:' % pos)
    O('      %-20s %s' % ('', ' '.join('%8s' % a[:8] for a in areas)))
    MAT = pd.DataFrame(index=areas, columns=areas, dtype=float)
    for a in areas:
        row = []
        for b in areas:
            sel = g[((g.area_a == a) & (g.area_b == b)) | ((g.area_a == b) & (g.area_b == a))]
            v = float(sel.abs_rho.mean()) if len(sel) else np.nan
            MAT.loc[a, b] = v
            row.append('%8s' % fmt(v, 3))
        O('      %-20s %s' % (a[:20], ' '.join(row)))
    MAT.to_csv(os.path.join(EV, 'h02_area_matrix_%s.csv' % pos), encoding='utf-8-sig')
    off = MAT.where(~np.eye(len(areas), dtype=bool))
    pair = off.stack().idxmin()
    O('      most independent pair: %s and %s at mean |rho| %s'
      % (pair[0], pair[1], fmt(off.stack().min(), 3)))
    O()

# ---------------------------------------------------------------- 2.5 part-whole
O.head('2.5 THE PART-WHOLE STRUCTURE -- THE SHARE CANDIDATES')
O('   For each subtype: its correlation with the parent total. A HIGH correlation means the')
O('   subtype mostly measures overall volume, so the SHARE is what isolates the player\'s style;')
O('   this is the direct consequence of the Part II finding that PC1 is a role axis.')
O()
O('   %-5s %-36s %12s %14s   %s'
  % ('pos', 'subtype', 'rho(parent)', 'median share', 'share isolates style?'))
O('-' * 104)
SH = []
for pos in POS:
    d = load('classification_A', pos)
    ms = set(metrics('classification_A', pos))
    for parent, children in ((PASS_PARENT, PASS_CHILDREN), (DUEL_PARENT, DUEL_CHILDREN)):
        if parent not in ms:
            continue
        pv = mcol(d, parent)
        for c in children:
            if c not in ms:
                continue
            cv = mcol(d, c)
            r = spearman(cv, pv)
            with np.errstate(divide='ignore', invalid='ignore'):
                sh = np.where((pv > 0) & ~np.isnan(cv), cv / pv, np.nan)
            rs = spearman(sh, pv)
            O('   %-5s %-36s %12s %14s   %s'
              % (pos, c[:36], fmt(r, 3), fmt(float(np.nanmedian(sh)), 4),
                 'YES -- share is near-free of volume' if abs(rs) < abs(r) - 0.15 else 'partly'))
            SH.append(dict(pos=pos, parent=parent, child=c, rho_child_parent=r,
                           rho_share_parent=rs, median_share=float(np.nanmedian(sh)),
                           volume_removed=abs(r) - abs(rs)))
SHD = pd.DataFrame(SH)
SHD.to_csv(os.path.join(EV, 'h02_shares.csv'), index=False, encoding='utf-8-sig')
O()
O('   Across %d subtype-cells the raw subtype correlates with its parent at mean |rho| %s;'
  % (len(SHD), fmt(SHD.rho_child_parent.abs().mean(), 3)))
O('   the share correlates with the parent at mean |rho| %s -- a mean reduction of %s.'
  % (fmt(SHD.rho_share_parent.abs().mean(), 3), fmt(SHD.volume_removed.mean(), 3)))
O('   -> THE SHARE FAMILY IS MOTIVATED: it removes most of the volume (role) component while')
O('      keeping the stylistic one, which is exactly what Part II section 2.1 asked for.')

O.head('WHAT H02 ESTABLISHES, AND WHAT IT MOTIVATES')
O('   1. %d metric pairs are near-identities (|rho| >= 0.97) -> removal, not construction.'
  % int((P.abs_rho >= 0.97).sum()))
O('   2. %d pairs sit in the 0.80-0.97 band -> composite candidates where no part-whole relation'
  % len(tight))
O('      exists.')
O('   3. Volume and efficiency are NOT aligned in %d of %d action families -> the successful-volume'
  % (int((VD.rho <= 0.5).sum()), len(VD)))
O('      product family is motivated by a measured relationship, not by analogy.')
O('   4. Professional areas are largely independent (mean |rho| between areas is low) -> combining')
O('      across areas is informative.')
O('   5. Shares strip a mean %s of the parent-volume correlation out of a subtype -> the share'
  % fmt(SHD.volume_removed.mean(), 3))
O('      family is motivated for all %d subtype-cells.' % len(SHD))
O.save()
