# -*- coding: utf-8 -*-
"""Curate the completed MALMAS cells into a stage for feature selection.

Approved 2026-12-22. NOTHING under `runs/` is modified: the original MALMAS
outputs stay exactly as the runs wrote them. This builds a separate tree that
feature selection consumes, and leaves dedicated, empty directories for each
selection methodology so selection results never land among MALMAS results.

    outputs/
      malmas/<objective>/<POSITION>_<setting>/   curated per-cell export
      selection/<method>/<objective>/            where selection writes
      REGISTRY.csv                               one row per exported cell

Why a re-derived provenance file. `feature_provenance.csv` in the run covers
the features for which a `persisted` event was recorded -- 1,005 of the 1,397
features the matrices actually carry. The other 392 are real, materialised
columns that shipped with no documentation. Two causes, both recoverable:

  * `unique_concat` disambiguates duplicate names (`x__agent32_a542ed78`), and
    the candidate record is filed under the ORIGINAL name;
  * upstream carries forward more columns than our persist loop logged.

So provenance here is built from the MATRIX's own columns -- every materialised
feature is documented or is explicitly marked unresolved. Identity columns are
excluded by name from the manifest, never guessed.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from malmas_adapter import checkpoint                       # noqa: E402
from production_plan import ordered_cells, run_dir_for      # noqa: E402

OUT = HERE.parent / 'outputs'
METHODS = ('llm_select', 'statistical', 'hybrid')
OBJECTIVES = ('classification_A', 'classification_B', 'market_value',
              'destination_performance')

#: SHORT codes, for MAX_PATH. This project sits 174 characters deep, leaving
#: 86 for everything beneath `stage_03_advanced/`. The obvious layout --
#: `outputs/malmas/classification_A/DEF_multi/definitions/<module>.py` -- is
#: 263 characters and the first copy of it failed outright. The full names
#: live in REGISTRY.csv and in the README, not in the path.
OBJ_CODE = {'classification_A': 'cA', 'classification_B': 'cB',
            'market_value': 'mv', 'destination_performance': 'dp'}
SET_CODE = {'multi': 'm', 'single': 's'}
MAX_PATH = 259

KEEP = ('feature', 'agent', 'round', 'gain', 'interpretation', 'formula',
        'type', 'source_columns', 'source_columns_basis', 'history_depth',
        'population_dependent', 'fitted_per_fold', 'cross_row_primitives',
        'min_slots_required', 'implementation', 'entry_point',
        'source_digest', 'logic_digest', 'module_columns_read',
        'unknown_columns')


def complete_provenance(d: Path, feats: list) -> pd.DataFrame:
    """One row per MATERIALISED feature, with how it was resolved."""
    run_prov = {}
    p = d / 'feature_provenance.csv'
    if p.exists():
        for r in pd.read_csv(p).to_dict('records'):
            run_prov[str(r['feature'])] = r
    ident = {}
    fi = d / 'feature_identity.csv'
    if fi.exists():
        for r in pd.read_csv(fi).to_dict('records'):
            ident[str(r['feature_id'])] = r
    cands = {}
    for line in (d / 'logs' / 'candidates.jsonl').read_text(
            encoding='utf-8').splitlines():
        if not line.strip():
            continue
        try:
            c = json.loads(line)
        except Exception:                                   # noqa: BLE001
            continue
        cands.setdefault(str(c.get('feature')), c)

    rows = []
    for f in feats:
        row = {'feature': f}
        how = 'unresolved'
        if f in run_prov:
            row.update({k: run_prov[f].get(k) for k in KEEP
                        if k in run_prov[f]})
            how = 'run_provenance'
        else:
            orig = str((ident.get(f) or {}).get('original_name') or f)
            src = cands.get(f) or cands.get(orig)
            if src:
                row.update({
                    'interpretation': src.get('logic'),
                    'formula': src.get('transform'),
                    'type': src.get('type'),
                    'gain': src.get('gain'),
                    'round': src.get('round'),
                    'agent': src.get('agent_scope'),
                    'module_columns_read': src.get('columns_read'),
                    'population_dependent': src.get('population_dependent'),
                    'fitted_per_fold': src.get('fitted_per_fold'),
                    'cross_row_primitives': src.get('cross_row_primitives'),
                    'min_slots_required': src.get('min_slots_required'),
                    'unknown_columns': src.get('unknown_columns'),
                })
                how = ('disambiguated_duplicate' if f != orig
                       else 'candidate_record')
                if f != orig:
                    row['original_name'] = orig
                    row['duplicate_of'] = (ident.get(f) or {}).get(
                        'duplicate_of')
        if f in ident:
            row.setdefault('agent', (ident[f] or {}).get('agent'))
            row.setdefault('round', (ident[f] or {}).get('round'))
            row.setdefault('logic_digest', (ident[f] or {}).get('logic_digest'))
        row['provenance_source'] = how
        rows.append(row)
    return pd.DataFrame(rows)


def export(key: str) -> dict:
    d = run_dir_for(key)
    done, why = checkpoint.is_complete(d)
    if not done:
        return {'cell': key, 'skipped': why}
    obj, pos, setting = key.split('/')
    dest = OUT / 'malmas' / OBJ_CODE[obj] / f'{pos}_{SET_CODE[setting]}'
    dest.mkdir(parents=True, exist_ok=True)
    longest = max((len(str(dest / 'defs' / f.name))
                   for f in (d / 'definitions').glob('*.py')), default=0)
    if longest > MAX_PATH:
        raise AssertionError(
            f'{key}: the export path would reach {longest} characters, past '
            f'MAX_PATH ({MAX_PATH}). Shorten the layout rather than letting '
            'the copy fail halfway.')

    man = json.loads((d / 'manifest.json').read_text(encoding='utf-8'))
    fm = man.get('feature_matrix') or {}
    mx = pd.read_parquet(d / 'accepted_features_development.parquet')
    ident_cols = [c for c in (fm.get('identity_columns') or []) if c in mx.columns]
    if not ident_cols:                       # cells run before the manifest block
        ident_cols = [c for c in ('obs_id', 'pid', 'season', 'depth')
                      if c in mx.columns]
    feats = [c for c in mx.columns if c not in ident_cols]

    mx.to_parquet(dest / 'features.parquet')
    prov = complete_provenance(d, feats)
    prov.to_csv(dest / 'provenance.csv', index=False, encoding='utf-8-sig')
    defs = dest / 'defs'
    if defs.exists():
        shutil.rmtree(defs)
    shutil.copytree(d / 'definitions', defs)
    shutil.copy2(d / 'manifest.json', dest / 'manifest.json')
    for extra in ('candidates.csv', 'feature_identity.csv', 'COMPLETE.json'):
        if (d / extra).exists():
            shutil.copy2(d / extra, dest / extra)

    keys = [c for c in (fm.get('join_keys') or []) if c in mx.columns] \
        or [c for c in ('obs_id',) if c in mx.columns]
    unres = int((prov['provenance_source'] == 'unresolved').sum())
    return {
        'cell': key, 'objective': obj, 'position': pos, 'setting': setting,
        'path': str(dest.relative_to(OUT.parent)),
        'rows': len(mx), 'features': len(feats),
        'identity_columns': ';'.join(ident_cols), 'join_keys': ';'.join(keys),
        'key_unique': bool(keys) and not mx[keys].duplicated().any(),
        'definitions': len(list(defs.glob('*.py'))),
        'provenance_rows': len(prov), 'provenance_unresolved': unres,
        'calls': ((man.get('llm') or {}).get('budget') or {}).get('calls'),
        'spend_usd': ((man.get('llm') or {}).get('budget') or {}).get('spend_usd'),
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for m in METHODS:
        for o in OBJECTIVES:
            (OUT / 'selection' / m / OBJ_CODE[o]).mkdir(parents=True,
                                                        exist_ok=True)
    rows, skipped = [], []
    for key in ordered_cells():
        r = export(key)
        (skipped if 'skipped' in r else rows).append(r)
    if rows:
        reg = pd.DataFrame(rows)
        reg.to_csv(OUT / 'REGISTRY.csv', index=False, encoding='utf-8-sig')
        print(f'  exported {len(rows)} cells')
        for obj, g in reg.groupby('objective'):
            print(f'    {obj:26s} {len(g):2d} cells  '
                  f'{int(g["features"].sum()):5d} features  '
                  f'{int(g["provenance_unresolved"].sum()):3d} unresolved  '
                  f'${g["spend_usd"].sum():.4f}')
        print(f'  total features {int(reg["features"].sum())}, '
              f'provenance rows {int(reg["provenance_rows"].sum())}, '
              f'unresolved {int(reg["provenance_unresolved"].sum())}')
        print(f'  every exported key unique: {bool(reg["key_unique"].all())}')
    if skipped:
        print(f'  not yet complete, not exported: {len(skipped)}')
    print(f'  registry: {OUT / "REGISTRY.csv"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
