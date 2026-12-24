# -*- coding: utf-8 -*-
"""
H12 -- THE CURVATURE FAMILY, REINSTATED  (reviewer item 4)

Part III excluded three families. Item 4 requires each exclusion to be re-examined, because a
negative out-of-fold AUC result from Part II's diagnostic logistic regression is not, on its own,
grounds to withhold an empirically motivated family from the pool. Re-examined:

  BINNED / QUARTILE / TOP-BAND INDICATORS -- the EXCLUSION STANDS, but the stated reason was
  wrong. Part III gave Part II's "quartile indicators predict worse in 58 of 64 cells" as the
  ground. That is a diagnostic-model result and item 4 says it cannot carry the decision. The
  correct and sufficient ground is SCOPE: a quartile boundary is a PERCENTILE OF THE POPULATION.
  Constructing it requires the cohort distribution, which the approved RAW methodology excludes.
  The AUC result is retained as corroborating evidence and is no longer the reason.

  CLUSTER / PLAYER-TYPE MEMBERSHIPS -- the EXCLUSION STANDS on the same corrected ground. A
  cluster label is read off centroids fitted to the population, so it is a population reference by
  construction. Part II's silhouette of 0.195-0.281 says the clusters are a continuum anyway, but
  that is corroboration, not the reason.

  A GENERAL BEND-AWARE FAMILY -- the EXCLUSION IS LIFTED IN PART. Its ground was the eta-squared
  bias correction, which is a measurement correction and not a model result, so item 4 does not
  reach it. But 22 metric-cells DO retain non-monotone structure after the correction, and those
  22 are an empirical motivation that Part III recorded and then did not act on. This file builds
  a curvature candidate for each of them.

WHAT A RANK STATISTIC CAN AND CANNOT SAY ABOUT x^2
  Every metric here is non-negative, so x -> x^2 is MONOTONE on its range. Cliff's delta and
  Spearman are invariant to it: the gain over the component is EXACTLY ZERO by construction, and
  that is not evidence against the family, exactly as for the log family T. The assessable question
  is LINEAR READABILITY, so this file measures Pearson r of the ordinal class against x, against
  x^2, and against the PAIR {x, x^2} via the multiple correlation -- the last being the form a
  linear model would actually see.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from _deep import EV, POS, VER, Out, load, mcol, fmt

O = Out('h12_curvature.txt')
O.head('H12 -- THE CURVATURE FAMILY (reviewer item 4)')

MS = pd.read_csv(os.path.join(EV, 'h01_metric_shape.csv'), encoding='utf-8-sig')
SURV = MS[MS.nonlin_gap > 0.02].copy()

O('   metric-cells retaining non-monotone structure after the bias correction : %d' % len(SURV))
O('   distinct (position, metric) pairs among them                            : %d'
  % SURV.groupby(['pos', 'metric']).ngroups)
O()
O('   %-5s %-38s %-6s %9s %9s %9s'
  % ('pos', 'metric', 'ver', 'eta2', 'null', 'eps2'))
O('-' * 104)
for r in SURV.sort_values(['pos', 'metric']).itertuples():
    O('   %-5s %-38s %-6s %9s %9s %9s'
      % (r.pos, r.metric[:38], r.version.replace('classification_', 'V'), fmt(r.eta2, 4),
         fmt(r.eta2_null, 4), fmt(r.eps2, 4)))


def multiple_r(X, y):
    """Multiple correlation of y on the columns of X -- what a linear model would see."""
    ok = np.isfinite(y)
    for j in range(X.shape[1]):
        ok &= np.isfinite(X[:, j])
    if ok.sum() < 30:
        return np.nan
    A = np.column_stack([np.ones(ok.sum()), X[ok]])
    yy = y[ok]
    try:
        beta, *_ = np.linalg.lstsq(A, yy, rcond=None)
    except np.linalg.LinAlgError:
        return np.nan
    pred = A @ beta
    if np.std(pred) < 1e-12 or np.std(yy) < 1e-12:
        return np.nan
    return abs(float(np.corrcoef(pred, yy)[0, 1]))


ROWS = []
for r in SURV.itertuples():
    d = load(r.version, r.pos)
    v = mcol(d, r.metric)
    y = d.y.values.astype(float)
    ok = np.isfinite(v) & np.isfinite(y)
    if ok.sum() < 30:
        continue
    r_lin = abs(float(pearsonr(v[ok], y[ok])[0]))
    r_sq = abs(float(pearsonr(v[ok] ** 2, y[ok])[0]))
    r_both = multiple_r(np.column_stack([v, v ** 2]), y)
    # THE NULL THIS STATISTIC NEEDS. Multiple R cannot FALL when a regressor is added in sample,
    # so pair_gain > 0 is guaranteed and "22 of 22 positive" would be vacuous. The honest
    # comparison is against what a MEANINGLESS second regressor buys: the same fit with x and a
    # random column, averaged over 200 draws. Only a gain clearly above that null is evidence.
    rng = np.random.default_rng(abs(hash((r.version, r.pos, r.metric))) % (2 ** 31))
    nulls = [multiple_r(np.column_stack([v, rng.normal(size=len(v))]), y) for _ in range(200)]
    nulls = [z for z in nulls if np.isfinite(z)]
    null_gain = float(np.mean(nulls)) - r_lin if nulls else np.nan
    null_p95 = (float(np.percentile(nulls, 95)) - r_lin) if nulls else np.nan
    ROWS.append(dict(version=r.version, pos=r.pos, metric=r.metric,
                     candidate='Q: %s squared' % r.metric, family='Q',
                     definition='(%s) ^ 2' % r.metric, components=r.metric,
                     eta2=r.eta2, eta2_null=r.eta2_null, eps2=r.eps2,
                     coverage=float(np.mean(np.isfinite(v))),
                     r_linear=r_lin, r_squared=r_sq, r_pair=r_both,
                     pair_gain=r_both - r_lin, squared_gain=r_sq - r_lin,
                     null_gain=null_gain, null_gain_p95=null_p95,
                     excess_over_null=(r_both - r_lin) - null_gain,
                     beats_null_p95=bool((r_both - r_lin) > null_p95),
                     n=int(ok.sum())))
Q = pd.DataFrame(ROWS)
Q.to_csv(os.path.join(EV, 'h12_curvature.csv'), index=False, encoding='utf-8-sig')

O.head('12.1 DOES A CURVATURE TERM IMPROVE LINEAR READABILITY?')
O('   r_linear  |Pearson r| of the ordinal class on x alone')
O('   r_pair    multiple |R| of the ordinal class on {x, x^2} -- the form a linear model sees')
O('   pair_gain the difference. This is the only one of the three that answers the question,')
O('             because a model carrying x^2 carries x beside it.')
O()
O('   null gain the SAME statistic with a RANDOM second column instead of x^2, mean of 200 draws.')
O('   excess    pair_gain minus that null. THIS is the number to read; pair_gain alone is')
O('             positive by construction and says nothing on its own.')
O()
O('   %-5s %-30s %-4s %8s %8s %8s %8s %7s'
  % ('pos', 'metric', 'ver', 'r_lin', 'r_pair', 'gain', 'null', 'excess'))
O('-' * 104)
for r in Q.sort_values('excess_over_null', ascending=False).itertuples():
    O('   %-5s %-30s %-4s %8s %8s %8s %8s %7s%s'
      % (r.pos, r.metric[:30], r.version[-1], fmt(r.r_linear, 4), fmt(r.r_pair, 4),
         fmt(r.pair_gain, 4), fmt(r.null_gain, 4), fmt(r.excess_over_null, 4),
         '  *' if r.beats_null_p95 else ''))
O()
O('   * the gain exceeds the 95th percentile of what a random column buys in that cell')
O()
O('   candidates built                      : %d' % len(Q))
O('   pair_gain > 0 (guaranteed, not a result): %d of %d' % (int((Q.pair_gain > 0).sum()), len(Q)))
O('   EXCEEDING THE RANDOM-COLUMN NULL        : %d' % int((Q.excess_over_null > 0).sum()))
O('   exceeding its 95th percentile           : %d' % int(Q.beats_null_p95.sum()))
O('   median excess over null                 : %s' % fmt(Q.excess_over_null.median(), 4))
O('   median null gain (the price of any extra column): %s' % fmt(Q.null_gain.median(), 4))
O('   by position:')
for pos in POS:
    g = Q[Q.pos == pos]
    if not len(g):
        continue
    O('     %-5s %3d candidates · median excess %s · %d beat the null 95th pct'
      % (pos, len(g), fmt(g.excess_over_null.median(), 4), int(g.beats_null_p95.sum())))

O.head('12.2 WHAT IS AND IS NOT BEING PROPOSED HERE')
O('   PROPOSED -- family Q, %d candidates, one per metric-cell that retained non-monotone' % len(Q))
O('   structure after the bias correction. Definition: the square of the raw metric, carried')
O('   ALONGSIDE the raw metric, never instead of it. It is a per-player transform of one of his')
O('   own values and needs no population reference of any kind.')
O()
O('   NOT PROPOSED -- an INTERIOR-OPTIMUM or DISTANCE-FROM-PEAK representation, which is the')
O('   form that would capture a bend most directly. Writing |x - v| requires a constant v')
O('   estimated from the development distribution. That is a POPULATION-DERIVED CONSTANT, and')
O('   whether the approved RAW methodology admits one is a question for the reviewer, not a')
O('   call to take here. It is raised in the inventory as an open scope question. The evidence')
O('   that would justify it -- the 22 surviving cells above -- is on the table either way.')
O()
O('   HONEST LIMITATION. Family Q shares family T\'s problem: on rank statistics it is')
O('   indistinguishable from the raw metric, so it cannot be compared to its component the way')
O('   the rest of the pool is. Its evidence is the eps2 column above plus the pair_gain column,')
O('   and both are weaker kinds of evidence than a Cliff\'s delta with a bootstrap interval.')
O('   The family is in the pool because the motivation is measured, not because it is proven.')
O.save()
print('   h12 complete: %d curvature candidates' % len(Q))
