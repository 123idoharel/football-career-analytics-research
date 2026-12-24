# -*- coding: utf-8 -*-
"""
m33 -- the six measurements the round-five review asked for, and nothing else.

The review approved most of the historical proposal and asked six specific questions.  Five of
them are answerable from measurements that already exist; one is not, and that one gets the full
instrument.  The guiding instruction is explicit -- "do not repeat the full permutation
investigation unless genuinely necessary for a newly proposed construction" -- so this script
re-measures EXACTLY the constructions that are new and reuses m26/m27/m32 for everything else.

  1.  HA5 against HA1 and HA3.  Is the current valuation against the player's own prior mean a
      distinct statement, or is it one of the other two under a different name?  Settled with the
      duplicate rule m32 adopted (reorder share AND rank correlation), split by depth, because the
      whole question is a depth question: at depth 2 HA5 IS the one-step change.

  2.  DEF Group A balance.  Three of the four direct-output metrics proposed for defenders measure
      attacking production.  THIS IS THE ONE GENUINELY NEW MEASUREMENT: two defensive output
      candidates get the full instrument -- all four operators, all three horizons, the per-feature
      restricted block floor, the duplicate screen against the whole cutoff vocabulary, and the
      level check -- because proposing them on their cutoff-level rank alone would be exactly the
      error round four caught.

  3.  The aggregate redundancy claim, audited per cell.  L(a+b) == L(a) + L(b) is an identity about
      the OPERATORS, not about the proposal: it only lets a reader reconstruct the aggregate's
      linear operators when BOTH components carry that operator in the proposed set, and when the
      aggregate and its components are observed in the same seasons.  Both conditions are checked
      here, cell by cell.

  4.  Block W.  The exact arithmetic relation between depth, span and gaps, and whether any of the
      three survives the partial floor.

  5.  Block I.  Recorded injury history against actual injury history: coverage, zero mass, and
      what a zero in this field does and does not mean.

  6.  HA2.  The overlap with the approved `A2` restated as what it is -- substantial, not exact --
      with the population that does NOT overlap measured rather than waved at.

Development rows only.  No model is fitted, nothing is imputed, nothing is selected, no column is
written to any dataset, and the test split is never opened.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
import _hist as H
import _hcand as C
from _x import partial_rho

LOG = M.Log('_m33.log')
RNG = np.random.default_rng(20261224)
PERM = 120
MIN_N = 200
MIN_N_LEVEL = 10

#  the rule m32 adopted: a construction DUPLICATES another when it reorders under 5% of
#  comparable pairs AND ranks with it at 0.90 or above.  One condition alone is not enough --
#  m32 measured a pair at rho 0.69 that reorders fewer pairs than a pair at rho 0.94, because
#  the reorder share is not scale-free under heavy ties.
DUP_REORDER = 0.05
DUP_RHO = 0.90

#  the DEF candidates.  Chosen from `m26_metric_profile.csv` as the defensive-family metrics that
#  outrank the attacking metrics currently proposed, NOT from a professional preference: the whole
#  point of the exercise is that the choice has to be answerable from the measurement.
DEF_CANDIDATES = ['Successful defensive actions per 90',   # .0515 -- the broad defensive output
                  'Interceptions per 90']                  # .0607 -- PAdj Interceptions, unadjusted
DEF_INCUMBENTS = ['PAdj Interceptions', 'xG per 90', 'Goals per 90', 'Assists per 90']


def num(f, c):
    if c not in f.columns:
        return np.full(len(f), np.nan)
    v = pd.to_numeric(f[c], errors='coerce').to_numpy(float)
    return np.where(M.valid(f, c).to_numpy(), v, np.nan)


def block_draws(y, keys, draws=PERM):
    """m27's restricted player-block permutation, unchanged, so the floors are comparable."""
    order = np.argsort(keys, kind='stable')
    ks = keys[order]
    bounds = np.flatnonzero(np.r_[True, ks[1:] != ks[:-1], True])
    blocks = [order[bounds[i]:bounds[i + 1]] for i in range(len(bounds) - 1)]
    by_size = {}
    for b in blocks:
        by_size.setdefault(len(b), []).append(b)
    out = []
    for _ in range(draws):
        yp = np.empty_like(y)
        for size, grp in by_size.items():
            idx = RNG.permutation(len(grp))
            for j, b in enumerate(grp):
                yp[b] = y[grp[idx[j]]]
        out.append(yp)
    return out, len(blocks)


def pairwise(a, b, mask=None):
    """|rho| and the exact discordant-pair share between two constructions."""
    ok = np.isfinite(a) & np.isfinite(b)
    if mask is not None:
        ok = ok & mask
    n = int(ok.sum())
    if n < MIN_N:
        return dict(n=n, abs_rho=np.nan, reorder=np.nan, duplicate=None)
    r = M.spearman(a[ok], b[ok])
    d = X.discordant_exact(a[ok], b[ok])[0]
    return dict(n=n, abs_rho=abs(r) if np.isfinite(r) else np.nan, reorder=d,
                duplicate=bool(np.isfinite(r) and abs(r) >= DUP_RHO and d < DUP_REORDER))


# =================================================================================================
LOG.head('1.  HA5 AGAINST HA1 AND HA3 -- IS IT A DISTINCT STATEMENT?')
LOG("""
  The review asked for HA5 to be retained only if its distinction from HA1 and HA3 is meaningful
  AND supported by the measurements.  Three things decide that, and all three are measured here
  rather than argued:

    (a)  the pairwise overlap, under the duplicate rule m32 adopted -- reorder share under 5% AND
         rank correlation at or above 0.90, both conditions required;
    (b)  the same overlap SPLIT BY DEPTH, because at depth 2 the prior mean IS the previous season
         and HA5 collapses onto the one-step change, which m32 already showed to be the approved
         single-season `A2` reached from the other side;
    (c)  what each of the three actually carries against the target, which m27 already measured.

  (a) and (b) are new; (c) is read back from `m27_hist_candidates.csv`.
""")

rows_pair, rows_depth = [], []
for pos in M.POS:
    d = M.load(pos, 'multi')
    econ = C.economic(d, pos)
    dep = H.depth(d)
    v = {k.split('_')[0]: econ[k][0] for k in econ}
    for other in ('HA1', 'HA3', 'HA4'):
        r = pairwise(v['HA5'], v[other])
        r.update(pos=pos, pair='HA5|%s' % other, stratum='all depths')
        rows_pair.append(r)
        for lab, m in (('depth 2', dep == 2), ('depth 3+', dep >= 3)):
            r = pairwise(v['HA5'], v[other], m)
            r.update(pos=pos, pair='HA5|%s' % other, stratum=lab)
            rows_depth.append(r)
    #  and the depth-2 collapse itself, stated as a share rather than as a claim
    m2 = dep == 2
    a, b = v['HA5'], v['HA2']
    ok = m2 & np.isfinite(a) & np.isfinite(b)
    rows_depth.append(dict(pos=pos, pair='HA5|HA2', stratum='depth 2', n=int(ok.sum()),
                           abs_rho=abs(M.spearman(a[ok], b[ok])) if ok.sum() >= MIN_N else np.nan,
                           reorder=X.discordant_exact(a[ok], b[ok])[0] if ok.sum() >= MIN_N
                           else np.nan,
                           duplicate=bool(np.isclose(a[ok], b[ok], rtol=0, atol=1e-10).all())))
    M.unload(pos, 'multi')

PAIR = pd.DataFrame(rows_pair)
DEPTH = pd.DataFrame(rows_depth)
M.out('m33_ha5_pairwise.csv', pd.concat([PAIR, DEPTH], ignore_index=True))
LOG('  pooled over depths:')
LOG(PAIR[['pos', 'pair', 'n', 'abs_rho', 'reorder', 'duplicate']].to_string(
    index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  split by depth:')
LOG(DEPTH[['pos', 'pair', 'stratum', 'n', 'abs_rho', 'reorder', 'duplicate']].to_string(
    index=False, float_format=lambda v: '%.4f' % v))

R27 = pd.read_csv(os.path.join(M.EVID, 'm27_hist_candidates.csv'))
LOG('')
LOG('  (c) what each one carries, from m27 -- cells clearing the per-feature block floor:')
sel = R27[R27.id.isin(['HA1_mv_vs_peak', 'HA3_mv_slope', 'HA5_mv_vs_mean_prior',
                       'HA4_seasons_since_mv_peak'])]
summ = sel.groupby('id').agg(cells=('pos', 'size'),
                             marginal_clears=('clears_floor', 'sum'),
                             partial_clears=('partial_clears_floor', 'sum'),
                             med_abs_rho=('abs_rho', 'median'),
                             max_abs_partial=('abs_partial', 'max'),
                             med_coverage=('coverage', 'median'),
                             med_ties=('tie_mass', 'median')).reset_index()
M.out('m33_block_a_relevance.csv', summ)
LOG(summ.to_string(index=False, float_format=lambda v: '%.4f' % v))


# =================================================================================================
LOG.head('2.  DEF GROUP A -- DEFENSIVE OUTPUT CANDIDATES, MEASURED WITH THE FULL INSTRUMENT')
LOG("""
  Three of the four direct-output metrics currently proposed for defenders measure attacking
  production, and two of those three sit low in their own cell on the measured partial:
  `Goals per 90` at .0406 and `Assists per 90` at .0203, against `PAdj Interceptions` at .0715.

  A cutoff-level rank is not a reason to propose a HISTORICAL construction, though -- that is
  precisely the error round four caught, where a metric was named in the document before a single
  construction built from it had been measured.  So the two defensive candidates below are put
  through the identical instrument m27 applies to every other construction: all four Group A
  operators, all three horizons, the per-feature restricted player-block floor on both the marginal
  and the partial, the duplicate screen against the entire cutoff vocabulary, and the level check
  against the metric's own cutoff value.
""")

d = M.load('DEF', 'multi')
cf = H.cutoff_frame(d, 'DEF')

vocab = {}
for c in M.inputs('DEF', 'single'):
    if c in cf.columns and pd.api.types.is_numeric_dtype(cf[c]):
        vocab[c] = num(cf, c)
mv = num(cf, 'mv_season_end_eur')
lv = np.log(np.where(mv > 0, mv, np.nan))
st = num(cf, 'mv_season_start_eur')
vocab['A1'] = lv
vocab['A2'] = lv - np.log(np.where(st > 0, st, np.nan))
ref, _ = X.league_reference(cf, window=None, min_n=MIN_N_LEVEL, log=True, levels=X.LEAGUE_ONLY)
vocab['A5'] = lv - ref.to_numpy(float)
vocab['B1'] = num(cf, 'minutes') / np.where(num(cf, 'matches') > 0, num(cf, 'matches'), np.nan)
cref, _ = X.group_reference(cf, 'club_tier', min_n=MIN_N_LEVEL, trailing=True)
vocab['C2'] = lv - cref.to_numpy(float)
vocab['E4'] = lv * num(cf, 'age')
vocab['D2'] = num(cf, 'Goals per 90') + num(cf, 'Assists per 90')
vocab['D3'] = num(cf, 'Goals per 90') - num(cf, 'xG per 90')
vocab['D7'] = num(cf, 'Duels per 90') * num(cf, 'Duels won, %') / 100.0
vocab['T1'] = num(cf, 'xG per 90') + num(cf, 'xA per 90')
vocab['U1'] = num(cf, 'Aerial duels per 90') * num(cf, 'Aerial duels won, %') / 100.0
vocab = {k: v for k, v in vocab.items() if np.isfinite(v).sum() >= MIN_N}

age = num(cf, 'age')
mvl = vocab['A1']
keys_all = d['pid'].to_numpy()

#  build the candidate constructions, plus the incumbents, so the comparison is like for like
cand = {}
for m in DEF_CANDIDATES + DEF_INCUMBENTS:
    if not H.present(d, m):
        LOG('  !! %s is not present in the DEF panel' % m)
        continue
    V = H.chrono(d, m)
    hib = m not in C.LOWER_IS_BETTER
    for o in C.OPERATORS_A:
        cand['HB[%s]%s' % (m, o)] = (C.op(o, V, hib), m, o)
LOG('  %d constructions built (%d candidate metrics, %d incumbents)'
    % (len(cand), len(DEF_CANDIDATES), len(DEF_INCUMBENTS)))

DRAWS, NAIVE = {}, {}
for h in M.HORIZONS:
    t = M.target_mask(d, h).to_numpy()
    y = d['y_%d' % h].to_numpy(float)
    ok = t & np.isfinite(y)
    yv, kv = y[ok], keys_all[ok]
    draws, nblocks = block_draws(yv, kv, PERM)
    DRAWS[h] = (ok, yv, draws)
    NAIVE[h] = [yv[RNG.permutation(yv.size)] for _ in range(max(PERM // 3, 20))]
    LOG('    h%d: %d rows, %d players, %d block draws' % (h, int(ok.sum()), nblocks, PERM))

def_rows = []
for cid in sorted(cand):
    x, src, oper = cand[cid]
    x = np.asarray(x, float)
    if np.isfinite(x).sum() < MIN_N:
        continue
    okx = np.isfinite(x)
    best, brho = None, 0.0
    for k, v in vocab.items():
        r = M.spearman(x[okx], v[okx])
        if np.isfinite(r) and abs(r) > abs(brho):
            best, brho = k, r
    disc = X.discordant_exact(x[okx], vocab[best][okx])[0] if best else np.nan
    base = num(cf, src)
    lvl_rho = M.spearman(x[okx], base[okx])
    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy()
        cellok, yv, draws = DRAWS[h]
        sub = np.isfinite(x[cellok])
        n = int(sub.sum())
        if n < MIN_N:
            continue
        xs, ys = x[cellok][sub], yv[sub]
        cov = [age[cellok][sub], mvl[cellok][sub]]
        rho = M.spearman(xs, ys)
        par = partial_rho(xs, ys, cov)
        bm = [abs(M.spearman(xs, yp[sub])) for yp in draws]
        bp = [abs(partial_rho(xs, yp[sub], cov)) for yp in draws[:max(PERM // 3, 20)]]
        nv = [abs(M.spearman(xs, yp[sub])) for yp in NAIVE[h]]
        bm = [v for v in bm if np.isfinite(v)]
        bp = [v for v in bp if np.isfinite(v)]
        nv = [v for v in nv if np.isfinite(v)]
        f_m = float(np.percentile(bm, 95)) if bm else np.nan
        f_p = float(np.percentile(bp, 95)) if bp else np.nan
        f_n = float(np.percentile(nv, 95)) if nv else np.nan
        def_rows.append(dict(
            pos='DEF', id=cid, metric=src, operator=oper,
            status='candidate' if src in DEF_CANDIDATES else 'incumbent',
            horizon=h, n=n, coverage=float(n / max(int(t.sum()), 1)),
            rho=rho, abs_rho=abs(rho), partial_age_value=par,
            abs_partial=abs(par) if np.isfinite(par) else np.nan,
            floor=f_m, floor_partial=f_p, floor_naive=f_n,
            floor_inflation=(f_m / f_n) if (np.isfinite(f_n) and f_n > 0) else np.nan,
            clears_floor=bool(np.isfinite(rho) and abs(rho) > f_m),
            partial_clears_floor=bool(np.isfinite(par) and abs(par) > f_p),
            excess_over_floor=(abs(rho) - f_m) if np.isfinite(rho) else np.nan,
            excess_partial=(abs(par) - f_p) if np.isfinite(par) else np.nan,
            tie_mass=X.tie_mass(xs), nearest=best, rho_nearest=brho,
            discordant_vs_nearest=disc, rho_with_cutoff_level=lvl_rho))

DEFR = pd.DataFrame(def_rows)
M.out('m33_def_group_a.csv', DEFR)
LOG('')
per = DEFR.groupby(['status', 'metric', 'operator']).agg(
    cells=('horizon', 'size'), med_abs_rho=('abs_rho', 'median'),
    max_abs_partial=('abs_partial', 'max'), clears=('clears_floor', 'sum'),
    partial_clears=('partial_clears_floor', 'sum'),
    med_coverage=('coverage', 'median'), level_rho=('rho_with_cutoff_level', 'max'),
    nearest=('nearest', 'first'), nearest_rho=('rho_nearest', 'first')).reset_index()
LOG(per.to_string(index=False, float_format=lambda v: '%+.4f' % v))
LOG('')
LOG('  pooled over the four operators -- the number that decides the swap:')
bym = DEFR.groupby(['status', 'metric']).agg(
    cells=('horizon', 'size'), marginal_clears=('clears_floor', 'sum'),
    partial_clears=('partial_clears_floor', 'sum'),
    max_abs_rho=('abs_rho', 'max'), max_abs_partial=('abs_partial', 'max'),
    med_coverage=('coverage', 'median')).reset_index().sort_values(
        ['partial_clears', 'max_abs_partial'], ascending=False)
M.out('m33_def_group_a_summary.csv', bym)
LOG(bym.to_string(index=False, float_format=lambda v: '%.4f' % v))

#  the duplicate screen BETWEEN the defensive constructions themselves -- an interception is a
#  successful defensive action, so the two candidates are not independent of the incumbent
LOG('')
LOG('  the defensive constructions against each other (the D10 screen, applied inside the block):')
dup = []
defs = [m for m in DEF_CANDIDATES + ['PAdj Interceptions'] if H.present(d, m)]
for o in C.OPERATORS_A:
    for i in range(len(defs)):
        for j in range(i + 1, len(defs)):
            a = cand['HB[%s]%s' % (defs[i], o)][0]
            b = cand['HB[%s]%s' % (defs[j], o)][0]
            r = pairwise(np.asarray(a, float), np.asarray(b, float))
            r.update(operator=o, left=defs[i], right=defs[j])
            dup.append(r)
DUP = pd.DataFrame(dup)
M.out('m33_def_defensive_overlap.csv', DUP)
LOG(DUP[['operator', 'left', 'right', 'n', 'abs_rho', 'reorder', 'duplicate']].to_string(
    index=False, float_format=lambda v: '%.4f' % v))
M.unload('DEF', 'multi')


# =================================================================================================
LOG.head('3.  THE AGGREGATE REDUNDANCY CLAIM, AUDITED CELL BY CELL')
LOG("""
  The proposal excluded `slope` and `vs_prev` on the two engineered aggregates on the grounds that
  a linear operator on a sum is the sum of the operators on its parts.  The identity is true.  The
  JUSTIFICATION built on it is not, and the review is right to say so: the identity only makes the
  aggregate's linear operators RECOVERABLE when both of two conditions hold.

    (i)   both constituent metrics carry that operator IN THE PROPOSED SET.  `slope(a+b)` is
          reconstructible from `slope(a)` and `slope(b)` only if a reader has both.  Where a
          component is not proposed for that position, nothing in the representation lets the
          aggregate's slope be rebuilt, and the exclusion is a CHOICE rather than a consequence.

    (ii)  the aggregate and its components are observed in the SAME seasons.  The aggregate is
          defined where both components are; each component's operator is defined where that
          component alone is.  Where availability differs the two sides are computed over
          different sets of seasons and the identity does not apply to the rows that differ.

  Both are measured below.  (i) is read off the proposed metric sets; (ii) is measured on the
  panel.
""")

rec = []
for pos in M.OUTFIELD:
    d = M.load(pos, 'multi')
    #  which metrics carry which operator in the PROPOSED set.  Group A carries all four,
    #  Group B carries everything but `vs_prev`, Group C carries `slope` alone.  Recoverability is
    #  therefore operator-specific, and that is the whole point of the audit.
    carries = {
        'slope': set(C.GROUP_A.get(pos, [])) | set(C.GROUP_B.get(pos, []))
        | set(C.GROUP_C.get(pos, [])),
        'vs_prev': set(C.GROUP_A.get(pos, [])),
    }
    for hid, (srcname, comps, scope) in C.AGGREGATES.items():
        if pos not in scope or not all(H.present(d, c) for c in comps):
            continue
        Vs = [H.chrono(d, c) for c in comps]
        Vagg = sum(Vs)
        #  (ii) availability: rows where the aggregate is defined but a component's own operator
        #  is computed over a different set of seasons
        obs_each = [np.isfinite(V) for V in Vs]
        obs_agg = np.logical_and.reduce(obs_each)
        same = (obs_agg == obs_each[0])
        for k in range(1, len(obs_each)):
            same = same & (obs_agg == obs_each[k])
        share_same_slots = float(same.all(axis=1).mean())
        for oname, fn in (('slope', H.slope), ('vs_prev', H.vs_prev)):
            a = fn(Vagg)
            s = sum(fn(V) for V in Vs)
            ok = np.isfinite(a) & np.isfinite(s)
            have = [c for c in comps if c in carries[oname]]
            rec.append(dict(
                pos=pos, aggregate=srcname, operator=oname,
                components=' + '.join(comps),
                components_proposed_with_this_operator='; '.join(have) or 'none',
                n_components=len(comps), n_proposed=len(have),
                recoverable=bool(len(have) == len(comps)),
                rows_both_defined=int(ok.sum()),
                share_identical_season_sets=share_same_slots,
                max_abs_difference=float(np.nanmax(np.abs(a[ok] - s[ok]))) if ok.sum() else np.nan,
                share_differing=float((np.abs(a[ok] - s[ok]) > 1e-12).mean())
                if ok.sum() else np.nan))
    M.unload(pos, 'multi')

REC = pd.DataFrame(rec)
M.out('m33_aggregate_recoverability.csv', REC)
LOG(REC[['pos', 'aggregate', 'operator', 'components_proposed_with_this_operator',
         'recoverable', 'share_identical_season_sets', 'max_abs_difference',
         'share_differing']].to_string(index=False, float_format=lambda v: '%.6f' % v))
LOG('')
nrec = int((~REC.recoverable).sum())
LOG('  RECOVERABLE in %d of %d (position, aggregate, operator) cells; NOT recoverable in %d.'
    % (int(REC.recoverable.sum()), len(REC), nrec))
LOG('  Every non-recoverable cell is one where the blanket redundancy justification does not hold')
LOG('  and the exclusion has to be stated as the construction-stage choice it is.')

#  what the excluded linear operators actually measured, so the choice is made on evidence
LOG('')
LOG('  what the _CHECK constructions measured in m27, for the cells where they are NOT recoverable:')
chkrows = R27[R27.id.str.contains('_CHECK', na=False)]
cs = chkrows.groupby(['pos', 'id']).agg(
    cells=('horizon', 'size'), max_abs_rho=('abs_rho', 'max'),
    max_abs_partial=('abs_partial', 'max'), clears=('clears_floor', 'sum'),
    partial_clears=('partial_clears_floor', 'sum')).reset_index()
M.out('m33_check_constructions.csv', cs)
LOG(cs.to_string(index=False, float_format=lambda v: '%.4f' % v))


# =================================================================================================
LOG.head('4.  BLOCK W -- THE EXACT RELATION, AND WHETHER ANY OF THE THREE PREDICTS')
LOG("""
  The review asked not to introduce all three window columns as predictive candidates without
  addressing their exact mathematical relationship.  It is an identity, not an approximation:
  the gap count is DEFINED as span + 1 - depth, so span == depth + gaps - 1 on every row where all
  three are defined.  Any two of the three determine the third exactly, and carrying all three is
  a rank-deficient set -- which would break a Pearson-based redundancy step and any linear model.
""")
wrows = []
for pos in M.POS:
    d = M.load(pos, 'multi')
    w = C.window(d, pos)
    dep = np.asarray(w['HW1_observed_seasons'][0], float)
    span = np.asarray(w['HW2_calendar_span'][0], float)
    gap = np.asarray(w['HW3_gap_seasons'][0], float)
    ok = np.isfinite(dep) & np.isfinite(span) & np.isfinite(gap)
    resid = span[ok] - (dep[ok] + gap[ok] - 1.0)
    wrows.append(dict(pos=pos, n=int(ok.sum()),
                      share_exact=float(np.isclose(resid, 0.0, rtol=0, atol=1e-9).mean()),
                      max_abs_residual=float(np.nanmax(np.abs(resid))) if ok.sum() else np.nan,
                      share_no_gap=float((gap[ok] == 0).mean()),
                      rho_depth_span=abs(M.spearman(dep[ok], span[ok]))))
    M.unload(pos, 'multi')
WID = pd.DataFrame(wrows)
M.out('m33_window_identity.csv', WID)
LOG(WID.to_string(index=False, float_format=lambda v: '%.6f' % v))

LOG('')
LOG('  and what each one carries against the target, from m27:')
wsel = R27[R27.block == 'window']
ws = wsel.groupby('id').agg(
    cells=('pos', 'size'), med_abs_rho=('abs_rho', 'median'),
    max_abs_partial=('abs_partial', 'max'), med_floor_partial=('floor_partial', 'median'),
    marginal_clears=('clears_floor', 'sum'), partial_clears=('partial_clears_floor', 'sum'),
    med_ties=('tie_mass', 'median')).reset_index()
M.out('m33_window_relevance.csv', ws)
LOG(ws.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  READ THIS ROW BY ROW.  Depth and span both carry a large MARGINAL association and neither')
LOG('  clears its own PARTIAL floor in a single one of the twelve cells: once age and the current')
LOG('  valuation are residualised out, what is left is far below what the block permutation')
LOG('  produces by chance.  Their marginal association is age, arriving under another name.')


# =================================================================================================
LOG.head('5.  BLOCK I -- RECORDED INJURY HISTORY IS NOT INJURY HISTORY')
irows = []
for pos in M.POS:
    d = M.load(pos, 'multi')
    if not (H.present(d, 'inj_days_out') and H.present(d, 'inj_count')):
        M.unload(pos, 'multi')
        continue
    Vi = H.chrono(d, 'inj_days_out')
    Vc = H.chrono(d, 'inj_count')
    dep = H.depth(d)
    obs = np.isfinite(Vi)
    anyi = obs.any(axis=1)
    tot = np.where(anyi, np.nansum(np.where(obs, Vi, 0.0), axis=1), np.nan)
    share = H.share_at(Vc, np.isfinite(Vc) & (Vc > 0))
    irows.append(dict(
        pos=pos, rows=len(d),
        slot_coverage=float(obs.sum() / max(np.isfinite(H.chrono(d, 'minutes')).sum(), 1)),
        rows_with_any_record=float(anyi.mean()),
        share_total_zero=float((tot[np.isfinite(tot)] == 0).mean()),
        median_total_days=float(np.nanmedian(tot)),
        p90_total_days=float(np.nanpercentile(tot[np.isfinite(tot)], 90)),
        share_seasons_share_zero=float((share[np.isfinite(share)] == 0).mean()),
        rho_total_with_depth=abs(M.spearman(tot, dep.astype(float))),
        rho_share_with_depth=abs(M.spearman(share, dep.astype(float)))))
    M.unload(pos, 'multi')
INJ = pd.DataFrame(irows)
M.out('m33_injury_coverage.csv', INJ)
LOG(INJ.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  the two retained injury constructions, from m27:')
isel = R27[R27.block == 'injury']
isum = isel.groupby('id').agg(
    cells=('pos', 'size'), med_abs_rho=('abs_rho', 'median'),
    max_abs_partial=('abs_partial', 'max'), marginal_clears=('clears_floor', 'sum'),
    partial_clears=('partial_clears_floor', 'sum'), med_ties=('tie_mass', 'median'),
    nearest=('nearest', 'first'), nearest_rho=('rho_nearest', lambda v: v.abs().max())
).reset_index()
M.out('m33_injury_relevance.csv', isum)
LOG(isum.to_string(index=False, float_format=lambda v: '%.4f' % v))


# =================================================================================================
LOG.head('6.  HA2 -- SUBSTANTIAL OVERLAP, NOT AN IDENTITY')
LOG("""
  The withdrawal stands, and the review asked for it to be documented accurately.  m32 measured
  that the start-of-season valuation equals the previous season's closing valuation to the euro on
  87.5-92.0% of rows.  That is substantial.  It is not exact, and the 8.0-12.5% where it is not
  exact is a real population, not rounding: a player whose valuation was revised between the two
  observations, or whose previous season sits in a different source slot.  Those rows are where
  HA2 and A2 are genuinely different numbers, and the withdrawal gives them up.
""")
CONT = pd.read_csv(os.path.join(M.EVID, 'm32_mv_series_continuity.csv'))
LOG(CONT.to_string(index=False, float_format=lambda v: '%.6f' % v))
DUPR = pd.read_csv(os.path.join(M.EVID, 'm32_duplicate_rule.csv'))
LOG('')
LOG('  and the duplicate screen that withdrew it:')
LOG(DUPR[DUPR.apply(lambda r: 'HA2' in str(r.get('candidate', '')), axis=1)].to_string(
    index=False, float_format=lambda v: '%.4f' % v)
    if 'candidate' in DUPR.columns else DUPR.to_string(index=False,
                                                       float_format=lambda v: '%.4f' % v))

LOG('')
LOG('m33 complete')
LOG.save()
