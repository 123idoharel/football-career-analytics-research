# -*- coding: utf-8 -*-
"""Destination performance: verify the eight PRE-SELECTION candidate vectors.

These are the pools that ENTERED LLM SELECT - the approved original predictors combined
with the materialised MALMAS features, after duplicate removal - not what LLM SELECT chose.
Nothing here selects, encodes or transforms anything: the classical statistical selection
methodology for destination performance has not been approved, so no representation
decision is taken either. This is a readiness statement only.

Writes exclusively into hybrid/out/dp/.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
from hprep import ROOT

S3 = os.path.join(ROOT, 'stage_03_advanced')
POOLS = os.path.join(S3, 'outputs', 'selection', 'llm_select', 'data', 'dp')
FINAL = os.path.join(S3, 'outputs', 'selection', 'llm_select', 'final', 'dp')
MALMAS = os.path.join(S3, 'outputs', 'malmas', 'dp')
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                                   'out', 'dp'))
os.makedirs(OUT, exist_ok=True)
UNITS = ['GK_s', 'GK_m', 'DEF_s', 'DEF_m', 'MID_s', 'MID_m', 'FWD_s', 'FWD_m']
MU = {'GK_s': 'GK/single', 'GK_m': 'GK/multi', 'DEF_s': 'DEF/single', 'DEF_m': 'DEF/multi',
      'MID_s': 'MID/single', 'MID_m': 'MID/multi', 'FWD_s': 'FWD/single', 'FWD_m': 'FWD/multi'}


def main():
    REG = pd.read_csv(os.path.join(S3, 'outputs', 'REGISTRY.csv'))
    REG = REG[REG['objective'] == 'destination_performance'].set_index('cell')
    rows, nonnum, miss, defs_rows = [], [], [], []
    for u in UNITS:
        d = os.path.join(POOLS, u)
        X = pd.read_parquet(os.path.join(d, 'candidates.parquet'))
        y = pd.read_parquet(os.path.join(d, 'targets.parquet'))
        cl = pd.read_csv(os.path.join(d, 'candidates.csv'))
        de = pd.read_csv(os.path.join(d, 'descriptions.csv'))
        dup = pd.read_csv(os.path.join(d, 'duplicates_removed.csv'))
        cell = 'destination_performance/' + MU[u]
        idc = [c for c in X.columns if c in ('obs_id', 'pid', 'depth')]
        cands = [c for c in X.columns if c not in idc]
        tg = [c for c in y.columns if c not in idc]

        # --- dtypes / representation inventory (recorded, NOT decided)
        for c in cands:
            k = ('datetime' if pd.api.types.is_datetime64_any_dtype(X[c])
                 else 'numeric' if pd.api.types.is_numeric_dtype(X[c])
                 else 'non-numeric')
            if k != 'numeric':
                nonnum.append(dict(unit=u, feature=c, kind=k,
                                   distinct=int(X[c].nunique(dropna=True)),
                                   coverage=round(float(X[c].notna().mean()), 4),
                                   levels=';'.join(map(str, sorted(
                                       X[c].dropna().unique())[:12])) if k == 'non-numeric'
                                   else ''))
        cov = X[cands].notna().mean()
        for c in cov[cov < 0.5].index:
            miss.append(dict(unit=u, feature=c, coverage=round(float(cov[c]), 4)))
        allnan = [c for c in cands if X[c].isna().all()]
        const = [c for c in cands if X[c].nunique(dropna=True) <= 1]

        # --- definitions
        described = set(de['feature'])
        undescribed = sorted(set(cands) - described)
        generic = int((de['source'] == 'generic_fallback').sum()) \
            if 'source' in de.columns else 0
        defs_rows.append(de.assign(unit=u))

        # --- MALMAS side
        mdir = os.path.join(MALMAS, u)
        feats = pd.read_parquet(os.path.join(mdir, 'features.parquet'))
        prov = pd.read_csv(os.path.join(mdir, 'provenance.csv'))
        midc = [c for c in feats.columns if c in ('obs_id', 'pid', 'depth')]
        gen_in_parquet = len([c for c in feats.columns if c not in midc])

        # --- what LLM SELECT later chose (to prove these pools are the INPUT)
        fsel = os.path.join(FINAL, u, 'selected_features.csv')
        n_sel = len(pd.read_csv(fsel)) if os.path.exists(fsel) else None

        # --- target alignment
        aligned = (len(X) == len(y)
                   and bool((X[idc].reset_index(drop=True).values
                             == y[idc].reset_index(drop=True).values).all()))
        tcomplete = {c: round(float(y[c].notna().mean()), 6) for c in tg}
        worst = min(tcomplete.values()) if tcomplete else np.nan

        # --- leakage
        leak = sorted(set(cands) & set(y.columns))

        rows.append(dict(
            unit=u, cell=cell, rows=len(X), players=int(X['pid'].nunique()),
            rows_per_player=round(len(X) / max(X['pid'].nunique(), 1), 3),
            identity=';'.join(idc), key_unique=not X[idc].duplicated().any(),
            orig=int((cl['group'] == 'orig').sum()), gen=int((cl['group'] == 'gen').sum()),
            candidates=len(cands), candidates_csv=len(cl),
            duplicates_removed=len(dup),
            registry_generated=int(REG.loc[cell, 'features']),
            malmas_parquet_generated=gen_in_parquet,
            provenance_rows=len(prov),
            described=len(set(cands) & described), undescribed=len(undescribed),
            generic_descriptions=generic,
            numeric=sum(1 for c in cands if pd.api.types.is_numeric_dtype(X[c])),
            datetime=sum(1 for c in cands
                         if pd.api.types.is_datetime64_any_dtype(X[c])),
            non_numeric=sum(1 for c in cands
                            if not pd.api.types.is_numeric_dtype(X[c])
                            and not pd.api.types.is_datetime64_any_dtype(X[c])),
            all_nan=len(allnan), constant=len(const),
            below_50pct_coverage=int((cov < 0.5).sum()),
            targets=len(tg), target_min_completeness=worst,
            targets_aligned=aligned, leakage_candidates=len(leak),
            llm_select_chose=n_sel))

    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(OUT, 'DP_POOL_INVENTORY.csv'), index=False, encoding='utf-8-sig')
    pd.DataFrame(nonnum).to_csv(os.path.join(OUT, 'DP_NON_NUMERIC.csv'), index=False,
                                encoding='utf-8-sig')
    pd.DataFrame(miss).to_csv(os.path.join(OUT, 'DP_LOW_COVERAGE.csv'), index=False,
                              encoding='utf-8-sig')
    pd.concat(defs_rows, ignore_index=True).to_csv(
        os.path.join(OUT, 'DP_DEFINITIONS.csv'), index=False, encoding='utf-8-sig')

    pd.set_option('display.width', 250)
    print('=== composition (pre-selection pools) ===')
    print(R[['unit', 'rows', 'players', 'rows_per_player', 'orig', 'gen', 'candidates',
             'duplicates_removed', 'llm_select_chose']].to_string(index=False))
    print()
    print('TOTAL candidates %d  = orig %d + gen %d  (duplicates removed %d)'
          % (R['candidates'].sum(), R['orig'].sum(), R['gen'].sum(),
             R['duplicates_removed'].sum()))
    print()
    print('=== generated-feature reconciliation ===')
    print(R[['unit', 'gen', 'registry_generated', 'malmas_parquet_generated',
             'provenance_rows']].to_string(index=False))
    print('  registry total %d | parquet total %d'
          % (R['registry_generated'].sum(), R['malmas_parquet_generated'].sum()))
    print()
    print('=== readiness checks ===')
    print(R[['unit', 'identity', 'key_unique', 'described', 'undescribed',
             'generic_descriptions', 'all_nan', 'constant', 'below_50pct_coverage',
             'targets', 'target_min_completeness', 'targets_aligned',
             'leakage_candidates']].to_string(index=False))
    print()
    print('=== representation inventory (RECORDED, not decided) ===')
    NN = pd.DataFrame(nonnum)
    print(R[['unit', 'numeric', 'datetime', 'non_numeric']].to_string(index=False))
    if len(NN):
        print()
        print(NN.groupby(['kind', 'feature']).agg(units=('unit', 'nunique')).reset_index()
              .to_string(index=False))
    checks = dict(
        all_pools_present=len(R) == 8,
        candidates_match_csv=bool((R['candidates'] == R['candidates_csv']).all()),
        # every removed duplicate was a GENERATED column: the pool's generated count
        # plus the removals must return the registry's generated count exactly, which
        # also proves no ORIGINAL was dropped in duplicate removal.
        generated_reconciles=bool(((R['gen'] + R['duplicates_removed'])
                                   == R['registry_generated']).all()),
        originals_complete=bool((R['orig'] + R['gen'] == R['candidates']).all()),
        registry_equals_parquet=bool((R['registry_generated']
                                      == R['malmas_parquet_generated']).all()),
        keys_unique=bool(R['key_unique'].all()),
        every_candidate_described=bool((R['undescribed'] == 0).all()),
        no_generic_descriptions=bool((R['generic_descriptions'] == 0).all()),
        no_all_nan=bool((R['all_nan'] == 0).all()),
        no_constant=bool((R['constant'] == 0).all()),
        targets_aligned=bool(R['targets_aligned'].all()),
        no_leakage=bool((R['leakage_candidates'] == 0).all()),
    )
    print()
    print('=== VERDICT ===')
    for k, v in checks.items():
        print('  %-32s %s' % (k, 'PASS' if v else 'FAIL'))
    print()
    print('ALL CHECKS PASS:', all(checks.values()))
    json.dump(dict(created='2026-12-24', scope='destination_performance',
                   state='pools verified; NO selection run; methodology NOT approved',
                   units=len(R), candidates=int(R['candidates'].sum()),
                   orig=int(R['orig'].sum()), gen=int(R['gen'].sum()),
                   checks=checks, per_unit=R.to_dict('records')),
              open(os.path.join(OUT, 'DP_READINESS.json'), 'w', encoding='utf-8'),
              indent=1, default=str)
    return R


if __name__ == '__main__':
    main()
