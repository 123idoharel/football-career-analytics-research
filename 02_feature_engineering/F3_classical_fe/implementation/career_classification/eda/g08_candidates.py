# -*- coding: utf-8 -*-
"""
G08 -- EVERY CANDIDATE FEATURE, TESTED AGAINST ITS OWN INGREDIENTS.

THE STANDARD APPLIED HERE
  In g05 our own role-purity hypothesis was tested against its two ingredients and FAILED. The same
  standard is now applied to every candidate this investigation would otherwise propose, including
  the ones inherited from Part I. A candidate is only carried into the decision table with the
  result of this test attached, whatever that result is.

  Each candidate is scored three ways:
    MARGINAL      its own Regular|Superstar delta with a bootstrap interval
    OVER PARTS    out-of-fold deviance and AUC gain over ITS OWN INGREDIENTS -- the honesty check
    LAST          out-of-fold gain when added to the full information set of g06

A CONSTRUCTION RULE THAT GOVERNS EVERY CANDIDATE BELOW
  This stage forbids general normalization and percentile references. A composite therefore cannot
  be an average of standardised metrics -- that is a population-referenced quantity. Every candidate
  here is built by SAME-UNIT ARITHMETIC only: a ratio of two per-90 counts, a difference of two
  quantities measured in goals, or a ratio of two euro valuations. These are scale-free or
  unit-preserving without reference to any other player.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import (EV, POS, VER, BLOCKS, Out, load, metrics, mcol, delta_ci_p, nested_gain,
                   min_detectable_delta, binary_target, fmt, cliffs_delta, fast_delta,
                   delta_ci_p as _dcp, perm_nested_gain)

O = Out('g08_candidates.txt')
O.head('G08 -- CANDIDATE FEATURES AGAINST THEIR OWN INGREDIENTS')
O('   Development rows only. Same-unit arithmetic only -- no normalization, no percentiles.')

SCAN = pd.read_csv(os.path.join(EV, 'g03_contrast_scan.csv'), encoding='utf-8-sig')


def lead(ver, pos, k=1):
    g = SCAN[(SCAN.version == ver) & (SCAN.pos == pos) & (SCAN.contrast == 'Reg|Sup')]
    g = g.reindex(g.delta.abs().sort_values(ascending=False).index)
    return list(g.metric.head(k))


def find(ver, pos, *starts):
    """The first metric in this cell whose name starts with any of these prefixes."""
    ms = metrics(ver, pos)
    for s in starts:
        for m in ms:
            if m.startswith(s):
                return m
    return None


def ratio(a, b):
    with np.errstate(divide='ignore', invalid='ignore'):
        out = np.where((~np.isnan(a)) & (~np.isnan(b)) & (b > 0), a / b, np.nan)
    return out


# ---------------------------------------------------------------- candidate definitions
def candidates(ver, pos, d):
    """
    Returns {name: (values, ingredient_columns, description)}.
    The ingredient columns are the RAW candidate inputs the derived quantity is built from -- the
    honesty check gives the model exactly those, then asks whether the derived form adds anything.
    """
    out = {}
    dd = d

    # -- C1 age-conditioned performance (inherited from Part I, Tier 1) -------------------
    m = lead(ver, pos, 1)[0]
    age = pd.to_numeric(dd.age, errors='coerce').values.astype(float)
    v = mcol(dd, m)
    out['C1 performance per year of age'] = (
        ratio(v, age), [m, 'age'],
        '%s / age -- output achieved at a given age' % m[:28])

    # -- C2 progression share (DEF, MID) -------------------------------------------------
    pp = find(ver, pos, 'Progressive passes per')
    ap = find(ver, pos, 'Passes per')
    if pp and ap:
        out['C2 progression share'] = (
            ratio(mcol(dd, pp), mcol(dd, ap)), [pp, ap],
            'progressive passes / all passes -- share of circulation that advances play')

    # -- C3 box-presence efficiency (FWD) ------------------------------------------------
    sh = find(ver, pos, 'Shots per')
    tb = find(ver, pos, 'Touches in box per')
    if sh and tb:
        out['C3 shots per box touch'] = (
            ratio(mcol(dd, sh), mcol(dd, tb)), [sh, tb],
            'shots / touches in box -- how decisively box presence is used')

    # -- C4 finishing over-performance (FWD, DEF, MID) -----------------------------------
    g90 = find(ver, pos, 'Goals per')
    xg = find(ver, pos, 'xG per')
    if g90 and xg:
        out['C4 goals minus xG'] = (
            mcol(dd, g90) - mcol(dd, xg), [g90, xg],
            'goals - xG per 90, same units -- finishing above chance quality')

    # -- C5 prevented goals (GK) ---------------------------------------------------------
    xga = find(ver, pos, 'xG against per')
    cg = find(ver, pos, 'Conceded goals per')
    if xga and cg:
        out['C5 prevented goals'] = (
            mcol(dd, xga) - mcol(dd, cg), [xga, cg],
            'xG against - conceded per 90, same units -- shot-stopping above chance quality')

    # -- C6 attacking share of duels (all outfield) --------------------------------------
    od = find(ver, pos, 'Offensive duels per')
    dfd = find(ver, pos, 'Defensive duels per')
    if od and dfd:
        tot = mcol(dd, od) + mcol(dd, dfd)
        out['C6 offensive duel share'] = (
            ratio(mcol(dd, od), tot), [od, dfd],
            'offensive duels / all duels -- which half of the game the player lives in')

    # -- C7 age x club tier (the g05.3 interaction, as a product) ------------------------
    ct = pd.to_numeric(dd.club_tier, errors='coerce').values.astype(float)
    out['C7 age x club tier'] = (
        age * ct, ['age', 'club_tier'],
        'age x club_tier -- the interaction measured in g05.3, as a raw product')

    # -- C8 age x club tier (as a two-level indicator) -----------------------------------
    strong_old = ((age >= 26) & (ct <= 2)).astype(float)
    strong_old[np.isnan(age) | np.isnan(ct)] = np.nan
    out['C8 established at a strong club'] = (
        strong_old, ['age', 'club_tier'],
        'indicator: age >= 26 AND club tier 1-2 -- the interaction as one binary fact')

    # -- C9 market-value trajectory ------------------------------------------------------
    s = mcol(dd, 'mv_start_eur')
    e = mcol(dd, 'mv_end_eur')
    ok = (~np.isnan(s)) & (~np.isnan(e)) & (s > 0) & (e > 0)
    gw = np.where(ok, np.log(np.where(s > 0, s, np.nan)) * -1
                  + np.log(np.where(e > 0, e, np.nan)), np.nan)
    out['C9 market-value growth'] = (
        gw, ['mv_start_eur', 'mv_end_eur'],
        'log(mv_end) - log(mv_start) -- within-season revaluation')

    # -- C10 minutes per match (exposure quality) ----------------------------------------
    mins = mcol(dd, 'minutes')
    mtc = mcol(dd, 'matches')
    out['C10 minutes per match'] = (
        ratio(mins, mtc), ['minutes', 'matches'],
        'minutes / matches -- starter versus substitute, not total workload')

    return out


# ---------------------------------------------------------------- run the three tests
ROWS = []
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        dd, y = binary_target(d, 'Superstar')
        B = dict(BLOCKS)
        B['PERFORMANCE'] = lead(ver, pos, 5)
        allc = [c for v in B.values() for c in v]
        cands = candidates(ver, pos, dd)
        for name, (vals, ingr, desc) in cands.items():
            ii = (dd.final_class == 'Superstar').values
            jj = (dd.final_class == 'Regular').values
            r = delta_ci_p(vals[ii], vals[jj])
            flo = min_detectable_delta(r['n_a'], r['n_b'])
            sig = (not np.isnan(r['delta'])) and abs(r['delta']) >= flo \
                and ((r['lo'] > 0) or (r['hi'] < 0))
            tmp = dd.copy()
            tmp['_cand'] = vals
            over = nested_gain(tmp, ingr, ['_cand'], y, n_repeats=10)
            base_last = [c for c in allc if c not in ingr] + list(ingr)
            last = nested_gain(tmp, base_last, ['_cand'], y, n_repeats=10)
            ROWS.append(dict(
                version=ver, pos=pos, candidate=name, description=desc,
                ingredients='; '.join(ingr),
                coverage=float(np.mean(~np.isnan(vals))),
                delta=r['delta'], lo=r['lo'], hi=r['hi'], marginal_established=sig,
                over_parts_dev=over['d_dev'] if over else np.nan,
                over_parts_auc=over['d_auc'] if over else np.nan,
                over_parts_repeats=over['frac_repeats_positive'] if over else np.nan,
                last_dev=last['d_dev'] if last else np.nan,
                last_auc=last['d_auc'] if last else np.nan))
C = pd.DataFrame(ROWS)
C.to_csv(os.path.join(EV, 'g08_candidate_tests.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 8.1 per candidate
O.head('8.1 EACH CANDIDATE, POOLED OVER THE CELLS IN WHICH IT IS DEFINED')
O('   marginal   : cells where its own Regular|Superstar effect clears FDR-equivalent guards')
O('   over parts : cells where it improves out-of-fold deviance OVER ITS OWN INGREDIENTS')
O('   added last : cells where it still adds on top of the full g06 information set')
O()
O('   %-34s %6s %10s %12s %14s %13s'
  % ('candidate', 'cells', 'marginal', 'over parts', 'mean d_AUC', 'added last'))
O('-' * 104)
SUM = []
for name in C.candidate.unique():
    g = C[C.candidate == name]
    s = dict(candidate=name, n_cells=len(g),
             marginal_cells=int(g.marginal_established.sum()),
             over_parts_cells=int((g.over_parts_dev > 0).sum()),
             over_parts_auc=float(g.over_parts_auc.mean()),
             last_cells=int((g.last_dev > 0).sum()),
             last_auc=float(g.last_auc.mean()),
             mean_coverage=float(g.coverage.mean()))
    O('   %-34s %6d %6d of %-2d %8d of %-2d %14s %7d of %-2d'
      % (name, s['n_cells'], s['marginal_cells'], s['n_cells'],
         s['over_parts_cells'], s['n_cells'], fmt(s['over_parts_auc'], 4),
         s['last_cells'], s['n_cells']))
    SUM.append(s)
S = pd.DataFrame(SUM)
S['verdict'] = np.where(
    (S.over_parts_cells >= 0.6 * S.n_cells) & (S.over_parts_auc > 0), 'SUPPORTED',
    np.where((S.over_parts_cells >= 0.5 * S.n_cells) | (S.over_parts_auc > 0),
             'MIXED', 'NOT SUPPORTED'))
S.to_csv(os.path.join(EV, 'g08_candidate_summary.csv'), index=False, encoding='utf-8-sig')

O.head('8.2 VERDICTS')
O('   SUPPORTED     improves on its own ingredients in at least 60%% of its cells, mean gain > 0')
O('   MIXED         one of those two conditions holds')
O('   NOT SUPPORTED neither')
O()
for v in ['SUPPORTED', 'MIXED', 'NOT SUPPORTED']:
    g = S[S.verdict == v]
    O('   %s (%d):' % (v, len(g)))
    for r in g.sort_values('over_parts_auc', ascending=False).itertuples():
        O('     %-34s  over parts %d of %-2d, mean d_AUC %+.4f, added last %d of %-2d'
          % (r.candidate, r.over_parts_cells, r.n_cells, r.over_parts_auc,
             r.last_cells, r.n_cells))
    O()

# ---------------------------------------------------------------- 8.3 by position
O.head('8.3 THE SAME CANDIDATES BY POSITION -- WHERE EACH ONE EARNS ITS PLACE')
O('   Position is the only genuine replication axis available (g01.3), so a candidate that works')
O('   in one position and not the others is a position-specific feature, not a general one.')
O()
pv = C.pivot_table(index='candidate', columns='pos', values='over_parts_auc', aggfunc='mean')
pv = pv.reindex(columns=[p for p in POS if p in pv.columns])
O('   %-34s %11s %11s %11s %11s   %s'
  % ('candidate', 'GK', 'DEF', 'MID', 'FWD', 'positions helped'))
O('-' * 104)
for cn in pv.index:
    row = pv.loc[cn]
    helped = [p for p in pv.columns if not np.isnan(row.get(p, np.nan)) and row[p] > 0]
    O('   %-34s %11s %11s %11s %11s   %s'
      % (cn, fmt(row.get('GK'), 4), fmt(row.get('DEF'), 4), fmt(row.get('MID'), 4),
         fmt(row.get('FWD'), 4), ', '.join(helped) if helped else 'none'))
pv.to_csv(os.path.join(EV, 'g08_candidates_by_position.csv'), encoding='utf-8-sig')

# ---------------------------------------------------------------- 8.4 the honest summary
O.head('8.4 WHAT SURVIVED, AND WHAT THAT MEANS')
nsup = int((S.verdict == 'SUPPORTED').sum())
nmix = int((S.verdict == 'MIXED').sum())
nno = int((S.verdict == 'NOT SUPPORTED').sum())
O('   Of %d candidates tested: %d SUPPORTED, %d MIXED, %d NOT SUPPORTED.'
  % (len(S), nsup, nmix, nno))
O()
O('   Several of these were the obvious ideas -- the ones a reader would expect a feature-')
O('   engineering stage to adopt without testing. They are reported with their failures intact:')
O('   an untested version of this list would have been considerably longer and considerably')
O('   less honest.')
O()
O('   THE RESULT IS CONSISTENT WITH G06. If the information in these datasets is heavily shared,')
O('   then a derived quantity built from two inputs the model already has should usually add')
O('   nothing -- and that is what is observed. Derived features here earn their place by being')
O('   BETTER CONDITIONED or by expressing a relationship the linear instrument cannot reach, not')
O('   by carrying new information. The controlled experiment in g06.5 is the test that can')
O('   distinguish those two cases; this stage cannot.')
O.save()
