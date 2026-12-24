# -*- coding: utf-8 -*-
"""E08 worker - executes a deterministic shard of research cells, resumably.

usage:  python e08_worker.py <shard_index> <n_shards> [ALGO[,ALGO...]]

The atomic completed research unit is (dataset_id, algorithm, outer_fold).
A unit is COMPLETE only when its bundle validates AND its .done marker exists;
the marker is written LAST, atomically, after the bundle has been re-read and
validated from disk.

Parallelism across cells cannot change any result: every cell reads the persisted
E05 assignments, and no cell reads another cell's output.
"""
import csv
import io
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e08_lib as L
import common as C
import numpy as np

OUT = os.path.join(L.RUN, 'e08_outer_cv')
CK = os.path.join(OUT, 'checkpoints')
LOGS = os.path.join(OUT, 'logs')
for d in (OUT, CK, LOGS, os.path.join(OUT, 'tuning'), os.path.join(OUT, 'metrics'),
          os.path.join(OUT, 'provenance')):
    if not os.path.isdir(d):
        os.makedirs(d)


def heartbeat_path(shard):
    return os.path.join(LOGS, 'heartbeat_%02d.json' % shard)


def make_heartbeat(shard, min_interval=30.0):
    """Time-gated heartbeat writer. Monitoring metadata ONLY - it records counters
    and returns None, so nothing it does can reach the tuning loop.

    Advancement is tracked on EVERY call (cheap, in-memory) so that
    last_advance_unix is accurate; only the FILE WRITE is time-gated.
    """
    launch = time.time()
    state = {'last_write': 0.0, 'cell': None, 'gpos': None,
             'advance': launch, 'n_advances': 0}

    def beat(dsid, algo, fold, gpos, ntotal):
        now = time.time()
        cell = (dsid, algo, fold)
        # --- advancement tracking, every call, BEFORE the write gate
        if cell != state['cell'] or gpos != state['gpos']:
            state['cell'] = cell
            state['gpos'] = gpos
            state['advance'] = now
            state['n_advances'] += 1
        if now - state['last_write'] < min_interval:
            return
        state['last_write'] = now
        try:
            write_atomic(heartbeat_path(shard), json.dumps({
                'shard': shard, 'pid': os.getpid(),
                'launch_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ',
                                            time.gmtime(launch)),
                'launch_unix': launch,
                'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                'unix': now,
                'dataset_id': dsid, 'algorithm': algo, 'outer_fold': fold,
                'config_index': gpos, 'grid_size': ntotal,
                'pct_of_grid': round(100.0 * (gpos + 1) / ntotal, 2)
                               if ntotal else None,
                'last_advance_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ',
                                                  time.gmtime(state['advance'])),
                'last_advance_unix': state['advance'],
                'seconds_since_advance': round(now - state['advance'], 1),
                'n_advances_this_worker': state['n_advances']}))
        except Exception:
            pass
    return beat


def cell_key(dsid, algo, fold):
    return '%s__%s__f%02d' % (dsid, algo, fold)


def bundle_path(k):
    return os.path.join(CK, k + '.json')


def done_path(k):
    return os.path.join(CK, k + '.done')


REQUIRED = ['dataset_id', 'algorithm', 'outer_fold', 'grid_size',
            'n_configs_evaluated', 'winning_config_id', 'winning_imbalance',
            'winning_hyperparameters', 'winning_inner_macro_roc_auc_ovr',
            'inner_selected_features', 'inner_selected_checksum',
            'outer_selected_features', 'outer_selected_checksum', 'metrics',
            'probability_integrity', 'leakage_assertions', 'outer_val_ids',
            'y_true', 'y_pred', 'K', 'n_candidates', 'smote_k_neighbors']


def validate_bundle(b, dsid, algo, fold):
    """Re-validate a bundle read from disk before trusting/skipping it."""
    for f in REQUIRED:
        if f not in b:
            return False, 'missing field %s' % f
    if (b['dataset_id'], b['algorithm'], b['outer_fold']) != (dsid, algo, fold):
        return False, 'identity mismatch'
    if b['grid_size'] != L.GRID_SIZE[algo]:
        return False, 'grid_size %s != %d' % (b['grid_size'], L.GRID_SIZE[algo])
    if b['n_configs_evaluated'] != L.GRID_SIZE[algo]:
        return False, ('INCOMPLETE GRID: %s of %d evaluated'
                       % (b['n_configs_evaluated'], L.GRID_SIZE[algo]))
    if b.get('n_configs_failed', 0) != 0:
        return False, 'grid had %s failures' % b['n_configs_failed']
    if not all(b['leakage_assertions'].values()):
        return False, 'leakage assertion false'
    if not L.integrity_pass(b['probability_integrity']):
        return False, 'probability integrity false'
    if not b['winning_config_id'].startswith(algo + ':'):
        return False, 'winner not from this grid'
    if b['winning_imbalance'] not in ('smote', 'weight'):
        return False, 'bad imbalance arm'
    if len(b['outer_val_ids']) != len(b['y_true']) == len(b['y_pred']):
        return False, 'prediction length mismatch'
    if len(b['outer_val_ids']) != b['n_outer_val']:
        return False, 'outer_val length mismatch'
    if not b['inner_selected_features'] or not b['outer_selected_features']:
        return False, 'empty selected set'
    if L.fset_checksum(b['inner_selected_features']) != b['inner_selected_checksum']:
        return False, 'inner checksum mismatch'
    if L.fset_checksum(b['outer_selected_features']) != b['outer_selected_checksum']:
        return False, 'outer checksum mismatch'
    return True, 'ok'


def is_complete(dsid, algo, fold):
    k = cell_key(dsid, algo, fold)
    if not (os.path.exists(done_path(k)) and os.path.exists(bundle_path(k))):
        return False
    try:
        b = json.load(io.open(bundle_path(k), encoding='utf-8'))
    except Exception:
        return False
    ok, _ = validate_bundle(b, dsid, algo, fold)
    return ok


def write_atomic(path, text):
    tmp = path + '.tmp'
    with io.open(tmp, 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    if os.path.exists(path):
        os.remove(path)
    os.rename(tmp, path)


def main():
    shard = int(sys.argv[1])
    nshard = int(sys.argv[2])
    algos = sys.argv[3].split(',') if len(sys.argv) > 3 else list(C.ALGOS)

    D, cells = L.all_cells()
    mine_all = [c for c in cells if c[1] in algos]
    mine = [c for i, c in enumerate(mine_all) if i % nshard == shard]

    wlog = os.path.join(LOGS, 'worker_%s_%02d.log' % ('-'.join(algos), shard))
    plog = os.path.join(LOGS, 'progress_%s_%02d.csv' % ('-'.join(algos), shard))
    if not os.path.exists(plog):
        with io.open(plog, 'w', encoding='utf-8', newline='') as fh:
            csv.writer(fh, lineterminator='\n').writerow(
                ['utc', 'dataset_id', 'algorithm', 'outer_fold', 'status',
                 'n_configs', 'wall_seconds', 'detail'])

    def say(msg):
        with io.open(wlog, 'a', encoding='utf-8', newline='') as fh:
            fh.write('%s  %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                                   msg))

    def prog(dsid, algo, fold, status, ncfg, wall, detail=''):
        with io.open(plog, 'a', encoding='utf-8', newline='') as fh:
            csv.writer(fh, lineterminator='\n').writerow(
                [time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), dsid, algo,
                 fold, status, ncfg, '%.2f' % wall, detail])

    # INC-06: bounded worker lifetime. Worker RSS was observed growing from ~460 MB
    # to ~1.7 GB over a few hours despite per-config release and per-MLP session
    # clearing. Recycling BETWEEN cells caps that without touching concurrency.
    # Exiting between cells is free: a cell is atomic, so nothing in flight is lost.
    RSS_LIMIT_MB = float(os.environ.get('E08_RSS_LIMIT_MB', '1100'))
    CELLS_PER_WORKER = int(os.environ.get('E08_CELLS_PER_WORKER', '25'))

    def own_rss_mb():
        try:
            import psutil
            return psutil.Process().memory_info().rss / 1e6
        except Exception:
            return 0.0

    beat = make_heartbeat(shard)
    beat('startup', '-', -1, -1, 1)
    say('START shard %d/%d algos=%s cells=%d' % (shard, nshard, algos, len(mine)))
    done = skipped = failed = 0
    for dsid, algo, fold in mine:
        k = cell_key(dsid, algo, fold)
        if is_complete(dsid, algo, fold):
            skipped += 1
            continue
        # a partial/corrupt cell is rerun FROM THE BEGINNING: drop any stale output
        for p in (bundle_path(k), done_path(k), bundle_path(k) + '.tmp'):
            if os.path.exists(p):
                os.remove(p)
        t0 = time.time()
        try:
            b = L.run_cell(D, dsid, algo, fold, OUT, heartbeat=beat)
            write_atomic(bundle_path(k),
                         json.dumps(b, ensure_ascii=False, sort_keys=True,
                                    default=str))
            # re-read from disk and validate BEFORE writing the completion marker
            b2 = json.load(io.open(bundle_path(k), encoding='utf-8'))
            ok, why = validate_bundle(b2, dsid, algo, fold)
            if not ok:
                raise AssertionError('bundle failed post-write validation: %s' % why)
            write_atomic(done_path(k),
                         json.dumps({'completed_utc': time.strftime(
                             '%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                             'wall_seconds': b['wall_seconds'],
                             'n_configs_evaluated': b['n_configs_evaluated']}))
            done += 1
            prog(dsid, algo, fold, 'COMPLETE', b['n_configs_evaluated'],
                 time.time() - t0,
                 'winner=%s inner_auc=%.6f' % (b['winning_config_id'],
                                               b['winning_inner_macro_roc_auc_ovr']))
            say('COMPLETE %s in %.1fs winner=%s auc=%.6f'
                % (k, time.time() - t0, b['winning_config_id'],
                   b['winning_inner_macro_roc_auc_ovr']))
            # ---- recycle check, BETWEEN cells only (never mid-cell)
            rss = own_rss_mb()
            if rss > RSS_LIMIT_MB or done >= CELLS_PER_WORKER:
                say('RECYCLE shard %d after %d cells, rss=%.0fMB '
                    '(limit %.0fMB / %d cells) - exiting cleanly so the supervisor '
                    'starts a fresh process' % (shard, done, rss, RSS_LIMIT_MB,
                                                CELLS_PER_WORKER))
                prog(dsid, algo, fold, 'RECYCLE', '', 0.0,
                     'rss=%.0fMB cells=%d' % (rss, done))
                print('shard %d recycling: %d cells, rss %.0f MB'
                      % (shard, done, rss))
                return 0
        except L.WorkerMustRestart as e:
            # the interpreter may be partially initialised; abandon the cell (it stays
            # incomplete under the atomic resume contract) and exit so the supervisor
            # starts a FRESH process that restarts the cell from the beginning
            for p in (bundle_path(k), done_path(k), bundle_path(k) + '.tmp'):
                if os.path.exists(p):
                    os.remove(p)
            write_atomic(os.path.join(LOGS, 'RESTART_%s.log' % k),
                         '%s\n\n%s\n' % (str(e), traceback.format_exc()))
            prog(dsid, algo, fold, 'WORKER_RESTART', '', time.time() - t0, str(e)[:200])
            say('WORKER_RESTART %s : %s' % (k, str(e)[:200]))
            return 3
        except Exception as e:
            failed += 1
            tb = traceback.format_exc()
            write_atomic(os.path.join(LOGS, 'FAILURE_%s.log' % k),
                         '%s\n\n%s\n' % (str(e), tb))
            prog(dsid, algo, fold, 'FAILED', '', time.time() - t0,
                 '%s: %s' % (type(e).__name__, str(e)[:200]))
            say('FAILED %s %s: %s' % (k, type(e).__name__, str(e)[:300]))
    say('END shard %d/%d done=%d skipped=%d failed=%d' % (shard, nshard, done,
                                                          skipped, failed))
    print('shard %d/%d algos=%s : done=%d skipped=%d failed=%d'
          % (shard, nshard, algos, done, skipped, failed))
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
