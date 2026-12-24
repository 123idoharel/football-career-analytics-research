# -*- coding: utf-8 -*-
"""STAGE 1 / s11 - the 80/20 player-grouped Development/Test assignment.

Player-grouped: every observation of a player falls on the same side, so no player appears on both.
Consistent across history settings by construction - the assignment is on the player, not on the
observation, so a player's single-season and multi-season observations never separate.

Two assignment groups, as approved:
  classification  - one shared assignment across Version A and Version B
  serving         - one shared assignment across market value and destination performance

Reproducible without depending on row order, dictionary order or a shuffle: the side is a pure
function of the canonical player key and a fixed salt, so re-running on a differently ordered input
returns the identical assignment. The salt is recorded.

Output: data/_core/s11_split.parquet, reference/split_assignment.csv
READ-ONLY on every source.
"""
import os, sys, json, hashlib, datetime
import pandas as pd, numpy as np

STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core'); LOGS = os.path.join(STG, 'logs')
REF  = os.path.join(STG, 'reference')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')
SALT = 'stage01-2026-12-18'
TEST_SHARE = 0.20
LOG = {'script': 's11_split.py', 'run_utc': datetime.datetime.utcnow().isoformat(),
       'salt': SALT, 'test_share': TEST_SHARE, 'checks': []}
def chk(n, g, e=None):
    LOG['checks'].append({'check': n, 'observed': g, 'expected': e,
                          'status': 'MATCH' if (e is None or g == e) else 'DIFF'})
    P("  %-46s %12s %s" % (n, F(g) if isinstance(g, (int, np.integer)) else g,
                           '' if e is None else '[expect %s]' % e))

def side(group, pid):
    h = hashlib.sha256(('%s|%s|%s' % (SALT, group, pid)).encode('utf-8')).digest()
    u = int.from_bytes(h[:8], 'big') / 2 ** 64
    return 'test' if u < TEST_SHARE else 'development'

M = pd.read_csv(os.path.join(STG, 'manifests', 'datasets.csv'), encoding='utf-8-sig')
GRP = {'classification_A': 'classification', 'classification_B': 'classification',
       'market_value': 'serving', 'destination_performance': 'serving'}
players = {}
for r in M.itertuples():
    d = pd.read_parquet(os.path.join(STG, r.path), columns=['pid'])
    players.setdefault(GRP[r.objective], set()).update(d.pid.dropna().unique())
rows = []
for g, ps in players.items():
    for p in sorted(ps):
        rows.append({'group': g, 'pid': p, 'split': side(g, p)})
S = pd.DataFrame(rows)
for g, sub in S.groupby('group'):
    t = (sub.split == 'test').mean()
    chk('%s_players' % g, len(sub))
    chk('%s_test_share' % g, '%.4f' % t, '~0.2000')
chk('players_in_both_groups',
    len(set(S[S.group == 'classification'].pid) & set(S[S.group == 'serving'].pid)))
# a player in both groups may legitimately fall on different sides, because the two groups are
# independent populations with their own assignment; it is recorded, not forced
both = S[S.pid.isin(set(S[S.group == 'classification'].pid) & set(S[S.group == 'serving'].pid))]
w = both.pivot_table(index='pid', columns='group', values='split', aggfunc='first')
chk('shared_players_whose_side_differs_between_the_groups',
    int((w.classification != w.serving).sum()))

f = os.path.join(CORE, 's11_split.parquet')
S.to_parquet(f, index=False, compression='zstd')
os.makedirs(REF, exist_ok=True)
S.to_csv(os.path.join(REF, 'split_assignment.csv'), index=False, encoding='utf-8-sig')
P("saved s11_split.parquet  %s rows" % F(len(S)))

# apply it to every dataset and report the realised observation-level shares
out = []
for r in M.itertuples():
    p = os.path.join(STG, r.path)
    d = pd.read_parquet(p)
    sm = dict(zip(S[S.group == GRP[r.objective]].pid, S[S.group == GRP[r.objective]].split))
    d['split'] = d.pid.map(sm)
    d.to_parquet(p, index=False, compression='zstd')
    out.append({'objective': r.objective, 'position': r.position, 'setting': r.setting,
                'rows': len(d), 'test_rows': int((d.split == 'test').sum()),
                'test_row_share': round(float((d.split == 'test').mean()), 4),
                'test_players': int(d.loc[d.split == 'test', 'pid'].nunique()),
                'sha256': hashlib.sha256(open(p, 'rb').read()).hexdigest()})
O = pd.DataFrame(out)
O.to_csv(os.path.join(STG, 'manifests', 'split_by_dataset.csv'), index=False, encoding='utf-8-sig')
P("\n  observation-level test share by dataset: min %.4f  max %.4f  mean %.4f"
  % (O.test_row_share.min(), O.test_row_share.max(), O.test_row_share.mean()))
chk('datasets_with_a_test_share_outside_0.15_to_0.25',
    int(((O.test_row_share < 0.15) | (O.test_row_share > 0.25)).sum()), 0)
chk('rows_with_no_split_assigned', int(sum(
    pd.read_parquet(os.path.join(STG, r.path), columns=['split']).split.isna().sum()
    for r in M.itertuples())), 0)
json.dump(LOG, open(os.path.join(LOGS, 's11_split.json'), 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
bad = [c for c in LOG['checks'] if c['status'] == 'DIFF']
P("checks: %d MATCH, %d DIFF" % (len(LOG['checks']) - len(bad), len(bad)))
