# -*- coding: utf-8 -*-
"""Path resolution for the MALMAS integration.

Every path used anywhere in the adapter is resolved here, once, from this file's
own location. Nothing resolves a path from the current working directory, because
upstream MALMAS changes the working directory semantics (its prompt paths and its
cache_dir are both relative), and because the project lives under a non-ASCII path.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

# .../stage_03_advanced/implementation/malmas_adapter/paths.py
ADAPTER_DIR = Path(__file__).resolve().parent
IMPLEMENTATION_DIR = ADAPTER_DIR.parent
BRANCH_DIR = IMPLEMENTATION_DIR.parent                      # stage_03_advanced
FEATURE_ENGINEERING_DIR = BRANCH_DIR.parent

# --- the shared raw layer, consumed READ-ONLY -------------------------------
SHARED_LAYER = FEATURE_ENGINEERING_DIR / 'stage_01_data_construction' / 'enriched'
INPUT_SPECIFICATION = SHARED_LAYER / 'INPUT_SPECIFICATION.json'
FIELD_ROLE_REGISTRY = SHARED_LAYER / 'FIELD_ROLE_REGISTRY.csv'
DATASET_INVENTORY = SHARED_LAYER / 'DATASET_INVENTORY.csv'
SHARED_README = SHARED_LAYER / 'README.md'

# --- this branch ------------------------------------------------------------
PROMPT_DIR = IMPLEMENTATION_DIR / 'prompt_files'
#: Run outputs live directly under the branch, NOT under implementation/, and
#: cells get a short code. The project sits 174 characters deep and Windows
#: MAX_PATH is active on this machine (LongPathsEnabled = 0), so upstream's own
#: relative writes -- memory_files/<task>/<task_name>/<seed>/... -- would exceed
#: 260 characters from any deeper root. See long_path() for our own writes.
RUNS_DIR = BRANCH_DIR / 'runs'
REPORTS_DIR = IMPLEMENTATION_DIR / 'reports'
SOURCE_MANIFEST = BRANCH_DIR / 'reference' / 'MALMAS_SOURCE_MANIFEST.md'

# --- upstream MALMAS, out of tree, read-only, never modified ----------------
_DEFAULT_UPSTREAM = Path(os.path.expanduser('~')) / 'malmas_upstream'


def upstream_root() -> Path:
    """The upstream MALMAS checkout.

    Overridable with MALMAS_UPSTREAM so the checkout location is never hardcoded
    into an experiment artifact. Never inside this repository.
    """
    p = Path(os.environ.get('MALMAS_UPSTREAM', str(_DEFAULT_UPSTREAM))).resolve()
    try:
        p.relative_to(FEATURE_ENGINEERING_DIR.resolve())
    except ValueError:
        return p
    raise RuntimeError(
        'The upstream MALMAS checkout must live OUTSIDE the project tree; '
        f'got {p}'
    )


def load_specification() -> dict:
    with open(INPUT_SPECIFICATION, encoding='utf-8') as fh:
        return json.load(fh)


def cell_parquet(rel_path: str) -> Path:
    """Resolve a path as written in INPUT_SPECIFICATION ('enriched/data/...')."""
    rel = rel_path.replace(chr(92), '/')
    if rel.startswith('enriched/'):
        rel = rel[len('enriched/'):]
    return SHARED_LAYER / rel


#: short, stable codes -- see the MAX_PATH note on RUNS_DIR
OBJECTIVE_CODE = {'classification_A': 'cA', 'classification_B': 'cB',
                  'market_value': 'mv', 'destination_performance': 'dp'}


def short_cell_code(cell_key: str) -> str:
    objective, position, setting = cell_key.split('/')
    return f'{OBJECTIVE_CODE[objective]}_{position}_{setting[0]}'


def run_dir(cell_key: str, tag: str) -> Path:
    return RUNS_DIR / tag / short_cell_code(cell_key)


def long_path(path) -> str:
    """Windows extended-length form, so our own writes cannot hit MAX_PATH.

    Applied only to absolute paths we construct ourselves. Upstream's relative
    writes are handled by keeping the run root short instead.
    """
    s = str(Path(path).resolve())
    if os.name == 'nt' and not s.startswith(chr(92) * 2):
        return chr(92) * 2 + '?' + chr(92) + s
    return s
