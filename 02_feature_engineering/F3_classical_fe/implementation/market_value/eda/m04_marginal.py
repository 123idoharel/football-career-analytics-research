# -*- coding: utf-8 -*-
"""
m04 -- marginal association of every approved raw input with every target, and -- the point of
this script -- the same association with the CURRENT season-end valuation for comparison.

The distinction matters more here than anywhere else in the study.  A metric can describe what a
player is worth today and say nothing about where that value goes next.  Measuring only the first
and calling it relevance would be the central mistake available in this objective.

Also measured: a permutation reference, so that an association can be read against what this
sample size produces by chance; and the association that survives holding age fixed, because age
is by far the largest descriptor of the target.

Development rows only.  No model, no selection, no transform.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

L = M.Log('_m04.log')
L.head('m04  --  MARGINAL ASSOCIATION: FUTURE CHANGE vs CURRENT LEVEL')

RNG = np.random.default_rng(20261222)


def partial_rho(x, y, z):
    """Spearman association of x with y after linearly removing rank(z) from both.

    A description of how much of a marginal association is not age, not a fitted model: the
    residualisation is of ranks and nothing is kept or predicted from it.
    """
    #  age carries a small amount of genuine missingness; drop those rows rather than
    #  propagate a NaN into the least-squares solve
    ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
    x, y, z = x[ok], y[ok], z[ok]
    if len(x) < 50:
        return np.nan
    rx = pd.Series(x).rank().to_numpy()
    ry = pd.Series(y).rank().to_numpy()
    rz = pd.Series(z).rank().to_numpy()
    if np.std(rz) == 0:
        return M.spearman(x, y)
    Z = np.column_stack([np.ones_like(rz), rz])

    def resid(v):
        beta, _, _, _ = np.linalg.lstsq(Z, v - v.mean(), rcond=None)
        return (v - v.mean()) - Z.dot(beta)
    a, b = resid(rx), resid(ry)
    if np.std(a) == 0 or np.std(b) == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


# ---------------------------------------------------------------------------------------------
L.sec('1  THE FULL ASSOCIATION TABLE')
# ---------------------------------------------------------------------------------------------
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    names = [n for n in M.inputs(pos, 'single') if n not in M.CATEGORICAL]
    lv_all = np.log(d.mv_season_end_eur.astype(float).clip(lower=1.0))
    for name in names:
        vm = M.valid(d, name)
        #  association with the CURRENT level, on the input's own valid rows
        xv = pd.to_numeric(d.loc[vm, name], errors='coerce')
        ok = xv.notna()
        rho_level = M.spearman(xv[ok].to_numpy(float), lv_all[vm][ok].to_numpy(float))
        for h in M.HORIZONS:
            x, y = M.pair(d, name, h)
            if len(x) < 100:
                continue
            m = vm & M.target_mask(d, h)
            xx = pd.to_numeric(d.loc[m, name], errors='coerce')
            keep = xx.notna() & d.loc[m, 'y_%d' % h].notna()
            age = d.loc[m, 'age'].to_numpy(float)[keep.to_numpy()]
            rows.append(dict(
                pos=pos, column=name, category=M.category_of(name), horizon=h, n=len(x),
                rho_target=M.spearman(x, y),
                rho_level=rho_level,
                dcor=M.dcor(x, y, cap=2000),
                curvature=M.curvature(x, y),
                rho_partial_age=partial_rho(x, y, age)))
A = pd.DataFrame(rows)
A['abs_rho_target'] = A.rho_target.abs()
A['abs_rho_level'] = A.rho_level.abs()
A['level_minus_target'] = A.abs_rho_level - A.abs_rho_target
M.out('m04_association.csv', A)
L('  %d (input x position x horizon) cells measured.' % len(A))

# ---------------------------------------------------------------------------------------------
L.sec('2  A PERMUTATION REFERENCE -- what |rho| does this sample size produce by chance?')
# ---------------------------------------------------------------------------------------------
L('  The target is permuted among rows, keeping both marginal distributions. In the')
L('  single-season setting each row is a distinct player, so a plain row permutation is the')
L('  correct null here -- there is no within-player block to preserve.')
L('')
nulls = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for h in M.HORIZONS:
        m = M.target_mask(d, h)
        y = d.loc[m, 'y_%d' % h].to_numpy(float)
        if len(y) < 200:
            continue
        vals = []
        for rep in range(200):
            xs = RNG.normal(size=len(y))
            vals.append(abs(M.spearman(xs, RNG.permutation(y))))
        nulls.append(dict(pos=pos, horizon=h, n=len(y),
                          null_p50=float(np.quantile(vals, 0.50)),
                          null_p95=float(np.quantile(vals, 0.95)),
                          null_p99=float(np.quantile(vals, 0.99))))
N = pd.DataFrame(nulls)
M.out('m04_null.csv', N)
L(N.round(4).to_string(index=False))
L('')
NMAP = {(r['pos'], r['horizon']): r['null_p95'] for _, r in N.iterrows()}
A['exceeds_null_p95'] = [abs(r.rho_target) > NMAP.get((r['pos'], r['horizon']), np.inf)
                         for _, r in A.iterrows()]
for pos in M.POS:
    for h in M.HORIZONS:
        s = A[(A.pos == pos) & (A.horizon == h)]
        if len(s):
            L('    %-4s +%dy  %3d of %3d inputs exceed the null 95th percentile (%.4f)'
              % (pos, h, int(s.exceeds_null_p95.sum()), len(s), NMAP.get((pos, h), np.nan)))

# ---------------------------------------------------------------------------------------------
L.sec('3  THE HEADLINE: CURRENT LEVEL IS MUCH EASIER TO EXPLAIN THAN FUTURE CHANGE')
# ---------------------------------------------------------------------------------------------
cmp_ = A[A.horizon == 1].groupby(['pos', 'category']).agg(
    n=('column', 'size'),
    median_abs_rho_target=('abs_rho_target', 'median'),
    median_abs_rho_level=('abs_rho_level', 'median'),
    max_abs_rho_target=('abs_rho_target', 'max')).round(4)
M.out('m04_level_vs_target.csv', cmp_.reset_index())
L(cmp_.to_string())
L('')
for pos in M.POS:
    s = A[(A.pos == pos) & (A.horizon == 1)]
    L('  %-4s median |rho| with the current level %.4f · with y_1 %.4f · ratio %.2fx'
      % (pos, s.abs_rho_level.median(), s.abs_rho_target.median(),
         s.abs_rho_level.median() / max(s.abs_rho_target.median(), 1e-9)))
L('')
L('  Inputs with a strong link to the current level and almost none to the change')
L('  (|rho_level| > 0.25 and |rho_target| < 0.05, at +1y):')
tr = A[(A.horizon == 1) & (A.abs_rho_level > 0.25) & (A.abs_rho_target < 0.05)]
for _, r in tr.sort_values('abs_rho_level', ascending=False).head(16).iterrows():
    L('    %-4s %-46s level %+.3f   y_1 %+.3f' %
      (r['pos'], r['column'][:46], r['rho_level'], r['rho_target']))
L('  %d such input-cells at +1y.' % len(tr))

# ---------------------------------------------------------------------------------------------
L.sec('4  THE STRONGEST ASSOCIATIONS WITH THE TARGET, BY POSITION AND HORIZON')
# ---------------------------------------------------------------------------------------------
for pos in M.POS:
    L('  %s' % pos)
    for h in M.HORIZONS:
        s = A[(A.pos == pos) & (A.horizon == h)].sort_values('abs_rho_target', ascending=False)
        L('    +%dy  ' % h + ' | '.join(
            '%s %+.3f' % (r['column'][:26], r['rho_target']) for _, r in s.head(6).iterrows()))
    L('')

# ---------------------------------------------------------------------------------------------
L.sec('5  HOW MUCH OF IT IS AGE?')
# ---------------------------------------------------------------------------------------------
L('  Age is the largest single descriptor of the target, so the honest question for every other')
L('  input is what remains once age is held fixed.')
L('')
sub = A[(A.horizon == 1) & (A.column != 'age')].copy()
sub['attenuation'] = sub.abs_rho_target - sub.rho_partial_age.abs()
ag = sub.groupby(['pos', 'category']).agg(
    median_abs_rho=('abs_rho_target', 'median'),
    median_abs_partial=('rho_partial_age', lambda s: float(np.nanmedian(np.abs(s)))),
    median_attenuation=('attenuation', 'median')).round(4)
M.out('m04_age_partial.csv', ag.reset_index())
L(ag.to_string())
L('')
L('  Inputs whose association is largely age (|rho| > 0.10 at +1y, losing over half to age):')
lost = sub[(sub.abs_rho_target > 0.10) &
           (sub.rho_partial_age.abs() < 0.5 * sub.abs_rho_target)]
for _, r in lost.sort_values('attenuation', ascending=False).head(14).iterrows():
    L('    %-4s %-44s rho %+.3f -> partial %+.3f' %
      (r['pos'], r['column'][:44], r['rho_target'], r['rho_partial_age']))
L('  %d such input-cells.' % len(lost))

# ---------------------------------------------------------------------------------------------
L.sec('6  NON-MONOTONE STRUCTURE -- where a rank correlation understates the relationship')
# ---------------------------------------------------------------------------------------------
L('  dcor is zero only under independence, so a large dcor beside a small |rho| means the')
L('  relationship is there but not monotone.')
L('')
nm = A[(A.horizon == 1)].copy()
nm['gap'] = nm.dcor - nm.abs_rho_target
for _, r in nm.sort_values('gap', ascending=False).head(18).iterrows():
    L('    %-4s %-44s |rho| %.3f   dcor %.3f   curvature %+.4f' %
      (r['pos'], r['column'][:44], r['abs_rho_target'], r['dcor'], r['curvature']))
L('')
L('  Median dcor - |rho| by category (+1y): ')
L(nm.groupby('category').gap.median().round(4).to_string())

# ---------------------------------------------------------------------------------------------
L.sec('7  STABILITY ACROSS HORIZONS')
# ---------------------------------------------------------------------------------------------
L('  Does an input that matters at +1y still matter at +3y?')
for pos in M.POS:
    p = A[A.pos == pos].pivot_table(index='column', columns='horizon', values='rho_target')
    p = p.dropna()
    if len(p) < 5:
        continue
    L('    %-4s rank corr of rho across horizons: 1-2 %.3f · 2-3 %.3f · 1-3 %.3f  (n=%d)'
      % (pos, p[1].corr(p[2], method='spearman'), p[2].corr(p[3], method='spearman'),
         p[1].corr(p[3], method='spearman'), len(p)))
    #  the rate is over the SUBSET that clears the floor, not over every input
    strong = p[p[1].abs() > 0.05]
    sign = float((np.sign(strong[1]) == np.sign(strong[3])).mean()) if len(strong) else np.nan
    L('         sign agreement +1y vs +3y among the %d inputs with |rho_1| > 0.05: %.3f'
      % (len(strong), sign))

L('')
L('=' * 104)
L('   m04 complete')
L('=' * 104)
L.save()
