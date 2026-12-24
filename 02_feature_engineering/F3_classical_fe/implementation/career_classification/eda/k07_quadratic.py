# -*- coding: utf-8 -*-
"""
k07 -- CATEGORY 10, THE QUADRATIC REPRESENTATIONS.

The reviewer stated the methodological constraint exactly:

    "Ordinary rank correlations and Cliff's Delta cannot independently justify squaring a
     non-negative variable because squaring preserves its rank ordering."

All three variables here (xG per 90, Shots per 90, age) are non-negative, so x^2 is a strictly
monotone transform of x and EVERY rank statistic is identical for the two. k01 asserts that
equality rather than reporting it. What remains, and all that remains, is the SHAPE of the
relationship: a squared term earns its place only if the class rate does not move evenly with x.

So this file fits nothing and ranks nothing. It reports:

  1. the empirical class rate across equal-count bins of x, with Wilson intervals, for EVERY
     outfield position (the reviewer asked for all of them, not forwards alone) and for age in
     every position
  2. the shape of each curve, classified from the binned rates by three readable descriptors:
       - where the peak falls (an interior peak is the signature of a genuine optimum)
       - how many times the direction of travel changes (monotone, one turn, or noisy)
       - whether the first and last steps differ in size (the signature of curvature without a
         turning point: accelerating or saturating)
  3. whether the shape is consistent across positions, which is what decides whether a COMMON
     OUTFIELD CONSTRUCTION is justified or a position-specific one is needed
  4. a per-candidate verdict

A WARNING THE SHAPE READING NEEDS. With roughly 2% Superstars, a bin of 100 players holds about
two of them. A single player moving between bins can invent or destroy an "interior peak". Every
curve is therefore printed with its interval, and no turn is called real unless the peak bin's
interval excludes the terminal bin's point estimate.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

from _deep import EV, load, POS, VER, Out, fmt

O = Out('k07_quadratic.txt')
OUTFIELD = ['DEF', 'MID', 'FWD']
CAND = [('Q_XG', 'xG per 90', OUTFIELD), ('Q_SH', 'Shots per 90', OUTFIELD),
        ('Q_AGE', 'age', POS)]
NBIN = 8


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def convexity(rates):
    """How far the curve bends away from the straight line joining its endpoints.

    The earlier descriptor compared the first and last STEP, which fails whenever a step is
    exactly zero -- and with ~2% Superstars a zero step is common, so a clearly convex curve was
    being labelled "even". This instead compares the whole curve with its own chord:

        negative -> the curve sits BELOW the chord  -> CONVEX  (accelerating: a late surge)
        positive -> the curve sits ABOVE the chord  -> CONCAVE (saturating: an early rise)

    It is normalised by the curve's own range, so it is comparable across cells, and it is
    exactly the property a squared term exists to express.
    """
    r = np.asarray(rates, float)
    ok = np.isfinite(r)
    if ok.sum() < 4:
        return np.nan
    idx = np.arange(len(r), dtype=float)
    chord = np.interp(idx, [idx[ok][0], idx[ok][-1]], [r[ok][0], r[ok][-1]])
    rng = np.nanmax(r) - np.nanmin(r)
    if rng <= 0:
        return np.nan
    return float(np.nanmean(r[ok] - chord[ok]) / rng)


def boot_convexity(xv, yv, nbin, n_boot=400, seed=20261220):
    """A bootstrap interval for the convexity, because the bin counts here are tiny."""
    rng = np.random.default_rng(seed)
    n = len(xv)
    out = []
    for _ in range(n_boot):
        s = rng.integers(0, n, n)
        try:
            q = pd.qcut(pd.Series(xv[s]), nbin, labels=False, duplicates='drop')
        except ValueError:
            continue
        rr = []
        for b in range(int(np.nanmax(q)) + 1):
            sel = q.values == b
            rr.append((yv[s][sel] == 2).mean() if sel.sum() else np.nan)
        c = convexity(rr)
        if np.isfinite(c):
            out.append(c)
    if len(out) < 50:
        return (np.nan, np.nan)
    return (float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)))


def shape_of(rates, los, his, conv, clo, chi):
    """Classify a binned curve from its direction and its convexity."""
    r = np.asarray(rates, float)
    k = int(np.nanargmax(r))
    d = np.diff(r[np.isfinite(r)])
    sg = np.sign(d)
    sg = sg[sg != 0]
    turns = int((np.diff(sg) != 0).sum()) if len(sg) > 1 else 0
    interior = 0 < k < len(r) - 1
    real_turn = bool(interior and np.isfinite(los[k]) and los[k] > r[-1])
    rising = np.isfinite(r[0]) and np.isfinite(r[-1]) and r[-1] > r[0]
    direction = 'rising' if rising else 'falling'
    # convexity is only called when its interval excludes zero
    if np.isfinite(clo) and np.isfinite(chi) and (clo > 0 or chi < 0):
        bend = 'accelerating' if conv < 0 else 'saturating'
    else:
        bend = 'no resolvable bend'
    if real_turn:
        return 'interior peak', k, turns, real_turn, bend
    return '%s, %s' % (direction, bend), k, turns, real_turn, bend


rows, binrows = [], []
O.head('k07 -- CATEGORY 10: do the data actually show a non-linear relationship?')
O()
O('   Equal-count bins of x. The figure is the share of that bin which is Superstar, with a')
O('   95% Wilson interval. Rank statistics are absent by design: they are identical for x and')
O('   x^2 and therefore cannot bear on the question.')

for cid, var, poslist in CAND:
    O()
    O('=' * 104)
    O('%s  --  %s squared' % (cid, var))
    O('=' * 104)
    for ver in VER:
        for pos in poslist:
            d = load(ver, pos)
            if var not in d.columns:
                continue
            x = np.asarray(d[var].values, float)
            y = d.y.values
            m = np.isfinite(x)
            if m.sum() < 200:
                continue
            xv, yv = x[m], y[m]
            try:
                q = pd.qcut(pd.Series(xv), NBIN, labels=False, duplicates='drop')
            except ValueError:
                continue
            rates, los, his, ns, mids = [], [], [], [], []
            for b in range(int(np.nanmax(q)) + 1):
                sel = q.values == b
                n = int(sel.sum())
                k = int((yv[sel] == 2).sum())
                lo, hi = wilson(k, n)
                rates.append(k / n if n else np.nan)
                los.append(lo)
                his.append(hi)
                ns.append(n)
                mids.append(float(np.median(xv[sel])))
                binrows.append(dict(ver=ver, pos=pos, id=cid, var=var, bin=b, n=n, n_sup=k,
                                    rate=k / n if n else np.nan, lo=lo, hi=hi,
                                    x_median=float(np.median(xv[sel]))))
            conv = convexity(rates)
            clo, chi = boot_convexity(xv, yv, NBIN)
            lab, pk, turns, real, bend = shape_of(rates, los, his, conv, clo, chi)
            O()
            O('   %s / %-4s   n=%d   shape: %s' % (ver[-1], pos, m.sum(), lab.upper()))
            O('      x median : %s' % '  '.join('%7s' % fmt(v, 2) for v in mids))
            O('      Sup rate : %s' % '  '.join('%7s' % fmt(v, 3) for v in rates))
            O('      95%% lo   : %s' % '  '.join('%7s' % fmt(v, 3) for v in los))
            O('      95%% hi   : %s' % '  '.join('%7s' % fmt(v, 3) for v in his))
            O('      n        : %s' % '  '.join('%7d' % v for v in ns))
            O('      peak bin %d of %d, direction changes %d, peak clears the top bin: %s'
              % (pk + 1, len(rates), turns, 'YES' if real else 'no'))
            O('      convexity %s  95%% [%s, %s]  -> %s'
              % (fmt(conv, 3), fmt(clo, 3), fmt(chi, 3), bend))
            rows.append(dict(ver=ver, pos=pos, id=cid, var=var, n=int(m.sum()), curve=lab,
                             peak_bin=pk + 1, nbins=len(rates), turns=turns, real_turn=real,
                             rate_first=rates[0], rate_peak=rates[pk], rate_last=rates[-1],
                             convexity=conv, conv_lo=clo, conv_hi=chi, bend=bend))

R = pd.DataFrame(rows)
B = pd.DataFrame(binrows)
R.to_csv(os.path.join(EV, 'k07_shapes.csv'), index=False, encoding='utf-8-sig')
B.to_csv(os.path.join(EV, 'k07_bins.csv'), index=False, encoding='utf-8-sig')

O()
O('=' * 104)
O('3. IS THE SHAPE CONSISTENT ACROSS POSITIONS? -- this is what decides common vs position-specific')
O('=' * 104)
O()
for cid, g in R.groupby('id'):
    O('   %s:' % cid)
    for pos, gg in g.groupby('pos'):
        shapes = list(gg['curve'])
        agree = len(set(shapes)) == 1
        O('      %-4s  A: %-28s  B: %-28s  %s'
          % (pos, shapes[0][:28], shapes[1][:28] if len(shapes) > 1 else '-',
             'consistent' if agree else 'DIFFERS BETWEEN VERSIONS'))
    allshapes = set(g['curve'])
    O('      -> %d distinct shapes across %d cells%s'
      % (len(allshapes), len(g),
         '; a common outfield construction is defensible' if len(allshapes) <= 2
         else '; the shape is not common across positions'))
    O()

O('=' * 104)
O('4. VERDICTS')
O('=' * 104)
O()
O('   A squared term is justified only where the class rate genuinely does not move evenly with x.')
O('   "No resolvable bend" means the convexity interval includes zero -- a linear term already')
O('   describes the relationship as well as the data can distinguish, and the square is')
O('   redundant. A bend is only named where its bootstrap interval EXCLUDES zero.')
O()
O('   %-6s %-9s %7s %9s %9s  %s' % ('id', 'variable', 'cells', 'real', 'accel/', 'verdict'))
O('   %-6s %-9s %7s %9s %9s' % ('', '', '', 'turns', 'saturate'))
O('   ' + '-' * 96)
for cid, g in R.groupby('id'):
    nreal = int(g.real_turn.sum())
    ncurve = int(g['bend'].str.contains('accelerat|saturat').sum())
    # THE UNIT IS THE POSITION, NOT THE CELL. With two versions of each position, "2 of 6 cells"
    # can mean one position bending in BOTH versions -- the strongest pattern available -- or two
    # unrelated cells. Those are not the same evidence, so they are counted separately.
    bend_both, bend_one = [], []
    for pos, gg in g.groupby('pos'):
        nb = int(gg['bend'].str.contains('accelerat|saturat').sum())
        if nb == len(gg) and len(gg) == 2:
            bend_both.append(pos)
        elif nb > 0:
            bend_one.append(pos)
    npos = g.pos.nunique()
    if bend_both and len(bend_both) == npos:
        v = 'RETAIN for all positions -- a bend in both versions everywhere'
    elif bend_both:
        v = 'RETAIN for %s only -- a bend in BOTH versions there, none elsewhere' % '/'.join(bend_both)
    elif bend_one:
        v = 'RECONSIDER -- a bend in one version only, in %s' % '/'.join(bend_one)
    else:
        v = 'EXCLUDE -- no cell shows a resolvable bend; the relationship is even'
    O('   %-6s %-9s %7d %9d %9d  %s'
      % (cid, g['var'].iloc[0], len(g), nreal, ncurve, v))
    O('          shapes observed: %s' % '; '.join('%s x%d' % (k, v2)
                                                  for k, v2 in g['curve'].value_counts().items()))
    if bend_both:
        O('          bends in BOTH versions: %s' % ', '.join(bend_both))
    if bend_one:
        O('          bends in ONE version only: %s' % ', '.join(bend_one))
O()
O('   Excluded by the reviewer and not measured here: xG against squared for goalkeepers.')
O()
O('written: k07_shapes.csv, k07_bins.csv')
O.save()
