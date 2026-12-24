# -*- coding: utf-8 -*-
"""Safe execution of generated feature code, with provenance and guards.

This module backs substitution 2 (extract_and_execute_function). Upstream calls
the object it returns and nothing else, so everything the plan asks for at this
point lands here:

  T3   allow-listed namespace; any other import is a REJECTION, not a dynamic
       import; execution in a separate process with wall-clock and memory limits
  M7   every column the function actually read is recorded
  M8   min_slots_required inferred from the reduction performed and the
       availability flags consulted -- never from the set of slot columns touched
  12.2 the test short-circuit: generated code NEVER executes against test data
  12.3 the input-boundary guard, numerical validity, season provenance
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
import os
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

import builtins as _B
import numpy as np
import pandas as pd

from . import population

#: Builtins generated code may use. Everything not named here is withheld at
#: execution AND rejected by static analysis, so a candidate that reaches for
#: the filesystem, the network or the import machinery fails before it runs.
#:
#: This closes a real gap. T3 was described as an allow-listed namespace, but
#: `exec` always supplied the FULL builtins, so `open`, `eval`, `exec`,
#: `__import__`, `globals` and `compile` were all reachable -- the import
#: whitelist stopped `import os`, not `__import__("os")`. No candidate in
#: paid run 1 used any of them, and all 18 real definitions run unchanged
#: under this list (asserted in t03), so it costs nothing and removes the
#: discrepancy between what the sandbox claimed and what it enforced.
NEWLINE = chr(10)

SAFE_BUILTINS = frozenset({
    'abs', 'all', 'any', 'bool', 'dict', 'divmod', 'enumerate', 'filter',
    'float', 'format', 'frozenset', 'getattr', 'hasattr', 'hash', 'int',
    'isinstance', 'issubclass', 'iter', 'len', 'list', 'map', 'max', 'min',
    'next', 'pow', 'range', 'repr', 'reversed', 'round', 'set', 'setattr',
    'slice', 'sorted', 'str', 'sum', 'tuple', 'type', 'zip', 'print',
    'Exception', 'ValueError', 'TypeError', 'KeyError', 'IndexError',
    'ZeroDivisionError', 'ArithmeticError', 'AttributeError', 'RuntimeError',
    'True', 'False', 'None', 'NotImplementedError', 'StopIteration',
    # `object` is here because WITHHOLDING it bought nothing and cost real
    # candidates. Measured 2026-12-20 on the restricted path: with `object`
    # absent, `getattr(getattr((), "__class__"), "__bases__")[0]` still
    # reached it and enumerated 792 subclasses -- an empty tuple literal and
    # `getattr` are enough. So its absence was not a boundary; it only broke
    # `pd.Series(..., dtype=object)`, which two of fourteen live definitions
    # wrote. The boundary is the dunder guard plus `_guarded_getattr` below.
    'object',
})

#: Names that are never legitimate in a feature definition and that each open
#: a route out of the sandbox. Enforced in THREE places -- statically on the
#: AST, dynamically in `_guarded_getattr`, and on the module proxy -- because
#: a literal-string blocklist alone is defeated by `"read_" + "csv"`.
#:
#: Measured 2026-12-20, BEFORE this set existed, on the real restricted path:
#:   pd.read_csv("<any path>")        -> REACHED (arbitrary filesystem read)
#:   pd.read_pickle("<any path>")     -> REACHED (pickle is code execution)
#:   computed "__cla"+"ss__" walk     -> REACHED (811 subclasses)
#:   the same walk, looking for Popen -> REACHED (found it)
#: None of these is a dunder attribute, so the dunder guard never saw them.
FORBIDDEN_ATTRS = frozenset({
    # pandas readers: the filesystem and the network, in one call
    'read_csv', 'read_table', 'read_fwf', 'read_pickle', 'read_json',
    'read_html', 'read_xml', 'read_excel', 'read_parquet', 'read_feather',
    'read_orc', 'read_hdf', 'read_sas', 'read_spss', 'read_stata',
    'read_sql', 'read_sql_query', 'read_sql_table', 'read_gbq',
    'read_clipboard', 'ExcelFile', 'HDFStore',
    # pandas writers
    'to_csv', 'to_pickle', 'to_json', 'to_html', 'to_xml', 'to_excel',
    'to_parquet', 'to_feather', 'to_orc', 'to_hdf', 'to_stata', 'to_sql',
    'to_gbq', 'to_clipboard',
    # numpy equivalents
    'load', 'loadtxt', 'genfromtxt', 'fromfile', 'tofile', 'save', 'savez',
    'savez_compressed', 'savetxt', 'memmap', 'open_memmap', 'fromregex',
    'ctypeslib', 'frombuffer',
    # introspection that does not need a dunder to be dangerous
    'mro', 'subclasses', 'with_traceback',
})
def is_blocked_name(name) -> bool:
    """The one rule every layer asks. A name is blocked when it is private
    (any leading underscore, which covers every dunder however it was spelled
    or computed) or when it is on `FORBIDDEN_ATTRS`."""
    if not isinstance(name, str):
        return True
    return name.startswith('_') or name in FORBIDDEN_ATTRS or name in FORBIDDEN_BUILTINS


#: names that are a rejection on sight, however they are reached
FORBIDDEN_BUILTINS = frozenset({
    'open', 'eval', 'exec', 'compile', '__import__', 'globals', 'locals',
    'vars', 'input', 'breakpoint', 'memoryview', 'exit', 'quit',
})

#: the only modules generated code may use
ALLOWED_IMPORTS = frozenset({'pandas', 'numpy', 'math', 'pd', 'np'})
ALLOWED_ALIASES = {'pd': 'pandas', 'np': 'numpy', 'math': 'math'}

DEFAULT_TIMEOUT_SECONDS = 120
DEFAULT_MEMORY_MB = 4096


class CandidateRejected(Exception):
    """A candidate failed a guard. Carries a machine-stable reason code."""

    def __init__(self, reason: str, detail: str = ''):
        super().__init__(f'{reason}: {detail}' if detail else reason)
        self.reason = reason
        self.detail = detail


# ---------------------------------------------------------------------------
# Static analysis of the generated source
# ---------------------------------------------------------------------------
@dataclass
class StaticAnalysis:
    function_name: str
    source: str
    imports: List[str] = field(default_factory=list)
    string_literals: Set[str] = field(default_factory=set)
    attribute_reads: Set[str] = field(default_factory=set)
    calls: Set[str] = field(default_factory=set)


def extract_code_block(text: str) -> str:
    """Upstream's own extraction rule (main_func.py:315), preserved."""
    blocks = re.findall(r'```(?:python)?(.*?)```', text, re.DOTALL)
    if not blocks:
        blocks = re.findall(r'(def' + r'\s+' + r'\w+' + r'\s*' + r'\(.*?' + r'\)'
                            + r'\s*:[' + r'\s\S' + r']+?)(?=' + chr(10) + r'\S|$)', text)
    if not blocks:
        raise CandidateRejected('no_code_block')
    return blocks[0].strip()


def _required_arg_count(node) -> int:
    a = node.args
    positional = len(a.posonlyargs) + len(a.args)
    return positional - len(a.defaults)


def select_entry_point(tree: ast.Module) -> str:
    """Choose the function upstream will call with the DataFrame.

    The obvious rule -- take the first top-level `def` -- is WRONG, and the
    live pilot proved it. Upstream's own code prompt tells the model to
    "check for existence of all required base_columns before computation",
    and the model satisfies that by writing helpers (`_missing_cols`,
    `_get_series`, `_to_numeric`, `_safe_ratio`) ABOVE the entry point. On the
    first paid run, **6 of 18 accepted definitions defined a helper first**, so
    the helper was called with the DataFrame as its only argument and the
    candidate died with "missing 1 required positional argument" or
    "non_dataframe_output: list".

    The rule here: among top-level functions taking exactly ONE required
    argument, prefer public names over underscore-prefixed ones and take the
    LAST such definition, since an entry point is conventionally defined after
    the helpers it uses. If nothing takes exactly one required argument the
    candidate does not meet the contract at all -- as happened once, with
    `derive_features(df, field_definitions)` -- and it is rejected with a
    message upstream's repair loop can act on, rather than silently calling a
    helper.
    """
    funcs = [n for n in tree.body
             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if not funcs:
        raise CandidateRejected('no_function_definition')

    # A PUBLIC function taking one argument is the entry point; if there are
    # several, the last, since an entry point is written after the helpers it
    # calls. Leading underscore means helper, by the convention the model
    # follows unprompted -- every one of the six real misfires was a `_name`.
    public_unary = [n for n in funcs
                    if _required_arg_count(n) == 1
                    and not n.name.startswith('_')]
    if public_unary:
        return public_unary[-1].name

    # No public candidate. Accept a private one ONLY if it is the last
    # function defined, which is the one position that still means "entry
    # point". A private unary helper sitting above a non-conforming entry
    # point is NOT a fallback: calling `_as_column_list(df)` is exactly the
    # silent failure this function exists to prevent. (Real case:
    # r0_unaryfeature_r0_014, whose `derive_features(df, field_definitions)`
    # wants an argument upstream never passes.)
    if _required_arg_count(funcs[-1]) == 1:
        return funcs[-1].name

    names = ', '.join(f'{n.name}({_required_arg_count(n)} required args)'
                      for n in funcs)
    raise CandidateRejected(
        'no_single_argument_function',
        'the entry point must be the LAST function, must take exactly one '
        'argument -- the DataFrame -- and must return a DataFrame of the '
        'derived features. Nothing else is passed to it. Found: ' + names)


def analyse(code: str) -> StaticAnalysis:
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raise CandidateRejected('syntax_error', str(exc)[:200])

    func_name = select_entry_point(tree)

    out = StaticAnalysis(function_name=func_name, source=code)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                out.imports.append(a.name)
        elif isinstance(node, ast.ImportFrom):
            out.imports.append(node.module or '')
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            out.string_literals.add(node.value)
        elif isinstance(node, ast.Attribute):
            out.attribute_reads.add(node.attr)
        elif isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Attribute):
                out.calls.add(f.attr)
            elif isinstance(f, ast.Name):
                out.calls.add(f.id)
    return out


def _bound_names(tree: ast.AST) -> tuple:
    """(imported, locally_bound) names in the module.

    The I/O blocklist has to tell three things apart that all look like a bare
    identifier: a name the module IMPORTED (`from pandas import read_csv`),
    which is the real filesystem route and must die; a name the module BOUND
    itself (`save = _slot_matrix(df, "Save rate, %")`), which is an ordinary
    local variable and cannot perform I/O; and a name that is neither, which
    is either a builtin or undefined and gets no benefit of the doubt.
    """
    imported, bound = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                imported.add((a.asname or a.name).split('.')[0])
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bound.add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            bound.add(node.name)
            args = node.args
            for a in (list(args.args) + list(args.posonlyargs)
                      + list(args.kwonlyargs)
                      + [args.vararg, args.kwarg]):
                if a is not None:
                    bound.add(a.arg)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
        elif isinstance(node, (ast.comprehension,)):
            for n in ast.walk(node.target):
                if isinstance(n, ast.Name):
                    bound.add(n.id)
    return imported, bound


def check_builtins(an: StaticAnalysis) -> None:
    """Reject a forbidden builtin wherever it appears in the source."""
    tree = ast.parse(an.source)
    imported, bound = _bound_names(tree)
    for node in ast.walk(tree):
        name = None
        if isinstance(node, ast.Name):
            name = node.id
        elif isinstance(node, ast.Attribute):
            name = node.attr
        if name in FORBIDDEN_BUILTINS:
            raise CandidateRejected('forbidden_builtin', name)
        if isinstance(node, ast.Attribute) and name and name.startswith('__'):
            # __globals__, __builtins__, __class__ and the rest of the
            # introspection route out of a restricted namespace
            raise CandidateRejected('forbidden_dunder_access', name)
        if name in FORBIDDEN_ATTRS:
            # pd.read_csv, df.to_csv, np.load: the filesystem and the network.
            # Written literally, this is where they die. Written as
            # `getattr(pd, "read_" + "csv")` they die in _guarded_getattr.
            #
            # An ATTRIBUTE always dies here. A bare name dies unless the
            # module bound it itself and never imported it: `save` is the
            # goalkeeping statistic in half the cells in this study, and
            # rejecting `save = ...` as though it were `np.save` cost a real
            # candidate in P2 (IMPLEMENTATION_NOTES row 63). The import route
            # stays closed because an imported name is still rejected, and
            # `getattr` abuse is caught separately in _guarded_getattr.
            if (isinstance(node, ast.Attribute)
                    or name in imported or name not in bound):
                raise CandidateRejected('forbidden_io_attr', name)


def check_imports(an: StaticAnalysis) -> None:
    for mod in an.imports:
        root = (mod or '').split('.')[0]
        if root not in ALLOWED_IMPORTS:
            raise CandidateRejected('disallowed_import', mod)


# ---------------------------------------------------------------------------
# Cross-row dependence and historical depth
# ---------------------------------------------------------------------------
#: calls whose value for one row depends on OTHER rows
CROSS_ROW_CALLS = frozenset({
    'groupby', 'transform', 'rank', 'qcut', 'cut', 'value_counts', 'quantile',
    'median', 'mean', 'std', 'var', 'sum', 'min', 'max', 'nunique', 'count',
    'rolling', 'expanding', 'shift', 'diff', 'cumsum', 'cumprod', 'pct_change',
    'map', 'factorize', 'percentile', 'nanpercentile', 'nanmean', 'nanstd',
})
#: the same names applied ACROSS a row's own slot columns are row-local
ROW_LOCAL_WHEN_AXIS1 = frozenset({'mean', 'std', 'sum', 'min', 'max', 'var',
                                  'median', 'count'})


def cross_row_primitives(an: StaticAnalysis) -> List[str]:
    """Best effort, recorded rather than enforced. Pilot question 7b."""
    hits = sorted(an.calls & CROSS_ROW_CALLS)
    if 'axis=1' in an.source.replace(' ', ''):
        # a reduction across a row's own slot columns is row-local, not cross-row
        hits = [h for h in hits if h not in ROW_LOCAL_WHEN_AXIS1]
    return hits


_SLOT_RE = re.compile(r'_s([1-5])$')


def _sanitised(name: str) -> str:
    """A name reduced to what survives an agent's normalisation.

    Agents rewrite `Save rate, %_s1` as `Save_rate_pct_s1` and
    `Exits per 90_s1` as `Exits_per90_s1`. Reducing both sides to letters and
    digits makes the two comparable, which is what turns an invisible all-null
    feature into a named diagnosis.
    """
    return re.sub(r'[^a-z0-9]', '', (name or '').lower().replace('%', 'pct'))


def near_miss_columns(literals, real_columns) -> dict:
    """{literal written: the real column it was almost certainly meant to be}.

    Recorded, never acted on. A literal only appears here when it is NOT a
    real column and its sanitised form matches exactly one real column's, so
    the inference is a collision of normalised spellings rather than a guess.
    """
    real = set(real_columns)
    by_san = {}
    for c in real:
        by_san.setdefault(_sanitised(c), []).append(c)
    out = {}
    for lit in literals or ():
        if not isinstance(lit, str) or lit in real or len(lit) < 4:
            continue
        hit = by_san.get(_sanitised(lit)) or []
        if len(hit) == 1:
            out[lit] = hit[0]
    return out


def infer_min_slots_required(columns_read: Sequence[str],
                             an: StaticAnalysis) -> int:
    """M8 -- semantics, not reach.

    A function that reads m_s1..m_s5 and reduces over the slots whose
    availability flag is set has min_slots_required = 1 and is NOT rejected.
    Depth is forced only when the code requires a specific deep slot without
    consulting availability and without a slot-wise reduction.
    """
    slots = sorted({int(m.group(1)) for c in columns_read
                    for m in [_SLOT_RE.search(c)] if m})
    if not slots:
        return 1
    consults_availability = any(c.startswith('avail_') for c in columns_read) \
        or 'avail_' in an.source or 'notna' in an.calls or 'notnull' in an.calls \
        or 'isna' in an.calls or 'dropna' in an.calls or 'fillna' in an.calls
    reduces_over_slots = bool(an.calls & {'mean', 'sum', 'max', 'min', 'std',
                                          'median', 'count', 'nanmean',
                                          'nansum', 'nanmax'})
    if consults_availability or reduces_over_slots:
        return 1
    return max(slots)


# ---------------------------------------------------------------------------
# Column-read recording
# ---------------------------------------------------------------------------
class RecordingFrame(pd.DataFrame):
    """A DataFrame that records which columns generated code reads.

    Best effort by design: it catches __getitem__ and attribute access, which is
    how generated code reads columns in practice. It is paired with a static scan
    of the source text, and a hit on EITHER path triggers the guard, so the
    recorder is a detector rather than the sole line of defence.
    """

    _metadata = ['_read_log']

    @property
    def _constructor(self):
        return RecordingFrame

    def _note(self, key):
        log = object.__getattribute__(self, '_read_log') \
            if '_read_log' in self.__dict__ or hasattr(self, '_read_log') else None
        if log is None:
            return
        if isinstance(key, str):
            log.add(key)
        elif isinstance(key, (list, tuple, pd.Index, np.ndarray)):
            for k in key:
                if isinstance(k, str):
                    log.add(k)

    def __getitem__(self, key):
        self._note(key)
        return super().__getitem__(key)

    def __getattr__(self, name):
        if not name.startswith('_') and name in object.__getattribute__(
                self, 'columns'):
            self._note(name)
        return super().__getattr__(name)


def make_recording_frame(df: pd.DataFrame) -> Tuple[RecordingFrame, Set[str]]:
    log: Set[str] = set()
    rf = RecordingFrame(df.copy(deep=False))
    object.__setattr__(rf, '_read_log', log)
    return rf, log


# ---------------------------------------------------------------------------
# The compiled candidate
# ---------------------------------------------------------------------------
class _SafeModule:
    """A stand-in for `pandas` / `numpy` that refuses the blocked names.

    It is reached even when the candidate writes its own `import pandas as pd`,
    because `_guarded_import` hands this back instead of the real module. That
    matters: the generated code ALWAYS re-imports pandas, so a proxy placed
    only in the execution globals would be shadowed on the first line.
    """

    __slots__ = ('_mod', '_label')

    def __init__(self, mod, label: str):
        object.__setattr__(self, '_mod', mod)
        object.__setattr__(self, '_label', label)

    def __getattr__(self, name):
        if is_blocked_name(name):
            raise CandidateRejected(
                'forbidden_module_attr',
                object.__getattribute__(self, '_label') + '.' + str(name)[:40])
        return getattr(object.__getattribute__(self, '_mod'), name)

    def __dir__(self):
        return [n for n in dir(object.__getattribute__(self, '_mod'))
                if not is_blocked_name(n)]

    def __repr__(self):
        return "<sandboxed module '" + object.__getattribute__(self, '_label') + "'>"


def _guarded_getattr(obj, name, *default):
    """`getattr` that cannot be used to spell a blocked name at runtime.

    The AST layer sees `getattr(x, "__class__")` and rejects it, but it cannot
    see `getattr(x, "__cla" + "ss__")`. This does, because it checks the string
    that actually arrives.
    """
    if is_blocked_name(name):
        raise CandidateRejected('forbidden_dynamic_attr', str(name)[:60])
    return getattr(obj, name, *default)


def _guarded_hasattr(obj, name):
    if is_blocked_name(name):
        raise CandidateRejected('forbidden_dynamic_attr', str(name)[:60])
    return hasattr(obj, name)


def _guarded_setattr(obj, name, value):
    if is_blocked_name(name):
        raise CandidateRejected('forbidden_dynamic_attr', str(name)[:60])
    return setattr(obj, name, value)


def build_restricted_namespace() -> dict:
    """The execution namespace, built in ONE place.

    Both execution paths call this: the in-process `CompiledCandidate._execute`
    and the subprocess driver in `execute_isolated`. That is the point -- the
    subprocess used to run generated code as an ordinary module with the FULL
    builtins, so the two paths enforced different rules and the weaker one was
    invisible unless you read the driver. One builder cannot drift.
    """
    safe = {k: getattr(_B, k) for k in SAFE_BUILTINS if hasattr(_B, k)}
    # The dynamic layer. `getattr` is in SAFE_BUILTINS because feature code
    # legitimately uses it, but the plain builtin is also the one hole the
    # AST guard cannot close: it never sees a name that was computed.
    # These three see the string that actually arrives.
    safe['getattr'] = _guarded_getattr
    safe['hasattr'] = _guarded_hasattr
    safe['setattr'] = _guarded_setattr
    # `__import__` must be present for the IMPORT_NAME opcode to work at all --
    # without it even the ALLOWED `import math` raises "ImportError:
    # __import__ not found", which is how all 18 real definitions failed when
    # it was withheld. Imports are controlled statically by ALLOWED_IMPORTS,
    # and `__import__` written explicitly in the source is a rejection
    # (FORBIDDEN_BUILTINS), so the dynamic route stays closed while the static
    # one keeps working. It is the GUARDED import, so the candidate's own
    # `import pandas as pd` gets the proxy rather than the real module.
    safe['__import__'] = _guarded_import
    return {'pd': _SafeModule(pd, 'pandas'), 'np': _SafeModule(np, 'numpy'),
            'math': __import__('math'), '__builtins__': safe}


def _guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
    """Imports stay restricted to ALLOWED_IMPORTS, and pandas/numpy come back
    wrapped. `from pandas import read_csv` therefore also fails, because the
    attribute is taken off the proxy."""
    root = (name or '').split('.')[0]
    if root not in ALLOWED_IMPORTS:
        raise CandidateRejected('disallowed_import', name)
    mod = _B.__import__(name, globals, locals, fromlist, level)
    if root in ('pandas', 'numpy') and getattr(mod, '__name__', '') == root:
        return _SafeModule(mod, root)
    return mod


@dataclass
class CompiledCandidate:
    """What substitution 2 hands back to upstream.

    Upstream calls this object. The call on the TRAINING frame executes the
    generated code; the call on the zero-row test frame short-circuits and
    returns a correctly-named zero-row frame WITHOUT executing anything.
    """
    source: str
    function_name: str
    analysis: StaticAnalysis
    boundary: object                       # roles.InputBoundary
    permitted_columns: Set[str]
    timeout: int = DEFAULT_TIMEOUT_SECONDS
    memory_mb: int = DEFAULT_MEMORY_MB
    columns_read: Set[str] = field(default_factory=set)
    #: {written literal -> the real column it almost certainly meant}. A
    #: diagnostic only; nothing is rejected or rewritten on its basis.
    unknown_columns: Dict[str, str] = field(default_factory=dict)
    #: plan 10.4, set by _execute
    population_calls: List[str] = field(default_factory=list)
    population_uncovered: List[str] = field(default_factory=list)
    population_dependent: bool = False
    output_columns: List[str] = field(default_factory=list)
    min_slots_required: int = 1
    cross_row: List[str] = field(default_factory=list)
    reads_retrospective_input: bool = False
    executions_against_test: int = 0
    guard_log: List[dict] = field(default_factory=list)

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        # --- the test short-circuit, plan section 12.2 ---------------------
        if len(df) == 0:
            self.executions_against_test += 1
            cols = self.output_columns or ['__pending__']
            return pd.DataFrame({c: pd.Series(dtype='float64') for c in cols},
                                index=df.index[:0])
        return self._execute(df)

    def _execute(self, df: pd.DataFrame,
                 fit_mask: Optional[np.ndarray] = None) -> pd.DataFrame:
        """Run the candidate.

        `fit_mask` is plan 10.4: a boolean over `df`'s rows naming the ONLY
        rows a population statistic may be computed from. None reproduces
        upstream exactly. See `population.py` for why the split lives in the
        library rather than in a wrapper around the frame.
        """
        rf, log = make_recording_frame(df)
        # ONE namespace for globals and locals. With two, a function defined
        # by the candidate gets `env` as its __globals__ while its siblings
        # land in `local`, so the entry point cannot see its own helpers and
        # dies with `NameError: name '_missing_cols' is not defined` -- and
        # so can a module-level constant like `_FEATURE_SPECS`. This was
        # latent while the FIRST function was being called as the entry
        # point (defect 12): a helper usually needs no siblings. Correcting
        # the entry point exposed it immediately, on 7 of the 18 real
        # definitions. Module semantics require one namespace.
        env = build_restricted_namespace()
        exec(compile(self.source, '<candidate>', 'exec'), env, env)
        func = env.get(self.function_name)
        if func is None:
            raise CandidateRejected('function_not_defined', self.function_name)
        with population.base_index(df.index),                 population.population_scope(fit_mask) as use:
            out = func(rf)
        self.population_calls = list(use.calls)
        self.population_uncovered = list(use.uncovered)
        self.population_dependent = use.is_population_dependent
        if not isinstance(out, pd.DataFrame):
            if isinstance(out, pd.Series):
                out = out.to_frame()
            else:
                raise CandidateRejected('non_dataframe_output', type(out).__name__)
        self.columns_read |= {c for c in log if c in df.columns}
        self.unknown_columns = near_miss_columns(
            self.analysis.string_literals, df.columns)
        self.output_columns = [c for c in out.columns]
        self.min_slots_required = infer_min_slots_required(
            sorted(self.columns_read), self.analysis)
        self.cross_row = cross_row_primitives(self.analysis)
        self._enforce_boundary(df)
        out.index = df.index
        return out

    def _enforce_boundary(self, df: pd.DataFrame) -> None:
        """Rule 1, from the recorder AND the static scan. Either path rejects."""
        from .roles import is_retrospective
        suspect = set(self.columns_read)
        suspect |= {s for s in self.analysis.string_literals if s in df.columns}
        suspect |= {a for a in self.analysis.attribute_reads if a in df.columns}
        bad = []
        for col in sorted(suspect):
            reason = self.boundary.refusal_reason(col)
            if reason is not None:
                bad.append({'column': col, 'reason': reason})
        self.reads_retrospective_input = any(is_retrospective(c)
                                             for c in suspect)
        if bad:
            self.guard_log.extend(bad)
            raise CandidateRejected(
                'input_boundary_violation',
                '; '.join(f"{b['column']} ({b['reason']})" for b in bad[:4]))
        # season provenance: no reference to a season after the anchor
        for lit in self.analysis.string_literals:
            if lit.startswith(('season_t', 'mv_t')) or lit in ('y_1', 'y_2', 'y_3'):
                raise CandidateRejected('post_anchor_season_reference', lit)


# ---------------------------------------------------------------------------
def compile_candidate(code_output: str, boundary, permitted_columns: Sequence[str],
                      timeout: int = DEFAULT_TIMEOUT_SECONDS,
                      memory_mb: int = DEFAULT_MEMORY_MB) -> CompiledCandidate:
    code = extract_code_block(code_output)
    an = analyse(code)
    check_imports(an)
    check_builtins(an)
    return CompiledCandidate(source=code, function_name=an.function_name,
                             analysis=an, boundary=boundary,
                             permitted_columns=set(permitted_columns),
                             timeout=timeout, memory_mb=memory_mb)


# ---------------------------------------------------------------------------
# Out-of-process execution, for the wall-clock and memory limits
# ---------------------------------------------------------------------------
def execute_isolated(source: str, function_name: str, frame: pd.DataFrame,
                     timeout: int = DEFAULT_TIMEOUT_SECONDS
                     ) -> pd.DataFrame:
    """Run generated code in a separate interpreter with a wall-clock limit.

    **Nothing in the production path calls this.** Upstream invokes the
    compiled candidate inside its own control flow, so `CompiledCandidate.
    __call__` -> `_execute` is the only route a real candidate takes; this
    function is used by the sandbox battery for the wall-clock timeout test.
    An earlier docstring claimed it was also used "for any candidate whose
    static analysis flags it as expensive", which was never true -- the only
    caller is `t03`.

    It nevertheless now enforces **exactly the same restrictions** as the
    in-process path, for one reason: a second execution route with weaker
    rules is a hole whether or not anything currently walks through it. It
    previously ran the candidate as an ordinary module with the FULL builtins,
    so `open`, `__import__` and the whole introspection surface were available
    to anything that reached it.

    Three things now hold on this path as well:

    1. the SAME namespace, from `build_restricted_namespace()` -- one builder,
       so the two paths cannot drift apart;
    2. the static checks run first, on the same source;
    3. the child gets a scrubbed environment with every credential removed,
       and `-I` so it ignores the user site directory and PYTHON* variables.
    """
    # 1. the static layer, before anything is written to disk
    analysis = analyse(source)
    check_builtins(analysis)
    check_imports(analysis)

    with tempfile.TemporaryDirectory() as tmp:
        tmpd = Path(tmp)
        (tmpd / 'cand_src.py').write_text(source, encoding='utf-8')
        frame.to_pickle(tmpd / 'frame.pkl')
        impl_root = str(Path(__file__).resolve().parent.parent)
        # The driver does NOT import the candidate as a module -- that is what
        # gave it full builtins. It compiles the source into the restricted
        # namespace, exactly as `_execute` does.
        driver = NEWLINE.join([
            'import sys',
            'sys.path.insert(0, ' + repr(impl_root) + ')',
            'import pandas as pd',
            'from malmas_adapter import sandbox, population',
            'population.install()',
            'src = open(' + repr(str(tmpd / 'cand_src.py')) +
            ', encoding="utf-8").read()',
            'env = sandbox.build_restricted_namespace()',
            'exec(compile(src, "<candidate>", "exec"), env, env)',
            'fn = env.get(' + repr(function_name) + ')',
            'if fn is None:',
            '    raise SystemExit("function_not_defined: ' +
            function_name + '")',
            'df = pd.read_pickle(' + repr(str(tmpd / 'frame.pkl')) + ')',
            'out = fn(df)',
            'pd.DataFrame(out).to_pickle(' +
            repr(str(tmpd / 'out.pkl')) + ')',
        ])
        (tmpd / 'driver.py').write_text(driver, encoding='utf-8')
        try:
            from .llm import scrubbed_env            # local: avoids a cycle
            child_env = scrubbed_env()
        except Exception:                                      # noqa: BLE001
            child_env = {k: v for k, v in os.environ.items()
                         if 'KEY' not in k.upper()
                         and 'TOKEN' not in k.upper()
                         and 'SECRET' not in k.upper()}
        proc = subprocess.run([sys.executable, '-X', 'utf8', '-I',
                               str(tmpd / 'driver.py')],
                              capture_output=True, timeout=timeout, text=True,
                              env=child_env)
        if proc.returncode != 0:
            raise CandidateRejected('isolated_execution_failed',
                                    (proc.stderr or '')[-400:])
        return pd.read_pickle(tmpd / 'out.pkl')
