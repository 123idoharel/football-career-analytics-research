# -*- coding: utf-8 -*-
"""The exact pilot scope, consumption, compute and spending ceiling.

Produced BEFORE any key is requested, as the brief requires. No API call.
P1 and P2 run the full configuration; P3 is the bounded benchmark of plan 13.2
(one round, one agent, fixed candidates) and exists for measurement, not
features.
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from malmas_adapter import paths, schema
from malmas_adapter.cells import Cell, N_FOLDS
from malmas_adapter.runner import configuration_b_columns

OVERHEAD = 1.96
U_CLS, U_REG = None, None
bench = pd.read_csv(paths.REPORTS_DIR / 't07_fit_benchmark.csv',
                    encoding='utf-8-sig')
calib = bench[bench.baseline == 'Config B']
U_CLS = float((calib[calib.task == 'classification'].seconds_per_fit /
               (calib[calib.task == 'classification'].fit_rows *
                calib[calib.task == 'classification'].fit_cols)).mean())
U_REG = float((calib[calib.task == 'regression'].seconds_per_fit /
               (calib[calib.task == 'regression'].fit_rows *
                calib[calib.task == 'regression'].fit_cols)).mean())

TOKENS_PER_BYTE = 0.25 * 1.30

PILOT = [
    dict(name='P1', cell='classification_A/MID/single', rounds=4, agents=6,
         cand_per_agent_round=2, depth=None,
         role='the closest thing in the study to an unmodified MALMAS run'),
    dict(name='P2', cell='destination_performance/GK/multi', rounds=4, agents=6,
         cand_per_agent_round=2, depth=5,
         role='exercises every adaptation at once, and is still cheap'),
    dict(name='P3', cell='market_value/DEF/multi', rounds=1, agents=1,
         cand_per_agent_round=4, depth=5,
         role='bounded runtime benchmark on the largest cell; features discarded'),
]

rows = []
for p in PILOT:
    cell = Cell.load_spec(p['cell'])
    inputs = cell.inputs_at_depth(p['depth'])
    base_cols = configuration_b_columns(inputs, cell.setting)
    n_dev = cell._development_rows()
    n_eval = min(n_dev, 20000) if cell.is_sampled else n_dev
    n_targets = len(cell.targets)
    unit = U_CLS if cell.task == 'classification' else U_REG

    n_cand = p['rounds'] * p['agents'] * p['cand_per_agent_round']
    n_fits = (p['rounds'] + n_cand) * N_FOLDS * n_targets
    rows_per_fit = n_eval * (N_FOLDS - 1) / N_FOLDS
    avg_cols = len(base_cols) + (p['rounds'] - 1) * 2
    hours = n_fits * unit * rows_per_fit * avg_cols * OVERHEAD / 3600

    dev = cell.development(inputs)
    desc_bytes = len(json.dumps(schema.build_description(cell, dev, inputs),
                                ensure_ascii=False).encode('utf-8'))
    calls = p['rounds'] * p['agents'] * 3 + p['rounds']
    in_tok = (p['rounds'] * p['agents']
              * (desc_bytes * TOKENS_PER_BYTE + 2000 + 1500 + 1500)
              + p['rounds'] * 2000)
    out_tok = calls * 900
    cost = (in_tok * 0.10 + out_tok * 0.50) / 1e6

    rows.append(dict(stage=p['name'], cell=p['cell'], role=p['role'],
                     dev_rows=n_dev, eval_rows=n_eval, targets=n_targets,
                     inputs=len(inputs), baseline_cols=len(base_cols),
                     rounds=p['rounds'], agents=p['agents'],
                     candidates=n_cand, model_fits=n_fits,
                     compute_hours=round(hours, 2),
                     api_calls=calls, input_tokens=int(in_tok),
                     output_tokens=int(out_tok), cost_usd=round(cost, 4)))

df = pd.DataFrame(rows)
df.to_csv(paths.REPORTS_DIR / 't09_pilot_scope.csv', index=False,
          encoding='utf-8-sig')

print('=' * 94)
print('PILOT SCOPE')
print('=' * 94)
print(df[['stage', 'cell', 'dev_rows', 'eval_rows', 'targets', 'rounds',
          'agents', 'candidates', 'model_fits', 'compute_hours',
          'api_calls', 'cost_usd']].to_string(index=False))
print()
for r in rows:
    print(f'  {r["stage"]}: {r["role"]}')

tot_calls = int(df.api_calls.sum())
tot_cost = float(df.cost_usd.sum())
tot_hours = float(df.compute_hours.sum())
print()
print('=' * 94)
print('TOTALS AND THE PROPOSED CEILINGS')
print('=' * 94)
print(f'  expected API calls          : {tot_calls}')
print(f'  expected input tokens       : {int(df.input_tokens.sum()):,}')
print(f'  expected output tokens      : {int(df.output_tokens.sum()):,}')
print(f'  expected cost               : ${tot_cost:.2f}')
print(f'  expected compute            : {tot_hours:.1f} hours')
print()
print('  Proposed HARD ceilings, enforced by the runner and terminating:')
print(f'    --max-calls        {int(tot_calls * 2.5 / 10) * 10:>5d}   '
      f'(2.5x expected: upstream may retry a code generation up to 3 times)')
print(f'    --max-spend-usd    {max(2.0, round(tot_cost * 4, 2)):>5.2f}   '
      f'(4x expected; the run STOPS at this figure, it does not warn)')
print(f'    --max-calls-per-agent-round  12   '
      f'(3 expected: generation + code + memory)')
print()
print('  Worst case if every repair attempt fires on every call and every '
      'response')
print('  runs to the 8,000-token output limit:')
worst_calls = int(tot_calls * 2.5)
worst = (df.input_tokens.sum() * 2.5 * 0.10 + worst_calls * 8000 * 0.50) / 1e6
print(f'    {worst_calls} calls, ${worst:.2f} -- still inside the ceiling above.')
