# -*- coding: utf-8 -*-
"""
s05_core -- the shared machinery for the revised selection investigation.

INVESTIGATION ONLY. No model is fitted, no cross-validation is run, the test split is never read,
and no approved dataset is modified.

Three corrections over the first investigation are implemented here:

1. RESTRICTED BLOCK PERMUTATION. The earlier null collapsed each player to his first row's class
   and broadcast it back. In classification_A that is harmless -- every player carries one class --
   but in classification_B MULTI a player's class VARIES across his history-depth rows (24 to 98
   players per dataset), so collapsing destroyed real label structure and altered the permuted
   marginal distribution. The null now permutes each player's whole label BLOCK among players with
   the same number of rows, which preserves the class multiset exactly, the within-player label
   pattern, and the cluster sizes.

2. CLIFF SUPPORT IN DISTINCT PLAYERS. A contrast is scored only where both classes hold at least
   MIN_CLASS_PLAYERS distinct players, not merely that many rows. In clsA_GK_multi the Superstar
   class is 21 rows but only 7 players.

3. REDUNDANCY COMPARED ON COMMON OBSERVATIONS. When two correlated features have different
   complete-case populations, their association strengths are recomputed on the pairwise-complete
   intersection before deciding which to drop, because statistics estimated on different row sets
   are not comparable.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.join('research', 'academic_research', 'full_research', 'feature_engineering',
                    'stage_02_classical', 'career_classification')
DATA = os.path.join(ROOT, 'historical', 'data')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(HERE, 'evidence')

SETTINGS = ['single', 'multi']
VERS = ['clsA', 'clsB']
POS = ['GK', 'DEF', 'MID', 'FWD']
OUTFIELD = ['DEF', 'MID', 'FWD']
CLS = {'Regular': 0, 'Elite': 1, 'Superstar': 2}
CONTRASTS = [('Regular', 'Elite'), ('Elite', 'Superstar'), ('Regular', 'Superstar')]
CKEY = ['Reg_Eli', 'Eli_Sup', 'Reg_Sup']
UNORDERED = ['foot', 'pos_primary']
ORDINAL_KEEP = ['tier', 'tier_best', 'club_tier']

# ---- the proposed thresholds (varied in s06)
ETA2 = 0.010
RHO = 0.10
DELTA = 0.147
NPASS = 2

# ---- validity requirements
MIN_COVERAGE = 0.50
MIN_ROWS = 20
MIN_CLASS_PLAYERS = 10      # distinct players per class before a Cliff contrast is scored
MIN_PAIR_ROWS = 100         # rows in the pairwise-complete intersection
MIN_PAIR_PLAYERS = 50       # distinct players in that intersection
R_MAX = 0.90
ETA2_MATERIAL = 0.005       # half the relevance threshold: below this a difference cannot change
                            # a relevance decision either, so it is not a material difference
MIN_LEVEL_PLAYERS = 10      # distinct players before a category keeps its own level


def tag(v, p, s):
    return '%s_%s_%s' % (v, p, s)


def load(v, p, s):
    d = pd.read_parquet(os.path.join(DATA, '%s.parquet' % tag(v, p, s)))
    return d[d['split'].astype(str).str.lower().eq('development')].reset_index(drop=True)


def registry(v, p, s):
    return pd.read_csv(os.path.join(DATA, 'registry', 'REG_%s.csv' % tag(v, p, s)))


def candidates(v, p, s):
    return registry(v, p, s).query("role == 'candidate'").column.tolist()


def numeric_candidates(d, v, p, s):
    return [c for c in candidates(v, p, s)
            if pd.api.types.is_numeric_dtype(d[c]) or pd.api.types.is_bool_dtype(d[c])]


# ==================================================================== permutation
def player_blocks(pid):
    """Row positions of each player, in order, grouped into strata of equal block length."""
    idx = {}
    for i, q in enumerate(pid):
        idx.setdefault(q, []).append(i)
    idx = {q: np.array(v) for q, v in idx.items()}
    strata = {}
    for q, v in idx.items():
        strata.setdefault(len(v), []).append(q)
    return idx, strata


def restricted_permutation(y, idx, strata, rng):
    """Permute each player's whole label BLOCK among players with the same number of rows.

    Preserves: the exact class multiset, every player's internal label pattern, and all cluster
    sizes. This is the permutation the dependence structure of the panel actually admits.
    """
    out = np.empty_like(y)
    for size, players in strata.items():
        blocks = [y[idx[q]] for q in players]
        order = rng.permutation(len(players))
        for i, q in enumerate(players):
            out[idx[q]] = blocks[order[i]]
    return out


# ==================================================================== statistics
def cliffs(a, b):
    """delta = P(a > b) - P(a < b), by ranks."""
    na, nb = len(a), len(b)
    if na == 0 or nb == 0:
        return np.nan
    r = stats.rankdata(np.concatenate([a, b]))
    u = r[:na].sum() - na * (na + 1) / 2.0
    return 2.0 * u / (na * nb) - 1.0


def feature_stats(x, y, pid, contrast_ok):
    """eta^2, Spearman rho and the three Cliff deltas for one feature.

    `contrast_ok` is a per-contrast boolean fixed by the DISTINCT-PLAYER support of the classes,
    computed once per dataset from the real labels. It is deliberately NOT recomputed inside the
    permutation: which contrasts a dataset can support is a property of the design, not of a
    particular label assignment, and letting it move would make observed and null incomparable.
    """
    m = np.isfinite(x)
    xs, ys = x[m], y[m]
    n = len(xs)
    if n < MIN_ROWS or np.ptp(xs) == 0:
        return None
    groups = [xs[ys == k] for k in (0, 1, 2)]
    good = [g for g in groups if len(g) >= 2 and np.ptp(g) > 0]
    if len(good) < 2:
        return None
    F = stats.f_oneway(*good)[0]
    k = len(good)
    eta2 = (F * (k - 1)) / (F * (k - 1) + (n - k)) if np.isfinite(F) else np.nan
    rho = stats.spearmanr(xs, ys)[0]
    out = [eta2, rho]
    for (lo, hi), ok in zip(CONTRASTS, contrast_ok):
        if not ok:
            out.append(np.nan)
            continue
        out.append(cliffs(xs[ys == CLS[hi]], xs[ys == CLS[lo]]))
    return out


def contrast_support(d):
    """Which contrasts this dataset can support, in DISTINCT PLAYERS."""
    npl = {c: d.loc[d.final_class == c, 'pid'].nunique() for c in CLS}
    return [min(npl[lo], npl[hi]) >= MIN_CLASS_PLAYERS for lo, hi in CONTRASTS], npl


# ==================================================================== the rule
def passes(st, eta2_t=ETA2, rho_t=RHO, delta_t=DELTA, npass=NPASS):
    """st = [eta2, rho, d1, d2, d3]. Returns (selected, criteria tuple)."""
    c_a = bool(np.isfinite(st[0]) and st[0] >= eta2_t)
    c_r = bool(np.isfinite(st[1]) and abs(st[1]) >= rho_t)
    dv = [abs(v) for v in st[2:] if np.isfinite(v)]
    c_c = bool(dv and max(dv) >= delta_t)
    return (c_a + c_r + c_c) >= npass, (c_a, c_r, c_c)


# ==================================================================== redundancy
def redundancy(d, keep, X, y, cov, nplayers_of):
    """Iterative pruning at |r| >= R_MAX, recomputing after every drop.

    The retention decision is made on the pair's COMMON valid observations, and is taken in an
    order that does not privilege whichever criterion a feature happened to pass:
      1. more relevance criteria passed on the common rows (3 beats 2 beats 1);
      2. higher eta^2 on the common rows, if that difference is material (>= ETA2_MATERIAL);
      3. higher coverage over the whole dataset -- usable on more rows downstream;
      4. lexicographically first column name.
    """
    cur = list(keep)
    dropped = []
    while True:
        worst = None
        for i in range(len(cur)):
            for j in range(i + 1, len(cur)):
                a, b = cur[i], cur[j]
                m = np.isfinite(X[a]) & np.isfinite(X[b])
                if m.sum() < MIN_PAIR_ROWS or nplayers_of(m) < MIN_PAIR_PLAYERS:
                    continue
                if np.ptp(X[a][m]) == 0 or np.ptp(X[b][m]) == 0:
                    continue
                r = abs(np.corrcoef(X[a][m], X[b][m])[0, 1])
                if not np.isfinite(r) or r < R_MAX:
                    continue
                key = (-r, a, b)
                if worst is None or key < worst[0]:
                    worst = (key, a, b, r, int(m.sum()), m)
        if worst is None:
            return cur, dropped
        _, a, b, r, nrows, m = worst

        # ---- recompute BOTH features on their common rows
        prof = {}
        for c in (a, b):
            st = feature_stats(X[c][m], y[m], None, [True, True, True])
            if st is None:
                prof[c] = (-1, -1.0)
                continue
            sel, cr = passes(st)
            prof[c] = (sum(cr), st[0] if np.isfinite(st[0]) else -1.0)
        (na_, ea), (nb_, eb) = prof[a], prof[b]

        if na_ != nb_:
            loser = a if na_ < nb_ else b
            why = 'fewer criteria on common rows (%d vs %d)' % (min(na_, nb_), max(na_, nb_))
        elif abs(ea - eb) >= ETA2_MATERIAL:
            loser = a if ea < eb else b
            why = 'lower eta2 on common rows (%.4f vs %.4f)' % (min(ea, eb), max(ea, eb))
        elif abs(cov[a] - cov[b]) > 1e-9:
            loser = a if cov[a] < cov[b] else b
            why = 'lower coverage (%.3f vs %.3f)' % (min(cov[a], cov[b]), max(cov[a], cov[b]))
        elif abs(ea - eb) > 1e-12:
            # Below the material margin this is an ORDERING DEVICE, not a claim that the
            # difference means anything. It is preferred to the alphabet because it at least
            # points the same way as the criterion itself.
            loser = a if ea < eb else b
            why = 'lower eta2, immaterial margin (%.4f vs %.4f)' % (min(ea, eb), max(ea, eb))
        else:
            loser = max((a, b))
            why = 'lexicographic'
        winner = b if loser == a else a
        cur.remove(loser)
        dropped.append(dict(dropped=loser, kept=winner, r=r, rows=nrows, reason=why,
                            crit_dropped=na_ if loser == a else nb_,
                            crit_kept=nb_ if loser == a else na_,
                            eta2_common_dropped=ea if loser == a else eb,
                            eta2_common_kept=eb if loser == a else ea))


# ==================================================================== categorical
def pool_levels(col, pid, min_players=MIN_LEVEL_PLAYERS):
    """Pool categories with fewer than `min_players` DISTINCT PLAYERS into one `__other__` level.

    Pooling happens BEFORE the association is assessed, so the representation that is screened is
    exactly the representation that would later be encoded.
    """
    s = pd.Series(col).astype('object')
    npl = pd.DataFrame({'lv': s.values, 'pid': pid}).dropna().groupby('lv').pid.nunique()
    keep = set(npl[npl >= min_players].index)
    pooled = s.where(s.isna() | s.isin(keep), '__other__')
    # a lone pooled category is not a category -- if only one real level survives alongside it the
    # variable is degenerate and is reported as such rather than scored
    return pooled, sorted(keep, key=str), sorted(set(npl.index) - keep, key=str)


def group_effect(col, y, min_players=None, pid=None):
    """Association between an unordered categorical and the ordinal target.

    Returns eta^2 and omega^2 from a one-way ANOVA of the TARGET across the variable's levels.
    omega^2 subtracts the variance a factor explains by chance, which grows with the number of
    levels -- the correction that makes a single threshold fair to a 3-level and a 20-level
    variable alike.
    """
    s = pd.Series(col).astype('object')
    m = s.notna().values
    yy, ss = y[m], s[m]
    levels = [l for l in pd.unique(ss)]
    groups = [yy[(ss == l).values] for l in levels]
    groups = [g for g in groups if len(g) >= 2]
    k, n = len(groups), sum(len(g) for g in groups)
    if k < 2 or n - k < 2:
        return dict(eta2=np.nan, omega2=np.nan, V=np.nan, k=k, n=n)
    gm = np.concatenate(groups).mean()
    ssb = sum(len(g) * (g.mean() - gm) ** 2 for g in groups)
    ssw = sum(((g - g.mean()) ** 2).sum() for g in groups)
    sst = ssb + ssw
    msw = ssw / (n - k) if n > k else np.nan
    eta2 = ssb / sst if sst > 0 else np.nan
    omega2 = ((ssb - (k - 1) * msw) / (sst + msw)) if (sst + msw) > 0 else np.nan
    # Cramer's V on the same pooled representation, for comparison
    t = pd.crosstab(ss, pd.Series(yy))
    V, minexp = np.nan, np.nan
    if t.shape[0] >= 2 and t.shape[1] >= 2:
        chi2, _, _, exp = stats.chi2_contingency(t)
        V = np.sqrt((chi2 / t.values.sum()) / (min(t.shape) - 1))
        minexp = float(exp.min())
    return dict(eta2=eta2, omega2=omega2, V=V, k=k, n=n, min_expected=minexp)


# ==================================================================== assembled stats
def dataset_stats(v, p, s, nperm, seed):
    """Observed and null statistics for every numeric candidate in one dataset.

    Returns (features, observed array, null array of shape (nperm, nfeat, 5), extras).
    The statistics are computed ONCE here; every threshold configuration in s06 is then a cheap
    boolean reduction over these arrays, so sensitivity costs nothing extra to evaluate.
    """
    d = load(v, p, s)
    y = d.final_class.map(CLS).values.astype(float)
    pid = d.pid.values
    ok, npl = contrast_support(d)
    feats = numeric_candidates(d, v, p, s)
    X = {c: pd.to_numeric(d[c], errors='coerce').astype(float).values for c in feats}

    use, obs, cover = [], [], {}
    for c in feats:
        cov = float(np.isfinite(X[c]).mean())
        cover[c] = cov
        st = feature_stats(X[c], y, pid, ok) if cov >= MIN_COVERAGE else None
        if st is None:
            continue
        use.append(c)
        obs.append(st)
    obs = np.array(obs, dtype=float) if use else np.zeros((0, 5))

    idx, strata = player_blocks(pid)
    rng = np.random.default_rng(seed)
    null = np.full((nperm, len(use), 5), np.nan)
    for t in range(nperm):
        yp = restricted_permutation(y, idx, strata, rng)
        for fi, c in enumerate(use):
            st = feature_stats(X[c], yp, pid, ok)
            if st is not None:
                null[t, fi] = st
    return dict(d=d, y=y, pid=pid, X=X, feats=feats, used=use, obs=obs, null=null,
                coverage=cover, contrast_ok=ok, players_per_class=npl,
                parked=[c for c in feats if c not in set(use)])
