# -*- coding: utf-8 -*-
"""
J05 -- IS THE RELATIONSHIP ACTUALLY NON-LINEAR? (category 10)

The reviewer's instruction is the strict one: "Demonstrate the actual non-linear relationship
observed in the data before recommending these constructions for final inclusion." A squared term
is not justified by a significant coefficient. It is justified by a SHAPE, visible in the data,
that a straight line cannot describe.

THE TEST THAT MOST ANALYSES SKIP, AND THAT DECIDES THREE OF THESE FOUR
  Fit the class rate on {x, x^2} and the quadratic has a vertex at -b1 / (2 b2). If that vertex
  lies OUTSIDE the observed range of x, the fitted curve is MONOTONE over every player who exists:
  it bends, but it never turns. A monotone curve is already well served by the raw variable in a
  model that can weight it, and the squared term is then buying curvature, not an optimum.
  If the vertex lies INSIDE the range, there is a genuine interior optimum -- a level of x that is
  better than both more and less -- and that is a professional statement a linear term cannot make.

  So each candidate is reported with:
    5.1  the empirical class rate across bins of x -- the shape itself, before any model
    5.2  linear vs quadratic readability, against a random-column null
    5.3  THE VERTEX, and whether it falls inside the observed range
    5.4  the verdict per candidate

Binning here is a DIAGNOSTIC for looking at shape, not a proposed feature; no bin indicator is
constructed anywhere in this pool.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
import zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from _deep import EV, POS, VER, Out, load, mcol, fmt, RNG
from _c44 import SQUARES, BY_ID, definable


def stable_seed(*parts):
    """A DETERMINISTIC seed from strings.

    Python's built-in hash() is salted per process (PYTHONHASHSEED), so `abs(hash(key)) % N` gives
    a DIFFERENT seed on every run and the measurement is not reproducible. This was caught by the
    verifier: a re-run moved "positive in 6 of 8 cells" to 5 of 8. crc32 is stable across
    processes, platforms and interpreter versions.
    """
    return zlib.crc32('|'.join(str(p) for p in parts).encode('utf-8')) % (2 ** 31)


O = Out('j05_quadratic.txt')
O.head('J05 -- IS THE RELATIONSHIP ACTUALLY NON-LINEAR? (category 10)')

NB = 8


def multiple_r(X, y):
    ok = np.isfinite(y)
    for j in range(X.shape[1]):
        ok &= np.isfinite(X[:, j])
    if ok.sum() < 40:
        return np.nan, None
    A = np.column_stack([np.ones(int(ok.sum())), X[ok]])
    yy = y[ok]
    try:
        beta, *_ = np.linalg.lstsq(A, yy, rcond=None)
    except np.linalg.LinAlgError:
        return np.nan, None
    pred = A @ beta
    if np.std(pred) < 1e-12 or np.std(yy) < 1e-12:
        return np.nan, beta
    return abs(float(np.corrcoef(pred, yy)[0, 1])), beta


# ---------------------------------------------------------------- 5.1 the shape itself
O.head('5.1 THE EMPIRICAL SHAPE -- SUPERSTAR RATE ACROSS BINS OF THE RAW VARIABLE')
O('   Equal-count bins of x; the figure printed is the share of that bin which is Superstar.')
O('   This is the evidence before any model touches it. A curve that rises then falls is the')
O('   thing a squared term exists to describe; a curve that only rises is not.')
O()
SH = []
for cid, nm, col, restrict in SQUARES:
    s = BY_ID[cid]
    for ver in VER:
        for pos in POS:
            if not definable(s, ver, pos):
                continue
            d = load(ver, pos)
            x = mcol(d, col)
            sup = d.final_class.eq('Superstar').values.astype(float)
            ok = np.isfinite(x)
            if ok.sum() < 80:
                continue
            xs, ys = x[ok], sup[ok]
            q = np.unique(np.nanquantile(xs, np.linspace(0, 1, NB + 1)))
            if len(q) < 4:
                continue
            idx = np.clip(np.digitize(xs, q[1:-1]), 0, len(q) - 2)
            rates, mids, cnts = [], [], []
            for bidx in range(len(q) - 1):
                m = idx == bidx
                if m.sum() < 8:
                    rates.append(np.nan); mids.append(np.nan); cnts.append(int(m.sum())); continue
                rates.append(float(ys[m].mean()))
                mids.append(float(np.median(xs[m])))
                cnts.append(int(m.sum()))
            rr = np.array(rates, float)
            fin = np.isfinite(rr)
            peak = int(np.nanargmax(rr)) if fin.any() else -1
            interior = bool(fin.any() and 0 < peak < len(rr) - 1)
            SH.append(dict(id=cid, name=nm, col=col, version=ver, pos=pos, n=int(ok.sum()),
                           n_bins=int(fin.sum()), peak_bin=peak, n_used=int(fin.sum()),
                           peak_interior=interior,
                           rate_first=rr[fin][0] if fin.any() else np.nan,
                           rate_peak=np.nanmax(rr) if fin.any() else np.nan,
                           rate_last=rr[fin][-1] if fin.any() else np.nan,
                           rates='|'.join(fmt(v, 3) for v in rr),
                           mids='|'.join(fmt(v, 2) for v in mids)))
            O('   %-5s %-4s %-4s %-26s n=%-5d  rates: %s'
              % (cid, ver[-1], pos, col[:26], int(ok.sum()),
                 ' '.join(fmt(v, 3) for v in rr)))
            O('   %-5s %-4s %-4s %-26s          at x: %s'
              % ('', '', '', '', ' '.join(fmt(v, 1) for v in mids)))
SHD = pd.DataFrame(SH)
SHD.to_csv(os.path.join(EV, 'j05_shape.csv'), index=False, encoding='utf-8-sig')
O()
O('   peak in an INTERIOR bin (rises then falls) : %d of %d cells'
  % (int(SHD.peak_interior.sum()), len(SHD)))

# ---------------------------------------------------------------- 5.2 readability + null
O.head('5.2 LINEAR VS QUADRATIC READABILITY, AGAINST A RANDOM-COLUMN NULL')
O('   r_lin  = |Pearson r| of the ordinal class on x')
O('   r_pair = multiple |R| on {x, x^2} -- what a model carrying both would see')
O('   null   = the same with a RANDOM second column, 200 draws. Multiple R cannot FALL when a')
O('            column is added, so r_pair > r_lin is guaranteed and means nothing on its own.')
O()
O('   %-5s %-4s %-4s %-24s %8s %8s %8s %8s %8s'
  % ('id', 'ver', 'pos', 'variable', 'r_lin', 'r_pair', 'gain', 'null', 'excess'))
O('-' * 112)
QQ = []
for cid, nm, col, restrict in SQUARES:
    s = BY_ID[cid]
    for ver in VER:
        for pos in POS:
            if not definable(s, ver, pos):
                continue
            d = load(ver, pos)
            x, y = mcol(d, col), d.y.values.astype(float)
            ok = np.isfinite(x) & np.isfinite(y)
            if ok.sum() < 80:
                continue
            rl = abs(float(pearsonr(x[ok], y[ok])[0]))
            rp, beta = multiple_r(np.column_stack([x, x ** 2]), y)
            rng = np.random.default_rng(stable_seed(cid, ver, pos))
            nl = [multiple_r(np.column_stack([x, rng.normal(size=len(x))]), y)[0]
                  for _ in range(200)]
            nl = [z for z in nl if np.isfinite(z)]
            ng = float(np.mean(nl)) - rl if nl else np.nan
            n95 = float(np.percentile(nl, 95)) - rl if nl else np.nan
            QQ.append(dict(id=cid, name=nm, col=col, version=ver, pos=pos, n=int(ok.sum()),
                           r_linear=rl, r_pair=rp, pair_gain=rp - rl, null_gain=ng,
                           null_p95=n95, excess=(rp - rl) - ng,
                           beats_p95=bool((rp - rl) > n95),
                           b1=float(beta[1]) if beta is not None else np.nan,
                           b2=float(beta[2]) if beta is not None else np.nan,
                           xmin=float(np.nanmin(x[ok])), xmax=float(np.nanmax(x[ok])),
                           xp01=float(np.nanquantile(x[ok], 0.01)),
                           xp99=float(np.nanquantile(x[ok], 0.99))))
            O('   %-5s %-4s %-4s %-24s %8s %8s %8s %8s %8s%s'
              % (cid, ver[-1], pos, col[:24], fmt(rl, 4), fmt(rp, 4), fmt(rp - rl, 4),
                 fmt(ng, 4), fmt((rp - rl) - ng, 4), '  *' if (rp - rl) > n95 else ''))
QD = pd.DataFrame(QQ)
O()
O('   * exceeds the 95th percentile of the random-column null')
O('   cells: %d · exceeding the null mean: %d · exceeding its 95th pct: %d'
  % (len(QD), int((QD.excess > 0).sum()), int(QD.beats_p95.sum())))

# ---------------------------------------------------------------- 5.3 the vertex
O.head('5.3 THE DECISIVE TEST -- WHERE IS THE VERTEX, AND IS IT INSIDE THE DATA?')
O('   vertex = -b1 / (2 b2) from the fit on {x, x^2}. "inside" compares it against the 1st-99th')
O('   percentile of x, so one freak observation cannot make a vertex look interior.')
O()
O('   "inside the range" IS NOT ENOUGH, and treating it as enough would have mis-sold three of')
O('   these four. A vertex can sit technically inside the 1st-99th percentile and still have 97%%')
O('   of the players on ONE SIDE of it -- in which case the fitted curve is monotone over')
O('   essentially everybody, and the squared term is encoding CURVATURE (accelerating or')
O('   saturating returns), not an optimum. So the share of observed players BELOW the vertex is')
O('   reported, and the shape is read from that:')
O()
O('     mass below < 10%%   -> convex INCREASING: returns accelerate at the top of the range')
O('     mass below > 90%%   -> convex SATURATING: the effect flattens out at the top')
O('     10-90%%             -> a GENUINE TURNING POINT inside the population')
O()
# the share of observed players below the vertex -- computed per cell
QD['vertex'] = np.where(np.abs(QD.b2) > 1e-18, -QD.b1 / (2 * QD.b2), np.nan)
mass = []
for r in QD.itertuples():
    d = load(r.version, r.pos)
    x = mcol(d, r.col)
    x = x[np.isfinite(x)]
    mass.append(float(np.mean(x < r.vertex)) if np.isfinite(r.vertex) else np.nan)
QD['mass_below_vertex'] = mass
QD['vertex_inside'] = (QD.vertex > QD.xp01) & (QD.vertex < QD.xp99)


def _shape(r):
    if not np.isfinite(r.vertex):
        return 'degenerate'
    turn = 'maximum' if r.b2 < 0 else 'minimum'
    if r.mass_below_vertex < 0.10:
        return 'convex increasing' if r.b2 > 0 else 'concave decreasing'
    if r.mass_below_vertex > 0.90:
        return 'convex saturating' if r.b2 > 0 else 'concave saturating'
    return 'turning point (%s)' % turn


QD['curve_shape'] = [_shape(r) for r in QD.itertuples()]
O('   %-5s %-4s %-4s %-20s %7s %9s %12s %9s %-20s'
  % ('id', 'ver', 'pos', 'variable', 'b2', 'vertex', 'p1 - p99', 'mass<v', 'shape'))
O('-' * 112)
for r in QD.itertuples():
    O('   %-5s %-4s %-4s %-20s %7s %9s %12s %9s %-20s'
      % (r.id, r.version[-1], r.pos, r.col[:20], '-' if r.b2 < 0 else '+', fmt(r.vertex, 2),
         '%s - %s' % (fmt(r.xp01, 1), fmt(r.xp99, 1)), fmt(r.mass_below_vertex, 3), r.curve_shape))
QD.to_csv(os.path.join(EV, 'j05_quadratic.csv'), index=False, encoding='utf-8-sig')
O()
O('   vertex technically inside the 1st-99th percentile : %d of %d'
  % (int(QD.vertex_inside.sum()), len(QD)))
O('   ... of which a GENUINE turning point (10-90%% mass) : %d'
  % int(QD['curve_shape'].str.startswith('turning').sum()))
O('   convex INCREASING (accelerating returns)           : %d'
  % int((QD['curve_shape'] == 'convex increasing').sum()))
O('   convex SATURATING (the effect flattens)            : %d'
  % int((QD['curve_shape'] == 'convex saturating').sum()))

# ---------------------------------------------------------------- 5.4 verdicts
O.head('5.4 WHAT THE MEASUREMENT SUPPORTS, CANDIDATE BY CANDIDATE')
for cid, nm, col, restrict in SQUARES:
    g = QD[QD.id == cid]
    sh = SHD[SHD.id == cid]
    if not len(g):
        continue
    O('   %s -- %s   (%s)' % (cid, nm, col))
    O('     cells %d · mean excess over null %s · beats 95th pct in %d · vertex inside in %d'
      % (len(g), fmt(g.excess.mean(), 4), int(g.beats_p95.sum()), int(g.vertex_inside.sum())))
    O('     empirical peak in an interior bin in %d of %d cells'
      % (int(sh.peak_interior.sum()), len(sh)))
    O('     shapes: %s' % ', '.join('%s/%s %s' % (r.version[-1], r.pos, r.curve_shape)
                                    for r in g.itertuples()))
    O()
O.save()
print('   j05 complete: %d cells' % len(QD))
