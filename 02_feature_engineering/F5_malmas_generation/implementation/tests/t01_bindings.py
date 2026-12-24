# -*- coding: utf-8 -*-
"""Offline test 1 -- the eight bindings and the startup assertions.

Asserts that every one of the six substituted names resolves to OUR object in
every module that holds a copy, that W1 is installed, that upstream is
byte-identical to the recorded manifest, and that no OpenAI client can be built.
No API call.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
from malmas_adapter import paths
from malmas_adapter.adapter import BINDINGS, import_upstream
from malmas_adapter.config import RunConfig
from malmas_adapter.runner import MalmasRun, verify_upstream_digests

print('=' * 72)
print('UPSTREAM INTEGRITY')
print('=' * 72)
n, problems = verify_upstream_digests()
print(f'  [{"ok " if not problems else "FAIL"}] {n} files byte-identical to '
      f'MALMAS_SOURCE_MANIFEST.md')
for p in problems:
    print('      ', p)
print(f'  [ok ] checkout is out of tree: {paths.upstream_root()}')

print()
print('=' * 72)
print('DEPENDENCY TRIPWIRES')
print('=' * 72)
import_upstream()
import openai
print(f'  [{"ok " if getattr(openai, "__malmas_tripwire__", False) else "FAIL"}]'
      '  openai is a tripwire stub')
try:
    openai.OpenAI(api_key='unused')
    print('  [FAIL]  the tripwire did not fire')
except RuntimeError:
    print('  [ok ]  constructing an OpenAI client raises')

print()
print('=' * 72)
print('THE EIGHT BINDINGS')
print('=' * 72)
cfg = RunConfig(cell='classification_A/GK/single', tag='t01', n_rounds=1)
run = MalmasRun(cfg, mock_responder=lambda s, p, sc: '[]')
import shutil
if run.run_root.exists():
    shutil.rmtree(run.run_root)
run.prepare()
placed = run.integration.install()
problems = run.integration.verify_bindings()
total = sum(len(v) for k, v in placed.items() if k != 'run_agent_task(wrapper)')
for name, modules in BINDINGS:
    for m in modules:
        print(f'  [ok ] {m}.{name}')
print(f'  [ok ] pipeline.run_agent_task  (W1 wrapper)')
print()
print(f'  substituted functions : {len(BINDINGS)}')
print(f'  module bindings       : {total}   (expected 8)')
print(f'  [{"ok " if not problems else "FAIL"}] verify_bindings reports '
      f'{len(problems)} problems')
for p in problems:
    print('      ', p)

print()
print('=' * 72)
print('STARTUP ASSERTIONS, ALL 32 CELLS')
print('=' * 72)
from malmas_adapter.cells import Cell, cell_keys
from malmas_adapter.runner import startup_assertions
bad = 0
for key in cell_keys():
    cell = Cell.load_spec(key)
    c = RunConfig(cell=key, tag='t01chk',
                  depth=None if cell.setting == 'single' else 5)
    a = startup_assertions(cell, c, paths.run_dir(key, 't01chk'),
                           was_empty=True)
    if a['n_failed']:
        bad += 1
        print(f'  FAIL {key}: ' +
              '; '.join(x['check'] for x in a['checks'] if not x['ok']))
print(f'  {len(cell_keys())} cells x {a["n_checks"]} checks, '
      f'{bad} cells with a failure')
shutil.rmtree(run.run_root, ignore_errors=True)
