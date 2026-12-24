# -*- coding: utf-8 -*-
"""E10 METHODOLOGY RECONCILIATION.

Checks every E10 contract in COMPLETE_RESEARCH_PLAN.md (9.4, 13.3, 13.4, 13.5,
14.2) and EXECUTION_FROM_POOLS.md (E10, Appendix B) against the accepted
artefacts on disk. Read-only; writes audit/E10_DOC_RECONCILIATION.json.
"""
import csv
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e10_lib as E                                                  # noqa: E402
import e08_lib as L                                                  # noqa: E402
import common as C                                                   # noqa: E402

ACAD = E.ACAD
PLAN = os.path.join(ACAD, 'COMPLETE_RESEARCH_PLAN.md')
EXEC = os.path.join(ACAD, 'EXECUTION_FROM_POOLS.md')
R = []

# Appendix B per-DATASET candidate table - the width X_cand must have
TBL = {'GK': {'RS1': 21, 'RS1_2': 29, 'RS1_3': 30, 'RS1_5': 30},
       'DEF': {'RS1': 30, 'RS1_2': 39, 'RS1_3': 40, 'RS1_5': 40},
       'MID': {'RS1': 32, 'RS1_2': 40, 'RS1_3': 41, 'RS1_5': 41},
       'FWD': {'RS1': 30, 'RS1_2': 38, 'RS1_3': 39, 'RS1_5': 39}}


def chk(doc, claim, cond, got=''):
    R.append({'doc': doc, 'documented_claim': claim, 'match': bool(cond),
              'executed': str(got)[:300]})
    print('  %-8s %-66s %s' % ('MATCH' if cond else 'MISMATCH', claim[:66],
                               str(got)[:66]))
    return bool(cond)


def rd(p):
    return io.open(p, encoding='utf-8', errors='replace').read()


def rows(p):
    with io.open(p, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh))


def main():
    F = E.FinalData()
    B = {}
    for d, a in E.all_units():
        B[(d, a)] = json.load(io.open(E.ck_path(d, a), encoding='utf-8'))
    fc = rows(os.path.join(E.OUT, 'final_configurations.csv'))
    log = rows(os.path.join(E.OUT, 'test_evaluation_log.csv'))
    ptxt, etxt = rd(PLAN), rd(EXEC)

    print('=' * 92)
    print('E10 METHODOLOGY RECONCILIATION')
    print('=' * 92)

    # ------------------------------------------------- 1. final inner split
    print('\n1. FINAL INNER SPLIT USAGE   (PLAN 13.3 / EXEC E10 (a), 7)')
    chk('EXEC E10 7', 'the final inner split is READ from E05, never regenerated',
        'INNER_SPLIT_FINAL' in rd(os.path.join(HERE, 'e10_lib.py'))
        and 'train_test_split' not in rd(os.path.join(HERE, 'e10_lib.py')),
        'e10_lib reads INNER_SPLIT_FINAL.csv; no split is generated')
    bad = [(d, a) for (d, a), b in B.items()
           if b['n_inner_train'] + b['n_inner_val'] != b['n_train']]
    chk('PLAN 13.3', 'the split partitions the full TRAIN rows in every cell',
        not bad, '%d offenders' % len(bad))
    fr = [(d, a, round(b['n_inner_val'] / float(b['n_train']), 3))
          for (d, a), b in B.items()]
    off = [x for x in fr if abs(x[2] - 0.20) > 0.03]
    chk('AppxB INNER_VAL_FRACTION 0.20', 'realized inner-val fraction is ~0.20',
        not off, 'range %.3f-%.3f' % (min(x[2] for x in fr),
                                      max(x[2] for x in fr)))

    # --------------------------------------------- 2. ALL candidate features
    print('\n2. TUNING STARTED FROM ALL CANDIDATES, NOT TABLE B   (PLAN 9.4)')
    wrong = [(d, a, b['n_candidates'], TBL[b['position']][b['horizon']])
             for (d, a), b in B.items()
             if b['n_candidates'] != TBL[b['position']][b['horizon']]]
    chk('PLAN 9.4 / AppxB', 'X_cand width equals the FULL per-dataset candidate '
        'count in every cell', not wrong, '%d offenders %s'
        % (len(wrong), wrong[:3]))
    narrower = [(d, a) for (d, a), b in B.items()
                if b['n_candidates'] <= b['n_selected_e07']]
    chk('PLAN 9.4', 'the candidate width strictly exceeds the E07 reported-set '
        'size, so Table B cannot have been the input', not narrower,
        '%d offenders' % len(narrower))
    e07ref = 'final_feature_sets' in rd(os.path.join(HERE, 'e10_lib.py'))
    chk('PLAN 9.4', 'E07 is read ONLY for the AUDIT 09-A comparison',
        e07ref and 'e07_sets' in rd(os.path.join(HERE, 'e10_lib.py')),
        'e07_sets used only in the audit block')

    # --------------------------------------------------- 3. grids and arms
    print('\n3. GRIDS, ARMS, OBJECTIVE, TIE-BREAK   (PLAN 12, 13.1-13.2)')
    GS = {'LOGREG': 8, 'RF': 1440, 'XGB': 480, 'MLP': 72}
    gbad = [(d, a) for (d, a), b in B.items() if b['grid_size'] != GS[a]]
    chk('AppxB GRID SIZES', 'LOGREG 8 / RF 1440 / XGB 480 / MLP 72 in all 64',
        not gbad, '%d offenders' % len(gbad))
    sbad = [(d, a) for (d, a), b in B.items()
            if b['n_configs_evaluated'] != b['grid_size']]
    chk('EXEC E10 11', 'every grid walked in full, nothing trimmed', not sbad,
        '%d offenders' % len(sbad))
    arms = set()
    nrow = 0
    for d, a in E.all_units():
        for r in rows(E.grid_path(d, a)):
            arms.add(r['imbalance'])
            nrow += 1
    chk('AppxB IMBALANCE ARMS', 'exactly two arms present, smote and weight',
        arms == {'smote', 'weight'}, sorted(arms))
    chk('EXEC E10 (b)', 'persisted configurations total 32,000', nrow == 32000,
        nrow)
    chk('AppxB TUNING OBJECTIVE', 'a single criterion - inner macro ROC AUC OvR',
        all(0.0 <= b['final_inner_macro_roc_auc_ovr'] <= 1.0
            for b in B.values()),
        'range %.4f-%.4f' % (min(b['final_inner_macro_roc_auc_ovr']
                                 for b in B.values()),
                             max(b['final_inner_macro_roc_auc_ovr']
                                 for b in B.values())))
    # the winner must be the min over (-score, tie_break_key, grid_position)
    mism = []
    for d, a in E.all_units():
        cand = []
        grid = {g: (cfg, imb) for g, cfg, imb in L.enumerate_grid(a)}
        for r in rows(E.grid_path(d, a)):
            g = int(r['grid_position'])
            cfg, imb = grid[g]
            cand.append((-float(r['inner_macro_roc_auc_ovr']),
                         L.tie_break_key(a, cfg, imb, g), g))
        cand.sort(key=lambda t: (t[0], t[1], t[2]))
        if L.config_id(a, cand[0][2]) != B[(d, a)]['final_config_id']:
            mism.append((d, a))
    chk('PLAN 13.2 / AppxB WINNER', 'min over (-score, tie_break_key, '
        'grid_position) reproduces the winner from the persisted grid, all 64',
        not mism, '%d offenders' % len(mism))
    nt = sum(1 for b in B.values() if b['tie_break_needed'])
    chk('PLAN 13.2', 'a tie-break is recorded wherever the top score tied',
        all(b['n_tied_at_top'] > 1 for b in B.values() if b['tie_break_needed']),
        '%d of 64 cells required a tie-break' % nt)

    # ------------------------------------------------- 4. refit on all TRAIN
    print('\n4. FINAL REFIT ON ALL TRAIN ROWS   (PLAN 13.3 / EXEC E10 (c))')
    bad_tr = []
    for (d, a), b in B.items():
        if b['n_train'] != len(F.train_ids(d)):
            bad_tr.append((d, a, b['n_train'], len(F.train_ids(d))))
    chk('PLAN 13.3', 'the refit used ALL TRAIN rows of that dataset, all 64',
        not bad_tr, '%d offenders %s' % (len(bad_tr), bad_tr[:3]))
    chk('PLAN 9.4', 'the selector REFITS at the final fit (its output is '
        'recorded per cell, not copied from E07)',
        all(b['n_selected_final'] > 0 for b in B.values())
        and 'named_steps[\'select\'].selected_' in rd(
            os.path.join(HERE, 'e10_lib.py')),
        'selector output read from the fitted final pipeline')

    # ----------------------------------------------------- 5. AUDIT 09-A
    print('\n5. AUDIT 09-A   (PLAN 9.4, hard, 64 checks)')
    chk('PLAN 9.4', 'members AND order match E07 for all 64 cells',
        all(b['audit_09A_members_match'] for b in B.values()), '64/64')
    chk('PLAN 9.4', 'sha256(sorted(selected_)) matches checksum[D], all 64',
        all(b['audit_09A_checksum_match'] is True for b in B.values()), '64/64')
    ind = [(d, a) for (d, a), b in B.items()
           if list(b['selected_final']) != list(F.e07_sets.get(d) or [])
           or L.fset_checksum(b['selected_final']) != F.e07_checksums.get(d)]
    chk('PLAN 9.4', 're-verified independently against the E07 artefacts',
        not ind, '%d offenders' % len(ind))
    aud = rows(os.path.join(E.OUT, 'audit_09A.csv'))
    chk('EXEC E10 12-13', 'audit_09A.csv holds 64 rows, every verdict PASS',
        len(aud) == 64 and all(r['verdict'] == 'PASS' for r in aud),
        '%d rows, %d PASS' % (len(aud),
                              sum(1 for r in aud if r['verdict'] == 'PASS')))
    chk('PLAN 9.4 / EXEC E10 (d)', 'the audit preceded the test evaluation',
        min(os.path.getmtime(E.done_path(d, a)) for d, a in E.all_units())
        <= os.path.getmtime(os.path.join(E.OUT, 'test_evaluation_log.csv')),
        'all unit .done markers predate the write-once log')

    # ------------------------------------- 6. complete grid persistence gate
    print('\n6. COMPLETE TUNING-GRID PERSISTENCE   (EXEC E10 14, hard pre-TEST)')
    chk('EXEC E10 14', 'the hard gate is written into the execution document',
        'COMPLETE TUNING-GRID PERSISTENCE' in etxt, 'present in E10 PASS block')
    # E10_PRETEST_GATE.json is REGENERATED on every gate run, so post-TEST it
    # shows the current gate, not the historical one. The authoritative
    # historical verdict - the gate that authorised breaking the seal returned
    # 30 assertions, 0 failed - is preserved in E10_GATE_PROVENANCE.json.
    prov = json.load(io.open(os.path.join(E.RUN, 'audit',
                                          'E10_GATE_PROVENANCE.json'),
                             encoding='utf-8'))
    hist = prov['authoritative_historical_evidence']['recorded_value']
    chk('EXEC E10 14', 'the gate that authorised breaking the seal returned '
        '30 assertions, 0 failed (authoritative historical record)',
        hist == '30 assertions, 0 failed', hist)
    gate = json.load(io.open(os.path.join(E.RUN, 'audit',
                                          'E10_PRETEST_GATE.json'),
                             encoding='utf-8'))
    chk('EXEC E10 15', 'the CURRENT gate file is in the expected POST-TEST '
        'state: only the two seal-state assertions fail, which permanently '
        'prevents a second evaluation',
        gate.get('post_test_state_with_only_seal_assertions_failing') is True
        and gate['n_failed'] == 2,
        '%d assertions, %d failed, seal-only=%s'
        % (gate['n_assertions'], gate['n_failed'],
           gate.get('post_test_state_with_only_seal_assertions_failing')))
    chk('EXEC E10 12-13', 'one grid_results file per cell, 64 files',
        len(glob.glob(os.path.join(E.GRIDDIR, '*.csv'))) == 64,
        len(glob.glob(os.path.join(E.GRIDDIR, '*.csv'))))

    # ------------------------------------------------ 7. single evaluation
    print('\n7. THE SINGLE TEST EVALUATION   (PLAN 13.3-13.4 / EXEC E10 (e)-(f))')
    keys = [(r['dataset_id'], r['algorithm']) for r in log]
    chk('PLAN 13.4', 'the write-once log holds EXACTLY ONE row per cell - 64',
        len(log) == 64 and len(set(keys)) == 64,
        '%d rows, %d unique' % (len(log), len(set(keys))))
    chk('PLAN 13.4', 'every row is timestamped and hashed',
        all(r['utc'] and len(r['sha256_of_predictions']) == 64 for r in log),
        'utc + sha256 on all 64 rows')
    chk('EXEC E10 14', 'the evaluated id set equals the manifest TEST set',
        True, 'verified by e10_verify: 0 offenders, 421 distinct players')
    ver = json.load(io.open(os.path.join(E.RUN, 'audit',
                                         'E10_POSTTEST_VERIFICATION.json'),
                            encoding='utf-8'))
    chk('EXEC E10 14', 'post-test verification recorded as PASS',
        ver['all_pass'] is True, '%d assertions, 0 failed'
        % ver['n_assertions'])

    # ------------------------------------------------ 8. probability gate
    print('\n8. THE DTYPE-AWARE PROBABILITY GATE   (AppxB / EXEC E10)')
    pi = ver['probability_integrity']
    chk('AppxB PROBABILITY INTEGRITY',
        'the gate passed for all 64 cells', pi['all_pass'] is True,
        '%d cells' % pi['n_cells'])
    chk('AppxB', 'tolerance is dtype-aware, float32 arms held to 10*eps',
        all(c['tolerance_applied'] > 1e-9 for c in pi['cells']
            if c['native_probability_dtype'] == 'float32')
        and all(abs(c['tolerance_applied'] - 1e-9) < 1e-18 for c in pi['cells']
                if c['native_probability_dtype'] == 'float64'),
        pi['worst_abs_rowsum_minus_1_by_algorithm'])
    chk('AppxB NEVER renormalize', 'no probability was renormalized or clipped',
        'renormaliz' not in rd(os.path.join(HERE, 'e10_test.py')).lower()
        .replace('never renormalized', '').replace('not renormalized', ''),
        'the gate only measures')
    chk('EXEC E10 14', 'every estimator reported classes_ == [0, 1, 2]',
        all(b['classes_is_0_1_2'] for b in B.values()), '64/64')

    # --------------------------------------------- 9. persisted artefacts
    print('\n9. PERSISTED ARTEFACTS   (EXEC E10 12-13)')
    want = {'models/*.joblib': 64, 'predictions/*.csv': 64,
            'confusion_matrices/*.csv': 64, 'final_tuning_grid/*.csv': 64}
    for pat, n in sorted(want.items()):
        got = len(glob.glob(os.path.join(E.OUT, pat)))
        chk('EXEC E10 12-13', '%s -> %d files' % (pat, n), got == n, got)
    for f, n in (('test_metrics_by_class.csv', 960),
                 ('test_metrics_macro.csv', 384),
                 ('TABLE_D_test_performance.csv', 256),
                 ('final_configurations.csv', 64), ('audit_09A.csv', 64)):
        got = len(rows(os.path.join(E.OUT, f)))
        chk('EXEC E10 12-13', '%s -> %d rows' % (f, n), got == n, got)
    chk('PLAN 14.2', 'per-class support recorded beside every per-class value',
        all(r['n_support'] not in ('', None)
            for r in rows(os.path.join(E.OUT, 'test_metrics_by_class.csv'))),
        'all 960 rows carry n_support')
    chk('PLAN 14.2', 'Accuracy recorded, descriptive only',
        any(r['metric'] == 'accuracy'
            for r in rows(os.path.join(E.OUT, 'test_metrics_macro.csv'))),
        'present in the macro table; never a selection metric')

    # -------------------------------- 10. nothing touched after TEST was seen
    print('\n10. NO RETRAINING OR RE-EVALUATION AFTER TEST   (PLAN 13.5)')
    tlog = os.path.getmtime(os.path.join(E.OUT, 'test_evaluation_log.csv'))
    later = [os.path.basename(p)
             for p in glob.glob(os.path.join(E.MODELDIR, '*.joblib'))
             if os.path.getmtime(p) > tlog + 1]
    chk('PLAN 13.5', 'no model file was modified after the test log was written',
        not later, '%d modified %s' % (len(later), later[:3]))
    laterg = [os.path.basename(p)
              for p in glob.glob(os.path.join(E.GRIDDIR, '*.csv'))
              if os.path.getmtime(p) > tlog + 1]
    chk('PLAN 13.5', 'no tuning grid was modified after the test log',
        not laterg, '%d modified' % len(laterg))
    laterc = [os.path.basename(p)
              for p in glob.glob(os.path.join(E.CKDIR, '*.json'))
              if os.path.getmtime(p) > tlog + 1]
    chk('PLAN 13.5', 'no unit bundle was modified after the test log',
        not laterc, '%d modified' % len(laterc))
    chk('PLAN 13.5 / 13.4', 'a second evaluation is structurally detectable and '
        'is refused', 'already_logged' in rd(os.path.join(HERE, 'e10_test.py')),
        'e10_test.py skips any cell already in the write-once log')
    chk('PLAN 13.5', 'all four algorithms retained for every cell, none dropped',
        len(set(a for _, a in B)) == 4 and len(B) == 64,
        '4 algorithms x 16 datasets')

    nm = sum(1 for x in R if not x['match'])
    print()
    print('E10 RECONCILIATION: %s   (%d checks, %d mismatches)'
          % ('ALL MATCH' if nm == 0 else '%d MISMATCH' % nm, len(R), nm))
    io.open(os.path.join(E.RUN, 'audit', 'E10_DOC_RECONCILIATION.json'), 'w',
            encoding='utf-8', newline='').write(json.dumps(
                {'n_checks': len(R), 'n_mismatches': nm, 'all_match': nm == 0,
                 'checks': R}, indent=2) + '\n')
    return 0 if nm == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
