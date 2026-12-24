# -*- coding: utf-8 -*-
"""
m14 -- the round-two candidates, measured.

The instrument is round one's, with three additions the first round showed were needed:

  * the EXACT discordant-pair proportion, not (1 - tau_b)/2, which overstates disagreement
    wherever there are ties and in this data there always are (m11 section 3);
  * the nearest neighbour across the cell's ENTIRE approved vocabulary, not only the
    candidate's own components.  D10 passed round one looking novel against its components and
    turned out to be the vendor's `Prevented goals per 90` to four decimals (m11 section 4).  A
    duplicate of some OTHER approved input is invisible to a components-only test;
  * the association after age and the current valuation are held fixed, because m12 showed the
    professional vocabulary's marginal associations are suppressed by those two and several
    metrics change sign once they are removed.

Development rows only.  Nothing is fitted for prediction, nothing is selected.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
import _cand2 as C
from _x import partial_rho

LOG = M.Log('_m14.log')
RNG = np.random.default_rng(20261223)
DRAWS = 300
FLOOR = 200


def col(d, c):
    return np.where(M.valid(d, c).to_numpy(), d[c].to_numpy(float), np.nan)


def paired_gain_ci(x, comps, y, draws=DRAWS):
    """Bootstrap interval of the gain itself: candidate and components resampled TOGETHER."""
    n = x.size
    vals = []
    for _ in range(draws):
        idx = RNG.integers(0, n, n)
        a = M.spearman(x[idx], y[idx])
        b = max((abs(M.spearman(c[idx], y[idx])) for c in comps), default=np.nan)
        if np.isfinite(a) and np.isfinite(b):
            vals.append(abs(a) - b)
    if len(vals) < draws // 2:
        return np.nan, np.nan
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


LOG.head('1  APPLICABILITY')
rows = []
for c in C.CANDIDATES:
    r = dict(id=c['id'], name=c['name'], family=c['family'], needs_ref=c['needs_ref'])
    for p in M.POS:
        r[p] = C.applicable(c, p)
    rows.append(r)
AP = pd.DataFrame(rows)
M.out('m14_applicability.csv', AP)
LOG(AP.to_string(index=False))
LOG('')
LOG('  %d candidates, %d candidate x position pairs applicable'
    % (len(AP), int(AP[list(M.POS)].sum().sum())))

LOG.head('2  MEASUREMENT')
out, nn_rows = [], []
for pos in M.POS:
    d = M.load(pos, 'single')
    #  the duplicate screen compares orderings, so the categorical inputs (`foot`,
    #  `pos_primary`) are out of scope for it and are excluded here rather than coerced.
    vocab = [c for c in M.inputs(pos, 'single')
             if c in d.columns and pd.api.types.is_numeric_dtype(d[c])]
    vocab_vals = {c: col(d, c) for c in vocab}
    age = col(d, 'age')
    vv = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = np.where(vv.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan)

    for cand in C.CANDIDATES:
        if not C.applicable(cand, pos):
            continue
        x = C.build(d, pos, cand).to_numpy(float)
        comps = {c: col(d, c) for c in cand['comp'] if c in d.columns}

        #  nearest approved input over the WHOLE vocabulary, on the candidate's own valid rows
        base = np.isfinite(x)
        best_name, best_rho, best_disc = None, 0.0, np.nan
        if base.sum() >= FLOOR:
            for c, cv in vocab_vals.items():
                r = M.spearman(x[base], cv[base])
                if np.isfinite(r) and abs(r) > abs(best_rho):
                    best_name, best_rho = c, r
            if best_name is not None:
                best_disc = X.discordant_exact(x[base], vocab_vals[best_name][base])[0]
        nn_rows.append(dict(pos=pos, id=cand['id'], nearest_input=best_name,
                            rho_nearest=best_rho, discordant_vs_nearest=best_disc,
                            is_own_component=best_name in comps if best_name else False,
                            n=int(base.sum())))

        for h in M.HORIZONS:
            t = M.target_mask(d, h).to_numpy()
            y = d['y_%d' % h].to_numpy(float)
            ok = t & np.isfinite(x)
            for cv in comps.values():
                ok = ok & np.isfinite(cv)
            if ok.sum() < FLOOR:
                out.append(dict(pos=pos, id=cand['id'], name=cand['name'],
                                family=cand['family'], needs_ref=cand['needs_ref'], horizon=h,
                                n_common=int(ok.sum()), coverage=np.nan, rho=np.nan))
                continue
            xr, yr = x[ok], y[ok]
            cr = [cv[ok] for cv in comps.values()]
            rho = M.spearman(xr, yr)
            comp_rhos = {k: M.spearman(v[ok], yr) for k, v in comps.items()}
            bestc = max(comp_rhos, key=lambda k: abs(comp_rhos[k]))
            gain = abs(rho) - abs(comp_rhos[bestc])
            lo, hi = paired_gain_ci(xr, cr, yr)
            dsh, cmp_share, tau = X.discordant_exact(xr, comps[bestc][ok])
            out.append(dict(
                pos=pos, id=cand['id'], name=cand['name'], family=cand['family'],
                needs_ref=cand['needs_ref'], horizon=h, n_common=int(ok.sum()),
                coverage=float(ok.sum() / max(int(t.sum()), 1)),
                rho=rho, abs_rho=abs(rho),
                partial_age_value=partial_rho(xr, yr, [age[ok], lv[ok]]),
                best_component=bestc, rho_best_component=abs(comp_rhos[bestc]),
                gain=gain, gain_lo=lo, gain_hi=hi,
                gain_excludes_zero_above=bool(np.isfinite(lo) and lo > 0),
                gain_below_zero=bool(np.isfinite(hi) and hi < 0),
                novelty=1 - max((abs(M.pearson(xr, v[ok])) for v in comps.values()), default=0.0),
                exact_discordant_share=dsh, comparable_pair_share=cmp_share,
                tau_b=tau, most_similar_component=bestc,
                tie_mass=X.tie_mass(xr)))
    LOG('  %-4s done' % pos)

R = pd.DataFrame(out)
NN = pd.DataFrame(nn_rows)
M.out('m14_constructions.csv', R)
M.out('m14_nearest_input.csv', NN)

LOG.head('3  THE DUPLICATE SCREEN OVER THE WHOLE VOCABULARY')
LOG("""
  Each candidate against the single most similar APPROVED INPUT of its cell -- not merely its own
  components.  A candidate that reorders almost no pairs against some approved input is that
  input, whatever its components are.
""")
NN2 = NN.dropna(subset=['nearest_input']).sort_values('discordant_vs_nearest')
LOG(NN2.head(18).to_string(index=False, float_format=lambda v: '%.4f' % v))
dup = NN2[NN2.discordant_vs_nearest < 0.05]
LOG('')
LOG('  %d of %d candidate-cells reorder under 5%% of pairs against an approved input:'
    % (len(dup), len(NN2)))
for _, r in dup.iterrows():
    LOG('      %-4s %-4s ~ %-40s rho %+.4f  reorders %.4f'
        % (r['pos'], r['id'], str(r['nearest_input'])[:40], r['rho_nearest'],
           r['discordant_vs_nearest']))

LOG.head('4  GAIN, AND WHAT SURVIVES AGE AND PRICE')
g = R[R.gain_lo.notna()]
above = int(g.gain_excludes_zero_above.sum())
below = int(g.gain_below_zero.sum())
LOG('  %d scored cells: %d intervals above zero, %d below, %d straddling'
    % (len(g), above, below, len(g) - above - below))
per = R.groupby(['id', 'family']).agg(
    cells=('rho', 'size'), scored=('gain', 'count'),
    above=('gain_excludes_zero_above', 'sum'), below=('gain_below_zero', 'sum'),
    gain=('gain', 'median'), absrho=('abs_rho', 'median'),
    partial=('partial_age_value', lambda s: np.nanmedian(np.abs(s))),
    disc=('exact_discordant_share', 'median'), cov=('coverage', 'median')).reset_index()
per = per.merge(NN.groupby('id').discordant_vs_nearest.min().rename('min_disc_vs_vocab'),
                on='id', how='left')
M.out('m14_summary.csv', per)
LOG('')
LOG(per.sort_values('partial', ascending=False).to_string(
    index=False, float_format=lambda v: '%.4f' % v))

LOG('')
LOG('m14 complete')
LOG.save()
