# -*- coding: utf-8 -*-
"""
_hsigned -- the SIGNED evidence table for every proposed professional-development construction.

Round six asked for the actual empirical relationship behind each construction rather than an
absolute correlation, a count of cells over a floor, or the association of the source metric's
CURRENT LEVEL.  All three of those were what the earlier rounds reported.  This module assembles,
for every (position, group, metric, operator) the proposal contains:

    the signed Spearman at each of the three horizons,
    the signed partial Spearman after age and log market value at each horizon,
    whether the sign is the same at all three,
    each association against ITS OWN measured permutation floor, as a ratio,

reading `m27_hist_candidates.csv` for everything measured in round four and
`m33_def_group_a.csv` for the six defender direct-output metrics measured in round five.  Nothing
is re-measured: both files already carry signed `rho`, signed `partial_age_value`, `floor` and
`floor_partial` per cell.

The decision rule the document applies is defined here, in one place, so the verifier can re-apply
it:

    RETAIN   when the signed partial has ONE sign at all three horizons, AND |partial| exceeds
             its own floor in at least two of the three, AND that sign is professionally
             interpretable for the metric (authored in `_hprof.py`).
    REFER    when the first two hold and the third is contested -- the sign is the opposite of
             the professional expectation and the mechanism on offer is team context rather than
             player development.  These go to the review individually.
    EXCLUDE  when the sign is not consistent across horizons, or the partial clears its floor in
             at most one of the three.

Clearing a floor is NEVER sufficient on its own: condition 2 cannot carry a construction without
conditions 1 and 3.  That is the explicit instruction of the round-six review.
"""
import os

import numpy as np
import pandas as pd

import _mv as M
import _hcand as C
import _hprof as P

HORIZONS = (1, 2, 3)
MIN_CLEARS = 2          # of three horizons, on the PARTIAL
GROUPS = ('A', 'B', 'C', 'D')


def _evidence():
    """Every measured professional cell, from both sources, with one schema."""
    cols = ['pos', 'id', 'horizon', 'n', 'rho', 'partial_age_value', 'floor', 'floor_partial',
            'clears_floor', 'partial_clears_floor', 'tie_mass', 'rho_with_cutoff_level']
    a = pd.read_csv(os.path.join(M.EVID, 'm27_hist_candidates.csv'))
    a = a[a.block == 'professional'][cols].copy()
    a['source'] = 'm27'
    b = pd.read_csv(os.path.join(M.EVID, 'm33_def_group_a.csv'))[cols].copy()
    b['source'] = 'm33'
    #  where a construction was measured twice, m33 wins: its draws are shared with the
    #  candidates it was compared against (see the inventory on `PAdj Interceptions`)
    key = set(zip(b['pos'], b.id))
    a = a[[(p, i) not in key for p, i in zip(a['pos'], a.id)]]
    return pd.concat([a, b], ignore_index=True)


EV = _evidence()



def _verdict(consistent, pclears, observed, expected, metric):
    """The decision rule, in one place.  Clearing a floor is never sufficient on its own."""
    if expected == '?':
        return ('EXCLUDE',
                'the source metric measures style or role, not quality, so no sign of the '
                'association is professionally interpretable')
    if not consistent:
        return 'EXCLUDE', 'the partial changes sign across horizons'
    if pclears < MIN_CLEARS:
        return ('EXCLUDE',
                'the partial exceeds its own floor in %d of 3 horizons' % pclears)
    if observed == expected:
        return ('RETAIN',
                'consistent sign, clears its own floor in %d of 3, direction as expected'
                % pclears)
    return ('REFER',
            'consistent sign, clears its own floor in %d of 3, but the direction is the '
            'OPPOSITE of the professional expectation' % pclears)


def construction_id(group, metric, operator):
    """The id each measurement file uses for this construction."""
    if group == 'D':
        return 'HG_%s_%s' % (metric, operator)
    return 'HB[%s]%s' % (metric, operator)


def operators(group):
    return {'A': C.OPERATORS_A, 'B': C.OPERATORS_B, 'C': C.OPERATORS_C,
            'D': ['vs_peak']}[group]


def proposed(pos):
    """[(group, metric)] exactly as the live metric sets define it, in document order."""
    out = [('A', m) for m in C.GROUP_A.get(pos, [])]
    out += [('B', m) for m in C.GROUP_B.get(pos, [])]
    out += [('C', m) for m in C.GROUP_C.get(pos, [])]
    if pos in M.OUTFIELD:
        out += [('D', src) for _, (src, _, scope) in sorted(C.AGGREGATES.items())
                if pos in scope]
    return out


def cells(pos, group, metric, operator):
    """The three horizon rows for one construction, ordered, or an empty frame."""
    cid = construction_id(group, metric, operator)
    d = EV[(EV['pos'] == pos) & (EV.id == cid)]
    return d.sort_values('horizon')


def _sign(v):
    return '+' if v > 0 else ('-' if v < 0 else '0')


def assess(pos, group, metric, operator):
    """Apply the stated rule to one construction and return everything the table prints."""
    d = cells(pos, group, metric, operator)
    if len(d) == 0:
        return None
    rho = [float(d[d.horizon == h].rho.iloc[0]) if (d.horizon == h).any() else np.nan
           for h in HORIZONS]
    par = [float(d[d.horizon == h].partial_age_value.iloc[0]) if (d.horizon == h).any()
           else np.nan for h in HORIZONS]
    flr = [float(d[d.horizon == h].floor.iloc[0]) if (d.horizon == h).any() else np.nan
           for h in HORIZONS]
    pfl = [float(d[d.horizon == h].floor_partial.iloc[0]) if (d.horizon == h).any() else np.nan
           for h in HORIZONS]
    ratio = [abs(p) / f if np.isfinite(p) and np.isfinite(f) and f > 0 else np.nan
             for p, f in zip(par, pfl)]
    mratio = [abs(r) / f if np.isfinite(r) and np.isfinite(f) and f > 0 else np.nan
              for r, f in zip(rho, flr)]
    ok = [p for p in par if np.isfinite(p)]
    consistent = bool(ok) and (all(p > 0 for p in ok) or all(p < 0 for p in ok))
    rho_ok = [r for r in rho if np.isfinite(r)]
    rho_consistent = bool(rho_ok) and (all(r > 0 for r in rho_ok) or all(r < 0 for r in rho_ok))
    pclears = int(sum(1 for r in ratio if np.isfinite(r) and r > 1.0))
    mclears = int(sum(1 for r in mratio if np.isfinite(r) and r > 1.0))
    observed = _sign(np.nanmedian(par)) if ok else '0'
    marginal = _sign(np.nanmedian(rho)) if rho_ok else '0'
    expected = P.expected_sign(pos, group, metric, operator)
    matches = (observed == expected)

    verdict, why = _verdict(consistent, pclears, observed, expected, metric)
    return dict(pos=pos, group=group, metric=metric, operator=operator,
                id=construction_id(group, metric, operator),
                n=int(d.n.max()), source=str(d.source.iloc[0]),
                rho_h1=rho[0], rho_h2=rho[1], rho_h3=rho[2],
                partial_h1=par[0], partial_h2=par[1], partial_h3=par[2],
                ratio_h1=ratio[0], ratio_h2=ratio[1], ratio_h3=ratio[2],
                marginal_ratio_min=np.nanmin(mratio), marginal_ratio_max=np.nanmax(mratio),
                rho_sign_consistent=rho_consistent, partial_sign_consistent=consistent,
                marginal_sign=marginal, signs_agree=bool(marginal == observed),
                marginal_clears=mclears, partial_clears=pclears,
                observed_sign=observed, expected_sign=expected,
                direction_as_expected=bool(matches),
                tie_mass=float(d.tie_mass.max()),
                rho_with_cutoff_level=float(d.rho_with_cutoff_level.max()),
                verdict=verdict, verdict_reason=why)


def table(positions=None):
    """The whole signed assessment, one row per proposed construction."""
    rows = []
    for pos in (positions or M.POS):
        for group, metric in proposed(pos):
            for op in operators(group):
                r = assess(pos, group, metric, op)
                if r is not None:
                    rows.append(r)
    return pd.DataFrame(rows)


def extras():
    """The constructions measured and NOT proposed that round six has to decide individually.

    The ten non-recoverable linear operators on the two engineered aggregates (`_CHECK` in the
    measurement files), plus every metric in `MEASURED_ONLY`, assessed by the same rule.
    """
    rows = []
    for pos in M.OUTFIELD:
        for hid, (src, _comps, scope) in sorted(C.AGGREGATES.items()):
            if pos not in scope:
                continue
            for op in ('slope', 'vs_prev'):
                cid = 'HG_%s_%s_CHECK' % (src, op)
                d = EV[(EV['pos'] == pos) & (EV.id == cid)]
                if len(d) == 0:
                    continue
                r = _assess_rows(pos, 'D', src, op, d, cid)
                r['kind'] = 'aggregate linear operator'
                rows.append(r)
    for pos, g in sorted(C.MEASURED_ONLY.items()):
        for letter, metrics in sorted(g.items()):
            for m in metrics:
                for op in operators(letter):
                    cid = construction_id(letter, m, op)
                    d = EV[(EV['pos'] == pos) & (EV.id == cid)]
                    if len(d) == 0:
                        continue
                    r = _assess_rows(pos, letter, m, op, d, cid)
                    r['kind'] = 'measured, not proposed'
                    rows.append(r)
    return pd.DataFrame(rows)


def _assess_rows(pos, group, metric, operator, d, cid):
    """assess() against an explicit frame, for ids that are not built from the metric sets."""
    d = d.sort_values('horizon')
    rho = [float(d[d.horizon == h].rho.iloc[0]) if (d.horizon == h).any() else np.nan
           for h in HORIZONS]
    par = [float(d[d.horizon == h].partial_age_value.iloc[0]) if (d.horizon == h).any()
           else np.nan for h in HORIZONS]
    pfl = [float(d[d.horizon == h].floor_partial.iloc[0]) if (d.horizon == h).any() else np.nan
           for h in HORIZONS]
    flr = [float(d[d.horizon == h].floor.iloc[0]) if (d.horizon == h).any() else np.nan
           for h in HORIZONS]
    ratio = [abs(p) / f if np.isfinite(p) and np.isfinite(f) and f > 0 else np.nan
             for p, f in zip(par, pfl)]
    mratio = [abs(r) / f if np.isfinite(r) and np.isfinite(f) and f > 0 else np.nan
              for r, f in zip(rho, flr)]
    ok = [p for p in par if np.isfinite(p)]
    consistent = bool(ok) and (all(p > 0 for p in ok) or all(p < 0 for p in ok))
    pclears = int(sum(1 for r in ratio if np.isfinite(r) and r > 1.0))
    mclears = int(sum(1 for r in mratio if np.isfinite(r) and r > 1.0))
    observed = _sign(np.nanmedian(par)) if ok else '0'
    expected = P.expected_sign(pos, group, metric, operator)
    verdict, why = _verdict(consistent, pclears, observed, expected, metric)
    return dict(pos=pos, group=group, metric=metric, operator=operator, id=cid,
                n=int(d.n.max()),
                rho_h1=rho[0], rho_h2=rho[1], rho_h3=rho[2],
                partial_h1=par[0], partial_h2=par[1], partial_h3=par[2],
                ratio_h1=ratio[0], ratio_h2=ratio[1], ratio_h3=ratio[2],
                marginal_ratio_min=np.nanmin(mratio), marginal_ratio_max=np.nanmax(mratio),
                partial_sign_consistent=consistent, marginal_clears=mclears,
                partial_clears=pclears, observed_sign=observed, expected_sign=expected,
                direction_as_expected=bool(observed == expected),
                verdict=verdict, verdict_reason=why)
