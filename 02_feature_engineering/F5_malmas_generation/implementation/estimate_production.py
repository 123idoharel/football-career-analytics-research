"""Project the 32 production runs from the MEASURED pilot, not from assumptions.

Three runs give three points, so the evaluation-time model below is an EXACT
fit to three observations: it has no residual and therefore no internal
estimate of its own error. The ranges quoted are judgement, stated as such.
"""
from __future__ import annotations

import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from malmas_adapter.cells import (Cell, OBJECTIVES, POSITIONS,   # noqa: E402
                                  SETTINGS)

# --- measured, from the three completed pilot runs -------------------------
# evaluation seconds per candidate = A + B*rows + C*targets
A, B, C = 3.554, 5.566e-4, 1.308
# (553,1)->5.17  (3461,6)->13.33  (9992,3)->13.04 s/candidate
#
# P3's row count is 9,992, NOT 13,194. `_sample_strata` composes its strata
# from whatever columns the frame carries: the run's frame is
# `development(needed)` with 446 columns -> 7 strata -> 9,992 rows, within
# 0.1% of the 10,000 target. Calling the sampler on the full 894-column frame
# gives 4,595 strata, and the per-stratum minimum then inflates the draw to
# 13,194. An earlier fit of this model used that second number.

#: candidates evaluated in a 3-round, 6-agent, cap-10 run: P2 135, P3 150
CAND_LO, CAND_MID, CAND_HI = 125, 145, 165
#: billed calls in a 3-round run: P2 51, P3 80
CALLS_LO, CALLS_MID, CALLS_HI = 50, 66, 82
#: $/call against permitted-input count: P2 189 -> $0.00237, P3 442 -> $0.00323
COST_BASE, COST_PER_INPUT = 0.001726, 3.403e-6
SAMPLE_TARGET = 10_000


def per_cell(cell: Cell) -> dict:
    dev = cell.development()
    n_dev = len(dev)
    if cell.is_sampled_at(SAMPLE_TARGET):
        mask, _ = cell.evaluation_sample(dev, SAMPLE_TARGET)
        n_eval = int(mask.sum())
    else:
        n_eval = n_dev
    n_tgt = len(cell.targets)
    n_in = len(cell.predictive_inputs)
    s_per = A + B * n_eval + C * n_tgt
    cost_call = COST_BASE + COST_PER_INPUT * n_in
    return {
        'key': cell.key, 'objective': cell.objective,
        'position': cell.position, 'setting': cell.setting,
        'dev_rows': n_dev, 'eval_rows': n_eval, 'sampled': n_eval < n_dev,
        'targets': n_tgt, 'inputs': n_in,
        'eval_s_lo': s_per * CAND_LO, 'eval_s': s_per * CAND_MID,
        'eval_s_hi': s_per * CAND_HI,
        'cost_lo': cost_call * CALLS_LO, 'cost': cost_call * CALLS_MID,
        'cost_hi': cost_call * CALLS_HI,
        'calls': CALLS_MID, 'candidates': CAND_MID,
    }


def main() -> int:
    rows = []
    for o, p, s in itertools.product(OBJECTIVES, POSITIONS, SETTINGS):
        try:
            rows.append(per_cell(Cell.load_spec(f'{o}/{p}/{s}')))
        except Exception as exc:                               # noqa: BLE001
            print(f'  {o}/{p}/{s}: {type(exc).__name__}: {exc}')
    # API wall time: measured 12.3-20.1 min per 3-round run, ~0.25 min/call
    API_MIN_PER_CALL = 16.2 / 66
    print('=' * 92)
    print('PER-CELL PROJECTION  (3 rounds, 6 agents, cap 10, 200 trees, '
          '5 folds, low effort)')
    print('=' * 92)
    print(f'  {"cell":42s} {"dev":>7s} {"eval":>7s} {"tgt":>3s} '
          f'{"eval_min":>9s} {"api_min":>8s} {"total_min":>9s} {"$":>7s}')
    for r in sorted(rows, key=lambda z: -z['eval_s']):
        api = API_MIN_PER_CALL * r['calls']
        tot = r['eval_s'] / 60 + api
        print(f'  {r["key"]:42s} {r["dev_rows"]:7,d} {r["eval_rows"]:7,d} '
              f'{r["targets"]:3d} {r["eval_s"]/60:9.1f} {api:8.1f} '
              f'{tot:9.1f} {r["cost"]:7.4f}'
              + ('  sampled' if r['sampled'] else ''))
    print()
    print('=' * 92)
    print('BY OBJECTIVE')
    print('=' * 92)
    for obj in OBJECTIVES:
        g = [r for r in rows if r['objective'] == obj]
        eh = sum(r['eval_s'] for r in g) / 3600
        ah = API_MIN_PER_CALL * sum(r['calls'] for r in g) / 60
        print(f'  {obj:26s} {len(g):2d} cells  eval {eh:5.1f} h  api {ah:4.1f} h'
              f'  total {eh+ah:5.1f} h  ${sum(r["cost"] for r in g):6.3f}'
              f'  [{sum(r["cost_lo"] for r in g):.3f}-'
              f'{sum(r["cost_hi"] for r in g):.3f}]')
    print()
    for setting in SETTINGS:
        g = [r for r in rows if r['setting'] == setting]
        eh = sum(r['eval_s'] for r in g) / 3600
        print(f'  {setting:26s} {len(g):2d} cells  eval {eh:5.1f} h  '
              f'${sum(r["cost"] for r in g):6.3f}')
    print()
    print('=' * 92)
    print('TOTAL FOR ALL 32 RUNS')
    print('=' * 92)
    eh = sum(r['eval_s'] for r in rows) / 3600
    el = sum(r['eval_s_lo'] for r in rows) / 3600
    ehi = sum(r['eval_s_hi'] for r in rows) / 3600
    ah = API_MIN_PER_CALL * sum(r['calls'] for r in rows) / 60
    print(f'  candidates evaluated : {sum(r["candidates"] for r in rows):,}'
          f'   ({CAND_LO*len(rows):,}-{CAND_HI*len(rows):,})')
    print(f'  billed LLM calls     : {sum(r["calls"] for r in rows):,}'
          f'   ({CALLS_LO*len(rows):,}-{CALLS_HI*len(rows):,})')
    print(f'  model fits           : '
          f'{sum(r["candidates"]*r["targets"]*5 for r in rows):,}  '
          f'(candidates x targets x 5 folds)')
    print(f'  evaluation time      : {eh:5.1f} h   ({el:.1f}-{ehi:.1f} h)')
    print(f'  API wall time        : {ah:5.1f} h')
    print(f'  TOTAL WALL           : {eh+ah:5.1f} h   '
          f'({el+ah*CALLS_LO/CALLS_MID:.1f}-{ehi+ah*CALLS_HI/CALLS_MID:.1f} h)')
    print(f'  API SPEND            : ${sum(r["cost"] for r in rows):6.3f}   '
          f'(${sum(r["cost_lo"] for r in rows):.3f}-'
          f'${sum(r["cost_hi"] for r in rows):.3f})')
    print()
    print(f'  pilot actual, for comparison: 658 candidates, 209 calls, '
          f'$0.5833, 2.41 h over 3 runs')
    return 0


if __name__ == '__main__':
    sys.exit(main())
