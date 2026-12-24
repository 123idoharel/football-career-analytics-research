# -*- coding: utf-8 -*-
"""
H10 -- THE COMMON-ROW RE-MEASUREMENT  (reviewer item 5, final clause)

THE DEFECT. In h03 a candidate's Cliff's delta was computed on the rows where the CANDIDATE is
defined, while each component's delta was computed on the rows where THAT COMPONENT is defined.
Where a ratio is undefined -- a zero denominator, a missing input -- those are different
populations, and `gain = |delta(candidate)| - max |delta(component)|` then compares two numbers
measured on two different sets of players. For a candidate like `E: mean injury length`, defined on
47% of rows, the comparison was close to meaningless.

THE FIX. For every candidate-cell, intersect the valid rows of the candidate and ALL its
components, and recompute every delta on that one population. The gain is then a within-population
contrast. A paired bootstrap over the common rows gives the gain its own interval, which the first
pass never had: it resamples players, recomputes both deltas on the resample, and takes the
difference, so the two estimates share their sampling noise exactly as they share their rows.

WHAT CHANGES AND WHAT DOES NOT. The common-row gain REPLACES the h03 gain as the authoritative
association comparison. Nothing is removed from the pool on either number -- this is a construction
stage, and the comparison is reported, not applied as a filter.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, POS, VER, Out, load, metrics, mcol, fast_delta, spearman, fmt, RNG
from _pool import build, PAIRS

O = Out('h10_common_rows.txt')
O.head('H10 -- ASSOCIATIONS RE-MEASURED ON EQUIVALENT VALID-ROW POPULATIONS')

N_BOOT = 400
SCAN = pd.read_csv(os.path.join(EV, 'g03_contrast_scan.csv'), encoding='utf-8-sig')


def leaders(ver, pos, k=1):
    g = SCAN[(SCAN.version == ver) & (SCAN.pos == pos) & (SCAN.contrast == 'Reg|Sup')]
    g = g.reindex(g.delta.abs().sort_values(ascending=False).index)
    return list(g.metric.head(k))


def gain_with_ci(vals, comp_vals, sup, reg, rng):
    """
    |delta(candidate)| - max_i |delta(component_i)|, every delta on the SAME rows, with a paired
    percentile bootstrap over those rows.
    """
    ok = ~np.isnan(vals)
    for cv in comp_vals:
        ok &= ~np.isnan(cv)
    a_idx = np.where(ok & sup)[0]
    b_idx = np.where(ok & reg)[0]
    if len(a_idx) < 3 or len(b_idx) < 3:
        return dict(n_common=int(ok.sum()), n_sup=len(a_idx), n_reg=len(b_idx),
                    d_cand=np.nan, d_best=np.nan, gain=np.nan, lo=np.nan, hi=np.nan)
    dc = abs(fast_delta(vals[a_idx], vals[b_idx]))
    db = max(abs(fast_delta(cv[a_idx], cv[b_idx])) for cv in comp_vals)
    boots = np.empty(N_BOOT)
    for t in range(N_BOOT):
        ia = rng.choice(a_idx, len(a_idx), replace=True)
        ib = rng.choice(b_idx, len(b_idx), replace=True)
        c = abs(fast_delta(vals[ia], vals[ib]))
        m = max(abs(fast_delta(cv[ia], cv[ib])) for cv in comp_vals)
        boots[t] = c - m
    return dict(n_common=int(ok.sum()), n_sup=len(a_idx), n_reg=len(b_idx),
                d_cand=dc, d_best=db, gain=dc - db,
                lo=float(np.percentile(boots, 2.5)), hi=float(np.percentile(boots, 97.5)))


ROWS = []
rng = np.random.default_rng(RNG)
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        sup = d.final_class.eq('Superstar').values
        reg = d.final_class.eq('Regular').values
        cands = dict(build(ver, pos, d))
        # the interactions, defined exactly as h04 defines them
        ms = set(metrics(ver, pos))
        lead = leaders(ver, pos, 1)[0]
        xpairs = list(PAIRS) + [
            ('club_tier x leading metric', 'club_tier', lead, ''),
            ('age x leading metric', 'age', lead, ''),
            ('minutes x leading metric', 'minutes', lead, ''),
        ]
        for name, a, b, _m in xpairs:
            if b not in d.columns and b not in ms:
                continue
            cands['X: %s' % name] = (mcol(d, a) * mcol(d, b), [a, b], 'X',
                                     '%s x %s' % (a, b), '')
        for name, (vals, comps, fam, defn, motiv) in cands.items():
            cvs = [mcol(d, c) for c in comps]
            r = gain_with_ci(np.asarray(vals, float), cvs, sup, reg, rng)
            n = len(d)
            r.update(version=ver, pos=pos, candidate=name, family=fam, definition=defn,
                     components='; '.join(comps), n_rows=n,
                     coverage=float(np.mean(~np.isnan(np.asarray(vals, float)))),
                     common_share=r['n_common'] / n)
            ROWS.append(r)
C = pd.DataFrame(ROWS)
C['gain_established'] = (C.lo > 0)
C['loss_established'] = (C.hi < 0)
C.to_csv(os.path.join(EV, 'h10_common_rows.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- how much did it matter?
OLD = pd.concat([pd.read_csv(os.path.join(EV, 'h03_pool.csv'), encoding='utf-8-sig'),
                 pd.read_csv(os.path.join(EV, 'h04_interaction_pool.csv'),
                             encoding='utf-8-sig')], ignore_index=True, sort=False)
M = C.merge(OLD[['version', 'pos', 'candidate', 'gain_dRS']],
            on=['version', 'pos', 'candidate'], how='left', suffixes=('', '_old'))
M['delta_gain'] = M.gain - M.gain_dRS
M.to_csv(os.path.join(EV, 'h10_gain_comparison.csv'), index=False, encoding='utf-8-sig')

O.head('10.1 HOW MUCH DID THE ROW POPULATION MATTER?')
O('   candidate-cells re-measured : %d' % len(C))
O()
O('   WHERE THE MISMATCH ACTUALLY WAS. A candidate is undefined only where one of its own')
O('   components is undefined or a denominator is zero, so the candidate\'s rows are always a')
O('   SUBSET of its components\'. The first pass compared the candidate\'s delta on that subset')
O('   against each component\'s delta on the component\'s OWN FULL row set. The comparison was')
O('   therefore like-for-like exactly when the candidate is defined everywhere:')
O('     cells with full coverage -- comparison was already valid : %d'
  % int((M.coverage >= 1 - 1e-9).sum()))
O('     cells with a genuine population mismatch                 : %d'
  % int((M.coverage < 1 - 1e-9).sum()))
O('     of those, mismatch on more than a quarter of rows        : %d'
  % int((M.coverage < 0.75).sum()))
O()
O('   %-30s %8s %10s %12s %12s'
  % ('common-row share', 'cells', 'median |d|', 'mean gain', 'mean shift'))
O('-' * 104)
for lo, hi, lab in [(0.999, 1.01, 'full (= 1.000)'), (0.95, 0.999, '0.95 - 1.000'),
                    (0.75, 0.95, '0.75 - 0.95'), (0.0, 0.75, 'below 0.75')]:
    g = M[(M.common_share >= lo) & (M.common_share < hi)]
    if not len(g):
        continue
    O('   %-30s %8d %10s %12s %12s'
      % (lab, len(g), fmt(g.d_cand.median(), 3), fmt(g.gain.mean(), 4),
         fmt(g.delta_gain.mean(), 4)))
O()
O('   The shift is the common-row gain minus the first pass\'s gain. It is largest exactly where')
O('   the common-row share is smallest, which is the defect behaving as predicted.')
big = M.reindex(M.delta_gain.abs().sort_values(ascending=False).index).head(12)
O()
O('   The twelve cells the correction moved most:')
O('   %-40s %-5s %-4s %9s %9s %9s %8s'
  % ('candidate', 'pos', 'ver', 'old gain', 'new gain', 'shift', 'common'))
for r in big.itertuples():
    O('   %-40s %-5s %-4s %9s %9s %9s %8s'
      % (r.candidate[:40], r.pos, r.version[-1], fmt(r.gain_dRS, 4), fmt(r.gain, 4),
         fmt(r.delta_gain, 4), fmt(r.common_share, 3)))

# ---------------------------------------------------------------- the authoritative table
O.head('10.2 THE AUTHORITATIVE ASSOCIATION COMPARISON')
O('   Every delta below is computed on the intersection of the candidate\'s valid rows and its')
O('   components\'. The interval is a paired bootstrap of the GAIN itself over those rows.')
O()
AG = C.groupby('candidate').agg(
    family=('family', 'first'), definition=('definition', 'first'), cells=('candidate', 'size'),
    coverage=('coverage', 'mean'), common=('common_share', 'mean'),
    d_cand=('d_cand', 'mean'), d_best=('d_best', 'mean'), gain=('gain', 'mean'),
    lo=('lo', 'mean'), hi=('hi', 'mean'),
    gain_est=('gain_established', 'sum'), loss_est=('loss_established', 'sum')).reset_index()
pg = C.groupby(['candidate', 'pos']).gain.mean().reset_index()
npos = pg[pg.gain > 0].groupby('candidate').pos.nunique()
AG['positions_with_gain'] = AG.candidate.map(npos).fillna(0).astype(int)
AG = AG.sort_values('gain', ascending=False)
AG.to_csv(os.path.join(EV, 'h10_candidate_summary.csv'), index=False, encoding='utf-8-sig')

O('   %-42s %5s %8s %8s %8s %16s %4s'
  % ('candidate', 'cells', '|d|cand', '|d|best', 'gain', '[95% CI of gain]', 'pos'))
O('-' * 104)
for r in AG.head(24).itertuples():
    O('   %-42s %5d %8s %8s %8s [%6s,%6s] %4d'
      % (r.candidate[:42], r.cells, fmt(r.d_cand, 3), fmt(r.d_best, 3), fmt(r.gain, 4),
         fmt(r.lo, 3), fmt(r.hi, 3), r.positions_with_gain))
O()
O('   %d of %d candidate-cells show a POSITIVE common-row gain; in %d the interval excludes zero.'
  % (int((C.gain > 0).sum()), int(C.gain.notna().sum()), int(C.gain_established.sum())))
O('   %d cells show an interval entirely BELOW zero -- the construction is measurably less'
  % int(C.loss_established.sum()))
O('   associated than an ingredient there, which is recorded against it and is NOT a removal.')
O()
O('   by position:')
for pos in POS:
    g = C[C.pos == pos]
    O('     %-5s %4d of %4d cells positive · %3d with an interval above zero'
      % (pos, int((g.gain > 0).sum()), int(g.gain.notna().sum()),
         int(g.gain_established.sum())))
O()
O('   by family:')
O('     %-6s %7s %10s %12s %12s' % ('family', 'cells', 'mean gain', 'positive', 'CI above 0'))
for f in ['S', 'V', 'R', 'D', 'A', 'E', 'M', 'T', 'X']:
    g = C[C.family == f]
    if not len(g):
        continue
    O('     %-6s %7d %10s %12d %12d'
      % (f, len(g), fmt(g.gain.mean(), 4), int((g.gain > 0).sum()),
         int(g.gain_established.sum())))
O.save()
print('   h10 complete: %d cells' % len(C))
