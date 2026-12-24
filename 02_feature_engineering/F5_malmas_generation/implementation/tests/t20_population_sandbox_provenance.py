"""The three corrections the pilot forced: leakage, the blocklist, provenance.

The first is the one that matters: before it, an unsupported population
statistic was computed over every row the frame held, which during fold
evaluation includes the validation rows.
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent
sys.path.insert(0, str(IMPL))
RUNS = IMPL.parent / 'runs'

from malmas_adapter import population as P           # noqa: E402
from malmas_adapter import provenance, sandbox       # noqa: E402
from malmas_adapter.sandbox import CandidateRejected  # noqa: E402

ok = fail = 0


def check(label, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'  [ok ] {label}' + (f'   {detail}' if detail else ''))
    else:
        fail += 1
        print(f'  [FAIL] {label}' + (f'   {detail}' if detail else ''))


P.install()
DF = pd.DataFrame({'k': list('AABBAABB'),
                   'v': [1.0, 2, 10, 20, 3, 4, 30, 40]})
FIT = np.array([True] * 6 + [False] * 2)      # rows 6,7 are validation


def run(fn, mask=FIT):
    with P.population_scope(fit_mask=mask) as use:
        P._local.base_index = DF.index
        return fn(DF.groupby('k')['v']), use


print('A. the three operations the pilot found uncovered')
# fitted populations: A={1,2,3,4} n=4 ; B={10,20} n=2
r, use = run(lambda g: g.transform('size'))
check('groupby.transform("size") is the FITTED group count',
      list(r.values) == [4, 4, 2, 2, 4, 4, 2, 2], f'{list(r.values)}')
check('and it is recorded as covered now',
      not (getattr(use, 'uncovered', None) or []),
      f'uncovered={getattr(use, "uncovered", None)}')
r, _ = run(lambda g: g.rank(pct=False))
check('groupby.rank(pct=False) is the undivided average-method rank',
      list(r.values) == [1, 2, 1, 2, 3, 4, 2.5, 2.5], f'{list(r.values)}')
r, _ = run(lambda g: g.rank(pct=True))
check('groupby.rank(pct=True) still divides by the fitted count',
      np.allclose(r.values, np.array([1, 2, 1, 2, 3, 4, 2.5, 2.5])
                  / np.array([4, 4, 2, 2, 4, 4, 2, 2])), f'{list(r.values)}')
r, _ = run(lambda g: g.transform(lambda s: s.max() - s.min()))
check('a REDUCING lambda is replayed on the fit rows',
      list(r.values) == [3, 3, 10, 10, 3, 3, 10, 10], f'{list(r.values)}')

print()
print('B. a validation row never contributes to the statistic it receives')
# rows 6,7 hold 30 and 40 -- the two largest values in group B. If they leaked,
# B's fitted mean would move and its size would be 4.
r, _ = run(lambda g: g.transform('mean'))
check('group B\'s mean is 15 (fit rows 10,20), not 25 (all four)',
      r.iloc[2] == 15.0, f'{r.iloc[2]}')
r, _ = run(lambda g: g.transform('size'))
check('group B\'s size is 2 (fit rows), not 4',
      r.iloc[2] == 2.0, f'{r.iloc[2]}')
r, _ = run(lambda g: g.transform('max'))
check('group B\'s max is 20, not 40 -- the held-out rows are invisible',
      r.iloc[2] == 20.0, f'{r.iloc[2]}')

print()
print('C. what cannot be replayed REFUSES rather than pooling')
for label, call in (('rank(method="dense")', lambda g: g.rank(method='dense')),
                    ('rank(method="first")', lambda g: g.rank(method='first')),
                    ('a non-reducing lambda',
                     lambda g: g.transform(lambda s: s.cumsum()))):
    try:
        run(call)
        check(f'{label} refuses', False, 'IT RETURNED A VALUE -- pooled')
    except P.PopulationLeakRefused:
        check(f'{label} refuses', True, 'PopulationLeakRefused')
    except Exception as e:                                   # noqa: BLE001
        check(f'{label} refuses', False, f'{type(e).__name__}')
check('the refusal is an exception type of its own',
      issubclass(P.PopulationLeakRefused, RuntimeError))

print()
print('D. with no validation row present, pandas is left alone')
r, _ = run(lambda g: g.transform('size'), mask=np.ones(8, bool))
check('an all-fit frame gets pandas\' own answer',
      list(r.values) == [4, 4, 4, 4, 4, 4, 4, 4], f'{list(r.values)}')
r, _ = run(lambda g: g.rank(method='dense'), mask=np.ones(8, bool))
check('and an unreplayable op is NOT refused when nothing can leak',
      r is not None, 'there are no non-fit rows to pool')

print()
print('E. the real pilot definitions that used these operations')
TARGETS = ['transform("size")', "transform('size')", 'transform(lambda',
           'rank(pct=False)']
hits = []
for run_dir in ('p1d/cA_MID_s', 'p3d/mv_DEF_m'):
    ddir = RUNS / run_dir / 'definitions'
    if ddir.is_dir():
        hits += [f for f in sorted(ddir.glob('*.py'))
                 if any(x in io.open(f, encoding='utf-8').read()
                        for x in TARGETS)]
check('the pilot definitions using them are still on disk', len(hits) >= 9,
      f'{len(hits)} definitions')
check('their operations are all in the replayed set now',
      all(x in io.open(IMPL / 'malmas_adapter' / 'population.py',
                       encoding='utf-8').read()
          for x in ("how == 'size'", "how == 'callable'", 'pct=pct')),
      'size, callable and ordinal rank')

print()
print('F. the blocklist: a local variable is not np.save')
def probe(src):
    try:
        sandbox.check_builtins(sandbox.analyse(src))
        return True
    except CandidateRejected:
        return False


check('the real P2 case compiles',
      probe('def f(df):\n    save = df["Save rate, %"]\n    return save\n'),
      'save = _slot_matrix(df, "Save rate, %")')
check('"load" as a local compiles too',
      probe('def f(df):\n    load = df["Minutes"].sum()\n    return load\n'),
      'workload is as ordinary a word as save')
for label, src in (
        ('np.save', 'def f(df):\n    np.save("x", df)\n    return df\n'),
        ('df.to_csv', 'def f(df):\n    df.to_csv("x")\n    return df\n'),
        ('pd.read_csv', 'def f(df):\n    return pd.read_csv("x")\n'),
        ('from-import',
         'from pandas import read_csv\ndef f(df):\n    return read_csv("x")\n'),
        ('aliased import',
         'from numpy import save as save\ndef f(df):\n    save("x", df)\n'
         '    return df\n'),
        ('import then shadowed',
         'from numpy import save\ndef f(df):\n    save = 1\n    return save\n'),
        ('unbound name', 'def f(df):\n    save("x", df)\n    return df\n')):
    check(f'{label} is still rejected', not probe(src))

print()
print('G. provenance: three digests, and only one settles duplication')
a = pd.Series([1.0, 2.0, 3.0])
b = pd.Series([1.0, 2.0, 3.0000000000001])
c = pd.Series([1.0, 2.0, 4.0])
check('values digests ignore the last float bit',
      provenance.values_digest(a) == provenance.values_digest(b))
check('but not a real difference',
      provenance.values_digest(a) != provenance.values_digest(c))
check('an all-NaN column has a digest of its own',
      provenance.values_digest(pd.Series([np.nan] * 3))
      != provenance.values_digest(pd.Series([0.0] * 3)),
      'the old fallback hashed fillna(0), making these identical')
_pp = pd.read_csv(RUNS / 'p2d' / 'dp_GK_m' / 'feature_provenance.csv')     if (RUNS / 'p2d' / 'dp_GK_m' / 'feature_provenance.csv').exists()     else pd.DataFrame()
check('source, logic and values digests are three separate columns',
      {'source_digest', 'logic_digest', 'values_digest'} <= set(_pp.columns),
      f'{[c for c in _pp.columns if c.endswith("_digest")]}')
check('they do NOT agree with one another',
      len(_pp) > 0 and _pp['source_digest'].nunique()
      != _pp['logic_digest'].nunique()
      != _pp['values_digest'].nunique(),
      f'{_pp["source_digest"].nunique()} source / '
      f'{_pp["logic_digest"].nunique()} logic / '
      f'{_pp["values_digest"].nunique()} values -- one module emits several '
      'features, and two descriptions can hide one formula')
check('a shared source digest does not imply duplication',
      len(_pp) > 0 and (_pp.groupby('source_digest')['values_digest']
                        .nunique() > 1).any(),
      'features from one module have different values')
for rel, n_feat, n_dup in (('p2d/dp_GK_m', 22, 5), ('p3d/mv_DEF_m', 66, 3)):
    f = RUNS / rel / 'feature_provenance.csv'
    if not f.exists():
        check(f'{rel}: feature_provenance.csv', False, 'not built')
        continue
    df = pd.read_csv(f)
    tag = rel.split('/')[0]
    check(f'{tag}: {n_feat} features with MEASURED provenance',
          len(df) == n_feat and df['agent'].nunique() == 6,
          f'{len(df)} features, {df["agent"].nunique()} agents, rounds '
          f'{sorted(df["round"].unique().tolist())}')
    check(f'{tag}: the round is not a single synthesised value',
          df['round'].nunique() > 1,
          'the superseded file stamped every feature n_rounds-1')
    check(f'{tag}: no agent is named agentN',
          not df['agent'].astype(str).str.fullmatch(r'agent\d').any(),
          'upstream exposes no agent_names; the labels were invented')
    check(f'{tag}: {n_dup} exact duplicates, found by VALUES',
          int((df['duplicate_of'].fillna('') != '').sum()) == n_dup,
          'different names AND different descriptions, so no '
          'description-based test would see them')
    sup = RUNS / rel / 'feature_identity.superseded.csv'
    check(f'{tag}: the superseded file is preserved', sup.exists())

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
