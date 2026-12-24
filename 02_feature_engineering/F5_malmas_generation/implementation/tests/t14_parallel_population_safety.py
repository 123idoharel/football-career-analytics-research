# -*- coding: utf-8 -*-
"""Offline test 14 -- parallel fitting cannot contaminate a fold's population.

Asked for explicitly on approval: *"Verify that parallel execution preserves
fold-specific population calculations, particularly the pandas instrumentation
and fit/apply isolation. Prove that concurrent evaluations cannot contaminate
each other's reference populations."*

The claim rests on a structural property, and the point of this file is to
TEST it rather than argue it:

  `population.install()` patches three pandas methods, and those patches are
  INERT unless a recorder is set on `population._local`, which is a
  `threading.local`. The recorder is set only inside `population_scope(...)`,
  which the adapter enters on the CALLING thread when it materialises each
  fold's column -- strictly BEFORE `_fit_predict` is reached. A fit worker
  therefore never executes candidate code and never has a recorder, so it
  cannot compute, read or disturb any reference population.

Four things are checked:

  A. a worker thread genuinely has no recorder, asserted from inside the
     model factory while parallel fits are in flight -- a TRIPWIRE, so a
     future change that moves candidate execution into a worker FAILS here;
  B. the thread-local really is per-thread: a scope opened on one thread is
     invisible to another;
  C. parallel and sequential fitting give BIT-IDENTICAL out-of-fold
     predictions on real data, with and without plan 10.4 per-fold columns;
  D. with per-fold columns in play, each fold still sees its OWN column --
     the fit/apply isolation 10.4 exists for -- under parallel execution.

No API call, no network.
"""
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np                                             # noqa: E402
import pandas as pd                                            # noqa: E402

from malmas_adapter import population                            # noqa: E402
from malmas_adapter.cells import Cell                            # noqa: E402
from malmas_adapter.evaluation import (EvaluationContext, OrdinalEncoding,
                                       _fit_predict)            # noqa: E402
from malmas_adapter.runner import configuration_b_columns, GROUP_COLUMN  # noqa: E402
from malmas_adapter.adapter import import_upstream               # noqa: E402

ok = fail = 0


def check(name, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'   [ok ] {name}   {detail}')
    else:
        fail += 1
        print(f'   [FAIL] {name}   {detail}')


population.install()
mf = import_upstream()['model_factory']

CELL = 'classification_A/MID/single'
cell = Cell.load_spec(CELL)
inputs = list(cell.inputs_at_depth(5))
needed = list(dict.fromkeys(inputs + [GROUP_COLUMN] + cell.targets))
dev = cell.development(needed)
folds = cell.fold_assignment(dev)
base_cols = configuration_b_columns(inputs, cell.setting)
y = dev[cell.targets[0]]
keep = y.notna().to_numpy()
dev = dev[keep].reset_index(drop=True)
y = y[keep].reset_index(drop=True)
folds = folds[keep]
enc = OrdinalEncoding().fit(dev[inputs])
X = enc.transform(dev[base_cols])
rows = np.ones(len(dev), dtype=bool)
print(f'{CELL}: {len(dev)} rows, {X.shape[1]} baseline columns, 5 folds')
print()

mf.set_params(task=cell.task, model_name='xgboost', task_name='t14',
              random_state=42, metric='auc', n_estimators=60,
              learning_rate=0.02)


def make_ctx(workers, n_jobs, factory=None):
    return EvaluationContext(
        cell_key=cell.key, task=cell.task, targets=cell.targets,
        y=dev[cell.targets], folds=folds, eval_mask=rows,
        baseline_columns=list(base_cols), encoding=enc,
        model_factory=factory or mf.get_model, n_folds=5,
        fit_workers=workers, fit_n_jobs=n_jobs)


# ---- A. the tripwire -------------------------------------------------------
print('A. a fit worker must never hold a population recorder')
seen_threads = set()
recorder_in_worker = []


def spying_factory():
    """Runs inside whichever thread is about to fit."""
    seen_threads.add(threading.current_thread().name)
    recorder_in_worker.append(getattr(population._local, 'use', None))
    return mf.get_model()


# open a scope on THIS thread, as the adapter does while materialising a
# per-fold column, and leave it open across the parallel fit
with population.base_index(dev.index), population.population_scope(
        np.ones(len(dev), dtype=bool)) as use:
    check('the calling thread DOES have a recorder',
          getattr(population._local, 'use', None) is use,
          'population_scope is active here')
    _fit_predict(make_ctx(5, 2, spying_factory), X, y, rows, True)

check('fits really did run on worker threads', len(seen_threads) > 1,
      f'{len(seen_threads)} distinct threads: '
      f'{sorted(seen_threads)[:3]}{"..." if len(seen_threads) > 3 else ""}')
check('NO worker thread saw a recorder',
      all(r is None for r in recorder_in_worker),
      f'{sum(r is None for r in recorder_in_worker)} of '
      f'{len(recorder_in_worker)} model constructions had use=None')
check('the calling thread recorded nothing from the fits',
      not use.calls and not use.uncovered,
      f'calls={len(use.calls)} uncovered={len(use.uncovered)} '
      '-- fitting touches no population primitive')

# ---- B. the thread-local is genuinely per-thread ---------------------------
print()
print('B. a scope on one thread is invisible to another')
observed = {}


def peek():
    observed['value'] = getattr(population._local, 'use', None)


with population.base_index(dev.index), population.population_scope(
        np.ones(len(dev), dtype=bool)):
    th = threading.Thread(target=peek)
    th.start()
    th.join()
check('a sibling thread sees no recorder while one is open here',
      observed['value'] is None, 'threading.local is not inherited')

# ---- C. parallel == sequential, bit for bit --------------------------------
print()
print('C. parallel and sequential agree exactly')
i1, p1, pr1, c1 = _fit_predict(make_ctx(1, None), X, y, rows, True)
i5, p5, pr5, c5 = _fit_predict(make_ctx(5, 2), X, y, rows, True)
check('same row index', np.array_equal(i1, i5), f'{len(i1)} rows')
check('same predicted classes', np.array_equal(p1, p5), 'bit-identical')
check('same probabilities', np.allclose(pr1, pr5, equal_nan=True, rtol=0, atol=0),
      'bit-identical, atol=0')
check('same class order', np.array_equal(c1, c5), str(list(c1)))

# ---- D. plan 10.4 per-fold columns under parallel execution ----------------
print()
print('D. per-fold columns stay fold-specific when fits run concurrently')
# Five frames, each carrying a DIFFERENT informative column. A column that is
# merely constant within a fold would not do: XGBoost ignores a zero-variance
# feature, so swapping two such frames changes nothing and the contrast below
# would pass vacuously -- which is exactly what the first version of this test
# did, and why it is written this way now. Each fold instead gets a distinct
# permutation of a target-correlated vector, so the model demonstrably uses it.
codes_map = {c: i for i, c in enumerate(sorted(y.unique()))}
yc_vec = y.map(codes_map).to_numpy().astype('float64')
per_fold = []
for f in range(5):
    per_fold.append(X.assign(_pf=np.roll(yc_vec, f * 37)))
iA, pA, prA, _ = _fit_predict(make_ctx(1, None), X, y, rows, True, per_fold)
iB, pB, prB, _ = _fit_predict(make_ctx(5, 2), X, y, rows, True, per_fold)
check('per-fold frames: parallel == sequential',
      np.array_equal(pA, pB) and np.allclose(prA, prB, equal_nan=True,
                                             rtol=0, atol=0),
      'bit-identical with 10.4 columns in play')

# and prove the per-fold column is actually reaching the fit: swap two folds'
# frames and the result MUST change, or the test above proves nothing
swapped = list(per_fold)
swapped[0], swapped[1] = swapped[1], swapped[0]
iC, pC, prC, _ = _fit_predict(make_ctx(5, 2), X, y, rows, True, swapped)
check('swapping two folds'[:40] + ' frames DOES change the result',
      not np.allclose(prB, prC, equal_nan=True, rtol=0, atol=0),
      'so the per-fold column genuinely reaches the model -- '
      'the agreement above is not vacuous')

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
