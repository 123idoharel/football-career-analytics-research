"""Rebuild `feature_provenance.csv` for a completed run, from its own logs.

Offline and idempotent. Makes no API call and does not touch
`accepted_features_development.parquet`; the superseded
`feature_identity.csv` is kept beside the new file, renamed, so the record of
what was first written survives.
"""
from __future__ import annotations

import os
import shutil
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from malmas_adapter import provenance                            # noqa: E402

RUNS = {
    'p2d/dp_GK_m': 'destination_performance/GK/multi',
    'p3d/mv_DEF_m': 'market_value/DEF/multi',
}


def repair(run_dir: str, cellname: str = None) -> pd.DataFrame:
    pq = os.path.join(run_dir, 'accepted_features_development.parquet')
    feats = pd.read_parquet(pq) if os.path.exists(pq) else None
    real = None
    if cellname:
        from malmas_adapter.cells import Cell
        cell = Cell.load_spec(cellname)
        real = [c for c in cell.predictive_inputs]
    df = provenance.build(run_dir, feats, real_columns=real)
    old = os.path.join(run_dir, 'feature_identity.csv')
    if os.path.exists(old):
        keep = os.path.join(run_dir, 'feature_identity.superseded.csv')
        if not os.path.exists(keep):
            shutil.copy2(old, keep)
    df.to_csv(os.path.join(run_dir, 'feature_provenance.csv'),
              index=False, encoding='utf-8')
    return df


if __name__ == '__main__':
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                        'runs')
    for rel in RUNS:
        d = os.path.normpath(os.path.join(base, rel))
        if not os.path.isdir(d):
            print(f'  {rel}: not present, skipped')
            continue
        df = repair(d, RUNS[rel])
        agents = df['agent'].nunique()
        rounds = sorted(df['round'].unique().tolist())
        dups = int((df.get('duplicate_of', pd.Series(dtype=str))
                    .fillna('') != '').sum())
        print(f'  {rel}: {len(df)} features | {agents} agents | '
              f'rounds {rounds} | {df["source_digest"].nunique()} source '
              f'digests | {df["logic_digest"].nunique()} logic digests | '
              f'{df.get("values_digest", pd.Series(dtype=str)).nunique()} '
              f'values digests | {dups} exact duplicates')
