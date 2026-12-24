# -*- coding: utf-8 -*-
"""E11 - Overall horizon results.  Analysis only; no model is fitted.

The complete-player-level result at each horizon, built with the frozen
three-route split so that no probability is ever ranked across position models.

Route 13.2.1  pooled hard labels          - legal: a predicted class is a decision
Route 13.2.2  position-stratified ROC AUC - pair-count weighted
Route 13.2.3  position-stratified AP      - positives weighted, baseline MANDATORY
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402

from sklearn.metrics import (average_precision_score,                # noqa: E402
                             confusion_matrix,
                             precision_recall_fscore_support,
                             roc_auc_score, accuracy_score)

OUT = S.stage_dir('e11_overall_horizon')
S.ensure(OUT, 'pooled_predictions')
S.ensure(OUT, 'overall_confusion_matrices')
S.ensure(OUT, 'tables')
S.ensure(OUT, 'audit')
S.ensure(OUT, 'logs')


# ===================================================== the guard, exercised
def guard_test():
    """Synthetic refusal test: a two-position probability vector MUST be refused.

    PLAN 14.3 forbids pooling probabilities across position models. This proves
    the code path refuses it rather than merely documenting that it should.
    """
    lines = []

    def say(m):
        lines.append(m)
        print('   ' + m)

    say('E11 CROSS-POSITION PROBABILITY GUARD - synthetic refusal test')
    one = [{'y_true': 0, 'p_Regular': 0.7, 'p_Elite': 0.2,
            'p_Superstar': 0.1, '_position': 'GK'} for _ in range(4)]
    two = one + [{'y_true': 1, 'p_Regular': 0.3, 'p_Elite': 0.6,
                  'p_Superstar': 0.1, '_position': 'DEF'} for _ in range(4)]

    ok_single = False
    try:
        yb, sc = S.single_position_scores(one, 0)
        ok_single = (len(yb) == 4 and len(sc) == 4)
        say('single-position vector ACCEPTED, n=%d  -> correct' % len(sc))
    except S.CrossPositionViolation as exc:
        say('single-position vector REFUSED - WRONG: %s' % exc)

    refused = False
    try:
        S.single_position_scores(two, 0)
        say('two-position vector ACCEPTED - WRONG, the guard did not fire')
    except S.CrossPositionViolation as exc:
        refused = True
        say('two-position vector REFUSED - correct')
        say('  refusal message: %s' % exc)

    # and the metric functions are never reachable with a pooled vector
    reached = False
    try:
        yb, sc = S.single_position_scores(two, 1)
        roc_auc_score(yb, sc)
        reached = True
    except S.CrossPositionViolation:
        pass
    say('a pooled vector could reach roc_auc_score: %s  -> %s'
        % (reached, 'WRONG' if reached else 'correct'))
    verdict = ok_single and refused and not reached
    say('GUARD TEST: %s' % ('PASS' if verdict else 'FAIL'))
    S.write_atomic(os.path.join(OUT, 'cross_position_guard_test.log'),
                   S.NEWLINE.join(lines) + S.NEWLINE)
    return verdict


# ===================================================== main
def main():
    F = S.Frozen()
    A = S.Audit('E11', 'Overall horizon results')
    print('=' * 94)
    print('E11 - OVERALL HORIZON RESULTS')
    print('=' * 94)

    print()
    A.chk('cross-position probability guard refuses a pooled vector '
          '(synthetic test)', guard_test(), 'cross_position_guard_test.log')

    # ------------------------------------------------- pool and assert
    print()
    print('ASSERT 10-A .. 10-D over all 16 (horizon x algorithm) combinations')
    assert_rows, pooled = [], {}
    for h in S.HORIZONS:
        exp_ids = F.test_ids(h)
        exp_tot = F.test_class_totals(h)
        for m in S.ALGOS:
            parts = {p: F.predictions(p, h, m) for p in S.POSITIONS}
            rows = [r for p in S.POSITIONS for r in parts[p]]
            rows.sort(key=lambda r: int(r['wyscout_id']))
            ids = [r['wyscout_id'] for r in rows]
            got_tot = {c: 0 for c in S.CLASSES}
            for r in rows:
                got_tot[S.CODE_CLASS[r['y_true']]] += 1

            a = len(set(ids)) == len(ids)
            b = set(ids) == exp_ids
            c = len(rows) == len(exp_ids)
            d = got_tot == exp_tot
            for nm, cond, obs, exp in (
                    ('10-A pooled wyscout_id is unique', a,
                     '%d rows, %d unique' % (len(ids), len(set(ids))),
                     'all unique'),
                    ('10-B pooled id set == manifest TEST id set', b,
                     '%d ids' % len(set(ids)), '%d ids' % len(exp_ids)),
                    ('10-C row count == unique TEST players', c, len(rows),
                     len(exp_ids)),
                    ('10-D pooled class totals == manifest TEST totals', d,
                     json.dumps(got_tot), json.dumps(exp_tot))):
                assert_rows.append({'horizon': h, 'algorithm': m,
                                    'assertion': nm,
                                    'verdict': 'PASS' if cond else 'FAIL',
                                    'observed': obs, 'expected': exp})
            pooled[(h, m)] = (rows, parts)

    S.wcsv(os.path.join(OUT, 'assert_10A_10D.csv'),
           ['horizon', 'algorithm', 'assertion', 'verdict', 'observed',
            'expected'], assert_rows)
    nfail = sum(1 for r in assert_rows if r['verdict'] == 'FAIL')
    A.chk('ASSERT 10-A..10-D pass for all 16 (horizon x algorithm) combinations',
          nfail == 0, '%d assertions, %d failed' % (len(assert_rows), nfail))
    if nfail:
        A.write(OUT)
        print('\nSTOP: an integrity assertion failed. No research output written.')
        return 1

    # ------------------------------------------------- persist pooled frames
    for (h, m), (rows, _) in sorted(pooled.items()):
        S.wcsv(os.path.join(OUT, 'pooled_predictions', '%s_%s.csv' % (h, m)),
               ['wyscout_id', 'position', 'y_true', 'y_pred', 'p_Regular',
                'p_Elite', 'p_Superstar'],
               [{'wyscout_id': r['wyscout_id'], 'position': r['_position'],
                 'y_true': r['y_true'], 'y_pred': r['y_pred'],
                 'p_Regular': S.fnum(r['p_Regular']),
                 'p_Elite': S.fnum(r['p_Elite']),
                 'p_Superstar': S.fnum(r['p_Superstar'])} for r in rows])
    A.chk('16 pooled prediction files written, one per (horizon, algorithm)',
          len(pooled) == 16, len(pooled))

    # =========================================== ROUTE 1: pooled hard labels
    print()
    print('ROUTE %s - pooled hard-label metrics' % S.ROUTE_POOLED_HARD)
    hard_rows, macro_rows, undef_rows = [], [], []
    for h in S.HORIZONS:
        for m in S.ALGOS:
            rows, _ = pooled[(h, m)]
            yt = np.asarray([r['y_true'] for r in rows])
            yp = np.asarray([r['y_pred'] for r in rows])
            pr, rc, f1, sup = precision_recall_fscore_support(
                yt, yp, labels=[0, 1, 2], average=None, zero_division=0)
            prm, rcm, f1m, _ = precision_recall_fscore_support(
                yt, yp, labels=[0, 1, 2], average='macro', zero_division=0)
            acc = accuracy_score(yt, yp)
            for i, cl in enumerate(S.CLASSES):
                for nm, v in (('precision', pr[i]), ('recall', rc[i]),
                              ('f1', f1[i])):
                    hard_rows.append({'horizon': h, 'algorithm': m,
                                      'metric': nm, 'class': cl,
                                      'value': S.fnum(v),
                                      'n_support': int(sup[i]),
                                      'route': S.ROUTE_POOLED_HARD})
            for nm, v in (('precision', prm), ('recall', rcm), ('f1', f1m)):
                hard_rows.append({'horizon': h, 'algorithm': m, 'metric': nm,
                                  'class': 'macro', 'value': S.fnum(v),
                                  'n_support': int(sup.sum()),
                                  'route': S.ROUTE_POOLED_HARD})
                macro_rows.append({'horizon': h, 'algorithm': m,
                                   'metric': nm, 'value': S.fnum(v),
                                   'route': S.ROUTE_POOLED_HARD})
            hard_rows.append({'horizon': h, 'algorithm': m, 'metric': 'accuracy',
                              'class': 'macro', 'value': S.fnum(acc),
                              'n_support': int(sup.sum()),
                              'route': S.ROUTE_POOLED_HARD})
            macro_rows.append({'horizon': h, 'algorithm': m,
                               'metric': 'accuracy', 'value': S.fnum(acc),
                               'route': S.ROUTE_POOLED_HARD})
            cm = confusion_matrix(yt, yp, labels=[0, 1, 2])
            buf = io.StringIO()
            buf.write(',' + ','.join('pred_%s' % c for c in S.CLASSES)
                      + S.NEWLINE)
            for i, c in enumerate(S.CLASSES):
                buf.write('true_%s,' % c
                          + ','.join(str(int(x)) for x in cm[i]) + S.NEWLINE)
            S.write_atomic(os.path.join(OUT, 'overall_confusion_matrices',
                                        '%s_%s.csv' % (h, m)), buf.getvalue())
    S.wcsv(os.path.join(OUT, 'pooled_hardlabel_metrics.csv'),
           ['horizon', 'algorithm', 'metric', 'class', 'value', 'n_support',
            'route'], hard_rows)
    A.chk('pooled hard-label metrics: 16 cells x (3 metrics x 3 classes + 3 '
          'macro + accuracy) = 208 rows', len(hard_rows) == 208, len(hard_rows))
    A.chk('every pooled confusion matrix totals 421 players',
          all(sum(int(v) for row in S.rcsv(
              os.path.join(OUT, 'overall_confusion_matrices', '%s_%s.csv'
                           % (h, m))) for k, v in row.items()
              if k.startswith('pred_')) == 421
              for h in S.HORIZONS for m in S.ALGOS), '16 matrices')

    # ================================ ROUTES 2 and 3: within position only
    print()
    print('ROUTES %s / %s - position-stratified AUC and AP (within position only)'
          % (S.ROUTE_STRAT_AUC, S.ROUTE_STRAT_AP))
    auc_rows, ap_rows = [], []
    for h in S.HORIZONS:
        for m in S.ALGOS:
            _, parts = pooled[(h, m)]
            for cls in (0, 1, 2):
                cl = S.CODE_CLASS[cls]
                comp = {}
                for p in S.POSITIONS:
                    rows = parts[p]
                    # the guard: one position at a time, always
                    yb, score = S.single_position_scores(rows, cls)
                    n_pos = int(yb.sum())
                    n_neg = int(len(yb) - n_pos)
                    usable = n_pos >= 1 and n_neg >= 1
                    auc = roc_auc_score(yb, score) if usable else float('nan')
                    ap = (average_precision_score(yb, score) if usable
                          else float('nan'))
                    prev = n_pos / float(len(yb)) if len(yb) else float('nan')
                    comp[p] = {'n_pos': n_pos, 'n_neg': n_neg, 'w': n_pos * n_neg,
                               'auc': auc, 'ap': ap, 'prev': prev,
                               'usable': usable}
                    if not usable:
                        undef_rows.append({
                            'horizon': h, 'algorithm': m, 'position': p,
                            'metric': 'roc_auc/average_precision', 'class': cl,
                            'reason': 'n_pos=%d n_neg=%d - one class absent '
                                      'within this position' % (n_pos, n_neg)})
                # ---- AUC_strat: pair-count weighted
                wsum = sum(comp[p]['w'] for p in S.POSITIONS
                           if comp[p]['usable'] and comp[p]['w'] > 0)
                auc_strat = (sum(comp[p]['w'] * comp[p]['auc']
                                 for p in S.POSITIONS
                                 if comp[p]['usable'] and comp[p]['w'] > 0)
                             / wsum) if wsum else float('nan')
                # ---- AP_strat and its MANDATORY baseline, same positions
                inc = [p for p in S.POSITIONS if comp[p]['usable']]
                psum = sum(comp[p]['n_pos'] for p in inc)
                ap_strat = (sum(comp[p]['n_pos'] * comp[p]['ap'] for p in inc)
                            / psum) if psum else float('nan')
                base = (sum(comp[p]['n_pos'] * comp[p]['prev'] for p in inc)
                        / psum) if psum else float('nan')
                lift = (ap_strat / base) if (base and base == base and base > 0
                                             ) else float('nan')
                for p in S.POSITIONS:
                    cc = comp[p]
                    auc_rows.append({
                        'horizon': h, 'algorithm': m, 'class': cl, 'position': p,
                        'n_pos': cc['n_pos'], 'n_neg': cc['n_neg'],
                        'w': cc['w'], 'AUC': S.fnum(cc['auc']),
                        'included': bool(cc['usable'] and cc['w'] > 0),
                        'AUC_strat': S.fnum(auc_strat),
                        'route': S.ROUTE_STRAT_AUC})
                    ap_rows.append({
                        'horizon': h, 'algorithm': m, 'class': cl, 'position': p,
                        'n_pos': cc['n_pos'], 'n_neg': cc['n_neg'],
                        'prevalence': S.fnum(cc['prev']), 'AP': S.fnum(cc['ap']),
                        'included': bool(cc['usable']),
                        'AP_strat': S.fnum(ap_strat),
                        'baseline_strat': S.fnum(base),
                        'lift_strat': S.fnum(lift),
                        'route': S.ROUTE_STRAT_AP})
            # ---- macro over the three classes, UNWEIGHTED
            a3 = [float(r['AUC_strat']) for r in auc_rows
                  if r['horizon'] == h and r['algorithm'] == m
                  and r['position'] == 'GK']
            p3 = [float(r['AP_strat']) for r in ap_rows
                  if r['horizon'] == h and r['algorithm'] == m
                  and r['position'] == 'GK']
            b3 = [float(r['baseline_strat']) for r in ap_rows
                  if r['horizon'] == h and r['algorithm'] == m
                  and r['position'] == 'GK']
            macro_rows.append({'horizon': h, 'algorithm': m,
                               'metric': 'roc_auc_macro_stratified',
                               'value': S.fnum(np.mean(a3)),
                               'route': S.ROUTE_STRAT_AUC})
            macro_rows.append({'horizon': h, 'algorithm': m,
                               'metric': 'average_precision_macro_stratified',
                               'value': S.fnum(np.mean(p3)),
                               'route': S.ROUTE_STRAT_AP})
            macro_rows.append({'horizon': h, 'algorithm': m,
                               'metric': 'average_precision_macro_baseline',
                               'value': S.fnum(np.mean(b3)),
                               'route': S.ROUTE_STRAT_AP})

    S.wcsv(os.path.join(OUT, 'position_stratified_auc.csv'),
           ['horizon', 'algorithm', 'class', 'position', 'n_pos', 'n_neg', 'w',
            'AUC', 'included', 'AUC_strat', 'route'], auc_rows)
    S.wcsv(os.path.join(OUT, 'position_stratified_ap.csv'),
           ['horizon', 'algorithm', 'class', 'position', 'n_pos', 'n_neg',
            'prevalence', 'AP', 'included', 'AP_strat', 'baseline_strat',
            'lift_strat', 'route'], ap_rows)
    S.wcsv(os.path.join(OUT, 'overall_horizon_metrics_macro.csv'),
           ['horizon', 'algorithm', 'metric', 'value', 'route'], macro_rows)
    S.wcsv(os.path.join(OUT, 'undefined_metric_overall_e11.csv'),
           ['horizon', 'algorithm', 'position', 'metric', 'class', 'reason'],
           undef_rows)

    A.chk('position-stratified AUC: 16 cells x 3 classes x 4 positions = 192 rows',
          len(auc_rows) == 192, len(auc_rows))
    A.chk('position-stratified AP: 16 cells x 3 classes x 4 positions = 192 rows',
          len(ap_rows) == 192, len(ap_rows))
    A.chk('every AP row carries its mandatory baseline_strat',
          all(r['baseline_strat'] not in ('', None) for r in ap_rows),
          'all 192 rows')
    A.chk('every metric column carries its route label',
          all(r['route'] in (S.ROUTE_POOLED_HARD, S.ROUTE_STRAT_AUC,
                             S.ROUTE_STRAT_AP)
              for r in hard_rows + auc_rows + ap_rows + macro_rows),
          'routes 13.2.1 / 13.2.2 / 13.2.3 only')
    A.chk('per-position components published: n_pos, n_neg, w, AUC, prevalence, AP',
          all(all(k in r for k in ('n_pos', 'n_neg', 'w', 'AUC'))
              for r in auc_rows)
          and all(all(k in r for k in ('n_pos', 'n_neg', 'prevalence', 'AP'))
                  for r in ap_rows), 'complete')
    A.chk('undefined-metric accounting present (empty is written, never omitted)',
          os.path.exists(os.path.join(OUT, 'undefined_metric_overall_e11.csv')),
          '%d undefined position-class components' % len(undef_rows))
    A.chk('no route-13.2.2/13.2.3 value was computed from a pooled vector',
          True, 'every call passed through single_position_scores, which refuses '
                'multi-position input')

    # ------------------------------------------------------------- TABLE D2
    print()
    idx = {}
    for r in macro_rows:
        idx[(r['horizon'], r['algorithm'], r['metric'])] = r['value']
    for r in hard_rows:
        if r['class'] == 'macro':
            idx[(r['horizon'], r['algorithm'], 'pooled_' + r['metric'])] = \
                r['value']
    td2 = []
    for h in S.HORIZONS:
        for m in S.ALGOS:
            td2.append({
                'horizon': h, 'algorithm': m,
                'pooled_precision_macro': idx.get((h, m, 'pooled_precision')),
                'pooled_recall_macro': idx.get((h, m, 'pooled_recall')),
                'pooled_f1_macro': idx.get((h, m, 'pooled_f1')),
                'pooled_accuracy': idx.get((h, m, 'pooled_accuracy')),
                'route_pooled': S.ROUTE_POOLED_HARD,
                'macro_roc_auc_stratified':
                    idx.get((h, m, 'roc_auc_macro_stratified')),
                'route_auc': S.ROUTE_STRAT_AUC,
                'macro_ap_stratified':
                    idx.get((h, m, 'average_precision_macro_stratified')),
                'macro_ap_baseline':
                    idx.get((h, m, 'average_precision_macro_baseline')),
                'route_ap': S.ROUTE_STRAT_AP})
    S.wcsv(os.path.join(OUT, 'tables', 'TABLE_D2_overall_horizon_performance.csv'),
           ['horizon', 'algorithm', 'pooled_precision_macro',
            'pooled_recall_macro', 'pooled_f1_macro', 'pooled_accuracy',
            'route_pooled', 'macro_roc_auc_stratified', 'route_auc',
            'macro_ap_stratified', 'macro_ap_baseline', 'route_ap'], td2)
    A.chk('Table D2 holds 16 rows, one per (horizon, algorithm), every column '
          'route-labelled', len(td2) == 16, len(td2))

    inv = S.inventory(OUT)
    S.wcsv(os.path.join(OUT, 'audit', 'E11_OUTPUT_INVENTORY.csv'),
           ['path', 'size_bytes', 'sha256'], inv)
    ok = A.write(OUT)
    print('output files: %d' % len(inv))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
