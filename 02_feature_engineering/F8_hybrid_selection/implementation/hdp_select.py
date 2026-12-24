# -*- coding: utf-8 -*-
"""Destination performance, hybrid arm: apply the APPROVED classical dp methodology.

    relevance : |Spearman| >= 0.100 OR bias-corrected correlation ratio >= 0.100, for AT
                LEAST ONE destination-performance target (the `any` rule)
    redundancy: Pearson |r| >= 0.90, the established five-step retention rule
    output    : ONE shared feature vector per position and history setting, across all of
                that unit's targets

The approved implementation is reused, not reimplemented. `g00_stats.eta_corrected`,
`g00_stats.feature_groups`, `_dp.num`, `_dp.spearman` and `gsel` are imported from the
classical trees, so no difference in retention can come from a second implementation of the
statistics. The measurement loop mirrors `s01_measures.py` and the selection call mirrors
`s04_select.select_pool`.

`s04_select.py` is NOT imported: it executes its whole pipeline at import time and would
overwrite the classical objective's own evidence and data. Its `select_pool` is a thin
wrapper over `gsel.select`, and that call is reproduced here argument for argument.

ONE adaptation, forced by the pool and documented:
    The classical dp pool held exactly two unordered categoricals, `foot` and `pos_primary`,
    so `s01.is_cat` hard-codes them. The hybrid pool holds 27 non-numeric candidates, almost
    all MALMAS band constructions. The approved CATEGORICAL PROCEDURE - pool levels held by
    fewer than ten players, screen by the correlation ratio alone, one-hot encode after
    selection - is applied to every one of them. That is the approved handling applied to the
    features that are categorical, not a new rule. Treating them as numeric instead would
    hand a string column to the numeric path and leave BOTH measures undefined, silently
    dropping them - exactly the failure the classical author warns about in `is_cat`.
    The two datetime candidates are converted to elapsed days before each row's own exact
    `transfer_cutoff`, for the same reason: left as datetimes they would be silently dropped.

Development rows only. Writes exclusively into hybrid/out/dp/.
"""
from __future__ import annotations

import io
import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
from hprep import ROOT

S2 = os.path.join(ROOT, 'stage_02_classical')
DPROOT = os.path.join(S2, 'destination_performance')
MVSEL = os.path.join(S2, 'market_value', 'final', 'selection', 'scripts')
for p in (os.path.join(DPROOT, 'eda', 'scripts'), MVSEL):
    if p not in sys.path:
        sys.path.insert(0, p)

import _dp as D                                                   # noqa: E402
import g00_stats as G                                             # noqa: E402
import gsel                                                       # noqa: E402

THRESHOLD = 0.100          # APPROVED 2026-12-24, the dp objective's own threshold
REDUNDANCY = gsel.REDUNDANCY
LADDER = [0.100, 0.085, 0.070, 0.050]

POOLS = os.path.join(ROOT, 'stage_03_advanced', 'outputs', 'selection', 'llm_select',
                     'data', 'dp')
SRC = os.path.join(ROOT, 'stage_01_data_construction', 'data', 'destination_performance')
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                                   'out', 'dp'))
SELOUT = os.path.join(OUT, 'selection')
os.makedirs(SELOUT, exist_ok=True)
UNITS = [('GK_s', 'GK', 'single'), ('DEF_s', 'DEF', 'single'), ('MID_s', 'MID', 'single'),
         ('FWD_s', 'FWD', 'single'), ('GK_m', 'GK', 'multi'), ('DEF_m', 'DEF', 'multi'),
         ('MID_m', 'MID', 'multi'), ('FWD_m', 'FWD', 'multi')]
SRCNAME = {'single': 'single', 'multi': 'multi'}
DATES = ('tm_prior_max_fee_date_s1', 'tm_prior_last_paid_date_s1')


def load_unit(u, pos, setting):
    """Pool + targets + the approved representations. Development rows only."""
    d = os.path.join(POOLS, u)
    X = pd.read_parquet(os.path.join(d, 'candidates.parquet'))
    y = pd.read_parquet(os.path.join(d, 'targets.parquet'))
    idc = [c for c in X.columns if c in ('obs_id', 'pid')]
    cand = [c for c in X.columns if c not in idc]
    recode = []
    dts = [c for c in cand if pd.api.types.is_datetime64_any_dtype(X[c])]
    if dts:
        s = pd.read_parquet(os.path.join(SRC, '%s_%s.parquet' % (pos, SRCNAME[setting])),
                            columns=['obs_id', 'transfer_cutoff'])
        cut = X[['obs_id']].merge(s, on='obs_id', how='left')['transfer_cutoff']
        assert cut.notna().all(), '%s: transfer_cutoff did not join for every row' % u
        for c in dts:
            days = (cut - pd.to_datetime(X[c], errors='coerce')).dt.days.astype('float64')
            days[days < 0] = np.nan
            X[c] = days
            recode.append(dict(unit=u, feature=c,
                               treatment='datetime -> elapsed days before transfer_cutoff',
                               n_valid=int(X[c].notna().sum())))
    catcols = [c for c in cand if not pd.api.types.is_numeric_dtype(X[c])]
    for c in catcols:
        X[c] = X[c].astype('object')
        recode.append(dict(unit=u, feature=c,
                           treatment='unordered categorical (approved dp procedure)',
                           n_valid=int(X[c].notna().sum())))
    frame = X.merge(y, on=idc, how='inner')
    assert len(frame) == len(X), '%s: target join changed the row count' % u
    tgts = [c for c in y.columns if c not in idc]
    return frame, cand, catcols, tgts, pd.DataFrame(recode)


def measure(frame, cand, catcols, tgts):
    """One row per (variable, target) with abs_rho and eta - mirrors s01_measures.py."""
    plan = gsel.pooling_plan(frame, catcols, 'pid') if catcols else {}
    rows = []
    for c in cand:
        cat = c in catcols
        if cat:
            vals = gsel.apply_pooling(frame[c], plan[c]) if c in plan \
                else frame[c].to_numpy()
            x = None
        else:
            vals = None
            x = D.num(frame[c])
        for t in tgts:
            yv = D.num(frame[t])
            if cat:
                arho = np.nan                 # undefined for an unordered categorical
                g = G.feature_groups(vals, True)
            else:
                arho = abs(D.spearman(x, yv)[0])
                g = G.feature_groups(x, False)
            if g is None:
                eta = np.nan
            else:
                m = np.isfinite(yv) & pd.notna(pd.Series(g))
                eta = (G.eta_corrected(np.asarray(g)[m], yv[m])[0]
                       if m.sum() >= 3 * G.BINS else np.nan)
            rows.append(dict(variable=c, target=t[2:], abs_rho=arho, eta=eta,
                             is_categorical=cat))
    return pd.DataFrame(rows), plan


def select(frame, cand, meas, tgts, catcols, threshold=THRESHOLD):
    """Reproduces s04_select.select_pool argument for argument."""
    return gsel.select(frame, cand, meas[['variable', 'abs_rho', 'eta']], tgts,
                       categorical=catcols, id_col='pid', threshold=threshold)


def materialise(frame, sel, res, catcols, tgts):
    idc = [c for c in frame.columns if c in ('obs_id', 'pid')]
    parts = [frame[idc].reset_index(drop=True)]
    for v in sel:
        if v in catcols:
            pooled = gsel.apply_pooling(frame[v].to_numpy(), res['pooling'].get(v))
            parts.append(pd.get_dummies(pd.Series(pooled, name=v).astype('object'),
                                        prefix=v, prefix_sep='=', drop_first=True,
                                        dtype='int8').reset_index(drop=True))
        else:
            parts.append(pd.to_numeric(frame[v], errors='coerce').astype('float64')
                         .reset_index(drop=True).rename(v))
    X = pd.concat(parts, axis=1)
    return X, frame[idc + tgts].reset_index(drop=True)


def main():
    t0 = time.time()
    TAX = pd.read_csv(os.path.join(OUT, '..', 'TAXONOMY_dp_assignments.csv')) \
        if os.path.exists(os.path.join(OUT, '..', 'TAXONOMY_dp_assignments.csv')) else None
    summary, allsel, allrel, alldec, allrec, allmeas, sens = [], [], [], [], [], [], []
    for u, pos, setting in UNITS:
        frame, cand, catcols, tgts, recode = load_unit(u, pos, setting)
        meas, plan = measure(frame, cand, catcols, tgts)
        res = select(frame, cand, meas, tgts, catcols)
        sel = [c for c in cand if c in set(res['selected'])]        # candidate order
        X, Y = materialise(frame, sel, res, catcols, tgts)
        d = os.path.join(SELOUT, u)
        os.makedirs(d, exist_ok=True)
        X.to_parquet(os.path.join(d, 'selected.parquet'), index=False)
        Y.to_parquet(os.path.join(d, 'targets.parquet'), index=False)
        io.open(os.path.join(d, 'selected_features.txt'), 'w',
                encoding='utf-8').write('\n'.join(sel) + '\n')
        meas.to_csv(os.path.join(d, 'measures.csv'), index=False, encoding='utf-8-sig')
        rel = res['relevance'].reset_index()
        rel.to_csv(os.path.join(d, 'relevance.csv'), index=False, encoding='utf-8-sig')
        dec = pd.DataFrame(res['decisions'])
        dec.to_csv(os.path.join(d, 'redundancy.csv'), index=False, encoding='utf-8-sig')
        pd.DataFrame(res['records']).to_csv(os.path.join(d, 'decisions.csv'), index=False,
                                            encoding='utf-8-sig')
        json.dump(res['pooling'], open(os.path.join(d, 'pooling.json'), 'w',
                                       encoding='utf-8'), indent=1, default=str)
        recode.to_csv(os.path.join(d, 'recoding.csv'), index=False, encoding='utf-8-sig')

        cl = pd.read_csv(os.path.join(POOLS, u, 'candidates.csv'))
        orig = set(cl[cl['group'] == 'orig']['feature'])
        sf = pd.DataFrame({'feature': sel})
        sf['origin'] = np.where(sf['feature'].isin(orig), 'orig', 'gen')
        sf['kind'] = np.where(sf['feature'].isin(catcols), 'unordered', 'numeric')
        sf.to_csv(os.path.join(d, 'selected_features.csv'), index=False,
                  encoding='utf-8-sig')
        nenc, encdet = gsel.encoded_columns(sel, res['pooling'], categorical=catcols)
        idc = [c for c in X.columns if c in ('obs_id', 'pid')]
        assert len([c for c in X.columns if c not in idc]) == nenc, u

        # --- threshold sensitivity at the APPROVED `any` rule, from the same measures
        for th in LADDER:
            r2 = select(frame, cand, meas, tgts, catcols, threshold=th)
            sens.append(dict(unit=u, pos=pos, setting=setting, rule='any', threshold=th,
                             candidates=len(cand), relevant=len(r2['relevant']),
                             selected=len(r2['selected'])))

        for fr, bag in ((sf, allsel), (rel, allrel), (dec, alldec), (recode, allrec),
                        (meas, allmeas)):
            f = fr.copy()
            if 'unit' not in f.columns:
                f.insert(0, 'unit', u)
            bag.append(f)
        summary.append(dict(unit=u, pos=pos, setting=setting, rows=len(frame),
                            players=int(frame['pid'].nunique()),
                            candidates=len(cand),
                            orig_pool=int((cl['group'] == 'orig').sum()),
                            gen_pool=int((cl['group'] == 'gen').sum()),
                            categorical_candidates=len(catcols),
                            targets=len(tgts), relevant=len(res['relevant']),
                            selected=len(sel),
                            orig=int((sf['origin'] == 'orig').sum()),
                            gen=int((sf['origin'] == 'gen').sum()),
                            categorical_selected=int((sf['kind'] == 'unordered').sum()),
                            encoded_columns=int(nenc),
                            removed_redundant=len(dec),
                            seconds=round(time.time() - t0, 1)))
        print('  %-6s %3d candidates -> %3d relevant -> %3d selected '
              '(orig %3d / gen %3d) -> %3d columns  [%d targets]'
              % (u, len(cand), len(res['relevant']), len(sel),
                 summary[-1]['orig'], summary[-1]['gen'], nenc, len(tgts)))

    S = pd.DataFrame(summary)
    S.to_csv(os.path.join(SELOUT, 'DP_SELECTION_SUMMARY.csv'), index=False,
             encoding='utf-8-sig')
    for n, b in (('DP_SELECTED_FEATURES.csv', allsel), ('DP_RELEVANCE.csv', allrel),
                 ('DP_REDUNDANCY.csv', alldec), ('DP_RECODING_LOG.csv', allrec),
                 ('DP_MEASURES.csv', allmeas)):
        pd.concat(b, ignore_index=True).to_csv(os.path.join(SELOUT, n), index=False,
                                               encoding='utf-8-sig')
    pd.DataFrame(sens).to_csv(os.path.join(SELOUT, 'DP_THRESHOLD_SENSITIVITY.csv'),
                              index=False, encoding='utf-8-sig')
    print()
    print('TOTAL %d candidates -> %d relevant -> %d selected (orig %d / gen %d) -> %d columns'
          % (S['candidates'].sum(), S['relevant'].sum(), S['selected'].sum(),
             S['orig'].sum(), S['gen'].sum(), S['encoded_columns'].sum()))
    print('elapsed %.1f min' % ((time.time() - t0) / 60))
    return S


if __name__ == '__main__':
    main()
