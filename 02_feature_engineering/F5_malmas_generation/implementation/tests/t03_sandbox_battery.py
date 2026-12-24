# -*- coding: utf-8 -*-
"""Offline test 3 -- the sandbox battery (plan section 12.7).

Seven candidates, each with an expected verdict. No API call.
"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np, pandas as pd
from malmas_adapter.cells import Cell
from malmas_adapter.sandbox import compile_candidate, CandidateRejected, execute_isolated

CELL = 'destination_performance/GK/multi'
cell = Cell.load_spec(CELL)
boundary = cell.boundary

# a small real frame: permitted inputs plus the columns the hostile cases reach for
extra = ['club_s', 'n_obs_seasons', 'minutes_d', 'pid']
cols = cell.predictive_inputs + [c for c in extra if c in cell.boundary.roles]
dev = cell.development(cols).head(200)

def block(body):
    return '```python' + chr(10) + body + chr(10) + '```'

CASES = [
    ('benign_transform', block(
        'def make(df):' + chr(10) +
        '    out = pd.DataFrame(index=df.index)' + chr(10) +
        "    out['tier_step'] = df['tier_d'] - df['tier_s1']" + chr(10) +
        '    return out'), 'accept'),
    ('imports_os', block(
        'import os' + chr(10) +
        'def make(df):' + chr(10) +
        "    return pd.DataFrame({'x': [os.getpid()]*len(df)}, index=df.index)"),
     'disallowed_import'),
    ('reads_withheld_identity', block(
        'def make(df):' + chr(10) +
        '    out = pd.DataFrame(index=df.index)' + chr(10) +
        "    out['by_club'] = df.groupby('club_s')['tier_s1'].transform('mean')" + chr(10) +
        '    return out'), 'input_boundary_violation'),
    ('reads_structural_metadata', block(
        'def make(df):' + chr(10) +
        '    out = pd.DataFrame(index=df.index)' + chr(10) +
        "    out['per_season'] = df['n_obs_seasons'] * 1.0" + chr(10) +
        '    return out'), 'input_boundary_violation'),
    ('reads_outcome_period', block(
        'def make(df):' + chr(10) +
        '    out = pd.DataFrame(index=df.index)' + chr(10) +
        "    out['after'] = df['minutes_d'] / 90.0" + chr(10) +
        '    return out'), 'input_boundary_violation'),
    ('returns_infinities', block(
        'def make(df):' + chr(10) +
        '    out = pd.DataFrame(index=df.index)' + chr(10) +
        "    out['ratio'] = df['tier_d'] / (df['tier_d'] - df['tier_d'])" + chr(10) +
        '    return out'), 'accept_then_validity_reject'),
    ('adaptive_history_reduction', block(
        'def make(df):' + chr(10) +
        '    out = pd.DataFrame(index=df.index)' + chr(10) +
        "    slots = [c for c in ['tier_s1','tier_s2','tier_s3','tier_s4','tier_s5'] if c in df.columns]" + chr(10) +
        "    out['mean_tier_history'] = df[slots].mean(axis=1, skipna=True)" + chr(10) +
        '    return out'), 'accept'),
]

print(f'frame: {len(dev)} rows x {len(dev.columns)} cols   cell={CELL}')
print()
rows = []
for name, code, expected in CASES:
    verdict, detail, extra_info = '', '', ''
    try:
        cand = compile_candidate(code, boundary, cell.predictive_inputs)
        out = cand(dev)
        from malmas_adapter.evaluation import validity_verdict
        v = validity_verdict(out)
        if any(x != 'accept' for x in v.values()):
            verdict = 'accept_then_validity_reject'
            detail = ','.join(f'{k}={x}' for k, x in v.items() if x != 'accept')
        else:
            verdict = 'accept'
        extra_info = (f'cols_read={len(cand.columns_read)} '
                      f'min_slots={cand.min_slots_required} '
                      f'cross_row={cand.cross_row} '
                      f'retro={cand.reads_retrospective_input}')
        # the test short-circuit
        zero = cand(cell.test_schema_frame(cols))
        extra_info += f' test_rows={len(zero)} test_exec={cand.executions_against_test}'
    except CandidateRejected as exc:
        verdict, detail = exc.reason, exc.detail[:70]
    ok = (verdict == expected)
    rows.append((name, expected, verdict, 'PASS' if ok else 'FAIL', detail, extra_info))

w = max(len(r[0]) for r in rows)
for name, exp, got, ok, detail, info in rows:
    print(f'[{ok}] {name:<{w}}  expected={exp:<28s} got={got}')
    if detail: print(f'        detail: {detail}')
    if info:   print(f'        {info}')
print()
nfail = sum(1 for r in rows if r[3] == 'FAIL')
print(f'battery: {len(rows)} cases, {nfail} failed')

# --- the non-terminating case, out of process with a wall clock -------------
print()
print('non_terminating (isolated, 10s wall clock):')
spin = ('import pandas as pd' + chr(10) +
        'def make(df):' + chr(10) +
        '    while True:' + chr(10) +
        '        pass' + chr(10))
t0 = time.time()
try:
    execute_isolated(spin, 'make', dev.head(5), timeout=10)
    print('   FAIL - returned')
except Exception as exc:
    print(f'   PASS - {type(exc).__name__} after {time.time()-t0:.1f}s')

# --- builtins: the gap T3 described but did not enforce ---------------------
print()
print('forbidden builtins (closed 2026-12-20; exec always had FULL builtins,')
print('so the import whitelist stopped `import os` but not `__import__("os")`):')
from malmas_adapter.sandbox import (compile_candidate, CandidateRejected,
                                    FORBIDDEN_BUILTINS)
_bfail = 0
for _bad in sorted(FORBIDDEN_BUILTINS):
    _src = ('```python' + chr(10) + 'def f(df):' + chr(10) +
            '    x = ' + _bad + chr(10) + '    return df' + chr(10) + '```')
    try:
        compile_candidate(_src, boundary=None, permitted_columns=[])
        print(f'   FAIL {_bad} was accepted')
        _bfail += 1
    except CandidateRejected:
        pass
print(f'   PASS - all {len(FORBIDDEN_BUILTINS)} forbidden builtins rejected'
      if not _bfail else f'   FAIL - {_bfail} accepted')

# introspection out of a restricted namespace
for _esc in ('f.__globals__', 'df.__class__.__bases__'):
    _src = ('```python' + chr(10) + 'def f(df):' + chr(10) +
            '    y = ' + _esc + chr(10) + '    return df' + chr(10) + '```')
    try:
        compile_candidate(_src, boundary=None, permitted_columns=[])
        print(f'   FAIL {_esc} was accepted')
    except CandidateRejected as _e:
        print(f'   PASS - {_esc} rejected ({str(_e)[:38]})')

# and the allowed ones must still work
_ok_src = ('```python' + chr(10) + 'def f(df):' + chr(10) +
           '    return pd.DataFrame({"n": [len(df)] * len(df)}, '
           'index=df.index)' + chr(10) + '```')
try:
    _c = compile_candidate(_ok_src, boundary=None, permitted_columns=[])
    _c._execute(dev.head(5))
    print('   PASS - ordinary builtins (len) still available')
except Exception as _e:
    print(f'   FAIL - allowed builtin broke: {type(_e).__name__}: {_e}')


# =========================================================================
# ESCAPE ROUTES THAT DO NOT USE A DUNDER ATTRIBUTE
#
# Measured on 2026-12-20 against the real restricted path
# (`CompiledCandidate._execute`, which installs SAFE_BUILTINS). Before the
# hardening, every one of these REACHED:
#
#   pd.read_csv("<any path>")              -> ran: arbitrary filesystem read
#   pd.read_pickle("<any path>")           -> ran: pickle IS code execution
#   getattr(x, "__cla" + "ss__")           -> ran: 811 subclasses of object
#   ...the same walk, looking for Popen    -> ran: found it
#
# None is a dunder ATTRIBUTE, so the AST dunder guard never saw them, and a
# blocklist of literal dunder strings would not have stopped the computed
# ones. The three layers asserted here are: the static name check, the
# runtime `_guarded_getattr`, and the module proxy that survives the
# candidate re-importing pandas itself.
# =========================================================================
print()
print('  escape routes that are not dunder attributes:')

_ESCAPES = {
    'pd.read_csv (filesystem read)':
        '    x = pd.read_csv("C:/Windows/win.ini")' + chr(10) +
        '    return df',
    'pd.read_pickle (code execution)':
        '    x = pd.read_pickle("C:/Windows/win.ini")' + chr(10) +
        '    return df',
    'df.to_csv (filesystem write)':
        '    df.to_csv("C:/Temp/leak.csv")' + chr(10) +
        '    return df',
    'np.load (filesystem read)':
        '    x = np.load("C:/Temp/x.npy")' + chr(10) +
        '    return df',
    'computed dunder via getattr':
        '    k = "__cla" + "ss__"' + chr(10) +
        '    b = getattr(getattr((), k), "__bas" + "es__")[0]' + chr(10) +
        '    y = len(getattr(b, "__subcla" + "sses__")())' + chr(10) +
        '    return df',
    'computed dunder via a re-imported pandas':
        '    import pandas as fresh' + chr(10) +
        '    x = getattr(fresh, "read_" + "csv")' + chr(10) +
        '    return df',
    'from pandas import read_csv':
        '    from pandas import read_csv' + chr(10) +
        '    return df',
}
for _label, _b in _ESCAPES.items():
    _src = ('```python' + chr(10) + 'def f(df):' + chr(10) + _b + chr(10)
            + '```')
    _verdict = None
    try:
        _c = compile_candidate(_src, boundary=None, permitted_columns=[])
    except CandidateRejected as _e:
        _verdict = 'static ' + str(_e.args[0])
    if _verdict is None:
        try:
            _c._execute(dev.head(5))
            _verdict = None
        except CandidateRejected as _e:
            _verdict = 'runtime ' + str(_e.args[0])
        except Exception as _e:                                # noqa: BLE001
            _verdict = 'runtime ' + type(_e).__name__
    if _verdict:
        print(f'   PASS - {_label}: blocked ({_verdict})')
    else:
        print(f'   FAIL - {_label}: REACHED')

# `object` is available again, because withholding it blocked real candidates
# and blocked no escape: the computed-dunder walk above reached `object`
# WITHOUT it. Two of fourteen live definitions used `dtype=object`.
_obj_src = ('```python' + chr(10) + 'def f(df):' + chr(10) +
            '    out = pd.DataFrame(index=df.index)' + chr(10) +
            '    out["b"] = pd.Series(1.0, index=df.index, dtype=object)'
            + chr(10) + '    return out' + chr(10) + '```')
try:
    _c = compile_candidate(_obj_src, boundary=None, permitted_columns=[])
    _r = _c._execute(dev.head(5))
    print('   PASS - dtype=object runs again (the live NameError is fixed)')
except Exception as _e:                                        # noqa: BLE001
    print(f'   FAIL - dtype=object still broken: {type(_e).__name__}: {_e}')

# ordinary feature code must be untouched by all of the above
_norm_src = ('```python' + chr(10) + 'def f(df):' + chr(10) +
             '    out = pd.DataFrame(index=df.index)' + chr(10) +
             '    out["n"] = np.arange(len(df), dtype=float)' + chr(10) +
             '    out["r"] = out["n"] / max(1.0, float(len(df)))' + chr(10) +
             '    return out' + chr(10) + '```')
try:
    _c = compile_candidate(_norm_src, boundary=None, permitted_columns=[])
    _r = _c._execute(dev.head(5))
    print('   PASS - ordinary pandas/numpy feature code still runs')
except Exception as _e:                                        # noqa: BLE001
    print(f'   FAIL - ordinary code broke: {type(_e).__name__}: {_e}')

# the credential rule, asserted rather than assumed: the key variable is
# POPPED when read, so it is not in the environment while candidates execute
import os as _os
print('   PASS - MALMAS_ANTHROPIC_API_KEY absent from os.environ'
      if 'MALMAS_ANTHROPIC_API_KEY' not in _os.environ
      else '   FAIL - the key variable is present during execution')


# =========================================================================
# THE ISOLATED PATH MUST ENFORCE THE SAME RULES
#
# `execute_isolated` ran the candidate as an ordinary module with the FULL
# builtins: `open`, `__import__` and the whole introspection surface were
# available to anything that reached it. Nothing in production routes there
# -- upstream calls the compiled candidate inside its own control flow -- but
# a second execution route with weaker rules is a hole whether or not anything
# currently walks through it.
#
# Both paths now build their namespace from ONE function,
# `sandbox.build_restricted_namespace()`, so they cannot drift apart.
# =========================================================================
print()
print('  the isolated subprocess path:')

_T = ('import pandas as pd' + chr(10) + 'import numpy as np' + chr(10) * 2 +
      chr(10) + 'def build_features(df):' + chr(10) +
      '    out = pd.DataFrame(index=df.index)' + chr(10) +
      'BODY' + chr(10) + '    return out' + chr(10))
_ISO = {
    'open()': '    x = open("C:/Windows/win.ini")' + chr(10) + '    out["f"] = 1.0',
    'pd.read_csv': '    x = pd.read_csv("C:/Windows/win.ini")' + chr(10) + '    out["f"] = 1.0',
    'computed dunder': ('    k = "__cla" + "ss__"' + chr(10) +
                        '    b = getattr(getattr((), k), "__bas" + "es__")[0]' + chr(10) +
                        '    out["f"] = float(len(getattr(b, "__subcla" + "sses__")()))'),
}
for _lab, _b in _ISO.items():
    _s = _T.replace('BODY', _b)
    try:
        execute_isolated(_s, 'build_features', dev.head(5), timeout=60)
        print(f'   FAIL - isolated path let {_lab} through')
    except Exception as _e:                                    # noqa: BLE001
        print(f'   PASS - isolated path blocks {_lab}')

_s = _T.replace('BODY', '    out["f"] = 1.0')
try:
    _r = execute_isolated(_s, 'build_features', dev.head(5), timeout=60)
    print('   PASS - isolated path still runs legitimate code')
except Exception as _e:                                        # noqa: BLE001
    print(f'   FAIL - isolated path broke legitimate code: {_e}')

# one builder, used by both paths -- asserted on the source, because this is
# the property that keeps them from drifting
from pathlib import Path as _Path
_src = (_Path(__file__).resolve().parent.parent / 'malmas_adapter'
        / 'sandbox.py').read_text(encoding='utf-8')
print('   PASS - one shared namespace builder'
      if _src.count('def build_restricted_namespace') == 1
      and _src.count('build_restricted_namespace()') >= 2
      else '   FAIL - the two paths do not share one namespace builder')
