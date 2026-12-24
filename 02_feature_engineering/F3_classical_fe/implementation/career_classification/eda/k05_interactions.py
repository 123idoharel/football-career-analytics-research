# -*- coding: utf-8 -*-
"""
k05 -- CATEGORY 6, THE FOUR CROSS-CATEGORY PRODUCTS.

The reviewer asked seven things of each product and raised one specific objection. The objection
is the organising question of this file:

    "Tier 1 represents a stronger competitive environment. Multiplying minutes by the numerical
     tier may produce a larger value for a player with greater exposure in a weaker environment."

That is correct, and it is a property of the construction, not of the data -- so it is settled by
arithmetic (section 2) rather than by measurement. What measurement can settle is whether the
interaction the product encodes is EMPIRICALLY MOTIVATED, which is section 4: does the
relationship between the original variable and the class actually differ across tiers?

Sections, following the reviewer's numbering:
  1. exact definition and the coding of each tier variable
  2. worked numerical examples, and WHAT A LARGER PRODUCT MEANS -- including the collision
  3. how much ambiguity the collision actually causes, measured
  4. the conditional relationship of each original variable within each tier       <- the evidence
  5. whether those conditional relationships motivate an interaction
  6. the product compared with its own components
  7. the club_tier spacing problem, carried forward from the previous round

NO MODEL IS FITTED. Stratified rank statistics and class rates only.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

from _deep import EV, load, POS, VER, Out, fmt

O = Out('k05_interactions.txt')
PRODUCTS = [('F007', 'age', 'tier'), ('F008', 'age', 'club_tier'),
            ('NEW1', 'minutes', 'tier'), ('F039', 'minutes', 'club_tier')]
CLS = ['Regular', 'Elite', 'Superstar']


def rho(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 30:
        return np.nan, np.nan, int(m.sum())
    r, p = stats.spearmanr(x[m], y[m])
    return float(r), float(p), int(m.sum())


O.head('k05 -- CATEGORY 6: the four cross-category products')

# ---------------------------------------------------------------- 1
O()
O('1. EXACT DEFINITIONS AND THE CODING OF THE TIER VARIABLES')
O()
d0 = load('classification_B', 'MID')
for v in ['tier', 'club_tier']:
    vals = sorted(set(np.asarray(d0[v].values, float)[np.isfinite(d0[v].values)]))
    O('   %-11s takes %s   -- LOWER IS STRONGER (1 = strongest)' % (v, [int(x) for x in vals]))
O('   age         years at the season midpoint')
O('   minutes     league minutes played in the season')
O()
for cid, a, b in PRODUCTS:
    O('   %-5s = %s x %s' % (cid, a, b))

# ---------------------------------------------------------------- 2
O()
O('2. WORKED EXAMPLES, AND WHAT A LARGER PRODUCT MEANS')
O('   The reviewer\'s objection, stated as arithmetic rather than as a measurement:')
O()
O('   %-34s %8s %6s %10s' % ('player', 'minutes', 'tier', 'product'))
O('   ' + '-' * 62)
ex = [('heavy starter, STRONGEST league', 3000, 1), ('heavy starter, weaker league', 3000, 2),
      ('rotation player, STRONGEST league', 1500, 1), ('rotation player, weaker league', 1500, 2)]
for nm, mn, t in ex:
    O('   %-34s %8d %6d %10d' % (nm, mn, t, mn * t))
O()
O('   THE COLLISION IS EXACT: 3000 x 1 = 1500 x 2 = 3000. A full season in the strongest league')
O('   and a half season in a weaker one receive the SAME value of NEW1. The product is therefore')
O('   NOT an ordering of players by quality, and must never be read as one.')
O()
O('   What a larger product means, stated precisely: with minutes held fixed the product rises')
O('   as the environment WEAKENS; with tier held fixed it rises as exposure grows. On its own it')
O('   confounds the two. Its legitimate role is different -- carried ALONGSIDE both components, a')
O('   linear model reads the product\'s coefficient as the amount by which the minutes slope')
O('   DIFFERS between tiers. That is the only thing it is being asked to express. Reading it as a')
O('   standalone quality score is the error the collision above makes visible.')
O()
O('   The same collision afflicts F039 (club_tier has four levels, so 4x more of it), and F007')
O('   and F008 in the age direction: age 30 in tier 1 and age 15 in tier 2 both give 30.')

# ---------------------------------------------------------------- 3
O()
O('3. HOW MUCH AMBIGUITY THE COLLISION CAUSES IN THE ACTUAL DATA')
O('   For each product, players are placed in deciles of the product. Within a decile the product')
O('   is nearly constant, so any remaining variation in class rate is variation the product does')
O('   NOT capture. A large within-decile spread in the Superstar rate means the product alone')
O('   orders players poorly -- which is the collision, measured.')
O()
amb = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values
        for cid, a, b in PRODUCTS:
            x = np.asarray(d[a].values, float) * np.asarray(d[b].values, float)
            av, bv = np.asarray(d[a].values, float), np.asarray(d[b].values, float)
            m = np.isfinite(x)
            if m.sum() < 200:
                continue
            q = pd.qcut(pd.Series(x[m]), 10, labels=False, duplicates='drop')
            fr = pd.DataFrame(dict(q=q, sup=(y[m] == 2).astype(float), a=av[m], b=bv[m]))
            g = fr.groupby('q').agg(n=('sup', 'size'), sup=('sup', 'mean'),
                                    a_lo=('a', 'min'), a_hi=('a', 'max'))
            # within-decile spread of the component, relative to its full range
            rel = float(np.mean((g.a_hi - g.a_lo))) / (np.nanmax(av) - np.nanmin(av) + 1e-12)
            amb.append(dict(ver=ver, pos=pos, id=cid, decile_sup_min=float(g.sup.min()),
                            decile_sup_max=float(g.sup.max()),
                            component_span_within_decile=rel))
AMB = pd.DataFrame(amb)
O('   %-5s  %28s  %s' % ('id', 'mean within-decile span of the', 'what it means'))
O('   %-5s  %28s' % ('', 'first component, as a share of'))
O('   %-5s  %28s' % ('', 'its full range'))
O('   ' + '-' * 86)
for cid, g in AMB.groupby('id'):
    v = float(g.component_span_within_decile.mean())
    O('   %-5s  %28s  %s' % (cid, fmt(v, 3),
                             'the component still varies widely at a fixed product'
                             if v > 0.25 else 'the product nearly pins the component down'))
AMB.to_csv(os.path.join(EV, 'k05_ambiguity.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 4
O()
O('4. THE CONDITIONAL RELATIONSHIP -- THE ONLY THING THAT CAN MOTIVATE AN INTERACTION')
O('   For each product, the association between the ORIGINAL variable and the class is measured')
O('   SEPARATELY INSIDE each tier. An interaction is motivated when those associations genuinely')
O('   differ: that is what a product term lets a linear model express and what no pair of main')
O('   effects can express on its own.')
O()
O('   Bootstrap intervals are reported because a difference of two noisy slopes is noisier than')
O('   either. Where the intervals overlap, the interaction is SUGGESTED, not established.')
O()
cond = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values.astype(float)
        for cid, a, b in PRODUCTS:
            av = np.asarray(d[a].values, float)
            bv = np.asarray(d[b].values, float)
            levels = sorted(set(bv[np.isfinite(bv)]))
            per = []
            for t in levels:
                sel = (bv == t) & np.isfinite(av)
                if sel.sum() < 60:
                    continue
                r, p_, n = rho(av[sel], y[sel])
                # bootstrap the within-tier rho
                rs = []
                rng = np.random.default_rng(12345)
                idx = np.where(sel)[0]
                for _ in range(400):
                    s = rng.choice(idx, len(idx), replace=True)
                    rr, _ = stats.spearmanr(av[s], y[s])
                    rs.append(rr)
                per.append((int(t), r, p_, n, float(np.percentile(rs, 2.5)),
                            float(np.percentile(rs, 97.5))))
            if len(per) < 2:
                continue
            lo_t, hi_t = per[0], per[-1]
            disjoint = (lo_t[5] < hi_t[4]) or (hi_t[5] < lo_t[4])
            spread = max(x[1] for x in per) - min(x[1] for x in per)
            cond.append(dict(ver=ver, pos=pos, id=cid, var=a, by=b, spread=spread,
                             disjoint=disjoint,
                             detail=';'.join('t%d:%.3f[%.3f,%.3f]n%d' % (x[0], x[1], x[4], x[5], x[3])
                                             for x in per)))
            O('   %-4s %-4s %-5s  rho(%s, class) by %s:' % (ver[-1], pos, cid, a, b))
            for t, r, p_, n, lo, hi in per:
                O('        tier %d: %7s  [%7s, %7s]  p %s  n=%d'
                  % (t, fmt(r, 3), fmt(lo, 3), fmt(hi, 3), fmt(p_, 3), n))
            O('        spread across tiers = %s ; extreme intervals %s'
              % (fmt(spread, 3), 'DISJOINT' if disjoint else 'overlap'))
CD = pd.DataFrame(cond)
CD.to_csv(os.path.join(EV, 'k05_conditional.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 5
O()
O('5. DO THE CONDITIONAL RELATIONSHIPS MOTIVATE THE INTERACTION?')
O()
O('   %-5s %-9s %6s %9s %9s  %s' % ('id', 'variable', 'cells', 'median', 'disjoint', 'reading'))
O('   %-5s %-9s %6s %9s %9s' % ('', '', '', 'spread', 'intervals'))
O('   ' + '-' * 86)
for cid, g in CD.groupby('id'):
    nd = int(g.disjoint.sum())
    med = float(g.spread.median())
    read = ('established in some cells' if nd >= 2 else
            'suggested, not established' if med > 0.08 else 'no conditional difference')
    O('   %-5s %-9s %6d %9s %9s  %s'
      % (cid, g['var'].iloc[0], len(g), fmt(med, 3), '%d of %d' % (nd, len(g)), read))

# ---------------------------------------------------------------- 6
O()
O('6. THE PRODUCT COMPARED WITH ITS COMPONENTS')
O('   On identical valid rows, in every cell.')
O()
cmp_rows = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values.astype(float)
        for cid, a, b in PRODUCTS:
            av, bv = np.asarray(d[a].values, float), np.asarray(d[b].values, float)
            x = av * bv
            m = np.isfinite(x) & np.isfinite(av) & np.isfinite(bv)
            if m.sum() < 60:
                continue
            rp, pp, n = rho(x[m], y[m])
            ra, _, _ = rho(av[m], y[m])
            rb, _, _ = rho(bv[m], y[m])
            rxa, _, _ = rho(x[m], av[m])
            rxb, _, _ = rho(x[m], bv[m])
            cmp_rows.append(dict(ver=ver, pos=pos, id=cid, n=n, rho_prod=rp, rho_a=ra, rho_b=rb,
                                 rho_prod_a=rxa, rho_prod_b=rxb,
                                 gain_over_best=abs(rp) - max(abs(ra), abs(rb))))
CMP = pd.DataFrame(cmp_rows)
CMP.to_csv(os.path.join(EV, 'k05_product_vs_components.csv'), index=False, encoding='utf-8-sig')
O('   %-5s %8s %8s %8s   %9s %9s   %s' % ('id', 'rho_prod', 'rho_a', 'rho_b',
                                           'rho(p,a)', 'rho(p,b)', 'cells where |rho_p| is largest'))
O('   ' + '-' * 96)
for cid, g in CMP.groupby('id'):
    O('   %-5s %8s %8s %8s   %9s %9s   %d of %d'
      % (cid, fmt(g.rho_prod.median(), 3), fmt(g.rho_a.median(), 3), fmt(g.rho_b.median(), 3),
         fmt(g.rho_prod_a.median(), 3), fmt(g.rho_prod_b.median(), 3),
         int((g.gain_over_best > 0).sum()), len(g)))
O()
O('   rho(product, first component) is the number that matters here: where it is near 1 the')
O('   product is close to a rescaling of that component and carries little that is new on its')
O('   own -- its value, if any, is as an interaction basis rather than as a quantity.')

# ---------------------------------------------------------------- 6b
O()
O('6b. WHY EACH PRODUCT TRACKS ONE COMPONENT SO CLOSELY -- the mechanism, predicted then tested')
O()
O('    A product of two variables is numerically dominated by whichever varies MORE IN RELATIVE')
O('    TERMS. age spans roughly 16-40 around a mean near 25, so it varies by a few per cent;')
O('    club_tier spans 1-4 and minutes span nearly 0-3400, so they vary by much more. The')
O('    product then moves almost entirely with the wider-varying factor.')
O()
O('    PREDICTED BEFORE MEASURING: in each product, rho(product, component) is larger for the')
O('    component with the larger coefficient of variation, in every cell.')
O()
cv_rows = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        for cid, a, b in PRODUCTS:
            av, bv = np.asarray(d[a].values, float), np.asarray(d[b].values, float)
            m = np.isfinite(av) & np.isfinite(bv)
            if m.sum() < 60:
                continue
            cva = float(np.std(av[m]) / abs(np.mean(av[m])))
            cvb = float(np.std(bv[m]) / abs(np.mean(bv[m])))
            x = av * bv
            ra, _ = stats.spearmanr(x[m], av[m])
            rb, _ = stats.spearmanr(x[m], bv[m])
            cv_rows.append(dict(ver=ver, pos=pos, id=cid, a=a, b=b, cv_a=cva, cv_b=cvb,
                                rho_x_a=float(ra), rho_x_b=float(rb),
                                wider=a if cva > cvb else b,
                                tracked=a if abs(ra) > abs(rb) else b))
CV = pd.DataFrame(cv_rows)
CV['agrees'] = CV.wider == CV.tracked
CV.to_csv(os.path.join(EV, 'k05_domination.csv'), index=False, encoding='utf-8-sig')
O('    %-5s %-9s %-11s %7s %7s  %-11s %-11s' % ('id', 'component a', 'component b', 'CV(a)',
                                                 'CV(b)', 'wider varies', 'product tracks'))
O('    ' + '-' * 86)
for cid, g in CV.groupby('id'):
    r = g.iloc[0]
    O('    %-5s %-9s %-11s %7s %7s  %-11s %-11s  %d of %d cells agree'
      % (cid, r['a'], r['b'], fmt(g.cv_a.median(), 3), fmt(g.cv_b.median(), 3),
         g.wider.mode().iloc[0], g.tracked.mode().iloc[0], int(g.agrees.sum()), len(g)))
O()
O('    -> %s: the prediction holds in %d of %d cells overall.'
  % ('SUPPORTED' if CV.agrees.mean() > 0.9 else 'PARTLY SUPPORTED',
     int(CV.agrees.sum()), len(CV)))
O()
O('    This is a property of the arithmetic, not of football. The usual remedy is to centre each')
O('    factor before multiplying, which removes the domination and makes the product a clean')
O('    interaction. CENTRING IS NOT AVAILABLE HERE: it subtracts a population mean, and the brief')
O('    excludes population-based transformations at this stage. The products must therefore be')
O('    judged as raw products, and as raw products they are largely restatements of their wider')
O('    factor.')

# ---------------------------------------------------------------- 7
O()
O('7. THE club_tier SPACING PROBLEM, CARRIED FORWARD')
O('   F008 and F039 multiply by club_tier, which treats the four levels as EQUALLY SPACED.')
O('   Measured in the previous round and unchanged: the Superstar rate by club tier is')
O('   0.126 / 0.050 / 0.019 / 0.013, so the 1->2 step is about 3.6x each later step. The')
O('   equal-spacing assumption is false in the data. The approved Club Tier resource is')
O('   preserved exactly as it stands, with its retrospective limitation; the issue is only how')
O('   the four labels enter an arithmetic product. F007 and NEW1 are free of this because tier')
O('   is binary, where no spacing assumption exists.')
sr = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        ct = np.asarray(d['club_tier'].values, float)
        for t in sorted(set(ct[np.isfinite(ct)])):
            sel = ct == t
            if sel.sum() >= 40:
                sr.append(dict(ver=ver, pos=pos, club_tier=int(t), n=int(sel.sum()),
                               sup_rate=float((d.y.values[sel] == 2).mean())))
SR = pd.DataFrame(sr)
SR.to_csv(os.path.join(EV, 'k05_clubtier_spacing.csv'), index=False, encoding='utf-8-sig')
O()
O('   pooled over the cells measured here:')
for t, g in SR.groupby('club_tier'):
    O('      club tier %d: Superstar rate %s  (n=%d across %d cells)'
      % (t, fmt(float((g.sup_rate * g.n).sum() / g.n.sum()), 4), int(g.n.sum()), len(g)))

O()
O('written: k05_ambiguity.csv, k05_conditional.csv, k05_product_vs_components.csv,')
O('         k05_clubtier_spacing.csv')
O.save()
