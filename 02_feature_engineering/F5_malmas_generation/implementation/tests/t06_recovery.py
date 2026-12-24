# -*- coding: utf-8 -*-
"""Offline test 6b -- failure handling, and the hazard it exposed.

Part A is a measurement, not an assertion: an ORDINARY exception raised inside
a generation call is swallowed by upstream's `while True: except Exception:
continue`, so a persistent failure makes the run spin instead of failing. The
first version of this test raised a RuntimeError and hung for twenty minutes,
which is how the hazard was found.

Part B asserts the fix: after MAX_CONSECUTIVE_API_FAILURES consecutive failures
in one agent-round the adapter escalates to PersistentApiFailure, a
BaseException subclass, which passes upstream's handlers, stops the run, and
triggers the partial-record path -- so a run killed mid-flight still leaves its
spend, its candidates, its assertions and its provenance on disk.

No API call. The "API failures" are raised by the mock responder.
"""
import json
import shutil
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from malmas_adapter.config import RunConfig
from malmas_adapter.llm import (MAX_CONSECUTIVE_API_FAILURES,
                                PersistentApiFailure)
from malmas_adapter.runner import MalmasRun

ok = lambda b: 'ok ' if b else 'FAIL'
#: Enough for the whole first round to generate, be evaluated and persist,
#: so the failure lands on a run that has real candidates to preserve.
CALLS_BEFORE_FAILURE = 14


class SimulatedApiError(Exception):
    """What the Anthropic SDK raises on a 401, a 400 or an exhausted quota --
    an ordinary Exception, which is precisely the problem."""


print('=' * 78)
print('A. THE HAZARD, STATED (measured, not asserted)')
print('=' * 78)
print('  Upstream pipeline.py:268 is `except Exception: continue` inside a')
print('  `while True:` with no retry ceiling. An ordinary exception raised by')
print('  a generation call is therefore swallowed and retried forever.')
print()
print('  A rejected request is not billed, so the exposure is WALL CLOCK and')
print('  a silent hang, not money -- but an unattended overnight run would')
print('  never finish and would report nothing.')
print()
print(f'  The adapter now escalates after {MAX_CONSECUTIVE_API_FAILURES} '
      'consecutive failures in one')
print('  agent-round, to a BaseException subclass that upstream cannot catch.')
print('  Any success clears the counter, so transient 429s and 500s still get')
print("  upstream's retry, which is the right response to them.")

print()
print('=' * 78)
print('B. A RUN KILLED BY A PERSISTENT API FAILURE')
print('=' * 78)
state = {'n': 0}


def responder(system, prompt, scope):
    state['n'] += 1
    if state['n'] > CALLS_BEFORE_FAILURE:
        raise SimulatedApiError(
            'simulated persistent failure (stands in for a rejected key, '
            'an unresolvable model or an exhausted quota)')
    s = system or ''
    tag = scope.replace(':', '_')
    if 'CodeAGenerationAgent' in s:
        return ('```python' + chr(10) + 'def f(df):' + chr(10) +
                '    out = pd.DataFrame(index=df.index)' + chr(10) +
                f"    out['r_{tag}'] = df['age'] * 1.0" + chr(10) +
                '    return out' + chr(10) + '```')
    if 'conceptual rules' in s:
        return '- rule'
    return json.dumps([{'base_columns': ['age'], 'derived_features': [
        {'name': f'r_{tag}', 'type': 'numerical', 'transform': 'scale',
         'logic': 'age as a float'}]}])


cfg = RunConfig(cell='classification_A/GK/single', tag='t06r', n_rounds=2,
                max_calls=400, max_spend_usd=0.0)
run = MalmasRun(cfg, mock_responder=responder)
if run.run_root.exists():
    shutil.rmtree(run.run_root)
run.prepare()

raised = None
try:
    run.execute()
except BaseException as exc:                                # noqa: BLE001
    raised = exc

print()
print('ASSERTIONS')
print(f'  [{ok(isinstance(raised, PersistentApiFailure))}] the run STOPPED '
      f'rather than spinning  (got {type(raised).__name__})')
print(f'  [{ok(not isinstance(raised, Exception))}] the escape hatch is a '
      'BaseException subclass, so upstream could not swallow it')
print(f'  [{ok(len(getattr(raised, "errors", [])) == MAX_CONSECUTIVE_API_FAILURES)}] '
      f'it fired after exactly {MAX_CONSECUTIVE_API_FAILURES} consecutive '
      f'failures in one agent-round '
      f'({len(getattr(raised, "errors", []))} recorded on the raising scope)')

mf = run.run_root / 'manifest.json'
print(f'  [{ok(mf.exists())}] a manifest was written anyway')
if mf.exists():
    m = json.loads(mf.read_text(encoding='utf-8'))
    print(f'  [{ok(m.get("status") == "FAILED")}] marked status='
          f'{m.get("status")!r} — it can never be read as a complete run')
    f = m.get('failure') or {}
    print(f'  [{ok(f.get("type") == "PersistentApiFailure")}] it names the '
          f'failure: {f.get("type")}')
    missing = [k for k in ('shared_layer', 'configuration', 'llm',
                           'startup_assertions', 'upstream', 'environment')
               if k not in m]
    print(f'  [{ok(not missing)}] every provenance block is present'
          f'{"" if not missing else " — missing " + str(missing)}')
    b = m['llm']['budget']
    print(f'  [{ok(b["calls"] == CALLS_BEFORE_FAILURE)}] the spend record is '
          f'intact: {b["calls"]} successful calls, ${b["spend_usd"]:.4f}')

n_recorded = len(run.store.candidates)
cf = run.run_root / 'candidates.csv'
print(f'  [{ok(n_recorded > 0)}] the failure landed on a run with real work to '
      f'preserve: {n_recorded} candidates had been evaluated')
print(f'  [{ok(cf.exists() == (n_recorded > 0))}] candidates.csv written by '
      f'the failure path: {cf.exists()}'
      f'{"" if n_recorded else " (nothing to write)"}')
if cf.exists():
    print(f'       {len(pd.read_csv(cf, encoding="utf-8-sig"))} rows on disk')

for rel in ('logs/api_calls.jsonl', 'logs/events.jsonl',
            'logs/candidates.jsonl'):
    p = run.run_root / rel
    lines = ([l for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
             if p.exists() else [])
    n = len(lines)
    expect = n_recorded > 0 if rel.endswith('candidates.jsonl') else True
    print(f'  [{ok((n > 0) == expect)}] {rel} append-only and complete: '
          f'{n} lines')
    # Every line must be ONE whole JSON object. Six agent coroutines append
    # these files from different threads, and an unsynchronised append tore a
    # record on 2026-12-19 -- a line ending mid-object and a stray `false}` on
    # the next. api_calls.jsonl is the spend record, so this is now asserted.
    torn = []
    for i, l in enumerate(lines, 1):
        try:
            json.loads(l)
        except Exception as exc:                            # noqa: BLE001
            torn.append((i, l[:60], type(exc).__name__))
    print(f'  [{ok(not torn)}] every line parses as one whole JSON object'
          f'{"" if not torn else "  TORN: " + str(torn[:3])}')

ev = run.run_root / 'logs' / 'events.jsonl'
if ev.exists():
    kinds = {json.loads(l)['event']
             for l in ev.read_text(encoding='utf-8').splitlines() if l.strip()}
    print(f'  [{ok("persistent_api_failure" in kinds)}] the failure is '
          'recorded as an event by W1, with the error list')
    print(f'  [{ok("run_failed" in kinds)}] and the run-level failure is '
          'recorded too')

cl = run.run_root / 'logs' / 'api_calls.jsonl'
if cl.exists():
    errs = [json.loads(l) for l in cl.read_text(encoding='utf-8').splitlines()
            if l.strip() and 'error' in json.loads(l)]
    counts = [e.get('consecutive_failures') for e in errs]
    n_agents = len(cfg.agents)
    bound = n_agents * MAX_CONSECUTIVE_API_FAILURES
    print(f'  [{ok(all(c is not None for c in counts))}] every failed attempt '
          f'is logged with its consecutive count')
    print(f'  [{ok(max(counts) == MAX_CONSECUTIVE_API_FAILURES)}] the count '
          f'reaches exactly {MAX_CONSECUTIVE_API_FAILURES} and never exceeds '
          f'it (max {max(counts)})')
    print(f'  [{ok(len(errs) <= bound)}] the TOTAL cost of a persistent '
          f'failure is bounded: {len(errs)} rejected requests, ceiling '
          f'{n_agents} agents x {MAX_CONSECUTIVE_API_FAILURES} = {bound}')
    print(f'       The six agents run concurrently, so each reaches its own '
          'limit before')
    print('       the gather propagates. A rejected request is not billed, so '
          'this is')
    print('       wall clock only -- seconds, not the twenty minutes the '
          'unbounded loop took.')

print()
print('  Net effect: a persistent failure stops the run loudly and leaves the')
print('  record on disk. A transient one is still retried by upstream. Neither')
print('  restarts a paid stage on its own -- that stays the operator\'s call.')
shutil.rmtree(run.run_root, ignore_errors=True)
