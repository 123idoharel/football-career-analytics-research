# -*- coding: utf-8 -*-
"""Process-level concurrency benchmark.  SCHEDULING ONLY.

Every estimator setting stays frozen - RF/XGB n_jobs=-1, MLP epochs=100, the real
grids, the real seeds, real data, real inner splits. The ONLY variable is how many
independent research cells are scheduled at the same time.

usage (child) : python bench_concurrency.py child <worker_idx> <n_workers> <outfile>
usage (driver): python bench_concurrency.py drive
"""
import io
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# a fixed, representative workload per worker: real cells, real configurations.
# Chosen to exercise the three cost-dominant algorithms in realistic proportion.
WORKLOAD = [('DEF_RS1', 'RF', 0, 18),
            ('MID_RS1_5', 'XGB', 0, 6),
            ('FWD_RS1_2', 'MLP', 0, 2)]


def child(idx, nworkers, outfile):
    import e08_lib as L
    import pipelines as P
    import numpy as np
    D = L.Data()
    rows, nfits, t_all = [], 0, time.time()
    for dsid, algo, fold, ncfg in WORKLOAD:
        feat, _, _, _ = D.matrix(dsid)
        Xitr, yitr, _ = D.slice_ids(dsid, D.inner[(dsid, fold)]['INNER_TRAIN'])
        Xiva, yiva, _ = D.slice_ids(dsid, D.inner[(dsid, fold)]['INNER_VAL'])
        k = D.k_nb[dsid]
        plan = L.enumerate_grid(algo)
        # deterministic, worker-independent slice so every concurrency level and every
        # worker fits EXACTLY the same configurations -> outputs are comparable
        sel = plan[:ncfg]
        t0 = time.time()
        scores = []
        for gp, cfg, imb in sel:
            L.seed_everything()
            pipe = P.build_pipeline(algo, cfg, imb, k, feat)
            P.fit_pipeline(pipe, Xitr, yitr, algo, imb)
            pr = pipe.predict_proba(Xiva)
            scores.append((gp, round(L.macro_roc_auc_ovr(yiva, pr), 12)))
        el = time.time() - t0
        nfits += len(sel)
        rows.append({'dataset_id': dsid, 'algorithm': algo, 'n_fits': len(sel),
                     'seconds': el, 'sec_per_fit': el / len(sel),
                     'scores': scores})
    out = {'worker': idx, 'n_workers': nworkers, 'n_fits': nfits,
           'wall_seconds': time.time() - t_all, 'detail': rows}
    try:
        import psutil
        out['peak_rss_mb'] = psutil.Process().memory_info().rss / 1e6
    except Exception:
        out['peak_rss_mb'] = None
    io.open(outfile, 'w', encoding='utf-8', newline='').write(
        json.dumps(out, ensure_ascii=False))
    return 0


def drive():
    try:
        import psutil
    except Exception:
        psutil = None
    bdir = os.path.join(os.path.dirname(HERE), 'audit', 'bench')
    if not os.path.isdir(bdir):
        os.makedirs(bdir)
    env = dict(os.environ)
    env['PYTHONHASHSEED'] = '42'
    env['TF_CPP_MIN_LOG_LEVEL'] = '3'
    env['CUDA_VISIBLE_DEVICES'] = '-1'
    results = []
    import os as _os
    LEVELS = [int(x) for x in _os.environ.get('BENCH_LEVELS','1,2,3,4').split(',')]
    for nw in LEVELS:
        files = [os.path.join(bdir, 'w%d_of_%d.json' % (i, nw)) for i in range(nw)]
        for f in files:
            if os.path.exists(f):
                os.remove(f)
        cpu_s, rss_s = [], []
        t0 = time.time()
        procs = [subprocess.Popen(
            [sys.executable, os.path.abspath(__file__), 'child', str(i), str(nw), f],
            cwd=HERE, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for i, f in enumerate(files)]
        while any(p.poll() is None for p in procs):
            if psutil:
                try:
                    cpu_s.append(psutil.cpu_percent(interval=1.0))
                    rss_s.append(sum(
                        pr.memory_info().rss for pr in
                        [psutil.Process(p.pid) for p in procs if p.poll() is None]
                    ) / 1e6)
                except Exception:
                    time.sleep(1.0)
            else:
                time.sleep(1.0)
        wall = time.time() - t0
        per = [json.load(io.open(f, encoding='utf-8')) for f in files
               if os.path.exists(f)]
        tot_fits = sum(p['n_fits'] for p in per)
        fph = tot_fits / wall * 3600.0 if wall else 0
        rec = {'n_workers': nw, 'wall_seconds': wall, 'total_fits': tot_fits,
               'fits_per_hour': fph,
               'mean_cpu_percent': (sum(cpu_s) / len(cpu_s)) if cpu_s else None,
               'peak_total_rss_mb': max(rss_s) if rss_s else None,
               'per_worker_rss_mb': [p.get('peak_rss_mb') for p in per],
               'scores_signature': json.dumps(
                   per[0]['detail'] and [d['scores'] for d in per[0]['detail']],
                   sort_keys=True) if per else None}
        results.append(rec)
        print('  workers=%d  wall=%6.1fs  fits=%3d  fits/h=%8.0f  cpu=%s%%  '
              'peakRSS=%sMB' % (nw, wall, tot_fits, fph,
                                ('%.0f' % rec['mean_cpu_percent'])
                                if rec['mean_cpu_percent'] else 'n/a',
                                ('%.0f' % rec['peak_total_rss_mb'])
                                if rec['peak_total_rss_mb'] else 'n/a'))

    # output reproducibility at fixed estimator configuration
    sigs = set(r['scores_signature'] for r in results if r['scores_signature'])
    identical = (len(sigs) == 1)
    base = results[0]['fits_per_hour']
    best = max(r['fits_per_hour'] for r in results)
    # the LOWEST concurrency within 5% of the best measured throughput
    chosen = min([r['n_workers'] for r in results
                  if r['fits_per_hour'] >= 0.95 * best] or [1])
    out = {'workload': [{'dataset_id': w[0], 'algorithm': w[1], 'fold': w[2],
                         'n_configs': w[3]} for w in WORKLOAD],
           'frozen_and_unchanged': ['RF n_jobs=-1', 'XGB n_jobs=-1',
                                    'MLP epochs=100 and all MLP settings',
                                    'grids', 'seeds', 'inner splits', 'SMOTE k'],
           'levels': results,
           'speedup_vs_1_worker': {str(r['n_workers']): r['fits_per_hour'] / base
                                   for r in results},
           'output_identical_across_concurrency_levels': identical,
           'n_distinct_score_signatures': len(sigs),
           'chosen_n_workers': chosen,
           'selection_rule': ('the LOWEST concurrency whose measured throughput is '
                              'within 5% of the best observed, so as not to create '
                              'oversubscription or memory pressure for no gain')}
    io.open(os.path.join(os.path.dirname(HERE), 'audit', 'CONCURRENCY_BENCHMARK.json'),
            'w', encoding='utf-8', newline='').write(
        json.dumps(out, indent=2, ensure_ascii=False) + '\n')
    print()
    print('  output identical across all concurrency levels : %s  (%d distinct '
          'signatures)' % (identical, len(sigs)))
    print('  speedup vs 1 worker : %s'
          % {k: round(v, 2) for k, v in out['speedup_vs_1_worker'].items()})
    print('  CHOSEN n_workers    : %d' % chosen)
    return 0


if __name__ == '__main__':
    if sys.argv[1] == 'child':
        sys.exit(child(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]))
    sys.exit(drive())
