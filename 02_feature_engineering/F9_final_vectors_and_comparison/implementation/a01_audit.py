# -*- coding: utf-8 -*-
"""a01 -- completion and integrity audit over 3 objectives x 3 approaches x 8 units.

Checks that every experimental cell has a selected feature vector, a computed dataset and
aligned targets, and records the Development / Test materialisation state separately. Nothing
is written outside feature_engineering_research/.
"""
from __future__ import annotations

import io
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.dirname(HERE)
FR = os.path.dirname(RDIR)
FE = os.path.join(FR, 'feature_engineering')
S1 = os.path.join(FE, 'stage_01_data_construction', 'data')
S2 = os.path.join(FE, 'stage_02_classical')
S3 = os.path.join(FE, 'stage_03_advanced')
HY = os.path.join(FE, 'hybrid')
TAB = os.path.join(RDIR, 'tables')
os.makedirs(TAB, exist_ok=True)

OBJ = [('classification_A', 'cA', 'clsA'), ('classification_B', 'cB', 'clsB'),
       ('market_value', 'mv', 'mv'), ('destination_performance', 'dp', 'DP')]
POS = ['GK', 'DEF', 'MID', 'FWD']
SET = ['single', 'multi']


def nfeat(path, idcols=('obs_id', 'pid', 'depth', 'split', 'player_name')):
    try:
        import pyarrow.parquet as pq
        cols = pq.ParquetFile(path).schema.names
    except Exception:
        cols = list(pd.read_parquet(path).columns)
    return len(cols), [c for c in cols if c not in idcols]


def nrows(path):
    try:
        import pyarrow.parquet as pq
        return pq.ParquetFile(path).metadata.num_rows
    except Exception:
        return len(pd.read_parquet(path))


# ---- authoritative classical dimension tables, loaded once ------------------------
CC = pd.read_csv(os.path.join(S2, 'career_classification', 'feature_selection', 'final',
                              'decide', 'dims.csv'), encoding='utf-8-sig')
MV = pd.read_csv(os.path.join(S2, 'market_value', 'final', 'selection', 'selected',
                              'SELECTION_SUMMARY.csv'))
DP = pd.read_csv(os.path.join(S2, 'destination_performance', 'selection', 'selected',
                              'SELECTION_SUMMARY.csv'))


def classical(obj, code, pre, pos, setting):
    """Candidates / relevant / selected variables / encoded columns, from the objective's own
    authoritative dimension table -- NOT by counting registry rows, which also carry metadata.
    """
    if obj in ('classification_A', 'classification_B'):
        r = CC[(CC['dataset'] == '%s_%s_%s' % (pre, pos, setting))]
        if not len(r):
            return (None,) * 4
        r = r.iloc[0]
        return (int(r['candidates']), int(r['cand_relevant']), int(r['cand_final']),
                int(r['col_final']))
    if obj == 'market_value':
        r = MV[(MV['pos'] == pos) & (MV['setting'] == setting)]
        if not len(r):
            return (None,) * 4
        r = r.iloc[0]
        return (int(r['candidates']), int(r['relevant']), int(r['selected_variables']),
                int(r['encoded_columns']))
    r = DP[(DP['pos'] == pos) & (DP['setting'] == setting)]
    if not len(r):
        return (None,) * 4
    r = r.iloc[0]
    return (int(r['candidates']), int(r['relevant']), int(r['selected']),
            int(r['encoded_columns']))


def classical_paths(obj, code, pre, pos, setting):
    """The preserved selected-vector list and computed dataset for the classical approach."""
    if obj in ('classification_A', 'classification_B'):
        b = os.path.join(S2, 'career_classification', 'feature_selection', 'final')
        return (os.path.join(b, 'reg', 'REG_%s_%s_%s.csv' % (pre, pos, setting)),
                os.path.join(b, 'data', '%s_%s_%s.parquet' % (pre, pos, setting)))
    if obj == 'market_value':
        b = os.path.join(S2, 'market_value', 'final', 'selection', 'selected')
        return (os.path.join(b, 'inputs', 'SELIN_mv_%s_%s.txt' % (pos, setting)),
                os.path.join(b, 'data', 'SEL_mv_%s_%s.parquet' % (pos, setting)))
    b = os.path.join(S2, 'destination_performance', 'selection')
    return (os.path.join(b, 'selected', '%s_%s_selected.txt' % (pos, setting)),
            os.path.join(b, 'data', 'DPSEL_%s_%s.parquet' % (pos, setting)))


def main():
    rows, notes = [], []
    for obj, code, pre in OBJ:
        for setting in SET:
            for pos in POS:
                u = '%s_%s' % (pos, setting[0])
                # ---------------- source population / split
                src = os.path.join(S1, obj, '%s_%s.parquet' % (pos, setting))
                dev = test = None
                if os.path.exists(src):
                    sp = pd.read_parquet(src, columns=['split'])['split'].value_counts()
                    dev, test = int(sp.get('development', 0)), int(sp.get('test', 0))
                # ---------------- classical
                ccand, crel, cn, ccol = classical(obj, code, pre, pos, setting)
                creg, cdat = classical_paths(obj, code, pre, pos, setting)
                crow = nrows(cdat) if os.path.exists(cdat) else None
                # ---------------- innovative (MALMAS -> LLM SELECT)
                mal = os.path.join(S3, 'outputs', 'malmas', code, u, 'features.parquet')
                mgen = nfeat(mal)[1] if os.path.exists(mal) else None
                lsd = os.path.join(S3, 'outputs', 'selection', 'llm_select', 'final', code, u)
                lsf = os.path.join(lsd, 'selected_features.csv')
                lsp = os.path.join(lsd, 'selected.parquet')
                lst = os.path.join(lsd, 'targets.parquet')
                ln = len(pd.read_csv(lsf)) if os.path.exists(lsf) else None
                # ---------------- pre-selection pool (shared by innovative and hybrid)
                pool = os.path.join(S3, 'outputs', 'selection', 'llm_select', 'data', code, u,
                                    'candidates.csv')
                pc = pd.read_csv(pool) if os.path.exists(pool) else None
                # ---------------- hybrid
                if obj == 'destination_performance':
                    hyd = os.path.join(HY, 'out', 'dp', 'selection', u)
                else:
                    hyd = os.path.join(HY, 'out', code, u)
                hyf = os.path.join(hyd, 'selected_features.csv')
                hyp = os.path.join(hyd, 'selected.parquet')
                hyt = os.path.join(hyd, 'targets.parquet')
                hn = len(pd.read_csv(hyf)) if os.path.exists(hyf) else None

                rows.append(dict(
                    objective=obj, position=pos, setting=setting, unit=u,
                    source_rows=(dev + test) if dev is not None else None,
                    development=dev, test=test,
                    classical_vector=os.path.exists(creg),
                    classical_dataset=os.path.exists(cdat),
                    classical_candidates=ccand, classical_relevant=crel,
                    classical_selected=cn, classical_columns=ccol,
                    classical_dataset_rows=crow,
                    malmas_generated=len(mgen) if mgen is not None else None,
                    pool_candidates=len(pc) if pc is not None else None,
                    pool_orig=int((pc['group'] == 'orig').sum()) if pc is not None else None,
                    pool_gen=int((pc['group'] == 'gen').sum()) if pc is not None else None,
                    llmselect_vector=os.path.exists(lsf),
                    llmselect_dataset=os.path.exists(lsp),
                    llmselect_targets=os.path.exists(lst),
                    llmselect_selected=ln,
                    llmselect_dataset_rows=nrows(lsp) if os.path.exists(lsp) else None,
                    hybrid_vector=os.path.exists(hyf),
                    hybrid_dataset=os.path.exists(hyp),
                    hybrid_targets=os.path.exists(hyt),
                    hybrid_selected=hn,
                    hybrid_dataset_rows=nrows(hyp) if os.path.exists(hyp) else None))
    A = pd.DataFrame(rows)
    A.to_csv(os.path.join(TAB, 'T01_completion_audit.csv'), index=False,
             encoding='utf-8-sig')

    pd.set_option('display.width', 260)
    print('=== cells: %d objectives x %d positions x %d settings = %d ==='
          % (len(OBJ), len(POS), len(SET), len(A)))
    print()
    print('=== presence of the three approaches ===')
    pres = A.groupby('objective').agg(
        units=('unit', 'size'),
        classical_vec=('classical_vector', 'sum'), classical_data=('classical_dataset', 'sum'),
        llm_vec=('llmselect_vector', 'sum'), llm_data=('llmselect_dataset', 'sum'),
        llm_tgt=('llmselect_targets', 'sum'),
        hyb_vec=('hybrid_vector', 'sum'), hyb_data=('hybrid_dataset', 'sum'),
        hyb_tgt=('hybrid_targets', 'sum')).reset_index()
    print(pres.to_string(index=False))
    print()
    print('=== selected-variable counts by objective and approach ===')
    cnt = A.groupby('objective').agg(
        pool_orig=('pool_orig', 'sum'), pool_gen=('pool_gen', 'sum'),
        pool=('pool_candidates', 'sum'),
        classical_cand=('classical_candidates', 'sum'),
        classical=('classical_selected', 'sum'),
        llm_select=('llmselect_selected', 'sum'),
        hybrid=('hybrid_selected', 'sum')).reset_index()
    print(cnt.to_string(index=False))
    print()
    print('=== Development / Test materialisation ===')
    dt = A.groupby('objective').agg(
        source=('source_rows', 'sum'), development=('development', 'sum'),
        test=('test', 'sum'), llm_rows=('llmselect_dataset_rows', 'sum'),
        hybrid_rows=('hybrid_dataset_rows', 'sum'),
        classical_rows=('classical_dataset_rows', 'sum')).reset_index()
    dt['innovative_is_dev_only'] = dt['llm_rows'] == dt['development']
    dt['hybrid_is_dev_only'] = dt['hybrid_rows'] == dt['development']
    dt['classical_has_both'] = dt['classical_rows'] == dt['source']
    print(dt.to_string(index=False))
    print()
    miss = A[~(A['classical_vector'] & A['classical_dataset'] & A['llmselect_vector']
               & A['llmselect_dataset'] & A['hybrid_vector'] & A['hybrid_dataset'])]
    print('cells missing any artefact:', len(miss))
    if len(miss):
        print(miss[['objective', 'unit']].to_string(index=False))
    print()
    print('TOTALS  pool %d (orig %d / gen %d) | classical %d | LLM SELECT %d | hybrid %d'
          % (A['pool_candidates'].sum(), A['pool_orig'].sum(), A['pool_gen'].sum(),
             A['classical_selected'].sum(), A['llmselect_selected'].sum(),
             A['hybrid_selected'].sum()))
    print('MALMAS generated features materialised: %d' % A['malmas_generated'].sum())
    print('Test rows with no generated value: %d of %d source rows'
          % (A['test'].sum(), A['source_rows'].sum()))
    return A


if __name__ == '__main__':
    main()
