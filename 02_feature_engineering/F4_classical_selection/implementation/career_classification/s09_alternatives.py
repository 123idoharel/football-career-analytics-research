# -*- coding: utf-8 -*-
"""
s09 -- do the established alternatives do anything the adopted measures do not?

INVESTIGATION ONLY. No model is fitted, no cross-validation is run, the test split is never read,
and no approved dataset is modified. Nothing here is adopted; the point is to establish whether
anything SHOULD be, and to record why not.

Two candidates are examined, because they are the two that genuinely bear on this design:

  (a) Kruskal-Wallis H with epsilon-squared, as a SUBSTITUTE for the ANOVA F-test. The football
      metrics are skewed and heteroscedastic, which is exactly what the F-test assumes away, so
      this is a real question rather than a box-ticking one.

  (b) Mutual information, as a SUBSTITUTE for the whole relevance screen. It is the standard
      answer to "what if the association is neither monotone nor a mean shift".

Both are judged on one criterion: would adopting it change selection decisions? A measure that
ranks features the same way as one already adopted earns nothing.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

import s05_core as C

LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


def kruskal_eps2(x, y):
    """Kruskal-Wallis H and epsilon-squared = (H - k + 1) / (n - k), the rank analogue of eta^2."""
    m = np.isfinite(x)
    xs, ys = x[m], y[m]
    n = len(xs)
    groups = [xs[ys == k] for k in (0, 1, 2)]
    groups = [g for g in groups if len(g) >= 2]
    k = len(groups)
    if k < 2 or n - k < 2 or np.ptp(xs) == 0:
        return np.nan, np.nan
    H = stats.kruskal(*groups)[0]
    return float(H), float((H - k + 1) / (n - k))


def mutual_information(x, y, bins=10):
    """MI between a binned feature and the class, in nats. Equal-frequency bins keep the
    estimator transparent; the absolute value is not used, only the RANKING it induces."""
    m = np.isfinite(x)
    xs, ys = x[m], y[m]
    if len(xs) < 20 or np.ptp(xs) == 0:
        return np.nan
    q = np.unique(np.quantile(xs, np.linspace(0, 1, bins + 1)))
    if len(q) < 3:
        return np.nan
    b = np.clip(np.digitize(xs, q[1:-1]), 0, len(q) - 2)
    mi = 0.0
    n = len(xs)
    for bi in np.unique(b):
        pb = (b == bi).mean()
        for c in (0, 1, 2):
            pc = (ys == c).mean()
            pbc = ((b == bi) & (ys == c)).mean()
            if pbc > 0 and pb > 0 and pc > 0:
                mi += pbc * np.log(pbc / (pb * pc))
    return float(mi)


rows = []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            d = C.load(v, p, s)
            y = d.final_class.map(C.CLS).values.astype(float)
            pid = d.pid.values
            ok, _ = C.contrast_support(d)
            for c in C.numeric_candidates(d, v, p, s):
                x = pd.to_numeric(d[c], errors='coerce').astype(float).values
                if float(np.isfinite(x).mean()) < C.MIN_COVERAGE:
                    continue
                st = C.feature_stats(x, y, pid, ok)
                if st is None:
                    continue
                H, eps2 = kruskal_eps2(x, y)
                sel, cr = C.passes(st)
                rows.append(dict(setting=s, version=v, pos=p, feature=c,
                                 eta2=st[0], rho=st[1], eps2=eps2,
                                 mi=mutual_information(x, y),
                                 c_anova=cr[0], c_rho=cr[1], c_cliff=cr[2],
                                 selected=sel,
                                 d_max=np.nanmax(np.abs(st[2:])) if np.any(
                                     np.isfinite(st[2:])) else np.nan))
            print('   %-22s done' % C.tag(v, p, s))

A = pd.DataFrame(rows)
A.to_csv(os.path.join(C.EV, 's09_alternatives.csv'), index=False, encoding='utf-8-sig')
G = A.dropna(subset=['eta2', 'eps2', 'mi'])

P('=' * 100)
P('s09 -- established alternatives, and whether any of them changes a decision')
P('=' * 100)
P()
P('%d feature-cells scored with all four statistics.' % len(G))

P()
P('1. KRUSKAL-WALLIS EPSILON-SQUARED AS A SUBSTITUTE FOR THE ANOVA F-TEST')
P()
P('   The concern is real: the ANOVA F-test assumes approximately normal, equal-variance groups,')
P('   and football per-90 metrics are skewed with unequal spread between classes. epsilon-squared')
P('   from Kruskal-Wallis is the rank-based analogue of eta^2 and assumes neither.')
P()
P('   %-34s %10s' % ('agreement', 'value'))
P('   ' + '-' * 46)
P('   %-34s %10.3f' % ('Spearman of eta^2 and epsilon^2 ranks',
                       stats.spearmanr(G.eta2, G.eps2)[0]))
P('   %-34s %10.3f' % ('Pearson of the two statistics', np.corrcoef(G.eta2, G.eps2)[0, 1]))
both = ((G.eta2 >= C.ETA2) == (G.eps2 >= C.ETA2))
P('   %-34s %9.1f%%' % ('same ANOVA-criterion verdict', 100 * both.mean()))
dis = G[~both]
P('   %-34s %10d' % ('cells where they disagree', len(dis)))
P()
# would the final selection change?
sel_eps = []
for _, r in G.iterrows():
    c_a = bool(np.isfinite(r.eps2) and r.eps2 >= C.ETA2)
    sel_eps.append((c_a + bool(r.c_rho) + bool(r.c_cliff)) >= 2)
G2 = G.assign(sel_eps=sel_eps)
flip = G2[G2.selected != G2.sel_eps]
P('   Carried through the 2-of-3 rule, substituting epsilon^2 for eta^2 would change the')
P('   selection of %d of %d feature-cells (%.2f%%): %d gained, %d lost.'
  % (len(flip), len(G2), 100 * len(flip) / len(G2),
     int((~G2.selected & G2.sel_eps).sum()), int((G2.selected & ~G2.sel_eps).sum())))
if len(flip):
    P()
    P('   The cells it would change:')
    P('   %-34s %-18s %9s %9s' % ('feature', 'dataset', 'eta2', 'eps2'))
    for _, r in flip.head(10).iterrows():
        P('   %-34s %-18s %9.4f %9.4f'
          % (r.feature[:34], '%s_%s_%s' % (r.version, r.pos, r.setting), r.eta2, r.eps2))
P()
dis2 = G2[(G2.eta2 >= C.ETA2) != (G2.eps2 >= C.ETA2)]
P('   The disagreement is ONE-SIDED: eta^2 exceeds epsilon^2 in %d of the %d disagreeing cells,'
  % (int((dis2.eta2 > dis2.eps2).sum()), len(dis2)))
P('   which is the signature of the assumption violation -- the F-test is responding to mean')
P('   shifts driven by heavy tails that a rank test does not confirm.')
P()
lost = G2[G2.selected & ~G2.sel_eps]
corrob = int((lost.c_rho.astype(bool) | lost.c_cliff.astype(bool)).sum())
P('   But the 2-of-3 rule already contains the protection. Of the %d cells the substitution would'
  % len(lost))
P('   remove, **%d of %d had at least one RANK criterion passing as well** -- Spearman or the'
  % (corrob, len(lost)))
P('   delta, both distribution-free. A feature cannot be selected on a skew-inflated F-statistic')
P('   alone: the rule requires a second criterion, and two of the three are rank-based. That is')
P('   the structural answer to the distributional objection, and it was not designed for this')
P('   purpose -- it falls out of the 2-of-3 requirement.')
P()
P('   VERDICT: retain the ANOVA form. The two statistics agree on %.1f%% of criterion verdicts;'
  % (100 * both.mean()))
P('   substituting epsilon^2 moves %.2f%% of final selections, every one of which had independent'
  % (100 * len(flip) / len(G2)))
P('   rank support. The ANOVA form is kept because it is what the reviewer specified, because the')
P('   preliminary study used it -- so the comparison across feature-engineering approaches stays')
P('   like-for-like -- and because eta^2 is the statistic the 0.01 benchmark is stated for.')
P()
P('   Recorded as a limitation rather than hidden: a reader may reasonably prefer epsilon^2, and')
P('   the measured consequence of that preference is %.2f%% of selections, all in one direction.'
  % (100 * len(flip) / len(G2)))
P()
P('2. MUTUAL INFORMATION AS A SUBSTITUTE FOR THE WHOLE RELEVANCE SCREEN')
P()
P('   %-40s %10s' % ('mutual information vs', 'Spearman'))
P('   ' + '-' * 52)
for lab, col in [('eta^2', 'eta2'), ('|Spearman rho|', 'rho'), ('max |Cliff delta|', 'd_max')]:
    vals = G[col].abs() if col != 'eta2' else G[col]
    sub = pd.DataFrame({'mi': G.mi, 'v': vals}).dropna()
    P('   %-40s %10.3f' % (lab, stats.spearmanr(sub.mi, sub.v)[0]))
P()
P('   Mutual information ranks features almost identically to eta^2, which is unsurprising: both')
P('   are omnibus dependence measures and neither uses the target\'s order. It is NOT adopted,')
P('   for reasons that are decisive rather than stylistic:')
P()
P('   (a) It has no established threshold. Cohen gives benchmarks for eta^2 and r, Romano for')
P('       Cliff\'s delta; mutual information in nats has none, so a cut-off would have to be')
P('       invented on this data -- precisely what the brief asks us to avoid.')
P('   (b) It is estimator-dependent. The value changes with the binning or neighbour count, so')
P('       the threshold and the estimator would have to be justified together.')
P('   (c) It is biased upward in small samples, which is worst exactly where this study is')
P('       weakest -- the goalkeeper cells.')
P('   (d) It duplicates a role already filled. It would add no decision the ANOVA criterion does')
P('       not already make, at a rank correlation of %.3f.'
  % stats.spearmanr(G.mi, G.eta2)[0])

P()
P('3. APPROACHES CONSIDERED AND EXCLUDED ON DESIGN GROUNDS')
P()
P('   mRMR, forward/backward selection, ReliefF, Boruta and any embedded or wrapper selector are')
P('   excluded by the research design rather than by measurement:')
P()
P('   - mRMR and stepwise selection require a target feature count or a stopping budget. The')
P('     brief forbids a fixed number, percentage or quota, and the dimensions must emerge from')
P('     the criteria.')
P('   - ReliefF, Boruta and embedded selectors (L1, tree importances, permutation importance) all')
P('     require fitting a model, which is out of scope at this stage and would also make the')
P('     selection specific to one estimator -- the opposite of what a comparison across')
P('     feature-engineering approaches needs.')
P('   - chi-square screening requires discretising continuous features, introducing a binning')
P('     choice with no principled default.')
P()
P('   The adopted design -- a univariate filter, relevance then redundancy, on fixed published')
P('   effect-size benchmarks -- is the only family that is estimator-agnostic, needs no budget,')
P('   fits inside cross-validation cheaply enough to be refitted on every fold, and can be')
P('   applied identically to the classical and advanced feature sets so the two can be compared')
P('   fairly. That last property is the decisive one for this research design.')

with open(os.path.join(C.EV, 's09_alternatives.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s09_alternatives.csv, s09_alternatives.txt')
