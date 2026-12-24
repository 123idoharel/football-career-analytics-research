# -*- coding: utf-8 -*-
"""Measure the cost of one internal model fit, then project the 32 runs.

The evaluation cost of a MALMAS run is almost entirely model fits:

    fits = n_folds * (1 baseline per distinct baseline) + n_folds * n_candidates
    and every one of those is repeated per TARGET

so the projection needs one measured quantity -- seconds per fit as a function
of rows, columns and task -- and then arithmetic. No API call is made here.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd

from malmas_adapter import paths
from malmas_adapter.cells import Cell, cell_keys, N_FOLDS
from malmas_adapter.evaluation import OrdinalEncoding
from malmas_adapter.runner import configuration_b_columns
from malmas_adapter.adapter import import_upstream

N_ROUNDS = 4
N_AGENTS = 6
CANDIDATES_PER_AGENT_ROUND = 2        # upstream prompts ask for 1-2 per pair
MEASURE_CELLS = [
    'classification_A/MID/single',
    'destination_performance/GK/multi',
    'market_value/DEF/multi',
]

up = import_upstream()


def timed_fit(X: pd.DataFrame, y: pd.Series, task: str, repeats: int = 3):
    up['model_factory'].set_params(task=task, model_name='xgboost',
                                   n_estimators=500, learning_rate=0.02)
    best = float('inf')
    for _ in range(repeats):
        model = up['model_factory'].get_model()
        t0 = time.time()
        if task == 'classification':
            codes = {c: i for i, c in enumerate(sorted(pd.unique(y.dropna())))}
            model.fit(X, y.map(codes).to_numpy())
        else:
            model.fit(X, y.to_numpy())
        best = min(best, time.time() - t0)
    return best


print('=' * 78)
print('A. SECONDS PER INTERNAL MODEL FIT, measured on real cells')
print('=' * 78)
rows = []
for key in MEASURE_CELLS:
    cell = Cell.load_spec(key)
    depth = None if cell.setting == 'single' else 5
    inputs = cell.inputs_at_depth(depth)
    base_cols = configuration_b_columns(inputs, cell.setting)
    dev = cell.development(list(dict.fromkeys(inputs + ['pid'] + cell.targets)))
    enc = OrdinalEncoding().fit(dev[inputs])
    t = cell.targets[0]
    valid = dev[t].notna().to_numpy()
    # a fold's training part is (n_folds - 1)/n_folds of the scored rows
    for label, cols in (('Config B', base_cols), ('Config A', inputs)):
        n_scored = int(valid.sum())
        n_train = int(n_scored * (N_FOLDS - 1) / N_FOLDS)
        X = enc.transform(dev.loc[valid, cols]).iloc[:n_train]
        y = dev.loc[valid, t].iloc[:n_train]
        s = timed_fit(X, y, cell.task)
        rows.append(dict(cell=key, baseline=label, task=cell.task,
                         fit_rows=n_train, fit_cols=len(cols),
                         seconds_per_fit=round(s, 3)))
        print(f'  {key:34s} {label}  rows={n_train:6d} cols={len(cols):4d} '
              f'-> {s:6.2f}s per fit')

bench = pd.DataFrame(rows)
bench.to_csv(paths.REPORTS_DIR / 't07_fit_benchmark.csv', index=False,
             encoding='utf-8-sig')

# a simple cost model: seconds ~ a * rows * cols (fit cost is roughly linear in
# both for hist-based boosting at fixed tree count), calibrated on Config B
calib = bench[bench.baseline == 'Config B']
k_cls = calib[calib.task == 'classification']
k_reg = calib[calib.task == 'regression']


def unit(df):
    if df.empty:
        return None
    return float((df.seconds_per_fit / (df.fit_rows * df.fit_cols)).mean())


U_CLS, U_REG = unit(k_cls), unit(k_reg)
U_A_CLS, U_A_REG = unit(bench[(bench.baseline == 'Config A')
                              & (bench.task == 'classification')]),     unit(bench[(bench.baseline == 'Config A') & (bench.task == 'regression')])
print()
print(f'  calibrated unit cost: classification {U_CLS:.3e} s per row-column, '
      f'regression {U_REG:.3e}')

# Configuration A versus B, measured rather than argued
ab = bench.pivot_table(index='cell', columns='baseline',
                       values='seconds_per_fit')
ab['A_over_B'] = (ab['Config A'] / ab['Config B']).round(2)
print()
print('  Configuration A versus B, seconds per fit:')
print(ab.to_string())
ab.to_csv(paths.REPORTS_DIR / 't07_config_ab_cost.csv', encoding='utf-8-sig')

#: The benchmark above times ONE isolated fit, best of three. A real run also
#: pays for encoding, frame concatenation, prediction and the surrounding loop.
#: Calibrated against the observed end-to-end offline run on
#: classification_A/MID/single: 415.8 s wall for 130 model fits = 3.20 s per
#: fit, against 1.63 s predicted -- so the loop costs about twice the fit.
OVERHEAD = 1.96
print()
print(f'  end-to-end overhead factor applied to every projection: {OVERHEAD}x'
      '  (measured on the offline run, not assumed)')

print()
print('=' * 78)
print('B. PROJECTION FOR ALL 32 RUNS')
print(f'   {N_ROUNDS} rounds x {N_AGENTS} agents x {CANDIDATES_PER_AGENT_ROUND} '
      f'candidates, {N_FOLDS} folds, Configuration B')
print('=' * 78)
proj = []
for key in cell_keys():
    cell = Cell.load_spec(key)
    depth = None if cell.setting == 'single' else 5
    inputs = cell.inputs_at_depth(depth)
    base_cols = configuration_b_columns(inputs, cell.setting)
    n_dev = cell._development_rows()
    n_eval = min(n_dev, 20000) if cell.is_sampled else n_dev
    n_targets = len(cell.targets)
    unit_cost = U_CLS if cell.task == 'classification' else U_REG

    n_cand = N_ROUNDS * N_AGENTS * CANDIDATES_PER_AGENT_ROUND
    # baselines: one per round (persist_top changes the baseline each round)
    n_baselines = N_ROUNDS
    # the baseline grows by up to long_memory_feature_num * agents each round
    avg_cols = len(base_cols) + (N_ROUNDS - 1) * 2
    n_fits = (n_baselines + n_cand) * N_FOLDS * n_targets
    rows_per_fit = n_eval * (N_FOLDS - 1) / N_FOLDS
    seconds = n_fits * unit_cost * rows_per_fit * avg_cols * OVERHEAD

    proj.append(dict(cell=key, task=cell.task, dev_rows=n_dev,
                     eval_rows=n_eval, targets=n_targets,
                     baseline_cols=len(base_cols), candidates=n_cand,
                     model_fits=n_fits, hours=round(seconds / 3600, 2)))

pdf = pd.DataFrame(proj).sort_values('hours', ascending=False)
pdf.to_csv(paths.REPORTS_DIR / 't07_runtime_projection.csv', index=False,
           encoding='utf-8-sig')
print(pdf.head(12).to_string(index=False))
print()
print(f'  TOTAL model fits over 32 runs : {int(pdf.model_fits.sum()):,}')
print(f'  TOTAL projected compute       : {pdf.hours.sum():.1f} hours '
      f'({pdf.hours.sum()/24:.1f} days, single machine, sequential)')
a_over_b = float((bench.pivot_table(index='cell', columns='baseline',
                                    values='seconds_per_fit')
                  .pipe(lambda d: d['Config A'] / d['Config B'])).max())
print(f'  the same 32 runs under Configuration A would cost roughly '
      f'{pdf.hours.sum() * a_over_b:.0f} hours at the worst measured ratio '
      f'({a_over_b:.1f}x)')
print(f'  the 3 pilot cells             : '
      f"{pdf[pdf.cell.isin(MEASURE_CELLS)].hours.sum():.2f} hours")

print()
print('=' * 78)
print('C. API CONSUMPTION AND COST')
print('=' * 78)
from malmas_adapter import schema
TOKENS_PER_BYTE = 0.25 * 1.30          # ~4 bytes per token, +30% new tokenizer
api = []
for key in cell_keys():
    cell = Cell.load_spec(key)
    depth = None if cell.setting == 'single' else 5
    inputs = cell.inputs_at_depth(depth)
    dev = cell.development(inputs)
    desc = schema.build_description(cell, dev, inputs)
    desc_bytes = len(json.dumps(desc, ensure_ascii=False).encode('utf-8'))
    # per agent-round: 1 generation (schema + task + memory) + 1 code + 1 memory
    gen_in = desc_bytes * TOKENS_PER_BYTE + 2000
    code_in = 1500
    mem_in = 1500
    calls = N_ROUNDS * N_AGENTS * 3 + N_ROUNDS      # + the global summary
    in_tok = N_ROUNDS * N_AGENTS * (gen_in + code_in + mem_in) + N_ROUNDS * 2000
    out_tok = calls * 900
    cost = (in_tok * 0.10 + out_tok * 0.50) / 1e6
    api.append(dict(cell=key, schema_bytes=desc_bytes, calls=calls,
                    input_tokens=int(in_tok), output_tokens=int(out_tok),
                    cost_usd=round(cost, 4)))
adf = pd.DataFrame(api).sort_values('cost_usd', ascending=False)
adf.to_csv(paths.REPORTS_DIR / 't07_api_projection.csv', index=False,
           encoding='utf-8-sig')
print(adf.head(6).to_string(index=False))
print()
print(f'  calls over 32 runs   : {int(adf.calls.sum()):,}')
print(f'  input tokens         : {int(adf.input_tokens.sum()):,}')
print(f'  output tokens        : {int(adf.output_tokens.sum()):,}')
print(f'  TOTAL cost over 32   : ${adf.cost_usd.sum():.2f}  '
      f'(no prompt caching)')
print(f'  the 3 pilot cells    : ${adf[adf.cell.isin(MEASURE_CELLS)].cost_usd.sum():.4f}')
print()
print(f'reports written to {paths.REPORTS_DIR}')
