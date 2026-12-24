# -*- coding: utf-8 -*-
"""Recover a completed MALMAS run whose final export failed.

P1 (`p1d`) generated and evaluated everything -- four rounds, 78 calls,
$0.2040 -- and then died writing the parquet, because upstream returns one
frame per agent and `pd.concat(..., axis=1)` cannot hold two columns with the
same name. The generation and the evaluation are not repeated here: this
rebuilds the representation from what the run already wrote to disk.

Sources, all of them already on disk:
  definitions/*.py     the exact code of every agent-round, as executed
  logs/candidates.jsonl  one record per candidate, with its gain and logic
  logs/events.jsonl    one `persisted` event per feature that entered the
                       baseline, with its agent, round and gain
  logs/rounds.jsonl    the per-round ledger

NOTHING is recomputed that was measured. Gains come from the candidate
records; this script re-executes the saved definitions only to obtain the
COLUMN VALUES, which were never serialised.

-------------------------------------------------------------------------
Deterministic unique identifiers
-------------------------------------------------------------------------
Two agents independently produced features with the same name 24 times. In 11
of those the formula differs -- genuinely different features that happen to
share a label. Dropping either would be a silent loss, so every feature gets
an identifier that is unique and reproducible:

    <name>                      first occurrence, bare, so the common case
                                reads exactly as the agent named it
    <name>__<agent><round>_<h>  any later occurrence, where <h> is the first
                                8 hex of sha256 over the NORMALISED source of
                                the function that produced it

"First" is decided by (round, call index) -- the order the run itself
produced them, so the identifier is stable across re-runs of this recovery.
The original name, formula, agent and round are retained for every feature in
`feature_provenance.csv`; the identifier never replaces the provenance, it
only disambiguates the column.

Where the name AND the normalised formula coincide, the feature is the same
feature found twice. One column is materialised and every producer is listed
in `duplicate_of` -- documented consolidation, not a silent drop.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from malmas_adapter import paths                       # noqa: E402
from malmas_adapter.cells import Cell                  # noqa: E402
from malmas_adapter import sandbox                     # noqa: E402
# the SAME digest the live assembly uses, so a recovered identifier and a
# freshly produced one agree for the same formula
from malmas_adapter.identity import (formula_digest as _digest,  # noqa: E402
                                     normalise_formula as _norm)

NL = chr(10)





def read_jsonl(p: Path):
    if not p.exists():
        return []
    with p.open(encoding='utf-8') as fh:
        return [json.loads(l) for l in fh if l.strip()]


def recover(run_dir: Path, out_dir: Path = None):
    run_dir = Path(run_dir)
    out_dir = Path(out_dir) if out_dir else run_dir / 'recovered'
    out_dir.mkdir(parents=True, exist_ok=True)
    logs = run_dir / 'logs'

    cands = read_jsonl(logs / 'candidates.jsonl')
    events = read_jsonl(logs / 'events.jsonl')
    rounds = read_jsonl(logs / 'rounds.jsonl')
    manifest = json.loads((run_dir / 'manifest.json').read_text(encoding='utf-8'))
    cell_name = manifest['cell']['name'] if isinstance(manifest.get('cell'), dict) \
        else manifest.get('cell')

    print(f'  run        : {run_dir.name}')
    print(f'  cell       : {cell_name}')
    print(f'  status     : {manifest.get("status")}  '
          f'({(manifest.get("failure") or {}).get("type")})')
    print(f'  candidates : {len(cands)}   rounds: {len(rounds)}')

    persisted = [e for e in events if e.get('event') == 'persisted']
    print(f'  persisted  : {len(persisted)} features recorded as entering the '
          f'baseline')

    # ---------------------------------------------------------------- frame
    cell = Cell.load_spec(cell_name)
    # Use the cell's OWN development selector, not a split column guessed
    # from the manifest. The first version of this script guessed
    # 'malmas_split', found no such column, and silently fell back to the
    # whole frame -- which would have executed candidate code over the 128
    # TEST rows the run never showed to any agent. The recovery must stand on
    # exactly the population the run stood on.
    dev = cell.development()
    frame = pd.read_parquet(cell.parquet_path)
    print(f'  dev rows   : {len(dev):,} of {len(frame):,} '
          f'(cell.development(), split column {paths and "split"!r})')
    assert len(dev) < len(frame), 'development() returned the whole frame'

    # ------------------------------------------------- execute definitions
    # Each file is the code one agent-round actually ran. Executed through
    # the SAME restricted namespace the run used -- recovery does not get
    # privileges the run did not have.
    produced = {}          # (agent, round) -> {name: Series}
    exec_fail = []
    for f in sorted((run_dir / 'definitions').glob('*.py')):
        m = re.match(r'r(\d+)_([a-z]+)_r\d+_(\d+)', f.name)
        if not m:
            continue
        rnd, agent, idx = int(m.group(1)), m.group(2), int(m.group(3))
        src = f.read_text(encoding='utf-8')
        env = sandbox.build_restricted_namespace()
        try:
            # The agents name their own entry point -- `derive_features`,
            # `build_derived_features`, `compute_age_peak_features`. Resolve
            # it with the SAME function the run used, never by guessing a
            # name, or recovery would silently execute a helper instead.
            import ast as _ast
            entry = sandbox.select_entry_point(_ast.parse(src))
            exec(compile(src, f.name, 'exec'), env, env)
            fn = env.get(entry)
            if fn is None:
                exec_fail.append((f.name, f'entry {entry!r} not defined'))
                continue
            got = fn(dev)
            produced[(agent, rnd, idx)] = {
                k: pd.Series(v, index=dev.index) for k, v in dict(got).items()}
        except Exception as exc:                      # noqa: BLE001
            exec_fail.append((f.name, f'{type(exc).__name__}: {exc}'))
    n_cols = sum(len(v) for v in produced.values())
    print(f'  definitions: {len(produced)} executed, {len(exec_fail)} failed, '
          f'{n_cols} columns produced')
    for name, why in exec_fail:
        print(f'      FAILED {name}: {why}')
    # ------------------------------------------------ identify and assemble
    # Index every candidate record by name, in the order the run produced it.
    for i, c in enumerate(cands):
        c['_ord'] = i
        sc = c.get('agent_scope') or ''
        c['_agent'] = sc.split(':')[0]
        c['_round'] = int(sc.split(':r')[-1]) if ':r' in sc else -1
        c['_logic'] = _norm(c.get('logic') or '')

    by_name = {}
    for c in sorted(cands, key=lambda x: (x['_round'], x['_ord'])):
        by_name.setdefault(c['feature'], []).append(c)

    # which (agent, round) actually persisted each name
    persisted_by = {e['feature']: (e.get('agent'), e.get('round'))
                    for e in persisted}

    # a column's values, searched in the producing agent-round first
    def column_for(agent, rnd, name):
        for (ag, r, _i), cols in produced.items():
            if ag == agent and r == rnd and name in cols:
                return cols[name]
        for cols in produced.values():               # any producer
            if name in cols:
                return cols[name]
        return None

    rows, series = [], {}
    for name, group in by_name.items():
        # distinct formulas under this name, in production order
        seen_logic = {}
        for c in group:
            seen_logic.setdefault(c['_logic'], []).append(c)
        for j, (logic, members) in enumerate(seen_logic.items()):
            # The producer that actually persisted this name is not
            # necessarily the first member of its formula group -- the run
            # persisted per agent-round, and the top-ranked instance could be
            # any of them. Attribute the group to the PERSISTED producer when
            # it is in this group, otherwise to the earliest member.
            owner = next((m for m in members
                          if (m['_agent'], m['_round']) == persisted_by.get(name)),
                         None)
            first = owner or members[0]
            agent, rnd = first['_agent'], first['_round']
            h = _digest(logic)
            fid = name if j == 0 else f'{name}__{agent}{rnd}_{h}'
            was_persisted = owner is not None
            # a distinct formula that never reached the baseline because
            # another agent had taken the name first
            blocked = (not was_persisted and name in persisted_by)
            s = column_for(agent, rnd, name)
            rows.append(dict(
                feature_id=fid, original_name=name, agent=agent, round=rnd,
                logic_digest=h, gain=first.get('gain'),
                n_producers=len(members),
                duplicate_of=';'.join(
                    f"{m['_agent']}:r{m['_round']}" for m in members[1:]),
                persisted_in_run=bool(was_persisted),
                blocked_by_name_collision=bool(blocked),
                materialised=s is not None,
                logic=(first.get('logic') or '')[:400]))
            if s is not None and (was_persisted or blocked):
                series[fid] = s

    prov = pd.DataFrame(rows).sort_values(['round', 'original_name'])
    prov.to_csv(out_dir / 'feature_provenance.csv', index=False,
                encoding='utf-8-sig')

    rep = pd.DataFrame(series, index=dev.index)
    n_block = int(prov['blocked_by_name_collision'].sum())
    print()
    print(f'  provenance : {len(prov)} distinct (name, formula) pairs')
    print(f'  recovered  : {rep.shape[1]} columns x {rep.shape[0]} rows')
    print(f'      of which persisted in the run      : '
          f'{int(prov["persisted_in_run"].sum())}')
    print(f'      distinct formulas BLOCKED by a name collision: {n_block}')

    # ------------------------------------------------------------- verify
    print()
    print('  VERIFICATION against the run record:')
    pnames = {e['feature'] for e in persisted}
    got = set(rep.columns)
    missing = sorted(pnames - got)
    print(f'    [{"ok " if not missing else "MISS"}] all {len(pnames)} '
          f'persisted features recovered'
          + (f' -- MISSING {missing[:6]}' if missing else ''))
    print(f'    [{"ok " if len(rep) == len(dev) else "FAIL"}] row count equals '
          f'the development population ({len(rep)} == {len(dev)})')
    print(f'    [{"ok " if rep.index.equals(dev.index) else "FAIL"}] index is '
          f'identical to the development population')
    allnan = [c for c in rep.columns if rep[c].isna().all()]
    print(f'    [{"ok " if not allnan else "WARN"}] columns that are entirely '
          f'NaN: {len(allnan)}')
    const = [c for c in rep.columns
             if rep[c].nunique(dropna=True) <= 1 and c not in allnan]
    print(f'    [{"ok " if not const else "WARN"}] constant columns: '
          f'{len(const)}')
    if len(rep.columns):
        rep.to_parquet(out_dir / 'recovered_features_development.parquet')
    json.dump(dict(
        source_run=str(run_dir), cell=cell_name,
        recovered_columns=int(rep.shape[1]), rows=int(rep.shape[0]),
        persisted_in_run=int(prov['persisted_in_run'].sum()),
        blocked_by_name_collision=n_block,
        distinct_name_formula_pairs=len(prov),
        definitions_executed=len(produced), definitions_failed=len(exec_fail),
        all_nan_columns=allnan, constant_columns=const,
        missing_persisted=missing,
        original_failure=(manifest.get('failure') or {}).get('type'),
        note=("Gains are the run own measurements, copied from "
              "candidates.jsonl; nothing was re-evaluated. Column VALUES were "
              "re-executed from the saved definitions because they were never "
              "serialised."),
    ), (out_dir / 'recovery_report.json').open('w', encoding='utf-8'),
        indent=2, ensure_ascii=False)
    print()
    print(f'  written    : {out_dir}')
    return dict(run_dir=run_dir, out_dir=out_dir, dev=dev, cands=cands,
                persisted=persisted, rounds=rounds, manifest=manifest,
                produced=produced, exec_fail=exec_fail, cell=cell,
                prov=prov, rep=rep)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    recover(paths.project_root() / 'runs' / a.run if '/' not in a.run
            and '\\' not in a.run else Path(a.run), a.out)
