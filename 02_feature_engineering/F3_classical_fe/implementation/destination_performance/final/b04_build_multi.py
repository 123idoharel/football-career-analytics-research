# -*- coding: utf-8 -*-
"""
b04 -- build the approved multi-season representation.

The `single` and `multi` settings are DISJOINT row sets: `single` holds the transfers with one
observed source season, `multi` those with two to five.  The multi-season dataset therefore
carries the same approved single-season column definitions, recomputed on its own rows' cutoff
season, plus the approved historical additions.  The single-season datasets are not read for
their rows and are not modified.

Candidate vector per position:

    raw cutoff-season inputs (`<metric>_s1`)   35 / 86 / 86 / 83
    single-season engineered (`fe_*`)          11 / 23 / 26 / 24
    historical additions (`HA*`,`HB*`,`HC*`,`HD*`,`HG*`)   49 / 71 / 71 / 59
    ------------------------------------------------------------------
                                               95 / 180 / 183 / 166

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    'eda', 'scripts'))

import numpy as np
import pandas as pd

import _dp as D
import _feat as F
import _hist as H

FINAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = []


def L(s=''):
    LOG.append(s)
    print(s)


def read_full(objective, pos, setting='single'):
    return pd.read_parquet(os.path.join(D.ENR, 'data', objective,
                                        '%s_%s.parquet' % (pos, setting)))


L('b04 -- building the approved multi-season representation')
L('=' * 112)
L('')

#  The estimators are fitted exactly as in b01, on the SINGLE setting's development rows and the
#  player-season panel.  They are NOT refitted to include multi rows: the proposal-5 norm is
#  reference information about a competition-season, and refitting would change the closed
#  single-season dataset's values.
est = F.fit(read_full)
L('Estimators: reused from the single-season build, unchanged')
L('   player-season panel   %6d rows | transfer source rows %6d | proposal 9 cells %d'
  % (est['n_panel'], est['n_trans'], est['n_mv_cells']))
L('')

summary, reg_all = [], []
for pos in D.POS:
    d = read_full('destination_performance', pos, 'multi')
    n0, c0 = len(d), d.shape[1]
    raw_single = D.inputs(pos)                       # the approved single-season raw inputs
    #  Most approved raw inputs are slotted per observed season, so the cutoff-season column is
    #  `<name>_s1`.  Five are not slotted and carry one value per TRANSFER: the player constants
    #  `height` and `foot`, and the transfer-level `mv_pre_transfer_eur`, `tier_d`, `club_tier_d`.
    #  Those are taken unsuffixed, which is the same single value the single-season stage uses.
    raw_cut, unslotted = [], []
    for c in raw_single:
        if ('%s_s1' % c) in d.columns:
            raw_cut.append('%s_s1' % c)
        elif c in d.columns:
            raw_cut.append(c)
            unslotted.append(c)
        else:
            raise SystemExit('%s: approved raw input %r is absent from the multi frame' % (pos, c))

    #  --- the approved single-season engineered layer, on the cutoff season -------------------
    view = H.cutoff_view(d)
    feats = F.engineered(pos, view, est)
    for col, v, prop, kind, formula, src in feats:
        assert col not in d.columns, '%s: %s would overwrite' % (pos, col)
        d[col] = v
    fe_cand = [c for c, _, _, k, _, _ in feats if k != 'provenance']
    fe_prov = [c for c, _, _, k, _, _ in feats if k == 'provenance']
    assert len(fe_cand) == F.EXPECTED[pos], \
        '%s: %d single-season engineered, approved %d' % (pos, len(fe_cand), F.EXPECTED[pos])

    #  --- the approved historical layer --------------------------------------------------------
    hist = H.historical(pos, d)
    for col, v, block, formula, src in hist:
        assert col not in d.columns, '%s: %s would overwrite' % (pos, col)
        d[col] = v
    h_cand = [c for c, _, _, _, _ in hist]
    assert len(h_cand) == H.EXPECTED[pos], \
        '%s: built %d historical features, approved %d' % (pos, len(h_cand), H.EXPECTED[pos])

    cand = raw_cut + fe_cand + h_cand
    assert len(cand) == H.MULTI_VECTOR[pos], \
        '%s: candidate vector %d, approved %d' % (pos, len(cand), H.MULTI_VECTOR[pos])
    assert len(set(cand)) == len(cand), '%s: duplicate candidate column' % pos

    dev = d['split'] == 'development'
    for col, v, prop, kind, formula, src in feats:
        vv = pd.to_numeric(d.loc[dev, col], errors='coerce')
        reg_all.append(dict(pos=pos, setting='multi', column=col, block='single-season',
                            proposal=prop, kind=kind, candidate_input=(kind != 'provenance'),
                            formula=formula, source_fields=' | '.join(src),
                            coverage_dev=float(np.isfinite(vv).mean())))
    for col, v, block, formula, src in hist:
        vv = pd.to_numeric(d.loc[dev, col], errors='coerce')
        reg_all.append(dict(pos=pos, setting='multi', column=col, block=block,
                            proposal=-1, kind='historical', candidate_input=True,
                            formula=formula, source_fields=' | '.join(src),
                            coverage_dev=float(np.isfinite(vv).mean())))
    for col in raw_cut:
        vv = pd.to_numeric(d.loc[dev, col], errors='coerce')
        reg_all.append(dict(pos=pos, setting='multi', column=col, block='raw cutoff season',
                            proposal=0, kind='raw', candidate_input=True,
                            formula='the approved raw input, cutoff season',
                            source_fields=col, coverage_dev=float(np.isfinite(vv).mean())))

    d.to_parquet(os.path.join(FINAL, 'data', 'DP_%s_multi.parquet' % pos), index=False)
    io.open(os.path.join(FINAL, 'inputs', '%s_multi_inputs.txt' % pos), 'w',
            encoding='utf-8').write('\n'.join(cand) + '\n')

    summary.append(dict(pos=pos, setting='multi', rows=n0,
                        development=int(dev.sum()), test=int((d['split'] == 'test').sum()),
                        columns_before=c0, columns_after=d.shape[1],
                        raw_inputs=len(raw_cut), single_engineered=len(fe_cand),
                        historical=len(h_cand), provenance=len(fe_prov),
                        candidate_vector=len(cand), targets=len(D.targets(pos, 'multi'))))
    L('%-4s %6d rows (%5d dev / %4d test)  %3d raw + %2d engineered + %2d historical = %3d'
      % (pos, n0, summary[-1]['development'], summary[-1]['test'], len(raw_cut), len(fe_cand),
         len(h_cand), len(cand)))
    L('       depth %s | %d raw inputs taken unsuffixed (one value per transfer): %s'
      % (d.loc[dev, 'depth'].value_counts().sort_index().to_dict(), len(unslotted),
         ', '.join(unslotted)))
    del d, view

S = pd.DataFrame(summary)
R = pd.DataFrame(reg_all)
S.to_csv(os.path.join(FINAL, 'BUILD_SUMMARY_MULTI.csv'), index=False, encoding='utf-8')
R.to_csv(os.path.join(FINAL, 'registry', 'FEATURE_REGISTRY_MULTI.csv'), index=False,
         encoding='utf-8')

L('')
L('Historical coverage on development rows, by block:')
L('')
L('   %-22s %8s %8s %8s %8s' % ('block', 'GK', 'DEF', 'MID', 'FWD'))
for blk in ['A economic', 'B1 scoring metric', 'B2 shared vocabulary', 'B3 combined peak',
            'C league level', 'D playing time']:
    cells = []
    for pos in D.POS:
        s = R[(R['pos'] == pos) & (R.block == blk)]
        cells.append(('%.4f' % s.coverage_dev.median()) if len(s) else '-')
    L('   %-22s %8s %8s %8s %8s' % (blk, *cells))
L('')
L('Lowest-coverage historical features:')
for _, r in R[R.kind == 'historical'].nsmallest(6, 'coverage_dev').iterrows():
    L('   %-5s %-28s %.4f' % (r['pos'], r.column[:28], r.coverage_dev))
L('')
L('TOTAL multi-season candidate columns: %d raw + %d engineered + %d historical = %d'
  % (S.raw_inputs.sum(), S.single_engineered.sum(), S.historical.sum(),
     S.candidate_vector.sum()))
L('=' * 112)

io.open(os.path.join(FINAL, 'BUILD_LOG_MULTI.txt'), 'w',
        encoding='utf-8').write('\n'.join(LOG) + '\n')
print('')
print('wrote final/data/DP_*_multi.parquet, inputs, registry and BUILD_LOG_MULTI.txt')
