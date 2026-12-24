"""analyse_pilot.py itself -- the reporting defects the pilot exposed.

An analysis script is as capable of being wrong as the thing it analyses, and
its errors are worse, because they are the numbers a decision gets made on.
Three of the four defects here produced a confident, wrong sentence in a
report; the fourth stopped the script.
"""
from __future__ import annotations

import io
import json
import runpy
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent
sys.path.insert(0, str(IMPL))
RUNS = IMPL.parent / 'runs'

ok = fail = 0


def check(label, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'  [ok ] {label}' + (f'   {detail}' if detail else ''))
    else:
        fail += 1
        print(f'  [FAIL] {label}' + (f'   {detail}' if detail else ''))


mod = runpy.run_path(str(IMPL / 'analyse_pilot.py'), run_name='_t19')

print('A. the crash: grp.transform is the DataFrame METHOD, not the column')
src = io.open(IMPL / 'analyse_pilot.py', encoding='utf-8').read()
check('grp.transform is never read as an attribute',
      'grp.transform' not in src,
      'it resolves to DataFrame.transform and .dropna() on it raises')
check('the transform COLUMN is read by subscript',
      'grp["transform"]' in src or "grp['transform']" in src)
_df = pd.DataFrame({'agent': ['a', 'a', 'b'],
                    'transform': ['x', None, 'y'],
                    'base_columns': ['c1,c2', 'c1', '']})
for _a, _g in _df.groupby('agent'):      # the exact failing expression
    sorted(set(_g['transform'].dropna().astype(str)))
check('the fixed expression runs on a frame with a transform column', True,
      'reproduced the original call shape')

print()
print('B. min_slots_required is a GATE; depth comes from columns_read')
depth = mod['_depth_by_setting']
d = depth(pd.DataFrame({
    'setting': ['single', 'single', 'multi', 'multi', 'multi'],
    'columns_read': ['Goals per 90,Assists', 'Minutes',
                     'Goals per 90_s1,Goals per 90_s5',
                     'Minutes_s1', 'x_s2,y_s3']}))
check('single- and multi-season cells are reported apart',
      set(d) == {'single', 'multi'}, f'{sorted(d)}')
check('a single-season cell reads no slot at all',
      d['single'] == {0: 2}, f'{d["single"]}')
check('depth is the DEEPEST slot read, not the count',
      d['multi'] == {5: 1, 1: 1, 3: 1}, f'{d["multi"]}')
check('_s10 is not mistaken for _s1',
      depth(pd.DataFrame({'setting': ['multi'],
                          'columns_read': ['metric_s10']}))['multi'] == {0: 1},
      'the slot pattern is anchored')
check('the source says min_slots_required is the gate, not depth',
      'the M8 GATE, not a depth measure' in src)
check('and the script no longer prints it as the depth distribution',
      'min_slots_required distribution' not in src)

print()
print('C. the acceptance chain reproduces the real runs exactly')
chain = mod['acceptance_chain']
check('the persistence limit is 4, not persist_top\'s dead default of 5',
      mod['PERSIST_TOP_K'] == 4,
      'config.long_memory_feature_num is what runner.py passes')
EXPECT = {'p1d/cA_MID_s': (373, 214, 81), 'p2d/dp_GK_m': (137, 22, 22),
          'p3d/mv_DEF_m': (152, 101, 66)}
for rel, (gen, pos, per) in EXPECT.items():
    d = RUNS / rel
    if not d.is_dir():
        check(f'{rel}: present', False, 'run directory missing')
        continue
    cands = [json.loads(l) for l in
             io.open(d / 'logs' / 'candidates.jsonl', encoding='utf-8')
             if l.strip()]
    events = [json.loads(l) for l in
              io.open(d / 'logs' / 'events.jsonl', encoding='utf-8')
              if l.strip()]
    a = chain(cands, events)
    tag = rel.split('/')[0]
    check(f'{tag}: generated {gen}', a['generated'] == gen, f'{a["generated"]}')
    check(f'{tag}: positive gain {pos}', a['positive_gain'] == pos,
          f'{a["positive_gain"]}')
    check(f'{tag}: the chain REPRODUCES what the run recorded',
          a['persisted_simulated'] == a['persisted_recorded'] == per,
          f'simulated {a["persisted_simulated"]}, recorded '
          f'{a["persisted_recorded"]}, expected {per}')
    check(f'{tag}: the gap is fully attributed',
          a['positive_gain'] - a['cut_by_top_k']
          - a['cut_by_name_collision'] == a['persisted_simulated'],
          f'{a["positive_gain"]} - {a["cut_by_top_k"]} top-4 - '
          f'{a["cut_by_name_collision"]} name = {a["persisted_simulated"]}')

print()
print('D. positive gain is not persistence, and neither is distinctness')
a = chain([{'feature': f'f{i}', 'agent_scope': 'ag:r0', 'round': 0,
            'gain': 1.0 / (i + 1), 'rejected': False} for i in range(9)], [])
check('nine positive candidates from one agent-round persist four',
      a['persisted_simulated'] == 4 and a['cut_by_top_k'] == 5,
      f'persisted {a["persisted_simulated"]}, cut {a["cut_by_top_k"]}')
a2 = chain([{'feature': 'same', 'agent_scope': 'a1:r0', 'round': 0,
             'gain': 0.5, 'rejected': False},
            {'feature': 'same', 'agent_scope': 'a2:r0', 'round': 0,
             'gain': 0.4, 'rejected': False}], [])
check('a repeated NAME across agents is counted as a collision, not a drop',
      a2['cut_by_name_collision'] == 1 and a2['persisted_simulated'] == 1,
      'the second is recorded as skipped rather than vanishing')
a3 = chain([{'feature': 'x', 'agent_scope': 'a:r0', 'round': 0,
             'gain': None, 'rejected': True, 'validity': 'reject_all_null'}],
           [])
check('a rejected candidate is evaluated but not valid',
      a3['evaluated'] == 1 and a3['valid'] == 0 and a3['positive_gain'] == 0)
a4 = chain([{'feature': 'x', 'agent_scope': 'a:r0', 'round': 0, 'gain': 0.1,
             'rejected': False}],
           [{'event': 'candidate_overflow', 'set_aside': 'p,q,r'}])
check('generated counts the cap set-asides that never reached evaluation',
      a4['generated'] == 4 and a4['evaluated'] == 1,
      f'{a4["generated"]} generated, {a4["evaluated"]} evaluated')

print()
print('E. P1 is represented as persisted-vs-recovered, not as one number')
check('the script separates the two claims',
      'ORIGINALLY PERSISTED versus SUBSEQUENTLY RECOVERED' in src)
check('it reads the recovery report keys that actually exist',
      'recovered_columns' in src and 'blocked_by_name_collision' in src,
      'n_recovered/n_blocked were never written')
rep = RUNS / 'p1d' / 'cA_MID_s' / 'recovered' / 'recovery_report.json'
if rep.exists():
    info = json.loads(rep.read_text(encoding='utf-8'))
    check('P1 recovered 85 columns against 81 persisted',
          info['recovered_columns'] == 85 and info['persisted_in_run'] == 81,
          'the recovered frame is the WIDER set: it also holds the 4 that a '
          'name collision blocked from persisting')
    check('every persisted P1 feature was reproducible',
          info['missing_persisted'] == [],
          f'missing: {info["missing_persisted"]}')

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
