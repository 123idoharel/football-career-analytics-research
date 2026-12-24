# -*- coding: utf-8 -*-
"""E14 SHAP shard worker. Resumable, atomic per (dataset, algorithm) cell.

usage:  python e14_worker.py <shard_index> <n_shards>

Cost-balanced sharding, as E10 established: a plain index-modulo split would
align with the algorithm cycle and pile the expensive cells onto one worker.
Cost is proxied by n_test_rows x n_features x an algorithm factor, which is what
PermutationExplainer runtime actually tracks.
"""
import io
import json
import os
import sys
import time
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402
import e14_lib as E                                                 # noqa: E402

warnings.filterwarnings('ignore', message='X has feature names')

RSS_LIMIT_MB = float(os.environ.get('E14_RSS_LIMIT_MB', '1400'))
CELLS_PER_WORKER = int(os.environ.get('E14_CELLS_PER_WORKER', '25'))
ALGO_FACTOR = {'RF': 1.0, 'XGB': 0.8, 'MLP': 4.0}


def cost(dsid, algo):
    """Deterministic runtime proxy, from frozen artefacts only."""
    F = S.Frozen()
    b = F.e10_bundle(dsid.split('_')[0], dsid.split('_', 1)[1], algo)
    n_feat = int(b['n_selected_final'])
    n_test = len(F.test_ids(dsid.split('_', 1)[1]))
    # test rows of THIS dataset, not the horizon total
    pos = dsid.split('_')[0]
    n_test = sum(1 for r in F.test_rows(dsid.split('_', 1)[1])
                 if r['pos_horizon'] == pos)
    return n_feat * max(n_test, 1) * ALGO_FACTOR[algo]


def shard_of(nshard):
    us = E.units()
    order = sorted(range(len(us)), key=lambda i: (-cost(*us[i]), i))
    load = [0.0] * nshard
    assign = {}
    for i in order:
        s = min(range(nshard), key=lambda k: (load[k], k))
        assign[us[i]] = s
        load[s] += cost(*us[i])
    return assign, load


def units_for(shard, nshard):
    a, _ = shard_of(nshard)
    return [u for u in E.units() if a[u] == shard]


def own_rss_mb():
    try:
        import psutil
        return psutil.Process().memory_info().rss / 1e6
    except Exception:
        return 0.0


def main():
    shard = int(sys.argv[1])
    nshard = int(sys.argv[2])
    mine = units_for(shard, nshard)
    wlog = os.path.join(E.OUT, 'logs', 'worker_%02d.log' % shard)
    plog = os.path.join(E.OUT, 'logs', 'progress_%02d.csv' % shard)

    def say(m):
        line = '%s  %s' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), m)
        with io.open(wlog, 'a', encoding='utf-8') as fh:
            fh.write(line + S.NEWLINE)
        print(line)
        sys.stdout.flush()

    def prog(d, a, status, detail=''):
        new = not os.path.exists(plog)
        with io.open(plog, 'a', encoding='utf-8', newline='') as fh:
            if new:
                fh.write('utc,dataset_id,algorithm,status,detail' + S.NEWLINE)
            fh.write('%s,%s,%s,%s,%s%s'
                     % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                        d, a, status, str(detail).replace(',', ';'), S.NEWLINE))

    say('E14 WORKER shard %d of %d, pid %d, %d cell(s) assigned'
        % (shard, nshard, os.getpid(), len(mine)))
    done_here = 0
    for dsid, algo in mine:
        if os.path.exists(E.done_path(dsid, algo)):
            continue
        say('START %s %s' % (dsid, algo))
        prog(dsid, algo, 'START')
        try:
            bundle, imp, names = E.run_unit(dsid, algo, log=say)
        except AssertionError as exc:
            # a hard methodological gate - AUDIT 13-A or 13-B. This is a STOP.
            tb = os.path.join(E.OUT, 'logs',
                              'GATE_FAILURE_%s__%s.log' % (dsid, algo))
            io.open(tb, 'w', encoding='utf-8').write(str(exc) + S.NEWLINE)
            say('HARD GATE FAILURE %s %s :: %s' % (dsid, algo, exc))
            prog(dsid, algo, 'GATE_FAILURE', str(exc)[:160])
            return 4
        except Exception as exc:                                 # noqa: BLE001
            import traceback
            tb = os.path.join(E.OUT, 'logs',
                              'FAILURE_%s__%s.log' % (dsid, algo))
            io.open(tb, 'w', encoding='utf-8').write(traceback.format_exc())
            say('FAILED %s %s :: %s: %s' % (dsid, algo, type(exc).__name__, exc))
            prog(dsid, algo, 'FAILED', '%s: %s' % (type(exc).__name__, exc))
            continue

        S.write_atomic(E.ck_path(dsid, algo), json.dumps(bundle, indent=1))
        back = json.load(io.open(E.ck_path(dsid, algo), encoding='utf-8'))
        assert back['audit_13A_pass'] is True
        assert back['audit_13B_hard_gate_pass'] is True
        assert back['n_features'] == len(back['feature_names'])
        assert os.path.exists(E.npz_path(dsid, algo)), 'npz missing'
        import numpy as np
        z = np.load(E.npz_path(dsid, algo), allow_pickle=True)
        assert z['values'].shape[0] == back['n_test_rows']
        assert z['importance'].shape == (back['n_features'], 3)
        S.write_atomic(E.done_path(dsid, algo),
                       time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
                       + S.NEWLINE)
        done_here += 1
        say('COMPLETE %s %s  %.1fs  %s  13A=PASS 13B=PASS diff=%.2e'
            % (dsid, algo, bundle['wall_seconds'],
               bundle['explainer']['resolved_explainer_class'],
               bundle['audit_13B_max_abs_diff']))
        prog(dsid, algo, 'COMPLETE', '%.1fs' % bundle['wall_seconds'])

        rss = own_rss_mb()
        if rss > RSS_LIMIT_MB or done_here >= CELLS_PER_WORKER:
            say('RECYCLE shard %d after %d cell(s), rss=%.0fMB - exiting '
                'cleanly between cells' % (shard, done_here, rss))
            prog(dsid, algo, 'RECYCLE', 'rss=%.0fMB' % rss)
            return 0
    say('shard %d finished' % shard)
    return 0


if __name__ == '__main__':
    sys.exit(main())
