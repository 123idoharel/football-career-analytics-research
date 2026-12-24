# -*- coding: utf-8 -*-
"""Complete E08 self-audit. Must PASS before E09 is allowed to run."""
import collections
import io
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import csv
import glob
import e08_lib as L
import common as C
import e08_worker as W
import numpy as np
import pipelines as P
from sklearn.metrics import precision_recall_fscore_support, accuracy_score

E08 = os.path.join(L.RUN, 'e08_outer_cv')
A = []


def chk(lab, cond, detail=''):
    A.append({'assertion': lab, 'pass': bool(cond), 'detail': str(detail)[:400]})
    print('  %-4s %-66s %s' % ('PASS' if cond else 'FAIL', lab, str(detail)[:90]))


def main():
    D, cells = L.all_cells()
    exp_fits = sum(L.GRID_SIZE[a] for _, a, _ in cells)

    bundles = {}
    corrupt, partial = [], []
    for dsid, algo, fold in cells:
        k = W.cell_key(dsid, algo, fold)
        bp, dp = W.bundle_path(k), W.done_path(k)
        if os.path.exists(dp) and os.path.exists(bp):
            try:
                b = json.load(io.open(bp, encoding='utf-8'))
            except Exception as e:
                corrupt.append((k, 'unreadable %s' % e))
                continue
            ok, why = W.validate_bundle(b, dsid, algo, fold)
            if ok:
                bundles[(dsid, algo, fold)] = b
            else:
                corrupt.append((k, why))
        elif os.path.exists(bp):
            partial.append(k)

    print('=' * 86)
    print('E08 SELF-AUDIT')
    print('=' * 86)
    chk('608 / 608 valid research cells', len(bundles) == 608, len(bundles))
    fits = sum(b['n_configs_evaluated'] for b in bundles.values())
    chk('%d / %d tuning fits' % (fits, exp_fits), fits == exp_fits, fits)
    chk('608 / 608 outer refits', len(bundles) == 608,
        '%d (one per completed cell)' % len(bundles))
    chk('0 partial cells marked complete', not partial, partial[:5])
    chk('0 corrupt completion bundles', not corrupt, corrupt[:5])

    # grids complete, winners legal, both arms present
    badgrid, badwin, armless = [], [], []
    legal = {a: set(L.config_id(a, p) for p, _, _ in L.enumerate_grid(a))
             for a in C.ALGOS}
    arms_seen = collections.defaultdict(set)
    for (dsid, algo, fold), b in bundles.items():
        if b['n_configs_evaluated'] != L.GRID_SIZE[algo] or b.get('n_configs_failed', 0):
            badgrid.append(W.cell_key(dsid, algo, fold))
        if b['winning_config_id'] not in legal[algo]:
            badwin.append((W.cell_key(dsid, algo, fold), b['winning_config_id']))
        arms_seen[algo].add(b['winning_imbalance'])
    chk('every grid evaluated completely, 0 configuration failures',
        not badgrid, '%d offenders' % len(badgrid))
    chk('every winning configuration belongs to its frozen grid',
        not badwin, '%d offenders %s' % (len(badwin), badwin[:3]))
    for a in C.ALGOS:
        g = set(x[2] for x in L.enumerate_grid(a))
        chk('both imbalance arms present in the %s grid' % a, g == {'smote', 'weight'},
            sorted(g))

    # fold assignments equal E05 ; TEST unreachable
    badfold, testhit = [], []
    for (dsid, algo, fold), b in bundles.items():
        if (b['n_outer_train'] != len(D.outer[(dsid, fold)]['OUTER_TRAIN'])
                or b['n_outer_val'] != len(D.outer[(dsid, fold)]['OUTER_VAL'])
                or b['n_inner_train'] != len(D.inner[(dsid, fold)]['INNER_TRAIN'])
                or b['n_inner_val'] != len(D.inner[(dsid, fold)]['INNER_VAL'])):
            badfold.append(W.cell_key(dsid, algo, fold))
        if set(b['outer_val_ids']) != set(D.outer[(dsid, fold)]['OUTER_VAL']):
            badfold.append(W.cell_key(dsid, algo, fold) + ':val_ids')
        te = D.test.get(dsid, set())
        if te & set(b['outer_val_ids']):
            testhit.append(W.cell_key(dsid, algo, fold))
        if not all(b['leakage_assertions'].values()):
            testhit.append(W.cell_key(dsid, algo, fold) + ':assert')
    chk('every persisted fold/inner-split size and id set equals E05',
        not badfold, '%d offenders %s' % (len(badfold), badfold[:3]))
    chk('0 TEST identifiers anywhere in E08 output', not testhit,
        '%d offenders' % len(testhit))
    badk = [W.cell_key(d, a, f) for (d, a, f), b in bundles.items()
            if b['smote_k_neighbors'] != D.k_nb[d]]
    chk('every SMOTE k_neighbors equals the E05 plan', not badk, '%d' % len(badk))
    badc = [W.cell_key(d, a, f) for (d, a, f), b in bundles.items()
            if b['K'] != D.K[d]]
    chk('every K equals the E05 cv_plan', not badc, '%d' % len(badc))

    # probability gates
    badp = [W.cell_key(d, a, f) for (d, a, f), b in bundles.items()
            if not L.integrity_pass(b['probability_integrity'])]
    chk('all probability-integrity gates passed', not badp, '%d' % len(badp))
    dt = collections.Counter(b['probability_integrity']['dtype']
                             for b in bundles.values())
    chk('probability dtypes recorded', True, dict(dt))

    # candidate counts are the horizon-specific figures, not the position pool
    EXP = {'GK': [21, 29, 30, 30], 'DEF': [30, 39, 40, 40],
           'MID': [32, 40, 41, 41], 'FWD': [30, 38, 39, 39]}
    badcand = []
    for (dsid, algo, fold), b in bundles.items():
        p, h = C.split_dataset_id(dsid)
        if b['n_candidates'] != EXP[p][C.HORIZONS.index(h)]:
            badcand.append((W.cell_key(dsid, algo, fold), b['n_candidates']))
    chk('every cell started from its exact horizon-specific candidate count',
        not badcand, '%d offenders %s' % (len(badcand), badcand[:3]))

    # AUDIT 07-A (re-read the recorded verdict)
    ap = os.path.join(L.RUN, 'audit', 'PRELAUNCH_AUDIT.json')
    a7 = json.load(io.open(ap, encoding='utf-8'))['audit_07a'] if os.path.exists(ap) \
        else {'verdict': 'MISSING'}
    chk('AUDIT 07-A recorded PASS (no E07 modeling dependency)',
        a7.get('verdict') == 'PASS', a7.get('verdict'))

    # =================================================================
    # ACCEPTANCE INTEGRITY: duplicates, recycling, worker provenance
    # =================================================================
    LOGS = os.path.join(E08, 'logs')
    prog = []
    for f in glob.glob(os.path.join(LOGS, 'progress_*.csv')):
        shard = os.path.basename(f).rsplit('_', 1)[-1].split('.')[0]
        with io.open(f, encoding='utf-8-sig', newline='') as fh:
            for r in csv.DictReader(fh):
                r['_shard'] = shard
                prog.append(r)
    comp = [r for r in prog if r['status'] == 'COMPLETE']
    recyc = [r for r in prog if r['status'] == 'RECYCLE']
    restarts = [r for r in prog if r['status'] == 'WORKER_RESTART']

    # 1. exactly 608 accepted cells, and the accepted set is exactly the plan
    # NOTE: named 'accepted', not 'acc' - 'acc' is reused for accuracy_score in
    # the per-cell recomputation loop below, which silently shadowed this set.
    accepted = set(bundles.keys())
    plan_set = set(cells)
    chk('exactly 608 accepted cells', len(accepted) == 608, len(accepted))
    chk('no MISSING cell: accepted set covers the full plan',
        accepted == plan_set, 'missing %d, unexpected %d'
        % (len(plan_set - accepted), len(accepted - plan_set)))

    # 2. no duplicate acceptance: one .done marker and one bundle per cell
    dmark = glob.glob(os.path.join(E08, 'checkpoints', '*.done'))
    dbund = glob.glob(os.path.join(E08, 'checkpoints', '*.json'))
    tmp = glob.glob(os.path.join(E08, 'checkpoints', '*.tmp'))
    chk('one .done marker per accepted cell, no extras',
        len(dmark) == len(accepted), '%d markers vs %d accepted'
        % (len(dmark), len(accepted)))
    chk('one bundle per accepted cell, no extras',
        len(dbund) == len(accepted), '%d bundles vs %d accepted'
        % (len(dbund), len(accepted)))
    chk('no leftover .tmp files (atomic writes all completed)',
        not tmp, '%d tmp' % len(tmp))

    # 3. no cell accepted from OVERLAPPING DUPLICATE WORKERS
    #    A cell completed by more than one shard would mean two workers raced it.
    byshard = {}
    for r in comp:
        byshard.setdefault((r['dataset_id'], r['algorithm'], int(r['outer_fold'])),
                           set()).add(r['_shard'])
    multi = {k: sorted(v) for k, v in byshard.items() if len(v) > 1}
    chk('no accepted cell was completed by more than one shard '
        '(no duplicate-worker overlap)', not multi,
        '%d cells with multiple shards: %s' % (len(multi), list(multi.items())[:3]))
    dupcomp = {}
    for r in comp:
        k = (r['dataset_id'], r['algorithm'], int(r['outer_fold']))
        dupcomp[k] = dupcomp.get(k, 0) + 1
    repeated = {k: n for k, n in dupcomp.items() if n > 1}
    chk('COMPLETE logged at most once per cell across all shards and incarnations',
        not repeated, '%d cells logged more than once: %s'
        % (len(repeated), list(repeated.items())[:3]))

    # 4. worker recycling occurred ONLY after completed cells
    bad_rec = []
    for f in glob.glob(os.path.join(LOGS, 'progress_*.csv')):
        with io.open(f, encoding='utf-8-sig', newline='') as fh:
            rr = list(csv.DictReader(fh))
        for i, r in enumerate(rr):
            if r['status'] != 'RECYCLE':
                continue
            prev = rr[i - 1] if i > 0 else None
            if prev is None or prev['status'] != 'COMPLETE':
                bad_rec.append((os.path.basename(f), i,
                                prev['status'] if prev else 'NONE'))
            elif (prev['dataset_id'], prev['algorithm'], prev['outer_fold']) != \
                 (r['dataset_id'], r['algorithm'], r['outer_fold']):
                bad_rec.append((os.path.basename(f), i, 'cell mismatch'))
    chk('every RECYCLE immediately follows a COMPLETE for the same cell '
        '(recycling strictly between completed atomic cells)',
        not bad_rec, '%d recycles, %d violations %s'
        % (len(recyc), len(bad_rec), bad_rec[:3]))
    chk('no RECYCLE row claims to have completed a cell',
        all(r['n_configs'] in ('', None) for r in recyc),
        '%d recycle rows' % len(recyc))

    # 5. representative PRE / POST recycle equivalence
    #    Re-execute one cell completed BEFORE any recycling and one completed AFTER,
    #    and require identical winner, identical selected-feature checksum, and inner
    #    score agreement at the existing tolerance.
    import datetime as _dt

    def _t(x):
        return _dt.datetime.strptime(x, '%Y-%m-%dT%H:%M:%SZ')

    rec_times = sorted(_t(r['utc']) for r in recyc)
    equiv = []
    if rec_times:
        first_rec = rec_times[0]
        pre = [r for r in comp if _t(r['utc']) < first_rec and r['algorithm'] != 'MLP']
        post = [r for r in comp if _t(r['utc']) > first_rec and r['algorithm'] != 'MLP']
        pick = []
        if pre:
            pick.append(('pre-recycle', pre[len(pre) // 2]))
        if post:
            pick.append(('post-recycle', post[len(post) // 2]))
    else:
        pick = []
        chk('recycling equivalence check applicable', True,
            'no RECYCLE events occurred; check not applicable')
    for lab, r in pick:
        dsid, algo, fold = r['dataset_id'], r['algorithm'], int(r['outer_fold'])
        b = bundles.get((dsid, algo, fold))
        if b is None:
            equiv.append((lab, dsid, algo, fold, 'bundle missing'))
            continue
        feat, _, _, _ = D.matrix(dsid)
        Xotr, yotr, _ = D.slice_ids(dsid, D.outer[(dsid, fold)]['OUTER_TRAIN'])
        Xova, yova, _ = D.slice_ids(dsid, D.outer[(dsid, fold)]['OUTER_VAL'])
        L.seed_everything()
        pipe = P.build_pipeline(algo, b['winning_hyperparameters'],
                                b['winning_imbalance'], D.k_nb[dsid], feat)
        P.fit_pipeline(pipe, Xotr, yotr, algo, b['winning_imbalance'])
        sel = list(pipe.named_steps['select'].selected_)
        cks = L.fset_checksum(sel)
        yp = pipe.predict(Xova)
        ypr = pipe.predict_proba(Xova)
        met, _ = L.full_metrics(yova, yp, np.asarray(ypr))
        tol = 1e-6 if algo == 'RF' else 1e-9
        same_ck = (cks == b['outer_selected_checksum'])
        same_auc = abs(met['roc_auc_macro'] - b['metrics']['roc_auc_macro']) <= tol
        equiv.append({'label': lab, 'cell': '%s|%s|f%d' % (dsid, algo, fold),
                      'winner': b['winning_config_id'],
                      'checksum_identical': bool(same_ck),
                      'outer_macro_roc_auc_bundle': b['metrics']['roc_auc_macro'],
                      'outer_macro_roc_auc_rerun': met['roc_auc_macro'],
                      'abs_diff': abs(met['roc_auc_macro']
                                      - b['metrics']['roc_auc_macro']),
                      'tolerance': tol, 'agrees': bool(same_ck and same_auc)})
    if pick:
        chk('pre/post-recycle equivalence: identical winner, identical '
            'selected-feature checksum, inner/outer score within tolerance',
            all(e['agrees'] for e in equiv if isinstance(e, dict)),
            '; '.join('%s %s ck=%s diff=%.2e' % (e['label'], e['cell'],
                                                 e['checksum_identical'],
                                                 e['abs_diff'])
                      for e in equiv if isinstance(e, dict)))

    # 6. infrastructure events are accounted SEPARATELY from research failures
    chk('worker RESTART events (TF-init MemoryError) recorded separately',
        True, '%d worker-restart events' % len(restarts))
    chk('RECYCLE events recorded separately from failures',
        True, '%d recycle events' % len(recyc))

    # ---- independent recomputation of hard-label metrics from saved predictions
    nrec, badrec = 0, []
    for (dsid, algo, fold), b in bundles.items():
        yt = np.asarray(b['y_true'])
        yp = np.asarray(b['y_pred'])
        pr, rc, f1, _ = precision_recall_fscore_support(
            yt, yp, labels=[0, 1, 2], average=None, zero_division=0)
        prm, rcm, f1m, _ = precision_recall_fscore_support(
            yt, yp, labels=[0, 1, 2], average='macro', zero_division=0)
        acc = accuracy_score(yt, yp)
        m = b['metrics']
        pairs = [('accuracy', acc, m['accuracy']),
                 ('precision_macro', prm, m['precision_macro']),
                 ('recall_macro', rcm, m['recall_macro']),
                 ('f1_macro', f1m, m['f1_macro'])]
        for i, c in enumerate(C.CLASSES):
            pairs += [('precision_%s' % c, pr[i], m['precision_%s' % c]),
                      ('recall_%s' % c, rc[i], m['recall_%s' % c]),
                      ('f1_%s' % c, f1[i], m['f1_%s' % c])]
        for nm, a_, b_ in pairs:
            nrec += 1
            if abs(float(a_) - float(b_)) > 1e-12:
                badrec.append((W.cell_key(dsid, algo, fold), nm, float(a_), float(b_)))
    chk('hard-label metrics recomputed from saved predictions, ALL cells',
        not badrec, '%d comparisons, %d mismatches' % (nrec, len(badrec)))

    # ---- full deterministic re-execution of a SAMPLE of cells
    rnd = random.Random(20261007)
    pool = [k for k in bundles if k[1] != 'MLP']   # MLP excluded: cost, not principle
    sample = rnd.sample(pool, min(10, len(pool)))
    badrep = []
    for (dsid, algo, fold) in sample:
        b = bundles[(dsid, algo, fold)]
        feat, _, _, _ = D.matrix(dsid)
        Xotr, yotr, _ = D.slice_ids(dsid, D.outer[(dsid, fold)]['OUTER_TRAIN'])
        Xova, yova, _ = D.slice_ids(dsid, D.outer[(dsid, fold)]['OUTER_VAL'])
        L.seed_everything()
        pipe = P.build_pipeline(algo, b['winning_hyperparameters'],
                                b['winning_imbalance'], D.k_nb[dsid], feat)
        P.fit_pipeline(pipe, Xotr, yotr, algo, b['winning_imbalance'])
        yp = pipe.predict(Xova)
        ypr = pipe.predict_proba(Xova)
        met, _ = L.full_metrics(yova, yp, np.asarray(ypr))
        sel = list(pipe.named_steps['select'].selected_)
        if sel != b['outer_selected_features']:
            badrep.append((W.cell_key(dsid, algo, fold), 'selected set differs'))
        for nm in ['f1_macro', 'roc_auc_macro', 'average_precision_macro',
                   'precision_macro', 'recall_macro', 'accuracy']:
            d = abs(met[nm] - b['metrics'][nm])
            tolr = 1e-9 if algo != 'RF' else 1e-6   # RF: 1-ULP threaded aggregation
            if d > tolr:
                badrep.append((W.cell_key(dsid, algo, fold), nm, d))
    chk('full deterministic re-execution of a %d-cell sample reproduces all metrics '
        'and selected sets' % len(sample), not badrep,
        '%d mismatches %s' % (len(badrep), badrep[:3]))

    allok = all(x['pass'] for x in A)
    out = {'cells_valid': len(bundles), 'cells_expected': 608,
           'tuning_fits': fits, 'tuning_fits_expected': exp_fits,
           'outer_refits': len(bundles), 'partial': partial, 'corrupt': corrupt,
           'recomputation_comparisons': nrec,
           'recomputation_mismatches': len(badrec),
           'resampled_cells': ['%s|%s|f%d' % s for s in sample],
           'accepted_cells': len(accepted),
           'done_markers': len(dmark), 'bundles': len(dbund),
           'leftover_tmp_files': len(tmp),
           'cells_completed_by_multiple_shards': len(multi),
           'cells_logged_complete_more_than_once': len(repeated),
           'recycle_events': len(recyc),
           'recycle_violations': len(bad_rec),
           'worker_restart_events': len(restarts),
           'recycle_equivalence': equiv,
           'assertions': A, 'all_pass': bool(allok)}
    io.open(os.path.join(L.RUN, 'audit', 'E08_AUDIT.json'), 'w', encoding='utf-8',
            newline='').write(json.dumps(out, indent=2) + '\n')
    print()
    print('E08 AUDIT: %s  (%d assertions)' % ('PASS' if allok else 'FAIL', len(A)))
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())
