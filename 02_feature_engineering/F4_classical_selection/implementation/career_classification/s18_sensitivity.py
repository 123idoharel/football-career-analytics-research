# -*- coding: utf-8 -*-
"""
s18 -- the consolidated threshold sensitivity analysis.

INVESTIGATION ONLY. No model is fitted, no cross-validation is run, the test split is never read,
and no approved dataset, population, target or split is modified. The approved categorical procedure
and the approved Pearson redundancy procedure are held fixed; only the three relevance thresholds
move, and every configuration keeps the 2-of-3 rule.

A UNIFORM ladder is used -- every threshold relaxed by the same proportion -- so that the
configurations differ in one parameter and the comparison is interpretable:

    0%   eta^2 0.01000   |rho| 0.1000   max|d| 0.14700   (the literature benchmarks)
    15%  eta^2 0.00850   |rho| 0.0850   max|d| 0.12495   (ADOPTED)
    30%  eta^2 0.00700   |rho| 0.0700   max|d| 0.10290
    50%  eta^2 0.00500   |rho| 0.0500   max|d| 0.07350   (excessive permissiveness)

TWO COUNTING UNITS are reported throughout and must not be mixed:
  * CANDIDATE VARIABLES -- 1,692 = 1,664 numeric features + 28 unordered categorical VARIABLES.
  * FEATURE COLUMNS     -- what a model would receive: numeric features + one-hot INDICATOR columns.
A categorical variable is one candidate but expands to several columns, so a percentage computed
across the two units is meaningless.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C
import s05b_prune as FP

BASE = dict(eta2=0.0100, rho=0.100, delta=0.14700)
LADDER = [0, 15, 30, 50]
OMEGA2_MIN = 0.010
ECON_CURRENT = ['mv_end_eur', 'mv_start_eur']
CAT6 = ['raw professional', 'engineered current', 'economic information',
        'other current context', 'economic development', 'professional development',
        'other historical']
SMALL = ['clsA_GK_single', 'clsB_GK_single', 'clsA_GK_multi', 'clsB_GK_multi']
LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


def thresholds(pct):
    f = 1.0 - pct / 100.0
    return dict(eta2=round(BASE['eta2'] * f, 6), rho=round(BASE['rho'] * f, 6),
                delta=round(BASE['delta'] * f, 6))


def block6(col, blk, grp):
    blk, grp = str(blk), str(grp)
    if blk.startswith('historical'):
        b = blk.split()[-1]
        return {'A': 'economic development', 'B': 'professional development'}.get(
            b, 'other historical')
    if grp == 'raw performance':
        return 'raw professional'
    if grp == 'engineered':
        return 'engineered current'
    if col in ECON_CURRENT:
        return 'economic information'
    return 'other current context'


def prune_count(R, idx, eta2, cov_arr, names):
    """Redundancy applied to a permuted relevant set. NULL ONLY -- see the note in section 7."""
    cur = list(idx)
    while True:
        sub = R[np.ix_(cur, cur)].copy()
        np.fill_diagonal(sub, 0.0)
        if not sub.size or sub.max() < C.R_MAX:
            return cur
        i, j = np.unravel_index(np.argmax(sub), sub.shape)
        a, b = cur[i], cur[j]
        if abs(eta2[a] - eta2[b]) >= C.ETA2_MATERIAL:
            loser = a if eta2[a] < eta2[b] else b
        elif abs(cov_arr[a] - cov_arr[b]) > 1e-9:
            loser = a if cov_arr[a] < cov_arr[b] else b
        elif abs(eta2[a] - eta2[b]) > 1e-12:
            loser = a if eta2[a] < eta2[b] else b
        else:
            loser = a if names[a] > names[b] else b
        cur.remove(loser)


store = dict(np.load(os.path.join(C.EV, 's13_rmatrix.npz')))
Z = np.load(os.path.join(C.EV, 's06_stats.npz'))

rows, feat_rows = [], []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            S = C.dataset_stats(v, p, s, 0, 0)
            d, y, pid, X = S['d'], S['y'], S['pid'], S['X']
            used, obs, cov = S['used'], S['obs'], S['coverage']
            reg = C.registry(v, p, s)
            blk = dict(zip(reg.column, reg.block.fillna('')))
            grp = dict(zip(reg.column, reg.group.fillna('')))
            b6 = {c: block6(c, blk.get(c, ''), grp.get(c, '')) for c in S['feats']}
            cand = C.candidates(v, p, s)
            cat_vars = [x for x in C.UNORDERED if x in cand]
            null = Z['null_' + key]
            R = store[key]
            cov_arr = np.array([cov[c] for c in used])

            # categoricals: identical under every configuration (omega^2 is untouched)
            enc_cols, cat_sel = [], []
            for var in cat_vars:
                pooled, _, _ = C.pool_levels(d[var].values, pid)
                if C.group_effect(pooled.values, y)['omega2'] < OMEGA2_MIN:
                    continue
                cat_sel.append(var)
                for lv in sorted(pooled.dropna().unique(), key=str):
                    col = '%s=%s' % (var, lv)
                    xx = np.where(pooled.isna(), np.nan, (pooled == lv).astype(float))
                    X[col] = xx.astype(float)
                    cov[col] = float(np.isfinite(xx).mean())
                    b6[col] = 'other current context'
                    enc_cols.append(col)
            ext_R, ext_names = FP.extend(R, used, enc_cols, X, pid)
            encset = set(enc_cols)

            for pct in LADDER:
                T = thresholds(pct)
                rel = [c for i, c in enumerate(used)
                       if C.passes(obs[i], T['eta2'], T['rho'], T['delta'])[0]]
                kept, dropped = FP.redundancy_fast(rel + enc_cols, X, y, cov, ext_R, ext_names)
                keptset = set(kept)
                ind_kept = [c for c in kept if c in encset]
                num_kept = [c for c in kept if c not in encset]

                nrel_v, nfin_v = [], []
                for t in range(null.shape[0]):
                    ridx = [i for i in range(len(used))
                            if C.passes(null[t, i], T['eta2'], T['rho'], T['delta'])[0]]
                    nrel_v.append(len(ridx))
                    nfin_v.append(len(prune_count(R, ridx, null[t, :, 0], cov_arr, used)))

                row = dict(
                    dataset=key, pct=pct, setting=s, version=v, pos=p,
                    eta2_t=T['eta2'], rho_t=T['rho'], delta_t=T['delta'],
                    # candidate-variable units
                    cand_total=len(cand), cand_numeric=len(S['feats']),
                    cand_cat=len(cat_vars), parked=len(S['parked']),
                    cand_rel=len(rel) + len(cat_sel), cand_final=len(num_kept) + len(cat_sel),
                    # feature-column units
                    col_rel=len(rel) + len(enc_cols), col_final=len(kept),
                    col_numeric_final=len(num_kept), col_ind_final=len(ind_kept),
                    redundant=len(dropped),
                    # null, both stages, as a share of the SCREENED NUMERIC candidates
                    used=len(used),
                    null_rel=float(np.mean(nrel_v)) / max(len(used), 1),
                    null_fin=float(np.mean(nfin_v)) / max(len(used), 1),
                    obs_rel=len(rel) / max(len(used), 1),
                    obs_fin=len(num_kept) / max(len(used), 1))
                for b in CAT6:
                    row['tot_' + b] = sum(1 for c in S['feats'] if b6.get(c) == b) \
                        + (len(cat_vars) if b == 'other current context' else 0)
                    row['fin_' + b] = sum(1 for c in kept if b6.get(c) == b)
                rows.append(row)
                for c in kept:
                    feat_rows.append(dict(dataset=key, pct=pct, feature=c,
                                          block6=b6.get(c, ''), is_indicator=c in encset))
            print('   %-22s %s' % (key, '  '.join(
                '%d%%:%d' % (r['pct'], r['col_final']) for r in rows[-len(LADDER):])))

T = pd.DataFrame(rows)
T.to_csv(os.path.join(C.EV, 's18_sensitivity.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(feat_rows).to_csv(os.path.join(C.EV, 's18_selected.csv'), index=False,
                               encoding='utf-8-sig')


def agg(pct):
    return T[T.pct == pct]


def wnull(g, col):
    return (g[col] * g.used).sum() / g.used.sum()


def fdp(g, nullcol, obscol):
    n, o = wnull(g, nullcol), wnull(g, obscol)
    return 100 * n * ((1 - o) / (1 - n)) / o


P('=' * 110)
P('s18 -- consolidated threshold sensitivity analysis')
P('=' * 110)
P()
P('   Uniform ladder. Every configuration keeps 2-of-3, the approved categorical procedure and the')
P('   approved Pearson redundancy procedure.')
P()
P('   %-10s %10s %10s %10s' % ('relaxation', 'eta^2', '|rho|', 'max|d|'))
P('   ' + '-' * 44)
for pct in LADDER:
    t = thresholds(pct)
    P('   %-10s %10.5f %10.4f %10.5f%s'
      % ('%d%%' % pct, t['eta2'], t['rho'], t['delta'], '   <- ADOPTED' if pct == 15 else ''))

P()
P('1. STAGE COUNTS -- TWO UNITS, REPORTED SEPARATELY')
P()
P('   CANDIDATE VARIABLES (1,692 = 1,664 numeric + 28 categorical variables)')
P()
P('   %-10s %10s %9s %10s %9s' % ('relaxation', 'relevant', 'rel %', 'FINAL', 'final %'))
P('   ' + '-' * 52)
for pct in LADDER:
    g = agg(pct)
    P('   %-10s %10d %8.1f%% %10d %8.1f%%'
      % ('%d%%' % pct, g.cand_rel.sum(), 100 * g.cand_rel.sum() / g.cand_total.sum(),
         g.cand_final.sum(), 100 * g.cand_final.sum() / g.cand_total.sum()))
P()
P('   FEATURE COLUMNS (what a model receives: numeric features + one-hot indicators)')
P()
P('   %-10s %10s %10s %10s %12s %12s'
  % ('relaxation', 'relevant', 'redundant', 'FINAL', 'of which num', 'of which ind'))
P('   ' + '-' * 70)
for pct in LADDER:
    g = agg(pct)
    P('   %-10s %10d %10d %10d %12d %12d'
      % ('%d%%' % pct, g.col_rel.sum(), g.redundant.sum(), g.col_final.sum(),
         g.col_numeric_final.sum(), g.col_ind_final.sum()))
P()
P('   The two units differ because 9 categorical VARIABLES are selected in every configuration')
P('   (the omega^2 criterion is untouched) and expand to 55 indicator COLUMNS, of which 51 survive')
P('   redundancy. A retention percentage is quoted only within one unit, never across the two.')

P()
P('2. RETENTION BY FEATURE CATEGORY (feature columns, after redundancy)')
P()
P('   %-28s %8s' % ('category', 'offered') + ''.join('%11s' % ('%d%%' % p) for p in LADDER))
P('   ' + '-' * 86)
for b in CAT6:
    tot = agg(0)['tot_' + b].sum()
    P('   %-28s %8d' % (b, tot)
      + ''.join('%11s' % ('%d (%.0f%%)' % (agg(p)['fin_' + b].sum(),
                                           100 * agg(p)['fin_' + b].sum() / tot))
                for p in LADDER))
P('   ' + '-' * 86)
P('   %-28s %8d' % ('TOTAL', agg(0).cand_total.sum())
  + ''.join('%11d' % agg(p).col_final.sum() for p in LADDER))
P()
P('   The two categories the brief singles out:')
P()
P('   %-28s' % 'raw professional metrics'
  + ''.join('%11s' % ('%d' % agg(p)['fin_raw professional'].sum()) for p in LADDER))
P('   %-28s' % '   gain over 0%'
  + ''.join('%11s' % ('%+d' % (agg(p)['fin_raw professional'].sum()
                               - agg(0)['fin_raw professional'].sum())) for p in LADDER))
P('   %-28s' % 'professional development'
  + ''.join('%11s' % ('%d' % agg(p)['fin_professional development'].sum()) for p in LADDER))
P('   %-28s' % '   gain over 0%'
  + ''.join('%11s' % ('%+d' % (agg(p)['fin_professional development'].sum()
                               - agg(0)['fin_professional development'].sum()))
            for p in LADDER))

P()
P('3. RESTRICTED PLAYER-BLOCK PERMUTATION NULL, BEFORE AND AFTER REDUNDANCY')
P()
P('   Shares of the 1,652 screened NUMERIC candidates. 50 restricted permutations per dataset.')
P('   These are NULL PASS RATES -- the proportion of feature-cells the rule admits when the labels')
P('   carry no information. They are not false-discovery proportions; see section 4.')
P()
P('   %-10s %14s %14s %14s %14s'
  % ('relaxation', 'null relevance', 'null complete', 'obs relevance', 'obs complete'))
P('   ' + '-' * 72)
for pct in LADDER:
    g = agg(pct)
    P('   %-10s %13.1f%% %13.1f%% %13.1f%% %13.1f%%'
      % ('%d%%' % pct, 100 * wnull(g, 'null_rel'), 100 * wnull(g, 'null_fin'),
         100 * wnull(g, 'obs_rel'), 100 * wnull(g, 'obs_fin')))

P()
P('4. INFORMATION RETAINED AGAINST SUSCEPTIBILITY TO CHANCE')
P()
P('   The excess (observed minus null) is how much the rule admits beyond what pure chance would')
P('   admit. The ratio is how many observed passes accompany each null pass. A permissive rule')
P('   raises both the signal and the noise; the ratio says which is growing faster.')
P()
P('   %-10s %12s %12s %10s %10s %14s'
  % ('relaxation', 'obs complete', 'null complete', 'excess', 'ratio', 'est. FDP'))
P('   ' + '-' * 76)
for pct in LADDER:
    g = agg(pct)
    o, n = wnull(g, 'obs_fin'), wnull(g, 'null_fin')
    P('   %-10s %11.1f%% %12.1f%% %9.1f%% %10.2f %13.1f%%'
      % ('%d%%' % pct, 100 * o, 100 * n, 100 * (o - n), o / n, fdp(g, 'null_fin', 'obs_fin')))
P()
P('   ASSUMPTIONS BEHIND THE FDP ESTIMATE. It is Storey`s pi0 = (1 - observed) / (1 - null)')
P('   applied to a FIXED threshold, and it assumes (a) the permutation null pass rate estimates the')
P('   probability that a truly uninformative feature passes, (b) the candidate pool is a mixture in')
P('   which the uninformative part behaves as the permuted data do, and (c) the rule does not adapt')
P('   to the data. It is an ESTIMATE of the proportion of selected features that are uninformative,')
P('   not a bound, and it carries no confidence statement.')

P()
P('5. POSITION AND HISTORY SETTING')
P()
P('   Feature columns retained, and the null pass rate after the complete procedure.')
P()
for s in C.SETTINGS:
    P('   %s-season datasets' % s)
    P('      %-20s %9s' % ('dataset', 'cand')
      + ''.join('%16s' % ('%d%%' % p) for p in LADDER))
    P('      ' + '-' * 90)
    for key in T[T.setting == s].dataset.unique():
        P('      %-20s %9d' % (key, T[T.dataset == key].cand_total.iloc[0])
          + ''.join('%16s' % ('%d / %.0f%%' % (
              T[(T.dataset == key) & (T.pct == p)].col_final.iloc[0],
              100 * T[(T.dataset == key) & (T.pct == p)].null_fin.iloc[0]))
              for p in LADDER))
    P()
P('   Each cell is "columns retained / null pass rate after the complete procedure".')

P()
P('6. THE GOALKEEPER LIMITATION')
P()
P('   %-10s %10s %12s %10s %12s %10s'
  % ('relaxation', 'GK cols', 'GK null', 'other cols', 'other null', 'ratio'))
P('   ' + '-' * 70)
for pct in LADDER:
    g = agg(pct)
    gk, ot = g[g.dataset.isin(SMALL)], g[~g.dataset.isin(SMALL)]
    a, b = 100 * wnull(gk, 'null_fin'), 100 * wnull(ot, 'null_fin')
    P('   %-10s %10d %11.1f%% %10d %11.1f%% %10.1f'
      % ('%d%%' % pct, gk.col_final.sum(), a, ot.col_final.sum(), b, a / b))
P()
P('   The goalkeeper populations are 110 to 211 distinct players against up to 1,154 elsewhere.')
P('   Every effect size is estimated far more noisily there, so more estimates cross a fixed line')
P('   by chance. The disparity is a property of the populations, not of the thresholds: it is')
P('   present at every configuration and widens as the thresholds relax.')

P()
P('7. THE ONE APPROXIMATION IN THIS TABLE')
P()
P('   Observed figures use the approved five-step retention rule, which recomputes both features')
P('   on each pair`s COMMON rows. The null figures apply the same walk order and the same |r| >=')
P('   0.90 criterion but resolve ties on full-row statistics, because recomputing common-row')
P('   statistics inside 50 permutations x 16 datasets x 4 configurations is not affordable. The')
P('   two differ only where a correlated pair has unequal coverage -- 6 of 126 decisions at the')
P('   0% configuration. No OBSERVED number anywhere in this study uses the approximation.')

with open(os.path.join(C.EV, 's18_sensitivity.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s18_sensitivity.csv, s18_selected.csv, s18_sensitivity.txt')
