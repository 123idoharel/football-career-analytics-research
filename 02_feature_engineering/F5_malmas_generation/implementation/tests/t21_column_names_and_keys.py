"""Proposal A (literal column names) and the join keys the next stage needs.

Proposal A, approved 2026-12-21: the generation payload used to carry only the
pattern `<base>_s<k>`, leaving each agent to reconstruct the real name. Agents
sanitise, so they wrote `Exits_per90_s1` for `Exits per 90_s1`; the reference
returned NaN through their own missing-column guard, and the feature was
all-null. Every concept now carries `exact_columns`.

Also covered: the per-feature source-column attribution, and the key that lets
feature selection JOIN the matrix instead of trusting row order.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent
sys.path.insert(0, str(IMPL))
RUNS = IMPL.parent / 'runs'

from malmas_adapter import prompt_edits, provenance, sandbox, schema  # noqa: E402
from malmas_adapter.cells import Cell, cell_keys                       # noqa: E402

ok = fail = 0


def check(label, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'  [ok ] {label}' + (f'   {detail}' if detail else ''))
    else:
        fail += 1
        print(f'  [FAIL] {label}' + (f'   {detail}' if detail else ''))


print('A. the rule the agents are given is a RULE, not a boolean:')
# It really was `True` for one revision: the text was built with `is not`
# sitting between two string literals, which Python read as an operator. It
# parsed, imported and shipped a boolean into the payload.
R = schema.COLUMN_NAME_RULE
check('every value in COLUMN_NAME_RULE is a string',
      all(isinstance(v, str) for v in R.values()),
      str({k: type(v).__name__ for k, v in R.items()}))
check('it shows the correct spelling', 'Exits per 90_s1' in R.get('correct', ''))
check('and the sanitised one it must not use',
      'Exits_per90_s1' in R.get('wrong', ''))
check('it says what a wrong name costs',
      'null for every row' in R.get('wrong', ''))

print()
print('B. the six staged prompts carry it, under the gated marker:')
B = prompt_edits.AGENT_PRIORITISATION
check('the prompt block states the rule', 'COLUMN NAMES ARE LITERAL' in B)
check('with both spellings side by side',
      'Exits per 90_s1' in B and 'Exits_per90_s1' in B)
check('and still carries the budget marker the startup gate reads',
      prompt_edits.BUDGET_MARKER in B)

print()
print('C. exact_columns, over EVERY cell, is the permitted set and nothing else:')
bad_cells, missing, unreal = [], [], []
for key in cell_keys():
    cell = Cell.load_spec(key)
    dev = cell.development()
    cols = [c for c in cell.predictive_inputs if c in dev.columns]
    d = schema.build_description(cell, dev, cols)
    if 'column_names' not in d.get('_schema', {}):
        missing.append(key)
    got = sorted({x for k, v in d.items() if k != '_schema'
                  for x in (v.get('exact_columns') or [])})
    if got != sorted(cols):
        bad_cells.append(key)
    unreal += [x for x in got if x not in dev.columns]
check('every cell carries the column-name rule in its header',
      not missing, f'missing in {missing}')
check('exact_columns equals the permitted input set, in all 32 cells',
      not bad_cells, f'differs in {bad_cells}')
check('and names no column that does not exist',
      not unreal, f'{len(unreal)} unreal')

print()
print('D. the near-miss diagnostic names the typo and its target:')
real = ['Save rate, %_s1', 'Exits per 90_s1', 'Minutes played_s1']
nm = sandbox.near_miss_columns(
    ['Save_rate_pct_s1', 'Exits_per90_s1', 'Minutes played_s1', 'xG'], real)
check('a sanitised name resolves to the real column',
      nm.get('Save_rate_pct_s1') == 'Save rate, %_s1', str(nm))
check('a correct name is NOT reported', 'Minutes played_s1' not in nm)
check('and an unrelated string is not either', 'xG' not in nm)

print()
print('E. per-feature source columns: all three spellings, no substring hits:')
realc = ['age_s1', 'age_s2', 'Exits per 90_s1', 'Exits per 90_s2', 'tier_s1']
# `age` is a substring of "Average". Without a word boundary this attributed
# age_s1..age_s5 to a feature whose text merely began "Average sweeping ...".
check('"Average" does not match the base `age`',
      provenance.columns_in_text('Average sweeping actions per 90', realc) == [],
      str(provenance.columns_in_text('Average sweeping actions per 90', realc)))
check('the pattern form resolves to every slot',
      provenance.columns_in_text('mean of Exits per 90_s<k>', realc)
      == ['Exits per 90_s1', 'Exits per 90_s2'])
check('the literal form resolves to itself',
      provenance.columns_in_text('ratio using Exits per 90_s1', realc)
      == ['Exits per 90_s1'])
check('a bare base resolves to its slots',
      'age_s1' in provenance.columns_in_text('grouped by age', realc))

print()
print('F. the basis is NAMED, so an inferred column is not read as a stated one:')
cols, basis = provenance.resolve_source_columns(
    {'transform': 'ln(mv) minus the mean over tier_s1', 'feature': 'f'},
    ['tier_s1', 'age_s1'])
check('a formula that names a column has basis "formula"', basis == 'formula',
      f'{basis} {cols}')
cols2, basis2 = provenance.resolve_source_columns(
    {'transform': 'mean over observed slots', 'feature': 'exits_per90_mean',
     'logic': 'average exits'}, ['Exits per 90_s1', 'Exits per 90_s2'])
check('one that names none falls back to the sanitised NAME, and says so',
      basis2 == 'sanitised_name' and cols2, f'{basis2} {cols2}')
cols3, basis3 = provenance.resolve_source_columns(
    {'transform': 'a ratio', 'feature': 'zzz'}, ['Exits per 90_s1'])
check('and when neither names one it is "unresolved", not invented',
      basis3 == 'unresolved' and cols3 == [], f'{basis3} {cols3}')

print()
print('G. the completed runs: provenance and matrix are joinable and complete:')
for rel in ('p2d/dp_GK_m', 'p3d/mv_DEF_m'):
    d = RUNS / rel
    if not d.is_dir():
        continue
    pv = pd.read_csv(d / 'feature_provenance.csv')
    for col in ('feature', 'agent', 'round', 'gain', 'interpretation',
                'formula', 'implementation', 'entry_point', 'source_columns',
                'source_columns_basis', 'history_depth', 'source_digest',
                'logic_digest'):
        if col not in pv.columns:
            check(f'{rel}: provenance carries `{col}`', False)
            break
    else:
        check(f'{rel}: provenance carries every required field', True,
              f'{len(pv)} features x {len(pv.columns)} fields')
    check(f'{rel}: every basis is one of the three known values',
          set(pv['source_columns_basis']) <= {'formula', 'sanitised_name',
                                              'unresolved'},
          str(set(pv['source_columns_basis'])))
    fm = d / 'features_full_development.parquet'
    if fm.exists():
        mx = pd.read_parquet(fm)
        keys = [c for c in ('pid', 'season', 'obs_id') if c in mx.columns]
        check(f'{rel}: the matrix carries a join key', bool(keys), str(keys))
        check(f'{rel}: the key is unique per row',
              not mx[keys].duplicated().any(),
              f'{len(mx):,} rows')
        check(f'{rel}: `pid` travels too, for the grouped folds',
              'pid' in mx.columns)
        feats = [c for c in mx.columns if c not in ('pid', 'season', 'obs_id')]
        check(f'{rel}: every persisted feature is in the matrix',
              len(feats) == len(pv), f'{len(feats)} vs {len(pv)} persisted')
        check(f'{rel}: and none of them is all-null or constant',
              not any(mx[c].isna().all() or mx[c].nunique(dropna=True) <= 1
                      for c in feats))

print()
print('The dtypes the export can actually store:')
print('  a candidate may return a pd.cut band -- a Categorical of Intervals --')
print('  and pyarrow refuses it: ArrowNotImplementedError, unsupported cast')
print('  from dictionary<values=extension<pandas.interval<...>>>. MID/single')
print('  reached this line on 2026-12-23 with three rounds and 66 calls paid.')

import tempfile                                                    # noqa: E402
import numpy as np                                                 # noqa: E402
from malmas_adapter.evaluation import OrdinalEncoding               # noqa: E402

_tmp = Path(tempfile.mkdtemp())
_n = 12
_rng = np.random.default_rng(21)
_band = pd.cut(pd.Series(_rng.uniform(0, 10, size=_n)), bins=[0, 3, 6, 10])
_band.iloc[2] = np.nan
_mx = pd.DataFrame({
    'obs_id': [f'o{i}' for i in range(_n)],
    'pid': [f'p{i // 2}' for i in range(_n)],
    'discipline_risk_band': _band,
    'passes_per_90': _rng.normal(size=_n),
})

# as produced, the write is impossible -- this is the defect, pinned
try:
    _mx.to_parquet(_tmp / 'raw.parquet')
    _refused = False
except Exception:                                                  # noqa: BLE001
    _refused = True
check('parquet still refuses a Categorical of Intervals as produced',
      _refused, 'if this ever passes, the guard may be removable')

# the export encodes it the way the EVALUATOR scored it, identity untouched
_carried = ['obs_id', 'pid']
_enc = _mx.copy()
_s = _enc['discipline_risk_band']
_enc['discipline_risk_band'] = OrdinalEncoding().transform(
    pd.DataFrame({'discipline_risk_band': _s.astype(object).where(_s.notna())},
                 index=_enc.index))['discipline_risk_band']
_enc.to_parquet(_tmp / 'enc.parquet')
_back = pd.read_parquet(_tmp / 'enc.parquet')
check('encoded that way, the matrix writes and reads back',
      list(_back.columns) == list(_mx.columns))
check('identity columns are NOT encoded -- obs_id stays a label',
      _back['obs_id'].tolist() == [f'o{i}' for i in range(_n)])
check('pid survives for the player-grouped folds',
      _back['pid'].nunique() == 6)
check('a missing band stays missing, no category is invented',
      bool(pd.isna(_back['discipline_risk_band'].iloc[2])))
_ev = OrdinalEncoding().fit(pd.DataFrame({'b': _band}))
_evc = _ev.transform(pd.DataFrame({'b': _band}))['b']
# `.equals`, not `tolist() ==`: a missing band is NaN, and NaN != NaN would
# fail this comparison for a matrix that is in fact identical.
check('the exported codes equal the codes the evaluator fitted and scored',
      _evc.reset_index(drop=True).equals(
          _back['discipline_risk_band'].reset_index(drop=True)),
      'otherwise the recorded gain refers to a different column')

_src = (IMPL / 'malmas_adapter' / 'runner.py').read_text(encoding='utf-8')
check('the runner guards the matrix write rather than writing blind',
      'ordinal_encoded' in _src and '_unstorable' in _src)
check('and it excludes identity columns from encoding',
      'c not in carried' in _src)

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
