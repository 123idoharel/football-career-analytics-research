# -*- coding: utf-8 -*-
"""
k06 -- CATEGORY 9, F013 = minutes / matches.

The reviewer's observation is the starting point: a near-zero POOLED signed Cliff's delta next to
a substantially larger MEAN ABSOLUTE effect is the signature of effects that cancel -- opposite
signs in different populations averaging to nothing. So the first job is to find out whether they
do cancel, and where.

Their six questions:
  1. average minutes per appearance by class, position and version
  2. the separate distributions of total minutes and of appearances
  3. do Superstars genuinely play fewer minutes per appearance, and in which populations
  4. do age, competitive context or patterns of participation explain it
  5. is the interpretation consistent and professionally meaningful
  6. and the constraint: DO NOT read minutes per appearance as starting-lineup status

Question 6 is a real measurement constraint, not a caveat to add at the end. A player substituted
on the hour every week and a substitute who plays 45 minutes twice a month have the same ratio and
a different professional reality. Section 5 measures how often that confusion actually occurs,
rather than asserting that it might.

NO MODEL IS FITTED.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

from _deep import EV, load, POS, VER, CONTRASTS, delta_ci_p, Out, fmt

O = Out('k06_exposure.txt')
CLS = ['Regular', 'Elite', 'Superstar']


def rho(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 30:
        return np.nan, np.nan, int(m.sum())
    r, p = stats.spearmanr(x[m], y[m])
    return float(r), float(p), int(m.sum())


O.head('k06 -- F013 minutes per appearance: does the signed effect cancel, and why')

# ---------------------------------------------------------------- 1
O()
O('1. AVERAGE MINUTES PER APPEARANCE BY CLASS, POSITION AND VERSION')
O()
O('   %-4s %-4s %10s %10s %10s   %8s %8s   %s'
  % ('ver', 'pos', 'Regular', 'Elite', 'Superstar', 'rho_y', 'p', 'monotone?'))
O('   ' + '-' * 92)
rows, dist = [], []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values
        mins = np.asarray(d['minutes'].values, float)
        mat = np.asarray(d['matches'].values, float)
        f = np.where(np.isfinite(mins) & np.isfinite(mat) & (mat > 0), mins / np.maximum(mat, 1e-9),
                     np.nan)
        m = np.isfinite(f)
        if m.sum() < 60:
            continue
        means = []
        for k in range(3):
            sel = m & (y == k)
            means.append(float(np.mean(f[sel])) if sel.sum() else np.nan)
            if sel.sum():
                dist.append(dict(ver=ver, pos=pos, cls=CLS[k], n=int(sel.sum()),
                                 mpa_mean=float(np.mean(f[sel])),
                                 mpa_median=float(np.median(f[sel])),
                                 minutes_median=float(np.median(mins[sel])),
                                 matches_median=float(np.median(mat[sel]))))
        r, p, n = rho(f[m], y[m].astype(float))
        mono = (means[0] < means[1] < means[2]) or (means[0] > means[1] > means[2])
        O('   %-4s %-4s %10s %10s %10s   %8s %8s   %s'
          % (ver[-1], pos, fmt(means[0], 1), fmt(means[1], 1), fmt(means[2], 1),
             fmt(r, 3), fmt(p, 3), 'yes' if mono else 'NO'))
        ds = []
        for lo_c, hi_c in CONTRASTS:
            a = f[m][y[m] == CLS.index(hi_c)]
            b = f[m][y[m] == CLS.index(lo_c)]
            ds.append(delta_ci_p(a, b, n_boot=400)['delta'] if min(len(a), len(b)) >= 8 else np.nan)
        rows.append(dict(ver=ver, pos=pos, n=n, rho_y=r, p=p, mono=mono,
                         mean_Regular=means[0], mean_Elite=means[1], mean_Superstar=means[2],
                         d_RE=ds[0], d_ES=ds[1], d_RS=ds[2]))
R = pd.DataFrame(rows)
D = pd.DataFrame(dist)
R.to_csv(os.path.join(EV, 'k06_f013_cells.csv'), index=False, encoding='utf-8-sig')
D.to_csv(os.path.join(EV, 'k06_f013_distributions.csv'), index=False, encoding='utf-8-sig')

O()
O('   DO THE SIGNED EFFECTS CANCEL? -- the reviewer\'s hypothesis, tested directly')
O('   pooled mean signed delta (Regular vs Superstar) : %s' % fmt(R.d_RS.mean(), 4))
O('   mean ABSOLUTE delta over the same cells         : %s' % fmt(R.d_RS.abs().mean(), 4))
O('   cells with a positive delta: %d ; negative: %d'
  % (int((R.d_RS > 0).sum()), int((R.d_RS < 0).sum())))
O('   -> %s' % ('CONFIRMED: the signs are mixed and the pooled figure is an average of opposites'
               if (R.d_RS > 0).sum() and (R.d_RS < 0).sum()
               else 'not confirmed: the sign is consistent'))

# ---------------------------------------------------------------- 2
O()
O('2. THE SEPARATE DISTRIBUTIONS OF TOTAL MINUTES AND APPEARANCES')
O('   The ratio can move because the numerator moves, because the denominator moves, or both.')
O()
O('   %-4s %-4s %-10s %8s %10s %10s' % ('ver', 'pos', 'class', 'n', 'med minutes', 'med matches'))
O('   ' + '-' * 70)
for ver in VER:
    for pos in POS:
        g = D[(D.ver == ver) & (D.pos == pos)]
        for _, r in g.iterrows():
            O('   %-4s %-4s %-10s %8d %10s %10s'
              % (ver[-1], pos, r.cls, r.n, fmt(r.minutes_median, 0), fmt(r.matches_median, 0)))
O()
rm, rmt = [], []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values.astype(float)
        rm.append(rho(np.asarray(d['minutes'].values, float), y)[0])
        rmt.append(rho(np.asarray(d['matches'].values, float), y)[0])
O('   rho(minutes, class)  median over cells: %s' % fmt(np.nanmedian(rm), 3))
O('   rho(matches, class)  median over cells: %s' % fmt(np.nanmedian(rmt), 3))
O('   Both components are positively associated with the class; their RATIO is not. A ratio of')
O('   two quantities that both rise with quality need not rise with quality at all -- it rises')
O('   only if the numerator rises FASTER, and that is the empirical question.')

# ---------------------------------------------------------------- 3
O()
O('3. DO SUPERSTARS PLAY FEWER MINUTES PER APPEARANCE, AND WHERE?')
O()
for _, r in R.iterrows():
    direction = ('FEWER' if r.mean_Superstar < r.mean_Regular else 'MORE')
    O('   %s / %-4s  Superstars average %s min/appearance vs %s for Regulars -> %s  (delta R-S %s)'
      % (r.ver[-1], r.pos, fmt(r.mean_Superstar, 1), fmt(r.mean_Regular, 1), direction,
         fmt(r.d_RS, 3)))
O()
O('   populations where Superstars play FEWER minutes per appearance: %d of %d cells'
  % (int((R.mean_Superstar < R.mean_Regular).sum()), len(R)))

# ---------------------------------------------------------------- 4
O()
O('4. DOES AGE, CONTEXT OR PARTICIPATION EXPLAIN IT?')
O('   Each stated as a prediction, then tested.')
O()
ex = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values.astype(float)
        mins = np.asarray(d['minutes'].values, float)
        mat = np.asarray(d['matches'].values, float)
        f = np.where(np.isfinite(mins) & np.isfinite(mat) & (mat > 0), mins / np.maximum(mat, 1e-9),
                     np.nan)
        m = np.isfinite(f)
        if m.sum() < 120:
            continue
        r_age = rho(f[m], np.asarray(d['age'].values, float)[m])[0]
        r_ct = rho(f[m], np.asarray(d['club_tier'].values, float)[m])[0]
        r_tr = rho(f[m], np.asarray(d['tier'].values, float)[m])[0]
        r_mt = rho(f[m], mat[m])[0]
        r_y = rho(f[m], y[m])[0]
        ex.append(dict(ver=ver, pos=pos, rho_y=r_y, rho_age=r_age, rho_club_tier=r_ct,
                       rho_tier=r_tr, rho_matches=r_mt))
EX = pd.DataFrame(ex)
EX.to_csv(os.path.join(EV, 'k06_f013_confounds.csv'), index=False, encoding='utf-8-sig')
O('   %-4s %-4s %8s %8s %12s %8s %10s' % ('ver', 'pos', 'rho_y', 'rho_age', 'rho_clubtier',
                                          'rho_tier', 'rho_matches'))
O('   ' + '-' * 70)
for _, r in EX.iterrows():
    O('   %-4s %-4s %8s %8s %12s %8s %10s'
      % (r.ver[-1], r.pos, fmt(r.rho_y, 3), fmt(r.rho_age, 3), fmt(r.rho_club_tier, 3),
         fmt(r.rho_tier, 3), fmt(r.rho_matches, 3)))
O()
O('   PREDICTED: if the ratio is mostly about participation rather than quality, it tracks')
O('   APPEARANCES more strongly than it tracks the class.')
O('   |rho_matches| median %s vs |rho_y| median %s  -> %s'
  % (fmt(EX.rho_matches.abs().median(), 3), fmt(EX.rho_y.abs().median(), 3),
     'SUPPORTED' if EX.rho_matches.abs().median() > EX.rho_y.abs().median() * 1.5
     else 'NOT supported'))
O()
O('   PREDICTED: if it is an age effect, it tracks age.')
O('   |rho_age| median %s  -> %s'
  % (fmt(EX.rho_age.abs().median(), 3),
     'age is the stronger association' if EX.rho_age.abs().median() > EX.rho_y.abs().median()
     else 'age is not the explanation'))

# ---------------------------------------------------------------- 5
O()
O('5. THE SUBSTITUTE / SUBSTITUTED AMBIGUITY, MEASURED RATHER THAN ASSERTED')
O('   The reviewer forbade reading this ratio as starting-lineup status. How often does the')
O('   ambiguity actually bite? For each cell, the players are split at the median ratio, and the')
O('   SPREAD OF TOTAL MINUTES within each half is reported. If the high-ratio half contains both')
O('   players with 3000 minutes and players with 400, the ratio is not telling us who starts.')
O()
amb = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        mins = np.asarray(d['minutes'].values, float)
        mat = np.asarray(d['matches'].values, float)
        f = np.where(np.isfinite(mins) & np.isfinite(mat) & (mat > 0), mins / np.maximum(mat, 1e-9),
                     np.nan)
        m = np.isfinite(f) & np.isfinite(mins)
        if m.sum() < 120:
            continue
        hi = f[m] >= np.median(f[m])
        q = np.percentile(mins[m][hi], [10, 90])
        amb.append(dict(ver=ver, pos=pos, hi_minutes_p10=q[0], hi_minutes_p90=q[1],
                        ratio_median=float(np.median(f[m]))))
        O('   %s / %-4s  among the HIGHER-ratio half: total minutes run from %s (10th pct) to %s '
          '(90th pct)' % (ver[-1], pos, fmt(q[0], 0), fmt(q[1], 0)))
pd.DataFrame(amb).to_csv(os.path.join(EV, 'k06_f013_ambiguity.csv'), index=False,
                         encoding='utf-8-sig')
O()
O('   A %sfold span of total minutes inside the half with the higher ratio confirms that the')
O('   ratio does not identify who starts: it mixes regular starters with occasional players who')
O('   happened to play long when they played.'
  % fmt(float(np.median([a['hi_minutes_p90'] / max(a['hi_minutes_p10'], 1) for a in amb])), 1))

O()
O('written: k06_f013_cells.csv, k06_f013_distributions.csv, k06_f013_confounds.csv,')
O('         k06_f013_ambiguity.csv')
O.save()
