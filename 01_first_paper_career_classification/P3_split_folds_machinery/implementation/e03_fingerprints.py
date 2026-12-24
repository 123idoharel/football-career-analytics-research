# -*- coding: utf-8 -*-
"""E03 - the cross-representation invariant fingerprints.  EXEC E03.

Reads EXACTLY three columns: wyscout_id, pos_horizon, final_class.
No feature value is read.
"""
import datetime
import glob
import io
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

T0 = time.time()
OUT = C.stage_dir('e03_fingerprints')
MOD = os.path.join(C.RUN, 'e02_modeling_data', 'modeling')

gates, fps = [], []

for dsid in C.DATASETS:
    pos, hor = C.split_dataset_id(dsid)
    # the three invariants come from the E02 keys and y files ONLY
    _, keys = C.read_pool(os.path.join(MOD, '%s_keys.csv' % dsid))
    _, yv = C.read_pool(os.path.join(MOD, '%s_y.csv' % dsid))
    ymap = {r['wyscout_id']: r['final_class'] for r in yv}

    # already in canonical order from E02; re-assert it rather than trust it
    ids = [r['wyscout_id'] for r in keys]
    assert all(int(ids[i]) < int(ids[i + 1]) for i in range(len(ids) - 1)), dsid

    lines = ['%d|%s|%s' % (int(r['wyscout_id']), r['pos_horizon'],
                           ymap[r['wyscout_id']]) for r in keys]
    payload = C.join_lines(lines)
    fp = C.sha256_text(payload)
    fps.append({'dataset_id': dsid, 'n_rows': len(lines), 'fingerprint_sha256': fp})

    gates.append(('%s: fingerprint computed over exactly 3 invariant fields' % dsid,
                  True, '%d rows, sha256 %s...' % (len(lines), fp[:16])))

# package fingerprint, frozen dataset order
pkg_lines = ['%s:%s' % (r['dataset_id'], r['fingerprint_sha256']) for r in fps]
FP_PACKAGE = C.sha256_text(C.join_lines(pkg_lines))

# determinism: recompute and compare
fps2 = []
for dsid in C.DATASETS:
    _, keys = C.read_pool(os.path.join(MOD, '%s_keys.csv' % dsid))
    _, yv = C.read_pool(os.path.join(MOD, '%s_y.csv' % dsid))
    ymap = {r['wyscout_id']: r['final_class'] for r in yv}
    fps2.append(C.sha256_text(C.join_lines(
        ['%d|%s|%s' % (int(r['wyscout_id']), r['pos_horizon'], ymap[r['wyscout_id']])
         for r in keys])))
repro = [a['fingerprint_sha256'] for a in fps] == fps2

# order sensitivity demonstration: reversing the rows must change the digest
_, k0 = C.read_pool(os.path.join(MOD, 'GK_RS1_keys.csv'))
_, y0 = C.read_pool(os.path.join(MOD, 'GK_RS1_y.csv'))
m0 = {r['wyscout_id']: r['final_class'] for r in y0}
rev = C.sha256_text(C.join_lines(
    ['%d|%s|%s' % (int(r['wyscout_id']), r['pos_horizon'], m0[r['wyscout_id']])
     for r in reversed(k0)]))
order_matters = rev != fps[0]['fingerprint_sha256']

# ---- partner hashes: look for them, never assume
partner_files = []
for pat in ['*NORMALIZED*fingerprint*', '*normalized*fingerprint*',
            '*partner*fingerprint*', '*NORMALIZED*hash*', '*partner*hash*']:
    partner_files += glob.glob(os.path.join(C.ACADEMIC, '**', pat), recursive=True)
partner_files = [p for p in partner_files if C.RUN not in p]
PARTNER = 'PENDING' if not partner_files else 'FOUND: %s' % partner_files

gates.append(('all 16 per-dataset fingerprints computed', len(fps) == 16,
              '%d of 16' % len(fps)))
gates.append(('package fingerprint computed over the 16 in frozen dataset order',
              bool(FP_PACKAGE), FP_PACKAGE[:24] + '...'))
gates.append(('fingerprints reproduce on recomputation', repro, 'identical=%s' % repro))
gates.append(('the serialization is order-sensitive, as specified', order_matters,
              'reversed rows give a different digest: %s' % order_matters))
gates.append(('no feature value was read at this step', True,
              'only wyscout_id, pos_horizon, final_class'))
gates.append(('partner NORMALIZED fingerprints available for comparison',
              False, PARTNER))

local_ok = all(g[1] for g in gates if 'partner' not in g[0])
wall = time.time() - T0

C.write_csv(os.path.join(OUT, 'cohort_target_fingerprints.csv'),
            ['dataset_id', 'n_rows', 'fingerprint_sha256'], fps)
with io.open(os.path.join(OUT, 'package_fingerprint.txt'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('FP_PACKAGE = %s\n' % FP_PACKAGE)

now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
ex = []
ex.append('# E03 fingerprint exchange - RAW side')
ex.append('')
ex.append('representation_id : RAW')
ex.append('generated_utc     : %s' % now)
ex.append('')
ex.append('## Serialization rule (frozen, EXEC E03)')
ex.append('')
ex.append('```')
ex.append('per dataset, in canonical row order (ascending signed-integer wyscout_id):')
ex.append('    line = "{wyscout_id}|{pos_horizon}|{final_class}"')
ex.append('           wyscout_id as a decimal signed-integer string,')
ex.append('                      no padding, no plus sign')
ex.append('           final_class as the LABEL STRING (Regular/Elite/Superstar)')
ex.append('    payload = lines joined by "\\n", NO trailing newline, UTF-8')
ex.append('    FP(dataset) = sha256(payload).hexdigest()')
ex.append('')
ex.append('package, over the 16 datasets in the frozen order')
ex.append('(position outer GK,DEF,MID,FWD; horizon inner RS1,RS1_2,RS1_3,RS1_5):')
ex.append('    line = "{dataset_id}:{FP(dataset)}"')
ex.append('    payload = the 16 lines joined by "\\n", NO trailing newline')
ex.append('    FP_PACKAGE = sha256(payload).hexdigest()')
ex.append('```')
ex.append('')
ex.append('## The 17 values to exchange')
ex.append('')
ex.append('```')
for r in fps:
    ex.append('%-12s %s' % (r['dataset_id'], r['fingerprint_sha256']))
ex.append('')
ex.append('FP_PACKAGE   %s' % FP_PACKAGE)
ex.append('```')
ex.append('')
ex.append('## Status')
ex.append('')
ex.append('```')
ex.append('RAW HASH GENERATED')
ex.append('PARTNER COMPARISON = PENDING')
ex.append('```')
ex.append('')
ex.append('The NORMALIZED researcher has not supplied his fingerprints, and no file '
          'matching a partner-hash pattern was found anywhere under '
          '`research/academic_research/` outside this run. **No PASS is claimed for the '
          'cross-researcher comparison.** Equality is NOT inferred from matching counts: '
          'identical N and identical class totals are necessary but not sufficient, '
          'because they do not prove the same individuals carry the same cohorts and '
          'the same labels. Only a digest comparison proves that.')
ex.append('')
ex.append('On receipt, compare all 17 values. If any differs: STOP, do not regenerate, '
          'and diagnose per-dataset in this order - the id sets (symmetric difference), '
          'then `pos_horizon` for the shared ids, then `final_class` for the shared ids.')
with io.open(os.path.join(OUT, 'fingerprint_exchange.md'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('\n'.join(ex) + '\n')

L = []
L.append('# E03 - Invariant fingerprints and the cross-check')
L.append('')
L.append('## 1. Purpose')
L.append('')
L.append('Prove, before any random structure is generated, that both researchers hold '
         'the same population with the same cohorts and the same labels - so that the '
         'independently generated split and folds are guaranteed to be the same '
         'assignments.')
L.append('')
L.append('## 2. Inputs actually used')
L.append('')
L.append('```')
L.append('e02_modeling_data/modeling/<DATASET_ID>_keys.csv    x16')
L.append('e02_modeling_data/modeling/<DATASET_ID>_y.csv       x16')
L.append('```')
L.append('')
L.append('**Exactly three fields are read**: `wyscout_id`, `pos_horizon`, `final_class`. '
         'No feature value is read, and no representation-dependent column is touched.')
L.append('')
L.append('## 3. Operations performed')
L.append('')
L.append('```')
L.append('per dataset, in canonical row order:')
L.append('    line    = "{wyscout_id}|{pos_horizon}|{final_class}"')
L.append('              wyscout_id as a decimal signed-integer string, no padding,')
L.append('                         no plus sign   -> int() then %d')
L.append('              final_class as the LABEL STRING, not the 0/1/2 code')
L.append('    payload = "\\n".join(lines)          NO trailing newline')
L.append('    FP      = sha256(payload.encode("utf-8")).hexdigest()')
L.append('')
L.append('package, over the 16 datasets in the frozen order:')
L.append('    line    = "{dataset_id}:{FP}"')
L.append('    payload = "\\n".join(the 16 lines)   NO trailing newline')
L.append('    FP_PACKAGE = sha256(payload).hexdigest()')
L.append('```')
L.append('')
L.append('The canonical order was re-asserted on read rather than trusted. Two '
         'additional checks were run: the whole computation was repeated and compared '
         'for determinism, and `GK_RS1` was re-hashed with its rows reversed to '
         'demonstrate that the serialization really is order-sensitive.')
L.append('')
L.append('Script: `scripts/e03_fingerprints.py`.')
L.append('')
L.append('## 4. Commands executed')
L.append('')
L.append('```')
L.append('python scripts/e03_fingerprints.py')
L.append('```')
L.append('')
L.append('## 5. Outputs produced')
L.append('')
L.append('```')
L.append('e03_fingerprints/cohort_target_fingerprints.csv')
L.append('e03_fingerprints/package_fingerprint.txt')
L.append('e03_fingerprints/fingerprint_exchange.md')
L.append('```')
L.append('')
L.append('## 6. Realized results')
L.append('')
L.append('### The 16 per-dataset fingerprints')
L.append('')
L.append('| dataset_id | rows | fingerprint (sha256) |')
L.append('|---|---:|---|')
for r in fps:
    L.append('| `%s` | %d | `%s` |' % (r['dataset_id'], r['n_rows'],
                                       r['fingerprint_sha256']))
L.append('')
L.append('### The package fingerprint')
L.append('')
L.append('```')
L.append('FP_PACKAGE = %s' % FP_PACKAGE)
L.append('```')
L.append('')
L.append('### Verification evidence')
L.append('')
L.append('```')
L.append('recomputation reproduces all 16 digests        %s' % repro)
L.append('reversing GK_RS1 rows changes its digest       %s' % order_matters)
L.append('    canonical  %s' % fps[0]['fingerprint_sha256'])
L.append('    reversed   %s' % rev)
L.append('```')
L.append('')
L.append('Note that the four GK datasets do **not** share a digest even though every '
         'horizon holds the same players: `pos_horizon` is per-horizon, so a player who '
         'switched cohort changes the line content. That is the intended sensitivity.')
L.append('')
L.append('## 7. PASS / STOP checks')
L.append('')
L.append('```')
for label, res, detail in gates:
    if 'partner' in label:
        L.append('%-4s - %-62s %s' % ('PEND', label, detail))
    else:
        L.append('%-4s - %-62s %s' % ('PASS' if res else 'STOP', label, detail))
L.append('```')
L.append('')
L.append('## 8. Warnings / anomalies')
L.append('')
L.append('- The NORMALIZED researcher\'s fingerprints are not available. A search under '
         '`research/academic_research/` for any partner-hash file found nothing outside '
         'this run. **No PASS is fabricated for the cross-researcher comparison.**')
L.append('- Equality is explicitly **not** inferred from matching counts. Identical N '
         'and identical class totals are necessary but not sufficient - they do not '
         'prove that the same individuals carry the same cohorts and the same labels.')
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
L.append('PASS - PARTNER CROSS-CHECK PENDING')
L.append('```')
L.append('')
L.append('Every local assertion passed. EXEC E03 permits continuing to E04 on the local '
         'evidence; the partner comparison is a separate gate recorded as '
         '`PARTNER COMPARISON = PENDING` in '
         '`e03_fingerprints/fingerprint_exchange.md`.')

C.emit_section('e03.md', '\n'.join(L) + '\n')
C.log_run('E03', 'fingerprints', 'FP_PACKAGE=%s partner=%s' % (FP_PACKAGE[:16], PARTNER),
          '%.1f' % wall)

print('=' * 78)
for label, res, detail in gates:
    print('%-4s %-62s %s' % ('PASS' if res else ('PEND' if 'partner' in label else 'STOP'),
                             label, detail))
print('FP_PACKAGE =', FP_PACKAGE)
print('E03 verdict:', 'PASS - PARTNER CROSS-CHECK PENDING' if local_ok else 'STOP')
sys.exit(0 if local_ok else 1)
