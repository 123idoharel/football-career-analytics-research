# -*- coding: utf-8 -*-
"""
m39b -- the pool review round seven asked for.

"Review the existing professional metric pool to ensure that meaningful candidates have not been
unnecessarily excluded."  That cannot be answered from the existing evidence either, for the same
reason m39 exists: a metric proposed for one position was measured for that position only, so
whether it would have carried for another position was never measured rather than measured and
rejected.  This measures every metric that appeared in any earlier proposal, in every position
where the column exists and where the round-seven structure does NOT already carry it, with the
same three operators.

Same instrument as m39: signed Spearman and signed partial Spearman, **no permutation and no
floor**, because round seven removed the floor from the decision.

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

LOG = M.Log('_m39b.log')
LOG.head('ROUND SEVEN -- POOL REVIEW: WHAT ELSE WOULD HAVE CARRIED')

MIN_N = 200

#  every metric that appeared in any earlier proposal or measured-only set
POOL = [
    'Accurate progressive passes, %', 'Key passes per 90', 'Offensive duels won, %',
    'Successful attacking actions per 90', 'Smart passes per 90', 'Progressive runs per 90',
    'Shots per 90', 'Touches in box per 90', 'Interceptions per 90',
    'Successful defensive actions per 90', 'PAdj Interceptions', 'Conceded goals per 90',
    'Average long pass length, m', 'Passes per 90', 'Forward passes per 90', 'Exits per 90',
    'Defensive duels won, %',
]


def num(f, c):
    if c not in f.columns:
        return np.full(len(f), np.nan)
    v = pd.to_numeric(f[c], errors='coerce').to_numpy(float)
    return np.where(M.valid(f, c).to_numpy(), v, np.nan)


rows = []
for pos in M.POS:
    d = M.load(pos, 'multi')
    cf = H.cutoff_frame(d, pos)
    age = num(cf, 'age')
    _end = num(cf, 'mv_season_end_eur')
    mvlog = np.log(np.where(_end > 0, _end, np.nan))
    already = set(C.final_metrics(pos))

    todo = [m for m in POOL if m not in already and H.present(d, m)]
    LOG('  %s -- %d pool metrics to measure: %s' % (pos, len(todo), ', '.join(todo)))
    for m in todo:
        V = H.chrono(d, m)
        hib = m not in C.LOWER_IS_BETTER
        for o in C.FINAL_OPERATORS:
            v = np.asarray(C.op(o, V, hib), float)
            ties = X.tie_mass(v[np.isfinite(v)]) if np.isfinite(v).any() else np.nan
            for h in M.HORIZONS:
                tgt = M.target_mask(d, h).to_numpy()
                y = d['y_%d' % h].to_numpy(float)
                ok = np.isfinite(v) & np.isfinite(y) & tgt
                if ok.sum() < MIN_N:
                    continue
                rows.append(dict(
                    pos=pos, metric=m, operator=o, horizon=h, n=int(ok.sum()),
                    coverage=float(ok.sum() / max(int(tgt.sum()), 1)),
                    rho=M.spearman(v[ok], y[ok]),
                    partial_age_value=X.partial_rho(v[ok], y[ok], [age[ok], mvlog[ok]]),
                    inverted=bool(m in C.LOWER_IS_BETTER), tie_mass=ties))
    M.unload(pos, 'multi')

R = pd.DataFrame(rows)
M.out('m39b_pool_review.csv', R)

G = R.groupby(['pos', 'metric']).agg(
    cells=('horizon', 'size'), n_median=('n', 'median'), coverage=('coverage', 'median'),
    rho_min=('rho', 'min'), rho_max=('rho', 'max'),
    partial_min=('partial_age_value', 'min'), partial_max=('partial_age_value', 'max'),
    abs_partial_median=('partial_age_value', lambda s: s.abs().median()),
    all_positive=('partial_age_value', lambda s: bool((s > 0).all())),
    all_negative=('partial_age_value', lambda s: bool((s < 0).all())),
    inverted=('inverted', 'max')).reset_index()
G['one_sign'] = G.all_positive | G.all_negative
M.out('m39b_pool_summary.csv', G)

#  the comparison that matters: how each pool metric sits against the WEAKEST metric the
#  round-seven structure already carries in that position
S = pd.read_csv(os.path.join(M.EVID, 'm39_metric_summary.csv'))
floor_in = S.groupby('pos').abs_partial_median.min().to_dict()
G['weakest_retained_in_position'] = G['pos'].map(floor_in)
G['stronger_than_weakest_retained'] = G.abs_partial_median > G.weakest_retained_in_position
M.out('m39b_pool_summary.csv', G)

LOG.sec('1  POOL METRICS, BY POSITION')
LOG(G.sort_values(['pos', 'abs_partial_median'], ascending=[True, False])
    .to_string(index=False, float_format=lambda v: '%+.4f' % v))
LOG('')
LOG.sec('2  WHICH WOULD BEAT THE WEAKEST METRIC ALREADY CARRIED')
w = G[G.stronger_than_weakest_retained & G.one_sign]
LOG('  %d of %d pool metrics hold one sign AND exceed the weakest retained metric in their '
    'position.' % (len(w), len(G)))
LOG(w.sort_values('abs_partial_median', ascending=False)
    .to_string(index=False, float_format=lambda v: '%+.4f' % v))
LOG('')
LOG('m39b complete')
LOG.save()
print('m39b complete: %d cells, %d (position, metric) pairs' % (len(R), len(G)))
