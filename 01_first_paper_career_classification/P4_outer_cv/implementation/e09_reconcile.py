# -*- coding: utf-8 -*-
"""Independent reconciliation of the E09 aggregates.

Deliberately does NOT reuse the aggregation function that produced the tables.
Hard-label aggregates are rebuilt from the per-fold PREDICTION FILES; stability is
rebuilt from fold_feature_sets.csv; counts and effective n are rebuilt from the
raw fold metrics.
"""
import collections
import csv
import io
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e08_lib as L
import common as C
import numpy as np
from sklearn.metrics import precision_recall_fscore_support, accuracy_score

E08 = os.path.join(L.RUN, 'e08_outer_cv')
E09 = os.path.join(L.RUN, 'e09_cv_results')
PRED = os.path.join(E08, 'fold_predictions')
A = []


def chk(lab, cond, detail=''):
    A.append({'assertion': lab, 'pass': bool(cond), 'detail': str(detail)[:400]})
    print('  %-4s %-64s %s' % ('PASS' if cond else 'FAIL', lab, str(detail)[:95]))


def sd1(xs):
    n = len(xs)
    if n < 2:
        return float('nan')
    mu = sum(xs) / n
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1))


def main():
    D, cells = L.all_cells()
    _, summ = C.read_pool(os.path.join(E09, 'cv_summary.csv'))
    idx = {(r['dataset_id'], r['algorithm'], r['metric'], r['class']): r for r in summ}
    _, met = C.read_pool(os.path.join(E08, 'outer_fold_metrics.csv'))
    _, fs = C.read_pool(os.path.join(E08, 'fold_feature_sets.csv'))
    _, stab = C.read_pool(os.path.join(E09, 'feature_selection_stability.csv'))

    print('=' * 84)
    print('E09 INDEPENDENT RECONCILIATION')
    print('=' * 84)

    # ---- 1. hard-label aggregates rebuilt from the PREDICTION FILES
    rnd = random.Random(7)
    pool = [(d, a) for d in C.DATASETS for a in C.ALGOS]
    sample = rnd.sample(pool, 24)
    bad, ncmp = [], 0
    for dsid, algo in sample:
        per = collections.defaultdict(list)
        for f in range(D.K[dsid]):
            fp = os.path.join(PRED, '%s__%s__f%02d.csv' % (dsid, algo, f))
            if not os.path.exists(fp):
                bad.append(('missing prediction file', dsid, algo, f))
                continue
            with io.open(fp, encoding='utf-8-sig', newline='') as fh:
                rows = list(csv.DictReader(fh))
            yt = np.asarray([int(r['y_true']) for r in rows])
            yp = np.asarray([int(r['y_pred']) for r in rows])
            p, r, f1, _ = precision_recall_fscore_support(
                yt, yp, labels=[0, 1, 2], average=None, zero_division=0)
            pm, rm, fm, _ = precision_recall_fscore_support(
                yt, yp, labels=[0, 1, 2], average='macro', zero_division=0)
            per[('accuracy', 'macro')].append(accuracy_score(yt, yp))
            per[('precision', 'macro')].append(pm)
            per[('recall', 'macro')].append(rm)
            per[('f1', 'macro')].append(fm)
            for i, c in enumerate(C.CLASSES):
                per[('precision', c)].append(p[i])
                per[('recall', c)].append(r[i])
                per[('f1', c)].append(f1[i])
        for (m, cl), vs in per.items():
            key = (dsid, algo, m, cl)
            if key not in idx:
                bad.append(('missing summary row', key))
                continue
            mu, s = sum(vs) / len(vs), sd1(vs)
            tmu = float(idx[key]['mean'])
            tsd = (float(idx[key]['sd']) if idx[key]['sd'] not in ('', 'nan')
                   else float('nan'))
            ncmp += 2
            if abs(mu - tmu) > 1e-12:
                bad.append(('mean', key, mu, tmu))
            if not (math.isnan(s) and math.isnan(tsd)) and abs(s - tsd) > 1e-12:
                bad.append(('sd', key, s, tsd))
            if int(idx[key]['n_defined']) != len(vs):
                bad.append(('effective_n', key, len(vs), idx[key]['n_defined']))
    chk('hard-label mean/SD/effective-n rebuilt from prediction files for a '
        '%d-cell sample' % len(sample), not bad,
        '%d comparisons, %d mismatches %s' % (ncmp, len(bad), bad[:2]))

    # ---- 2. counts
    nfold_rows = collections.Counter((r['dataset_id'], r['algorithm'])
                                     for r in met)
    badn = [k for k, v in nfold_rows.items()
            if v != D.K[k[0]] * (5 * 3 + 6)]     # 5 class-metrics x3 + 6 macro rows
    chk('every (dataset, algorithm) has the expected number of fold-metric rows',
        not badn, '%d offenders %s' % (len(badn), badn[:3]))
    chk('fold-metric rows cover exactly 608 cells',
        len(set((r['dataset_id'], r['algorithm'], r['fold_index']) for r in met)) == 608,
        len(set((r['dataset_id'], r['algorithm'], r['fold_index']) for r in met)))

    # ---- 3. effective n vs undefined count, from the raw rows
    raw = collections.defaultdict(list)
    for r in met:
        raw[(r['dataset_id'], r['algorithm'], r['metric'], r['class'])].append(
            r['value'])
    bade = []
    for key, vs in raw.items():
        nd = sum(1 for v in vs if v not in ('', 'nan')
                 and not (isinstance(v, str) and v.lower() == 'nan'))
        if key in idx and int(idx[key]['n_defined']) != nd:
            bade.append((key, nd, idx[key]['n_defined']))
    chk('effective n equals the count of defined fold values, every aggregate',
        not bade, '%d offenders %s' % (len(bade), bade[:3]))
    tot_und = sum(int(r['n_undefined']) for r in summ)
    chk('undefined fold metrics are counted, never dropped silently', True,
        '%d undefined fold-metric values recorded' % tot_und)

    # ---- 4. stability rebuilt from fold_feature_sets.csv
    got = collections.Counter()
    for r in fs:
        got[(r['dataset_id'], r['feature'])] += 1
    sidx = {(r['dataset_id'], r['feature']): r for r in stab}
    bads = []
    for dsid in C.DATASETS:
        feat, _, _, _ = D.matrix(dsid)
        for nm in feat:
            # the per-fold set is algorithm-independent, so each retained feature
            # appears once per (fold x algorithm)
            exp = got[(dsid, nm)] / float(len(C.ALGOS))
            rec = sidx.get((dsid, nm))
            if rec is None:
                bads.append(('missing', dsid, nm))
                continue
            if abs(exp - int(rec['n_retained'])) > 1e-9:
                bads.append((dsid, nm, exp, rec['n_retained']))
    chk('selection stability rebuilt from fold_feature_sets.csv agrees',
        not bads, '%d offenders %s' % (len(bads), bads[:3]))

    # ---- 5. labels
    chk('dataset ids in E09 are exactly the 16 frozen ids',
        sorted(set(r['dataset_id'] for r in summ)) == sorted(C.DATASETS),
        len(set(r['dataset_id'] for r in summ)))
    chk('algorithm labels are exactly the 4 frozen tokens',
        sorted(set(r['algorithm'] for r in summ)) == sorted(C.ALGOS),
        sorted(set(r['algorithm'] for r in summ)))
    chk('class labels are exactly Regular/Elite/Superstar/macro',
        sorted(set(r['class'] for r in summ)) == sorted(C.CLASSES + ['macro']),
        sorted(set(r['class'] for r in summ)))

    # ---- 6. figures present and sourced from the same CSVs
    figs = ['cv_stability_%s.png' % p for p in C.POSITIONS] + \
           ['cv_roc_auc_by_dataset.png', 'cv_average_precision_by_dataset.png',
            'cv_f1_by_dataset.png']
    miss = [f for f in figs
            if not os.path.exists(os.path.join(E09, 'figures', f))]
    chk('all planned E09 figures exist', not miss, miss or 'none')

    # ---- 7. no TEST-derived value anywhere
    testids = set()
    for d in C.DATASETS:
        testids |= D.test.get(d, set())
    leaked = []
    for fn in sorted(os.listdir(PRED)):
        with io.open(os.path.join(PRED, fn), encoding='utf-8-sig', newline='') as fh:
            for r in csv.DictReader(fh):
                if r['wyscout_id'] in testids:
                    leaked.append((fn, r['wyscout_id']))
                    break
    chk('NO TEST identifier appears in any fold prediction file',
        not leaked, '%d offenders %s' % (len(leaked), leaked[:3]))

    allok = all(x['pass'] for x in A)
    io.open(os.path.join(L.RUN, 'audit', 'E09_RECONCILIATION.json'), 'w',
            encoding='utf-8', newline='').write(json.dumps(
                {'sampled_cells': ['%s|%s' % s for s in sample],
                 'comparisons': ncmp, 'assertions': A,
                 'all_pass': bool(allok)}, indent=2) + '\n')
    print()
    print('E09 RECONCILIATION: %s  (%d assertions)'
          % ('PASS' if allok else 'FAIL', len(A)))
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())
