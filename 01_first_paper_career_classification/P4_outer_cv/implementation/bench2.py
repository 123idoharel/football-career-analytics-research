# -*- coding: utf-8 -*-
"""Concurrency re-benchmark on REPRESENTATIVE remaining work.  SCHEDULING ONLY.

Workload is weighted like the remaining E08 fits (RF ~72%, XGB ~24%, MLP ~4%) and is
drawn from the larger DEF/MID/FWD datasets that dominate the remaining runtime - not
from the small GK cells.

Frozen and NOT varied: RF n_jobs, XGB n_jobs, all MLP settings, epochs, grids, seeds,
folds, SMOTE, weighting, feature selection, configuration order, tuning objective.
The ONLY variable is how many independent worker processes run at once.

usage: python bench2.py child <idx> <nw> <outfile>
       python bench2.py drive
"""
import io
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# (dataset, algorithm, fold, n_configs) - proportioned to the remaining fit mix
WORKLOAD = [('DEF_RS1_5', 'RF', 0, 60),
            ('MID_RS1_3', 'XGB', 0, 20),
            ('FWD_RS1_5', 'MLP', 0, 3)]


def child(idx, nw, outfile):
    import e08_lib as L
    import pipelines as P
    D = L.Data()
    detail, nfits, t0 = [], 0, time.time()
    for dsid, algo, fold, ncfg in WORKLOAD:
        feat, _, _, _ = D.matrix(dsid)
        Xi, yi, _ = D.slice_ids(dsid, D.inner[(dsid, fold)]['INNER_TRAIN'])
        Xv, yv, _ = D.slice_ids(dsid, D.inner[(dsid, fold)]['INNER_VAL'])
        k = D.k_nb[dsid]
        sel = L.enumerate_grid(algo)[:ncfg]       # identical slice at every level
        ts = time.time()
        scores, fails = [], 0
        for gp, cfg, imb in sel:
            try:
                L.seed_everything()
                pipe = P.build_pipeline(algo, cfg, imb, k, feat)
                P.fit_pipeline(pipe, Xi, yi, algo, imb)
                pr = pipe.predict_proba(Xv)
                scores.append((gp, round(L.macro_roc_auc_ovr(yv, pr), 12)))
                del pipe
                if algo == 'MLP':
                    try:
                        import keras
                        keras.backend.clear_session()
                    except Exception:
                        pass
            except Exception as e:
                fails += 1
                scores.append((gp, 'FAIL:%s' % type(e).__name__))
        el = time.time() - ts
        nfits += len(sel)
        detail.append({'dataset_id': dsid, 'algorithm': algo, 'n_fits': len(sel),
                       'seconds': el, 'sec_per_fit': el / len(sel),
                       'failures': fails, 'scores': scores})
    out = {'worker': idx, 'n_workers': nw, 'n_fits': nfits,
           'wall_seconds': time.time() - t0, 'detail': detail}
    try:
        import psutil
        out['peak_rss_mb'] = psutil.Process().memory_info().rss / 1e6
    except Exception:
        out['peak_rss_mb'] = None
    io.open(outfile, 'w', encoding='utf-8').write(json.dumps(out))
    return 0


def drive():
    import psutil
    bdir = os.path.join(os.path.dirname(HERE), 'audit', 'bench2')
    if not os.path.isdir(bdir):
        os.makedirs(bdir)
    env = dict(os.environ)
    env.update({'PYTHONHASHSEED': '42', 'TF_CPP_MIN_LOG_LEVEL': '3',
                'CUDA_VISIBLE_DEVICES': '-1'})
    levels = [int(x) for x in os.environ.get('BENCH2_LEVELS', '2,3,4').split(',')]
    res = []
    for nw in levels:
        fs = [os.path.join(bdir, 'w%d_of_%d.json' % (i, nw)) for i in range(nw)]
        for f in fs:
            if os.path.exists(f):
                os.remove(f)
        sw0 = psutil.swap_memory().used
        cpu, free, rss = [], [], []
        t0 = time.time()
        ps = [subprocess.Popen(
            [sys.executable, os.path.abspath(__file__), 'child', str(i), str(nw), f],
            cwd=HERE, env=env, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL) for i, f in enumerate(fs)]
        while any(p.poll() is None for p in ps):
            try:
                cpu.append(psutil.cpu_percent(interval=1.0))
                vm = psutil.virtual_memory()
                free.append(vm.available / 1e9)
                alive = [psutil.Process(p.pid) for p in ps if p.poll() is None]
                rss.append(sum(a.memory_info().rss for a in alive) / 1e6)
            except Exception:
                time.sleep(1.0)
        wall = time.time() - t0
        sw1 = psutil.swap_memory().used
        per = [json.load(io.open(f, encoding='utf-8')) for f in fs
               if os.path.exists(f)]
        tf = sum(p['n_fits'] for p in per)
        nfail = sum(d['failures'] for p in per for d in p['detail'])
        rec = {'n_workers': nw, 'wall_seconds': wall, 'total_fits': tf,
               'fits_per_hour': tf / wall * 3600.0 if wall else 0,
               'mean_cpu_percent': sum(cpu) / len(cpu) if cpu else None,
               'min_free_ram_gb': min(free) if free else None,
               'peak_total_rss_mb': max(rss) if rss else None,
               'swap_growth_gb': (sw1 - sw0) / 1e9,
               'failures': nfail,
               'per_worker_rss_mb': [p.get('peak_rss_mb') for p in per],
               'sig': json.dumps([d['scores'] for d in per[0]['detail']],
                                 sort_keys=True) if per else None,
               'per_algo_sec_per_fit': {d['algorithm']: round(d['sec_per_fit'], 3)
                                        for d in (per[0]['detail'] if per else [])}}
        res.append(rec)
        print('  workers=%d wall=%6.1fs fits=%-4d fits/h=%7.0f cpu=%3.0f%% '
              'minFree=%.2fGB peakRSS=%5.0fMB swapGrow=%+.2fGB fails=%d'
              % (nw, wall, tf, rec['fits_per_hour'], rec['mean_cpu_percent'] or 0,
                 rec['min_free_ram_gb'] or 0, rec['peak_total_rss_mb'] or 0,
                 rec['swap_growth_gb'], nfail))
        print('       sec/fit %s' % rec['per_algo_sec_per_fit'])
        time.sleep(5)

    sigs = set(r['sig'] for r in res if r['sig'])
    best = max(r['fits_per_hour'] for r in res)
    SAFE_FREE_GB = 0.8
    SAFE_SWAP_GB = 2.0
    ok = [r for r in res
          if r['fits_per_hour'] >= 0.95 * best
          and (r['min_free_ram_gb'] or 0) >= SAFE_FREE_GB
          and r['swap_growth_gb'] <= SAFE_SWAP_GB
          and r['failures'] == 0]
    chosen = min([r['n_workers'] for r in ok]) if ok else min(
        [r['n_workers'] for r in res])
    out = {'purpose': 'concurrency re-benchmark on representative remaining work',
           'scheduling_only': True,
           'frozen_and_unchanged': ['RF n_jobs=-1', 'XGB n_jobs=-1',
                                    'all MLP settings', 'epochs=100', 'grids',
                                    'seeds', 'folds', 'inner splits', 'SMOTE k',
                                    'weighting', 'feature selection',
                                    'configuration order', 'tuning objective'],
           'workload': [{'dataset_id': w[0], 'algorithm': w[1], 'fold': w[2],
                         'n_configs': w[3]} for w in WORKLOAD],
           'workload_rationale': 'weighted like the remaining fit mix (RF ~72%, '
                                 'XGB ~24%, MLP ~4%) and drawn from the larger '
                                 'DEF/MID/FWD datasets that dominate remaining '
                                 'runtime',
           'levels': res,
           'output_identical_across_levels': len(sigs) == 1,
           'n_distinct_score_signatures': len(sigs),
           'safety_thresholds': {'min_free_ram_gb': SAFE_FREE_GB,
                                 'max_swap_growth_gb': SAFE_SWAP_GB,
                                 'max_failures': 0},
           'chosen_n_workers': chosen,
           'selection_rule': 'the LOWEST concurrency within 5% of the best measured '
                             'throughput that also keeps free RAM above 0.8 GB, swap '
                             'growth under 2 GB, and zero failures'}
    io.open(os.path.join(os.path.dirname(HERE), 'audit',
                         'CONCURRENCY_BENCHMARK_2.json'), 'w',
            encoding='utf-8').write(json.dumps(out, indent=2) + '\n')
    print()
    print('  output identical across levels : %s (%d signatures)'
          % (len(sigs) == 1, len(sigs)))
    print('  CHOSEN n_workers               : %d' % chosen)
    return 0


if __name__ == '__main__':
    sys.exit(child(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
             if sys.argv[1] == 'child' else drive())
