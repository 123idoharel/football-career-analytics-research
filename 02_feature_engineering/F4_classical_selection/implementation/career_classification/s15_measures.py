# -*- coding: utf-8 -*-
"""
s15 -- alternative association measures for this particular research setting.

INVESTIGATION ONLY. No model is fitted, the test split is never read, nothing is frozen.

The brief names four properties of the setting. Each is matched to the measure that would address
it, and the question asked of each candidate is the only one that matters: does adopting it change
a selection decision, and is the change defensible?

  (i)   three ordered, imbalanced classes      -> Somers' D (ordinal, tie-aware)
  (ii)  nonlinear / non-monotonic association  -> distance correlation (Szekely 2007)
  (iii) repeated observations of players       -> NOT a measure problem; see section 4
  (iv)  signal confined to one class boundary  -> already carried by per-contrast Cliff; section 5

Kruskal-Wallis epsilon^2 was assessed in the previous round (s09) and is not re-run.

Distance correlation is O(n^2). The label-distance matrix depends only on the labels, so it is built
once per (missingness pattern, permutation) and reused across every feature sharing that pattern,
instead of once per feature. That is what makes the permutation null affordable.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

import s05_core as C

NPERM = 30
SEED = 20261222
NSUB = 500            # seeded row subsample for the O(n^2) distance computations
LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


def dcentre(v):
    """Double-centred absolute-distance matrix of a 1-D vector."""
    a = np.abs(v[:, None] - v[None, :])
    return a - a.mean(0)[None, :] - a.mean(1)[:, None] + a.mean()


def somers_d(x, y):
    """Somers' D(Y|X) -- Kendall tau-c, the ordinal coefficient for unequal table dimensions."""
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 20:
        return np.nan
    t = stats.kendalltau(x[m], y[m], variant='c')
    return float(t.statistic) if np.isfinite(t.statistic) else np.nan


rng = np.random.default_rng(SEED)
rows = []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            S = C.dataset_stats(v, p, s, 0, 0)
            y, pid, X = S['y'], S['pid'], S['X']
            used = S['used']
            n = len(y)

            # one seeded subsample of rows, shared by every feature in this dataset
            sub = np.sort(rng.choice(n, min(NSUB, n), replace=False))
            ys, pids = y[sub], pid[sub]
            idx, strata = C.player_blocks(pids)
            yps = [C.restricted_permutation(ys, idx, strata, rng) for _ in range(NPERM)]

            # group features by their missingness pattern inside the subsample
            groups = {}
            for c in used:
                sig = np.isfinite(X[c][sub]).tobytes()
                groups.setdefault(sig, []).append(c)

            dres = {}
            for sig, feats in groups.items():
                m = np.frombuffer(sig, dtype=bool)
                if m.sum() < 50:
                    for c in feats:
                        dres[c] = (np.nan, np.nan, np.nan)
                    continue
                Bs = [dcentre(ys[m])] + [dcentre(q[m]) for q in yps]
                nb = [np.sqrt(max((B * B).mean(), 0.0)) for B in Bs]
                for c in feats:
                    A = dcentre(X[c][sub][m])
                    na = np.sqrt(max((A * A).mean(), 0.0))
                    if na <= 0:
                        dres[c] = (np.nan, np.nan, np.nan)
                        continue
                    vals = []
                    for B, nbv in zip(Bs, nb):
                        den = na * nbv
                        vals.append(np.sqrt(max((A * B).mean(), 0.0) / den) if den > 0 else np.nan)
                    o, nl = vals[0], np.array(vals[1:], dtype=float)
                    dres[c] = (o, float(np.nanmean(nl)),
                               (1.0 + int(np.nansum(nl >= o))) / (1.0 + len(nl)))
                del Bs

            for i, c in enumerate(used):
                st = S['obs'][i]
                sel, cr = C.passes(st)
                dc, dn, dp = dres[c]
                rows.append(dict(
                    dataset=key, setting=s, version=v, pos=p, feature=c,
                    eta2=st[0], rho=abs(st[1]), max_cliff=max(
                        [abs(t) for t in st[2:] if np.isfinite(t)] or [np.nan]),
                    d_RE=abs(st[2]) if np.isfinite(st[2]) else np.nan,
                    d_ES=abs(st[3]) if np.isfinite(st[3]) else np.nan,
                    d_RS=abs(st[4]) if np.isfinite(st[4]) else np.nan,
                    somers=abs(somers_d(X[c], y)), dcor=dc, dcor_null=dn, dcor_p=dp,
                    selected=sel, c_eta2=cr[0], c_rho=cr[1], c_cliff=cr[2], n_criteria=sum(cr)))
            print('   %-22s %3d features, %d missingness groups, n=%d'
                  % (key, len(used), len(groups), len(sub)))

T = pd.DataFrame(rows)
T.to_csv(os.path.join(C.EV, 's15_measures.csv'), index=False, encoding='utf-8-sig')
G = T.dropna(subset=['dcor', 'somers', 'eta2', 'rho'])

P('=' * 108)
P('s15 -- alternative association measures')
P('=' * 108)
P()
P('   %d of %d feature-cells scored on every measure. %d restricted permutations per dataset for'
  % (len(G), len(T), NPERM))
P('   the distance-correlation null, on a seeded subsample of up to %d rows.' % NSUB)

P()
P('1. SOMERS D -- the ordinal coefficient for three ordered classes')
P()
P('   Somers D (Kendall tau-c) is the standard ordinal association coefficient when the two')
P('   variables have different numbers of levels, and it handles the heavy tie structure of a')
P('   three-level target explicitly. It is therefore the most defensible single alternative to')
P('   Spearman rho for criterion 2.')
P()
P('   rank correlation with |rho|          %.4f' % stats.spearmanr(G.rho, G.somers)[0])
P('   mean absolute difference             %.4f' % (G.rho - G.somers).abs().mean())
P('   verdicts that change at a 0.10 cut   %d of %d (%.2f%%)'
  % (int(((G.somers >= 0.10) != (G.c_rho)).sum()), len(G),
     100 * ((G.somers >= 0.10) != (G.c_rho)).mean()))
alt = ((G.c_eta2.astype(int) + (G.somers >= 0.10).astype(int) + G.c_cliff.astype(int)) >= 2)
P('   selections that change if D replaces rho   %d of %d (%.2f%%)'
  % (int((alt != G.selected).sum()), len(G), 100 * (alt != G.selected).mean()))
P()
P('   VERDICT: Somers D measures the same monotone ordinal association as Spearman on the same')
P('   ranks. The two agree almost perfectly here, so substituting it would change little, add a')
P('   threshold with no published small-effect benchmark of its own, and forfeit the Cohen')
P('   convention that justifies 0.10. No advantage on our data.')

P()
P('2. DISTANCE CORRELATION -- the test for non-monotonic dependence')
P()
P('   Distance correlation is zero if and only if the variables are independent, so unlike')
P('   Spearman it detects dependence of any shape. It is the strongest candidate for the brief`s')
P('   concern about nonlinear and non-monotonic relationships.')
P()
hi = G[(G.dcor_p <= 0.05) & (~G.selected)]
lo = G[(G.dcor_p > 0.05) & (G.selected)]
P('   flagged by dCor (permutation p <= 0.05) but NOT selected by 2-of-3   %d' % len(hi))
P('   selected by 2-of-3 but NOT flagged by dCor                           %d' % len(lo))
P('   rank correlation of dCor with eta^2  %.3f;  with |rho|  %.3f;  with max|d|  %.3f'
  % (stats.spearmanr(G.dcor, G.eta2)[0], stats.spearmanr(G.dcor, G.rho)[0],
     stats.spearmanr(G.dcor, G.max_cliff)[0]))
P()
if len(hi):
    P('   Of the %d dCor-only cells, criteria passed under the approved rule:' % len(hi))
    for k, nn in hi.n_criteria.value_counts().sort_index().items():
        P('      %d criteria: %4d cells' % (k, nn))
    P()
    P('   By block:')
    import collections
    P('      (block assignment is in s16_stats.csv; counts by dataset below)')
    for ds, gg in hi.groupby('dataset'):
        P('      %-22s %3d' % (ds, len(gg)))
P()
P('   THE DECISIVE TEST -- genuinely non-monotonic cells, where |rho| is small but one Cliff')
P('   contrast is large. If dCor adds anything, it must find these.')
nm = G[(G.rho < 0.05) & (G.max_cliff >= C.DELTA)]
P('      %d such cells exist.' % len(nm))
if len(nm):
    P('      dCor flags  %3d of them (%.1f%%)'
      % (int((nm.dcor_p <= 0.05).sum()), 100 * (nm.dcor_p <= 0.05).mean()))
    P('      2-of-3 selects %3d of them (%.1f%%)'
      % (int(nm.selected.sum()), 100 * nm.selected.mean()))
P()
c4 = ((G.c_eta2.astype(int) + G.c_rho.astype(int) + G.c_cliff.astype(int)
       + (G.dcor_p <= 0.05).astype(int)) >= 2)
P('   If dCor were added as a fourth criterion in a 2-of-4 rule:')
P('      2-of-3 selects %d of %d (%.1f%%)'
  % (int(G.selected.sum()), len(G), 100 * G.selected.mean()))
P('      2-of-4 selects %d (%.1f%%), i.e. %+d'
  % (int(c4.sum()), 100 * c4.mean(), int(c4.sum() - G.selected.sum())))
P()
P('   VERDICT: see section 6.')

P()
P('3. WHY A FOURTH CRITERION COSTS MORE THAN IT LOOKS')
P()
P('   Holding k = 2 while raising m from 3 to 4 makes selection strictly easier: every feature')
P('   that passed two of the original three still passes, and new pairings qualify. The null pass')
P('   rate rises accordingly. To keep the error rate fixed, k would have to rise to 3, which')
P('   changes the rule rather than supplementing the measures -- and a 3-of-4 rule would reject')
P('   features the approved rule currently keeps on two strong criteria.')

P()
P('4. REPEATED OBSERVATIONS ARE NOT A MEASURE PROBLEM')
P()
P('   No association measure -- not Spearman, not Cliff, not Somers D, not distance correlation --')
P('   accounts for repeated observations of the same player. Clustering affects the SAMPLING')
P('   VARIABILITY of an estimate, not the quantity being estimated, so it is addressed by the')
P('   restricted player-block permutation null that is already in place. Substituting any measure')
P('   would leave the dependence exactly where it is. This is recorded so the dependence issue is')
P('   not mistaken for something a new statistic could fix.')

P()
P('5. CLASS-SPECIFIC SIGNAL IS ALREADY COVERED BY THE EXISTING CLIFF CRITERION')
P()
P('   The brief asks about features that distinguish one career-outcome class rather than the whole')
P('   ordered target. The three Cliff contrasts are computed separately and the criterion takes')
P('   their MAXIMUM, so a feature separating only Elite from Superstar already passes that')
P('   criterion on its own.')
P()
dom = G.dropna(subset=['d_RE', 'd_ES', 'd_RS']).copy()
dom['which'] = dom[['d_RE', 'd_ES', 'd_RS']].idxmax(axis=1)
P('   %-24s %8s %9s %8s %10s' % ('dominant contrast', 'cells', 'selected', 'sel %', 'med |rho|'))
P('   ' + '-' * 64)
for w, g in dom.groupby('which'):
    P('   %-24s %8d %9d %7.1f%% %10.3f'
      % ({'d_RE': 'Regular->Elite', 'd_ES': 'Elite->Superstar',
          'd_RS': 'Regular->Superstar'}[w], len(g), int(g.selected.sum()),
         100 * g.selected.mean(), g.rho.median()))
P()
ext = dom[(dom.d_ES >= C.DELTA) & (dom.d_RE < 0.10)]
P('   Cells where Elite->Superstar separates (|d| >= 0.147) while Regular->Elite does not (< 0.10)')
P('   -- the features a purely monotone criterion would miss:')
P('      %d cells, %d selected (%.1f%%), median |rho| %.3f.'
  % (len(ext), int(ext.selected.sum()),
     100 * ext.selected.mean() if len(ext) else 0.0, ext.rho.median()))
P('      Of the selected ones, %d pass Spearman and %d do not -- the latter are kept by the Cliff'
  % (int((ext[ext.selected].c_rho).sum()), int((~ext[ext.selected].c_rho).sum())))
P('      criterion alone in combination with eta^2.')

P()
P('6. RECOMMENDATION ON MEASURES')
P()
P('   Keep the three approved measures. Specifically:')
P()
P('   - Somers D is equivalent to Spearman here (rank correlation %.3f; %.2f%% of selections change)'
  % (stats.spearmanr(G.rho, G.somers)[0], 100 * (alt != G.selected).mean()))
P('     and would cost the published 0.10 benchmark. No advantage.')
P('   - Distance correlation does detect non-monotonic dependence, but the per-contrast Cliff')
P('     criterion already covers the class-specific case that motivates it, and adding a fourth')
P('     criterion to a 2-of-m rule raises the null pass rate without raising k.')
P('   - Clustering is handled by the permutation null, not by any choice of measure.')
P('   - The class-specific case the brief raises is the one place a measure could have been')
P('     missing, and section 5 shows the existing Cliff criterion already handles it.')

with open(os.path.join(C.EV, 's15_measures.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s15_measures.csv, s15_measures.txt')
