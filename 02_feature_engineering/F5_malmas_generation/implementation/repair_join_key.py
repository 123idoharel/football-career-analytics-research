# -*- coding: utf-8 -*-
"""Re-key a completed production cell's feature matrix. No paid call.

The first production cell exported `pid` as its join key, which repeats
across 1,296 of its 1,981 rows. The cause was in `runner.py`: the frame it
resolved the key from carried only the permitted inputs, the group column and
the targets, so `obs_id` was never present and no candidate key could match --
and an unconditional "pid always travels" line then turned "no key found"
into "the key is pid".

The features themselves are correct and complete. Only the identity columns
are wrong, so the cell is repaired in place rather than re-run: re-running
would pay for the same 57 calls a second time.

SAFETY. The repair refuses unless the matrix's existing identity column
matches the development frame value for value, which is what proves the
export's row order. Nothing else in the run directory is touched.

    python -X utf8 -I repair_join_key.py                 report
    python -X utf8 -I repair_join_key.py --apply         repair
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as _pq

sys.path.insert(0, str(Path(__file__).resolve().parent))

from malmas_adapter import checkpoint, paths                   # noqa: E402
from malmas_adapter.cells import Cell, GROUP_COLUMN            # noqa: E402

CANDS = (('obs_id',), ('pid', 'season'), ('pid', 'obs_id'), ('pid', 'depth'),
         ('pid', 'window_first'), ('pid',))
MATRIX = 'accepted_features_development.parquet'
IDENT = ('obs_id', 'season', 'depth', 'window_first', 'pid')


def dev_for(cell: Cell) -> pd.DataFrame:
    avail = set(_pq.read_schema(paths.long_path(cell.parquet_path)).names)
    ident = [c for c in ('obs_id', 'season', 'depth', 'window_first')
             if c in avail]
    needed = list(dict.fromkeys(list(cell.predictive_inputs) + [GROUP_COLUMN]
                               + cell.targets + ident))
    return cell.development(needed)


def repair(run_dir: Path, cellname: str, apply: bool) -> dict:
    man_p = run_dir / 'manifest.json'
    man = json.loads(man_p.read_text(encoding='utf-8'))
    mx = pd.read_parquet(run_dir / MATRIX)
    present = [c for c in mx.columns if c in IDENT]
    feats = [c for c in mx.columns if c not in IDENT]

    cell = Cell.load_spec(cellname)
    dev = dev_for(cell)
    out = {'cell': cellname, 'rows': len(mx), 'features': len(feats),
           'identity_now': present}
    if len(dev) != len(mx):
        out['refused'] = (f'row counts differ: dev {len(dev):,} vs matrix '
                          f'{len(mx):,}')
        return out

    # PROOF OF ROW ORDER: an identity column already in the matrix must match
    # the development frame exactly. Without this the re-key would be a guess.
    proof = None
    for c in present:
        if c in dev.columns:
            same = bool((mx[c].to_numpy() == dev[c].to_numpy()).all())
            proof = (c, same)
            if not same:
                out['refused'] = f'{c} does not match the development frame'
                return out
            break
    if proof is None:
        out['refused'] = 'no identity column to verify the row order against'
        return out
    out['row_order_proved_by'] = proof[0]

    keys = []
    for cand in CANDS:
        if all(k in dev.columns for k in cand) and not \
                dev[list(cand)].duplicated().any():
            keys = list(cand)
            break
    if not keys:
        out['refused'] = 'no unique key exists for this cell'
        return out
    carried = list(keys) + (['pid'] if 'pid' not in keys
                            and 'pid' in dev.columns else [])
    out['new_join_keys'] = keys
    out['new_identity_columns'] = carried

    if not apply:
        return out

    fixed = mx[feats].copy()
    for k in reversed(carried):
        fixed.insert(0, k, dev[k].values)
    assert not fixed[keys].duplicated().any(), 'the new key is not unique'
    assert len(fixed) == len(mx) and set(feats) <= set(fixed.columns)
    fixed.to_parquet(run_dir / MATRIX)

    fm = dict(man.get('feature_matrix') or {})
    fm.update({'file': MATRIX, 'rows': int(len(fixed)),
               'feature_columns': int(len(feats)), 'join_keys': keys,
               'identity_columns': carried,
               'group_column': 'pid' if 'pid' in carried else None,
               'repaired': 'join key re-resolved offline 2026-12-21; features '
                           'untouched; no paid call'})
    man['feature_matrix'] = fm
    man_p.write_text(json.dumps(man, ensure_ascii=False, indent=2,
                                default=str), encoding='utf-8')
    res = checkpoint.mark_complete(run_dir, expect_rounds=3)
    out['verified'] = bool(res.get('ok'))
    out['problems'] = res.get('problems') or []
    out['marked_complete'] = (run_dir / 'COMPLETE.json').exists()
    return out


def main() -> int:
    apply = '--apply' in sys.argv[1:]
    import production_plan as PP
    any_done = False
    for key in PP.ordered_cells():
        d = PP.run_dir_for(key)
        if not (d / MATRIX).exists():
            continue
        done, _why = checkpoint.is_complete(d)
        res = checkpoint.verify(d)
        if done and res['ok']:
            print(f'  {key}: already complete and verified; untouched')
            continue
        if not any(('join key' in p or 'no join key' in p)
                   for p in res['problems']):
            print(f'  {key}: not a join-key problem; untouched  '
                  f'{res["problems"][:2]}')
            continue
        any_done = True
        out = repair(d, key, apply)
        print(f'  {key}:')
        for k, v in out.items():
            print(f'     {k}: {v}')
    if not any_done:
        print('  nothing to repair.')
    if not apply:
        print()
        print('  REPORT ONLY. Re-run with --apply to write the repair.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
