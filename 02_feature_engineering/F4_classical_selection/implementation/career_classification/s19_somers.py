# -*- coding: utf-8 -*-
"""
s19 -- a correction: Somers' D computed properly, and named properly.

CORRECTION ONLY. No threshold, rule or procedure changes; this re-does one measurement that the
previous round reported under the wrong name.

WHAT WENT WRONG. The previous round reported a column headed "Somers' D" that was in fact
Stuart's tau-c (`scipy.stats.kendalltau(variant='c')`). The two are different coefficients:

  Kendall tau-b   (C - D) / sqrt((n0 - Tx)(n0 - Ty))   symmetric, ties penalised in both margins
  Stuart tau-c    2m(C - D) / (n^2 (m - 1))            symmetric, rescaled for an r x c table
  Somers' D(Y|X)  (C - D) / (n0 - Tx)                  ASYMMETRIC: Y dependent, X independent

where n0 = n(n-1)/2, C and D are concordant and discordant pairs, and Tx, Ty are pairs tied on X
and on Y. Somers' D(Y|X) is the right one to name for feature selection, because it treats the
career class as the dependent variable and the feature as the predictor, and it excludes pairs tied
on the FEATURE rather than pairs tied on the target.

C - D is recovered exactly from tau-b, which scipy does compute:
    C - D = tau_b * sqrt((n0 - Tx) * (n0 - Ty))
so no O(n^2) pair enumeration is needed.

The conclusion is unchanged -- see section 3 -- but the number and the name are now correct.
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


def tie_pairs(v):
    """Number of pairs tied on v."""
    _, cnt = np.unique(v, return_counts=True)
    return float((cnt * (cnt - 1) / 2).sum())


def somers_dyx(x, y):
    """Somers' D(Y|X): (C - D) / (n0 - Tx). Asymmetric, with Y dependent."""
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 20:
        return np.nan, np.nan, np.nan
    xs, ys = x[m], y[m]
    n = len(xs)
    n0 = n * (n - 1) / 2.0
    tx, ty = tie_pairs(xs), tie_pairs(ys)
    tb = stats.kendalltau(xs, ys, variant='b').statistic
    tc = stats.kendalltau(xs, ys, variant='c').statistic
    if not np.isfinite(tb) or n0 - tx <= 0:
        return np.nan, tc, np.nan
    cmd = tb * np.sqrt(max(n0 - tx, 0.0) * max(n0 - ty, 0.0))
    return float(cmd / (n0 - tx)), float(tc), float(tb)


rows = []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            S = C.dataset_stats(v, p, s, 0, 0)
            y, X = S['y'], S['X']
            for i, c in enumerate(S['used']):
                st = S['obs'][i]
                sel, cr = C.passes(st)
                dyx, tc, tb = somers_dyx(X[c], y)
                rows.append(dict(dataset=key, setting=s, version=v, pos=p, feature=c,
                                 rho=abs(st[1]) if np.isfinite(st[1]) else np.nan,
                                 somers_dyx=abs(dyx) if np.isfinite(dyx) else np.nan,
                                 tau_c=abs(tc) if np.isfinite(tc) else np.nan,
                                 tau_b=abs(tb) if np.isfinite(tb) else np.nan,
                                 selected=sel, c_eta2=cr[0], c_rho=cr[1], c_cliff=cr[2]))
            print('   %-22s %d features' % (key, len(S['used'])))

T = pd.DataFrame(rows)
T.to_csv(os.path.join(C.EV, 's19_somers.csv'), index=False, encoding='utf-8-sig')
G = T.dropna(subset=['rho', 'somers_dyx', 'tau_c', 'tau_b'])

P('=' * 104)
P("s19 -- Somers' D, computed and named correctly")
P('=' * 104)
P()
P('   %d of %d feature-cells scored on all four ordinal coefficients.' % (len(G), len(T)))

P()
P('1. THE THREE COEFFICIENTS ARE NOT THE SAME STATISTIC')
P()
P('   %-22s %10s %10s %10s' % ('', 'median', 'mean', 'max'))
P('   ' + '-' * 56)
for lab, col in [("Spearman |rho|", 'rho'), ("Somers' |D(Y|X)|", 'somers_dyx'),
                 ("Stuart |tau-c|", 'tau_c'), ("Kendall |tau-b|", 'tau_b')]:
    P('   %-22s %10.4f %10.4f %10.4f' % (lab, G[col].median(), G[col].mean(), G[col].max()))
P()
P("   Somers' D(Y|X) excludes pairs tied on the FEATURE. With a continuous feature and a")
P('   three-level target almost no pairs are tied on the feature and most are tied on the target,')
P('   so D(Y|X) is close to Kendall tau-a and runs systematically SMALLER than Spearman rho, which')
P('   is computed on midranks. Stuart tau-c rescales for the table shape and runs smaller still.')
P('   Reporting any of them against the 0.10 benchmark that Cohen states for a CORRELATION would')
P('   be a category error.')

P()
P('2. HOW THEY RANK FEATURES')
P()
P('   %-34s %10s' % ('pair', 'Spearman rank correlation'))
P('   ' + '-' * 52)
for a, b, lab in [('rho', 'somers_dyx', "|rho| vs Somers' |D(Y|X)|"),
                  ('rho', 'tau_c', '|rho| vs Stuart |tau-c|'),
                  ('rho', 'tau_b', '|rho| vs Kendall |tau-b|'),
                  ('somers_dyx', 'tau_c', "Somers' |D| vs Stuart |tau-c|")]:
    P('   %-34s %21.4f' % (lab, stats.spearmanr(G[a], G[b])[0]))
P()
P('   All four order the features almost identically. They differ in SCALE, not in ranking.')

P()
P('3. WOULD SUBSTITUTING ONE CHANGE A SELECTION?')
P()
P('   A substitution needs a threshold. Since no published small-effect benchmark exists for')
P('   Somers D or Stuart tau-c, the only defensible comparison is to ask what threshold would')
P('   reproduce the same criterion pass rate as |rho| >= 0.10, and then whether selections move.')
P()
base_rate = G.c_rho.mean()
P('   |rho| >= 0.10 passes %.1f%% of cells.' % (100 * base_rate))
for col, lab in [('somers_dyx', "Somers' |D(Y|X)|"), ('tau_c', 'Stuart |tau-c|')]:
    thr = float(np.quantile(G[col].dropna(), 1 - base_rate))
    alt = ((G.c_eta2.astype(int) + (G[col] >= thr).astype(int) + G.c_cliff.astype(int)) >= 2)
    P('   %-20s matched threshold %.4f -> %d of %d selections change (%.2f%%)'
      % (lab, thr, int((alt != G.selected).sum()), len(G),
         100 * (alt != G.selected).mean()))
P()
P('   At the rate-matched threshold the substitution is close to a relabelling. The reason to keep')
P('   Spearman is therefore not that it performs better on these data -- it is that |rho| >= 0.10')
P('   is a published benchmark for a correlation coefficient (Cohen 1988), and the alternatives')
P('   would require a threshold chosen from our own data, which is exactly what the methodology')
P('   is trying to avoid for the relevance criteria.')

P()
P('4. WHAT THE PREVIOUS ROUND REPORTED')
P()
P('   The figure previously printed as "Somers D, rank correlation 0.9934 with rho" was Stuart')
P('   tau-c. The correct values are:')
P()
P("      Stuart tau-c      vs |rho|   rank correlation %.4f" % stats.spearmanr(G.rho, G.tau_c)[0])
P("      Somers' D(Y|X)    vs |rho|   rank correlation %.4f"
  % stats.spearmanr(G.rho, G.somers_dyx)[0])
P()
P('   The substantive conclusion is unchanged: every monotone ordinal coefficient ranks these')
P('   features the same way, and none of them has a published small-effect benchmark that Spearman')
P('   lacks. The name and the number are now correct.')

with open(os.path.join(C.EV, 's19_somers.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s19_somers.csv, s19_somers.txt')
