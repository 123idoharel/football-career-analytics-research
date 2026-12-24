# -*- coding: utf-8 -*-
"""The 32 production cells, their checkpoint status, and what is left to run.

Approved 2026-12-21. This module decides nothing about methodology: it reads
the cell specification, asks `checkpoint.is_complete` about each run
directory, and prints the remainder. The launcher runs exactly what this
prints, so "what will be paid for" is answerable before a key is supplied.

  python -X utf8 -I production_plan.py              status and the remainder
  python -X utf8 -I production_plan.py --remaining  one cell key per line
  python -X utf8 -I production_plan.py --verify-all re-verify every directory
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from malmas_adapter import checkpoint, paths            # noqa: E402
from malmas_adapter.cells import Cell, cell_keys        # noqa: E402

#: One tag for the whole production run. Each cell writes under its own short
#: cell code inside it, so a path is no longer than the pilot's -- which
#: matters: this project sits 174 characters deep and the longest upstream
#: write under a three-character tag already measured 257 of 260.
TAG = 'prd'

#: Objective order. Cheapest-per-cell first, so an interrupted run has
#: finished whole objectives rather than fragments of the dearest one.
OBJECTIVE_ORDER = ('classification_A', 'classification_B', 'market_value',
                   'destination_performance')


def ordered_cells():
    keys = cell_keys()
    def sort_key(k):
        obj = k.split('/')[0]
        return (OBJECTIVE_ORDER.index(obj) if obj in OBJECTIVE_ORDER else 99, k)
    return sorted(keys, key=sort_key)


def run_dir_for(key: str) -> Path:
    return Path(paths.run_dir(key, TAG))


def status(recheck: bool = True) -> list:
    rows = []
    for key in ordered_cells():
        d = run_dir_for(key)
        done, why = (False, 'not started')
        if d.exists():
            done, why = checkpoint.is_complete(d, recheck_digests=recheck)
        calls, spend = (checkpoint.paid_calls_recorded(d) if d.exists()
                        else (0, 0.0))
        rows.append({'cell': key, 'dir': d, 'done': done, 'why': why,
                     'paid_calls': calls, 'spend_usd': spend})
    return rows


def main() -> int:
    args = set(sys.argv[1:])
    rows = status(recheck='--no-recheck' not in args)

    if '--remaining' in args:
        for r in rows:
            if not r['done']:
                print(r['cell'])
        return 0

    done = [r for r in rows if r['done']]
    todo = [r for r in rows if not r['done']]
    spent = round(sum(r['spend_usd'] for r in rows), 6)

    print('=' * 86)
    print(f'MALMAS production plan -- tag {TAG!r}, {len(rows)} cells')
    print('=' * 86)
    for r in rows:
        mark = 'DONE' if r['done'] else ' -- '
        extra = ''
        if r['paid_calls']:
            extra = f'  [{r["paid_calls"]} calls, ${r["spend_usd"]:.4f}]'
        print(f'  [{mark}] {r["cell"]:38s} {r["why"]}{extra}')
    print()
    print(f'  completed and verified : {len(done)} of {len(rows)}')
    print(f'  still to run           : {len(todo)}')
    print(f'  already paid           : ${spent:.4f}')
    if todo:
        print()
        print('  the launcher will run, in this order:')
        for r in todo:
            print(f'    {r["cell"]}')

    if '--verify-all' in args:
        print()
        print('  full verification of every existing directory:')
        for r in rows:
            if not r['dir'].exists():
                continue
            res = checkpoint.verify(r['dir'])
            print(f'    {r["cell"]:38s} ok={res["ok"]}')
            for p in res['problems'][:4]:
                print(f'       - {p}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
