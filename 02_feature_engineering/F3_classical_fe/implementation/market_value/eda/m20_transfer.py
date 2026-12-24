# -*- coding: utf-8 -*-
"""
m20 -- the classification-transfer candidates, measured with the round-two instrument.

Same instrument as m14, so the figures are directly comparable with the rest of the pool:
exact discordant proportions, the nearest approved input over the WHOLE cell vocabulary, the
partial association on (age, log value), and a paired bootstrap of the gain.

It also re-reports, from evidence already on disk, the two market-value constructions that
classification EXCLUDED, so the comparison document can state the divergence with figures.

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
import _cand3 as C3
from _x import partial_rho

LOG = M.Log('_m20.log')
RNG = np.random.default_rng(20261225)
DRAWS = 300
FLOOR = 200


def col(d, c):
    return np.where(M.valid(d, c).to_numpy(), d[c].to_numpy(float), np.nan)


def paired_gain_ci(x, comps, y):
    n = x.size
    vals = []
    for _ in range(DRAWS):
        i = RNG.integers(0, n, n)
        a = M.spearman(x[i], y[i])
        b = max((abs(M.spearman(c[i], y[i])) for c in comps), default=np.nan)
        if np.isfinite(a) and np.isfinite(b):
            vals.append(abs(a) - b)
    if len(vals) < DRAWS // 2:
        return np.nan, np.nan
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


LOG.head('1  THE FIVE TRANSFER CANDIDATES')
LOG("""
  Constructions approved for career classification that market value never built.  Measured on
  this objective's own development data, because the standing instruction is that classification
  conclusions are re-measured here rather than inherited.
""")
NULL = pd.read_csv(os.path.join(M.EVID, 'm04_null.csv'))
FLOORS = {r['pos']: float(r.null_p95) for _, r in NULL[NULL.horizon == 1].iterrows()}

out, nn_rows = [], []
for pos in M.POS:
    d = M.load(pos, 'single')
    vocab = [c for c in M.inputs(pos, 'single')
             if c in d.columns and pd.api.types.is_numeric_dtype(d[c])]
    vocab_vals = {c: col(d, c) for c in vocab}
    age = col(d, 'age')
    vv = M.valid(d, 'mv_season_end_eur') & (d['mv_season_end_eur'] > 0)
    lv = np.where(vv.to_numpy(), np.log(d['mv_season_end_eur'].to_numpy(float)), np.nan)

    for cand in C3.CANDIDATES:
        if not C3.applicable(cand, pos):
            continue
        x = C3.build(d, pos, cand).to_numpy(float)
        comps = {c: col(d, c) for c in cand['comp'] if c in d.columns}
        base = np.isfinite(x)
        best, brho = None, 0.0
        if base.sum() >= FLOOR:
            for c, cv in vocab_vals.items():
                r = M.spearman(x[base], cv[base])
                if np.isfinite(r) and abs(r) > abs(brho):
                    best, brho = c, r
        disc = X.discordant_exact(x[base], vocab_vals[best][base])[0] if best else np.nan
        nn_rows.append(dict(pos=pos, id=cand['id'], classification_id=cand['classification_id'],
                            nearest_input=best, rho_nearest=brho, discordant_vs_nearest=disc,
                            is_own_component=best in comps, n=int(base.sum())))

        for h in M.HORIZONS:
            t = M.target_mask(d, h).to_numpy()
            y = d['y_%d' % h].to_numpy(float)
            ok = t & np.isfinite(x)
            for cv in comps.values():
                ok = ok & np.isfinite(cv)
            if ok.sum() < FLOOR:
                continue
            xr, yr = x[ok], y[ok]
            rho = M.spearman(xr, yr)
            crh = {k: M.spearman(v[ok], yr) for k, v in comps.items()}
            bc = max(crh, key=lambda k: abs(crh[k]))
            lo, hi = paired_gain_ci(xr, [v[ok] for v in comps.values()], yr)
            dsh, cshare, tau = X.discordant_exact(xr, comps[bc][ok])
            out.append(dict(
                pos=pos, id=cand['id'], name=cand['name'],
                classification_id=cand['classification_id'], family=cand['family'], horizon=h,
                n_common=int(ok.sum()), coverage=float(ok.sum() / max(int(t.sum()), 1)),
                coverage_of_cell=float(ok.sum() / len(d)),
                rho=rho, abs_rho=abs(rho),
                partial_age_value=partial_rho(xr, yr, [age[ok], lv[ok]]),
                best_component=bc, rho_best_component=abs(crh[bc]),
                gain=abs(rho) - abs(crh[bc]), gain_lo=lo, gain_hi=hi,
                gain_excludes_zero_above=bool(np.isfinite(lo) and lo > 0),
                gain_below_zero=bool(np.isfinite(hi) and hi < 0),
                clears_floor=bool(abs(partial_rho(xr, yr, [age[ok], lv[ok]])) > FLOORS[pos]),
                exact_discordant_share=dsh, comparable_pair_share=cshare, tau_b=tau,
                tie_mass=X.tie_mass(xr)))
    LOG('  %-4s done' % pos)

R = pd.DataFrame(out)
NN = pd.DataFrame(nn_rows)
M.out('m20_transfer.csv', R)
M.out('m20_transfer_nearest.csv', NN)

LOG('')
LOG('  the duplicate screen over the whole vocabulary:')
LOG(NN[['pos', 'id', 'classification_id', 'nearest_input', 'rho_nearest',
        'discordant_vs_nearest', 'is_own_component']].to_string(
    index=False, float_format=lambda v: '%.4f' % v))

LOG('')
LOG('  association and gain:')
LOG(R[['pos', 'id', 'horizon', 'n_common', 'coverage', 'rho', 'partial_age_value',
       'best_component', 'gain', 'gain_lo', 'gain_hi', 'clears_floor',
       'exact_discordant_share']].to_string(index=False, float_format=lambda v: '%+.4f' % v))

LOG('')
LOG('  verdict under the SAME rule the round-two pool was judged by:')
for cand in C3.CANDIDATES:
    c = R[R.id == cand['id']]
    nn = NN[(NN.id == cand['id']) & NN.nearest_input.notna()]
    if c.empty:
        LOG('    %-3s no cell reached the floor' % cand['id'])
        continue
    worst = nn.discordant_vs_nearest.min()
    above = int(c.gain_excludes_zero_above.sum())
    clears = int(c.clears_floor.sum())
    if worst < 0.05:
        v = 'REJECT (duplicate of %s, reorders %.4f)' % (
            nn.loc[nn.discordant_vs_nearest.idxmin(), 'nearest_input'], worst)
    elif c.coverage.median() < 0.50:
        v = 'REJECT (coverage %.3f)' % c.coverage.median()
    elif above > len(c) / 2.0:
        v = 'PROPOSE grade A (gain above zero in %d of %d)' % (above, len(c))
    elif clears > len(c) / 2.0:
        g = 'C' if int(c.gain_below_zero.sum()) > len(c) / 2.0 else 'B'
        v = 'PROPOSE grade %s (partial clears the floor in %d of %d, gain above zero in %d)' % (
            g, clears, len(c), above)
    else:
        v = 'HOLD (gain above zero in %d of %d, partial clears in %d)' % (above, len(c), clears)
    LOG('    %-3s (%s) %-34s %s' % (cand['id'], cand['classification_id'], cand['name'], v))

# =============================================================================================
LOG.head('2  THE DIVERGENCES, RESTATED FROM EVIDENCE ALREADY ON DISK')
# =============================================================================================
LOG("""
  Three market-value approvals correspond to classification constructions that classification
  EXCLUDED.  The comparison document states the divergence, so the market-value figures are
  pulled together here rather than re-typed.
""")
R2 = pd.read_csv(os.path.join(M.EVID, 'm14_constructions.csv'))
N2 = pd.read_csv(os.path.join(M.EVID, 'm14_nearest_input.csv'))
for cid, fid, why in [('U1', 'F035', 'excluded from classification on the DIRECTION of its '
                                     'association'),
                      ('U3', 'F097', 'excluded from classification on the DIRECTION of its '
                                     'association'),
                      ('R3', 'F028', 'excluded from classification on DUPLICATION at 7.31%')]:
    c = R2[R2.id == cid].dropna(subset=['rho'])
    n = N2[(N2.id == cid) & N2.nearest_input.notna()]
    LOG('  %s (classification %s) -- %s' % (cid, fid, why))
    LOG('    market value: rho %+.4f, partial %+.4f, nearest approved input reorders %.4f'
        % (c['rho'].median(), c.partial_age_value.median(), n.discordant_vs_nearest.min()))
    LOG('    gain above zero in %d of %d cells, below in %d'
        % (int(c.gain_excludes_zero_above.sum()), len(c), int(c.gain_below_zero.sum())))
    for pos in M.POS:
        s = c[(c.pos == pos) & (c.horizon == 1)]
        if not s.empty:
            LOG('      %-4s +1y rho %+.4f  partial %+.4f  (floor %.4f)'
                % (pos, s['rho'].iloc[0], s.partial_age_value.iloc[0], FLOORS[pos]))
    LOG('')

LOG('m20 complete')
LOG.save()
