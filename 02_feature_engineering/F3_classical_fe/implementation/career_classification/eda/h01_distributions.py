# -*- coding: utf-8 -*-
"""
H01 -- DISTRIBUTIONS, NON-LINEARITY, AND WHAT THEY MOTIVATE.

PART III OPENS HERE. Parts I and II asked how strongly things separate the classes and whether that
survives conditioning. This part asks a CONSTRUCTION question: what shape is each variable, what
shape is its relationship to the outcome, and what representation does that motivate?

RESEARCH QUESTIONS
  1.1  How skewed and how zero-inflated is each raw metric? Skew motivates a transformation; zero
       inflation forbids some of them and makes a ratio undefined.
  1.2  Is the relationship between a metric and the class ladder MONOTONE, or is there structure a
       rank statistic cannot see? A rank statistic is invariant to every monotone transform, so it
       is blind to exactly the question a transformation answers.
  1.3  Which metrics are non-monotone against the outcome, and what does that motivate?
  1.4  Does a log transform measurably improve the LINEAR readability of a variable? This is the
       evidence base for family G of the candidate pool -- and it has to be a non-rank statistic.
  1.5  Housekeeping: which quantities we might have built already exist as raw inputs?

WHAT IS AND IS NOT EVIDENCE HERE
  This script measures ASSOCIATION and SHAPE. It makes no statement about incremental predictive
  contribution, which is a later and separate stage. A transformation that leaves rank association
  untouched is still a real proposal if it makes the variable linearly readable, because most
  classical models read linearly.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis, pearsonr
from _deep import (EV, POS, VER, Out, load, metrics, mcol, cov, spearman, tax, fmt, valid)

O = Out('h01_distributions.txt')
O.head('H01 -- DISTRIBUTIONS, NON-LINEARITY AND WHAT THEY MOTIVATE')
O('   Development rows only. Association and shape evidence; no selection statistic appears here.')

TX = tax()
AREA = {(r.position, r.metric): r.area for r in TX.itertuples()}
KIND = {(r.position, r.metric): r.kind for r in TX.itertuples()}


def eta2_bins(x, y, nbins=10):
    """
    Correlation ratio of the ordinal class on BINS of x: the share of class variance explained by
    where the player sits in x's distribution, with no assumption that the relationship is monotone
    or linear. Compared against the squared rank correlation, it isolates non-monotone structure.

    BIAS. eta2 is upward-biased: splitting n rows into k bins explains (k-1)/(n-1) of the variance
    ON AVERAGE EVEN WHEN x IS PURE NOISE. At n = 110 with 10 bins that is 0.083, which is the size
    of the largest "non-linearity" an uncorrected scan reports. The corrected statistic
        eps2 = (eta2 - null) / (1 - null),  null = (k-1)/(n-1)
    is therefore what this function returns alongside the raw value, and only eps2 is interpreted.
    """
    m = ~np.isnan(x)
    x, y = x[m], np.asarray(y, float)[m]
    if len(x) < 60 or len(np.unique(x)) < 5:
        return np.nan, np.nan, np.nan, np.nan
    try:
        b = pd.qcut(pd.Series(x), nbins, labels=False, duplicates='drop').values
    except ValueError:
        return np.nan, np.nan, np.nan, np.nan
    gm = y.mean()
    sst = ((y - gm) ** 2).sum()
    if sst <= 0:
        return np.nan, np.nan, np.nan, np.nan
    ssb = 0.0
    for g in np.unique(b[~np.isnan(b.astype(float))]):
        s = y[b == g]
        ssb += len(s) * (s.mean() - gm) ** 2
    k = int(len(np.unique(b)))
    n = len(x)
    e2 = float(ssb / sst)
    null = (k - 1.0) / (n - 1.0)
    eps2 = (e2 - null) / (1.0 - null) if null < 1 else np.nan
    return e2, k, float(null), float(eps2)


# ---------------------------------------------------------------- 1.1 shape of each metric
O.head('1.1 THE SHAPE OF THE RAW METRICS')
ROWS = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values
        for m in metrics(ver, pos):
            v = mcol(d, m)
            ok = ~np.isnan(v)
            if ok.sum() < 40:
                continue
            x = v[ok]
            zero = float((x == 0).mean())
            sk = float(skew(x)) if x.std() > 0 else np.nan
            ku = float(kurtosis(x)) if x.std() > 0 else np.nan
            ro = spearman(v, y)
            e2, nb, e2null, eps2 = eta2_bins(v, y)
            # log readability, only where the variable is non-negative
            pr = prl = np.nan
            if np.nanmin(x) >= 0:
                try:
                    pr = abs(float(pearsonr(x, y[ok])[0]))
                    prl = abs(float(pearsonr(np.log1p(x), y[ok])[0]))
                except Exception:
                    pass
            ROWS.append(dict(version=ver, pos=pos, metric=m,
                             area=AREA.get((pos, m), '?'), kind=KIND.get((pos, m), '?'),
                             coverage=cov(d, m), zero_share=zero, skewness=sk, kurtosis=ku,
                             rho_ord=ro, eta2=e2, nbins=nb, eta2_null=e2null, eps2=eps2,
                             nonlin_gap=(eps2 - ro ** 2) if (eps2 == eps2 and ro == ro) else np.nan,
                             nonlin_gap_raw=(e2 - ro ** 2) if (e2 == e2 and ro == ro) else np.nan,
                             pearson_raw=pr, pearson_log=prl,
                             log_gain=(prl - pr) if (pr == pr and prl == prl) else np.nan))
D = pd.DataFrame(ROWS)
D.to_csv(os.path.join(EV, 'h01_metric_shape.csv'), index=False, encoding='utf-8-sig')

O('   %-5s %8s %12s %12s %14s %14s %14s'
  % ('pos', 'metrics', 'median skew', 'skew > 2', 'zero share>.2', 'zero share>.5', 'median cov'))
O('-' * 104)
for pos in POS:
    g = D[(D.pos == pos) & (D.version == 'classification_A')]
    O('   %-5s %8d %12s %12d %14d %14d %14s'
      % (pos, len(g), fmt(g.skewness.median(), 2), int((g.skewness > 2).sum()),
         int((g.zero_share > 0.2).sum()), int((g.zero_share > 0.5).sum()),
         fmt(g.coverage.median(), 4)))
O()
O('   The ten most skewed metric-cells (these are what motivate a transformation):')
O('   %-5s %-42s %9s %9s %10s %11s'
  % ('pos', 'metric', 'skew', 'zero', 'coverage', 'kurtosis'))
for r in D[D.version == 'classification_A'].sort_values('skewness', ascending=False).head(10).itertuples():
    O('   %-5s %-42s %9s %9s %10s %11s'
      % (r.pos, r.metric[:42], fmt(r.skewness, 2), fmt(r.zero_share, 3), fmt(r.coverage, 4),
         fmt(r.kurtosis, 1)))

# ---------------------------------------------------------------- 1.2 non-linearity
O.head('1.2 IS THE RELATIONSHIP TO THE CLASS LADDER MONOTONE?')
O('   eta2      share of class variance explained by DECILE of the metric -- assumes nothing about')
O('             the shape of the relationship')
O('   null      what eta2 reaches ON NOISE ALONE at this n and bin count: (k-1)/(n-1)')
O('   eps2      the bias-corrected version, (eta2 - null) / (1 - null) -- the only one interpreted')
O('   rho_ord^2 the share a monotone rank relationship would explain')
O('   gap       eps2 - rho_ord^2: structure a rank statistic cannot see, after the bias is removed')
O()
O('   THE BIAS IS NOT A TECHNICALITY HERE. An uncorrected scan puts goalkeepers at the top of the')
O('   non-linearity ranking with gaps of 0.06-0.16. The goalkeeper null is %.4f -- almost exactly'
  % float(D[D.pos == 'GK'].eta2_null.max()))
O('   those values. Uncorrected, this section would have proposed bend-aware goalkeeper features')
O('   built entirely on noise.')
O()
O('   %-16s %-5s %8s %8s %11s %11s %11s %11s'
  % ('version', 'pos', 'metrics', 'null', 'median eta2', 'median eps2', 'gap > 0.01', 'gap > 0.02'))
O('-' * 104)
for ver in VER:
    for pos in POS:
        g = D[(D.version == ver) & (D.pos == pos) & D.nonlin_gap.notna()]
        if not len(g):
            continue
        O('   %-16s %-5s %8d %8s %11s %11s %11d %11d'
          % (ver.replace('classification_', 'V'), pos, len(g), fmt(g.eta2_null.median(), 4),
             fmt(g.eta2.median(), 4), fmt(g.eps2.median(), 4),
             int((g.nonlin_gap > 0.01).sum()), int((g.nonlin_gap > 0.02).sum())))
O()
O('   The twenty largest non-linearity gaps -- each is a metric whose relationship to career class')
O('   BENDS, and therefore a motivated case for a non-monotone representation:')
O('   %-16s %-5s %-34s %8s %8s %8s %9s %8s'
  % ('version', 'pos', 'metric', 'eta2', 'null', 'eps2', 'rho_ord', 'gap'))
top = D[D.nonlin_gap.notna()].sort_values('nonlin_gap', ascending=False).head(20)
for r in top.itertuples():
    O('   %-16s %-5s %-34s %8s %8s %8s %9s %8s'
      % (r.version.replace('classification_', 'V'), r.pos, r.metric[:34],
         fmt(r.eta2, 4), fmt(r.eta2_null, 4), fmt(r.eps2, 4), fmt(r.rho_ord, 4),
         fmt(r.nonlin_gap, 4)))
top.to_csv(os.path.join(EV, 'h01_nonlinear_top.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 1.3 shape of the bend
O.head('1.3 WHAT SHAPE IS THE BEND? -- DECILE PROFILES OF THE LEADING NON-LINEAR METRICS')
O('   Superstar rate by decile of the metric. A rise-then-fall is an OPTIMUM; a flat-then-jump is')
O('   a threshold; a fall-then-rise is a U. Each shape motivates a different construction.')
O()
PROF = []
for r in top.head(10).itertuples():
    d = load(r.version, r.pos)
    v = mcol(d, r.metric)
    sup = d.final_class.eq('Superstar').values.astype(float)
    ok = ~np.isnan(v)
    b = pd.qcut(pd.Series(v[ok]), 10, labels=False, duplicates='drop').values
    rates = [float(sup[ok][b == q].mean()) if (b == q).sum() else np.nan
             for q in range(int(np.nanmax(b)) + 1)]
    arr = np.array(rates, float)
    peak = int(np.nanargmax(arr))
    shape = ('rising' if peak >= len(arr) - 2 else
             ('falling' if peak <= 1 else 'interior optimum at decile %d' % (peak + 1)))
    O('   %s/%-4s %-36s  %s'
      % (r.version.replace('classification_', 'V'), r.pos, r.metric[:36],
         ' '.join('%.2f' % x if x == x else '  . ' for x in arr)))
    O('        -> %s' % shape)
    PROF.append(dict(version=r.version, pos=r.pos, metric=r.metric, shape=shape,
                     **{'d%d' % (i + 1): x for i, x in enumerate(arr)}))
pd.DataFrame(PROF).to_csv(os.path.join(EV, 'h01_decile_profiles.csv'), index=False,
                          encoding='utf-8-sig')

# ---------------------------------------------------------------- 1.4 log readability
O.head('1.4 DOES A LOG TRANSFORM MAKE A VARIABLE MORE LINEARLY READABLE?')
O('   |Pearson r| with the ordinal class, raw against log1p. A RANK statistic cannot answer this --')
O('   it is invariant to every monotone transform -- so the evidence has to be a linear one.')
O('   Positive log_gain = the transform makes the association more linear.')
O()
L = D[D.log_gain.notna()]
O('   metric-cells assessed: %s   log helps: %s (%.3f)   median gain %s'
  % (format(len(L), ',d'), format(int((L.log_gain > 0).sum()), ',d'),
     float((L.log_gain > 0).mean()), fmt(L.log_gain.median(), 4)))
O()
O('   By skewness band -- the transform should pay where the variable is actually skewed:')
O('   %-22s %10s %14s %14s'
  % ('skew band', 'cells', 'log helps', 'median gain'))
O('-' * 104)
for lo, hi, lab in [(-99, 0.5, 'near-symmetric < 0.5'), (0.5, 1.0, '0.5 - 1.0'),
                    (1.0, 2.0, '1.0 - 2.0'), (2.0, 4.0, '2.0 - 4.0'), (4.0, 999, 'extreme > 4')]:
    g = L[(L.skewness >= lo) & (L.skewness < hi)]
    if not len(g):
        continue
    O('   %-22s %10d %13.3f %14s'
      % (lab, len(g), float((g.log_gain > 0).mean()), fmt(g.log_gain.median(), 4)))
O()
O('   The economic block, which is the most skewed information in the data:')
O('   %-16s %-5s %-16s %9s %12s %12s %10s'
  % ('version', 'pos', 'field', 'skew', '|r| raw', '|r| log', 'gain'))
ECON = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        y = d.y.values
        for f in ['mv_start_eur', 'mv_end_eur']:
            v = mcol(d, f)
            ok = ~np.isnan(v) & (v > 0)
            if ok.sum() < 40:
                continue
            pr = abs(float(pearsonr(v[ok], y[ok])[0]))
            prl = abs(float(pearsonr(np.log(v[ok]), y[ok])[0]))
            sk = float(skew(v[ok]))
            if pos == 'DEF':
                O('   %-16s %-5s %-16s %9s %12s %12s %10s'
                  % (ver.replace('classification_', 'V'), pos, f, fmt(sk, 2), fmt(pr, 4),
                     fmt(prl, 4), fmt(prl - pr, 4)))
            ECON.append(dict(version=ver, pos=pos, field=f, skewness=sk, r_raw=pr, r_log=prl,
                             gain=prl - pr))
E = pd.DataFrame(ECON)
E.to_csv(os.path.join(EV, 'h01_econ_log.csv'), index=False, encoding='utf-8-sig')
O()
O('   pooled over all 16 field-cells: median skew %s, |r| raw %s -> |r| log %s, gain %s'
  % (fmt(E.skewness.median(), 2), fmt(E.r_raw.median(), 4), fmt(E.r_log.median(), 4),
     fmt(E.gain.median(), 4)))
O('   log improves linear readability in %d of %d field-cells.'
  % (int((E.gain > 0).sum()), len(E)))

# ---------------------------------------------------------------- 1.5 housekeeping
O.head('1.5 WHAT ALREADY EXISTS AS A RAW INPUT -- SO WE DO NOT PROPOSE IT AGAIN')
O('   Before constructing anything, check whether the vocabulary already contains it.')
O()
d = load('classification_A', 'GK')
pg = mcol(d, 'Prevented goals per 90')
diff = mcol(d, 'xG against per 90') - mcol(d, 'Conceded goals per 90')
ok = ~np.isnan(pg) & ~np.isnan(diff)
r = spearman(pg, diff)
O('   GK "Prevented goals per 90" IS a raw input, and equals xG against - conceded:')
O('     rank correlation with (xG against - conceded) = %s over %d rows; max |difference| = %s'
  % (fmt(r, 4), int(ok.sum()), fmt(float(np.nanmax(np.abs(pg[ok] - diff[ok]))), 4)))
O('     -> the Part II proposal D18 (prevented goals) is WITHDRAWN as redundant. It is not a')
O('        feature to construct; it is already there, and the two components are also already there.')
O()
already = {
    'GK': ['Prevented goals per 90', 'Save rate, %', 'clean_sheet_rate'],
    'DEF': ['Successful defensive actions per 90', 'Successful attacking actions per 90',
            'PAdj Interceptions', 'PAdj Sliding tackles', 'Goal conversion, %'],
}
for pos, lst in already.items():
    ms = metrics('classification_A', pos)
    O('   %s already supplies as RAW: %s' % (pos, ', '.join(x for x in lst if x in ms)))
O()
O('   NOTE ON "PAdj" FIELDS. PAdj Interceptions and PAdj Sliding tackles are possession-adjusted')
O('   by the provider. They are supplied as raw inputs and are used as such; this investigation')
O('   constructs no further possession adjustment of its own.')

O.head('WHAT H01 ESTABLISHES, AND WHAT IT MOTIVATES')
A = D[D.version == 'classification_A']
O('   EVERY COUNT BELOW NAMES ITS DENOMINATOR. The distributional facts are version-invariant --')
O('   Version A is a subset of Version B and the metric values are the same numbers -- so items 1')
O('   and 2 are counted once, over Version A\'s %d metric-cells. Items 3 and 4 are about the'
  % len(A))
O('   RELATIONSHIP to the class label, which does differ between versions, so they are counted')
O('   over all %d metric-cells of both versions.' % len(D))
O()
O('   1. The vocabulary is strongly right-skewed: median skew %s, and %d of %d Version A'
  % (fmt(A.skewness.median(), 2), int((A.skewness > 2).sum()), len(A)))
O('      metric-cells exceed skew 2. -> MOTIVATES the transformation family (T) of the pool.')
O('   2. Zero-inflation affects %d of %d Version A metric-cells above a 0.20 zero share and %d'
  % (int((A.zero_share > 0.2).sum()), len(A), int((A.zero_share > 0.5).sum())))
O('      above 0.50. -> CONSTRAINS which transforms and which ratios are definable.')
O('   3. NON-MONOTONE STRUCTURE MOSTLY DISAPPEARS UNDER THE BIAS CORRECTION. Uncorrected, %d of'
  % int((D.nonlin_gap_raw > 0.02).sum()))
O('      %d metric-cells looked non-monotone by more than 0.02; corrected, %d do -- and they are'
  % (len(D), int((D.nonlin_gap > 0.02).sum())))
O('      concentrated in forwards (%s), while the goalkeeper cells that led the uncorrected'
  % ', '.join('%s %d' % (p, int(((D.nonlin_gap > 0.02) & (D.pos == p)).sum()))
              for p in ['FWD', 'GK', 'MID', 'DEF']))
O('      ranking were measuring their own bin count.')
O('      -> DOES NOT MOTIVATE a general bend-aware family. Candidates of that kind are proposed')
O('         only where the corrected gap survives AND a football reason exists.')
O('   4. LOG DOES NOT HELP THE ECONOMIC BLOCK -- it helps in only %d of %d market-value field-cells'
  % (int((E.gain > 0).sum()), len(E)))
O('      (median |r| %s raw against %s logged). The class signal in market value lives in the'
  % (fmt(E.r_raw.median(), 4), fmt(E.r_log.median(), 4)))
O('      EXTREME UPPER TAIL -- which is exactly what a log compresses. Against expectation, and')
O('      against the Part II suggestion D9, the raw euro scale is the more linearly readable one.')
O('      -> The transformation family is restricted to the %d metric-cells with skew > 2 where'
  % int((L[(L.skewness > 2)].log_gain > 0).sum()))
O('         log1p measurably helps, and is NOT applied to market value.')
O('   5. Prevented goals already exists as a raw GK input; Part II D18 is withdrawn.')
O.save()
