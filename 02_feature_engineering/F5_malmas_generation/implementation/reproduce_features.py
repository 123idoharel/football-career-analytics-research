"""Rebuild every PERSISTED feature on the COMPLETE development population.

Item 7 of the post-pilot brief. The question is whether a feature discovered
against the internal evaluation SAMPLE can be materialised, unchanged, for the
whole development population -- because that is what the next stage consumes.

It executes the saved definition modules against the frame the candidate was
entitled to read (`cell.predictive_inputs`), which is the frame production
uses, and compares the result with what the run recorded.

Offline. No API call.
"""
from __future__ import annotations

import ast
import collections
import glob
import io
import json
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from malmas_adapter import population as P, sandbox            # noqa: E402
from malmas_adapter.cells import Cell                          # noqa: E402

PAT = re.compile(r'^r(\d+)_([a-z]+)_r\d+_\d+\.py$')
RUNS = {'p2d/dp_GK_m': 'destination_performance/GK/multi',
        'p3d/mv_DEF_m': 'market_value/DEF/multi'}


def _ns():
    ns = dict(sandbox.safe_namespace()) if hasattr(sandbox, 'safe_namespace') \
        else {}
    ns.setdefault('pd', pd)
    ns.setdefault('np', np)
    ns.setdefault('math', __import__('math'))
    return ns


def reproduce(run_dir: str, cellname: str) -> dict:
    cell = Cell.load_spec(cellname)
    dev = cell.development()
    perm = [c for c in cell.predictive_inputs if c in dev.columns]
    frame = dev[perm]
    ev = [json.loads(l) for l in
          io.open(os.path.join(run_dir, 'logs', 'events.jsonl'),
                  encoding='utf-8') if l.strip()]
    want = {e['feature']: (e['agent'], e['round'])
            for e in ev if e.get('event') == 'persisted'}
    mods = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(run_dir, 'definitions', '*.py'))):
        m = PAT.match(os.path.basename(f))
        if m:
            mods[(m.group(2), int(m.group(1)))].append(f)

    built, failed, degenerate = {}, [], []
    for feat, key in want.items():
        got = None
        for f in mods.get(key, []):
            try:
                ns = _ns()
                exec(compile(io.open(f, encoding='utf-8').read(), f, 'exec'),
                     ns)
                with P.population_scope(fit_mask=None):
                    P._local.base_index = frame.index
                    out = ns[sandbox.select_entry_point(
                        ast.parse(io.open(f, encoding='utf-8').read()))](
                            frame.copy())
            except Exception:
                continue
            if feat in out.columns:
                got = out[feat]
                break
        if got is None:
            failed.append(feat)
            continue
        # Keep the column as the candidate produced it. Coercing to numeric
        # here destroyed `valuation_band_s1`, a CATEGORICAL feature, turning a
        # healthy column into 100% NaN and reporting it as degenerate -- a
        # defect in this script, not in the feature. Degeneracy is judged on
        # the values as they stand.
        built[feat] = got
        if got.isna().all() or got.nunique(dropna=True) <= 1:
            degenerate.append(feat)
    out_df = pd.DataFrame(built, index=frame.index)
    # JOIN KEYS. Without them the matrix aligns to the development population
    # by row order alone, which is not a contract feature selection can rely
    # on: any change to row ordering upstream would silently mis-pair every
    # feature with the wrong player-season. `pid` + `season` is the
    # player-season key, and `pid` is also the grouping column the folds use,
    # so the downstream stage can reproduce the same player-grouped split.
    # Candidate keys in order of preference. The cells do not share one
    # spelling: market_value is keyed (pid, season); destination_performance
    # carries no `season` at all and is keyed by `obs_id`, with `pid`
    # repeating across 3,461 rows for 2,082 players. So the key is RESOLVED
    # and its uniqueness VERIFIED rather than assumed, and `pid` is always
    # carried besides, because it is the column the player-grouped folds use.
    keys = []
    for cand in (('pid', 'season'), ('pid', 'obs_id'), ('obs_id',), ('pid',)):
        if all(k in dev.columns for k in cand)                 and not dev[list(cand)].duplicated().any():
            keys = list(cand)
            break
    if not keys:
        raise AssertionError(
            f'{cellname}: no unique join key found among pid/season/obs_id. '
            'The feature matrix would align to the development population by '
            'row order alone, which feature selection cannot rely on.')
    if 'pid' in dev.columns and 'pid' not in keys:
        keys.append('pid')
    for k in reversed(keys):
        out_df.insert(0, k, dev[k].values)
    return {'cell': cellname, 'rows': len(frame), 'wanted': len(want),
            'built': len(built), 'failed': failed, 'keys': keys,
            'degenerate': degenerate, 'frame': out_df}


if __name__ == '__main__':
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                        'runs')
    for rel, cellname in RUNS.items():
        d = os.path.normpath(os.path.join(base, rel))
        if not os.path.isdir(d):
            print(f'  {rel}: absent')
            continue
        r = reproduce(d, cellname)
        pq = os.path.join(d, 'features_full_development.parquet')
        r['frame'].to_parquet(pq)
        print(f'  {rel}: {r["built"]}/{r["wanted"]} persisted features '
              f'rebuilt on {r["rows"]:,} development rows')
        print(f'     join keys: {r["keys"]}')
        print(f'     degenerate (all-NaN or constant): '
              f'{len(r["degenerate"])}'
              + (f'  {r["degenerate"][:3]}' if r['degenerate'] else ''))
        if r['failed']:
            print(f'     NOT rebuilt: {r["failed"]}')
        print(f'     written: {os.path.basename(pq)}  '
              f'shape {r["frame"].shape}')
