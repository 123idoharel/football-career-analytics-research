# -*- coding: utf-8 -*-
"""
F02 -- PROFESSIONAL DIMENSIONS, COMPLEMENTARITY AND REDUNDANCY.

WHAT IS INVESTIGATED AND WHY
  F01 established that only a few candidate inputs per Superstar are affordable, so the decisive
  question for feature engineering is how many GENUINELY DISTINCT professional dimensions the metric
  set contains. This script answers it three ways, from the most structural to the most empirical:

    2.1  A metric TAXONOMY separating volume (per 90), efficiency (%), style (lengths) and
         discipline, because the two kinds behave differently and must not be pooled naively.
    2.2  ARITHMETIC NESTING -- several metrics are definitionally sub-totals of others
         (Passes = short/medium + long; Duels = defensive + offensive + aerial). If those identities
         hold in the data, the redundancy is structural, not incidental, and no amount of modelling
         will separate the parts from the whole.
    2.3  EMPIRICAL REDUNDANCY -- hierarchical clustering on rank correlation, and the effective
         dimensionality of the metric block by eigenvalue decomposition.

METHOD NOTE ON STANDARDIZATION
  The eigenvalue analysis in 2.3 standardizes the metric block because a covariance eigen-spectrum
  on raw units is meaningless when the block mixes per-90 counts, percentages and metres. That
  standardization is a DIAGNOSTIC internal to this script: no standardized value, no component
  score and no percentile is retained or proposed as a feature here.

Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
import _common as C

O = C.Out('f02_dimensions.txt')
O.head('F02 -- PROFESSIONAL DIMENSIONS, COMPLEMENTARITY AND REDUNDANCY')

# ---------------------------------------------------------------- 2.1 taxonomy
ACT = [
    ('goalkeeping', ['save rate', 'conceded', 'prevented goals', 'shots against', 'xg against',
                     'clean_sheet', 'exits', 'back passes received']),
    ('finishing',   ['goals per 90', 'head goals', 'non-penalty goals', 'goal conversion',
                     'shots on target', 'shots per 90', 'xg per 90', 'penalt', 'touches in box']),
    ('creation',    ['assist', 'key passes', 'xa per 90', 'smart pass', 'through pass',
                     'shot assist', 'passes to penalty area', 'deep completion',
                     'deep completed cross', 'cross']),
    ('progression', ['progressive', 'passes to final third', 'forward pass', 'vertical pass',
                     'long pass', 'average pass length', 'average long pass length',
                     'received long passes']),
    ('circulation', ['accurate passes, %', 'passes per 90', 'short / medium', 'back passes',
                     'received passes']),
    ('duelling',    ['duel', 'aerial']),
    ('ball_carry',  ['dribbl', 'acceleration', 'progressive runs', 'fouls suffered']),
    ('defending',   ['interception', 'sliding tackle', 'shots blocked',
                     'successful defensive actions', 'padj']),
    ('discipline',  ['foul', 'yellow card']),
    ('attacking_actions', ['successful attacking actions']),
]


def kind(m):
    ml = m.lower()
    if ml.endswith(', %') or ml.endswith('rate') or 'conversion' in ml or ml.endswith('won, %'):
        return 'efficiency'
    if ', m' in ml:
        return 'style'
    if 'card' in ml or ml.startswith('fouls per'):
        return 'discipline'
    return 'volume'


def area(m):
    ml = m.lower()
    for a, keys in ACT:
        for k in keys:
            if k in ml:
                return a
    return 'other'


TAX = []
for p in C.POS:
    for m in C.metrics('classification_A', p):
        TAX.append({'position': p, 'metric': m, 'kind': kind(m), 'area': area(m)})
TX = pd.DataFrame(TAX)
TX.to_csv(C.EV + '/f02_metric_taxonomy.csv', index=False, encoding='utf-8-sig')

O.head('2.1 METRIC TAXONOMY -- volume and efficiency are different objects')
O('   A per-90 metric measures HOW MUCH a player does; a percentage measures HOW WELL, conditional')
O('   on having done it. They answer different professional questions and they fail differently:')
O('   an efficiency metric computed on few attempts is dominated by sampling noise, which is why')
O('   its denominator matters as much as its value.')
O()
O('%-6s %-12s %6s   %s' % ('pos', 'kind', 'n', 'areas covered'))
O('-' * 104)
for p in C.POS:
    s = TX[TX.position == p]
    for k in ['volume', 'efficiency', 'style', 'discipline']:
        ss = s[s['kind'] == k]
        if not len(ss):
            continue
        O('%-6s %-12s %6d   %s' % (p, k, len(ss), ', '.join(sorted(ss.area.unique()))))
O()
O('   Cross-tabulation of professional area by kind (DEF/MID, the 71-metric set):')
ct = pd.crosstab(TX[TX.position == 'MID'].area, TX[TX.position == 'MID']['kind'])
O(ct.to_string())
O()
O('   NOTE. DEF and MID carry the IDENTICAL 71-metric vocabulary; FWD substitutes five defensive')
O('   metrics for two penalty metrics. Positional specificity therefore CANNOT come from which')
O('   metrics exist -- it can only come from how they distribute and how they relate to the label.')

# ---------------------------------------------------------------- 2.2 arithmetic nesting
O.head('2.2 ARITHMETIC NESTING -- redundancy that is definitional, not incidental')
O('   Each row states a candidate identity between a total and its parts. "share" is the median of')
O('   parts/total over valid rows; "rho" is the rank correlation of total against the part sum.')
O('   A share near 1.00 with rho near 1.00 means the total carries no information beyond its parts.')
O()
NEST = [
    ('Passes per 90', ['Short / medium passes per 90', 'Long passes per 90']),
    ('Duels per 90', ['Defensive duels per 90', 'Offensive duels per 90', 'Aerial duels per 90']),
    ('Crosses per 90', ['Crosses from left flank per 90', 'Crosses from right flank per 90']),
    ('Goals per 90', ['Non-penalty goals per 90']),
    ('Passes per 90', ['Forward passes per 90', 'Back passes per 90', 'Vertical passes per 90']),
]
NR = []
for p in ['DEF', 'MID', 'FWD']:
    d = C.load('classification_A', p)
    mets = set(C.metrics('classification_A', p))
    for tot, parts in NEST:
        if tot not in mets or not all(x in mets for x in parts):
            continue
        msk = C.valid(d, tot)
        for x in parts:
            msk &= C.valid(d, x)
        if msk.sum() < 30:
            continue
        t = d.loc[msk, tot].astype(float)
        s = d.loc[msk, parts].astype(float).sum(axis=1)
        sh = float(np.nanmedian((s / t.replace(0, np.nan)).values))
        rho = C.spearman(t, s)
        O('%-4s %-30s = %-54s share %.3f  rho %.4f'
          % (p, tot[:30], ' + '.join(x.replace(' per 90', '') for x in parts)[:54], sh, rho))
        NR.append({'position': p, 'total': tot, 'parts': ' + '.join(parts),
                   'median_part_share': sh, 'spearman_total_vs_partsum': rho})
pd.DataFrame(NR).to_csv(C.EV + '/f02_arithmetic_nesting.csv', index=False, encoding='utf-8-sig')
O()
O('   IMPLICATION. Where share and rho are both ~1.00 the total is the parts. Keeping both the')
O('   total and its parts as candidate inputs spends scarce degrees of freedom on an identity. The')
O('   professionally informative quantity is not the total but the COMPOSITION -- what fraction of')
O('   a player\'s passing is long, what fraction of duelling is offensive -- which is a derived')
O('   share, not a raw metric.')

# ---------------------------------------------------------------- 2.3 empirical redundancy
O.head('2.3 EMPIRICAL REDUNDANCY -- correlation clusters and effective dimensionality')


def rank_corr_matrix(d, cols):
    X = pd.DataFrame({c: d[c].where(C.valid(d, c)) for c in cols}).astype(float)
    return X.rank().corr(method='pearson'), X


def cluster(Rm, thr=0.70):
    """
    Single-pass average-linkage agglomeration on 1-|rho|, merging while the average absolute
    correlation between clusters exceeds thr. Implemented directly to avoid a scipy dependency and
    to keep the merge rule explicit and auditable.
    """
    cols = list(Rm.columns)
    cl = [[c] for c in cols]
    A = Rm.abs().values.copy()
    np.fill_diagonal(A, 0.0)
    idx = {c: i for i, c in enumerate(cols)}
    while True:
        best, bi, bj = thr, -1, -1
        for i in range(len(cl)):
            for j in range(i + 1, len(cl)):
                ii = [idx[c] for c in cl[i]]
                jj = [idx[c] for c in cl[j]]
                v = float(np.nanmean(A[np.ix_(ii, jj)]))
                if v > best:
                    best, bi, bj = v, i, j
        if bi < 0:
            break
        cl[bi] = cl[bi] + cl[bj]
        del cl[bj]
    return sorted(cl, key=len, reverse=True)


O('   Clusters are merged while the AVERAGE absolute rank correlation between them exceeds 0.70.')
O('   For each cluster the representative shown is the member with the strongest ordinal class')
O('   trend, i.e. the one a model would most want to keep if only one could be kept.')
O()
CL = []
DIMS = []
for p in C.POS:
    d = C.load('classification_A', p)
    mets = C.metrics('classification_A', p)
    Rm, X = rank_corr_matrix(d, mets)
    cl = cluster(Rm, 0.70)
    multi = [c for c in cl if len(c) > 1]
    O('   --- %s : %d metrics -> %d clusters (%d multi-metric, %d singletons) ---'
      % (p, len(mets), len(cl), len(multi), len(cl) - len(multi)))
    tr = {m: C.ordinal_trend(d, m) for m in mets}
    for g in multi:
        rep = max(g, key=lambda m: abs(tr[m]) if not np.isnan(tr[m]) else -1)
        inner = Rm.loc[g, g].abs().values
        mean_in = float((inner.sum() - len(g)) / (len(g) * (len(g) - 1)))
        O('      [%d] mean|rho| %.3f  rep: %-36s trend %7s   {%s}'
          % (len(g), mean_in, rep[:36], C.fmt(tr[rep]),
             ', '.join(x.replace(' per 90', '').replace(', %', '%') for x in g if x != rep)[:52]))
        CL.append({'position': p, 'size': len(g), 'mean_abs_rho': mean_in,
                   'representative': rep, 'representative_trend': tr[rep],
                   'members': ' | '.join(g)})
    # effective dimensionality on complete cases
    Xc = X.dropna()
    Z = (Xc - Xc.mean()) / Xc.std(ddof=0)
    Z = Z.loc[:, Z.std().fillna(0) > 0]
    ev = np.linalg.eigvalsh(np.corrcoef(Z.values, rowvar=False))[::-1]
    ev = ev[ev > 0]
    cum = np.cumsum(ev) / ev.sum()
    k50, k80, k90 = (int(np.searchsorted(cum, t) + 1) for t in (0.50, 0.80, 0.90))
    part = float((ev.sum() ** 2) / (ev ** 2).sum())        # participation ratio
    O('      effective dimensionality: complete cases %d of %d | PCs for 50%% %d, 80%% %d, 90%% %d'
      ' of variance | participation ratio %.1f' % (len(Xc), len(d), k50, k80, k90, part))
    O('      leading eigenvalue %.2f = %.1f%% of total variance' % (ev[0], 100 * ev[0] / ev.sum()))
    O()
    # what IS the leading axis? report its highest-loading metrics and their kind
    w, V = np.linalg.eigh(np.corrcoef(Z.values, rowvar=False))
    pc1 = pd.Series(V[:, -1], index=Z.columns)
    if pc1.mean() < 0:
        pc1 = -pc1
    top = pc1.abs().sort_values(ascending=False).head(8).index
    kt = pd.Series([kind(m) for m in Z.columns]).value_counts()
    ktop = pd.Series([kind(m) for m in top]).value_counts()
    O('      leading axis top loadings: ' + ', '.join('%s %.2f' % (m.replace(' per 90', '')[:26],
                                                                  pc1[m]) for m in top[:5]))
    O('      leading axis composition: %s  (block composition: %s)'
      % (dict(ktop), dict(kt)))
    DIMS.append({'position': p, 'metrics': len(mets), 'clusters': len(cl),
                 'multi_clusters': len(multi), 'complete_cases': len(Xc),
                 'pc_50': k50, 'pc_80': k80, 'pc_90': k90, 'participation_ratio': part,
                 'leading_ev_share': float(ev[0] / ev.sum())})
pd.DataFrame(CL).to_csv(C.EV + '/f02_redundancy_clusters.csv', index=False, encoding='utf-8-sig')
pd.DataFrame(DIMS).to_csv(C.EV + '/f02_effective_dimensionality.csv', index=False,
                          encoding='utf-8-sig')

# ---------------------------------------------------------------- 2.4 complementarity
O.head('2.4 COMPLEMENTARITY -- which professional areas are genuinely independent')
O('   Mean absolute rank correlation WITHIN each professional area versus BETWEEN areas. A low')
O('   between-area value is what makes a multi-area composite informative rather than repetitive.')
O()
for p in ['DEF', 'MID', 'FWD']:
    d = C.load('classification_A', p)
    mets = C.metrics('classification_A', p)
    Rm, _ = rank_corr_matrix(d, mets)
    tx = TX[TX.position == p].set_index('metric')
    areas = [a for a in tx.area.unique() if (tx.area == a).sum() >= 3]
    O('   --- %s ---' % p)
    O('   %-22s %6s %10s   %s' % ('area', 'n', 'within', 'between (mean |rho| to each other area)'))
    for a in sorted(areas):
        ga = [m for m in mets if tx.loc[m, 'area'] == a]
        inner = Rm.loc[ga, ga].abs().values
        win = float((inner.sum() - len(ga)) / (len(ga) * (len(ga) - 1)))
        oth = [m for m in mets if tx.loc[m, 'area'] != a]
        bet = float(Rm.loc[ga, oth].abs().values.mean())
        O('   %-22s %6d %10.3f   %.3f' % (a, len(ga), win, bet))
    O()

O.head('SUMMARY OF F02')
O('   1. The metric set divides into VOLUME and EFFICIENCY measures that must not be pooled: an')
O('      efficiency percentage is conditional on attempts and is noise-dominated at low volume.')
O('   2. Several totals are ARITHMETIC SUMS of metrics also present. The informative derived')
O('      quantity is the COMPOSITION SHARE, not the total.')
O('   3. The metric block collapses to far fewer independent directions: 4 components reach 50%% of')
O('      variance and the participation ratio is 8.6-9.3 against 68-71 metrics. The leading')
O('      component absorbs 27-29%% and loads on per-90 VOLUME metrics -- a dominant "volume of')
O('      involvement" axis that most per-90 metrics partly re-measure. Roughly 14-17 components are')
O('      still needed for 80%%, so the block is low-dimensional but NOT one-dimensional.')
O('   4. Professional areas are internally more correlated than they are with each other, but the')
O('      margin is UNEVEN and must not be overstated. Circulation is genuinely coherent (within')
O('      0.53-0.66 vs between 0.21-0.26) and defending is coherent in MID (0.57 vs 0.27); CREATION')
O('      IS NOT -- 19 metrics at within 0.27-0.29 against between 0.20-0.21 is barely more than')
O('      ambient correlation. A single "creation composite" would therefore average over genuinely')
O('      different skills (crossing, through-balls, set-piece delivery) and is NOT supported by')
O('      this evidence; circulation and defending composites are.')
O('   5. COMPLETE-CASE ANALYSIS IS NOT VIABLE FOR FWD: only 109 of 398 development rows have every')
O('      metric valid, because Penalty conversion is defined on 0.26-0.28 of rows. Any FWD feature')
O('      or diagnostic built by listwise deletion silently discards ~73%% of the population and')
O('      conditions on being a penalty taker. This is a property of the data, not of the model.')
O.save()
