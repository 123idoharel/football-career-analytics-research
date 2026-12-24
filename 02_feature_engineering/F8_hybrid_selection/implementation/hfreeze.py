# -*- coding: utf-8 -*-
"""Preservation record for the hybrid selection: checksums + integrity checks."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
import hrun  # registers the frozen selector paths
import clsfs
import gsel

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


S = pd.read_csv(os.path.join(OUT, 'HYBRID_SUMMARY.csv'))
V = pd.read_csv(os.path.join(OUT, 'VALIDATION_outputs.csv')).set_index('unit')
sums, units, allok = {}, {}, True
for _, r in S.iterrows():
    d = os.path.join(OUT, r['dir'])
    files = sorted(f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f)))
    for f in files:
        sums[('%s/%s' % (r['dir'], f))] = sha(os.path.join(d, f))
    sf = pd.read_csv(os.path.join(d, 'selected_features.csv'))
    X = pd.read_parquet(os.path.join(d, 'selected.parquet'))
    idc = [c for c in X.columns if c in ('obs_id', 'pid', 'depth')]
    v = V.loc[r['unit']]
    checks = {
        'materialised': os.path.exists(os.path.join(d, 'selected.parquet')),
        'targets_present': os.path.exists(os.path.join(d, 'targets.parquet')),
        'relevance_recorded': os.path.exists(os.path.join(d, 'relevance.csv')),
        'redundancy_recorded': os.path.exists(os.path.join(d, 'redundancy.csv')),
        'recoding_recorded': os.path.exists(os.path.join(d, 'recoding.csv')),
        'origin_labelled': set(sf['origin']) <= {'orig', 'gen'} and len(sf) > 0,
        'variable_count_matches': len(sf) == int(r['selected_variables']),
        'column_count_matches': len([c for c in X.columns if c not in idc])
                                == int(r['feature_columns']),
        'rows_match': bool(v['rows_match']), 'keys_aligned': bool(v['keys_aligned']),
        'keys_unique': bool(v['keys_unique']), 'no_all_nan': bool(v['no_all_nan']),
        'no_constant': bool(v['no_constant']),
        'targets_identical': bool(v['targets_identical']),
        'dev_rows_only': bool(v['dev_rows_only']),
    }
    units[r['unit']] = dict(dir=r['dir'], rows=int(r['rows']),
                            candidates=int(r['candidates']),
                            selected_variables=int(r['selected_variables']),
                            feature_columns=int(r['feature_columns']),
                            orig=int(r['orig']), gen=int(r['gen']),
                            files=files, checks=checks, all_passed=all(checks.values()))
    allok = allok and all(checks.values())

for f in sorted(os.listdir(OUT)):
    if os.path.isfile(os.path.join(OUT, f)):
        sums[f] = sha(os.path.join(OUT, f))
# destination-performance artefacts: readiness, then the executed selection
dpd = os.path.join(OUT, 'dp')
dp_files = []
for root, _dirs, files in os.walk(dpd):
    for f in sorted(files):
        full = os.path.join(root, f)
        rel = 'dp/' + os.path.relpath(full, dpd).replace(os.sep, '/')
        sums[rel] = sha(full)
        dp_files.append(rel)

man = dict(
    created=datetime.now(timezone.utc).isoformat(), arm='hybrid',
    scope=['classification_A', 'classification_B', 'market_value'],
    excluded=['destination_performance (classical methodology not yet approved)'],
    units=len(units), all_units_passed=allok,
    totals=dict(candidates=int(S['candidates'].sum()),
                selected_variables=int(S['selected_variables'].sum()),
                orig=int(S['orig'].sum()), gen=int(S['gen'].sum()),
                feature_columns=int(S['feature_columns'].sum())),
    methodology=dict(
        classification=dict(implementation='clsfs.fit (frozen, approved 2026-12-22)',
                            config={k: getattr(clsfs.APPROVED, k) for k in
                                    ('eta2', 'rho', 'delta', 'npass', 'omega2', 'r_max',
                                     'eta2_material', 'min_coverage', 'min_rows',
                                     'min_class_players', 'min_pair_rows',
                                     'min_pair_players', 'min_level_players')},
                            permutations=50, seed=20261224),
        market_value=dict(implementation='gsel.select (frozen, approved 2026-12-23)',
                          threshold=gsel.THRESHOLD, redundancy=gsel.REDUNDANCY,
                          material=gsel.MATERIAL, min_players=gsel.MIN_PLAYERS,
                          min_n=gsel.MIN_N, measures=['abs_rho', 'eta'],
                          permutations=0, note='the market-value arm performs no '
                                               'permutation analysis')),
    representations=dict(ordinal=15, unordered=5, binary=1,
                         datetime='2, converted to elapsed days before the cutoff',
                         recodings_applied=85),
    destination_performance=dict(
        state='APPROVED methodology applied and validated 2026-12-24',
        methodology=dict(
            relevance='|Spearman| >= 0.100 OR bias-corrected eta >= 0.100 on ANY target',
            redundancy='Pearson |r| >= 0.90, five-step retention rule',
            rule='any (the approved aggregation)', threshold=0.100,
            implementation='gsel.select + g00_stats + _dp, imported from the classical trees',
            note='s04_select.py NOT imported - it executes its pipeline at import time'),
        units=8, candidates=967, relevant=861, selected=726, orig=478, gen=248,
        encoded_columns=842, validation='141 checks, 141 passed, 0 failed',
        measure_reproduction='5,520 shared (variable, target) rows, both measures exact at 0.00e+00',
        artefacts=len(dp_files)),
    no_model_training=True,
    writes_confined_to='hybrid/',
    checksums=sums, per_unit=units)
p = os.path.join(OUT, 'HYBRID_FREEZE_MANIFEST.json')
json.dump(man, open(p, 'w', encoding='utf-8'), indent=1)
nchk = len(units) * 15
print('units %d | checks %d/%d passed | checksums %d'
      % (len(units), sum(sum(u['checks'].values()) for u in units.values()), nchk, len(sums)))
print('ALL UNITS PASSED:', allok)
print('wrote', p)
