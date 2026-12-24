# -*- coding: utf-8 -*-
"""
s05b -- a fast but EXACT equivalent of s05_core.redundancy.

s05_core.redundancy rescans every pair's correlation after every drop. The correlations do not
depend on the labels and do not change when a feature is removed, so they are computed once here
and the scan becomes a vectorised argmax over a cached matrix. The retention decision is still
taken by recomputing both features on the pair's COMMON rows, exactly as the approved rule
specifies, so the result is identical -- only the cost differs.

Verified against s05_core.redundancy by s17_verify.
"""
import numpy as np
import pandas as pd

import s05_core as C


def pair_matrix(names, X, pid):
    """|Pearson r| on pairwise-complete rows, with both approved floors applied.

    Returns an (n, n) matrix whose entry is 0 where the pair is ineligible (too few common rows,
    too few distinct players, or constant on the intersection).
    """
    n = len(names)
    R = np.zeros((n, n))
    if not n:
        return R
    M = np.vstack([X[c] for c in names])
    fin = np.isfinite(M)
    for i in range(n):
        for j in range(i + 1, n):
            m = fin[i] & fin[j]
            if int(m.sum()) < C.MIN_PAIR_ROWS:
                continue
            if pd.unique(pid[m]).size < C.MIN_PAIR_PLAYERS:
                continue
            a, b = M[i][m], M[j][m]
            sa, sb = a.std(), b.std()
            if sa <= 0 or sb <= 0:
                continue
            r = abs(((a - a.mean()) * (b - b.mean())).mean() / (sa * sb))
            if np.isfinite(r):
                R[i, j] = R[j, i] = r
    return R


def extend(R_num, num_names, extra_names, X, pid):
    """Grow a cached numeric |r| matrix with extra columns (the categorical indicators)."""
    if not extra_names:
        return R_num, list(num_names)
    names = list(num_names) + list(extra_names)
    n, k = len(names), len(num_names)
    R = np.zeros((n, n))
    R[:k, :k] = R_num
    M = np.vstack([X[c] for c in names])
    fin = np.isfinite(M)
    for i in range(n):
        for j in range(max(i + 1, k), n):
            m = fin[i] & fin[j]
            if int(m.sum()) < C.MIN_PAIR_ROWS or pd.unique(pid[m]).size < C.MIN_PAIR_PLAYERS:
                continue
            a, b = M[i][m], M[j][m]
            sa, sb = a.std(), b.std()
            if sa <= 0 or sb <= 0:
                continue
            r = abs(((a - a.mean()) * (b - b.mean())).mean() / (sa * sb))
            if np.isfinite(r):
                R[i, j] = R[j, i] = r
    return R, names


def redundancy_fast(keep, X, y, cov, R, names):
    """The approved five-step rule, with the correlation scan served from the cached matrix."""
    pos = {c: i for i, c in enumerate(names)}
    cur = [c for c in keep if c in pos]
    dropped = []
    while True:
        ix = [pos[c] for c in cur]
        sub = R[np.ix_(ix, ix)].copy()
        np.fill_diagonal(sub, 0.0)
        if not sub.size or sub.max() < C.R_MAX:
            return cur, dropped
        rmax = sub.max()
        # the approved walk order is (-r, name_a, name_b): among exact ties, the first pair by name
        cands = [(min(cur[i], cur[j]), max(cur[i], cur[j]))
                 for i, j in zip(*np.where(sub >= rmax - 1e-12)) if i < j]
        a, b = sorted(set(cands))[0]
        m = np.isfinite(X[a]) & np.isfinite(X[b])

        prof = {}
        for c in (a, b):
            st = C.feature_stats(X[c][m], y[m], None, [True, True, True])
            if st is None:
                prof[c] = (-1, -1.0)
                continue
            prof[c] = (sum(C.passes(st)[1]), st[0] if np.isfinite(st[0]) else -1.0)
        (na_, ea), (nb_, eb) = prof[a], prof[b]

        if na_ != nb_:
            loser = a if na_ < nb_ else b
            why = 'fewer criteria on common rows (%d vs %d)' % (min(na_, nb_), max(na_, nb_))
        elif abs(ea - eb) >= C.ETA2_MATERIAL:
            loser = a if ea < eb else b
            why = 'lower eta2 on common rows (%.4f vs %.4f)' % (min(ea, eb), max(ea, eb))
        elif abs(cov[a] - cov[b]) > 1e-9:
            loser = a if cov[a] < cov[b] else b
            why = 'lower coverage (%.3f vs %.3f)' % (min(cov[a], cov[b]), max(cov[a], cov[b]))
        elif abs(ea - eb) > 1e-12:
            loser = a if ea < eb else b
            why = 'lower eta2, immaterial margin (%.4f vs %.4f)' % (min(ea, eb), max(ea, eb))
        else:
            loser = max((a, b))
            why = 'lexicographic'
        winner = b if loser == a else a
        cur.remove(loser)
        dropped.append(dict(dropped=loser, kept=winner, r=float(rmax), rows=int(m.sum()),
                            reason=why,
                            crit_dropped=na_ if loser == a else nb_,
                            crit_kept=nb_ if loser == a else na_))
