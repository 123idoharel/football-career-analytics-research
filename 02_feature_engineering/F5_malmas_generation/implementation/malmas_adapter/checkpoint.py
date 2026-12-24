# -*- coding: utf-8 -*-
"""Per-cell and per-round checkpoints, and the integrity check behind them.

Approved 2026-12-21, before the 32 production runs.

The failure this exists to prevent is not hypothetical. P1 completed four
rounds and 78 paid calls, then died at the parquet export: the directory
existed, the logs were intact, and every derived output was missing. A
launcher that decides "done" from the presence of a directory would have
skipped it; one that decides from `COMPLETE.json` written only after an
integrity check would have re-run it, and one that reads the round
checkpoints could have resumed it without paying again.

Two markers, with different jobs:

  `checkpoints/round_<k>.json`  written at each round boundary, from inside
                                the run. Records what the round produced and
                                what it cost, so an interrupted cell can say
                                which rounds are already paid for.

  `COMPLETE.json`               written ONLY after `verify()` passes. Carries
                                a SHA-256 for every artefact it names, so a
                                later truncation is detectable rather than
                                silently inherited.

Nothing here writes a credential: the only key-related value recorded
anywhere in this package is the non-reversible fingerprint.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .paths import long_path

#: Artefacts a finished cell must have. Each is (name, required).
REQUIRED_ARTEFACTS: Tuple[Tuple[str, bool], ...] = (
    ('manifest.json', True),
    ('candidates.csv', True),
    ('feature_provenance.csv', True),
    ('accepted_features_development.parquet', True),
    ('prompt_digests.json', True),
    ('logs/api_calls.jsonl', True),       # the spend record
    ('logs/candidates.jsonl', True),
    ('logs/events.jsonl', True),
    ('logs/exchanges.jsonl', True),
    ('sample_strata.csv', False),         # only for sampled cells
)

COMPLETE_NAME = 'COMPLETE.json'


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(long_path(path), 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------- rounds
def write_round(run_dir, round_idx: int, payload: dict) -> Optional[Path]:
    """Checkpoint one completed round. Never raises into a paid run."""
    try:
        d = Path(run_dir) / 'checkpoints'
        d.mkdir(parents=True, exist_ok=True)
        p = d / f'round_{int(round_idx)}.json'
        rec = {'round': int(round_idx), 'written_at': round(time.time(), 3),
               **(payload or {})}
        p.write_text(json.dumps(rec, ensure_ascii=False, indent=2,
                                default=str), encoding='utf-8')
        return p
    except Exception:                                      # noqa: BLE001
        return None


def rounds_done(run_dir) -> List[int]:
    d = Path(run_dir) / 'checkpoints'
    if not d.is_dir():
        return []
    out = []
    for p in d.glob('round_*.json'):
        try:
            out.append(int(json.loads(p.read_text(encoding='utf-8'))['round']))
        except Exception:                                  # noqa: BLE001
            continue
    return sorted(out)


def paid_calls_recorded(run_dir) -> Tuple[int, float]:
    """(calls, spend_usd) from the append-only record, not from the manifest.

    The manifest is written at the end; this file is appended as the calls
    happen, so it is the figure that survives an interruption.
    """
    p = Path(run_dir) / 'logs' / 'api_calls.jsonl'
    if not p.exists():
        return 0, 0.0
    n = 0
    spend = 0.0
    for line in p.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:                                  # noqa: BLE001
            continue           # a torn line is not counted, and is reported
        n += 1
        spend += float(rec.get('cost_usd') or 0.0)
    return n, round(spend, 6)


# --------------------------------------------------------------- integrity
def verify(run_dir, expect_rounds: Optional[int] = None) -> dict:
    """Is this cell genuinely finished and internally consistent?

    Checks presence, then that the artefacts AGREE with each other -- a
    parquet that opens but holds none of the features the provenance names is
    a failed export wearing a successful one's clothes.
    """
    run = Path(run_dir)
    problems: List[str] = []
    facts: Dict[str, object] = {}

    if not run.is_dir():
        return {'ok': False, 'problems': ['the run directory does not exist'],
                'facts': facts}

    for name, required in REQUIRED_ARTEFACTS:
        p = run / name
        if not p.exists():
            if required:
                problems.append(f'missing: {name}')
            continue
        if p.stat().st_size == 0:
            problems.append(f'empty: {name}')

    # the manifest must say it succeeded
    man = run / 'manifest.json'
    if man.exists():
        try:
            m = json.loads(man.read_text(encoding='utf-8'))
            status = str(m.get('status', '')).lower()
            facts['status'] = status or '(absent)'
            if status and status not in ('ok', 'complete', 'completed',
                                         'success', 'succeeded'):
                problems.append(f'manifest status is {status!r}')
            if m.get('error') or m.get('error_type'):
                problems.append(
                    f'manifest records an error: {m.get("error_type")}')
            facts['cell'] = m.get('cell')
        except Exception as e:                             # noqa: BLE001
            problems.append(f'manifest.json does not parse: {type(e).__name__}')

    # the spend record must be line-by-line intact: it is the money
    api = run / 'logs' / 'api_calls.jsonl'
    if api.exists():
        torn = 0
        for line in api.read_text(encoding='utf-8').splitlines():
            if not line.strip():
                continue
            try:
                json.loads(line)
            except Exception:                              # noqa: BLE001
                torn += 1
        if torn:
            problems.append(f'{torn} torn line(s) in api_calls.jsonl')
        calls, spend = paid_calls_recorded(run)
        facts['paid_calls'] = calls
        facts['spend_usd'] = spend

    # provenance and the exported matrix must describe the same features
    prov = run / 'feature_provenance.csv'
    pq = run / 'accepted_features_development.parquet'
    if prov.exists() and pq.exists():
        try:
            import pandas as pd
            pv = pd.read_csv(prov)
            cols = set(pd.read_parquet(pq).columns)
            named = [str(x) for x in pv['feature']]
            facts['provenance_features'] = len(named)
            absent = [f for f in named if f not in cols]
            if absent:
                problems.append(
                    f'{len(absent)} feature(s) in provenance are absent from '
                    f'the parquet, e.g. {absent[:3]}')
            # the join key the manifest claims must actually be there, and
            # must actually be unique -- a matrix feature selection cannot
            # join is not a finished output, however complete it looks
            try:
                mm = json.loads((run / 'manifest.json').read_text(
                    encoding='utf-8')) if (run / 'manifest.json').exists()                     else {}
                fm = mm.get('feature_matrix') or {}
                keys = list(fm.get('join_keys') or [])
                facts['join_keys'] = keys
                if keys:
                    frame = pd.read_parquet(pq, columns=keys)
                    if frame[keys].duplicated().any():
                        problems.append(
                            f'the join key {keys} is not unique per row')
                elif fm:
                    problems.append('the feature matrix carries no join key, '
                                    'so it aligns by row order alone')
            except Exception as e:                         # noqa: BLE001
                problems.append(f'cannot check the join key: '
                                f'{type(e).__name__}: {e}'[:160])
        except Exception as e:                             # noqa: BLE001
            problems.append(f'cannot compare provenance to parquet: '
                            f'{type(e).__name__}: {e}'[:160])

    # definitions must exist for a cell that persisted anything
    defs = sorted((run / 'definitions').glob('*.py')) \
        if (run / 'definitions').is_dir() else []
    facts['definition_modules'] = len(defs)
    if facts.get('provenance_features') and not defs:
        problems.append('features were persisted but no definition module '
                        'was kept, so none of them can be reproduced')

    done = rounds_done(run)
    facts['rounds_checkpointed'] = done
    if expect_rounds is not None and done and len(done) < expect_rounds:
        problems.append(f'only {len(done)} of {expect_rounds} rounds '
                        'checkpointed')

    return {'ok': not problems, 'problems': problems, 'facts': facts}


def mark_complete(run_dir, expect_rounds: Optional[int] = None) -> dict:
    """Write COMPLETE.json -- but only if the cell verifies.

    Returns the verification result either way. A cell that fails is left
    WITHOUT the marker, so the launcher re-runs it rather than inheriting a
    broken export.
    """
    run = Path(run_dir)
    res = verify(run, expect_rounds=expect_rounds)
    if not res['ok']:
        return res
    digests = {}
    for name, _req in REQUIRED_ARTEFACTS:
        p = run / name
        if p.exists():
            digests[name] = {'sha256': sha256(p), 'bytes': p.stat().st_size}
    for p in sorted((run / 'definitions').glob('*.py')) \
            if (run / 'definitions').is_dir() else []:
        digests[f'definitions/{p.name}'] = {'sha256': sha256(p),
                                            'bytes': p.stat().st_size}
    (run / COMPLETE_NAME).write_text(json.dumps(
        {'completed_at': round(time.time(), 3),
         'facts': res['facts'], 'artefacts': digests},
        ensure_ascii=False, indent=2, default=str), encoding='utf-8')
    res['marker'] = str(run / COMPLETE_NAME)
    return res


def is_complete(run_dir, recheck_digests: bool = True) -> Tuple[bool, str]:
    """(done, why). Done means the marker exists AND still describes the files.

    With `recheck_digests` the stored SHA-256s are recomputed, so a file
    truncated or rewritten after completion fails here instead of being
    skipped as finished.
    """
    run = Path(run_dir)
    marker = run / COMPLETE_NAME
    if not marker.exists():
        return False, 'no COMPLETE.json'
    try:
        rec = json.loads(marker.read_text(encoding='utf-8'))
    except Exception as e:                                 # noqa: BLE001
        return False, f'COMPLETE.json does not parse ({type(e).__name__})'
    if not recheck_digests:
        return True, 'marker present'
    for name, meta in (rec.get('artefacts') or {}).items():
        p = run / name
        if not p.exists():
            return False, f'{name} named by the marker is gone'
        if p.stat().st_size != meta.get('bytes'):
            return False, f'{name} changed size since completion'
        if sha256(p) != meta.get('sha256'):
            return False, f'{name} changed content since completion'
    return True, f'verified, {len(rec.get("artefacts") or {})} artefacts intact'
