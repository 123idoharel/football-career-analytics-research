# -*- coding: utf-8 -*-
"""
m23 -- the decision rule itself: what each combination of criteria retains, and what it lets
through by chance.

m21 established that the marginal and the partial Spearman are nearly independent as rankings
(rank agreement 0.0345) while Pearson, Kendall and distance correlation all track the marginal
closely.  That makes the rule question narrow and specific: given two criteria that genuinely
disagree, is the rule their union, their intersection, or one of them alone -- and what does each
cost under the null?

A union of two criteria cannot be assumed to inherit either one's null pass rate, so the null is
measured through the same union rather than argued about.

Development rows only.  No model is fitted, no feature is selected.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
from _x import partial_rho

LOG = M.Log('_m23.log')
RNG = np.random.default_rng(20261227)
FLOOR_N = 200
PERM_FEATURES = 20
PERM_DRAWS = 25
GRID = [0.03, 0.04, 0.05, 0.06, 0.07, 0.085, 0.10, 0.12]

#  The conditioning variables and their direct transforms cannot be screened on a partial that
#  removes them: partialling a variable on itself is not a weaker test, it is a meaningless one.
#  These are screened marginally and the rule says so explicitly.
CONDITIONED_OUT = {'age', 'mv_season_end_eur', 'mv_season_start_eur'}


def col(d, c):
    return np.where(M.valid(d, c).to_numpy(), pd.to_numeric(d[c], errors='coerce').to_numpy(float),
                    np.nan)


A = pd.read_csv(os.path.join(M.EVID, 'm21_measures.csv'))
A['partial_eligible'] = ~A['column'].isin(CONDITIONED_OUT)

# =================================================================================================
LOG.head('1  WHAT EACH RULE RETAINS')
# =================================================================================================
LOG("""
  Four rules, at each candidate threshold, over the %d measured cells:

    MARGINAL      |Spearman rho| alone -- the classification framework's ordinal criterion
    PARTIAL       |partial Spearman rho| alone, conditioning on age and log current valuation
    UNION         either criterion passes
    INTERSECTION  both criteria pass

  A cell whose feature IS one of the conditioning variables is scored on the marginal only; there
  are %d such cells and the rule treats them explicitly rather than letting a meaningless partial
  decide them.
""" % (len(A), int((~A.partial_eligible).sum())))

rows = []
for thr in GRID:
    mg = A.abs_rho >= thr
    pt = np.where(A.partial_eligible, A.abs_partial >= thr, mg)
    rows.append(dict(threshold=thr,
                     marginal=int(mg.sum()), partial=int(pt.sum()),
                     union=int((mg | pt).sum()), intersection=int((mg & pt).sum()),
                     union_share=float((mg | pt).mean()),
                     partial_only=int((pt & ~mg).sum()), marginal_only=int((mg & ~pt).sum())))
RU = pd.DataFrame(rows)
M.out('m23_rule_retention.csv', RU)
LOG(RU.to_string(index=False, float_format=lambda v: '%.4f' % v))

LOG('')
LOG('  by position, at |rho| >= 0.085 (distinct INPUTS passing at some horizon, not cells):')
per = []
for pos in M.POS:
    s = A[A['pos'] == pos]
    mg = s.abs_rho >= 0.085
    pt = np.where(s.partial_eligible, s.abs_partial >= 0.085, mg)
    n_in = s['column'].nunique()
    per.append(dict(pos=pos, n_inputs=n_in,
                    marginal=s.loc[mg, 'column'].nunique(),
                    partial=s.loc[pt, 'column'].nunique(),
                    union=s.loc[mg | pt, 'column'].nunique(),
                    intersection=s.loc[mg & pt, 'column'].nunique()))
PP = pd.DataFrame(per)
PP['union_share'] = PP.union / PP.n_inputs
M.out('m23_rule_by_position.csv', PP)
LOG(PP.to_string(index=False, float_format=lambda v: '%.4f' % v))

LOG('')
LOG('  what the union adds, by input category:')
mg = A.abs_rho >= 0.085
pt = np.where(A.partial_eligible, A.abs_partial >= 0.085, mg)
add = A[pt & ~mg]
for k, v in add.category.value_counts().items():
    LOG('    %-26s %4d cells' % (k, v))
LOG('    %-26s %4d cells  (the union\'s whole addition)' % ('TOTAL', len(add)))

# =================================================================================================
LOG.head('2  THE NULL PASS RATE OF EACH RULE')
# =================================================================================================
LOG("""
  The target is permuted and both statistics are recomputed FROM THE SAME PERMUTATION, so the
  union is evaluated on the same draw rather than on two independent ones.  That matters: the two
  criteria are nearly independent on the observed data, and if they were also independent under
  the null the union's rate would be close to the sum of the two.
""")
draws = {k: [] for k in ('marginal', 'partial')}
for pos in M.POS:
    d = M.load(pos, 'single')
    names = [c for c in M.metrics(pos, 'single') if c in d.columns][:PERM_FEATURES]
    age = col(d, 'age')
    vv = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = np.where(vv.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan)
    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy()
        y = d['y_%d' % h].to_numpy(float)
        for c in names:
            x = col(d, c)
            ok = t & np.isfinite(x) & np.isfinite(y)
            if ok.sum() < FLOOR_N:
                continue
            xr, yr, ar, lr = x[ok], y[ok], age[ok], lv[ok]
            for _ in range(PERM_DRAWS):
                q = RNG.permutation(yr.size)
                yp = yr[q]
                draws['marginal'].append(abs(M.spearman(xr, yp)))
                draws['partial'].append(abs(partial_rho(xr, yp, [ar, lr])))
    LOG('  %-4s permuted' % pos)

mgd = np.array(draws['marginal'])
ptd = np.array(draws['partial'])
LOG('')
LOG('  %d paired null draws' % mgd.size)
LOG('  correlation between the two statistics UNDER THE NULL: %.4f'
    % M.spearman(mgd, ptd))
nl = []
for thr in GRID:
    a, b = mgd >= thr, ptd >= thr
    nl.append(dict(threshold=thr, marginal_null=float(a.mean()), partial_null=float(b.mean()),
                   union_null=float((a | b).mean()),
                   intersection_null=float((a & b).mean()),
                   sum_of_rates=float(a.mean() + b.mean())))
NL = pd.DataFrame(nl)
M.out('m23_rule_null.csv', NL)
LOG(NL.to_string(index=False, float_format=lambda v: '%.6f' % v))

LOG('')
LOG('  observed-to-null ratio for the union, where the null rate is non-zero:')
J = RU.merge(NL, on='threshold')
J['union_ratio'] = J.union_share / J.union_null.replace(0.0, np.nan)
M.out('m23_rule_ratio.csv', J)
for _, r in J.iterrows():
    if np.isfinite(r.union_ratio):
        LOG('    %.3f   retains %.4f, null %.6f, ratio %8.1f'
            % (r.threshold, r.union_share, r.union_null, r.union_ratio))
    else:
        LOG('    %.3f   retains %.4f, null 0.000000, ratio UNDEFINED -- no null draw reaches it'
            % (r.threshold, r.union_share))

# =================================================================================================
LOG.head('3  WOULD A THIRD CRITERION CHANGE ANYTHING?')
# =================================================================================================
LOG("""
  m21 measured that distance correlation and Pearson each move about 5% of rate-matched decisions
  against the marginal Spearman, while the partial moves 21%.  The question left is whether adding
  one of them to the two-criterion rule changes the SET that rule selects.
""")
mg = A.abs_rho >= 0.085
pt = np.where(A.partial_eligible, A.abs_partial >= 0.085, mg)
base = mg | pt
third = []
for name, series in [('dcor', A.dcor), ('abs_pearson', A.abs_pearson),
                     ('abs_tau_b', A.abs_tau_b)]:
    s = series.dropna()
    thr = float(np.quantile(s, 1.0 - float(mg.mean())))
    v = series >= thr
    adds = int((v & ~base & series.notna()).sum())
    third.append(dict(criterion=name, rate_matched_threshold=thr,
                      adds_to_union=adds,
                      share_of_union=adds / max(int(base.sum()), 1)))
    LOG('    %-14s at %.4f adds %3d cells to the %d the two-criterion union already has (%.1f%%)'
        % (name, thr, adds, int(base.sum()), 100.0 * adds / max(int(base.sum()), 1)))
M.out('m23_third_criterion.csv', pd.DataFrame(third))

LOG('')
LOG('  the cells a third criterion would add, listed -- a third criterion is only worth')
LOG('  adopting if these are professionally coherent rather than a tail of the measure:')
for name, series in [('dcor', A.dcor), ('abs_pearson', A.abs_pearson)]:
    s = series.dropna()
    thr = float(np.quantile(s, 1.0 - float(mg.mean())))
    adds = A[(series >= thr) & ~base & series.notna()]
    LOG('    %s:' % name)
    for _, r in adds.nlargest(min(6, len(adds)), series.name).iterrows():
        LOG('      %-4s h%d %-42s rho %.4f partial %.4f %s %.4f'
            % (r['pos'], r.horizon, r['column'][:42], r.abs_rho, r.abs_partial, name,
               r[series.name]))
    if adds.empty:
        LOG('      none')

# =================================================================================================
LOG.head('4  THE CATEGORICAL CRITERION')
# =================================================================================================
LOG("""
  The classification framework assesses an unordered categorical on group omega^2 >= 0.010.  That
  statistic does NOT transfer, because the roles swap: there, eta^2 decomposes the FEATURE's
  variance between the target's classes; here the categorical is the feature and the target is
  continuous, so the same arithmetic decomposes THE TARGET's variance between the feature's levels.
  Different quantity, so the 0.010 benchmark is not available.

  Measured instead on the CORRELATION RATIO eta = sqrt(omega^2), which is bounded in [0, 1],
  reduces to |r| for a two-level categorical with a linear relationship, and is therefore on the
  same scale as the numeric criteria and governed by the same published benchmark.  omega^2 rather
  than eta^2 because eta^2 is biased upward with the number of levels.
""")
out = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for c in [x for x in M.inputs(pos, 'single') if x in ('foot', 'pos_primary')]:
        for h in M.HORIZONS:
            m = M.valid(d, c) & M.target_mask(d, h)
            g = d.loc[m, c].astype(str).to_numpy()
            y = d.loc[m, 'y_%d' % h].to_numpy(float)
            ok = np.isfinite(y)
            g, y = g[ok], y[ok]
            lv, cnt = np.unique(g, return_counts=True)
            keep = set(lv[cnt >= 10])
            g = np.where(np.isin(g, list(keep)), g, '__other__')
            lv = np.unique(g)
            k, n = len(lv), y.size
            if k < 2 or n < FLOOR_N:
                continue
            gm = y.mean()
            ssb = sum((y[g == l]).size * ((y[g == l]).mean() - gm) ** 2 for l in lv)
            sst = ((y - gm) ** 2).sum()
            msw = (sst - ssb) / (n - k)
            omega2 = max((ssb - (k - 1) * msw) / (sst + msw), 0.0)
            nul = []
            for _ in range(200):
                yp = y[RNG.permutation(n)]
                b = sum((yp[g == l]).size * ((yp[g == l]).mean() - gm) ** 2 for l in lv)
                nul.append(b / sst)
            out.append(dict(pos=pos, column=c, horizon=h, n=n, levels=k,
                            eta2=ssb / sst, omega2=omega2,
                            eta=float(np.sqrt(omega2)),
                            null_p95_eta2=float(np.percentile(nul, 95)),
                            null_p95_eta=float(np.sqrt(np.percentile(nul, 95)))))
CAT = pd.DataFrame(out)
M.out('m23_categorical.csv', CAT)
LOG(CAT.to_string(index=False, float_format=lambda v: '%.6f' % v))
LOG('')
LOG('  max eta^2 %.6f, max omega^2 %.6f, max correlation ratio eta %.6f'
    % (CAT.eta2.max(), CAT.omega2.max(), CAT.eta.max()))
LOG('  cells where eta^2 exceeds its own permutation p95: %d of %d'
    % (int((CAT.eta2 > CAT.null_p95_eta2).sum()), len(CAT)))
LOG('  cells reaching omega^2 >= 0.010, the classification threshold: %d'
    % int((CAT.omega2 >= 0.010).sum()))
LOG('  cells reaching eta >= 0.085, the proposed threshold:          %d'
    % int((CAT.eta >= 0.085).sum()))
LOG('')
LOG('  the two strongest cells:')
for _, r in CAT.nlargest(2, 'omega2').iterrows():
    LOG('    %-4s %-12s h%d  eta^2 %.4f  omega^2 %.4f  eta %.4f  floor(eta^2) %.4f'
        % (r['pos'], r['column'], r.horizon, r.eta2, r.omega2, r.eta, r.null_p95_eta2))

LOG('')
LOG('m23 complete')
LOG.save()
