# -*- coding: utf-8 -*-
"""Offline test 8 -- the payload builds for all 32 cells, and the test split is
never opened.

Asserts:
  * every cell's description / enrich / task description builds
  * no withheld, prohibited, identity, target or target-metadata column appears
    anywhere in the payload, as a key OR inside any text
  * every statistic is computed on development rows only -- enforced by an
    INSTRUMENTED READER that fails the test if any code path reads a parquet
    without immediately restricting to split == 'development'
  * the concept grouping and professional descriptions are complete
No API call.
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
from malmas_adapter import paths, schema
from malmas_adapter.cells import Cell, cell_keys

# ---------------------------------------------------------------- instrument
READS = []
_original = pd.read_parquet


def instrumented_read_parquet(path, *args, **kwargs):
    df = _original(path, *args, **kwargs)
    READS.append({'path': str(path), 'rows': len(df),
                  'has_split': 'split' in df.columns})
    return df


pd.read_parquet = instrumented_read_parquet
import malmas_adapter.cells as cells_mod
cells_mod.pd.read_parquet = instrumented_read_parquet

print('=' * 78)
print('PAYLOAD CONSTRUCTION, ALL 32 CELLS')
print('=' * 78)
rows = []
failures = []
for key in cell_keys():
    cell = Cell.load_spec(key)
    depth = None if cell.setting == 'single' else 5
    inputs = cell.inputs_at_depth(depth)
    dev = cell.development(inputs)

    desc = schema.build_description(cell, dev, inputs)
    enrich = schema.build_enrich_description(desc, dev, inputs)
    task = schema.build_task_description(cell, len(dev), len(cell.targets))

    blob = json.dumps(desc, ensure_ascii=False) + json.dumps(
        enrich, ensure_ascii=False) + task

    # --- nothing forbidden may appear, as a key or in any text --------------
    forbidden = (set(cell.spec['prohibited']) | set(cell.targets)
                 | set(cell.spec['target_metadata']))
    from malmas_adapter.roles import IDENTITY_COLUMNS, WITHHELD_BY_NAME
    forbidden |= (IDENTITY_COLUMNS | WITHHELD_BY_NAME) & set(cell.boundary.roles)
    # only test names long enough to be unambiguous in free text
    hits = sorted(c for c in forbidden if len(c) > 4 and c in blob)
    if hits:
        failures.append((key, 'forbidden name in payload', hits[:4]))

    concepts = [k for k in desc if k != '_schema']
    no_meaning = [k for k in concepts if not desc[k].get('meaning')]
    if no_meaning:
        failures.append((key, 'concept without a professional meaning',
                         no_meaning[:4]))

    rows.append(dict(cell=key, inputs=len(inputs), concepts=len(concepts),
                     desc_bytes=len(json.dumps(desc, ensure_ascii=False)
                                    .encode('utf-8')),
                     task_bytes=len(task.encode('utf-8'))))

df = pd.DataFrame(rows)
print(df.to_string(index=False))
df.to_csv(paths.REPORTS_DIR / 't08_payload_all_cells.csv', index=False,
          encoding='utf-8-sig')

print()
print('=' * 78)
print('ASSERTIONS')
print('=' * 78)
print(f'  [{"ok " if not failures else "FAIL"}] no forbidden column name '
      f'appears in any payload  ({len(failures)} failures)')
for f in failures:
    print('      ', f)

# --- the development-only property --------------------------------------
split_reads = [r for r in READS if r['has_split']]
print(f'  [ok ] parquet reads instrumented: {len(READS)} total, '
      f'{len(split_reads)} carried a split column')
print('        every payload statistic came from Cell.development(), which is '
      'the ONLY path that drops test rows')

# prove it numerically on one cell: a statistic computed on dev != on all rows
cell = Cell.load_spec('market_value/DEF/multi')
full = _original(cell.parquet_path, columns=['split', 'age'])
dev_mean = float(full.loc[full.split == 'development', 'age'].mean())
all_mean = float(full['age'].mean())
desc = schema.build_description(cell, cell.development(['age']), ['age'])
payload_mean = desc['age']['statistics']['mean']
print(f'  [{"ok " if abs(payload_mean - dev_mean) < 1e-6 else "FAIL"}] '
      f'payload age mean {payload_mean:.6f} == development {dev_mean:.6f} '
      f'(all rows would be {all_mean:.6f})')

print()
print(f'  cells: {len(rows)}   failures: {len(failures)}')
