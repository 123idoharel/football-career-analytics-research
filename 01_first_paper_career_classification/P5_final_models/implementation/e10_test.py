# -*- coding: utf-8 -*-
"""E10 step (e)-(f): THE SINGLE SEALED-TEST EVALUATION.

This is a separate module on purpose. The pre-TEST code cannot reach it, and it
refuses to run unless `e10_gate.py` has already returned PASS for the current
artefacts - it re-runs that gate itself rather than trusting a stored verdict.

It evaluates each of the 64 final models on the TEST rows of its dataset exactly
once, computes every PLAN 14.2 metric and the confusion matrix, and appends one
row per cell to the WRITE-ONCE `test_evaluation_log.csv`. If that log already
holds a row for a cell, this script refuses to evaluate that cell again - a
second evaluation is structurally detectable and is a stop, not an option.

After this runs: no model is retrained, retuned, altered, reselected or
re-evaluated. Every later step reads the stored predictions.
"""
import csv
import glob
import io
import json
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e10_lib as E                                                  # noqa: E402
import e08_lib as L                                                  # noqa: E402
import common as C                                                   # noqa: E402

PRED = os.path.join(E.OUT, 'predictions')
CM = os.path.join(E.OUT, 'confusion_matrices')
LOGFILE = os.path.join(E.OUT, 'test_evaluation_log.csv')
for _d in (PRED, CM):
    if not os.path.isdir(_d):
        os.makedirs(_d)

CLASS_NAMES = ['Regular', 'Elite', 'Superstar']
NEWLINE = chr(10)


def run_gate():
    """Re-run the pre-TEST gate. The seal opens only on a fresh PASS."""
    r = subprocess.run([sys.executable, os.path.join(HERE, 'e10_gate.py')],
                       cwd=E.RUN, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    return r.returncode, (r.stdout or '').strip().split('\n')[-1]


def already_logged():
    if not os.path.exists(LOGFILE):
        return set()
    with io.open(LOGFILE, encoding='utf-8-sig', newline='') as fh:
        return set((r['dataset_id'], r['algorithm']) for r in csv.DictReader(fh))


def append_log(row, cols):
    new = not os.path.exists(LOGFILE)
    with io.open(LOGFILE, 'a', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator='\n',
                           extrasaction='ignore')
        if new:
            w.writeheader()
        w.writerow(row)


def main():
    print('=' * 92)
    print('E10 (e)-(f)  THE SINGLE SEALED-TEST EVALUATION')
    print('=' * 92)

    code, verdict = run_gate()
    print('\npre-TEST gate re-run: exit %d :: %s' % (code, verdict))
    if code != 0:
        print('\nREFUSING TO OPEN THE SEAL: the pre-TEST gate did not pass.')
        return 2

    done = already_logged()
    if done:
        print('\ntest_evaluation_log.csv already holds %d row(s). Those cells '
              'have been evaluated and will NOT be evaluated again.' % len(done))

    import joblib
    F = E.FinalData()
    bycls_rows, macro_rows, undef_rows, log_cols = [], [], [], [
        'utc', 'dataset_id', 'algorithm', 'config_id', 'n_test_rows',
        'sha256_of_predictions']
    gate_cm, gate_prob = [], []
    n_eval = 0

    for dsid, algo in E.all_units():
        if (dsid, algo) in done:
            continue
        b = json.load(io.open(E.ck_path(dsid, algo), encoding='utf-8'))
        pipe = joblib.load(os.path.join(E.MODELDIR, '%s_%s.joblib'
                                        % (dsid, algo)))

        # ---- the TEST rows of THIS dataset, canonical order
        test_ids = C.canonical_ids(F.d.test[dsid])
        assert set(test_ids) == set(F.d.test[dsid]), 'test id set mismatch'
        assert not (set(test_ids) & set(F.train_ids(dsid))), \
            '%s: TEST and TRAIN overlap' % dsid
        Xte, yte, ids_out = F.d.slice_ids(dsid, test_ids)
        assert list(ids_out) == list(test_ids), 'canonical order not preserved'
        assert len(set(ids_out)) == len(ids_out), 'duplicate test row'

        # ---------------------------------------- the ONE evaluation, ever
        y_pred = pipe.predict(Xte)
        y_proba = np.asarray(pipe.predict_proba(Xte))

        # ---- the frozen dtype-aware numerical-integrity gate
        est = pipe.named_steps.get('model')
        classes = list(getattr(est, 'classes_', []))
        tol = max(1e-9, 10 * np.finfo(y_proba.dtype).eps)
        rs = np.abs(y_proba.sum(axis=1) - 1.0)
        gate = {'dataset_id': dsid, 'algorithm': algo,
                'dtype': str(y_proba.dtype), 'tol': tol,
                'max_abs_rowsum_minus_1': float(rs.max()),
                'rowsums_within_tol': bool(np.all(rs <= tol)),
                'all_finite': bool(np.all(np.isfinite(y_proba))),
                'ge_minus_tol': bool(np.all(y_proba >= -tol)),
                'le_1_plus_tol': bool(np.all(y_proba <= 1.0 + tol)),
                'classes_is_0_1_2': classes == [0, 1, 2]}
        gate['pass'] = all(gate[k] for k in ('rowsums_within_tol', 'all_finite',
                                             'ge_minus_tol', 'le_1_plus_tol',
                                             'classes_is_0_1_2'))
        gate_prob.append(gate)
        assert gate['pass'], (
            'NUMERICAL INTEGRITY GATE FAILED for %s %s: %s. The gate must never '
            'alter a prediction - not renormalized, not clipped, not rounded.'
            % (dsid, algo, gate))

        # ---- metrics, PLAN 14.2
        met, undef = L.full_metrics(yte, y_pred, y_proba)
        from sklearn.metrics import confusion_matrix
        cm = confusion_matrix(yte, y_pred, labels=[0, 1, 2])

        # ---- persist predictions
        prows = []
        for i, wid in enumerate(ids_out):
            prows.append({'wyscout_id': wid, 'position': b['position'],
                          'horizon': b['horizon'], 'algorithm': algo,
                          'y_true': int(yte[i]), 'y_pred': int(y_pred[i]),
                          'p_Regular': '%.12g' % y_proba[i, 0],
                          'p_Elite': '%.12g' % y_proba[i, 1],
                          'p_Superstar': '%.12g' % y_proba[i, 2]})
        pcols = ['wyscout_id', 'position', 'horizon', 'algorithm', 'y_true',
                 'y_pred', 'p_Regular', 'p_Elite', 'p_Superstar']
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=pcols, lineterminator='\n')
        w.writeheader()
        for r in prows:
            w.writerow(r)
        txt = buf.getvalue()
        E.write_atomic(os.path.join(PRED, '%s_%s_test_pred.csv' % (dsid, algo)),
                       txt)
        import hashlib
        sha = hashlib.sha256(txt.encode('utf-8')).hexdigest()

        # ---- confusion matrix
        cbuf = io.StringIO()
        cw = csv.writer(cbuf, lineterminator='\n')
        cw.writerow([''] + ['pred_%s' % c for c in CLASS_NAMES])
        for i, c in enumerate(CLASS_NAMES):
            cw.writerow(['true_%s' % c] + [int(x) for x in cm[i]])
        E.write_atomic(os.path.join(CM, '%s_%s.csv' % (dsid, algo)),
                       cbuf.getvalue())
        gate_cm.append({'dataset_id': dsid, 'algorithm': algo,
                        'n_test_rows': len(ids_out),
                        'cm_total': int(cm.sum())})

        # ---- metric rows, in the DOCUMENTED E10 schema
        #   test_metrics_by_class.csv : dataset_id, algorithm, metric, class,
        #                               value, n_support
        #   test_metrics_macro.csv    : dataset_id, algorithm, metric, value
        # `support_<class>` is a COUNT, not a metric - PLAN 14.2 requires support
        # printed BESIDE every per-class value - so it becomes the n_support
        # column instead of a metric row of its own.
        support = {c: met.get('support_%s' % c) for c in CLASS_NAMES}
        for k, v in sorted(met.items()):
            if k.startswith('support_'):
                continue
            if k == 'accuracy':
                macro_rows.append({'dataset_id': dsid, 'algorithm': algo,
                                   'metric': 'accuracy', 'value': v})
                continue
            base, _, tail = k.rpartition('_')
            if tail == 'macro':
                macro_rows.append({'dataset_id': dsid, 'algorithm': algo,
                                   'metric': base, 'value': v})
            else:
                bycls_rows.append({'dataset_id': dsid, 'algorithm': algo,
                                   'metric': base, 'class': tail, 'value': v,
                                   'n_support': support.get(tail)})
        # full_metrics returns (metric, class, reason) triples
        for mname, mcls, reason in undef:
            undef_rows.append({'dataset_id': dsid, 'algorithm': algo,
                               'metric': mname, 'class': mcls,
                               'reason': reason})

        append_log({'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                    'dataset_id': dsid, 'algorithm': algo,
                    'config_id': b['final_config_id'],
                    'n_test_rows': len(ids_out),
                    'sha256_of_predictions': sha}, log_cols)
        n_eval += 1
        print('  evaluated %-14s %-7s  n_test=%-4d  %s  macro_auc=%.4f'
              % (dsid, algo, len(ids_out), b['final_config_id'],
                 met.get('roc_auc_macro', float('nan'))))

    # ---- the DOCUMENTED E10 metric outputs
    def wcsv(path, cols, rows):
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=cols, lineterminator=NEWLINE,
                           extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)
        E.write_atomic(path, buf.getvalue())

    ORDER = {'precision': 0, 'recall': 1, 'f1': 2, 'roc_auc': 3,
             'average_precision': 4, 'accuracy': 5}
    CORD = {'Regular': 0, 'Elite': 1, 'Superstar': 2}
    bycls_rows.sort(key=lambda r: (C.DATASETS.index(r['dataset_id']),
                                   E.ALGOS.index(r['algorithm']),
                                   ORDER.get(r['metric'], 9),
                                   CORD.get(r['class'], 9)))
    macro_rows.sort(key=lambda r: (C.DATASETS.index(r['dataset_id']),
                                   E.ALGOS.index(r['algorithm']),
                                   ORDER.get(r['metric'], 9)))
    if bycls_rows:
        wcsv(os.path.join(E.OUT, 'test_metrics_by_class.csv'),
             ['dataset_id', 'algorithm', 'metric', 'class', 'value',
              'n_support'], bycls_rows)
    if macro_rows:
        wcsv(os.path.join(E.OUT, 'test_metrics_macro.csv'),
             ['dataset_id', 'algorithm', 'metric', 'value'], macro_rows)
    wcsv(os.path.join(E.OUT, 'undefined_metric_folds_e10.csv'),
         ['dataset_id', 'algorithm', 'metric', 'class', 'reason'], undef_rows)

    # ---- TABLE D, the paper-ready view
    idx = {}
    for r in bycls_rows:
        idx[(r['dataset_id'], r['algorithm'], r['metric'], r['class'])] = r
    for r in macro_rows:
        idx[(r['dataset_id'], r['algorithm'], r['metric'], 'macro')] = r
    td = []
    for d in C.DATASETS:
        for a in E.ALGOS:
            for cl in CLASS_NAMES + ['macro']:
                row = {'dataset_id': d, 'algorithm': a, 'class': cl}
                got = False
                for m in ('precision', 'recall', 'f1', 'roc_auc',
                          'average_precision'):
                    r = idx.get((d, a, m, cl))
                    if r is not None:
                        got = True
                        row[m] = r['value']
                        if cl != 'macro':
                            row['n_support'] = r.get('n_support')
                if got:
                    td.append(row)
    if td:
        wcsv(os.path.join(E.OUT, 'TABLE_D_test_performance.csv'),
             ['dataset_id', 'algorithm', 'class', 'precision', 'recall', 'f1',
              'roc_auc', 'average_precision', 'n_support'], td)
    E.write_atomic(os.path.join(E.RUN, 'audit',
                                'E10_PROBABILITY_INTEGRITY.json'),
                   json.dumps({'all_pass': all(g['pass'] for g in gate_prob),
                               'n_cells': len(gate_prob),
                               'cells': gate_prob}, indent=1))
    print('\nevaluated %d cell(s) this run; test_evaluation_log.csv now holds %d '
          'row(s)' % (n_eval, len(already_logged())))
    print('probability-integrity gate: %d/%d cells PASS'
          % (sum(1 for g in gate_prob if g['pass']), len(gate_prob)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
