# -*- coding: utf-8 -*-
"""Run artefacts: definitions, gains, prompts, dependencies and provenance.

Plan section 14.3. Upstream discards nearly all of this (T5), so every record
is written here. Nothing written by this module can contain a credential: the
only key-related value recorded anywhere is the non-reversible fingerprint.
"""
from __future__ import annotations

import json
import platform
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd

from .paths import long_path

#: Upstream gathers six agent coroutines concurrently and awaits each LLM call
#: through asyncio.to_thread, so these appenders are called from several real
#: threads. An unsynchronised `open(..., 'a'); write()` is NOT atomic as a
#: unit: offline validation on 2026-12-19 produced a TORN record -- one line
#: ending mid-object and a stray `false}` on the next. Since api_calls.jsonl is
#: the spend record, a corrupt line there is the one thing that must not
#: happen. One process-wide lock serialises every append; the writes are tiny
#: and rare, so contention is irrelevant.
_APPEND_LOCK = threading.Lock()


def append_jsonl(path: Path, record: dict) -> None:
    """Append one JSON object as one line, atomically with respect to the
    other threads in this process."""
    line = json.dumps(record, ensure_ascii=False, default=str) + chr(10)
    with _APPEND_LOCK:
        with open(long_path(path), 'a', encoding='utf-8') as fh:
            fh.write(line)
            fh.flush()


class RunStore:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.definitions = self.root / 'definitions'
        self.logs = self.root / 'logs'
        for d in (self.root, self.definitions, self.logs):
            d.mkdir(parents=True, exist_ok=True)
        self.candidates: List[dict] = []
        self.events: List[dict] = []

    # -- generated code ----------------------------------------------------
    def write_definition(self, name: str, source: str) -> Path:
        safe = ''.join(ch if (ch.isalnum() or ch in '._-') else '_'
                       for ch in name)[:60]
        path = self.definitions / f'{safe}.py'
        with open(long_path(path), 'w', encoding='utf-8') as fh:
            fh.write(source)
        return path

    # -- candidate records -------------------------------------------------
    def record_candidate(self, record: dict) -> None:
        self.candidates.append(record)
        append_jsonl(self.logs / 'candidates.jsonl', record)

    def record_event(self, kind: str, **fields) -> None:
        rec = {'t': round(time.time(), 3), 'event': kind, **fields}
        self.events.append(rec)
        append_jsonl(self.logs / 'events.jsonl', rec)

    # -- prompts, recorded as sent ----------------------------------------
    def write_prompt(self, scope: str, kind: str, system: str, user: str,
                     response: str = '') -> None:
        """Record the exact bytes of one exchange.

        Appended to a single JSONL rather than one file per call: run
        directories live under a 174-character path on this machine, and
        hundreds of per-call filenames is how MAX_PATH problems return.
        """
        append_jsonl(self.logs / 'exchanges.jsonl',
                     {'t': round(time.time(), 3), 'scope': scope,
                      'kind': kind, 'system': system, 'user': user,
                      'response': response})

    # -- the manifest ------------------------------------------------------
    def write_manifest(self, manifest: dict) -> Path:
        path = self.root / 'manifest.json'
        path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2,
                                   default=str), encoding='utf-8')
        return path

    def write_tables(self) -> None:
        if self.candidates:
            pd.DataFrame(self.candidates).to_csv(
                self.root / 'candidates.csv', index=False, encoding='utf-8-sig')


def environment_record() -> dict:
    import numpy, pandas, sklearn
    try:
        import xgboost
        xgb = xgboost.__version__
    except Exception:                                   # noqa: BLE001
        xgb = 'absent'
    try:
        import anthropic
        ant = anthropic.__version__
    except Exception:                                   # noqa: BLE001
        ant = 'absent'
    return {'python': sys.version.split()[0], 'platform': platform.platform(),
            'numpy': numpy.__version__, 'pandas': pandas.__version__,
            'scikit_learn': sklearn.__version__, 'xgboost': xgb,
            'anthropic': ant}
