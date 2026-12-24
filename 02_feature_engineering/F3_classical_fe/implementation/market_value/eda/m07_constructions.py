# -*- coding: utf-8 -*-
"""
m07 -- every proposed construction, measured against its own components on their common rows.

The instrument is the one the career-classification construction stage settled on, because it is
the one that survived review there:

    gain     = |rho(candidate, y)| - max over components |rho(component, y)|,
               every quantity measured on the SAME rows -- the intersection of the candidate's
               and its components' valid rows
    novelty  = 1 - max over components |Pearson r(candidate, component)|
    discord  = (1 - Kendall tau_b)/2 against the dominant component: the share of player pairs
               the two order differently.  NOT (1 - rho)/2 -- that identity belongs to Kendall's
               tau, and using Spearman there was an error the classification study had to correct

A construction stage does not reject on effect size.  A candidate is marked down here only for
arithmetic redundancy with its own components, undefinability, or coverage -- never for a small
gain.  The gain is reported with a paired bootstrap interval so that the reader can see how little
of it is distinguishable from zero.

Development rows only.  Nothing is written into any dataset.

    python -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from scipy import stats

import _cand as C
import _mv as M

L = M.Log('_m07.log')
L.head('m07  --  THE PROPOSED CONSTRUCTIONS')

RNG = np.random.default_rng(20261222)


def common_rows(d, cand, pos, h):
    """Intersection of the candidate's valid rows, its components' valid rows and the target."""
    v = C.build(d, pos, cand)
    m = v.notna() & M.target_mask(d, h)
    for c in cand['comp']:
        m &= M.valid(d, c)
    return m, v


def paired_gain_ci(xc, comps, y, draws=300, seed=20261222):
    """Percentile interval for the gain itself, resampling rows once per draw."""
    n = len(y)
    if n < 200:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(draws):
        idx = rng.integers(0, n, n)
        a = abs(M.spearman(xc[idx], y[idx]))
        b = max([abs(M.spearman(cv[idx], y[idx])) for cv in comps] + [0.0])
        if np.isfinite(a) and np.isfinite(b):
            vals.append(a - b)
    if len(vals) < draws // 3:
        return (np.nan, np.nan)
    return (float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975)))


# ---------------------------------------------------------------------------------------------
L.sec('1  APPLICABILITY, COMPUTED FROM EACH CELL VOCABULARY')
# ---------------------------------------------------------------------------------------------
app = []
for c in C.CANDIDATES:
    row = dict(id=c['id'], name=c['name'], family=c['family'], needs_ref=c['needs_ref'],
               components=' + '.join(c['comp']))
    for pos in M.POS:
        row[pos] = C.applicable(c, pos)
    app.append(row)
AP = pd.DataFrame(app)
M.out('m07_applicability.csv', AP)
L(AP[['id', 'name', 'family', 'needs_ref', 'GK', 'DEF', 'MID', 'FWD']].to_string(index=False))
L('')
L('  %d candidates · %d (candidate x position) cells applicable'
  % (len(AP), int(AP[M.POS].sum().sum())))

# ---------------------------------------------------------------------------------------------
L.sec('2  THE MEASUREMENT')
# ---------------------------------------------------------------------------------------------
rows = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for c in C.CANDIDATES:
        if not C.applicable(c, pos):
            continue
        for h in M.HORIZONS:
            m, v = common_rows(d, c, pos, h)
            n = int(m.sum())
            r = dict(pos=pos, id=c['id'], name=c['name'], family=c['family'],
                     needs_ref=c['needs_ref'], horizon=h, n_common=n,
                     coverage=round(float((v.notna() & M.target_mask(d, h)).sum()
                                          / max(int(M.target_mask(d, h).sum()), 1)), 4))
            if n < 200:
                r['note'] = 'too few common rows'
                rows.append(r)
                continue
            y = d.loc[m, 'y_%d' % h].to_numpy(float)
            xc = v[m].to_numpy(float)
            comps, cnames = [], []
            for cn in c['comp']:
                cv = pd.to_numeric(d.loc[m, cn], errors='coerce').to_numpy(float)
                if np.isfinite(cv).sum() == n and np.nanstd(cv) > 0:
                    comps.append(cv)
                    cnames.append(cn)
            ok = np.isfinite(xc) & np.isfinite(y)
            if ok.sum() < 200 or not comps:
                r['note'] = 'undefined on common rows'
                rows.append(r)
                continue
            r['rho'] = M.spearman(xc[ok], y[ok])
            r['dcor'] = M.dcor(xc[ok], y[ok], cap=2000)
            r['curvature'] = M.curvature(xc[ok], y[ok])
            comp_rhos = [abs(M.spearman(cv[ok], y[ok])) for cv in comps]
            best = int(np.nanargmax(comp_rhos))
            r['best_component'] = cnames[best]
            r['rho_best_component'] = comp_rhos[best]
            r['gain'] = abs(r['rho']) - comp_rhos[best]
            lo, hi = paired_gain_ci(xc[ok], [cv[ok] for cv in comps], y[ok])
            r['gain_lo'], r['gain_hi'] = lo, hi
            r['gain_excludes_zero_above'] = bool(np.isfinite(lo) and lo > 0)
            r['gain_below_zero'] = bool(np.isfinite(hi) and hi < 0)
            #  novelty and duplication against the components
            nov = []
            for cv in comps:
                nov.append(abs(M.pearson(xc[ok], cv[ok])))
            r['novelty'] = 1.0 - float(np.nanmax(nov)) if nov else np.nan
            dom = comps[int(np.nanargmax(nov))] if nov else None
            if dom is not None and len(xc[ok]) > 50:
                sample = ok.nonzero()[0]
                if len(sample) > 6000:
                    sample = RNG.choice(sample, 6000, replace=False)
                tau = stats.kendalltau(xc[sample], dom[sample]).statistic
                r['discordant_share'] = float((1.0 - tau) / 2.0) if np.isfinite(tau) else np.nan
                r['most_similar_component'] = cnames[int(np.nanargmax(nov))]
            rows.append(r)
R = pd.DataFrame(rows)
M.out('m07_constructions.csv', R)
L('  %d (candidate x position x horizon) cells scored; %d with enough common rows.'
  % (len(R), int(R.n_common.ge(200).sum())))

# ---------------------------------------------------------------------------------------------
L.sec('3  RESULTS AT +1y')
# ---------------------------------------------------------------------------------------------
S = R[(R.horizon == 1) & R.rho.notna()].copy()
S['abs_rho'] = S.rho.abs()
for pos in M.POS:
    s = S[S.pos == pos].sort_values('abs_rho', ascending=False)
    if not len(s):
        continue
    L('  %s' % pos)
    L('    %-5s %-40s %7s %7s %8s %8s %8s %7s' %
      ('id', 'candidate', '|rho|', 'best c', 'gain', 'gain_lo', 'gain_hi', 'novelty'))
    for _, r in s.iterrows():
        L('    %-5s %-40s %+7.3f %7.3f %+8.3f %8s %8s %7.3f' %
          (r['id'], r['name'][:40], r['rho'], r['rho_best_component'], r['gain'],
           '%+.3f' % r['gain_lo'] if pd.notna(r['gain_lo']) else '   .  ',
           '%+.3f' % r['gain_hi'] if pd.notna(r['gain_hi']) else '   .  ',
           r['novelty'] if pd.notna(r['novelty']) else np.nan))
    L('')

# ---------------------------------------------------------------------------------------------
L.sec('4  HOW MUCH OF THE GAIN IS DISTINGUISHABLE FROM ZERO?')
# ---------------------------------------------------------------------------------------------
G = R[R.gain.notna()]
L('  Across %d candidate-cells with an interval:' % int(G.gain_lo.notna().sum()))
L('    interval entirely above zero : %d' % int(G.gain_excludes_zero_above.sum()))
L('    interval entirely below zero : %d' % int(G.gain_below_zero.sum()))
L('    interval straddling zero     : %d' % int((~G.gain_excludes_zero_above
                                                 & ~G.gain_below_zero
                                                 & G.gain_lo.notna()).sum()))
L('    median interval width        : %.4f' % float((G.gain_hi - G.gain_lo).median()))
L('')
L('  The candidates whose gain excludes zero from above, in any cell:')
for _, r in G[G.gain_excludes_zero_above].sort_values('gain', ascending=False).iterrows():
    L('    %-4s +%dy  %-5s %-38s gain %+.4f  [%+.4f, %+.4f]'
      % (r['pos'], r['horizon'], r['id'], r['name'][:38], r['gain'], r['gain_lo'], r['gain_hi']))

# ---------------------------------------------------------------------------------------------
L.sec('5  THE DUPLICATION TEST')
# ---------------------------------------------------------------------------------------------
L('  Share of player pairs a candidate orders differently from its most similar component.')
L('  A construction that reorders almost nobody is that component under another name.')
L('')
DU = R[(R.horizon == 1) & R.discordant_share.notna()].sort_values('discordant_share')
for _, r in DU.iterrows():
    flag = '   <-- near-duplicate' if r['discordant_share'] < 0.08 else ''
    L('    %-4s %-5s %-36s vs %-30s %.4f%s'
      % (r['pos'], r['id'], r['name'][:36], r['most_similar_component'][:30],
         r['discordant_share'], flag))
L('')
L('  %d of %d candidate-cells reorder fewer than 8%% of pairs against a component.'
  % (int((DU.discordant_share < 0.08).sum()), len(DU)))

# ---------------------------------------------------------------------------------------------
L.sec('6  THE PRODUCT DEFECT, RE-MEASURED FOR THIS OBJECTIVE')
# ---------------------------------------------------------------------------------------------
L('  A raw product is dominated by whichever factor varies more in relative terms. The')
L('  classification study found this in 32 of 32 cells. Re-measured on the product candidates')
L('  proposed here, as the coefficient of variation of each factor and the product\'s rank')
L('  correlation with each.')
L('')
prod = []
for pos in M.POS:
    d = M.load(pos, 'single')
    for cid in ['D6', 'D7', 'E3', 'E4']:
        c = C.BY_ID[cid]
        if not C.applicable(c, pos):
            continue
        m, v = common_rows(d, c, pos, 1)
        if m.sum() < 200:
            continue
        xc = v[m].to_numpy(float)
        r = dict(pos=pos, id=cid, name=c['name'], n=int(m.sum()))
        for i, cn in enumerate(c['comp'][:2]):
            cv = pd.to_numeric(d.loc[m, cn], errors='coerce').to_numpy(float)
            mu = np.nanmean(np.abs(cv))
            r['factor_%d' % (i + 1)] = cn
            r['cv_%d' % (i + 1)] = float(np.nanstd(cv) / mu) if mu > 0 else np.nan
            r['rho_product_factor_%d' % (i + 1)] = M.spearman(xc, cv)
        prod.append(r)
P = pd.DataFrame(prod)
M.out('m07_products.csv', P)
L(P.round(4).to_string(index=False))
L('')
dominated = 0
for _, r in P.iterrows():
    if pd.notna(r.get('cv_1')) and pd.notna(r.get('cv_2')):
        more = 1 if r['cv_1'] > r['cv_2'] else 2
        rho_more = r['rho_product_factor_%d' % more]
        rho_less = r['rho_product_factor_%d' % (3 - more)]
        if abs(rho_more) > abs(rho_less):
            dominated += 1
L('  The product tracks the MORE variable factor more closely in %d of %d cells.'
  % (dominated, len(P)))

# ---------------------------------------------------------------------------------------------
L.sec('7  POPULATION-DEPENDENT CANDIDATES')
# ---------------------------------------------------------------------------------------------
L('  Six candidates need a reference table (a median per stratum). Every one is computed here')
L('  from DEVELOPMENT rows only. If any is approved, the reference becomes part of the fitted')
L('  specification and must be re-estimated inside each cross-validation fold -- exactly as the')
L('  categorical pooling map is in the approved selection procedure.')
L('')
for c in C.CANDIDATES:
    if not c['needs_ref']:
        continue
    s = R[(R.id == c['id']) & (R.horizon == 1) & R.rho.notna()]
    L('    %-4s %-40s strata reference: %s' % (c['id'], c['name'][:40],
                                               ' + '.join(c['comp'])))
    for _, r in s.iterrows():
        L('           %-4s |rho| %.4f  gain %+.4f  coverage %.4f'
          % (r['pos'], abs(r['rho']), r['gain'], r['coverage']))

L('')
L('=' * 104)
L('   m07 complete')
L('=' * 104)
L.save()
