# -*- coding: utf-8 -*-
"""Hybrid arm driver: run all 24 units, materialise and record."""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
import hrun
import clsfs
import gsel

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))


def _ensure(p):
    os.makedirs(p, exist_ok=True)
    return p


def materialise_mv(r):
    """X for a market-value unit: numeric survivors as-is, categoricals pooled then one-hot."""
    frame, res, sel = r['frame'], r['result'], r['selected']
    idc = [c for c in frame.columns if c in ('obs_id', 'pid', 'depth')]
    parts = [frame[idc].reset_index(drop=True)]
    for v in sel:
        if v in r['unordered']:
            pooled = gsel.apply_pooling(frame[v].to_numpy(), res['pooling'].get(v))
            d = pd.get_dummies(pd.Series(pooled, name=v).astype('object'),
                               prefix=v, prefix_sep='=', drop_first=True, dtype='int8')
            parts.append(d.reset_index(drop=True))
        else:
            parts.append(pd.to_numeric(frame[v], errors='coerce')
                         .astype('float64').reset_index(drop=True).rename(v))
    return pd.concat(parts, axis=1)


def materialise_cls(r):
    frame, sel = r['frame'], r['selection']
    idc = [c for c in frame.columns if c in ('obs_id', 'pid', 'depth')]
    X = clsfs.transform(frame, sel)
    return pd.concat([frame[idc].reset_index(drop=True), X.reset_index(drop=True)], axis=1)


def main():
    t0 = time.time()
    rows, allsel, allrel, allred = [], [], [], []
    for key in hprep.units():
        r = hrun.run(key)
        sub = hprep.SCOPE.sub(key)
        d = _ensure(os.path.join(OUT, sub))
        frame = r['frame']
        idc = [c for c in frame.columns if c in ('obs_id', 'pid', 'depth')]
        mv = key.startswith('market_value')
        X = materialise_mv(r) if mv else materialise_cls(r)
        y = frame[idc + r['targets']]
        X.to_parquet(os.path.join(d, 'selected.parquet'), index=False)
        y.to_parquet(os.path.join(d, 'targets.parquet'), index=False)

        # ---- per-unit records
        orig = set(pd.read_csv(os.path.join(hprep.POOLS, sub, 'candidates.csv'))
                   .query("group == 'orig'")['feature'])
        sf = pd.DataFrame({'feature': r['selected']})
        sf['origin'] = np.where(sf['feature'].isin(orig), 'orig', 'gen')
        sf['kind'] = np.where(sf['feature'].isin(r['unordered']), 'unordered', 'numeric')
        sf.to_csv(os.path.join(d, 'selected_features.csv'), index=False, encoding='utf-8-sig')
        r['recode'].to_csv(os.path.join(d, 'recoding.csv'), index=False, encoding='utf-8-sig')

        if mv:
            rel = r['result']['relevance'].reset_index()
            red = pd.DataFrame(r['result']['decisions'])
            json.dump(r['result']['pooling'], open(os.path.join(d, 'pooling.json'), 'w',
                                                   encoding='utf-8'), indent=1, default=str)
            r['measures'].to_csv(os.path.join(d, 'measures.csv'), index=False,
                                 encoding='utf-8-sig')
            pd.DataFrame(r['result']['records']).to_csv(os.path.join(d, 'decisions.csv'),
                                                        index=False, encoding='utf-8-sig')
            parked = 0
        else:
            s = r['selection']
            rel = s.relevance.copy()
            red = s.removals.copy()
            cat = s.categorical
            if hasattr(cat, 'to_csv'):
                cat.to_csv(os.path.join(d, 'categorical.csv'), index=False,
                           encoding='utf-8-sig')
            else:
                json.dump(cat, open(os.path.join(d, 'categorical.json'), 'w',
                                    encoding='utf-8'), indent=1, default=str)
            s.parked.to_csv(os.path.join(d, 'parked.csv'), index=False, encoding='utf-8-sig')
            json.dump(s.to_dict(), open(os.path.join(d, 'spec.json'), 'w', encoding='utf-8'),
                      indent=1, default=str)
            parked = len(s.parked)
        rel.to_csv(os.path.join(d, 'relevance.csv'), index=False, encoding='utf-8-sig')
        red.to_csv(os.path.join(d, 'redundancy.csv'), index=False, encoding='utf-8-sig')

        for fr, bag in ((rel, allrel), (red, allred), (sf, allsel)):
            f = fr.copy(); f.insert(0, 'unit', key); bag.append(f)

        rows.append(dict(unit=key, dir=sub, rows=len(frame), candidates=len(r['cands']),
                         selected_variables=len(r['selected']),
                         feature_columns=r['n_columns'],
                         orig=int((sf['origin'] == 'orig').sum()),
                         gen=int((sf['origin'] == 'gen').sum()),
                         removed_redundant=len(red), parked=parked,
                         targets=len(r['targets']), seconds=round(r['seconds'], 2)))
        print('  %-30s cand %3d -> vars %3d (orig %3d / gen %3d), cols %3d  [%.1fs]'
              % (key, len(r['cands']), len(r['selected']),
                 rows[-1]['orig'], rows[-1]['gen'], r['n_columns'], r['seconds']))

    S = pd.DataFrame(rows)
    S.to_csv(os.path.join(OUT, 'HYBRID_SUMMARY.csv'), index=False, encoding='utf-8-sig')
    pd.concat(allsel, ignore_index=True).to_csv(
        os.path.join(OUT, 'HYBRID_SELECTED_FEATURES.csv'), index=False, encoding='utf-8-sig')
    pd.concat(allrel, ignore_index=True).to_csv(
        os.path.join(OUT, 'HYBRID_RELEVANCE.csv'), index=False, encoding='utf-8-sig')
    pd.concat(allred, ignore_index=True).to_csv(
        os.path.join(OUT, 'HYBRID_REDUNDANCY.csv'), index=False, encoding='utf-8-sig')
    print()
    print('TOTAL  candidates %s -> selected variables %s (orig %s / gen %s), columns %s'
          % tuple(format(S[c].sum(), ',') for c in
                  ['candidates', 'selected_variables', 'orig', 'gen', 'feature_columns']))
    print('elapsed %.1f min' % ((time.time() - t0) / 60))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
