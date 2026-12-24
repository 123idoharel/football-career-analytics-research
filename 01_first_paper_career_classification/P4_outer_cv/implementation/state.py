# -*- coding: utf-8 -*-
"""EXECUTION_STATE.json - reconcile expected vs realized work from the checkpoints."""
import glob
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e08_lib as L
import common as C
import e08_worker as W

OUT = os.path.join(L.RUN, 'e08_outer_cv')
CK = os.path.join(OUT, 'checkpoints')


def scan(validate=True):
    D, cells = L.all_cells()
    exp_fits = sum(L.GRID_SIZE[a] for _, a, _ in cells)
    st = {'generated_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
          'representation_id': 'RAW',
          'cells_expected': len(cells),
          'tuning_fits_expected': exp_fits,
          'outer_refits_expected': len(cells),
          'total_models_expected': exp_fits + len(cells)}
    complete, partial, corrupt, failed = [], [], [], []
    fits_done = 0
    by_algo = {a: {'expected': 0, 'complete': 0} for a in C.ALGOS}
    by_ds = {}
    for dsid, algo, fold in cells:
        by_algo[algo]['expected'] += 1
        by_ds.setdefault(dsid, {'expected': 0, 'complete': 0})
        by_ds[dsid]['expected'] += 1
        k = W.cell_key(dsid, algo, fold)
        bp, dp = W.bundle_path(k), W.done_path(k)
        if os.path.exists(dp) and os.path.exists(bp):
            if validate:
                try:
                    b = json.load(io.open(bp, encoding='utf-8'))
                    ok, why = W.validate_bundle(b, dsid, algo, fold)
                except Exception as e:
                    ok, why = False, 'unreadable: %s' % e
                if ok:
                    complete.append(k)
                    fits_done += b['n_configs_evaluated']
                    by_algo[algo]['complete'] += 1
                    by_ds[dsid]['complete'] += 1
                else:
                    corrupt.append({'cell': k, 'reason': why})
            else:
                complete.append(k)
                fits_done += L.GRID_SIZE[algo]
                by_algo[algo]['complete'] += 1
                by_ds[dsid]['complete'] += 1
        elif os.path.exists(bp):
            partial.append(k)
    for f in glob.glob(os.path.join(OUT, 'logs', 'FAILURE_*.log')):
        failed.append(os.path.basename(f)[8:-4])
    failed = sorted(set(failed) - set(complete))

    st.update({
        'cells_complete_valid': len(complete),
        'cells_incomplete': len(cells) - len(complete),
        'cells_partial_bundle_no_marker': len(partial),
        'cells_corrupt': len(corrupt),
        'corrupt_detail': corrupt[:20],
        'cells_failed_with_log': len(failed),
        'failed_detail': failed[:20],
        'tuning_fits_completed': fits_done,
        'outer_refits_completed': len(complete),
        'total_models_completed': fits_done + len(complete),
        'pct_cells': round(100.0 * len(complete) / len(cells), 3),
        'pct_fits': round(100.0 * fits_done / exp_fits, 3),
        'by_algorithm': by_algo,
        'by_dataset': by_ds,
        'reconciles': (len(complete) == len(cells)
                       and fits_done == exp_fits
                       and not corrupt and not partial),
    })
    return st


if __name__ == '__main__':
    quick = '--quick' in sys.argv
    st = scan(validate=not quick)
    io.open(os.path.join(L.RUN, 'EXECUTION_STATE.json'), 'w', encoding='utf-8',
            newline='').write(json.dumps(st, indent=2) + '\n')
    print('cells %d/%d (%.2f%%)   tuning fits %d/%d (%.2f%%)   refits %d/%d'
          % (st['cells_complete_valid'], st['cells_expected'], st['pct_cells'],
             st['tuning_fits_completed'], st['tuning_fits_expected'], st['pct_fits'],
             st['outer_refits_completed'], st['outer_refits_expected']))
    print('partial %d  corrupt %d  failed %d  reconciles %s'
          % (st['cells_partial_bundle_no_marker'], st['cells_corrupt'],
             st['cells_failed_with_log'], st['reconciles']))
    for a in C.ALGOS:
        print('   %-7s %4d/%4d' % (a, st['by_algorithm'][a]['complete'],
                                   st['by_algorithm'][a]['expected']))
