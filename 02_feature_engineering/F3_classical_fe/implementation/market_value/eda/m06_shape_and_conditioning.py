# -*- coding: utf-8 -*-
"""
m06 -- the shape of the relationships, and what they depend on.

Three things a marginal correlation cannot show:
  1.  the age profile, which is the dominant and plainly non-linear relationship here;
  2.  which other inputs bend, and by how much;
  3.  which relationships CHANGE with a third variable -- the only honest basis for proposing an
      interaction, as opposed to multiplying two columns and hoping.

Development rows only.  Binned profiles are read as descriptions; the career-classification study
measured the binned FORM as a feature and it predicted worse in 58 of 64 metric-cells, so no
binned or threshold feature is proposed from these profiles.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

L = M.Log('_m06.log')
L.head('m06  --  SHAPE AND CONDITIONING')

# ---------------------------------------------------------------------------------------------
L.sec('1  THE AGE PROFILE, YEAR BY YEAR')
# ---------------------------------------------------------------------------------------------
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for a in range(16, 39):
        for h in M.HORIZONS:
            m = M.target_mask(d, h) & (d.age == a)
            if m.sum() < 25:
                continue
            y = d.loc[m, 'y_%d' % h].to_numpy(float)
            rows.append(dict(pos=pos, age=a, horizon=h, n=len(y),
                             mean=float(y.mean()), median=float(np.median(y)),
                             sd=float(y.std(ddof=1))))
AG = pd.DataFrame(rows)
M.out('m06_age_profile.csv', AG)
for h in [1, 3]:
    L('  mean y_%d by age:' % h)
    L(AG[AG.horizon == h].pivot_table(index='age', columns='pos', values='mean')
      .round(3).to_string())
    L('')

L('  Where does the profile cross zero (mean y_H = 0)?')
for pos in M.POS:
    s = []
    for h in M.HORIZONS:
        p = AG[(AG.pos == pos) & (AG.horizon == h)].sort_values('age')
        cross = None
        for i in range(1, len(p)):
            if p['mean'].iloc[i - 1] > 0 >= p['mean'].iloc[i]:
                cross = p.age.iloc[i]
                break
        s.append('+%dy %s' % (h, cross if cross else 'n/a'))
    L('    %-4s %s' % (pos, ' · '.join(s)))
L('')
L('  Monotonicity of the age profile (Spearman of mean y against age):')
for pos in M.POS:
    for h in M.HORIZONS:
        p = AG[(AG.pos == pos) & (AG.horizon == h)].sort_values('age')
        if len(p) > 5:
            L('    %-4s +%dy  rho %+.3f over %d ages · curvature of the raw relation %+.4f'
              % (pos, h, M.spearman(p.age.to_numpy(float), p['mean'].to_numpy()), len(p),
                 M.curvature(*M.pair(M.load(pos, 'single'), 'age', h))))

# ---------------------------------------------------------------------------------------------
L.sec('2  WHICH OTHER INPUTS BEND?')
# ---------------------------------------------------------------------------------------------
L('  Extra rank-space variance a quadratic reading explains over a linear one. A description of')
L('  shape; no polynomial feature is proposed from it without the professional case being made')
L('  separately.')
L('')
cur = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for name in [n for n in M.inputs(pos, 'single') if n not in M.CATEGORICAL]:
        for h in M.HORIZONS:
            x, y = M.pair(d, name, h)
            if len(x) < 300:
                continue
            cur.append(dict(pos=pos, column=name, category=M.category_of(name), horizon=h,
                            n=len(x), rho=M.spearman(x, y), curvature=M.curvature(x, y)))
CU = pd.DataFrame(cur)
M.out('m06_curvature.csv', CU)
top = CU[CU.horizon == 1].sort_values('curvature', ascending=False)
L('  Largest curvature at +1y:')
for _, r in top.head(16).iterrows():
    L('    %-4s %-44s curvature %+.4f   |rho| %.3f' %
      (r['pos'], r['column'][:44], r['curvature'], abs(r['rho'])))
L('')
L('  Median curvature by category (+1y):')
L(CU[CU.horizon == 1].groupby('category').curvature.median().round(5).to_string())

# ---------------------------------------------------------------------------------------------
L.sec('3  THE CONDITIONING SCAN')
# ---------------------------------------------------------------------------------------------
L('  For each (input X, conditioner Z) the association rho(X, y_1) is re-measured inside strata')
L('  of Z. A relationship that is the same in every stratum needs no interaction; one that')
L('  changes sign or size across strata is a candidate for one. Reported as the SPREAD of rho')
L('  across strata, with the per-stratum values kept in the evidence file.')
L('')
CONDS = {'age': [(0, 21), (22, 24), (25, 27), (28, 99)],
         'tier': [(1, 2), (3, 4), (5, 6), (7, 8)],
         'club_tier': [(1, 1), (2, 2), (3, 3), (4, 4)]}
scan = []
for pos in M.POS:
    d = M.load(pos, 'single')
    #  a focused set: the economic level, exposure, and the highest-coverage metrics
    cand = (['mv_season_end_eur', 'minutes', 'matches', 'age', 'tier', 'club_tier']
            + [n for n in M.metrics(pos, 'single') if M.valid(d, n).mean() > 0.97][:30])
    for zname, bands in CONDS.items():
        zv = pd.to_numeric(d[zname], errors='coerce')
        for name in cand:
            if name == zname:
                continue
            vals, ns = [], []
            for lo, hi in bands:
                m = M.valid(d, name) & M.target_mask(d, 1) & zv.between(lo, hi)
                if m.sum() < 150:
                    vals.append(np.nan)
                    ns.append(int(m.sum()))
                    continue
                x = pd.to_numeric(d.loc[m, name], errors='coerce').to_numpy(float)
                y = d.loc[m, 'y_1'].to_numpy(float)
                ok = np.isfinite(x) & np.isfinite(y)
                vals.append(M.spearman(x[ok], y[ok]))
                ns.append(int(ok.sum()))
            v = np.array(vals, float)
            if np.isfinite(v).sum() < 3:
                continue
            scan.append(dict(pos=pos, column=name, conditioner=zname,
                             rho_overall=M.spearman(*M.pair(d, name, 1)),
                             spread=float(np.nanmax(v) - np.nanmin(v)),
                             sign_flip=bool(np.nanmax(v) > 0.02 and np.nanmin(v) < -0.02),
                             **{('rho_%d' % i): v[i] for i in range(len(v))},
                             **{('n_%d' % i): ns[i] for i in range(len(ns))}))
SC = pd.DataFrame(scan)
M.out('m06_conditioning.csv', SC)
L('  %d (input x conditioner x position) scans.' % len(SC))
L('')
for zname in CONDS:
    s = SC[SC.conditioner == zname]
    L('  conditioner %-10s median spread %.4f · sign flips %d of %d'
      % (zname, s.spread.median(), int(s.sign_flip.sum()), len(s)))
L('')
L('  The largest conditioning effects:')
for _, r in SC.sort_values('spread', ascending=False).head(18).iterrows():
    L('    %-4s %-34s by %-10s overall %+.3f  strata %s' %
      (r['pos'], r['column'][:34], r['conditioner'], r['rho_overall'],
       ' '.join('%+.3f' % r['rho_%d' % i] if pd.notna(r['rho_%d' % i]) else '  .   '
                for i in range(4))))

# ---------------------------------------------------------------------------------------------
L.sec('4  THE FOUR PROFESSIONALLY MOTIVATED CONDITIONALS, STATED AND TESTED')
# ---------------------------------------------------------------------------------------------
L('  Each is a claim about the transfer market made BEFORE looking, then measured.')
L('')


def cell_table(d, arow, acol, h=1):
    """Mean target in a two-way stratification, with counts."""
    out = []
    for la, (alo, ahi) in arow:
        for lb, (blo, bhi) in acol:
            m = (M.target_mask(d, h) & d[arow_col].between(alo, ahi)
                 & pd.to_numeric(d[acol_col], errors='coerce').between(blo, bhi))
            if m.sum() < 40:
                out.append((la, lb, np.nan, int(m.sum())))
                continue
            out.append((la, lb, float(d.loc[m, 'y_%d' % h].mean()), int(m.sum())))
    return out


AGE_B = [('<=21', (0, 21)), ('22-24', (22, 24)), ('25-27', (25, 27)), ('28+', (28, 99))]
claims = []

#  claim 1: the value a player already has matters differently at different ages
L('  (1) "A high valuation is a stronger brake on future growth for an older player than for a')
L('      younger one" -- because a young expensive player is priced on expectation.')
for pos in M.POS:
    d = M.load(pos, 'single')
    arow_col, acol_col = 'age', 'mv_season_end_eur'
    qs = pd.to_numeric(d.mv_season_end_eur, errors='coerce').quantile([0, .25, .5, .75, 1]).values
    VAL_B = [('q1', (qs[0], qs[1])), ('q2', (qs[1], qs[2])),
             ('q3', (qs[2], qs[3])), ('q4', (qs[3], qs[4] * 1.01))]
    L('    %s' % pos)
    for la, (alo, ahi) in AGE_B:
        line, rhos = [], []
        for lb, (blo, bhi) in VAL_B:
            m = (M.target_mask(d, 1) & d.age.between(alo, ahi)
                 & pd.to_numeric(d.mv_season_end_eur, errors='coerce').between(blo, bhi))
            line.append('%s %+.3f (n=%d)' % (lb, d.loc[m, 'y_1'].mean() if m.sum() > 40
                                             else float('nan'), int(m.sum())))
        #  the within-band association itself
        m = M.target_mask(d, 1) & d.age.between(alo, ahi)
        x = np.log(pd.to_numeric(d.loc[m, 'mv_season_end_eur'], errors='coerce')
                   .clip(lower=1).to_numpy(float))
        y = d.loc[m, 'y_1'].to_numpy(float)
        ok = np.isfinite(x) & np.isfinite(y)
        rho = M.spearman(x[ok], y[ok])
        claims.append(dict(claim='value_brake_by_age', pos=pos, stratum=la, n=int(ok.sum()),
                           statistic=rho))
        L('      age %-6s rho(log MV_end, y_1) %+.4f   %s' % (la, rho, ' · '.join(line)))

#  claim 2: playing time matters more for the young
L('')
L('  (2) "Playing time is evidence of trajectory for a young player and merely a description of')
L('      role for an established one."')
for pos in M.POS:
    d = M.load(pos, 'single')
    out = []
    for la, (alo, ahi) in AGE_B:
        m = M.target_mask(d, 1) & d.age.between(alo, ahi) & M.valid(d, 'minutes')
        x = pd.to_numeric(d.loc[m, 'minutes'], errors='coerce').to_numpy(float)
        y = d.loc[m, 'y_1'].to_numpy(float)
        ok = np.isfinite(x) & np.isfinite(y)
        rho = M.spearman(x[ok], y[ok]) if ok.sum() > 150 else np.nan
        claims.append(dict(claim='minutes_by_age', pos=pos, stratum=la, n=int(ok.sum()),
                           statistic=rho))
        out.append('%s %+.3f' % (la, rho))
    L('    %-4s %s' % (pos, ' · '.join(out)))

#  claim 3: competitive level conditions the value of performance
L('')
L('  (3) "The same performance means more in a stronger division."  Measured as the association')
L('      of a position-appropriate headline metric with y_1 inside tier groups.')
HEAD = {'GK': 'Save rate, %', 'DEF': 'Successful defensive actions per 90',
        'MID': 'Accurate passes, %', 'FWD': 'Goals per 90'}
for pos in M.POS:
    d = M.load(pos, 'single')
    nm = HEAD[pos]
    if nm not in d.columns:
        continue
    out = []
    for lo, hi in [(1, 2), (3, 4), (5, 6), (7, 8)]:
        m = M.valid(d, nm) & M.target_mask(d, 1) & d.tier.between(lo, hi)
        x = pd.to_numeric(d.loc[m, nm], errors='coerce').to_numpy(float)
        y = d.loc[m, 'y_1'].to_numpy(float)
        ok = np.isfinite(x) & np.isfinite(y)
        rho = M.spearman(x[ok], y[ok]) if ok.sum() > 150 else np.nan
        claims.append(dict(claim='metric_by_tier', pos=pos, stratum='t%d-%d' % (lo, hi),
                           n=int(ok.sum()), statistic=rho))
        out.append('t%d-%d %+.3f' % (lo, hi, rho))
    L('    %-4s %-34s %s' % (pos, nm[:34], ' · '.join(out)))

#  claim 4: within-season value movement
L('')
L('  (4) "A valuation that already moved this season keeps moving."  Measured where both')
L('      economic inputs are observed.')
for pos in M.POS:
    d = M.load(pos, 'single')
    m = (M.valid(d, 'mv_season_end_eur') & M.valid(d, 'mv_season_start_eur')
         & M.target_mask(d, 1))
    a = pd.to_numeric(d.loc[m, 'mv_season_end_eur'], errors='coerce').to_numpy(float)
    b = pd.to_numeric(d.loc[m, 'mv_season_start_eur'], errors='coerce').to_numpy(float)
    y = d.loc[m, 'y_1'].to_numpy(float)
    ok = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0) & np.isfinite(y)
    within = np.log(a[ok]) - np.log(b[ok])
    rho = M.spearman(within, y[ok])
    claims.append(dict(claim='within_season_momentum', pos=pos, stratum='all',
                       n=int(ok.sum()), statistic=rho))
    L('    %-4s n %5d · rho(within-season log change, y_1) %+.4f · median within-season change '
      '%+.4f' % (pos, ok.sum(), rho, float(np.median(within))))
    for h in [2, 3]:
        m2 = (M.valid(d, 'mv_season_end_eur') & M.valid(d, 'mv_season_start_eur')
              & M.target_mask(d, h))
        a2 = pd.to_numeric(d.loc[m2, 'mv_season_end_eur'], errors='coerce').to_numpy(float)
        b2 = pd.to_numeric(d.loc[m2, 'mv_season_start_eur'], errors='coerce').to_numpy(float)
        y2 = d.loc[m2, 'y_%d' % h].to_numpy(float)
        ok2 = np.isfinite(a2) & np.isfinite(b2) & (a2 > 0) & (b2 > 0) & np.isfinite(y2)
        r2 = M.spearman(np.log(a2[ok2]) - np.log(b2[ok2]), y2[ok2])
        claims.append(dict(claim='within_season_momentum', pos=pos, stratum='+%dy' % h,
                           n=int(ok2.sum()), statistic=r2))
        L('         +%dy  n %5d · rho %+.4f' % (h, ok2.sum(), r2))
CL = pd.DataFrame(claims)
M.out('m06_claims.csv', CL)

L('')
L('=' * 104)
L('   m06 complete')
L('=' * 104)
L.save()
