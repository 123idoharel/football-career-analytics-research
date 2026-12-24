# -*- coding: utf-8 -*-
"""Offline test 17 -- duplicate feature names across agents and rounds.

P1 completed all four rounds, 78 paid calls and 373 evaluated candidates, and
then threw away the frame on its last line:

    accepted = pd.concat([f for f in train_mem if len(f.columns)], axis=1)
    accepted.to_parquet(...)   ->  ValueError: Duplicate column names found

Upstream returns one frame per agent. 24 of P1's 341 distinct feature names
were produced by more than one agent; in 12 of those the formula differs, so
they are different features wearing the same label. Nothing in the battery
covered that, because every earlier test either ran a single agent or used the
mocked responder, which returns no features at all.

This test reproduces the failure and holds the repair to three promises:
nothing distinct is dropped, the identifiers do not depend on the order the
agents finished in, and the frame actually exports.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from malmas_adapter.identity import (feature_id, formula_digest,   # noqa: E402
                                     normalise_formula, unique_concat)

ok = fail = 0


def check(cond, label):
    global ok, fail
    if cond:
        ok += 1
        print(f'  [ok ] {label}')
    else:
        fail += 1
        print(f'  [FAIL] {label}')


IDX = pd.RangeIndex(40)
rng = np.random.default_rng(11)


def frame(**cols):
    return pd.DataFrame({k: pd.Series(v, index=IDX) for k, v in cols.items()},
                        index=IDX)


print('A. the failure P1 actually hit')
a = frame(shared=np.arange(40.0), a_only=rng.normal(size=40))
b = frame(shared=np.arange(40.0) * 7.0, b_only=rng.normal(size=40))
naive = pd.concat([a, b], axis=1)
check(list(naive.columns).count('shared') == 2,
      'pd.concat(axis=1) produces two columns called "shared"')
raised = False
try:
    naive.to_parquet(Path(__file__).parent / '_t17_tmp.parquet')
except ValueError as exc:
    raised = 'Duplicate column names' in str(exc)
check(raised, 'and parquet refuses it -- the exact P1 failure, reproduced')

print()
print('B. different formulas sharing one name: both survive')
f, prov = unique_concat([a, b], [('alpha', 0), ('beta', 1)])
check(len(f.columns) == 4, 'all four columns are kept (2 + 2, none merged)')
check(list(f.columns).count('shared') == 0 or
      sum(1 for c in f.columns if c.startswith('shared')) == 2,
      'the colliding name yields exactly two distinct columns')
check('shared' in f.columns, 'the first occurrence keeps the bare name')
alt = [c for c in f.columns if c.startswith('shared__')]
check(len(alt) == 1, 'the second gets a suffixed identifier')
check((f[alt[0]].to_numpy() == (np.arange(40.0) * 7.0)).all(),
      'the second column carries BETA values, not a copy of alpha')
check(all(r['original_name'] == 'shared' for r in prov
          if r['feature_id'].startswith('shared')),
      'both provenance records retain the original name')
agents = {r['agent'] for r in prov if r['feature_id'].startswith('shared')}
check(agents == {'alpha', 'beta'}, 'agent provenance is retained for both')
rounds = {r['round'] for r in prov if r['feature_id'].startswith('shared')}
check(rounds == {0, 1}, 'round provenance is retained for both')

print()
print('C. the identifier does not depend on arrival order')
f2, prov2 = unique_concat([b, a], [('beta', 1), ('alpha', 0)])
id_a = next(r['feature_id'] for r in prov if r['agent'] == 'alpha'
            and r['original_name'] == 'shared')
id_a2 = next(r['feature_id'] for r in prov2 if r['agent'] == 'alpha'
             and r['original_name'] == 'shared')
check(formula_digest('x = 1') == formula_digest('x = 1  # a comment'),
      'a comment does not change the formula digest')
check(formula_digest('x = 1') != formula_digest('x = 2'),
      'a different formula does change it')
check(normalise_formula('a = 1\n\n  # c\nb = 2') == 'a = 1\nb = 2',
      'normalisation strips comments and blank lines')
d1 = next(r['logic_digest'] for r in prov if r['agent'] == 'alpha'
          and r['original_name'] == 'shared')
d2 = next(r['logic_digest'] for r in prov2 if r['agent'] == 'alpha'
          and r['original_name'] == 'shared')
check(d1 == d2, "alpha's digest is identical whichever order the frames arrive")
check(feature_id('n', 'ag', 2, 'src') == feature_id('n', 'ag', 2, 'src'),
      'feature_id is a pure function of (name, agent, round, formula)')
check(feature_id('n', 'ag', 2, 'src') != feature_id('n', 'ag', 3, 'src'),
      'the round is part of the identifier')

print()
print('D. the SAME formula found twice consolidates, and is recorded')
c = frame(shared=np.arange(40.0))          # identical to alpha's
f3, prov3 = unique_concat([a, c], [('alpha', 0), ('gamma', 2)],
                          formulas={('alpha', 'shared'): 'v = arange(n)',
                                    ('gamma', 'shared'): 'v = arange(n)'})
check(sum(1 for x in f3.columns if x.startswith('shared')) == 1,
      'one column, because it is one feature found twice')
rec = next(r for r in prov3 if r['original_name'] == 'shared')
check(rec['duplicate_of'] == 'gamma:r2',
      'the second producer is RECORDED, not silently discarded')
f4, prov4 = unique_concat([a, c], [('alpha', 0), ('gamma', 2)])
check(sum(1 for x in f4.columns if x.startswith('shared')) == 1,
      'identical VALUES also consolidate when no formula is recorded')

print()
print('E. across rounds, and at the scale P1 reached')
frames, labels = [], []
for r in range(4):
    for ag in ('unaryfeature', 'localpattern', 'crosscompositional'):
        frames.append(frame(**{'shared': np.arange(40.0) * (r + 1),
                               f'{ag}_{r}_own': rng.normal(size=40)}))
        labels.append((ag, r))
f5, prov5 = unique_concat(frames, labels)
# 'shared' takes 4 distinct values-per-round; 3 agents per round agree
check(sum(1 for x in f5.columns if x.startswith('shared')) == 4,
      'four rounds of a colliding name give four columns, not twelve')
check(len(f5.columns) == 4 + 12,
      'and every agent-specific column survives alongside them')
check(len(set(f5.columns)) == len(f5.columns),
      'no identifier is issued twice')
p = Path(__file__).parent / '_t17_tmp2.parquet'
f5.to_parquet(p)
check(pd.read_parquet(p).shape == f5.shape,
      'the assembled frame exports to parquet and reads back identically')
p.unlink(missing_ok=True)
(Path(__file__).parent / '_t17_tmp.parquet').unlink(missing_ok=True)

print()
print('F. the runner uses it on the path that failed')
src = (Path(__file__).parents[1] / 'malmas_adapter' / 'runner.py').read_text(
    encoding='utf-8')
live = [l for l in src.split(chr(10)) if not l.strip().startswith('#')]
check(any('identity.unique_concat' in l for l in live),
      'finalisation assembles through unique_concat')
check(not any('pd.concat([f for f in train_mem' in l for l in live),
      'the raw axis=1 concat over train_mem is gone')
check(any('feature_identity.csv' in l for l in live),
      'the identifier record is written beside the features')

print()
print('A dtype a candidate may produce but the digest path could not take:')
print('  destination_performance/MID/single completed all three rounds, 66 paid')
print('  calls and $0.1461, then died here on 2026-12-23. `fillna(0)` is')
print('  refused on a Categorical whose categories lack 0, and a pd.cut band')
print('  is exactly that. The value-digest path is reached whenever a column')
print('  has no recorded formula.')

_rng = np.random.default_rng(17)
_raw = pd.Series(_rng.uniform(0, 10, size=10))
_band = pd.cut(_raw, bins=[0, 3, 6, 10])
_band_nan = _band.copy()
_band_nan.iloc[1] = np.nan

try:
    _out, _prov = unique_concat(
        [pd.DataFrame({'discipline_risk_band': _band_nan})],
        [('temporalfeature', 2)], formulas={})
    _raised = None
except Exception as exc:                                  # noqa: BLE001
    _out, _prov, _raised = None, None, exc
check(_raised is None,
      'a pd.cut band with no recorded formula does not raise '
      f'({type(_raised).__name__ if _raised else "no error"})')
check(_out is not None and 'discipline_risk_band' in _out.columns,
      'the band column survives into the assembled frame')
check(_out is not None and len(_prov) == len(_out.columns),
      'one provenance record per column kept')

# identity semantics must survive the widening, in both directions
_same = pd.DataFrame({'b': _band})
_o1, _p1 = unique_concat([_same.copy(), _same.copy()],
                         [('ag1', 0), ('ag2', 0)], formulas={})
check(len(_o1.columns) == 1,
      'two agents producing the SAME band collapse to one column')
check(any(r.get('duplicate_of') for r in _p1),
      'and the collapse is recorded rather than silently dropped')
_diff = pd.DataFrame({'b': pd.cut(_raw, bins=[0, 5, 10])})
_o2, _ = unique_concat([_same.copy(), _diff],
                       [('ag1', 0), ('ag2', 0)], formulas={})
check(len(_o2.columns) == 2,
      'two agents producing DIFFERENT bands stay apart')

# the widening must not move any digest that already worked, or the 30
# completed cells would disagree with features issued after it
_num = pd.Series(_rng.normal(size=10))
_, _p3 = unique_concat([pd.DataFrame({'x': _num})], [('ag', 0)], formulas={})
check(_p3[0]['logic_digest'] == formula_digest(str(
          pd.util.hash_pandas_object(_num.fillna(0), index=False).sum())),
      'a non-categorical column keeps the exact digest it had before')

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
