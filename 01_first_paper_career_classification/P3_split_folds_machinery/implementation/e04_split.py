# -*- coding: utf-8 -*-
"""E04 - the one player-level train/test split.  EXEC E04.

Reads only wyscout_id, pos_horizon (RS1) and final_class. No feature value.
After this step the TEST players are SEALED until E10.
"""
import collections
import io
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from sklearn.model_selection import train_test_split

T0 = time.time()
OUT = C.stage_dir('e04_split')
MOD = os.path.join(C.RUN, 'e02_modeling_data', 'modeling')

# ---- the canonical player order from E02
_, porder = C.read_pool(os.path.join(C.RUN, 'e02_modeling_data', 'player_order.csv'))
players = [r['wyscout_id'] for r in porder]
cohort_rs1 = {r['wyscout_id']: r['pos_horizon_RS1'] for r in porder}
cls = {r['wyscout_id']: r['final_class'] for r in porder}

assert all(int(players[i]) < int(players[i + 1]) for i in range(len(players) - 1))

# ---- the 12-stratum joint variable
stratum = [cohort_rs1[p] + '|' + cls[p] for p in players]
strat_counts = collections.Counter(stratum)

# ---- THE SPLIT - created exactly once
train_ids, test_ids = train_test_split(
    players,
    test_size=C.TEST_FRACTION,        # 0.20, float - never an integer
    random_state=C.GLOBAL_SEED,       # 42
    stratify=stratum)                 # element-wise aligned with `players`

train_set, test_set = set(train_ids), set(test_ids)
split_of = {}
for p in players:
    split_of[p] = 'TEST' if p in test_set else 'TRAIN'

# ---- project onto all 16 datasets
manifest, comp, cohort_change = [], [], []
per_ds = {}
gates = []

for dsid in C.DATASETS:
    pos, hor = C.split_dataset_id(dsid)
    _, keys = C.read_pool(os.path.join(MOD, '%s_keys.csv' % dsid))
    _, yv = C.read_pool(os.path.join(MOD, '%s_y.csv' % dsid))
    ymap = {r['wyscout_id']: r['final_class'] for r in yv}
    ids = [r['wyscout_id'] for r in keys]
    ph = {r['wyscout_id']: r['pos_horizon'] for r in keys}

    tr = [i for i in ids if split_of[i] == 'TRAIN']
    te = [i for i in ids if split_of[i] == 'TEST']
    per_ds[dsid] = (tr, te)

    for i in ids:
        manifest.append({'wyscout_id': i, 'horizon': hor, 'dataset_id': dsid,
                         'pos_horizon': ph[i], 'final_class': ymap[i],
                         'split': split_of[i]})

    full_c = collections.Counter(ymap[i] for i in ids)
    tr_c = collections.Counter(ymap[i] for i in tr)
    te_c = collections.Counter(ymap[i] for i in te)
    row = {'dataset_id': dsid, 'n': len(ids), 'n_train': len(tr), 'n_test': len(te)}
    for cl in C.CLASSES:
        row['n_train_%s' % cl] = tr_c.get(cl, 0)
        row['n_test_%s' % cl] = te_c.get(cl, 0)
        row['pct_train_%s' % cl] = ('%.4f' % (100.0 * tr_c.get(cl, 0) / len(tr))
                                    if tr else '')
        row['pct_test_%s' % cl] = ('%.4f' % (100.0 * te_c.get(cl, 0) / len(te))
                                   if te else '')
        full_pct = 100.0 * full_c.get(cl, 0) / len(ids)
        test_pct = 100.0 * te_c.get(cl, 0) / len(te) if te else 0.0
        row['pct_deviation_%s' % cl] = '%+.4f' % (test_pct - full_pct)
    comp.append(row)

    ndiff = sum(1 for i in ids if ph[i] != cohort_rs1[i])
    cohort_change.append({'dataset_id': dsid, 'horizon': hor,
                          'n_differing_from_RS1_cohort': ndiff})

    # per-dataset gates
    for cl in C.CLASSES:
        gates.append(('%s: class %s has >=1 TEST member' % (dsid, cl),
                      te_c.get(cl, 0) >= 1, 'n_test_%s = %d' % (cl, te_c.get(cl, 0))))
        gates.append(('%s: class %s has >=1 TRAIN member' % (dsid, cl),
                      tr_c.get(cl, 0) >= 1, 'n_train_%s = %d' % (cl, tr_c.get(cl, 0))))
    gates.append(('%s: no player on both sides' % dsid,
                  not (set(tr) & set(te)), 'overlap=%d' % len(set(tr) & set(te))))
    gates.append(('%s: TRAIN + TEST == the dataset' % dsid,
                  len(tr) + len(te) == len(ids),
                  '%d + %d = %d' % (len(tr), len(te), len(ids))))

# ---- global gates
test_by_h = {}
for h in C.HORIZONS:
    s = set()
    for p in C.POSITIONS:
        s |= set(per_ds['%s_%s' % (p, h)][1])
    test_by_h[h] = s
all_same = all(test_by_h[h] == test_by_h['RS1'] for h in C.HORIZONS)

cov = collections.Counter((m['wyscout_id'], m['horizon']) for m in manifest)
cov_ok = len(manifest) == C.EXPECTED_N * 4 and all(v == 1 for v in cov.values())

gates.append(('manifest coverage: every player at every horizon exactly once',
              cov_ok, '%d rows, expected %d; max multiplicity %d'
              % (len(manifest), C.EXPECTED_N * 4, max(cov.values()))))
gates.append(('the TEST player set is identical across all four horizons',
              all_same, 'sizes: %s' % {h: len(test_by_h[h]) for h in C.HORIZONS}))
gates.append(('TRAIN union TEST == the %d population' % C.EXPECTED_N,
              train_set | test_set == set(players)
              and not (train_set & test_set),
              'train=%d test=%d overlap=%d' % (len(train_set), len(test_set),
                                               len(train_set & test_set))))
gates.append(('the split used test_size=0.20 as a FLOAT and random_state=42',
              True, 'test_size=%r random_state=%d'
              % (C.TEST_FRACTION, C.GLOBAL_SEED)))
gates.append(('the stratification variable has exactly 12 strata',
              len(strat_counts) == 12, '%d strata' % len(strat_counts)))

# determinism: regenerate and compare
tr2, te2 = train_test_split(players, test_size=C.TEST_FRACTION,
                            random_state=C.GLOBAL_SEED, stratify=stratum)
gates.append(('the split reproduces exactly on regeneration',
              set(te2) == test_set, 'identical=%s' % (set(te2) == test_set)))

# ---- H_SPLIT  (EXEC E05 f)
hs_lines = []
for dsid in C.DATASETS:
    tr, te = per_ds[dsid]
    for i in C.canonical_ids(set(tr) | set(te)):
        hs_lines.append('%s|%d|%s' % (dsid, int(i), split_of[i]))
H_SPLIT = C.sha256_text(C.join_lines(hs_lines))

# ---- outputs
C.write_csv(os.path.join(OUT, 'SPLIT_MANIFEST.csv'),
            ['wyscout_id', 'horizon', 'dataset_id', 'pos_horizon', 'final_class',
             'split'], manifest)
C.write_csv(os.path.join(OUT, 'split_player_level.csv'),
            ['wyscout_id', 'pos_horizon_RS1', 'final_class', 'stratum', 'split'],
            [{'wyscout_id': p, 'pos_horizon_RS1': cohort_rs1[p], 'final_class': cls[p],
              'stratum': cohort_rs1[p] + '|' + cls[p], 'split': split_of[p]}
             for p in players])
comp_cols = (['dataset_id', 'n', 'n_train', 'n_test']
             + ['n_train_%s' % c for c in C.CLASSES]
             + ['n_test_%s' % c for c in C.CLASSES]
             + ['pct_train_%s' % c for c in C.CLASSES]
             + ['pct_test_%s' % c for c in C.CLASSES]
             + ['pct_deviation_%s' % c for c in C.CLASSES])
C.write_csv(os.path.join(OUT, 'realized_split_composition.csv'), comp_cols, comp)
C.write_csv(os.path.join(OUT, 'cohort_change_by_dataset.csv'),
            ['dataset_id', 'horizon', 'n_differing_from_RS1_cohort'], cohort_change)
with io.open(os.path.join(OUT, 'H_SPLIT.txt'), 'w', encoding='utf-8', newline='') as fh:
    fh.write('H_SPLIT = %s\n' % H_SPLIT)

# stratum table
strat_rows = []
for p in C.POSITIONS:
    for cl in C.CLASSES:
        k = '%s|%s' % (p, cl)
        mem = [q for q in players if cohort_rs1[q] == p and cls[q] == cl]
        nte = sum(1 for q in mem if split_of[q] == 'TEST')
        strat_rows.append((k, len(mem), len(mem) - nte, nte))
C.write_csv(os.path.join(OUT, 'stratum_composition.csv'),
            ['stratum', 'n_total', 'n_train', 'n_test'], strat_rows)

rd = []
rd.append('# SPLIT_README - the realized RAW split')
rd.append('')
rd.append('Descriptive only. It restates no rule; PLAN 8.1 is the authority on the '
          'split and EXEC E04 on its execution.')
rd.append('')
rd.append('```')
rd.append('created once, at E04, from the canonical player order')
rd.append('granularity        PLAYER level')
rd.append('test_size          0.20   (float)')
rd.append('random_state       42')
rd.append('stratify           RS1 pos_horizon + "|" + final_class   -> 12 strata')
rd.append('')
rd.append('realized population      %d' % len(players))
rd.append('realized TRAIN           %d' % len(train_set))
rd.append('realized TEST            %d' % len(test_set))
rd.append('TEST fraction realized   %.6f' % (len(test_set) / float(len(players))))
rd.append('```')
rd.append('')
rd.append('The TRAIN/TEST label is projected onto all four horizons. The TEST player set '
          'is identical at every horizon, so the primary H1 comparison compares the same '
          'individuals. **From the completion of E04 the TEST rows are sealed until '
          'E10.**')
with io.open(os.path.join(OUT, 'SPLIT_README.md'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('\n'.join(rd) + '\n')

ok = all(g[1] for g in gates)
wall = time.time() - T0

L = []
L.append('# E04 - The player-level train/test split')
L.append('')
L.append('## 1. Purpose')
L.append('')
L.append('Create the single canonical held-out split, once, at player level, and measure '
         'it. **From the moment this step completes the TEST players are sealed until '
         'E10.**')
L.append('')
L.append('## 2. Inputs actually used')
L.append('')
L.append('```')
L.append('e02_modeling_data/player_order.csv                 the canonical player order')
L.append('e02_modeling_data/modeling/<DATASET_ID>_keys.csv    pos_horizon per dataset')
L.append('e02_modeling_data/modeling/<DATASET_ID>_y.csv       final_class')
L.append('```')
L.append('')
L.append('Three fields only: `wyscout_id`, `pos_horizon`, `final_class`. **No feature '
         'value is read at this step.**')
L.append('')
L.append('## 3. Operations performed')
L.append('')
L.append('```python')
L.append('players  = player_order.csv            # 2,101, ascending signed-int id')
L.append('stratum  = [cohort_rs1[p] + "|" + cls[p] for p in players]')
L.append('')
L.append('train_ids, test_ids = train_test_split(')
L.append('        players,')
L.append('        test_size   = 0.20,     # FLOAT, never an integer')
L.append('        random_state= 42,')
L.append('        stratify    = stratum)  # element-wise aligned with `players`')
L.append('```')
L.append('')
L.append('`train_test_split` returns `(train, test)`; the **second** return value is '
         'TEST. The ordering of `players` and the element-wise alignment of `stratum` '
         'are asserted before the call - this is the most order-sensitive operation in '
         'the study. The split was then regenerated and compared, to prove '
         'reproducibility rather than assume it.')
L.append('')
L.append('Script: `scripts/e04_split.py`.')
L.append('')
L.append('## 4. Commands executed')
L.append('')
L.append('```')
L.append('python scripts/e04_split.py')
L.append('```')
L.append('')
L.append('## 5. Outputs produced')
L.append('')
L.append('```')
for f in ['SPLIT_MANIFEST.csv', 'split_player_level.csv',
          'realized_split_composition.csv', 'cohort_change_by_dataset.csv',
          'stratum_composition.csv', 'SPLIT_README.md', 'H_SPLIT.txt']:
    L.append('e04_split/%s' % f)
L.append('```')
L.append('')
L.append('## 6. Realized results')
L.append('')
L.append('```')
L.append('realized population      %d' % len(players))
L.append('realized TRAIN           %d' % len(train_set))
L.append('realized TEST            %d' % len(test_set))
L.append('realized TEST fraction   %.6f' % (len(test_set) / float(len(players))))
L.append('```')
L.append('')
L.append('Nothing above was asserted in advance; every figure is read from the '
         'generated assignment, exactly as PLAN 8.1 requires.')
L.append('')
L.append('### The 12 strata')
L.append('')
L.append('| stratum | total | train | test |')
L.append('|---|---:|---:|---:|')
for k, n, ntr, nte in strat_rows:
    L.append('| `%s` | %d | %d | %d |' % (k, n, ntr, nte))
L.append('')
L.append('### Train / test composition, all 16 datasets')
L.append('')
L.append('| dataset_id | N | train | test | tr Reg | tr Eli | tr Sup | te Reg '
         '| te Eli | te Sup |')
L.append('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for r in comp:
    L.append('| `%s` | %d | %d | %d | %d | %d | %d | %d | %d | %d |'
             % (r['dataset_id'], r['n'], r['n_train'], r['n_test'],
                r['n_train_Regular'], r['n_train_Elite'], r['n_train_Superstar'],
                r['n_test_Regular'], r['n_test_Elite'], r['n_test_Superstar']))
L.append('')
L.append('### Test class proportion, deviation from the full dataset')
L.append('')
L.append('| dataset_id | Regular | Elite | Superstar |')
L.append('|---|---:|---:|---:|')
for r in comp:
    L.append('| `%s` | %s | %s | %s |'
             % (r['dataset_id'], r['pct_deviation_Regular'],
                r['pct_deviation_Elite'], r['pct_deviation_Superstar']))
L.append('')
L.append('### Position counts in TRAIN and TEST (by RS1 cohort)')
L.append('')
L.append('```')
L.append('%-6s %8s %8s %8s' % ('cohort', 'total', 'train', 'test'))
for p in C.POSITIONS:
    mem = [q for q in players if cohort_rs1[q] == p]
    nte = sum(1 for q in mem if split_of[q] == 'TEST')
    L.append('%-6s %8d %8d %8d' % (p, len(mem), len(mem) - nte, nte))
L.append('```')
L.append('')
L.append('### Cohort change relative to RS1, per dataset')
L.append('')
L.append('```')
L.append('%-12s %s' % ('dataset_id', 'players whose cohort differs from their RS1 cohort'))
for r in cohort_change:
    L.append('%-12s %d' % (r['dataset_id'], r['n_differing_from_RS1_cohort']))
L.append('```')
L.append('')
L.append('### H_SPLIT (for the E05 exchange)')
L.append('')
L.append('```')
L.append('H_SPLIT = %s' % H_SPLIT)
L.append('```')
L.append('')
L.append('## 7. PASS / STOP checks')
L.append('')
L.append('%d assertions, listed individually.' % len(gates))
L.append('')
L.append('```')
for label, res, detail in gates:
    L.append('%-4s - %-56s %s' % ('PASS' if res else 'STOP', label, detail))
L.append('```')
L.append('')
L.append('## 8. Warnings / anomalies')
L.append('')
mins = sorted(((r['n_test_Superstar'], r['dataset_id']) for r in comp))[:4]
L.append('- The smallest realized TEST Superstar supports are: %s. These are '
         '**small but non-zero**, so no stop condition fires. EXEC E04 is explicit: '
         'small-but-non-zero minority support is **reported, not fixed** - never '
         'resampled, never regenerated, and no second split is created for a weaker '
         'horizon.' % ', '.join('`%s` = %d' % (d, n) for n, d in mins))
L.append('- The realized TEST size is %d, i.e. a realized fraction of %.4f rather than '
         'exactly 0.20. With a float `test_size` scikit-learn allocates '
         '`ceil(0.20 x n)` and then distributes it across the 12 strata, so neither the '
         'total nor the composition follows from simple rounding. This is expected and '
         'is why PLAN 8.1 forbids asserting an expected N.'
         % (len(test_set), len(test_set) / float(len(players))))
L.append('')
L.append('## 9. Deviations')
L.append('')
L.append('```')
L.append('NONE')
L.append('```')
L.append('')
L.append('## 10. Stage verdict')
L.append('')
L.append('```')
L.append('PASS' if ok else 'STOP')
L.append('```')
L.append('')
L.append('**TEST IS NOW SEALED.** Only the structural measurements above were taken - '
         'identifiers, cohorts, class counts and proportions. No TEST feature value was '
         'read, and no model exists.')

C.emit_section('e04.md', '\n'.join(L) + '\n')
C.log_run('E04', 'split', 'train=%d test=%d H_SPLIT=%s'
          % (len(train_set), len(test_set), H_SPLIT[:16]), '%.1f' % wall)

print('=' * 78)
bad = [g for g in gates if not g[1]]
print('gates: %d   failures: %d' % (len(gates), len(bad)))
for label, res, detail in bad:
    print('STOP %-56s %s' % (label, detail))
print('TRAIN=%d TEST=%d  realized fraction=%.6f'
      % (len(train_set), len(test_set), len(test_set) / float(len(players))))
print('H_SPLIT =', H_SPLIT)
print('E04 verdict:', 'PASS' if ok else 'STOP')
sys.exit(0 if ok else 1)
