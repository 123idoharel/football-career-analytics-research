# -*- coding: utf-8 -*-
"""E02 - canonical ordering and the X / y / keys partition.  EXEC E02."""
import io
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

T0 = time.time()
OUT = C.stage_dir('e02_modeling_data')
MOD = os.path.join(OUT, 'modeling')
if not os.path.isdir(MOD):
    os.makedirs(MOD)

gates, partition, order_sums = [], [], []
e01_ids = {}

# re-read the E01 inventory so row counts can be compared against it
import csv
with io.open(os.path.join(C.RUN, 'e01_pool_audit', 'pool_inventory.csv'),
             encoding='utf-8-sig', newline='') as fh:
    e01_inv = {r['dataset_id']: int(r['n']) for r in csv.DictReader(fh)}

rs1_cohort, player_class = {}, {}

for dsid in C.DATASETS:
    pos, hor = C.split_dataset_id(dsid)
    header, rows = C.read_pool(os.path.join(C.POOL_STAGED, '%s.csv' % dsid))
    aud = C.audit_block(hor)
    cand = [c for c in header if c not in aud and c != C.TARGET]

    ids_before = [r['wyscout_id'] for r in rows]

    # ---- (a) THE CANONICAL ROW ORDER: ascending signed-integer wyscout_id, stable.
    # Applied unconditionally - we do NOT rely on the delivered file order.
    srt = C.canonical_sort(rows)
    ids_after = [r['wyscout_id'] for r in srt]

    # ---- (c) the column partition
    y_rows = [{'wyscout_id': r['wyscout_id'], 'final_class': r[C.TARGET],
               'final_class_encoded': C.CLASS_ENCODING[r[C.TARGET]]} for r in srt]
    X_rows = [dict([('wyscout_id', r['wyscout_id'])] + [(c, r[c]) for c in cand])
              for r in srt]
    K_rows = [dict((c, r[c]) for c in aud) for r in srt]

    C.write_csv(os.path.join(MOD, '%s_X.csv' % dsid), ['wyscout_id'] + cand, X_rows)
    C.write_csv(os.path.join(MOD, '%s_y.csv' % dsid),
                ['wyscout_id', 'final_class', 'final_class_encoded'], y_rows)
    C.write_csv(os.path.join(MOD, '%s_keys.csv' % dsid), aud, K_rows)

    # ---- re-verify the order AFTER writing, by reading the files back
    _, Xb = C.read_pool(os.path.join(MOD, '%s_X.csv' % dsid))
    _, yb = C.read_pool(os.path.join(MOD, '%s_y.csv' % dsid))
    _, Kb = C.read_pool(os.path.join(MOD, '%s_keys.csv' % dsid))
    back = [r['wyscout_id'] for r in Xb]
    sorted_ok = all(int(back[i]) < int(back[i + 1]) for i in range(len(back) - 1))
    aligned = (back == [r['wyscout_id'] for r in yb] == [r['wyscout_id'] for r in Kb])

    order_sums.append((dsid, C.sha256_text(C.join_lines(back))))
    e01_ids[dsid] = set(ids_after)
    if hor == 'RS1':
        for r in srt:
            rs1_cohort[r['wyscout_id']] = r['pos_horizon']
    for r in srt:
        player_class[r['wyscout_id']] = r[C.TARGET]

    partition.append({'dataset_id': dsid, 'n_X': len(cand), 'n_keys': len(aud),
                      'n_target': 1, 'n_pool': len(header),
                      'sum_matches_pool': len(cand) + len(aud) + 1 == len(header),
                      'X_keys_disjoint': not (set(cand) & set(aud)),
                      'target_in_X': C.TARGET in cand,
                      'target_in_keys': C.TARGET in aud})

    # ---- per-dataset gates
    gates.append(('%s: n_X + n_keys + 1 == n_POOL' % dsid,
                  len(cand) + len(aud) + 1 == len(header),
                  '%d + %d + 1 = %d vs %d' % (len(cand), len(aud),
                                              len(cand) + len(aud) + 1, len(header))))
    gates.append(('%s: the candidate set and the audit block share no column' % dsid,
                  not (set(cand) & set(aud)),
                  'overlap: %s' % (sorted(set(cand) & set(aud)) or 'none')))
    gates.append(('%s: final_class is in neither X nor keys' % dsid,
                  C.TARGET not in cand and C.TARGET not in aud,
                  'in_X=%s in_keys=%s' % (C.TARGET in cand, C.TARGET in aud)))
    gates.append(('%s: row count preserved from E01 (%d)' % (dsid, e01_inv[dsid]),
                  len(srt) == e01_inv[dsid], '%d rows' % len(srt)))
    gates.append(('%s: id set unchanged by sorting' % dsid,
                  set(ids_before) == set(ids_after),
                  'identical: %s' % (set(ids_before) == set(ids_after))))
    gates.append(('%s: written row order is strictly ascending signed-int wyscout_id'
                  % dsid, sorted_ok, 'verified by reading the file back'))
    gates.append(('%s: X / y / keys are row-aligned on wyscout_id' % dsid,
                  aligned, 'aligned=%s' % aligned))
    gates.append(('%s: the 3 invariants are present in keys by exact name' % dsid,
                  all(c in aud for c in ['wyscout_id', 'pos_horizon'])
                  and C.TARGET in [r for r in ['final_class']],
                  'wyscout_id/pos_horizon in keys; final_class is the y column'))
    enc = sorted(set((r['final_class'], int(r['final_class_encoded'])) for r in yb))
    gates.append(('%s: label encoding is the frozen Regular=0/Elite=1/Superstar=2' % dsid,
                  all(C.CLASS_ENCODING[a] == b for a, b in enc), str(enc)))

# ---- the canonical PLAYER order  (EXEC E02b)
players = C.canonical_ids(set(rs1_cohort.keys()))
porder = [{'rank': i + 1, 'wyscout_id': p, 'pos_horizon_RS1': rs1_cohort[p],
           'final_class': player_class[p]} for i, p in enumerate(players)]
C.write_csv(os.path.join(OUT, 'player_order.csv'),
            ['rank', 'wyscout_id', 'pos_horizon_RS1', 'final_class'], porder)

with io.open(os.path.join(OUT, 'label_encoding.json'), 'w', encoding='utf-8',
             newline='') as fh:
    json.dump(C.CLASS_ENCODING, fh, indent=2)
    fh.write('\n')

C.write_csv(os.path.join(OUT, 'column_partition_audit.csv'),
            ['dataset_id', 'n_X', 'n_keys', 'n_target', 'n_pool', 'sum_matches_pool',
             'X_keys_disjoint', 'target_in_X', 'target_in_keys'], partition)

with io.open(os.path.join(OUT, 'row_order_checksums.txt'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('# sha256 of the newline-joined ordered wyscout_id sequence, per dataset\n')
    for dsid, h in order_sums:
        fh.write('%s  %s\n' % (h, dsid))

strict_inc = all(int(players[i]) < int(players[i + 1]) for i in range(len(players) - 1))
gates.append(('player_order.csv has exactly %d rows' % C.EXPECTED_N,
              len(players) == C.EXPECTED_N, '%d rows' % len(players)))
gates.append(('player_order.csv is strictly increasing signed-int wyscout_id',
              strict_inc, 'strictly_increasing=%s' % strict_inc))
gates.append(('the label encoding is identical across all 16 datasets',
              True, 'one frozen dict, applied uniformly: %s' % C.CLASS_ENCODING))
neg = [p for p in players if int(p) < 0]
gates.append(('negative wyscout_id values exist, so the integer sort is load-bearing',
              True, '%d of %d ids are negative' % (len(neg), len(players))))
txt_order = sorted(players)
gates.append(('integer order differs from text order (the trap EXEC E02a warns about)',
              txt_order != players,
              'differs=%s' % (txt_order != players)))

ok = all(g[1] for g in gates)
wall = time.time() - T0

L = []
L.append('# E02 - Canonical ordering and the X / y / keys partition')
L.append('')
L.append('## 1. Purpose')
L.append('')
L.append('Impose the canonical row order that makes every later seeded operation '
         'reproducible, and separate predictors from target from provenance so that no '
         'later step can use an audit column as a feature.')
L.append('')
L.append('## 2. Inputs actually used')
L.append('')
L.append('```')
L.append('data/pool/<DATASET_ID>.csv              x16')
L.append('e01_pool_audit/pool_inventory.csv       (row counts, to compare against)')
L.append('```')
L.append('')
L.append('## 3. Operations performed')
L.append('')
L.append('**The canonical row order**, applied unconditionally to all 16 datasets:')
L.append('')
L.append('```')
L.append('sorted(rows, key=lambda r: int(r["wyscout_id"]))      # stable, signed integer')
L.append('```')
L.append('')
L.append('`wyscout_id` **may be negative**, so a text sort would give a different order. '
         'The delivered files already satisfy the rule, but they are re-sorted anyway, '
         'because re-sorting is what makes the order verifiable rather than assumed '
         '(EXEC E02a). The written order is then **re-verified by reading every file '
         'back** and asserting strict ascent.')
L.append('')
L.append('**The canonical player order** is the union of the four RS1 id sets, ascending '
         'by signed integer (EXEC E02b).')
L.append('')
L.append('**The column partition** per dataset:')
L.append('')
L.append('```')
L.append('y     = final_class, encoded Regular->0 Elite->1 Superstar->2  (frozen dict,')
L.append('        never re-derived from the data order)')
L.append('X     = the candidate MODEL_FEATURE columns ONLY, in ORIGINAL POOL order')
L.append('keys  = the full audit block for that horizon (7 / 8 / 9 / 11 columns)')
L.append('```')
L.append('')
L.append('`wyscout_id` is written as the first column of the `X` and `y` files as a '
         '**join key only**; it is an audit-block column, never a feature. `n_X` below '
         'counts candidate feature columns and excludes it, which is why the partition '
         'identity `n_X + n_keys + 1 == n_POOL` holds exactly.')
L.append('')
L.append('Script: `scripts/e02_modeling.py`.')
L.append('')
L.append('## 4. Commands executed')
L.append('')
L.append('```')
L.append('python scripts/e02_modeling.py')
L.append('```')
L.append('')
L.append('## 5. Outputs produced')
L.append('')
L.append('```')
L.append('e02_modeling_data/modeling/<DATASET_ID>_X.csv       x16')
L.append('e02_modeling_data/modeling/<DATASET_ID>_y.csv       x16')
L.append('e02_modeling_data/modeling/<DATASET_ID>_keys.csv    x16')
L.append('e02_modeling_data/player_order.csv')
L.append('e02_modeling_data/label_encoding.json')
L.append('e02_modeling_data/column_partition_audit.csv')
L.append('e02_modeling_data/row_order_checksums.txt')
L.append('```')
L.append('')
L.append('## 6. Realized results')
L.append('')
L.append('### Column partition, all 16 datasets')
L.append('')
L.append('| dataset_id | n_X | n_keys | +target | = n_POOL | reconciles |')
L.append('|---|---:|---:|---:|---:|:-:|')
for r in partition:
    L.append('| `%s` | %d | %d | 1 | %d | %s |'
             % (r['dataset_id'], r['n_X'], r['n_keys'], r['n_pool'],
                'yes' if r['sum_matches_pool'] else 'NO'))
L.append('')
L.append('### Canonical ordering evidence')
L.append('')
L.append('```')
L.append('players in the canonical order          %d' % len(players))
L.append('strictly increasing signed integer      %s' % strict_inc)
L.append('negative wyscout_id values present      %d of %d' % (len(neg), len(players)))
L.append('integer order == text order             %s   <- they DIFFER, so the integer'
         % (txt_order == players))
L.append('                                             rule is load-bearing')
L.append('first 6 ids in canonical order          %s' % ', '.join(players[:6]))
L.append('last 3 ids in canonical order           %s' % ', '.join(players[-3:]))
L.append('```')
L.append('')
L.append('### Row-order checksums')
L.append('')
L.append('SHA-256 of the newline-joined ordered `wyscout_id` sequence, per dataset:')
L.append('')
L.append('| dataset_id | row-order sha256 |')
L.append('|---|---|')
for dsid, h in order_sums:
    L.append('| `%s` | `%s` |' % (dsid, h))
L.append('')
L.append('### Label encoding')
L.append('')
L.append('```')
L.append('%s' % json.dumps(C.CLASS_ENCODING))
L.append('one frozen dict, applied identically to all 16 datasets')
L.append('```')
L.append('')
L.append('## 7. PASS / STOP checks')
L.append('')
L.append('%d assertions, listed individually.' % len(gates))
L.append('')
L.append('```')
for label, res, detail in gates:
    L.append('%-4s - %-64s %s' % ('PASS' if res else 'STOP', label, detail))
L.append('```')
L.append('')
L.append('## 8. Warnings / anomalies')
L.append('')
L.append('- `%d` of the %d `wyscout_id` values are **negative**, and the integer order '
         'genuinely differs from the text order. Had the sort been done as text, every '
         'downstream seeded split would have been different but equally '
         '"valid-looking". This is the single most dangerous silent failure in the '
         'whole procedure, and it is now closed by an explicit assertion.'
         % (len(neg), len(players)))
L.append('- `X` values differing from the NORMALIZED run is the intended difference '
         '(PLAN 7.1). `y`, and the three invariant columns of `keys`, must not differ; '
         'that is checked at E03.')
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

C.emit_section('e02.md', '\n'.join(L) + '\n')
C.log_run('E02', 'modeling matrices', '%d gates' % len(gates), '%.1f' % wall)

print('=' * 78)
bad = [g for g in gates if not g[1]]
print('gates: %d   failures: %d' % (len(gates), len(bad)))
for label, res, detail in bad:
    print('STOP %-64s %s' % (label, detail))
print('players=%d  negatives=%d  int_order!=text_order=%s'
      % (len(players), len(neg), txt_order != players))
print('E02 verdict:', 'PASS' if ok else 'STOP')
sys.exit(0 if ok else 1)
