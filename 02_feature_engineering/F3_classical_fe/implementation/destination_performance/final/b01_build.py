# -*- coding: utf-8 -*-
"""
b01 -- build the approved single-season representation.

Writes, for each position, the full single-season frame with the approved engineered features
appended.  Raw candidate inputs, targets, identifiers, splits and every other column are carried
through untouched -- this stage ADDS and never removes.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#  the EDA loader `_dp` lives one directory across, not under this one
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    'eda', 'scripts'))

import numpy as np
import pandas as pd

import _dp as D
import _feat as F

FINAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ('data', 'registry', 'inputs', 'decisions', 'evidence'):
    p = os.path.join(FINAL, sub)
    if not os.path.isdir(p):
        os.makedirs(p)

LOG = []


def L(s=''):
    LOG.append(s)
    print(s)


def read_full(objective, pos):
    """The untouched single-season frame -- all rows, including the test split."""
    return pd.read_parquet(os.path.join(D.ENR, 'data', objective, '%s_single.parquet' % pos))


L('b01 -- building the approved single-season representation')
L('=' * 112)
L('')

est = F.fit(read_full)
L('Estimators fitted on DEVELOPMENT ROWS ONLY:')
L('   player-season panel      %6d rows, %5d per-position cells, %5d pooled cells'
  % (est['n_panel'], len(est['panel_pos']), len(est['panel_pool'])))
L('   transfer source rows     %6d rows, %5d per-position cells, %5d pooled cells'
  % (est['n_trans'], len(est['trans_pos']), len(est['trans_pool'])))
L('   proposal 9 valuation medians: %d competition-seasons' % est['n_mv_cells'])
L('')

summary, reg_all, tiers = [], [], []
for pos in D.POS:
    d = read_full('destination_performance', pos)
    n0, c0 = len(d), d.shape[1]
    raw = D.inputs(pos)
    tgt = D.targets(pos)

    feats = F.engineered(pos, d, est)
    cand = [c for c, _, _, k, _, _ in feats if k != 'provenance']
    prov = [c for c, _, _, k, _, _ in feats if k == 'provenance']

    for col, v, prop, kind, formula, src in feats:
        assert col not in d.columns, '%s: %s would overwrite an existing column' % (pos, col)
        d[col] = v

    #  --- registry -------------------------------------------------------------------------
    for col, v, prop, kind, formula, src in feats:
        dev = d['split'] == 'development'
        vv = pd.to_numeric(d.loc[dev, col], errors='coerce')
        reg_all.append(dict(
            pos=pos, column=col, proposal=prop, kind=kind,
            candidate_input=(kind != 'provenance'),
            formula=formula, source_fields=' | '.join(src),
            coverage_dev=float(np.isfinite(vv).mean()),
            coverage_all=float(np.isfinite(pd.to_numeric(d[col], errors='coerce')).mean()),
            min_dev=float(np.nanmin(vv)) if np.isfinite(vv).any() else np.nan,
            median_dev=float(np.nanmedian(vv)) if np.isfinite(vv).any() else np.nan,
            max_dev=float(np.nanmax(vv)) if np.isfinite(vv).any() else np.nan))

    #  --- proposal 5 tier provenance ----------------------------------------------------------
    for col in prov:
        base = col.split('__', 1)[1]
        t = pd.to_numeric(d.loc[d['split'] == 'development', col], errors='coerce')
        tiers.append(dict(pos=pos, metric=base,
                          **{'tier%d' % k: float((t == k).mean()) for k in range(1, 5)},
                          none=float((t == 0).mean())))

    out = os.path.join(FINAL, 'data', 'DP_%s_single.parquet' % pos)
    d.to_parquet(out, index=False)

    io.open(os.path.join(FINAL, 'inputs', '%s_single_inputs.txt' % pos), 'w',
            encoding='utf-8').write('\n'.join(raw + cand) + '\n')

    assert len(cand) == F.EXPECTED[pos], \
        '%s: built %d engineered candidates, approved %d' % (pos, len(cand), F.EXPECTED[pos])
    assert len(raw) == F.RAW[pos], '%s: %d raw inputs, expected %d' % (pos, len(raw), F.RAW[pos])

    summary.append(dict(pos=pos, rows=n0,
                        development=int((d['split'] == 'development').sum()),
                        test=int((d['split'] == 'test').sum()),
                        columns_before=c0, columns_after=d.shape[1],
                        raw_inputs=len(raw), engineered=len(cand), provenance=len(prov),
                        candidate_vector=len(raw) + len(cand), targets=len(tgt)))
    L('%-4s %5d rows (%4d dev / %3d test)  %3d raw + %2d engineered = %3d candidates'
      ' (+%d provenance)' % (pos, n0, summary[-1]['development'], summary[-1]['test'],
                             len(raw), len(cand), len(raw) + len(cand), len(prov)))
    del d

S = pd.DataFrame(summary)
R = pd.DataFrame(reg_all)
T = pd.DataFrame(tiers)
S.to_csv(os.path.join(FINAL, 'BUILD_SUMMARY.csv'), index=False, encoding='utf-8')
R.to_csv(os.path.join(FINAL, 'registry', 'FEATURE_REGISTRY.csv'), index=False, encoding='utf-8')
T.to_csv(os.path.join(FINAL, 'evidence', 'norm_tier_provenance.csv'), index=False,
         encoding='utf-8')

L('')
L('Proposal 5 tier provenance, development rows (median over the metrics of each position):')
L('')
L('   %-5s %9s %9s %9s %9s %9s' % ('pos', 'panel/pos', 'trans/pos', 'panel/pool', 'trans/pool',
                                   'none'))
for pos in D.POS:
    s = T[T['pos'] == pos]
    L('   %-5s %8.1f%% %8.1f%% %8.1f%% %8.1f%% %8.1f%%'
      % (pos, 100 * s.tier1.median(), 100 * s.tier2.median(), 100 * s.tier3.median(),
         100 * s.tier4.median(), 100 * s.none.median()))
L('')
L('Engineered coverage on development rows, by proposal:')
L('')
L('   %-4s %-34s %8s %8s' % ('#', 'construction', 'cov dev', 'cov all'))
cc = R[R.candidate_input].groupby(['proposal']).agg(
    cov_dev=('coverage_dev', 'median'), cov_all=('coverage_all', 'median'))
names = {p: s for p, s, _, _, _, _ in F.PLAN}
for p, r in cc.iterrows():
    L('   %-4d %-34s %8.4f %8.4f' % (p, names[p][:34], r.cov_dev, r.cov_all))
L('')
L('TOTAL: %d raw + %d engineered candidate columns across the four positions'
  % (S.raw_inputs.sum(), S.engineered.sum()))
L('=' * 112)

io.open(os.path.join(FINAL, 'BUILD_LOG.txt'), 'w', encoding='utf-8').write('\n'.join(LOG) + '\n')
print('')
print('wrote final/data/DP_*_single.parquet, registry, inputs, evidence and BUILD_LOG.txt')
