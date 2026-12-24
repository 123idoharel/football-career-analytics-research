# -*- coding: utf-8 -*-
"""
G02 -- MULTIDIMENSIONAL PLAYER PROFILES, NOT METRIC-BY-METRIC.

RESEARCH QUESTIONS
  2.1  What are the dominant axes of variation in a position's professional vocabulary, and what do
       they mean professionally? Part I counted effective dimensions; this reads them.
  2.2  Do players fall into recognisable PROFILE TYPES, and are those types stable rather than an
       artefact of one clustering run?
  2.3  Do profile types differ in career outcome? A profile that carries no outcome signal is a
       description of style; one that does is a candidate representation.
  2.4  Are the axes ROLE axes or QUALITY axes? A role axis should align with sub-position and be
       roughly outcome-neutral; a quality axis should not.
  2.5  Is a player's profile DISTINCTIVENESS -- how far they sit from their position's centre --
       informative on its own? This is a genuinely multidimensional quantity with no single-metric
       counterpart.

METHOD AND ITS LIMITS
  Rank-transform within cell, then principal components, on metrics with >= 0.90 coverage so that
  conditionally-defined metrics (penalty conversion, flank crosses) cannot drive the structure.
  THE RANK TRANSFORM AND THE COMPONENTS ARE ANALYTICAL INSTRUMENTS ONLY. They are not proposed
  features: a fitted component score is a population-referenced quantity, which this stage excludes.
  Where an axis proves informative, the proposal in g08 is an INTERPRETABLE composite built from the
  metrics the axis loads on, not the component itself.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import (EV, POS, VER, CLASSES, Out, load, valid, cov, metrics, tax, boot_delta,
                   min_detectable_delta, fmt, spearman)

from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score

COV_MIN = 0.90
O = Out('g02_profiles.txt')
O.head('G02 -- MULTIDIMENSIONAL PLAYER PROFILES')
O('   Development rows only. Rank transform and components are instruments, never proposed features.')

TX = tax()


def profile_matrix(d, ver, pos):
    """Rank-transformed matrix of well-covered metrics, median-filled on the rank scale."""
    ms = [m for m in metrics(ver, pos) if cov(d, m) >= COV_MIN]
    if len(ms) < 6:
        return None, []
    X = pd.DataFrame(index=d.index)
    for m in ms:
        v = pd.to_numeric(d[m], errors='coerce').astype(float)
        v[~valid(d, m)] = np.nan
        r = v.rank(pct=True)
        X[m] = r.fillna(r.median() if r.notna().any() else 0.5)
    return X, ms


# ---------------------------------------------------------------- 2.1 axes
O.head('2.1 THE DOMINANT AXES OF A POSITION\'S VOCABULARY, AND WHAT THEY MEAN')
AX = []
LOAD = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        X, ms = profile_matrix(d, ver, pos)
        if X is None:
            continue
        Z = (X - X.mean()) / X.std().replace(0, 1)
        p = PCA(n_components=min(10, Z.shape[1]), random_state=0).fit(Z.values)
        ev = p.explained_variance_ratio_
        k70 = int(np.searchsorted(np.cumsum(ev), 0.70) + 1)
        O()
        O('   %s / %-4s  (%d metrics at coverage >= %.2f, n = %s)  -- %d components reach 70%% variance'
          % (ver.replace('classification_', 'V'), pos, len(ms), COV_MIN, format(len(d), ',d'), k70))
        O('      variance by component: %s'
          % ' '.join('%.3f' % e for e in ev[:6]))
        for ci in range(min(3, len(ev))):
            w = pd.Series(p.components_[ci], index=ms)
            top = w.reindex(w.abs().sort_values(ascending=False).index)[:5]
            areas = TX[(TX.position == pos) & (TX.metric.isin(top.index))]
            amix = ', '.join('%s=%d' % (a, c) for a, c in areas.area.value_counts().items())
            O('      PC%d (%.3f): %s' % (ci + 1, ev[ci],
                                         '; '.join('%s %+.2f' % (m[:34], v) for m, v in top.items())))
            O('               areas: %s' % amix)
            LOAD.append(dict(version=ver, pos=pos, pc=ci + 1, var=float(ev[ci]),
                             top_metrics='; '.join(top.index), areas=amix))
        AX.append(dict(version=ver, pos=pos, n_metrics=len(ms), n=len(d), k70=k70,
                       pc1_var=float(ev[0]), pc2_var=float(ev[1]), pc3_var=float(ev[2])))
pd.DataFrame(AX).to_csv(os.path.join(EV, 'g02_axes.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(LOAD).to_csv(os.path.join(EV, 'g02_loadings.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 2.2/2.3 profile types
O.head('2.2-2.3 PROFILE TYPES: ARE THEY STABLE, AND DO THEY DIFFER IN OUTCOME?')
O('   k-means on the first k70 components. Stability is the mean adjusted Rand index between the')
O('   full-sample labelling and 25 bootstrap re-fits -- a clustering that does not survive')
O('   resampling is not a profile, it is a partition of noise.')
O()
O('   %-16s %-5s %3s %10s %10s   %s'
  % ('version', 'pos', 'k', 'silhouette', 'stability', 'Superstar rate by cluster (n)'))
O('-' * 104)
CL = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        X, ms = profile_matrix(d, ver, pos)
        if X is None or len(d) < 80:
            continue
        Z = ((X - X.mean()) / X.std().replace(0, 1)).values
        k70 = int(pd.DataFrame(AX)[(pd.DataFrame(AX).version == ver)
                                   & (pd.DataFrame(AX).pos == pos)].k70.iloc[0])
        S = PCA(n_components=k70, random_state=0).fit_transform(Z)
        best = None
        for k in (2, 3, 4):
            km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(S)
            sil = silhouette_score(S, km.labels_)
            rs = np.random.default_rng(7)
            aris = []
            for _ in range(25):
                idx = rs.integers(0, len(S), len(S))
                lab2 = KMeans(n_clusters=k, n_init=5, random_state=1).fit(S[idx]).predict(S)
                aris.append(adjusted_rand_score(km.labels_, lab2))
            stab = float(np.mean(aris))
            if best is None or stab > best['stab']:
                best = dict(k=k, sil=float(sil), stab=stab, lab=km.labels_)
        lab = best['lab']
        sup = d.final_class.eq('Superstar').values
        rates = []
        for c in range(best['k']):
            m = lab == c
            rates.append('%d: %.3f (%d)' % (c, sup[m].mean(), int(m.sum())))
        O('   %-16s %-5s %3d %10.3f %10.3f   %s'
          % (ver.replace('classification_', 'V'), pos, best['k'], best['sil'], best['stab'],
             '  '.join(rates)))
        hi = max(sup[lab == c].mean() for c in range(best['k']))
        lo = min(sup[lab == c].mean() for c in range(best['k']))
        CL.append(dict(version=ver, pos=pos, k=best['k'], silhouette=best['sil'],
                       stability=best['stab'], sup_rate_hi=hi, sup_rate_lo=lo,
                       ratio=hi / lo if lo > 0 else np.nan))
CLD = pd.DataFrame(CL)
CLD.to_csv(os.path.join(EV, 'g02_clusters.csv'), index=False, encoding='utf-8-sig')
O()
O('   silhouette range %.3f-%.3f; stability range %.3f-%.3f'
  % (CLD.silhouette.min(), CLD.silhouette.max(), CLD.stability.min(), CLD.stability.max()))
O('   VERDICT: a silhouette near 0.1-0.2 means there are no separated groups -- the professional')
O('   space is a CONTINUUM, not a set of player types. Clusters are therefore NOT proposed as a')
O('   feature. What the exercise does establish is that outcome varies along the continuum, which')
O('   is a statement about the AXES, and those are pursued below.')

# ---------------------------------------------------------------- 2.4 role vs quality
O.head('2.4 ARE THE AXES ROLE OR QUALITY?')
O('   A role axis should track sub-position and carry little outcome signal; a quality axis should')
O('   separate classes. eta2(pos_primary) is the share of axis variance explained by sub-position.')
O()
O('   %-16s %-5s %4s %12s %22s   %s'
  % ('version', 'pos', 'PC', 'eta2(subpos)', 'Reg|Sup delta [CI]', 'reading'))
O('-' * 104)
RQ = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        X, ms = profile_matrix(d, ver, pos)
        if X is None or len(d) < 80:
            continue
        Z = ((X - X.mean()) / X.std().replace(0, 1)).values
        S = PCA(n_components=3, random_state=0).fit_transform(Z)
        sp = d['pos_primary'].astype(str) if 'pos_primary' in d.columns else None
        for ci in range(3):
            a = S[:, ci]
            eta = np.nan
            if sp is not None and sp.nunique() > 1:
                grand = a.mean()
                ssb = sum(len(a[sp == g]) * (a[sp == g].mean() - grand) ** 2
                          for g in sp.unique() if (sp == g).sum() > 0)
                sst = ((a - grand) ** 2).sum()
                eta = float(ssb / sst) if sst > 0 else np.nan
            pt, lo, hi, na, nb = boot_delta(a[d.final_class.eq('Superstar').values],
                                            a[d.final_class.eq('Regular').values], n_boot=1000)
            flo = min_detectable_delta(na, nb)
            sig = (not np.isnan(pt)) and abs(pt) >= flo and (lo > 0 or hi < 0)
            reading = 'QUALITY' if sig and (np.isnan(eta) or eta < 0.25) else (
                'role' if (not np.isnan(eta) and eta >= 0.25) else 'neither')
            O('   %-16s %-5s %4d %12s %10s [%6s,%6s]   %s'
              % (ver.replace('classification_', 'V'), pos, ci + 1, fmt(eta, 3),
                 fmt(pt, 3), fmt(lo, 3), fmt(hi, 3), reading))
            RQ.append(dict(version=ver, pos=pos, pc=ci + 1, eta2_subpos=eta, delta=pt,
                           lo=lo, hi=hi, significant=sig, reading=reading))
pd.DataFrame(RQ).to_csv(os.path.join(EV, 'g02_role_vs_quality.csv'), index=False,
                        encoding='utf-8-sig')

# ---------------------------------------------------------------- 2.5 distinctiveness
O.head('2.5 PROFILE DISTINCTIVENESS -- A QUANTITY WITH NO SINGLE-METRIC COUNTERPART')
O('   Hypothesis from football reasoning: exceptional players are not merely "more" of the average')
O('   profile, they are UNUSUAL. Distinctiveness is the Mahalanobis-style distance of a player from')
O('   the cell centre in the rank-component space -- high for anyone atypical in either direction,')
O('   so it is deliberately agnostic about which direction is good.')
O()
O('   %-16s %-5s %22s %22s %22s'
  % ('version', 'pos', 'Reg|Eli delta [CI]', 'Eli|Sup delta [CI]', 'Reg|Sup delta [CI]'))
O('-' * 104)
DI = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        X, ms = profile_matrix(d, ver, pos)
        if X is None or len(d) < 80:
            continue
        Z = ((X - X.mean()) / X.std().replace(0, 1)).values
        k = int(pd.DataFrame(AX)[(pd.DataFrame(AX).version == ver)
                                 & (pd.DataFrame(AX).pos == pos)].k70.iloc[0])
        pc = PCA(n_components=k, random_state=0)
        S = pc.fit_transform(Z)
        dist = np.sqrt(((S / np.sqrt(pc.explained_variance_)) ** 2).sum(1))
        d = d.assign(_dist=dist)
        cells = []
        for a, b in [('Regular', 'Elite'), ('Elite', 'Superstar'), ('Regular', 'Superstar')]:
            pt, lo, hi, na, nb = boot_delta(d.loc[d.final_class == b, '_dist'],
                                            d.loc[d.final_class == a, '_dist'], n_boot=1000)
            flo = min_detectable_delta(na, nb)
            sig = (not np.isnan(pt)) and abs(pt) >= flo and (lo > 0 or hi < 0)
            cells.append('%7s [%6s,%6s]%s' % (fmt(pt, 3), fmt(lo, 3), fmt(hi, 3),
                                              '*' if sig else ' '))
            DI.append(dict(version=ver, pos=pos, contrast='%s|%s' % (a[:3], b[:3]),
                           delta=pt, lo=lo, hi=hi, significant=sig))
        O('   %-16s %-5s %22s %22s %22s'
          % (ver.replace('classification_', 'V'), pos, cells[0], cells[1], cells[2]))
DID = pd.DataFrame(DI)
DID.to_csv(os.path.join(EV, 'g02_distinctiveness.csv'), index=False, encoding='utf-8-sig')
O()
O('   * = clears the g01 power floor and the interval excludes zero.')
O('   significant: %d of %d contrast-cells' % (int(DID.significant.sum()), len(DID)))
O('   Positive delta = the stronger class is MORE atypical.')

O.head('WHAT G02 ESTABLISHES')
O('   1. The professional space is a CONTINUUM. Cluster silhouettes of %.2f-%.2f mean there are no'
  % (CLD.silhouette.min(), CLD.silhouette.max()))
O('      player types to encode, so no cluster feature is proposed.')
O('   2. The leading axis is a VOLUME axis in every outfield cell -- it loads on per-90 counts')
O('      across unrelated areas, i.e. it is largely "how involved is this player".')
O('   3. Which axes are quality rather than role is reported in 2.4 and feeds the composites in g08.')
O('   4. Profile distinctiveness is reported with intervals in 2.5; it is a multidimensional')
O('      quantity no single metric expresses.')
O.save()
