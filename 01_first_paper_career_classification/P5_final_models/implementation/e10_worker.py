# -*- coding: utf-8 -*-
"""E10 pre-TEST shard worker. Resumable, atomic per (dataset, algorithm) unit.

usage:  python e10_worker.py <shard_index> <n_shards>

The atomic unit is one (dataset_id, algorithm) pair - 64 in total. A unit is
accepted only when its `.done` marker is written, and that marker is written LAST,
after the bundle has been re-read and re-validated from disk, exactly as the
accepted E08 run did for its cells. A unit that is interrupted part-way leaves no
`.done`, so it is simply re-executed in full; a partial unit is never valid.

Bounded worker lifetime (the INC-06 policy carried over): after a COMPLETED unit
only, a worker that has grown past its RSS limit exits cleanly so the runner can
start a fresh process. Recycling never happens inside a unit.

This worker is PRE-TEST. It cannot open the sealed test set: every id list it
slices passes through FinalData.assert_no_test_ids.
"""
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e10_lib as E                                                  # noqa: E402
import e08_lib as L                                                  # noqa: E402

RSS_LIMIT_MB = float(os.environ.get('E10_RSS_LIMIT_MB', '1100'))
UNITS_PER_WORKER = int(os.environ.get('E10_UNITS_PER_WORKER', '25'))


def own_rss_mb():
    try:
        import psutil
        return psutil.Process().memory_info().rss / 1e6
    except Exception:
        return 0.0


def main():
    shard = int(sys.argv[1])
    nshard = int(sys.argv[2])
    mine = E.units_for_shard(shard, nshard)   # deterministic, cost-balanced

    wlog = os.path.join(E.LOGS, 'worker_%02d.log' % shard)
    plog = os.path.join(E.LOGS, 'progress_%02d.csv' % shard)

    def say(m):
        line = '%s  %s' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), m)
        with io.open(wlog, 'a', encoding='utf-8') as fh:
            fh.write(line + '\n')
        print(line)
        sys.stdout.flush()

    def prog(dsid, algo, status, note=''):
        new = not os.path.exists(plog)
        with io.open(plog, 'a', encoding='utf-8', newline='') as fh:
            if new:
                fh.write('utc,dataset_id,algorithm,status,n_configs,'
                         'wall_seconds,detail\n')
            fh.write('%s,%s,%s,%s,%s,%s,%s\n' % (
                time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                dsid, algo, status, note.get('n', '') if isinstance(note, dict)
                else '', note.get('w', '') if isinstance(note, dict) else '',
                note.get('d', '') if isinstance(note, dict) else note))

    hb_path = os.path.join(E.LOGS, 'heartbeat_%02d.json' % shard)
    hb_state = {'last': 0.0, 'pos': None, 'adv': time.time(), 'n': 0}
    launch = time.time()

    def heartbeat(dsid, algo, gpos, gsize):
        now = time.time()
        if (dsid, algo, gpos) != hb_state['pos']:
            hb_state['pos'] = (dsid, algo, gpos)
            hb_state['adv'] = now
            hb_state['n'] += 1
        if now - hb_state['last'] < 30.0:
            return
        hb_state['last'] = now
        try:
            E.write_atomic(hb_path, json.dumps({
                'shard': shard, 'pid': os.getpid(),
                'launch_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ',
                                            time.gmtime(launch)),
                'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                'unix': now, 'dataset_id': dsid, 'algorithm': algo,
                'config_index': gpos, 'grid_size': gsize,
                'pct_of_grid': round(100.0 * (gpos + 1) / gsize, 2),
                'seconds_since_advance': round(now - hb_state['adv'], 1),
                'n_advances_this_worker': hb_state['n']}))
        except Exception:
            pass

    say('E10 WORKER shard %d of %d, pid %d, %d unit(s) assigned'
        % (shard, nshard, os.getpid(), len(mine)))
    F = E.FinalData()
    done_here = 0

    for dsid, algo in mine:
        if os.path.exists(E.done_path(dsid, algo)):
            continue
        t0 = time.time()
        say('START %s %s  (grid %d)' % (dsid, algo, L.GRID_SIZE[algo]))
        prog(dsid, algo, 'START')
        try:
            bundle, pipe = E.run_unit(F, dsid, algo, log=say,
                                      heartbeat=heartbeat)
        except L.WorkerMustRestart as exc:
            say('WORKER MUST RESTART (%s) - abandoning %s %s incomplete; a fresh '
                'process will re-run it in full' % (exc, dsid, algo))
            prog(dsid, algo, 'WORKER_RESTART', str(exc)[:120])
            return 3
        except Exception as exc:                                 # noqa: BLE001
            import traceback
            fl = os.path.join(E.LOGS, 'FAILURE_%s__%s.log' % (dsid, algo))
            io.open(fl, 'w', encoding='utf-8').write(traceback.format_exc())
            say('FAILED %s %s :: %s: %s' % (dsid, algo, type(exc).__name__, exc))
            prog(dsid, algo, 'FAILED', '%s: %s' % (type(exc).__name__, exc))
            continue

        wall = time.time() - t0
        bundle['wall_seconds'] = round(wall, 2)

        # ---- persist the fitted final pipeline
        import joblib
        mp = os.path.join(E.MODELDIR, '%s_%s.joblib' % (dsid, algo))
        tmp = mp + '.tmp'
        joblib.dump(pipe, tmp)
        os.replace(tmp, mp)
        bundle['model_path'] = os.path.relpath(mp, E.RUN).replace('\\', '/')

        # ---- write the bundle, then RE-READ AND RE-VALIDATE IT FROM DISK
        E.write_atomic(E.ck_path(dsid, algo), json.dumps(bundle, indent=1))
        back = json.load(io.open(E.ck_path(dsid, algo), encoding='utf-8'))
        assert back['dataset_id'] == dsid and back['algorithm'] == algo
        assert back['n_configs_evaluated'] == L.GRID_SIZE[algo]
        assert back['grid_rows_persisted'] == L.GRID_SIZE[algo]
        assert back['audit_09A_pass'] is True, \
            'AUDIT 09-A did not pass for %s %s' % (dsid, algo)
        assert back['classes_is_0_1_2'] is True
        assert os.path.exists(E.grid_path(dsid, algo)), 'grid file missing'
        with io.open(E.grid_path(dsid, algo), encoding='utf-8') as fh:
            nrows = sum(1 for _ in fh) - 1
        assert nrows == L.GRID_SIZE[algo], \
            'grid file holds %d rows, expected %d' % (nrows, L.GRID_SIZE[algo])
        assert os.path.exists(mp), 'model file missing'

        # ---- only now is the unit accepted
        E.write_atomic(E.done_path(dsid, algo),
                       time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + '\n')
        done_here += 1
        say('COMPLETE %s %s  %.1fs  winner=%s/%s  sel=%d  AUDIT09A=PASS'
            % (dsid, algo, wall, bundle['final_config_id'],
               bundle['final_imbalance'], bundle['n_selected_final']))
        prog(dsid, algo, 'COMPLETE',
             {'n': L.GRID_SIZE[algo], 'w': '%.2f' % wall,
              'd': bundle['final_config_id']})

        rss = own_rss_mb()
        if rss > RSS_LIMIT_MB or done_here >= UNITS_PER_WORKER:
            say('RECYCLE shard %d after %d unit(s), rss=%.0fMB (limit %.0fMB / %d '
                'units) - exiting cleanly between units so the runner starts a '
                'fresh process' % (shard, done_here, rss, RSS_LIMIT_MB,
                                   UNITS_PER_WORKER))
            prog(dsid, algo, 'RECYCLE', 'rss=%.0fMB units=%d' % (rss, done_here))
            return 0

    say('shard %d finished: no units remain' % shard)
    return 0


if __name__ == '__main__':
    sys.exit(main())
