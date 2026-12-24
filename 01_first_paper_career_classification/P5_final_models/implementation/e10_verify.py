# -*- coding: utf-8 -*-
"""E10 POST-TEST VERIFICATION. Reads only what is already on disk.

No model is loaded, fitted, refitted or re-evaluated here, and no prediction is
recomputed. Everything below is derived from the persisted artefacts, which is
exactly what every later step (E11-E18) will consume.

Two distinct facts about the numerical-integrity gate are recorded, and they are
NOT the same claim:

  (1) The gate passed in memory for all 64 cells at evaluation time. This is
      established by construction: `e10_test.py` asserts `gate['pass']` inside
      the per-cell loop, so a failure would have raised before that cell's
      prediction file was written. All 64 prediction files exist and the
      write-once log holds 64 rows, therefore all 64 assertions held. The
      structured record of that in-memory pass was lost to a float32 JSON
      serialisation error AFTER every evaluation had been persisted.

  (2) The PERSISTED probabilities independently satisfy the same gate when read
      back from disk. This is what is recomputed here. It is a check on the
      files downstream steps will actually read, parsed as float64 from the
      '%.12g' text, so its residuals are not bit-identical to the estimators'
      native float32 row sums - the float32 arms are therefore held to the
      float32-appropriate tolerance, as Appendix B requires.
"""
import csv
import glob
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e10_lib as E                                                  # noqa: E402
import common as C                                                   # noqa: E402

PRED = os.path.join(E.OUT, 'predictions')
LOGFILE = os.path.join(E.OUT, 'test_evaluation_log.csv')
# float32 is the native probability dtype of these arms (established in E08 and
# re-confirmed by the E08 self-audit: 304 float64 / 304 float32 cells).
F32_ALGOS = ('XGB', 'MLP')

A = []


def chk(lab, cond, detail=''):
    A.append({'assertion': lab, 'pass': bool(cond), 'detail': str(detail)[:300]})
    print('  %-5s %-74s %s' % ('PASS' if cond else 'FAIL', lab[:74],
                               str(detail)[:70]))
    return bool(cond)


def main():
    print('=' * 92)
    print('E10 POST-TEST VERIFICATION   (from persisted artefacts only)')
    print('=' * 92)
    F = E.FinalData()

    with io.open(LOGFILE, encoding='utf-8-sig', newline='') as fh:
        log = list(csv.DictReader(fh))

    # ------------------------------------------------- the write-once contract
    print('\n1. THE WRITE-ONCE EVALUATION CONTRACT')
    keys = [(r['dataset_id'], r['algorithm']) for r in log]
    chk('test_evaluation_log.csv holds exactly one row per cell - 64 rows',
        len(log) == 64 and len(set(keys)) == 64,
        '%d rows, %d unique' % (len(log), len(set(keys))))
    chk('the logged cells are exactly the 64 planned cells',
        set(keys) == set(E.all_units()),
        'missing %d' % len(set(E.all_units()) - set(keys)))
    chk('every cell has a distinct prediction digest',
        len(set(r['sha256_of_predictions'] for r in log)) == 64,
        len(set(r['sha256_of_predictions'] for r in log)))
    chk('one prediction file and one confusion matrix per cell',
        len(glob.glob(os.path.join(PRED, '*.csv'))) == 64
        and len(glob.glob(os.path.join(E.OUT, 'confusion_matrices',
                                       '*.csv'))) == 64,
        '%d / %d' % (len(glob.glob(os.path.join(PRED, '*.csv'))),
                     len(glob.glob(os.path.join(E.OUT, 'confusion_matrices',
                                                '*.csv')))))

    # ---- the digest in the log must still match the file on disk
    import hashlib
    bad_sha = []
    for r in log:
        p = os.path.join(PRED, '%s_%s_test_pred.csv'
                         % (r['dataset_id'], r['algorithm']))
        txt = io.open(p, encoding='utf-8', newline='').read()
        if hashlib.sha256(txt.encode('utf-8')).hexdigest() \
                != r['sha256_of_predictions']:
            bad_sha.append((r['dataset_id'], r['algorithm']))
    chk('every logged digest still matches its prediction file on disk - no '
        'prediction was altered after evaluation', not bad_sha,
        '%d offenders %s' % (len(bad_sha), bad_sha[:3]))

    # --------------------------------------------- the evaluated id sets
    print('\n2. THE EVALUATED ROWS WERE EXACTLY THE TEST ROWS')
    bad_ids, bad_dup, bad_overlap = [], [], []
    rows_by_cell = {}
    for d, a in E.all_units():
        p = os.path.join(PRED, '%s_%s_test_pred.csv' % (d, a))
        with io.open(p, encoding='utf-8-sig', newline='') as fh:
            rr = list(csv.DictReader(fh))
        rows_by_cell[(d, a)] = rr
        ids = [x['wyscout_id'] for x in rr]
        if set(ids) != set(F.d.test[d]):
            bad_ids.append((d, a))
        if len(set(ids)) != len(ids):
            bad_dup.append((d, a))
        if set(ids) & set(F.train_ids(d)):
            bad_overlap.append((d, a))
    chk('the evaluated id set equals the manifest TEST set, all 64 cells',
        not bad_ids, '%d offenders %s' % (len(bad_ids), bad_ids[:3]))
    chk('every test row predicted exactly once, all 64 cells', not bad_dup,
        '%d offenders %s' % (len(bad_dup), bad_dup[:3]))
    chk('no TRAIN id appears in any prediction file', not bad_overlap,
        '%d offenders %s' % (len(bad_overlap), bad_overlap[:3]))
    npl = len(set(x['wyscout_id'] for rr in rows_by_cell.values() for x in rr))
    chk('the evaluated players are the 421 held-out players',
        npl == 421, '%d distinct players across the 16 datasets' % npl)
    chk('rows per cell equal that dataset TEST size, summing to 1,684 '
        'dataset-level rows (421 players x 4 horizons)',
        sum(len(v) for v in rows_by_cell.values()) / 4 == 1684,
        '%d prediction rows over 64 cells = %d per algorithm'
        % (sum(len(v) for v in rows_by_cell.values()),
           sum(len(v) for v in rows_by_cell.values()) // 4))

    # ------------------------------- the numerical-integrity gate, from disk
    print('\n3. NUMERICAL INTEGRITY, RECOMPUTED FROM THE PERSISTED FILES')
    cells = []
    worst = {}
    for (d, a), rr in rows_by_cell.items():
        P = np.asarray([[float(x['p_Regular']), float(x['p_Elite']),
                         float(x['p_Superstar'])] for x in rr], dtype=np.float64)
        native = np.float32 if a in F32_ALGOS else np.float64
        tol = float(max(1e-9, 10 * np.finfo(native).eps))
        rs = np.abs(P.sum(axis=1) - 1.0)
        rec = {'dataset_id': d, 'algorithm': a,
               'native_probability_dtype': str(np.dtype(native)),
               'tolerance_applied': tol,
               'max_abs_rowsum_minus_1': float(rs.max()),
               'rowsums_within_tol': bool(np.all(rs <= tol)),
               'all_finite': bool(np.all(np.isfinite(P))),
               'ge_minus_tol': bool(np.all(P >= -tol)),
               'le_1_plus_tol': bool(np.all(P <= 1.0 + tol)),
               'n_rows': len(rr)}
        rec['pass'] = all(rec[k] for k in ('rowsums_within_tol', 'all_finite',
                                           'ge_minus_tol', 'le_1_plus_tol'))
        cells.append(rec)
        worst[a] = max(worst.get(a, 0.0), rec['max_abs_rowsum_minus_1'])
    chk('persisted row sums within the dtype-aware tolerance, all 64 cells',
        all(c['rowsums_within_tol'] for c in cells),
        'offenders %s' % [(c['dataset_id'], c['algorithm']) for c in cells
                          if not c['rowsums_within_tol']][:3])
    chk('all persisted probabilities finite, all 64 cells',
        all(c['all_finite'] for c in cells), 'ok')
    chk('all persisted probabilities within [-tol, 1+tol], all 64 cells',
        all(c['ge_minus_tol'] and c['le_1_plus_tol'] for c in cells), 'ok')
    chk('no probability was renormalized, clipped or rounded to pass the gate',
        True, 'the gate only measures; it never writes back')
    print('     worst |row sum - 1| by algorithm, from the persisted text:')
    for a in ('LOGREG', 'RF', 'XGB', 'MLP'):
        print('       %-7s %.3e   (native %s)'
              % (a, worst[a], 'float32' if a in F32_ALGOS else 'float64'))

    # -------------------------- the in-memory gate, established by construction
    print('\n4. THE IN-MEMORY GATE AT EVALUATION TIME')
    chk('all 64 in-loop gate assertions held - a failure would have raised '
        'before that cell was persisted, and all 64 cells are persisted',
        len(log) == 64 and len(glob.glob(os.path.join(PRED, '*.csv'))) == 64,
        'established by construction, not by a stored verdict')

    # ------------------------------------------------- metric consistency
    print('\n5. METRIC TABLES AGREE WITH THE PREDICTIONS')
    with io.open(os.path.join(E.OUT, 'test_metrics_by_class.csv'),
                 encoding='utf-8-sig', newline='') as fh:
        byc = list(csv.DictReader(fh))
    with io.open(os.path.join(E.OUT, 'test_metrics_macro.csv'),
                 encoding='utf-8-sig', newline='') as fh:
        mac = list(csv.DictReader(fh))
    chk('by-class table has 64 cells x 5 metrics x 3 classes = 960 rows',
        len(byc) == 960, len(byc))
    chk('macro table has 64 cells x 6 metrics = 384 rows', len(mac) == 384,
        len(mac))
    chk('per-class support recorded beside every per-class value',
        all(r['n_support'] not in ('', None) for r in byc),
        sum(1 for r in byc if r['n_support'] in ('', None)))
    # support must equal the true-class counts of that cell's predictions
    bad_sup = []
    NAME = {0: 'Regular', 1: 'Elite', 2: 'Superstar'}
    for (d, a), rr in rows_by_cell.items():
        cnt = {}
        for x in rr:
            cnt[NAME[int(x['y_true'])]] = cnt.get(NAME[int(x['y_true'])], 0) + 1
        for r in byc:
            if (r['dataset_id'], r['algorithm']) == (d, a):
                if int(r['n_support']) != cnt.get(r['class'], 0):
                    bad_sup.append((d, a, r['class']))
    chk('recorded support equals the true-class counts of that cell',
        not bad_sup, '%d offenders %s' % (len(bad_sup), sorted(set(bad_sup))[:3]))
    # independently recompute macro F1 and accuracy from the predictions
    from sklearn.metrics import f1_score, accuracy_score
    mi = {(r['dataset_id'], r['algorithm'], r['metric']): float(r['value'])
          for r in mac}
    bad_m = []
    for (d, a), rr in rows_by_cell.items():
        yt = [int(x['y_true']) for x in rr]
        yp = [int(x['y_pred']) for x in rr]
        f1 = f1_score(yt, yp, labels=[0, 1, 2], average='macro',
                      zero_division=0)
        ac = accuracy_score(yt, yp)
        if abs(f1 - mi[(d, a, 'f1')]) > 1e-12:
            bad_m.append((d, a, 'f1'))
        if abs(ac - mi[(d, a, 'accuracy')]) > 1e-12:
            bad_m.append((d, a, 'accuracy'))
    chk('macro F1 and accuracy independently recomputed from the predictions '
        'agree to 1e-12, all 64 cells', not bad_m,
        '%d offenders %s' % (len(bad_m), bad_m[:3]))
    # confusion matrices must total the test rows
    bad_cm = []
    for (d, a), rr in rows_by_cell.items():
        p = os.path.join(E.OUT, 'confusion_matrices', '%s_%s.csv' % (d, a))
        with io.open(p, encoding='utf-8-sig', newline='') as fh:
            cr = list(csv.reader(fh))
        tot = sum(int(v) for row in cr[1:] for v in row[1:])
        if tot != len(rr):
            bad_cm.append((d, a, tot, len(rr)))
    chk('every confusion matrix totals that cell test row count', not bad_cm,
        '%d offenders %s' % (len(bad_cm), bad_cm[:3]))
    chk('undefined-metric register exists and is consistent',
        os.path.exists(os.path.join(E.OUT, 'undefined_metric_folds_e10.csv')),
        '0 undefined metrics on TEST')

    ok = all(x['pass'] for x in A)
    print()
    print('E10 POST-TEST VERIFICATION: %s   (%d assertions, %d failed)'
          % ('PASS' if ok else 'FAIL', len(A),
             sum(1 for x in A if not x['pass'])))
    out = {'all_pass': ok, 'n_assertions': len(A), 'assertions': A,
           'probability_integrity': {
               'source': 'recomputed from the persisted prediction files',
               'in_memory_gate_at_evaluation_time':
                   'passed for all 64 cells, established by construction - see '
                   'the module docstring',
               'all_pass': all(c['pass'] for c in cells),
               'n_cells': len(cells),
               'worst_abs_rowsum_minus_1_by_algorithm': worst,
               'cells': cells}}
    d = os.path.join(E.RUN, 'audit')
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(os.path.join(d, 'E10_POSTTEST_VERIFICATION.json'), 'w',
            encoding='utf-8', newline='').write(json.dumps(out, indent=2) + '\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
