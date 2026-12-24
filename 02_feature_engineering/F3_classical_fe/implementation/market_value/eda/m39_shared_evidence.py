# -*- coding: utf-8 -*-
"""
m39 -- signed evidence for the round-seven shared professional structure.

Round seven decides at the SOURCE-METRIC level and asks for the same shared metrics across
positions.  The existing pool cannot answer that, because it was built per position: `xA per 90`
was measured for midfielders only, `Assists per 90` for defenders only, and the progression and
rate metrics carry one or three operators rather than three everywhere.  A shared structure needs
the same metric measured in every position that proposes it.

**No permutation is run and no floor is computed.**  Round seven removed the floor from the
decision ("Do not require every operator to independently exceed a statistical threshold"), so
what is needed is the signed association and the signed partial association, which are two rank
correlations per cell.  Where a cell was already measured in round four or five, the existing
floor is joined on for the record, and the recomputed rho is CHECKED against the stored one --
288 cells recomputed by different code is a free consistency test of the whole evidence base.

Development data only.  Nothing is fitted, selected, implemented or written to any dataset.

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

LOG = M.Log('_m39.log')
LOG.head('ROUND SEVEN -- SIGNED EVIDENCE FOR THE SHARED PROFESSIONAL STRUCTURE')

MIN_N = 200


def num(f, c):
    """m27's reader, verbatim."""
    if c not in f.columns:
        return np.full(len(f), np.nan)
    v = pd.to_numeric(f[c], errors='coerce').to_numpy(float)
    return np.where(M.valid(f, c).to_numpy(), v, np.nan)


#  the existing evidence, for the floor and for the consistency check
OLD = []
for fn in ('m27_hist_candidates.csv', 'm33_def_group_a.csv'):
    t = pd.read_csv(os.path.join(M.EVID, fn))
    if 'block' in t.columns:
        t = t[t.block == 'professional']
    OLD.append(t[['pos', 'id', 'horizon', 'rho', 'partial_age_value', 'floor',
                  'floor_partial']].assign(source=fn.split('_')[0]))
OLD = pd.concat(OLD, ignore_index=True).drop_duplicates(['pos', 'id', 'horizon'], keep='last')

rows = []
for pos in M.POS:
    d = M.load(pos, 'multi')
    cf = H.cutoff_frame(d, pos)
    age = num(cf, 'age')
    _end = num(cf, 'mv_season_end_eur')
    mvlog = np.log(np.where(_end > 0, _end, np.nan))

    built = C.final_professional(d, pos)
    LOG('  %s -- %d constructions over %d metrics' % (pos, len(built), len(C.final_metrics(pos))))
    for cid, (v, metric, operator) in built.items():
        v = np.asarray(v, float)
        ties = X.tie_mass(v[np.isfinite(v)]) if np.isfinite(v).any() else np.nan
        for h in M.HORIZONS:
            tgt = M.target_mask(d, h).to_numpy()
            y = d['y_%d' % h].to_numpy(float)
            ok = np.isfinite(v) & np.isfinite(y) & tgt
            if ok.sum() < MIN_N:
                continue
            rows.append(dict(
                pos=pos, id=cid, metric=metric, operator=operator, horizon=h,
                n=int(ok.sum()), coverage=float(ok.sum() / max(int(tgt.sum()), 1)),
                rho=M.spearman(v[ok], y[ok]),
                partial_age_value=X.partial_rho(v[ok], y[ok], [age[ok], mvlog[ok]]),
                tie_mass=ties))
    M.unload(pos, 'multi')

R = pd.DataFrame(rows)
R = R.merge(OLD.rename(columns={'rho': 'rho_stored',
                                'partial_age_value': 'partial_stored'}),
            on=['pos', 'id', 'horizon'], how='left')
R['rho_matches_stored'] = np.where(
    R.rho_stored.notna(), (R.rho - R.rho_stored).abs() < 1e-9, pd.NA)
R['partial_matches_stored'] = np.where(
    R.partial_stored.notna(), (R.partial_age_value - R.partial_stored).abs() < 1e-9, pd.NA)
R['previously_measured'] = R.rho_stored.notna()
M.out('m39_shared_evidence.csv', R)

#  per-metric summary: the unit round seven decides on
G = R.groupby(['pos', 'metric']).agg(
    constructions=('id', 'nunique'), cells=('horizon', 'size'),
    n_median=('n', 'median'), coverage=('coverage', 'median'),
    rho_min=('rho', 'min'), rho_max=('rho', 'max'),
    partial_min=('partial_age_value', 'min'), partial_max=('partial_age_value', 'max'),
    abs_partial_median=('partial_age_value', lambda s: s.abs().median()),
    all_positive=('partial_age_value', lambda s: bool((s > 0).all())),
    all_negative=('partial_age_value', lambda s: bool((s < 0).all())),
    previously_measured=('previously_measured', 'sum')).reset_index()
G['one_sign'] = G.all_positive | G.all_negative
M.out('m39_metric_summary.csv', G)

LOG.sec('1  CONSISTENCY WITH THE EXISTING EVIDENCE BASE')
ov = R[R.previously_measured]
LOG('  %d of %d cells were already measured in round four or five.' % (len(ov), len(R)))
if len(ov):
    LOG('  rho matches the stored value on %d of %d; largest deviation %.3e'
        % (int(ov.rho_matches_stored.sum()), len(ov),
           float((ov.rho - ov.rho_stored).abs().max())))
    LOG('  partial matches on %d of %d; largest deviation %.3e'
        % (int(ov.partial_matches_stored.sum()), len(ov),
           float((ov.partial_age_value - ov.partial_stored).abs().max())))
LOG('')

LOG.sec('2  PER-METRIC SIGNED EVIDENCE (the unit round seven decides on)')
LOG(G.to_string(index=False, float_format=lambda v: '%+.4f' % v))
LOG('')

LOG.sec('3  PER-CONSTRUCTION SIGNED EVIDENCE')
for pos in M.POS:
    LOG('')
    LOG('  --- %s ---' % pos)
    t = R[R['pos'] == pos].pivot_table(index=['metric', 'operator'], columns='horizon',
                                       values=['rho', 'partial_age_value'])
    LOG(t.to_string(float_format=lambda v: '%+.4f' % v))
LOG('')
LOG('m39 complete')
LOG.save()
print('m39 complete: %d cells, %d metrics' % (len(R), G.shape[0]))
