# -*- coding: utf-8 -*-
"""
m16 -- the REDEFINED A5, measured with the round-two instrument.

The review redefined A5 as the valuation relative to the typical valuation within the player's
ACTUAL league rather than other leagues of the same League Tier.  m11 section 5 chose the
reference rule (min_n = 10, window = all prior seasons) from a coverage sweep; this script measures
the resulting construction properly -- all three horizons, gain against its component with a paired
bootstrap, the exact discordant share, the nearest approved input over the whole cell vocabulary,
and the association after age and price are held fixed.

Development rows only.  Nothing is fitted, nothing is selected.

    python -u -X utf8 -W ignore -I <this file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M
import _x as X
from _x import partial_rho

LOG = M.Log('_m16.log')
RNG = np.random.default_rng(20261224)
DRAWS = 300
MIN_N = 10          # chosen in m11 section 5 by coverage sweep, not by association
WINDOW = None       # all prior seasons


def col(d, c):
    return np.where(M.valid(d, c).to_numpy(), d[c].to_numpy(float), np.nan)


LOG.head('A5 (LEAGUE VERSION) -- min_n = %d, window = all prior seasons' % MIN_N)
LOG("""
  A5 = log(mv_season_end_eur) - median log(mv_season_end_eur) of the player's own league over
  development rows of seasons <= Y.  Seasons after Y are never consulted, so the quantity is
  temporally valid by construction.  Thin leagues fall back:
      league window -> league all prior -> tier x season -> tier
  and the level actually used is recorded per row, so the fallback rate is measured.
""")
rows, fall = [], []
for pos in M.POS:
    d = M.load(pos, 'single')
    ref, rule = X.league_reference(d, window=WINDOW, min_n=MIN_N, log=True)
    lv = pd.Series(col(d, 'mv_season_end_eur'), index=d.index)
    lv = np.log(lv.where(lv > 0))
    a5 = (lv - ref).to_numpy(float)
    age = col(d, 'age')
    base = col(d, 'mv_season_end_eur')

    vc = rule.value_counts(normalize=True)
    fall.append(dict(pos=pos, n=len(d),
                     **{k: float(vc.get(k, 0.0)) for k in
                        ['league_window', 'league_all_prior', 'tier_season', 'tier', '']}))

    #  nearest approved input over the whole numeric vocabulary
    vocab = [c for c in M.inputs(pos, 'single')
             if c in d.columns and pd.api.types.is_numeric_dtype(d[c])]
    ok0 = np.isfinite(a5)
    best, brho = None, 0.0
    for c in vocab:
        r = M.spearman(a5[ok0], col(d, c)[ok0])
        if np.isfinite(r) and abs(r) > abs(brho):
            best, brho = c, r
    nn_disc = X.discordant_exact(a5[ok0], col(d, best)[ok0])[0]

    for h in M.HORIZONS:
        t = M.target_mask(d, h).to_numpy()
        y = d['y_%d' % h].to_numpy(float)
        ok = t & np.isfinite(a5) & np.isfinite(base)
        xr, yr, br = a5[ok], y[ok], np.log(base[ok])
        rho = M.spearman(xr, yr)
        rc = M.spearman(br, yr)
        vals = []
        n = int(ok.sum())
        for _ in range(DRAWS):
            i = RNG.integers(0, n, n)
            a, b = M.spearman(xr[i], yr[i]), M.spearman(br[i], yr[i])
            if np.isfinite(a) and np.isfinite(b):
                vals.append(abs(a) - abs(b))
        lo, hi = (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))
                  if len(vals) > DRAWS // 2 else (np.nan, np.nan))
        dsh, cshare, tau = X.discordant_exact(xr, br)
        rows.append(dict(
            pos=pos, horizon=h, n=n,
            coverage=float(ok.sum() / max(int(t.sum()), 1)),
            coverage_of_cell=float(ok.sum() / len(d)),
            rho=rho, rho_component=rc, gain=abs(rho) - abs(rc), gain_lo=lo, gain_hi=hi,
            partial_age_value=partial_rho(xr, yr, [age[ok], br]),
            exact_discordant_vs_component=dsh, comparable_pair_share=cshare, tau_b=tau,
            nearest_input=best, rho_nearest=brho, discordant_vs_nearest=nn_disc))
    LOG('  %-4s done' % pos)

R = pd.DataFrame(rows)
F = pd.DataFrame(fall)
M.out('m16_a5_league.csv', R)
M.out('m16_a5_fallback.csv', F)

LOG('')
LOG('  which rule supplied the reference (share of all development rows):')
LOG(F.to_string(index=False, float_format=lambda v: '%.4f' % v))
LOG('')
LOG('  the construction, by horizon:')
LOG(R[['pos', 'horizon', 'n', 'coverage', 'coverage_of_cell', 'rho', 'rho_component', 'gain',
       'gain_lo', 'gain_hi', 'partial_age_value',
       'exact_discordant_vs_component']].to_string(
    index=False, float_format=lambda v: '%+.4f' % v))
LOG('')
LOG('  nearest approved input over the WHOLE vocabulary (the D10 screen):')
LOG(R.groupby('pos').head(1)[['pos', 'nearest_input', 'rho_nearest',
                              'discordant_vs_nearest']].to_string(
    index=False, float_format=lambda v: '%.4f' % v))
LOG('')
above = int((R.gain_lo > 0).sum())
LOG('  %d of %d cells have a gain interval strictly above zero; %d strictly below.'
    % (above, len(R), int((R.gain_hi < 0).sum())))

LOG('')
LOG('m16 complete')
LOG.save()
