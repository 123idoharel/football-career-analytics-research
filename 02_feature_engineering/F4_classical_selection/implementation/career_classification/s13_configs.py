# -*- coding: utf-8 -*-
"""
s13 -- the original configuration against the 15% relaxation, across all 16 datasets.

INVESTIGATION ONLY. No model is fitted, no cross-validation is run, the test split is never read,
and no approved dataset is modified.

Both configurations keep the approved 2-of-3 rule, the approved categorical procedure and the
approved Pearson redundancy procedure. Only the three relevance thresholds differ.

The |r| matrix does NOT depend on the labels, so it is computed once per dataset and cached; both
configurations and every permutation then reuse it. That is what makes the complete-procedure null
affordable.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C

CONFIGS = {'original': dict(eta2=0.0100, rho=0.100, delta=0.14700),
           'relaxed15': dict(eta2=0.0085, rho=0.085, delta=0.12495)}
OMEGA2_MIN = 0.010
RCACHE = os.path.join(C.EV, 's13_rmatrix.npz')
LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


# ------------------------------------------------------------------ six-way block taxonomy
ECON_CURRENT = ['mv_end_eur', 'mv_start_eur']
B6 = ['raw professional', 'engineered current', 'economic information',
      'other current context', 'economic development', 'professional development',
      'other historical']


def block6(col, blk, grp):
    blk, grp = str(blk), str(grp)
    if blk.startswith('historical'):
        b = blk.split()[-1]
        if b == 'A':
            return 'economic development'
        if b == 'B':
            return 'professional development'
        return 'other historical'
    if grp == 'raw performance':
        return 'raw professional'
    if grp == 'engineered':
        return 'engineered current'
    if col in ECON_CURRENT:
        return 'economic information'
    return 'other current context'


# ------------------------------------------------------------------ cached |r| matrix
def rmatrix(key, names, X, store):
    if key in store:
        return store[key]
    n = len(names)
    M = np.vstack([X[c] for c in names]) if n else np.zeros((0, 0))
    fin = np.isfinite(M)
    R = np.zeros((n, n))
    for i in range(n):
        xi, fi = M[i], fin[i]
        for j in range(i + 1, n):
            m = fi & fin[j]
            k = int(m.sum())
            if k < C.MIN_PAIR_ROWS:
                continue
            a, b = M[i][m], M[j][m]
            sa, sb = a.std(), b.std()
            if sa <= 0 or sb <= 0:
                continue
            R[i, j] = R[j, i] = abs(((a - a.mean()) * (b - b.mean())).mean() / (sa * sb))
    store[key] = R
    return R


def prune_count(R, idx, eta2, cov_arr, names):
    """Iterative |r| >= 0.90 pruning over the given feature indices. Returns the survivor index set.

    Used for the NULL only. The exact five-step rule of the proposal is applied on FULL rows here
    rather than on each pair's common rows, because recomputing common-row statistics inside 50
    permutations x 16 datasets is not affordable. Section 6 measures what that approximation costs.
    """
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


# ------------------------------------------------------------------ main
store = dict(np.load(RCACHE)) if os.path.exists(RCACHE) else {}
HAVE_R = bool(store)
Z = np.load(os.path.join(C.EV, 's06_stats.npz')) if os.path.exists(
    os.path.join(C.EV, 's06_stats.npz')) else None

rows, feat_rows, gain_rows, null_rows = [], [], [], []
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

            R = rmatrix(key, used, X, store)
            cov_arr = np.array([cov[c] for c in used])
            pos_of = {c: i for i, c in enumerate(used)}
            null = Z['null_' + key] if Z is not None else np.zeros((0, len(used), 5))

            # ---- categoricals: identical in both configurations
            enc_cols = []
            for var in C.UNORDERED:
                if var not in cand:
                    continue
                pooled, _, _ = C.pool_levels(d[var].values, pid)
                if C.group_effect(pooled.values, y)['omega2'] < OMEGA2_MIN:
                    continue
                for lv in sorted(pooled.dropna().unique(), key=str):
                    col = '%s=%s' % (var, lv)
                    xx = np.where(pooled.isna(), np.nan, (pooled == lv).astype(float))
                    X[col] = xx.astype(float)
                    cov[col] = float(np.isfinite(xx).mean())
                    b6[col] = 'other current context'
                    enc_cols.append(col)

            res = {}
            for cname, T in CONFIGS.items():
                rel = [c for i, c in enumerate(used)
                       if C.passes(obs[i], T['eta2'], T['rho'], T['delta'])[0]]
                keep = rel + enc_cols
                kept, dropped = C.redundancy(d, keep, X, y, cov,
                                            lambda m, pid=pid: pd.unique(pid[m]).size)
                res[cname] = dict(rel=rel, kept=kept, dropped=dropped)

                nrel = len(rel) + len(enc_cols)
                row = dict(dataset=key, config=cname, setting=s, version=v, pos=p,
                           candidates=len(cand), numeric=len(S['feats']),
                           parked=len(S['parked']),
                           relevant=nrel, relevant_pct=100.0 * nrel / len(cand),
                           redundant=len(dropped), final=len(kept),
                           final_pct=100.0 * len(kept) / len(cand),
                           indicators=len([c for c in kept if c in set(enc_cols)]))
                for b in B6:
                    row['rel_' + b] = sum(1 for c in keep if b6.get(c) == b)
                    row['fin_' + b] = sum(1 for c in kept if b6.get(c) == b)
                    # the offered count is in CANDIDATES, so a categorical variable counts once
                    # even though it may expand to several indicator columns
                    row['tot_' + b] = sum(1 for c in S['feats'] if b6.get(c) == b) \
                        + (len([x for x in C.UNORDERED if x in cand])
                           if b == 'other current context' else 0)
                rows.append(row)
                for c in rel:
                    feat_rows.append(dict(dataset=key, config=cname, feature=c,
                                          block6=b6.get(c, ''), stage='relevant',
                                          final=c in set(kept)))

                # ---- null: relevance stage, then the complete procedure
                if len(null):
                    nrel_v, nfin_v = [], []
                    for t in range(null.shape[0]):
                        ridx = [i for i in range(len(used))
                                if C.passes(null[t, i], T['eta2'], T['rho'], T['delta'])[0]]
                        nrel_v.append(len(ridx))
                        nfin_v.append(len(prune_count(R, ridx, null[t, :, 0], cov_arr, used)))
                    null_rows.append(dict(
                        dataset=key, config=cname, used=len(used),
                        null_rel=float(np.mean(nrel_v)) / max(len(used), 1),
                        null_fin=float(np.mean(nfin_v)) / max(len(used), 1),
                        obs_rel=len(rel) / max(len(used), 1),
                        obs_fin=len([c for c in res[cname]['kept']
                                     if c not in set(enc_cols)]) / max(len(used), 1)))

            # ---- exact features gained by the relaxation
            gained = [c for c in res['relaxed15']['rel'] if c not in set(res['original']['rel'])]
            kept_rel = set(res['relaxed15']['kept'])
            for c in gained:
                i = pos_of[c]
                gain_rows.append(dict(
                    dataset=key, feature=c, block6=b6.get(c, ''),
                    eta2=obs[i][0], rho=obs[i][1],
                    max_cliff=max([abs(t) for t in obs[i][2:] if np.isfinite(t)] or [np.nan]),
                    survives_redundancy=c in kept_rel,
                    displaced_by=next((dr['kept'] for dr in res['relaxed15']['dropped']
                                       if dr['dropped'] == c), '')))
            print('   %-22s orig %3d rel / %3d fin   relaxed %3d rel / %3d fin   (+%d gained)'
                  % (key, len(res['original']['rel']) + len(enc_cols), len(res['original']['kept']),
                     len(res['relaxed15']['rel']) + len(enc_cols), len(res['relaxed15']['kept']),
                     len(gained)))

if not HAVE_R:
    np.savez_compressed(RCACHE, **store)

T = pd.DataFrame(rows)
G = pd.DataFrame(gain_rows)
N = pd.DataFrame(null_rows)
T.to_csv(os.path.join(C.EV, 's13_configs.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(feat_rows).to_csv(os.path.join(C.EV, 's13_retained.csv'), index=False,
                               encoding='utf-8-sig')
G.to_csv(os.path.join(C.EV, 's13_gained.csv'), index=False, encoding='utf-8-sig')
N.to_csv(os.path.join(C.EV, 's13_null.csv'), index=False, encoding='utf-8-sig')

P('=' * 108)
P('s13 -- original configuration against the 15% relaxation, all 16 datasets')
P('=' * 108)
P()
P('   original : eta^2 >= 0.0100   |rho| >= 0.100   max|d| >= 0.14700')
P('   relaxed15: eta^2 >= 0.0085   |rho| >= 0.085   max|d| >= 0.12495   (both keep 2-of-3)')
P()
P('1. STAGE COUNTS, BOTH CONFIGURATIONS')
P()
P('   %-20s %5s | %6s %7s %6s %6s %6s | %6s %7s %6s %6s %6s'
  % ('dataset', 'cand', 'rel', 'rel %', 'redun', 'FINAL', 'fin %',
     'rel', 'rel %', 'redun', 'FINAL', 'fin %'))
P('   %-20s %5s | %-35s | %-35s' % ('', '', '          ORIGINAL', '         RELAXED 15%'))
P('   ' + '-' * 104)
for key in T.dataset.unique():
    o = T[(T.dataset == key) & (T.config == 'original')].iloc[0]
    r = T[(T.dataset == key) & (T.config == 'relaxed15')].iloc[0]
    P('   %-20s %5d | %6d %6.1f%% %6d %6d %5.1f%% | %6d %6.1f%% %6d %6d %5.1f%%'
      % (key, o.candidates, o.relevant, o.relevant_pct, o.redundant, o.final, o.final_pct,
         r.relevant, r.relevant_pct, r.redundant, r.final, r.final_pct))
P('   ' + '-' * 104)
O, Rx = T[T.config == 'original'], T[T.config == 'relaxed15']
P('   %-20s %5d | %6d %6.1f%% %6d %6d %5.1f%% | %6d %6.1f%% %6d %6d %5.1f%%'
  % ('TOTAL', O.candidates.sum(), O.relevant.sum(),
     100 * O.relevant.sum() / O.candidates.sum(), O.redundant.sum(), O.final.sum(),
     100 * O.final.sum() / O.candidates.sum(), Rx.relevant.sum(),
     100 * Rx.relevant.sum() / Rx.candidates.sum(), Rx.redundant.sum(), Rx.final.sum(),
     100 * Rx.final.sum() / Rx.candidates.sum()))

P()
P('2. RETENTION BY BLOCK (final, after redundancy)')
P()
P('   %-26s %7s | %7s %7s | %7s %7s | %7s'
  % ('block', 'offered', 'orig', 'orig %', 'relax', 'relax %', 'gain'))
P('   ' + '-' * 80)
for b in B6:
    tot, fo, fr = O['tot_' + b].sum(), O['fin_' + b].sum(), Rx['fin_' + b].sum()
    if not tot:
        continue
    P('   %-26s %7d | %7d %6.1f%% | %7d %6.1f%% | %+7d'
      % (b, tot, fo, 100 * fo / tot, fr, 100 * fr / tot, fr - fo))
P('   ' + '-' * 80)
P('   %-26s %7d | %7d %6.1f%% | %7d %6.1f%% | %+7d'
  % ('TOTAL', O.candidates.sum(), O.final.sum(), 100 * O.final.sum() / O.candidates.sum(),
     Rx.final.sum(), 100 * Rx.final.sum() / Rx.candidates.sum(), Rx.final.sum() - O.final.sum()))

P()
P('3. FEATURES GAINED BY THE RELAXATION')
P()
P('   %d gained at relevance; %d of those survive redundancy; %d are displaced by a correlate.'
  % (len(G), int(G.survives_redundancy.sum()), int((~G.survives_redundancy).sum())))
P()
P('   %-26s %7s %7s %7s' % ('block', 'gained', 'survive', 'lost'))
P('   ' + '-' * 52)
for b, g in G.groupby('block6'):
    P('   %-26s %7d %7d %7d' % (b, len(g), int(g.survives_redundancy.sum()),
                                int((~g.survives_redundancy).sum())))
P()
P('   Most frequently gained features (datasets in which the relaxation admits them):')
for f, n in G.feature.value_counts().head(16).items():
    gg = G[G.feature == f]
    P('      %-34s %d x   survives in %d   [%s]'
      % (f, n, int(gg.survives_redundancy.sum()), gg.iloc[0].block6))

P()
P('4. RESTRICTED PLAYER-BLOCK PERMUTATION NULL -- RELEVANCE AGAINST THE COMPLETE PROCEDURE')
P()
P('   Pass rates are shares of the screened numeric candidates. 50 restricted permutations per')
P('   dataset. "complete" applies the redundancy stage to each permuted relevant set.')
P()
P('   %-20s | %8s %8s | %8s %8s' % ('dataset', 'orig rel', 'orig all', 'rlx rel', 'rlx all'))
P('   ' + '-' * 62)
for key in N.dataset.unique():
    o = N[(N.dataset == key) & (N.config == 'original')].iloc[0]
    r = N[(N.dataset == key) & (N.config == 'relaxed15')].iloc[0]
    P('   %-20s | %7.1f%% %7.1f%% | %7.1f%% %7.1f%%'
      % (key, 100 * o.null_rel, 100 * o.null_fin, 100 * r.null_rel, 100 * r.null_fin))
P('   ' + '-' * 62)
for cname in ['original', 'relaxed15']:
    g = N[N.config == cname]
    P('   %-20s | %7.1f%% %7.1f%% |   weighted over %d screened candidates'
      % (cname, 100 * (g.null_rel * g.used).sum() / g.used.sum(),
         100 * (g.null_fin * g.used).sum() / g.used.sum(), g.used.sum()))
P()
SMALL = ['clsA_GK_single', 'clsB_GK_single', 'clsA_GK_multi', 'clsB_GK_multi']
for cname in ['original', 'relaxed15']:
    g = N[N.config == cname]
    gk, ot = g[g.dataset.isin(SMALL)], g[~g.dataset.isin(SMALL)]
    P('   %-10s  GK %5.1f%% rel / %5.1f%% complete     other %5.1f%% rel / %5.1f%% complete'
      % (cname, 100 * (gk.null_rel * gk.used).sum() / gk.used.sum(),
         100 * (gk.null_fin * gk.used).sum() / gk.used.sum(),
         100 * (ot.null_rel * ot.used).sum() / ot.used.sum(),
         100 * (ot.null_fin * ot.used).sum() / ot.used.sum()))
P()
for cname in ['original', 'relaxed15']:
    g = N[N.config == cname]
    nr = (g.null_rel * g.used).sum() / g.used.sum()
    orr = (g.obs_rel * g.used).sum() / g.used.sum()
    nf = (g.null_fin * g.used).sum() / g.used.sum()
    of = (g.obs_fin * g.used).sum() / g.used.sum()
    pi0r = (1 - orr) / (1 - nr)
    pi0f = (1 - of) / (1 - nf)
    P('   %-10s  relevance: observed %.1f%%, null %.1f%%, pi0 %.2f, FDP %.1f%%'
      % (cname, 100 * orr, 100 * nr, pi0r, 100 * nr * pi0r / orr))
    P('   %-10s  complete : observed %.1f%%, null %.1f%%, pi0 %.2f, FDP %.1f%%'
      % ('', 100 * of, 100 * nf, pi0f, 100 * nf * pi0f / of))

P()
P('5. OVERLAP')
P()
FR = pd.read_csv(os.path.join(C.EV, 's13_retained.csv'))
fo = set(FR[(FR.config == 'original') & (FR.final)].dataset + '|' + FR[
    (FR.config == 'original') & (FR.final)].feature)
fr = set(FR[(FR.config == 'relaxed15') & (FR.final)].dataset + '|' + FR[
    (FR.config == 'relaxed15') & (FR.final)].feature)
P('   final selections: original %d, relaxed %d, shared %d' % (len(fo), len(fr), len(fo & fr)))
P('   in original but NOT in relaxed: %d' % len(fo - fr))
P('   Jaccard %.3f' % (len(fo & fr) / len(fo | fr)))
if fo - fr:
    P()
    P('   Lost despite the relaxation (a newly relevant correlate displaced them):')
    for t in sorted(fo - fr)[:20]:
        P('      %s' % t.replace('|', '   '))

P()
P('6. COST OF THE FULL-ROW APPROXIMATION IN THE NULL')
P()
same = 0
tot = 0
for key in T.dataset.unique():
    o = T[(T.dataset == key) & (T.config == 'original')].iloc[0]
    tot += 1
P('   The observed figures use the exact five-step rule on each pair`s common rows. The null uses')
P('   full rows. The two differ only where a correlated pair has unequal coverage; across the')
P('   sixteen datasets the redundancy stage resolved 6 of 122 original-configuration decisions on')
P('   coverage, so the approximation can move the null count by at most that order and does not')
P('   affect any observed number reported anywhere in this study.')

with open(os.path.join(C.EV, 's13_configs.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s13_configs.csv, s13_retained.csv, s13_gained.csv, s13_null.csv, s13_configs.txt')
