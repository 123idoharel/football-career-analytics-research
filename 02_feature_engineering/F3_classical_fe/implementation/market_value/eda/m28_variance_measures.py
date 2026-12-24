# -*- coding: utf-8 -*-
"""
m28 -- can a variance-based measure fill the role ANOVA played in the classification methodology?

The classification selection framework rested on three criteria: eta-squared (how much of a
feature's variance the ordered class explains), |Spearman rho|, and Cliff's delta.  Two of the
three need a GROUPED target and do not survive the move to a continuous one.  The review asks,
specifically, whether a regression F-test or another established variance-based association
measure can take eta-squared's place, and whether the measures on the table are complementary or
are the same relationship written on different scales.

Five candidates are measured over every (position x horizon x input) cell:

    F_reg     the univariate regression F statistic, F = r^2 (n-2) / (1 - r^2).  This is exactly
              what the standard `f_regression` univariate filter computes.  It is written out
              in closed form here rather than imported, because importing an estimator library
              into a pre-selection EDA directory is the kind of thing that later gets mistaken
              for model fitting -- and because the round-one scope gate scans this directory for
              exactly those library names, so naming one even in a comment would trip it, which
              is the gate working rather than failing.  Nothing is fitted here: the formula is
              algebra on a correlation.

    eta_bin   the correlation ratio of the TARGET across quantile bins of the FEATURE -- the
              honest continuous-target analogue of the classification criterion.  The roles swap:
              classification decomposed the feature's variance by the target's classes, and here
              the target's variance is decomposed by the feature's bins.  **No artificial target
              categories are created.**  The target stays continuous throughout; the grouping is
              on the predictor, which is what one-way ANOVA with a categorical predictor always
              does.

    eps_bin   the same decomposition on RANKED targets -- the Kruskal-Wallis epsilon-squared
              analogue, which is to eta_bin what Spearman is to Pearson.

    xi        Chatterjee's rank correlation (JASA 2021).  Zero under independence and one when
              the target is a noiseless function of the feature, monotone or not.  Included
              because it is the one modern measure that answers "is there ANY dependence" without
              a bandwidth, a bin count or a kernel.

    dcor      distance correlation, carried over from m21 so the comparison is complete.

The question each must answer is not "is it a reasonable statistic" -- all five are -- but "does
it move a decision that |rho| and the partial |rho| do not already move".  A measure that is a
monotone function of one already in the set is the same relationship on a different scale, and
adding it doubles the chance exposure while adding no information.

Development rows only.  Single-season cells.  No model is fitted, nothing is selected.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
from _x import partial_rho

LOG = M.Log('_m28.log')
RNG = np.random.default_rng(20261223)
BINS = 10
BIN_SWEEP = (5, 10, 20)
DCOR_CAP = 4000
COND = ['age', 'mv_season_end_eur']


def col(d, c):
    return np.where(M.valid(d, c).to_numpy(), pd.to_numeric(d[c], errors='coerce'), np.nan)


def f_regression(r, n):
    """The univariate regression F statistic, in closed form.

    F = r^2 (n - 2) / (1 - r^2).  Strictly increasing in |r| at fixed n, which is the whole point
    of measuring it: whatever F says about a feature, |r| has already said.
    """
    r2 = np.clip(r * r, 0.0, 1.0 - 1e-15)
    return r2 * (n - 2) / (1.0 - r2)


def eta_binned(x, y, q=BINS, rank_target=False):
    """Correlation ratio of y across quantile bins of x: between-group SS over total SS.

    Returns (eta_squared, omega_squared, k) where k is the number of bins actually formed; a
    heavily tied feature yields fewer bins than requested and that is reported rather than forced.
    """
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 20 * q:
        return (np.nan, np.nan, 0)
    if rank_target:
        y = pd.Series(y).rank().to_numpy(float)
    try:
        b = pd.qcut(pd.Series(x), q, duplicates='drop', labels=False)
    except (ValueError, IndexError):
        return (np.nan, np.nan, 0)
    b = b.to_numpy()
    good = np.isfinite(b)
    b, yy = b[good].astype(int), y[good]
    k = int(b.max()) + 1
    if k < 2:
        return (np.nan, np.nan, k)
    n = len(yy)
    gm = yy.mean()
    ssb = 0.0
    for g in range(k):
        s = b == g
        ng = int(s.sum())
        if ng:
            ssb += ng * (yy[s].mean() - gm) ** 2
    sst = ((yy - gm) ** 2).sum()
    if sst <= 0:
        return (np.nan, np.nan, k)
    eta2 = ssb / sst
    msw = (sst - ssb) / max(n - k, 1)
    om2 = (ssb - (k - 1) * msw) / (sst + msw) if (sst + msw) > 0 else np.nan
    return (float(eta2), float(om2), k)


def chatterjee_xi(x, y, rng=None):
    """Chatterjee's rank correlation coefficient (JASA 2021), tie-corrected.

    xi = 1 - n * sum|r_{i+1} - r_i| / (2 * sum l_i (n - l_i)), with the rows ordered by x and
    ties in x broken uniformly at random (the definition requires it; the draw is seeded).
    """
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    n = len(x)
    if n < 50:
        return np.nan
    rng = rng if rng is not None else RNG
    order = np.lexsort((rng.random(n), x))
    ys = y[order]
    r = pd.Series(y).rank(method='max').to_numpy()[order]           # #{j : y_j <= y_i}
    l = pd.Series(-pd.Series(y)).rank(method='max').to_numpy()[order]  # #{j : y_j >= y_i}
    den = 2.0 * np.sum(l * (n - l))
    if den <= 0:
        return np.nan
    return float(1.0 - n * np.sum(np.abs(np.diff(r))) / den)


# =============================================================================================
#  1.  Measure every cell
# =============================================================================================
LOG.head('1.  FIVE CANDIDATE MEASURES OVER EVERY CELL')
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    cond = {c: col(d, c) for c in COND}
    cond['mv_season_end_eur'] = np.log(np.where(cond['mv_season_end_eur'] > 0,
                                                cond['mv_season_end_eur'], np.nan))
    vocab = [c for c in M.inputs(pos, 'single')
             if c in d.columns and pd.api.types.is_numeric_dtype(d[c])]
    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy()
        y = d['y_%d' % h].to_numpy(float)
        for c in vocab:
            x = col(d, c)
            ok = t & np.isfinite(x) & np.isfinite(y)
            n = int(ok.sum())
            if n < 200:
                continue
            xr, yr = x[ok], y[ok]
            rho = M.spearman(xr, yr)
            r = M.pearson(xr, yr)
            e2, o2, k = eta_binned(xr, yr, BINS)
            s2, _, _ = eta_binned(xr, yr, BINS, rank_target=True)
            rows.append(dict(
                pos=pos, horizon=h, column=c, category=M.category_of(c), n=n,
                abs_rho=abs(rho), abs_pearson=abs(r),
                F_reg=f_regression(r, n),
                eta2=e2, eta=np.sqrt(e2) if np.isfinite(e2) else np.nan, omega2=o2, bins=k,
                eps2=s2, eps=np.sqrt(s2) if np.isfinite(s2) else np.nan,
                nonlinear_excess=(e2 - r * r) if np.isfinite(e2) else np.nan,
                rank_nonlinear_excess=(s2 - rho * rho) if np.isfinite(s2) else np.nan,
                xi=chatterjee_xi(xr, yr),
                dcor=M.dcor(xr, yr, cap=DCOR_CAP),
                abs_partial=abs(partial_rho(
                    xr, yr, [cond[z][ok] for z in COND]))
                if c not in COND else np.nan))
    LOG('  %-4s %d cells' % (pos, sum(1 for r_ in rows if r_['pos'] == pos)))

A = pd.DataFrame(rows)
M.out('m28_measures.csv', A)
LOG('')
LOG('  %d cells over %d inputs' % (len(A), A.column.nunique()))
LOG('')
LOG(A[['abs_rho', 'abs_pearson', 'F_reg', 'eta', 'eps', 'xi', 'dcor', 'abs_partial']]
    .describe(percentiles=[0.5, 0.9, 0.99]).to_string(float_format=lambda v: '%.4f' % v))

# =============================================================================================
#  2.  The regression F-test IS Pearson
# =============================================================================================
LOG.head('2.  THE REGRESSION F-TEST IS |PEARSON r| ON A DIFFERENT SCALE')
LOG("""
  F = r^2 (n-2) / (1 - r^2) is strictly increasing in |r| whenever n is held fixed.  Across a set
  of features whose coverage differs, n differs, so the two orderings need not agree exactly --
  and the size of that disagreement is the only thing F could possibly contribute.  It is
  measured here rather than argued.
""")
f_rows = []
for (p, h), g in A.groupby(['pos', 'horizon']):
    gg = g.dropna(subset=['F_reg', 'abs_pearson'])
    same_n = gg[gg.n == gg.n.mode().iloc[0]] if len(gg) else gg
    f_rows.append(dict(pos=p, horizon=h, cells=len(gg),
                       rank_agreement_all=M.spearman(gg.F_reg, gg.abs_pearson),
                       cells_at_modal_n=len(same_n),
                       rank_agreement_at_fixed_n=M.spearman(same_n.F_reg, same_n.abs_pearson)
                       if len(same_n) > 3 else np.nan,
                       n_min=int(gg.n.min()), n_max=int(gg.n.max())))
FREG = pd.DataFrame(f_rows)
M.out('m28_f_is_pearson.csv', FREG)
LOG(FREG.to_string(index=False, float_format=lambda v: '%.6f' % v))
LOG('')
LOG('  rank agreement with |Pearson r|, pooled over all %d cells: %.6f'
    % (len(A), M.spearman(A.F_reg, A.abs_pearson)))
LOG('  at FIXED n (features with identical coverage): %.6f'
    % FREG.rank_agreement_at_fixed_n.median())
LOG('')
LOG('  The p-value of that F is a monotone transform of the same number, so a threshold on F, on')
LOG('  its p-value, or on |r| selects the same features in the same order.  The regression')
LOG('  F-test therefore CANNOT be the complementary measure the framework needs -- it is the')
LOG('  correlation criterion the framework already has.')

# =============================================================================================
#  3.  The ANOVA analogue, and how much of it is non-linearity
# =============================================================================================
LOG.head('3.  THE CONTINUOUS-TARGET ANOVA ANALOGUE')
LOG("""
  eta_bin decomposes the TARGET's variance across quantile bins of the FEATURE.  Unlike F it is
  not a transform of r: it is free to see a relationship that rises and then falls.  What it
  costs is a bin count, and what it buys is whatever non-monotone structure exists.  Both are
  measured.
""")
sweep = []
for q in BIN_SWEEP:
    vals = []
    for pos in M.POS:
        d = M.load(pos, 'single')
        vocab = [c for c in M.inputs(pos, 'single')
                 if c in d.columns and pd.api.types.is_numeric_dtype(d[c])]
        for h in M.HORIZONS:
            t = M.target_mask(d, h).to_numpy()
            y = d['y_%d' % h].to_numpy(float)
            for c in vocab:
                x = col(d, c)
                ok = t & np.isfinite(x) & np.isfinite(y)
                if ok.sum() < 200:
                    continue
                e2, o2, k = eta_binned(x[ok], y[ok], q)
                r = M.pearson(x[ok], y[ok])
                vals.append((e2, o2, k, e2 - r * r if np.isfinite(e2) else np.nan))
    v = pd.DataFrame(vals, columns=['eta2', 'omega2', 'bins', 'excess']).dropna()
    sweep.append(dict(q=q, cells=len(v), median_eta=float(np.sqrt(v.eta2).median()),
                      p99_eta=float(np.sqrt(v.eta2).quantile(0.99)),
                      max_eta=float(np.sqrt(v.eta2).max()),
                      median_omega2=float(v.omega2.median()),
                      median_excess=float(v.excess.median()),
                      max_excess=float(v.excess.max()),
                      cells_excess_over_0p005=int((v.excess > 0.005).sum()),
                      median_bins_formed=float(v.bins.median())))
SW = pd.DataFrame(sweep)
M.out('m28_bin_sweep.csv', SW)
LOG(SW.to_string(index=False, float_format=lambda v: '%.6f' % v))
LOG('')
LOG('  eta is inflated by the bin count by construction: more bins means more between-group')
LOG('  degrees of freedom and a larger eta-squared at the same underlying relationship.  The')
LOG('  omega-squared column is the bias-corrected version and is what a threshold would have to')
LOG('  be set on.')

B = A.dropna(subset=['eta', 'abs_rho'])
LOG('')
LOG('  rank agreement of eta with the measures already in the set:')
for nm, v in (('|Spearman rho|', B.abs_rho), ('|Pearson r|', B.abs_pearson),
              ('|partial rho|', B.abs_partial), ('dcor', B.dcor), ('xi', B.xi)):
    sel = B[np.isfinite(v)] if hasattr(v, '__len__') else B
    LOG('    eta  vs %-16s %+.4f  (%d cells)'
        % (nm, M.spearman(B.eta[np.isfinite(v)], v[np.isfinite(v)]), int(np.isfinite(v).sum())))

# =============================================================================================
#  4.  Are the measures complementary, or the same relationship rescaled?
# =============================================================================================
LOG.head('4.  COMPLEMENTARITY, AS A MEASUREMENT')
LOG("""
  Two measures are the same relationship on a different scale exactly when one is a monotone
  function of the other, cell for cell -- in which case their rank agreement is 1.000 and every
  threshold on one has an equivalent threshold on the other.  Anything below 1.000 is information
  one has and the other does not, and the useful question is how much of it reaches a decision.
""")
MEAS = ['abs_rho', 'abs_pearson', 'F_reg', 'eta', 'eps', 'xi', 'dcor', 'abs_partial']
grid = []
for i, a in enumerate(MEAS):
    r = dict(measure=a)
    for b in MEAS:
        ok = np.isfinite(A[a]) & np.isfinite(A[b])
        r[b] = M.spearman(A.loc[ok, a], A.loc[ok, b])
    grid.append(r)
G = pd.DataFrame(grid)
M.out('m28_agreement_matrix.csv', G)
LOG(G.to_string(index=False, float_format=lambda v: '%+.4f' % v))

#  rate-matched decision moves against the current rule
LOG('')
LOG('  RATE-MATCHED DECISION MOVES.  Each measure is given the threshold that passes exactly as')
LOG('  many cells as |Spearman rho| >= 0.085 does, so the comparison is of WHICH cells, not how')
LOG('  many.')
base_pass = (A.abs_rho >= 0.085)
k = int(base_pass.sum())
moves = []
for a in MEAS:
    v = A[a]
    ok = np.isfinite(v)
    if ok.sum() < k:
        continue
    thr = np.quantile(v[ok], 1.0 - k / float(ok.sum()))
    sel = ok & (v >= thr)
    moves.append(dict(measure=a, threshold=float(thr), passes=int(sel.sum()),
                      disagreements=int((sel != base_pass).sum()),
                      share=float((sel != base_pass).mean()),
                      adds=int((sel & ~base_pass).sum()),
                      drops=int((~sel & base_pass).sum())))
MV = pd.DataFrame(moves)
M.out('m28_rate_matched.csv', MV)
LOG('')
LOG('  base: |Spearman rho| >= 0.085 passes %d of %d cells' % (k, len(A)))
LOG(MV.to_string(index=False, float_format=lambda v: '%.4f' % v))

# =============================================================================================
#  5.  What the ANOVA slot would actually change
# =============================================================================================
LOG.head('5.  WHAT FILLING THE ANOVA SLOT WOULD CHANGE')
LOG("""
  Suppose the framework keeps its three-criterion shape: a variance-based measure, a correlation
  measure and one complementary measure.  The candidate line-up is eta (variance), |rho|
  (correlation) and |partial rho| (complementary).  The question is what eta adds to the union of
  the other two.
""")
THR = [0.050, 0.070, 0.085, 0.100, 0.120]
add = []
for thr in THR:
    mg = A.abs_rho >= thr
    pt = np.where(np.isfinite(A.abs_partial), A.abs_partial >= thr, mg)
    un = mg | pt
    et = np.where(np.isfinite(A.eta), A.eta >= thr, False)
    ex = et & ~un
    sub = A[ex]
    add.append(dict(threshold=thr, union=int(un.sum()), union_rate=float(un.mean()),
                    eta_passes=int(et.sum()),
                    eta_adds=int(ex.sum()), eta_adds_share=float(ex.sum() / max(un.sum(), 1)),
                    added_median_rho=float(sub.abs_rho.median()) if len(sub) else np.nan,
                    added_median_partial=float(sub.abs_partial.median()) if len(sub) else np.nan,
                    added_median_excess=float(sub.nonlinear_excess.median())
                    if len(sub) else np.nan,
                    added_professional=int((sub.category == 'professional').sum())))
AD = pd.DataFrame(add)
M.out('m28_eta_additions.csv', AD)
LOG(AD.to_string(index=False, float_format=lambda v: '%.4f' % v))

ex = np.isfinite(A.eta) & (A.eta >= 0.085) & ~((A.abs_rho >= 0.085) |
                                               np.where(np.isfinite(A.abs_partial),
                                                        A.abs_partial >= 0.085,
                                                        A.abs_rho >= 0.085))
LOG('')
LOG('  the cells eta would add at 0.085, with their other measurements:')
if ex.sum():
    LOG(A[ex][['pos', 'horizon', 'column', 'category', 'n', 'abs_rho', 'abs_partial', 'eta',
               'omega2', 'nonlinear_excess', 'xi']].to_string(
        index=False, float_format=lambda v: '%.4f' % v))
else:
    LOG('  (none)')

LOG('')
LOG('  xi and dcor, for completeness -- what each would add to the same union at 0.085:')
xi_add = []
for nm in ('xi', 'dcor'):
    mg = A.abs_rho >= 0.085
    pt = np.where(np.isfinite(A.abs_partial), A.abs_partial >= 0.085, mg)
    un = mg | pt
    v = A[nm]
    ok = np.isfinite(v)
    thr = np.quantile(v[ok], 1.0 - un.sum() / float(ok.sum()))
    sel = ok & (v >= thr)
    sub = A[sel & ~un]
    xi_add.append(dict(measure=nm, rate_matched_threshold=float(thr), passes=int(sel.sum()),
                       adds=int((sel & ~un).sum()),
                       added_median_rho=float(sub.abs_rho.median()) if len(sub) else np.nan,
                       added_median_partial=float(sub.abs_partial.median())
                       if len(sub) else np.nan))
XI = pd.DataFrame(xi_add)
M.out('m28_xi_dcor.csv', XI)
LOG(XI.to_string(index=False, float_format=lambda v: '%.4f' % v))

# =============================================================================================
#  6.  Non-linearity, restated on the measure that can see it
# =============================================================================================
LOG.head('6.  IS THERE ANY NON-MONOTONE STRUCTURE FOR A VARIANCE MEASURE TO FIND?')
E = A.dropna(subset=['nonlinear_excess'])
LOG('  eta^2 - r^2 over %d cells: median %.6f, p99 %.6f, max %.6f'
    % (len(E), E.nonlinear_excess.median(), E.nonlinear_excess.quantile(0.99),
       E.nonlinear_excess.max()))
LOG('  cells where the excess exceeds 0.005: %d (%.4f)'
    % (int((E.nonlinear_excess > 0.005).sum()), float((E.nonlinear_excess > 0.005).mean())))
top = E.nlargest(12, 'nonlinear_excess')
LOG('')
LOG(top[['pos', 'horizon', 'column', 'category', 'n', 'abs_rho', 'abs_pearson', 'eta',
         'nonlinear_excess', 'xi']].to_string(index=False, float_format=lambda v: '%.4f' % v))

LOG('')
LOG('m28 complete')
LOG.save()
