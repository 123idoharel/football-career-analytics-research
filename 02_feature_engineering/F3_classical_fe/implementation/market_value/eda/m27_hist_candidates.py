# -*- coding: utf-8 -*-
"""
m27 -- every historical candidate, measured against the actual market-value targets.

The instrument is the one round two settled on, moved to the multi-season setting and given the
two things that setting requires:

  *  THE NULL IS A RESTRICTED PLAYER-BLOCK PERMUTATION, not a row permutation.  Multi-season rows
     repeat players 2.7-3.3 times, and m21 measured the consequence: the naive null understates
     chance by 3.2x to 8.3x here.  Every floor in this script is a block null.

  *  THE DUPLICATE SCREEN RUNS AGAINST THE CUTOFF VOCABULARY.  A historical construction has to
     complement the approved single-season representation, so it is screened against that
     representation -- every approved raw input AND all seventeen approved engineered definitions,
     rebuilt at the cutoff season by `_hist.cutoff_frame` from the same code that built them in
     the single-season round.  Screening a historical feature only against its own components is
     the mistake that produced D10.

  *  THE LEVEL CHECK.  Each professional construction is correlated with the CUTOFF LEVEL of the
     metric it is built from.  A development feature that tracks the level is not carrying
     development; it is carrying the level under a new name.

Development rows only.  No model is fitted, nothing is imputed, nothing is selected, and no
column is written to any dataset.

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
import _cand as C1
import _cand2 as C2
from _x import partial_rho

LOG = M.Log('_m27.log')
RNG = np.random.default_rng(20261223)
PERM = 120
MIN_N = 200
MIN_N_LEVEL = 10


def num(f, c):
    if c not in f.columns:
        return np.full(len(f), np.nan)
    v = pd.to_numeric(f[c], errors='coerce').to_numpy(float)
    return np.where(M.valid(f, c).to_numpy(), v, np.nan)


def engineered_at_cutoff(f, pos):
    """The seventeen approved single-season definitions, rebuilt on the cutoff frame.

    A5 and C2 use the round-four corrected rules: A5's reference is the player's own league with
    NO tier substitution, C2's is the Club-Tier median over seasons at or before the cutoff.
    """
    out = {}
    mv = num(f, 'mv_season_end_eur')
    lv = np.log(np.where(mv > 0, mv, np.nan))
    st = num(f, 'mv_season_start_eur')
    out['A1'] = lv
    out['A2'] = lv - np.log(np.where(st > 0, st, np.nan))
    ref, _ = X.league_reference(f, window=None, min_n=MIN_N_LEVEL, log=True,
                                levels=X.LEAGUE_ONLY)
    out['A5'] = lv - ref.to_numpy(float)
    out['B1'] = num(f, 'minutes') / np.where(num(f, 'matches') > 0, num(f, 'matches'), np.nan)
    cref, _ = X.group_reference(f, 'club_tier', min_n=MIN_N_LEVEL, trailing=True)
    out['C2'] = lv - cref.to_numpy(float)
    out['E4'] = lv * num(f, 'age')
    if pos in M.OUTFIELD:
        out['D2'] = num(f, 'Goals per 90') + num(f, 'Assists per 90')
        out['D3'] = num(f, 'Goals per 90') - num(f, 'xG per 90')
        out['D7'] = num(f, 'Duels per 90') * num(f, 'Duels won, %') / 100.0
        out['R2'] = num(f, 'Progressive runs per 90') / (num(f, 'Progressive passes per 90')
                                                         + num(f, 'Progressive runs per 90'))
        out['R3'] = num(f, 'Dribbles per 90') * num(f, 'Successful dribbles, %') / 100.0
        out['R6'] = num(f, 'Through passes per 90') * num(f, 'Accurate through passes, %') / 100.0
        out['S1'] = num(f, 'Shots per 90') * num(f, 'Shots on target, %') / 100.0
        out['U2'] = num(f, 'Offensive duels per 90') * num(f, 'Offensive duels won, %') / 100.0
        out['U3'] = num(f, 'Defensive duels per 90') * num(f, 'Defensive duels won, %') / 100.0
        out['T1'] = num(f, 'xG per 90') + num(f, 'xA per 90')
    out['U1'] = num(f, 'Aerial duels per 90') * num(f, 'Aerial duels won, %') / 100.0
    return {k: np.where(np.isfinite(v), v, np.nan) for k, v in out.items()}


def block_draws(y, keys, draws=PERM):
    """`draws` target vectors under a RESTRICTED PLAYER-BLOCK permutation.

    Whole players are exchanged with other players carrying the same number of rows, so the
    within-player structure of the target survives the shuffle.  A plain row permutation destroys
    it, and m21 measured that it therefore understates chance by a factor of 3.2 to 8.3 here.

    THE FLOOR IS PER FEATURE, NOT PER CELL, AND THAT IS NOT A DETAIL.  Matching donors on block
    size means the permutation cannot break any association that runs through the number of
    seasons a player contributes.  A feature that IS the window depth -- or a cumulative total, or
    a count of seasons since something -- keeps most of its association under the null, because
    the donor player has the same number of rows and therefore a similar depth.  Measured on
    goalkeepers at +1y, the per-feature block p95 ranges from 0.0165 to 0.1854 inside a single
    cell: an eleven-fold spread.  Pooling those into one cell floor would clear a window feature
    that carries nothing and would reject a performance feature that carries something.  The draws
    are shared across features within a cell (common random numbers), so the comparison between
    features is made against the same sampled null.
    """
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


LOG.head('HISTORICAL CANDIDATES -- MULTI-SEASON DEVELOPMENT ROWS')
rows, near_rows, floor_rows, level_rows = [], [], [], []

for pos in M.POS:
    d = M.load(pos, 'multi')
    cf = H.cutoff_frame(d, pos)
    cand = C.all_blocks(d, pos)
    psrc = C.professional_sources(d, pos)

    #  the approved vocabulary at the cutoff: raw inputs + the seventeen engineered definitions
    vocab = {}
    for c in M.inputs(pos, 'single'):
        if c in cf.columns and pd.api.types.is_numeric_dtype(cf[c]):
            vocab[c] = num(cf, c)
    vocab.update(engineered_at_cutoff(cf, pos))
    vocab = {k: v for k, v in vocab.items() if np.isfinite(v).sum() >= MIN_N}

    age = num(cf, 'age')
    mvl = vocab['A1']
    keys_all = d['pid'].to_numpy()
    LOG('')
    LOG('  %s -- %d rows, %d candidates, %d vocabulary columns'
        % (pos, len(d), len(cand), len(vocab)))

    #  one set of block-permuted targets per horizon, shared by every feature in the cell
    DRAWS, NAIVE = {}, {}
    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy()
        y = d['y_%d' % h].to_numpy(float)
        ok = t & np.isfinite(y)
        yv, kv = y[ok], keys_all[ok]
        draws, nblocks = block_draws(yv, kv, PERM)
        DRAWS[h] = (ok, yv, draws)
        NAIVE[h] = [yv[RNG.permutation(yv.size)] for _ in range(PERM)]
        floor_rows.append(dict(pos=pos, horizon=h, n_rows=int(ok.sum()), players=nblocks,
                               draws=PERM))
        LOG('    h%d: %d rows, %d players, %d block draws' % (h, int(ok.sum()), nblocks, PERM))

    for cid in sorted(cand):
        x, block = cand[cid]
        x = np.asarray(x, float)
        if np.isfinite(x).sum() < MIN_N:
            continue
        #  the duplicate screen, over the whole cutoff vocabulary
        okx = np.isfinite(x)
        best, brho = None, 0.0
        for k, v in vocab.items():
            r = M.spearman(x[okx], v[okx])
            if np.isfinite(r) and abs(r) > abs(brho):
                best, brho = k, r
        disc = X.discordant_exact(x[okx], vocab[best][okx])[0] if best else np.nan
        near_rows.append(dict(pos=pos, id=cid, block=block, nearest=best, rho_nearest=brho,
                              discordant_vs_nearest=disc, n=int(okx.sum())))

        #  the level check, for the professional block
        lvl_rho = np.nan
        if cid in psrc:
            src, oper = psrc[cid]
            base = num(cf, src)
            lvl_rho = M.spearman(x[okx], base[okx])
            mo = C.MEASURED_ONLY.get(pos, {})
            grp = ('A' if src in C.GROUP_A.get(pos, []) else
                   'B' if src in C.GROUP_B.get(pos, []) else
                   'C' if src in C.GROUP_C.get(pos, []) else
                   next((k for k, v in mo.items() if src in v), 'D'))
            level_rows.append(dict(pos=pos, id=cid, metric=src, operator=oper,
                                   rho_with_cutoff_level=lvl_rho, group=grp,
                                   #  measured so the "carries nothing" claim is checkable,
                                   #  never proposed -- see _hcand.MEASURED_ONLY
                                   proposed=not any(src in v for v in mo.values())))

        for h in M.HORIZONS:
            t = M.target_mask(d, h).to_numpy()
            y = d['y_%d' % h].to_numpy(float)
            cellok, yv, draws = DRAWS[h]
            sub = np.isfinite(x[cellok])                 # within the cell's target rows
            n = int(sub.sum())
            if n < MIN_N:
                continue
            xs, ys = x[cellok][sub], yv[sub]
            ages, mvls = age[cellok][sub], mvl[cellok][sub]
            rho = M.spearman(xs, ys)
            cov = [ages] if cid == 'HA1_mv_vs_peak' else [ages, mvls]
            par = partial_rho(xs, ys, cov)
            #  the per-feature block null, marginal AND partial, from the shared draws
            bm = [abs(M.spearman(xs, yp[sub])) for yp in draws]
            bp = [abs(partial_rho(xs, yp[sub], cov)) for yp in draws[:max(PERM // 3, 20)]]
            nv = [abs(M.spearman(xs, yp[sub])) for yp in NAIVE[h][:max(PERM // 3, 20)]]
            bm = [v for v in bm if np.isfinite(v)]
            bp = [v for v in bp if np.isfinite(v)]
            nv = [v for v in nv if np.isfinite(v)]
            f_m = float(np.percentile(bm, 95)) if bm else np.nan
            f_p = float(np.percentile(bp, 95)) if bp else np.nan
            f_n = float(np.percentile(nv, 95)) if nv else np.nan
            rows.append(dict(
                pos=pos, id=cid, block=block, horizon=h, n=n,
                coverage=float(n / max(int(t.sum()), 1)),
                coverage_of_cell=float(np.isfinite(x).mean()),
                rho=rho, abs_rho=abs(rho),
                partial_age_value=par, abs_partial=abs(par) if np.isfinite(par) else np.nan,
                floor=f_m, floor_partial=f_p, floor_naive=f_n,
                floor_inflation=(f_m / f_n) if (np.isfinite(f_n) and f_n > 0) else np.nan,
                clears_floor=bool(np.isfinite(rho) and abs(rho) > f_m),
                partial_clears_floor=bool(np.isfinite(par) and abs(par) > f_p),
                excess_over_floor=(abs(rho) - f_m) if np.isfinite(rho) else np.nan,
                excess_partial=(abs(par) - f_p) if np.isfinite(par) else np.nan,
                tie_mass=X.tie_mass(xs),
                nearest=best, rho_nearest=brho, discordant_vs_nearest=disc,
                rho_with_cutoff_level=lvl_rho))
    M.unload(pos, 'multi')

R = pd.DataFrame(rows)
NN = pd.DataFrame(near_rows)
FL = pd.DataFrame(floor_rows)
LV = pd.DataFrame(level_rows)
M.out('m27_hist_candidates.csv', R)
M.out('m27_hist_nearest.csv', NN)
M.out('m27_hist_floors.csv', FL)
M.out('m27_hist_level_check.csv', LV)

LOG.head('CELL SIZES AND DRAWS')
LOG(FL.to_string(index=False, float_format=lambda v: '%.4f' % v))

LOG.head('THE FLOOR IS A PROPERTY OF THE FEATURE, NOT OF THE CELL')
LOG("""
  The restricted permutation exchanges whole players with other players carrying the SAME number
  of rows.  That is what makes it the right null for repeated observations -- and it is also why
  it cannot break an association that runs through the number of seasons a player contributes.
  A feature that is the window depth, or a cumulative window total, or a count of seasons since
  something, keeps most of its association under the null.  Pooling the per-feature nulls into a
  single cell floor would clear those features at a threshold that rejects performance features
  carrying real signal.
""")
sp = R.groupby(['pos', 'horizon']).agg(
    features=('id', 'size'), min_floor=('floor', 'min'), median_floor=('floor', 'median'),
    max_floor=('floor', 'max'), median_naive=('floor_naive', 'median'),
    median_inflation=('floor_inflation', 'median'),
    max_inflation=('floor_inflation', 'max')).reset_index()
M.out('m27_floor_spread.csv', sp)
LOG(sp.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  the twelve features with the HIGHEST block null, and what they actually measured:')
worst = R.nlargest(12, 'floor')[['pos', 'horizon', 'id', 'block', 'n', 'rho', 'floor',
                                 'floor_naive', 'excess_over_floor', 'partial_age_value',
                                 'floor_partial', 'excess_partial']]
LOG(worst.to_string(index=False, float_format=lambda v: '%+.4f' % v))

LOG.head('BY BLOCK')
agg = R.groupby('block').agg(
    candidates=('id', 'nunique'), cells=('id', 'size'),
    median_abs_rho=('abs_rho', 'median'), max_abs_rho=('abs_rho', 'max'),
    median_abs_partial=('abs_partial', 'median'), max_abs_partial=('abs_partial', 'max'),
    cells_clearing=('clears_floor', 'sum'),
    cells_partial_clearing=('partial_clears_floor', 'sum'),
    median_coverage=('coverage', 'median'))
LOG(agg.to_string(float_format=lambda v: '%.4f' % v))

LOG.head('EVERY CANDIDATE, POOLED OVER ITS CELLS')
per = R.groupby(['block', 'id']).agg(
    cells=('pos', 'size'), positions=('pos', 'nunique'),
    med_rho=('rho', 'median'), max_abs_rho=('abs_rho', 'max'),
    med_partial=('partial_age_value', 'median'), max_abs_partial=('abs_partial', 'max'),
    clears=('clears_floor', 'sum'), partial_clears=('partial_clears_floor', 'sum'),
    med_floor=('floor', 'median'), max_excess=('excess_over_floor', 'max'),
    max_excess_partial=('excess_partial', 'max'),
    coverage=('coverage', 'median'), ties=('tie_mass', 'median'),
    nearest_rho=('rho_nearest', lambda v: v.abs().max()),
    nearest_disc=('discordant_vs_nearest', 'min'),
    level_rho=('rho_with_cutoff_level', lambda v: v.abs().max())).reset_index()
per['clear_rate'] = per.clears / per.cells
per = per.sort_values(['block', 'max_abs_partial'], ascending=[True, False])
M.out('m27_hist_summary.csv', per)
for b in sorted(per.block.unique()):
    LOG('')
    LOG('  %s' % b.upper())
    LOG(per[per.block == b].drop(columns=['block']).to_string(
        index=False, float_format=lambda v: '%+.4f' % v))

LOG.head('THE AGGREGATE REDUNDANCY CLAIM, MEASURED')
LOG("""
  For any LINEAR operator L and a sum, L(a+b) == L(a) + L(b) exactly, so `slope` and `vs_prev` on
  an engineered aggregate duplicate the sum of their components' versions.  `max()` is not
  linear.  The _CHECK columns exist to measure that rather than assert it.
""")
chk = []
for pos in M.OUTFIELD:
    d = M.load(pos, 'multi')
    for hid, (src, comps, scope) in C.AGGREGATES.items():
        if not all(H.present(d, c) for c in comps):
            continue
        Vs = [H.chrono(d, c) for c in comps]
        Vagg = sum(Vs)
        for oname, fn in (('slope', H.slope), ('vs_prev', H.vs_prev),
                          ('vs_peak', lambda V: H.vs_peak(V, True))):
            a = fn(Vagg)
            s = sum(fn(V) for V in Vs)
            ok = np.isfinite(a) & np.isfinite(s)
            chk.append(dict(pos=pos, aggregate=src, operator=oname, n=int(ok.sum()),
                            max_abs_difference=float(np.nanmax(np.abs(a[ok] - s[ok])))
                            if ok.sum() else np.nan,
                            share_differing=float((np.abs(a[ok] - s[ok]) > 1e-12).mean())
                            if ok.sum() else np.nan,
                            rho_with_sum_of_parts=M.spearman(a[ok], s[ok])))
    M.unload(pos, 'multi')
CHK = pd.DataFrame(chk)
M.out('m27_aggregate_linearity.csv', CHK)
LOG(CHK.to_string(index=False, float_format=lambda v: '%.10f' % v))

LOG.head('OPERATOR OVERLAP ON THE SAME METRIC')
LOG("""
  Pooled across depths -- which INCLUDES depth 2, where `vs_prev`, `vs_mean_prior` and `slope`
  coincide by construction, so these figures are an upper bound on redundancy rather than a
  measure of it at depth.
""")
ov = []
for pos in M.POS:
    d = M.load(pos, 'multi')
    prof = C.professional(d, pos)
    bym = {}
    for k, (v, src, o) in prof.items():
        bym.setdefault(src, {})[o] = v
    for src, ops in bym.items():
        names = sorted(ops)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = ops[names[i]], ops[names[j]]
                ok = np.isfinite(a) & np.isfinite(b)
                if ok.sum() < MIN_N:
                    continue
                ov.append(dict(pos=pos, metric=src, pair='%s|%s' % (names[i], names[j]),
                               n=int(ok.sum()), abs_rho=abs(M.spearman(a[ok], b[ok]))))
    #  the same pairs, restricted to the deepest windows
    dep = H.depth(d)
    deep = dep >= 5
    for src, ops in bym.items():
        names = sorted(ops)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = ops[names[i]], ops[names[j]]
                ok = deep & np.isfinite(a) & np.isfinite(b)
                if ok.sum() < MIN_N:
                    continue
                ov.append(dict(pos=pos, metric=src, pair='%s|%s@depth5' % (names[i], names[j]),
                               n=int(ok.sum()), abs_rho=abs(M.spearman(a[ok], b[ok]))))
    M.unload(pos, 'multi')
OV = pd.DataFrame(ov)
M.out('m27_operator_overlap.csv', OV)
LOG(OV.groupby('pair').agg(cells=('metric', 'size'), median_abs_rho=('abs_rho', 'median'),
                           max_abs_rho=('abs_rho', 'max')).to_string(
    float_format=lambda v: '%.4f' % v))

LOG.head('DEPTH-2 OPERATOR EQUIVALENCE')
eq = []
for pos in M.POS:
    d = M.load(pos, 'multi')
    sel = H.depth(d) == 2
    prof = C.professional(d, pos)
    bym = {}
    for k, (v, src, o) in prof.items():
        bym.setdefault(src, {})[o] = v
    for src, ops in bym.items():
        if 'vs_prev' in ops and 'vs_mean_prior' in ops:
            a, b = ops['vs_prev'][sel], ops['vs_mean_prior'][sel]
            ok = np.isfinite(a) & np.isfinite(b)
            eq.append(dict(pos=pos, metric=src, pair='vs_prev==vs_mean_prior', n=int(ok.sum()),
                           share_equal=float(np.isclose(a[ok], b[ok], rtol=0,
                                                        atol=1e-10).mean())))
    M.unload(pos, 'multi')
EQ = pd.DataFrame(eq)
M.out('m27_depth2_equivalence.csv', EQ)
LOG('  at depth 2, vs_prev and vs_mean_prior coincide on %.6f of rows (min %.6f over %d cells)'
    % (EQ.share_equal.mean(), EQ.share_equal.min(), len(EQ)))

LOG('')
LOG('m27 complete')
LOG.save()
