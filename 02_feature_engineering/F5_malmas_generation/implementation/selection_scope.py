# -*- coding: utf-8 -*-
"""Which units a LLM SELECT stage covers, and what it is allowed to write.

LLM SELECT runs in STAGES. Stage 1 (classification_A, classification_B,
market_value -- 24 units) is CLOSED: approved 2026-12-23, selection applied,
datasets materialised. Stage 2 is destination_performance -- 8 units.

The two stages share one pipeline and one approved rule. They must not share
one output file. Every pooled artefact a stage writes is suffixed, and a stage
may only touch the objective codes it owns:

    stage 'completed'  ->  cA/ cB/ mv/   LLM_SELECT_RESULTS.csv
    stage 'dp'         ->  dp/          LLM_SELECT_RESULTS_dp.csv

`assert_writable` is the guard. It is called before any write in the scoped
scripts, so a dp run that tried to land in `final/mv/` fails instead of
overwriting a closed result.

The default scope everywhere is 'completed', so re-running any stage-1 script
with no arguments reproduces stage 1 exactly as it stands.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from export_for_selection import OBJ_CODE, SET_CODE, OUT     # noqa: E402

LS = OUT / 'selection' / 'llm_select'

SCOPES = {
    'completed': {
        'objectives': ('classification_A', 'classification_B', 'market_value'),
        'codes': ('cA', 'cB', 'mv'),
        'suffix': '',
        'n_units': 24,
        'n_candidates': 2890,
        #: reproduced exactly by apply_selection.py; see
        #: LLM_SELECT_SENSITIVITY_ANALYSIS.md and FINAL_SELECTION_REPORT.md
        'expect': {'total': 1619, 'orig': 914, 'gen': 705,
                   'rank_only': 7, 'units': 24},
    },
    'dp': {
        'objectives': ('destination_performance',),
        'codes': ('dp',),
        'suffix': '_dp',
        'n_units': 8,
        #: not yet known: MALMAS is still generating. Filled by
        #: build_candidate_datasets.py --scope dp and asserted thereafter.
        'n_candidates': None,
        #: no sensitivity analysis is run for stage 2 -- the rule was approved
        #: on stage-1 evidence and is applied as approved. Nothing to reproduce.
        'expect': None,
    },
}


def spec(scope: str) -> dict:
    if scope not in SCOPES:
        raise SystemExit('unknown scope %r; choose from %s'
                         % (scope, ', '.join(SCOPES)))
    return SCOPES[scope]


def suffix(scope: str) -> str:
    return spec(scope)['suffix']


def cells(scope: str, registry: Path = None) -> list:
    """The exported cells of this scope, in a stable order.

    Reads REGISTRY.csv, which only ever lists cells MALMAS has COMPLETED, so
    a partially generated stage simply yields fewer units rather than failing.
    """
    reg = pd.read_csv(registry or (OUT / 'REGISTRY.csv'))
    reg = reg[reg['objective'].isin(spec(scope)['objectives'])]
    return sorted(reg['cell'])


def expected_cells(scope: str) -> list:
    """Every unit the scope will eventually hold, complete or not."""
    out = []
    for o in spec(scope)['objectives']:
        for p in ('DEF', 'FWD', 'GK', 'MID'):
            for st in ('multi', 'single'):
                out.append('%s/%s/%s' % (o, p, st))
    return sorted(out)


def missing_cells(scope: str) -> list:
    """Units this scope expects that MALMAS has not exported yet."""
    have = set(cells(scope))
    return [k for k in expected_cells(scope) if k not in have]


def sub(unit: str) -> str:
    """'destination_performance/DEF/multi' -> 'dp/DEF_m'."""
    o, p, st = unit.split('/')
    return OBJ_CODE[o] + '/' + p + '_' + SET_CODE[st]


def assert_writable(scope: str, path) -> None:
    """Refuse to write outside the objective codes this scope owns.

    Stage 1 is closed. Nothing a stage-2 run does may reach cA/, cB/ or mv/.
    """
    p = Path(path).resolve()
    owned = set(spec(scope)['codes'])
    foreign = {c for c in OBJ_CODE.values() if c not in owned}
    for part in p.parts:
        if part in foreign:
            raise AssertionError(
                'scope %r may not write to %s: the path enters %r, which '
                'belongs to another stage. Stage 1 (cA/cB/mv) is closed.'
                % (scope, p, part))


def add_scope_argument(parser, default: str = 'completed'):
    parser.add_argument('--scope', choices=sorted(SCOPES), default=default,
                        help="which LLM SELECT stage to operate on; "
                             "'completed' = the closed 24-unit stage 1, "
                             "'dp' = destination_performance (stage 2)")
    return parser


def banner(scope: str) -> None:
    s = spec(scope)
    have = cells(scope)
    miss = missing_cells(scope)
    print('  SCOPE %s  (%s)' % (scope, ', '.join(s['objectives'])))
    print('    units exported by MALMAS: %d of %d'
          % (len(have), len(expected_cells(scope))))
    if miss:
        print('    NOT YET EXPORTED (%d): %s'
              % (len(miss), ', '.join(k.split('/', 1)[1] for k in miss)))
    if s['suffix']:
        print('    pooled artefacts carry the suffix %r' % s['suffix'])
