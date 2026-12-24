# -*- coding: utf-8 -*-
"""
s14 -- alternatives to the 2-of-3 decision rule.

INVESTIGATION ONLY. No model is fitted, the test split is never read, nothing is frozen.

The brief's concern is that a binary threshold on each statistic discards a feature that is
consistently but sub-threshold associated on all three. Five rules are compared, each of which has
a stated justification; no weight is invented and no threshold is tuned to raise retention.

  R1  2-of-3 at the original thresholds                         (the approved rule)
  R2  2-of-3 at the 15% relaxation                              (uniform threshold relaxation)
  R3  R1, or 3-of-3 at the 15% relaxation                       (consistency route; Berger 1982 IUT)
  R4  Fisher-combined permutation p-values, BH-FDR at q = 0.10  (Fisher 1932; Benjamini-Hochberg)
  R5  1-of-3 at the original thresholds                         (permissive bound, for contrast)

R4 is the only rule that uses the three statistics jointly rather than as independent gates. Its
Fisher statistic is calibrated against the SAME restricted player-block permutation null rather than
the chi-square distribution, because the three statistics are computed on one sample and are heavily
dependent -- the independence assumption behind Fisher's chi-square does not hold here.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import s05_core as C
import s05b_prune as FP

CONFIGS = {'original': dict(eta2=0.0100, rho=0.100, delta=0.14700),
           'relaxed15': dict(eta2=0.0085, rho=0.085, delta=0.12495)}
OMEGA2_MIN = 0.010
ECON_CURRENT = ['mv_end_eur', 'mv_start_eur']


def block6(col, blk, grp):
    """The six-way taxonomy of section 1, identical to s13."""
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
    """Iterative |r| >= 0.90 pruning over feature indices, on the cached matrix. NULL ONLY."""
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


OT, RT = CONFIGS['original'], CONFIGS['relaxed15']
Q = 0.10
LINES = []


def P(t=''):
    LINES.append(t)
    print(t)


def crit_counts(st, T):
    """How many of the three criteria pass, as an integer array over features."""
    a = (st[..., 0] >= T['eta2']).astype(int)
    r = (np.abs(st[..., 1]) >= T['rho']).astype(int)
    dv = np.nanmax(np.abs(st[..., 2:]), axis=-1)
    c = (np.nan_to_num(dv, nan=-1.0) >= T['delta']).astype(int)
    return a + r + c


def fisher_stat(obs, null):
    """Fisher's X = -2 sum log p, with each p an empirical one-sided permutation p-value.

    p_j = (1 + #{null_j >= obs_j}) / (1 + nperm), the standard add-one estimator, so p is never 0.
    Absolute values are used for rho and for the Cliff deltas, since direction is not the question.
    """
    nper = null.shape[0]
    cols = []
    for j, take in enumerate([lambda z: z[..., 0],
                              lambda z: np.abs(z[..., 1]),
                              lambda z: np.nan_to_num(np.nanmax(np.abs(z[..., 2:]), axis=-1),
                                                      nan=-1.0)]):
        o, n = take(obs), take(null)
        ge = (n >= o[None, :]).sum(axis=0)
        cols.append((1.0 + ge) / (1.0 + nper))
    pm = np.vstack(cols)
    return -2.0 * np.log(pm).sum(axis=0), pm


def bh(p, q):
    """Benjamini-Hochberg step-up. Returns a boolean mask of rejections."""
    n = len(p)
    if not n:
        return np.zeros(0, dtype=bool)
    order = np.argsort(p)
    thresh = q * (np.arange(1, n + 1)) / n
    passed = p[order] <= thresh
    k = np.where(passed)[0]
    out = np.zeros(n, dtype=bool)
    if len(k):
        out[order[:k.max() + 1]] = True
    return out


RC = os.path.join(C.EV, 's13_rmatrix.npz')
store = dict(np.load(RC))
Z = np.load(os.path.join(C.EV, 's06_stats.npz'))

rows, mv_rows = [], []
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
            null = Z['null_' + key]
            R = store[key]
            cov_arr = np.array([cov[c] for c in used])

            enc_cols = []
            ext_R, ext_names = None, None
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
            ext_R, ext_names = FP.extend(R, used, enc_cols, X, pid)

            co_o, co_r = crit_counts(obs, OT), crit_counts(obs, RT)
            cn_o, cn_r = crit_counts(null, OT), crit_counts(null, RT)
            Fo, pm = fisher_stat(obs, null)
            # null Fisher: each permutation scored against the remaining permutations
            Fn = np.empty_like(cn_o, dtype=float)
            for t in range(null.shape[0]):
                oth = np.delete(null, t, axis=0)
                Fn[t] = fisher_stat(null[t], oth)[0]
            # empirical p of the Fisher statistic, pooled over features within the dataset
            flat = Fn.ravel()
            pF = np.array([(1.0 + (flat >= f).sum()) / (1.0 + flat.size) for f in Fo])
            pFn = np.vstack([[(1.0 + (flat >= f).sum()) / (1.0 + flat.size) for f in Fn[t]]
                             for t in range(null.shape[0])])

            masks = {
                'R1': (co_o >= 2, cn_o >= 2),
                'R2': (co_r >= 2, cn_r >= 2),
                'R3': ((co_o >= 2) | (co_r == 3), (cn_o >= 2) | (cn_r == 3)),
                'R4': (bh(pF, Q), np.vstack([bh(pFn[t], Q) for t in range(null.shape[0])])),
                'R5': (co_o >= 1, cn_o >= 1)}

            for rname, (mo, mn) in masks.items():
                rel = [c for i, c in enumerate(used) if mo[i]]
                keep = rel + enc_cols
                kept, dropped = FP.redundancy_fast(keep, X, y, cov, ext_R, ext_names)
                nrel_v, nfin_v = [], []
                for t in range(null.shape[0]):
                    ridx = list(np.where(mn[t])[0])
                    nrel_v.append(len(ridx))
                    nfin_v.append(len(prune_count(R, ridx, null[t, :, 0], cov_arr, used)))
                rows.append(dict(
                    dataset=key, rule=rname, setting=s, version=v, pos=p,
                    candidates=len(cand), used=len(used),
                    relevant=len(rel) + len(enc_cols), redundant=len(dropped), final=len(kept),
                    null_rel=float(np.mean(nrel_v)) / max(len(used), 1),
                    null_fin=float(np.mean(nfin_v)) / max(len(used), 1),
                    obs_rel=len(rel) / max(len(used), 1),
                    # measured the same way as s13, so the two scripts' FDP figures agree
                    obs_fin=len([c for c in kept if c not in set(enc_cols)])
                            / max(len(used), 1),
                    **{'fin_' + b: sum(1 for c in kept if b6.get(c) == b)
                       for b in ['raw professional', 'engineered current',
                                 'economic development', 'professional development',
                                 'other historical']}))
                for c in rel:
                    mv_rows.append(dict(dataset=key, rule=rname, feature=c,
                                        block6=b6.get(c, ''), final=c in set(kept)))
            print('   %-22s R1 %3d  R2 %3d  R3 %3d  R4 %3d  R5 %3d (final)'
                  % (key, *[[r['final'] for r in rows if r['dataset'] == key
                             and r['rule'] == q][0] for q in ['R1', 'R2', 'R3', 'R4', 'R5']]))

T = pd.DataFrame(rows)
M = pd.DataFrame(mv_rows)
T.to_csv(os.path.join(C.EV, 's14_rules.csv'), index=False, encoding='utf-8-sig')
M.to_csv(os.path.join(C.EV, 's14_rule_features.csv'), index=False, encoding='utf-8-sig')

NAMES = {'R1': '2-of-3 original', 'R2': '2-of-3 relaxed 15%', 'R3': 'R1 or 3-of-3 relaxed',
         'R4': 'Fisher + BH q=0.10', 'R5': '1-of-3 original'}

P('=' * 108)
P('s14 -- alternatives to the 2-of-3 decision rule')
P('=' * 108)
P()
P('1. THE RULES COMPARED')
P()
P('   %-24s %8s %8s %8s | %8s %8s | %8s %8s'
  % ('rule', 'relevant', 'redun', 'FINAL', 'null rel', 'null all', 'FDP rel', 'FDP all'))
P('   ' + '-' * 92)
for r in ['R1', 'R2', 'R3', 'R4', 'R5']:
    g = T[T.rule == r]
    nr = (g.null_rel * g.used).sum() / g.used.sum()
    nf = (g.null_fin * g.used).sum() / g.used.sum()
    orr = (g.obs_rel * g.used).sum() / g.used.sum()
    of = max((g.obs_fin * g.used).sum() / g.used.sum(), 1e-9)
    pi0r, pi0f = (1 - orr) / (1 - nr), (1 - of) / (1 - nf)
    P('   %-24s %8d %8d %8d | %7.1f%% %7.1f%% | %7.1f%% %7.1f%%'
      % (NAMES[r], g.relevant.sum(), g.redundant.sum(), g.final.sum(),
         100 * nr, 100 * nf, 100 * nr * pi0r / orr, 100 * nf * pi0f / of))
P()
P('   "null rel" and "null all" are restricted player-block permutation pass rates at the relevance')
P('   stage and after the complete procedure. FDP is the estimated false-discovery proportion among')
P('   the features the rule actually selects, using pi0 = (1 - observed) / (1 - null).')

P()
P('2. EXCESS OVER THE RULE`S OWN NULL  --  the honest comparison')
P()
P('   A permissive rule selects more real features AND more noise. What matters is how much')
P('   signal it buys per unit of noise admitted.')
P()
P('   %-24s %10s %10s %10s %12s'
  % ('rule', 'observed', 'null', 'ratio', 'excess'))
P('   ' + '-' * 72)
for r in ['R1', 'R2', 'R3', 'R4', 'R5']:
    g = T[T.rule == r]
    orr = (g.obs_rel * g.used).sum() / g.used.sum()
    nr = (g.null_rel * g.used).sum() / g.used.sum()
    P('   %-24s %9.1f%% %9.1f%% %10.2f %11.1f%%'
      % (NAMES[r], 100 * orr, 100 * nr, orr / nr if nr else np.inf, 100 * (orr - nr)))

P()
P('3. WHAT EACH RULE CHANGES RELATIVE TO THE APPROVED RULE')
P()
base = set(M[(M.rule == 'R1') & (M.final)].dataset + '|' + M[(M.rule == 'R1') & (M.final)].feature)
for r in ['R2', 'R3', 'R4', 'R5']:
    cur = set(M[(M.rule == r) & (M.final)].dataset + '|' + M[(M.rule == r) & (M.final)].feature)
    P('   %-24s gained %4d   lost %4d   Jaccard %.3f'
      % (NAMES[r], len(cur - base), len(base - cur), len(base & cur) / len(base | cur)))

P()
P('4. RETENTION BY BLOCK UNDER EACH RULE (final)')
P()
BL = ['raw professional', 'engineered current', 'economic development',
      'professional development', 'other historical']
P('   %-24s %18s %18s %18s %18s %16s'
  % ('rule', 'raw prof', 'engineered', 'econ devel', 'prof devel', 'other hist'))
P('   ' + '-' * 116)
for r in ['R1', 'R2', 'R3', 'R4', 'R5']:
    g = T[T.rule == r]
    P('   %-24s %18d %18d %18d %18d %16d'
      % (NAMES[r], *[g['fin_' + b].sum() for b in BL]))

P()
P('5. THE CONSISTENCY ROUTE (R3) IN DETAIL')
P()
g3 = M[(M.rule == 'R3')]
g1 = set(M[(M.rule == 'R1')].dataset + '|' + M[(M.rule == 'R1')].feature)
extra = g3[~(g3.dataset + '|' + g3.feature).isin(g1)]
P('   R3 admits %d feature-cells that R1 rejects -- those passing all three criteria at the 15%%'
  % len(extra))
P('   relaxation while passing fewer than two at the original thresholds.')
P('   Of those, %d survive redundancy.' % int(extra.final.sum()))
P()
if len(extra):
    P('   By block:')
    for b, gg in extra.groupby('block6'):
        P('      %-26s %4d admitted, %4d survive' % (b, len(gg), int(gg.final.sum())))
    P()
    P('   Most frequent:')
    for f, n in extra.feature.value_counts().head(12).items():
        P('      %-36s %d datasets' % (f, n))

P()
P('6. WHY R4 BEHAVES AS IT DOES')
P()
g = T[T.rule == 'R4']
P('   In principle the Fisher route is the rule that directly answers the brief`s concern: three')
P('   p-values of 0.06 combine to a significant statistic where no single criterion passes. On our')
P('   data it selects %d features against %d for the approved rule -- it is MORE conservative, not'
  % (g.final.sum(), T[T.rule == 'R1'].final.sum()))
P('   less, and the reason is resolution, not stringency.')
P()
P('   With 50 permutations the smallest attainable per-statistic p is 1/51 = 0.0196, so the Fisher')
P('   statistic is bounded above and heavily tied at the top: a genuinely strong feature and a')
P('   merely good one receive the same combined p. Benjamini-Hochberg then cannot separate them,')
P('   and the step-up threshold is reached early. Giving the rule the resolution it needs would')
P('   take on the order of 10,000 permutations per dataset, and the ranking it produces among')
P('   mid-strength features would still rest on very few draws.')
P()
P('   This is a genuine finding rather than an implementation shortfall: a p-value-combining rule')
P('   requires a calibrated null of far finer resolution than an effect-size rule needs, because')
P('   the effect-size rule uses the permutation null only to CHECK a decision it makes from the')
P('   published benchmarks, whereas the Fisher rule uses the null to MAKE the decision.')

with open(os.path.join(C.EV, 's14_rules.txt'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(LINES) + '\n')
print('\nwritten: s14_rules.csv, s14_rule_features.csv, s14_rules.txt')
