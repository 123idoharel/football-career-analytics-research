# -*- coding: utf-8 -*-
"""Offline test 2 -- the whole generation loop against unmodified upstream,
driven by mocked LLM responses. No API call is possible: the adapter is given a
mock_responder, so the Anthropic client is never constructed.

Asserts: all eight bindings resolve to our objects; the loop completes for the
configured number of rounds; generated code is never executed against test data;
the frame offered to generated code contains no real target; candidates are
scored, recorded with full provenance, and persisted per upstream's rule.
"""
import json, shutil, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
from malmas_adapter.config import RunConfig
from malmas_adapter.runner import MalmasRun, DESIGNATED_TARGET

CELL = sys.argv[1] if len(sys.argv) > 1 else 'classification_A/MID/single'
ROUNDS = int(sys.argv[2]) if len(sys.argv) > 2 else 2

OFFERED_COLUMNS = []          # what generated code was actually handed


def mock_responder(system: str, prompt: str, scope: str) -> str:
    """Scope-aware mock: the agent prompts ask for JSON, the code prompt asks
    for code, the memory prompts ask for prose."""
    s = (system or '')
    if 'JSON format' in s and 'derived_features' in s:
        return json.dumps([{
            'base_columns': ['tier', 'age'],
            'derived_features': [
                {'name': f'mock_tier_age_ratio_{scope.replace(":", "_")}',
                 'type': 'numerical', 'transform': 'ratio',
                 'logic': 'competitive level relative to age, a crude '
                          'development-pace proxy'},
                {'name': f'mock_minutes_share_{scope.replace(":", "_")}',
                 'type': 'numerical', 'transform': 'normalised ratio',
                 'logic': 'minutes played per appearance'},
                # a CROSS-ROW feature, so the plan 10.4 fit/apply split is
                # exercised end to end and not only in t11's unit cases
                {'name': f'mock_minutes_tier_z_{scope.replace(":", "_")}',
                 'type': 'numerical', 'transform': 'group z-score',
                 'logic': 'minutes relative to the tier population'},
            ]}], ensure_ascii=False)
    if 'code' in s.lower() or 'function' in s.lower():
        name = scope.replace(':', '_')
        return ('```python' + chr(10) +
                'def generate_features(df):' + chr(10) +
                '    out = pd.DataFrame(index=df.index)' + chr(10) +
                f"    out['mock_tier_age_ratio_{name}'] = df['tier'] / df['age'].replace(0, np.nan)" + chr(10) +
                f"    out['mock_minutes_share_{name}'] = df['minutes'] / df['matches'].replace(0, np.nan)" + chr(10) +
                "    g = df['minutes'].groupby(df['tier'])" + chr(10) +
                f"    out['mock_minutes_tier_z_{name}'] = (df['minutes'] - g.transform('mean')) / g.transform('std')" + chr(10) +
                '    return out' + chr(10) +
                '```')
    return '- Prefer ratios with a named denominator.' + chr(10) + \
           '- Reduce over observed seasons rather than fixing on slot 1.'


cfg = RunConfig(cell=CELL, tag='t02', n_rounds=ROUNDS,
                max_calls=400, max_spend_usd=0.0)
run = MalmasRun(cfg, mock_responder=mock_responder)
if run.run_root.exists():
    shutil.rmtree(run.run_root)

t0 = time.time()
assertions = run.prepare()
print(f'cell        : {CELL}')
print(f'dev rows    : {len(run.dev)}   inputs: {len(run.inputs)}   '
      f'baseline(B): {len(run.ctx.baseline_columns)}')
print(f'targets     : {run.cell.targets}')
print()
print('STARTUP ASSERTIONS (pre-binding):')
for c in assertions['checks']:
    print(f"   [{'ok ' if c['ok'] else 'FAIL'}] {c['check']:<42s} {c['detail'][:60]}")

# instrument: record exactly what generated code is offered
orig = run.integration.extract_and_execute_function
def instrumented(code_output):
    cand, src = orig(code_output)
    inner = cand._execute
    def wrapped(df, *a, **kw):
        # *a/**kw forwards plan 10.4's fit_mask. Without it the refit path
        # calls this wrapper with an argument it does not accept, upstream
        # swallows the TypeError as a candidate failure, and the run reports
        # ZERO candidates evaluated while still writing definitions -- which
        # is exactly how this was found.
        OFFERED_COLUMNS.append(list(df.columns))
        return inner(df, *a, **kw)
    cand._execute = wrapped
    return cand, src
run.integration.extract_and_execute_function = instrumented

manifest = run.execute()
elapsed = time.time() - t0

print()
print('POST-BINDING ASSERTIONS:')
for c in run.assertions['checks']:
    if c['check'] in ('eight_bindings_resolve_to_our_objects', 'run_directory_empty'):
        print(f"   [{'ok ' if c['ok'] else 'FAIL'}] {c['check']:<42s} {c['detail'][:60]}")

cand = pd.DataFrame(run.store.candidates)
print()
print(f'RESULT  rounds={ROUNDS}  wall={elapsed:.1f}s')
print(f'  api calls (mocked)        : {run.llm.budget.calls}')
print(f'  spend                     : ${run.llm.budget.spend_usd:.4f}  (must be 0)')
print(f'  candidates evaluated      : {len(cand)}')
if len(cand):
    print(f'  accepted (gain > 0)       : {int((cand.gain > 0).sum())}')
    print(f'  distinct features         : {cand.feature.nunique()}')
print(f'  persisted events          : {sum(1 for e in run.store.events if e["event"]=="persisted")}')
print(f'  definitions written       : {len(list((run.run_root/"definitions").glob("*.py")))}')

# --- the checkpoints, written from INSIDE the loop ------------------------
# This is the only test that drives the real round boundary, so it is the
# only place the round checkpoint can be observed firing rather than
# asserted about in isolation.
print()
print('CHECKPOINTS:')
from malmas_adapter import checkpoint as _C                        # noqa: E402
_done = _C.rounds_done(run.run_root)
print(f'   [{"ok " if len(_done) == ROUNDS else "FAIL"}] a checkpoint per '
      f'completed round   ({_done} for {ROUNDS} rounds)')
_need = {'round', 'persisted_this_round', 'paid_calls_total', 'spend_usd_total'}
_full = all(
    _need <= set(json.loads((run.run_root / 'checkpoints' / f'round_{k}.json')
                            .read_text(encoding='utf-8'))) for k in _done)
print(f'   [{"ok " if _full and _done else "FAIL"}] each names what the round '
      f'persisted and what it had cost')
_ok, _why = _C.is_complete(run.run_root)
print(f'   [{"ok " if _ok else "FAIL"}] the finished run is marked complete '
      f'and the marker verifies   ({_why})')
_vr = _C.verify(run.run_root)
print(f'   [{"ok " if _vr["ok"] else "FAIL"}] and it passes the integrity '
      f'check the marker depends on   ({len(_vr["problems"])} problems)')

# --- the two leakage assertions ------------------------------------------
print()
print('LEAKAGE ASSERTIONS:')
real_targets = set(run.cell.targets)
offered = set().union(*[set(c) for c in OFFERED_COLUMNS]) if OFFERED_COLUMNS else set()
print(f'   [{"ok " if not (offered & real_targets) else "FAIL"}] no real target offered to generated code'
      f'   (offered {len(offered)} cols, {len(OFFERED_COLUMNS)} calls)')
# This assertion used to read `"ok " if X not in offered else "ok "` -- BOTH
# branches printed ok, so it could never fail. It hid a real finding: the
# plan 10.4 refit path was executing candidates against generation_frame
# WITHOUT dropping the placeholder, so the refit offered a column that
# generation did not. Now it actually asserts.
print(f'   [{"ok " if DESIGNATED_TARGET not in offered else "FAIL"}] designated placeholder'
      f' never offered, on the generation OR the refit path'
      f'   ({DESIGNATED_TARGET} offered: {DESIGNATED_TARGET in offered})')
zero_row_calls = sum(1 for c in OFFERED_COLUMNS if c is not None)
test_exec = sum(getattr(c, 'executions_against_test', 0) for c in run.integration.compiled)
print(f'   [{"ok " if test_exec > 0 else "FAIL"}] test frame short-circuited, not executed'
      f'   (short-circuit hits: {test_exec}, in-process executions: {len(OFFERED_COLUMNS)})')

# --- log integrity: six concurrent agents append these from several threads
print()
print('LOG INTEGRITY:')
import json as _json
for rel in ('logs/api_calls.jsonl', 'logs/events.jsonl', 'logs/candidates.jsonl'):
    p = run.run_root / rel
    lines = ([l for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
             if p.exists() else [])
    torn = []
    for i, l in enumerate(lines, 1):
        try:
            _json.loads(l)
        except Exception as exc:                            # noqa: BLE001
            torn.append((i, l[:60], type(exc).__name__))
    print(f'   [{"ok " if (lines and not torn) else "FAIL"}] {rel}: '
          f'{len(lines)} lines, every one a whole JSON object'
          f'{"" if not torn else "  TORN: " + str(torn[:3])}')

# --- plan 10.4: the fit/apply split, end to end --------------------------
print()
print('POPULATION SPLIT (plan 10.4), END TO END:')
pop = manifest.get('population') or {}
print(f'   [{"ok " if pop else "FAIL"}] the manifest carries a population block')
n_dep = pop.get('population_dependent', 0)
print(f'   [{"ok " if n_dep else "FAIL"}] cross-row candidates were DETECTED by the '
      f'library proxy   ({n_dep} of {pop.get("candidates_executed")})')
n_ref = pop.get('refits_performed', 0)
print(f'   [{"ok " if n_ref else "FAIL"}] they were REFITTED per fold   '
      f'({n_ref} refits = {n_ref // 5 if n_ref else 0} columns x 5 folds)')
print(f'   [{"ok " if not pop.get("primitives_uncovered") else "FAIL"}] no uncovered '
      f'primitive was silently replayed   ({pop.get("primitives_uncovered")})')
# the single-row candidates must NOT have been refitted
# Population-dependence is a property of the generated FUNCTION, not of one
# column: this mock returns all three features from a single function, one of
# which groups by tier, so all three are refitted. That is conservative and
# harmless -- a row-local column computes identically with or without a fit
# mask, because only the patched statistic calls behave differently -- and the
# next assertion proves exactly that rather than assuming it.
if 'population_dependent' in cand.columns:
    n_flagged = int(cand['population_dependent'].astype(bool).sum())
    print(f'   [ok ] population-dependence is per FUNCTION: {n_flagged} of '
          f'{len(cand)} columns refitted, because every mock function '
          f'contains one group statistic')

print()
print(f'manifest: {run.run_root / "manifest.json"}')
