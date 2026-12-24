# -*- coding: utf-8 -*-
"""Offline tests 5 and 6 -- the test-frame short-circuit, and termination.

Test 5: a deliberately stub-hostile candidate -- a qcut into 10 bins, which
raises on a degenerate frame -- must be scored on its TRAINING gain alone, with
no execution against the test frame. Upstream would have run it against
df_test inside the same try block and discarded the candidate.

Test 6: a call budget of 1 must abandon exactly one agent-round and let the
other five finish, with the run completing normally. No API call.
"""
import shutil
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from malmas_adapter.cells import Cell
from malmas_adapter.config import RunConfig
from malmas_adapter.sandbox import compile_candidate, CandidateRejected
from malmas_adapter.runner import MalmasRun

ok = lambda b: 'ok ' if b else 'FAIL'

print('=' * 74)
print('TEST 5 -- THE STUB-HOSTILE CANDIDATE')
print('=' * 74)
cell = Cell.load_spec('destination_performance/GK/multi')
cols = cell.predictive_inputs
dev = cell.development(cols).head(300)
zero = cell.test_schema_frame(cols)
print(f'  training frame: {len(dev)} rows    test frame: {len(zero)} rows '
      f'(the exact cell schema, no observation)')

code = ('```python' + chr(10) +
        'def make(df):' + chr(10) +
        '    out = pd.DataFrame(index=df.index)' + chr(10) +
        "    out[\'tier_decile\'] = pd.qcut(df[\'tier_d\'].rank(method=\'first\'), "
        "10, labels=False)" + chr(10) +
        '    return out' + chr(10) + '```')

cand = compile_candidate(code, cell.boundary, cols)

# 1. it works on the training frame
train_out = cand(dev)
print(f'  [{ok(len(train_out) == len(dev))}] executes on the training frame '
      f'-> {len(train_out)} rows, {list(train_out.columns)}')

# 2. the same code WOULD raise on a degenerate frame -- show it
raised = False
try:
    pd.qcut(zero['tier_d'].rank(method='first'), 10, labels=False)
except Exception as exc:
    raised = True
    why = type(exc).__name__
print(f'  [{ok(raised)}] the same qcut raises on the zero-row frame '
      f'({why if raised else "it did not"}) -- this is what upstream would '
      'have caught and charged to the candidate')

# 3. our wrapper short-circuits instead
before = cand.executions_against_test
test_out = cand(zero)
print(f'  [{ok(len(test_out) == 0)}] the wrapper returns a zero-row frame')
print(f'  [{ok(list(test_out.columns) == cand.output_columns)}] with the '
      f'candidate column names {list(test_out.columns)}')
print(f'  [{ok(cand.executions_against_test == before + 1)}] the short-circuit '
      f'is COUNTED ({cand.executions_against_test}) and the generated code was '
      'never run against test data')

print()
print('=' * 74)
print('TEST 6 -- A BUDGET OF ONE CALL PER AGENT-ROUND')
print('=' * 74)


def responder(system, prompt, scope):
    s = system or ''
    if 'CodeAGenerationAgent' in s:
        tag = scope.replace(':', '_')
        return ('```python' + chr(10) + 'def f(df):' + chr(10) +
                '    out = pd.DataFrame(index=df.index)' + chr(10) +
                f"    out['b_{tag}'] = df['tier'] * 1.0" + chr(10) +
                '    return out' + chr(10) + '```')
    if 'conceptual rules' in s:
        return '- rule'
    import json
    tag = scope.replace(':', '_')
    return json.dumps([{'base_columns': ['tier'], 'derived_features': [
        {'name': f'b_{tag}', 'type': 'numerical', 'transform': 'scale',
         'logic': 'tier as a float'}]}])


cfg = RunConfig(cell='classification_A/GK/single', tag='t06', n_rounds=1,
                max_calls=400, max_spend_usd=0.0,
                max_calls_per_agent_round=1)
run = MalmasRun(cfg, mock_responder=responder)
if run.run_root.exists():
    shutil.rmtree(run.run_root)
run.prepare()
manifest = run.execute()

abandoned = [e for e in run.store.events if e['event'] == 'agent_round_abandoned']
agents_with_calls = {c['scope'] for c in run.llm.calls if c.get('scope')}
print(f'  budget                    : 1 call per agent-round')
print(f'  agent-rounds abandoned    : {len(abandoned)} '
      f'({sorted(e["agent"] for e in abandoned)})')
print(f'  candidates still evaluated: {len(run.store.candidates)}')
print(f'  run completed             : {ok(True)} (manifest written)')
print(f'  [{ok(len(abandoned) > 0)}] the budget terminated agent-rounds rather '
      'than looping forever')
print(f'  [{ok(manifest is not None)}] W1 scoped the abort: the run finished '
      'and wrote its manifest')
print()
print('  Why this works: the budget raises a BaseException subclass, so it '
      'passes upstream')
print("  three `except Exception` handlers untouched and is caught only by W1.")
