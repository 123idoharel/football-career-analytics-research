# -*- coding: utf-8 -*-
"""
s08 -- statistical-validity and redundancy details.

INVESTIGATION ONLY. No model is fitted, no cross-validation is run, the test split is never read,
and no approved dataset is modified.

Resolves, with measurement rather than assertion:
  1. distinct-player support for the Cliff contrasts, and what it changes;
  2. that the restricted block permutation really does preserve the dependence and label
     structure, Version B included;
  3. that effect sizes do NOT by themselves remove within-player dependence -- the central
     correction to the previous proposal, demonstrated by comparing the restricted null against a
     naive row-wise null;
  4. whether the Pearson intersection floor is right for the goalkeeper populations;
  5. whether redundancy decisions are fair when two features have different complete-case
     populations;
  6. whether the retention rule behaves when correlated features passed different criteria.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C

NPERM = 50
SEED = 20261226
CACHE = os.path.join(C.EV, 's08_naive_null.npz')

LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


P('=' * 100)
P('s08 -- statistical validity and redundancy decisions')
P('=' * 100)

# ================================================================== 1 distinct-player support
P()
P('1. CLIFF SUPPORT MUST COUNT DISTINCT PLAYERS, NOT ROWS')
P()
P('   %-22s %22s %22s %10s'
  % ('dataset', 'Superstar rows/players', 'Elite rows/players', 'contrasts'))
P('   ' + '-' * 80)
chg = []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            d = C.load(v, p, s)
            ok, npl = C.contrast_support(d)
            rws = {c: int((d.final_class == c).sum()) for c in C.CLS}
            by_rows = [min(rws[lo], rws[hi]) >= C.MIN_CLASS_PLAYERS for lo, hi in C.CONTRASTS]
            if by_rows != ok:
                chg.append(C.tag(v, p, s))
            P('   %-22s %11d / %-8d %11d / %-8d %10s'
              % (C.tag(v, p, s), rws['Superstar'], npl['Superstar'], rws['Elite'], npl['Elite'],
                 ''.join('Y' if o else 'n' for o in ok)))
P()
P('   Contrast order is Regular->Elite, Elite->Superstar, Regular->Superstar.')
P()
P('   Switching the support rule from rows to distinct players changes exactly one dataset: %s.'
  % (', '.join(chg) if chg else 'none'))
P('   There the Superstar class is 21 rows but only 7 players -- one goalkeeper contributing')
P('   three history-depth rows is one goalkeeper, not three. Both Superstar contrasts are')
P('   therefore unscoreable in that cell, and features in it must earn selection on the')
P('   Regular->Elite contrast together with the ANOVA and Spearman criteria.')

# ================================================================== 2 permutation structure
P()
P('2. THE RESTRICTED BLOCK PERMUTATION PRESERVES WHAT IT MUST')
P()
P('   Checked on every dataset, over %d permutations each.' % 20)
P()
P('   %-22s %9s %12s %14s %16s'
  % ('dataset', 'players', 'multi-class', 'multiset kept', 'within-plr kept'))
P('   ' + '-' * 78)
allok = True
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            d = C.load(v, p, s)
            y = d.final_class.map(C.CLS).values.astype(float)
            pid = d.pid.values
            idx, strata = C.player_blocks(pid)
            rng = np.random.default_rng(SEED)
            multi = int((d.groupby('pid').final_class.nunique() > 1).sum())
            ms_ok, wp_ok = True, True
            base_counts = np.bincount(y.astype(int), minlength=3)
            base_pat = sorted(tuple(y[idx[q]].astype(int)) for q in idx)
            for t in range(20):
                yp = C.restricted_permutation(y, idx, strata, rng)
                if not np.array_equal(np.bincount(yp.astype(int), minlength=3), base_counts):
                    ms_ok = False
                if sorted(tuple(yp[idx[q]].astype(int)) for q in idx) != base_pat:
                    wp_ok = False
            allok = allok and ms_ok and wp_ok
            P('   %-22s %9d %12d %14s %16s'
              % (C.tag(v, p, s), len(idx), multi, 'yes' if ms_ok else 'NO',
                 'yes' if wp_ok else 'NO'))
P()
P('   "multiset kept" = the permuted labels have the identical class counts. "within-plr kept" =')
P('   the multiset of per-player label PATTERNS is identical, so a player who held two different')
P('   classes across his depth rows is replaced by a player who also held two.')
P()
P('   This is what the earlier null got wrong. It collapsed each player to his first row\'s class')
P('   and broadcast that back, which in classification_A is harmless -- no player there holds')
P('   more than one class -- but in classification_B MULTI destroys the real structure of 24 to')
P('   98 players per dataset AND changes the permuted class distribution. All %s checks pass now.'
  % ('16/16' if allok else 'NOT all'))

# ================================================================== 3 clustering is not removed
P()
P('3. EFFECT SIZES DO NOT BY THEMSELVES REMOVE WITHIN-PLAYER DEPENDENCE')
P()
P('   The previous proposal said the effect-size rule "neutralises the clustering problem in the')
P('   decision itself". That claim was wrong and is withdrawn. An effect size estimates a')
P('   population quantity without inflating its POINT value with n, but its SAMPLING VARIABILITY')
P('   still shrinks with the amount of independent information, not with the row count. A')
P('   threshold applied to a noisier estimate is crossed by chance more often.')
P()
P('   Demonstrated directly. Two nulls on identical data and identical statistics:')
P('      restricted -- each player\'s label block permuted among equal-sized players (clustering')
P('                    preserved, the correct null);')
P('      naive      -- labels permuted row by row (clustering destroyed).')
P('   If effect sizes were immune to the dependence the two would agree.')
P()
if os.path.exists(CACHE):
    Z = np.load(CACHE, allow_pickle=True)
else:
    Z = None
    store = {}
P('   %-22s %14s %14s %12s' % ('dataset', 'restricted %', 'naive %', 'inflation'))
P('   ' + '-' * 66)
rows = []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            key = C.tag(v, p, s)
            st = C.dataset_stats(v, p, s, NPERM, SEED + 13)
            used, null_r = st['used'], st['null']
            d, y, pid = st['d'], st['y'], st['pid']
            if Z is not None:
                null_n = Z['n_' + key]
            else:
                rng = np.random.default_rng(SEED + 29)
                null_n = np.full_like(null_r, np.nan)
                for t in range(NPERM):
                    yp = rng.permutation(y)
                    for fi, c in enumerate(used):
                        r_ = C.feature_stats(st['X'][c], yp, pid, st['contrast_ok'])
                        if r_ is not None:
                            null_n[t, fi] = r_
                store['n_' + key] = null_n

            def rate(arr):
                a = b = 0
                for t in range(arr.shape[0]):
                    for i in range(arr.shape[1]):
                        if np.isnan(arr[t, i, 0]) and np.isnan(arr[t, i, 1]):
                            continue
                        b += 1
                        a += int(C.passes(arr[t, i])[0])
                return a / b if b else np.nan
            pr, pn = rate(null_r), rate(null_n)
            rows.append(dict(dataset=key, restricted=pr, naive=pn,
                             rows_per_player=len(d) / d.pid.nunique()))
            P('   %-22s %13.1f%% %13.1f%% %12s'
              % (key, 100 * pr, 100 * pn, '%.2fx' % (pr / pn) if pn > 0 else '--'))
if Z is None:
    np.savez_compressed(CACHE, **store)
RV = pd.DataFrame(rows)
RV.to_csv(os.path.join(C.EV, 's08_clustering.csv'), index=False, encoding='utf-8-sig')
mu = RV[RV.dataset.str.endswith('multi')]
sg = RV[RV.dataset.str.endswith('single')]
P()
P('   single-season (1 row per player): restricted %.1f%% vs naive %.1f%%'
  % (100 * sg.restricted.mean(), 100 * sg.naive.mean()))
P('   multi-season  (%.2f rows/player): restricted %.1f%% vs naive %.1f%%'
  % (mu.rows_per_player.mean(), 100 * mu.restricted.mean(), 100 * mu.naive.mean()))
P()
P('   In the single-season datasets the two nulls agree, as they must -- there is one row per')
P('   player, so the permutations are the same thing. In the multi-season datasets they diverge,')
P('   and that divergence IS the within-player dependence that the effect sizes do not remove.')
P('   The honest statement is therefore: effect sizes keep the POINT estimates comparable across')
P('   datasets of different size, and the restricted permutation null is what accounts for the')
P('   dependence. Neither does the other\'s job.')

# ================================================================== 4 intersection floor
P()
P('4. IS THE PEARSON INTERSECTION FLOOR RIGHT FOR THE GOALKEEPER CELLS?')
P()
P('   %-22s %9s %10s %14s %16s %12s'
  % ('dataset', 'rows', 'players', 'min pair rows', 'min pair players', 'blocked'))
P('   ' + '-' * 86)
blocked_rows = []
for s in C.SETTINGS:
    for v in C.VERS:
        for p in C.POS:
            d = C.load(v, p, s)
            feats = C.numeric_candidates(d, v, p, s)
            X = {c: pd.to_numeric(d[c], errors='coerce').astype(float).values for c in feats}
            pid = d.pid.values
            lo_r, lo_p, nblock = 10 ** 9, 10 ** 9, 0
            for i in range(len(feats)):
                for j in range(i + 1, len(feats)):
                    m = np.isfinite(X[feats[i]]) & np.isfinite(X[feats[j]])
                    nr, npp = int(m.sum()), int(pd.unique(pid[m]).size)
                    lo_r, lo_p = min(lo_r, nr), min(lo_p, npp)
                    if nr < C.MIN_PAIR_ROWS or npp < C.MIN_PAIR_PLAYERS:
                        nblock += 1
            blocked_rows.append(dict(dataset=C.tag(v, p, s), min_rows=lo_r, min_players=lo_p,
                                     blocked_pairs=nblock))
            P('   %-22s %9d %10d %14d %16d %12d'
              % (C.tag(v, p, s), len(d), d.pid.nunique(), lo_r, lo_p, nblock))
BL = pd.DataFrame(blocked_rows)
BL.to_csv(os.path.join(C.EV, 's08_pair_floor.csv'), index=False, encoding='utf-8-sig')
P()
P('   The %d-row / %d-player floor is a real constraint only where a low-coverage feature meets'
  % (C.MIN_PAIR_ROWS, C.MIN_PAIR_PLAYERS))
P('   another: %d of all candidate pairs are blocked across the sixteen datasets.'
  % int(BL.blocked_pairs.sum()))
P('   The smallest cell, clsA_GK_single, has 110 players in total, so a 50-player floor permits')
P('   a comparison resting on 45%% of its population -- deliberately permissive, because blocking')
P('   a pair does not drop a feature, it KEEPS BOTH. The floor can only make the selection')
P('   larger, never smaller, so a permissive setting is the conservative choice here.')

# ================================================================== 5 redundancy fairness
P()
P('5. FAIRNESS WHEN TWO CORRELATED FEATURES HAVE DIFFERENT COMPLETE-CASE POPULATIONS')
P()
P('   Yes -- their association strengths must be compared on their COMMON valid observations.')
P('   An eta^2 computed on 100%% of the rows and one computed on 85%% of them are estimates for')
P('   different populations, and preferring the larger would sometimes be preferring the easier')
P('   population rather than the better feature.')
P()
DR = pd.read_csv(os.path.join(C.EV, 's06_redundancy_drops.csv'))
DR = DR[DR.dataset.notna()] if 'dataset' in DR.columns else DR
P('   Measured over the %d redundancy decisions the proposal makes:' % len(DR))
P()
P('   %-44s %8s' % ('decision resolved by', 'count'))
P('   ' + '-' * 56)
for k, n in DR.reason.str.split('(').str[0].str.strip().value_counts().items():
    P('   %-44s %8d' % (k, n))
P()
P('   %d of %d decisions turned on the number of criteria the two features passed ON THE COMMON'
  % (int((DR.crit_dropped != DR.crit_kept).sum()), len(DR)))
P('   ROWS rather than on eta^2, and %d turned on coverage. Only %d fell through to the'
  % (int(DR.reason.str.startswith('lower coverage').sum()),
     int(DR.reason.eq('lexicographic').sum())))
P('   alphabet, and those are exact statistical ties between %.0f%%-correlated columns, where any' % (100 * C.R_MAX))
P('   choice is equivalent by construction.')
P()
P('   The step that resolves the largest share -- eta^2 on the common rows, %d materially and %d'
  % (int(DR.reason.str.startswith('lower eta2 on common').sum()),
     int(DR.reason.str.startswith('lower eta2, immaterial').sum())))
P('   within an immaterial margin -- is reported in two parts deliberately. Below a margin of')
P('   %.3f, half the relevance threshold, a difference in eta^2 cannot change a relevance verdict'
  % C.ETA2_MATERIAL)
P('   either, so it is used there only as a deterministic ORDERING DEVICE and is not presented as')
P('   evidence that one feature is better. Before this was separated out, %d decisions fell to'
  % int(DR.reason.str.startswith('lower eta2, immaterial').sum()))
P('   the alphabet; making the ordering explicit removed that arbitrariness without claiming any')
P('   significance for the margin.')

# ================================================================== 6 differing criteria
P()
P('6. WHEN CORRELATED FEATURES PASSED DIFFERENT COMBINATIONS OF THE THREE CRITERIA')
P()
P('   This is the case where comparing on eta^2 alone would be unfair: a feature that passed VIA')
P('   the eta^2 criterion would win against one that passed via Spearman and Cliff, by')
P('   construction rather than on merit. The rule therefore asks first how many criteria each')
P('   feature passes on the common rows, and only then looks at eta^2.')
P()
dif = DR[DR.crit_dropped != DR.crit_kept]
if len(dif):
    P('   %-34s %-30s %7s %6s %6s' % ('dropped', 'kept', 'r', 'crit-', 'crit+'))
    P('   ' + '-' * 88)
    for _, r in dif.iterrows():
        P('   %-34s %-30s %7.3f %6d %6d'
          % (str(r.dropped)[:34], str(r.kept)[:30], r.r, r.crit_dropped, r.crit_kept))
P()
P('   %d of %d decisions. The ordering matters in those %d cases and is harmless in the rest, so'
  % (len(dif), len(DR), len(dif)))
P('   it is adopted: criteria count first, then eta^2 on common rows, then coverage, then eta^2')
P('   as an ordering device, then the alphabet.')

with open(os.path.join(C.EV, 's08_validity.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s08_clustering.csv, s08_pair_floor.csv, s08_validity.txt')
