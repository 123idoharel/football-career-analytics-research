# -*- coding: utf-8 -*-
"""Offline test 4 -- the substituted evaluators.

Asserts on a synthetic frame with a planted useful and a planted useless
feature: gain signs, per-target row sets, the pooled relative RMSE, the epsilon
guard, group-clean folds, class presence in every validation fold, and that
NaN is preserved rather than filled. No API call.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from xgboost import XGBRegressor

from malmas_adapter.cells import Cell, cell_keys, N_FOLDS
from malmas_adapter.evaluation import (EvaluationContext, OrdinalEncoding,
                                       evaluate_candidates, validity_verdict)

rng = np.random.default_rng(7)
N, G = 1200, 400

print('=' * 74)
print('A. SYNTHETIC MULTI-TARGET REGRESSION')
print('=' * 74)
pid = np.repeat([f'p{i}' for i in range(G)], 3)[:N]
x1 = rng.normal(0, 1, N)
x2 = rng.normal(0, 1, N)
# x3 drives the target but is NOT in the baseline, so a candidate that exposes
# it is genuinely informative. (An earlier version of this test planted
# x1 * x2, which a boosted tree can already build from the baseline -- the
# evaluator correctly scored it negative, and the TEST was wrong, not the code.)
x3 = rng.normal(0, 1, N)
signal = 1.7 * x1 - 0.9 * x2 + 2.2 * x3

y = pd.DataFrame({
    'y_1': signal + rng.normal(0, 1.0, N),
    'y_2': signal + rng.normal(0, 1.4, N),
    'y_3': signal + rng.normal(0, 1.8, N),
})
# y_3 is valid on only ~55% of rows, as market value's third horizon is
y.loc[rng.random(N) > 0.55, 'y_3'] = np.nan

base = pd.DataFrame({'x1': x1, 'x2': x2})
enc = OrdinalEncoding().fit(base)


class FakeCell:
    setting, objective = 'single', 'market_value'
    targets = list(y.columns)


folds = np.zeros(N, dtype=np.int8)
from sklearn.model_selection import StratifiedGroupKFold
strata = y.notna().astype(int).astype(str).agg(''.join, axis=1)
for i, (_, va) in enumerate(StratifiedGroupKFold(
        n_splits=N_FOLDS, shuffle=True, random_state=42).split(base, strata, pid)):
    folds[va] = i

ctx = EvaluationContext(
    cell_key='synthetic', task='regression', targets=list(y.columns), y=y,
    folds=folds, eval_mask=np.ones(N, bool), baseline_columns=['x1', 'x2'],
    encoding=enc,
    model_factory=lambda: XGBRegressor(n_estimators=120, learning_rate=0.08,
                                       max_depth=4, random_state=42,
                                       tree_method='hist'))

cand = pd.DataFrame({
    'useful_hidden_driver': x3 + rng.normal(0, 0.25, N),
    'redundant_interaction': x1 * x2,
    'pure_noise': rng.normal(0, 1, N),
    'half_defined': np.where(rng.random(N) < 0.5, np.nan, x3 * 0.9),
})
res = evaluate_candidates(ctx, base, cand)
cols = ['feature', 'gain'] + [f'gain::{t}' for t in y.columns] + \
       [f'n::{t}' for t in y.columns] + ['candidate_null_share']
print(res[cols].to_string(index=False))

print()
print('ASSERTIONS')
g = res.set_index('feature')
ok = lambda b: 'ok ' if b else 'FAIL'
print(f'  [{ok(g.loc["useful_hidden_driver","gain"] > g.loc["pure_noise","gain"])}]'
      ' the planted useful feature outscores noise')
n1, n3 = int(g.loc['pure_noise', 'n::y_1']), int(g.loc['pure_noise', 'n::y_3'])
print(f'  [{ok(n1 == N and n3 < N)}] per-target row sets are NOT intersected: '
      f'N(y_1)={n1} == {N}, N(y_3)={n3} < {N} ({n3/N:.1%})')
print(f'  [{ok(abs(g.loc["half_defined","candidate_null_share"] - 0.5) < 0.05)}]'
      f' a half-defined candidate is scored on ALL rows with '
      f'{g.loc["half_defined","candidate_null_share"]:.3f} null, not on a '
      'reduced row set')
agg = g.loc['useful_hidden_driver', [f'gain::{t}' for t in y.columns]].astype(float)
print(f'  [{ok(abs(g.loc["useful_hidden_driver","gain"] - agg.mean()) < 1e-9)}]'
      ' the aggregate G is the equal-weight mean of the per-target vector')

print()
print('=' * 74)
print('B. THE EPSILON GUARD')
print('=' * 74)
y_const = pd.DataFrame({'y_c': np.full(N, 3.0)})
ctx2 = EvaluationContext(
    cell_key='synthetic-degenerate', task='regression', targets=['y_c'],
    y=y_const, folds=folds, eval_mask=np.ones(N, bool),
    baseline_columns=['x1', 'x2'], encoding=enc,
    model_factory=ctx.model_factory)
r2 = evaluate_candidates(ctx2, base, cand[['pure_noise']])
fired = r2.iloc[0]['degenerate_baseline']
print(f'  constant target -> baseline RMSE ~ 0, eps = 1e-9 * sd(y) = 0')
print(f'  [{ok(r2.iloc[0]["gain"] == 0.0)}] the candidate scores exactly 0 and '
      f'is neither credited nor penalised   (degenerate flag: {fired!r})')

print()
print('=' * 74)
print('C. FOLD MECHANICS, ALL 32 REAL CELLS')
print('=' * 74)
bad_group = bad_class = 0
rows = []
for key in cell_keys():
    cell = Cell.load_spec(key)
    dev = cell.development(['pid'] + cell.targets)
    f = cell.fold_assignment(dev)
    span = pd.DataFrame({'p': dev.pid, 'f': f}).groupby('p').f.nunique()
    leaked = int((span > 1).sum())
    bad_group += leaked > 0
    classes_ok = True
    if cell.objective.startswith('classification'):
        per = [dev.loc[f == i, cell.targets[0]].nunique() for i in range(N_FOLDS)]
        classes_ok = min(per) == 3
        bad_class += not classes_ok
    rows.append(dict(cell=key, rows=len(dev), players=dev.pid.nunique(),
                     rows_per_player=round(len(dev) / dev.pid.nunique(), 2),
                     players_spanning_folds=leaked, all_classes_present=classes_ok))
fd = pd.DataFrame(rows)
print(fd.to_string(index=False))
print()
print(f'  [{ok(bad_group == 0)}] no player spans two folds, in any of the 32 cells')
print(f'  [{ok(bad_class == 0)}] all three classes present in every validation '
      'fold of all 16 classification cells')


# =========================================================================
# EVIDENCE FOR THE TWO DEFERRED OPTIMISATIONS (approved 2026-12-20)
#
# Recording only. The acceptance rule stays `gain > 0`, the folds stay five
# and player-grouped, the sample stays as approved. Nothing below rejects a
# candidate or changes a score -- these are extra COLUMNS computed from the
# out-of-fold predictions that were already made, so they cost no extra fits.
#
# `gain_se::t` is the standard error of the aggregate gain for a target. With
# `n::t` it answers the sample-size question directly, because the error of a
# mean grows as sqrt(n_full / n): a gain that sits many standard errors from
# zero at 20,000 rows is still resolvable at 5,000.
# =========================================================================
print()
print('  evidence columns for the deferred optimisations:')
import shutil as _shutil                                        # noqa: E402
from malmas_adapter.config import RunConfig as _RC              # noqa: E402
from malmas_adapter.runner import MalmasRun as _MR              # noqa: E402
from malmas_adapter.evaluation import evaluate_candidates as _ec  # noqa: E402

_cfg = _RC(cell='classification_A/MID/single', tag='t04e', n_rounds=1,
           max_calls=5, max_spend_usd=0.01)
_run = _MR(_cfg)
try:
    _run.prepare()
    _rng = np.random.default_rng(7)
    _y = _run.dev[_run.cell.targets[0]]
    _c = pd.DataFrame(
        {'pure_noise': _rng.normal(size=len(_run.dev)),
         'informative': pd.factorize(_y)[0] + _rng.normal(scale=0.3,
                                                          size=len(_run.dev))},
        index=_run.dev.index)
    _res = _ec(_run.ctx, _run.integration.baseline_frame, _c)
    _t = _run.cell.targets[0]
    _have = all(f'{k}::{_t}' in _res.columns
                for k in ('gain_se', 'gain_sd_folds', 'gain_folds', 'fold_n'))
    print(f'  [{ok(_have)}] per-fold dispersion recorded for every target')

    _by = {r['feature']: r for _, r in _res.iterrows()}
    _n = _by['pure_noise']
    _i = _by['informative']
    _se_n = float(_n[f'gain_se::{_t}'])
    _se_i = float(_i[f'gain_se::{_t}'])
    print(f'  [{ok(_se_n == _se_n and _se_n > 0)}] the standard error is '
          f'finite and positive ({_se_n:.5f})')
    _rn = abs(float(_n['gain'])) / _se_n if _se_n else float('nan')
    _ri = abs(float(_i['gain'])) / _se_i if _se_i else float('nan')
    print(f'  [{ok(_ri > 3 * max(1.0, _rn))}] it separates signal from noise: '
          f'informative |gain|/SE={_ri:.1f} vs noise {_rn:.1f}')
    print(f'  [{ok(float(_n["gain"]) == float(_n["gain"]))}] pure noise still '
          f'receives a gain ({float(_n["gain"]):+.5f}) -- the approved rule is '
          f'unchanged and the evidence is purely additive')
    _folds = str(_n[f'fold_n::{_t}']).split(';')
    print(f'  [{ok(len(_folds) == N_FOLDS)}] per-fold row counts recorded for '
          f'all {N_FOLDS} folds ({_n[f"fold_n::{_t}"]})')
finally:
    _shutil.rmtree(_run.run_root, ignore_errors=True)
