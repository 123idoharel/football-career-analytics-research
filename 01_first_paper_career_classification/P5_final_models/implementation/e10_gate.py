# -*- coding: utf-8 -*-
"""E10 PRE-TEST GATE.  The seal stays intact unless every check here passes.

This is the only thing standing between the finished pre-TEST work and the single
planned test evaluation. It verifies, from the artefacts on disk and not from any
in-memory claim:

  1. all 64 units accepted, exactly once, nothing partial or duplicated
  2. AUDIT 09-A passes for all 64 - the final pipeline's own selector reproduced
     E07's reported set in members AND order, with a matching sha256
  3. COMPLETE TUNING-GRID PERSISTENCE for all 64 - one row per evaluated
     configuration, row count == grid_size, grid_position exactly
     0..grid_size-1 with no gap and no duplicate, every row carrying its
     config_id, imbalance arm and inner score
  4. the recorded winner is the configuration the persisted grid itself implies
     under the frozen tie-break - so the winner is re-derivable from disk, which
     is precisely what E08 could not offer
  5. every final configuration belongs to its frozen grid
  6. no TEST identifier appears anywhere in the pre-TEST output
  7. the final inner split used was the frozen one, and it partitions TRAIN
  8. nothing from E09 is referenced by any E10 pre-TEST script

Exit code 0 = the seal MAY be broken. Anything else = STOP, seal intact.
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

A = []


def chk(lab, cond, detail=''):
    A.append({'assertion': lab, 'pass': bool(cond), 'detail': str(detail)[:400]})
    print('  %-5s %-76s %s' % ('PASS' if cond else 'FAIL', lab[:76],
                               str(detail)[:80]))
    return bool(cond)


def main():
    units = E.all_units()
    print('=' * 94)
    print('E10 PRE-TEST GATE   (the sealed TEST set has NOT been opened)')
    print('=' * 94)

    # ---------------------------------------------------- 1. acceptance
    print('\n1. UNIT ACCEPTANCE')
    done = sorted(os.path.basename(p)[:-5]
                  for p in glob.glob(os.path.join(E.CKDIR, '*.done')))
    bund = sorted(os.path.basename(p)[:-5]
                  for p in glob.glob(os.path.join(E.CKDIR, '*.json')))
    want = sorted(E.unit_name(d, a) for d, a in units)
    chk('exactly 64 units accepted', len(done) == 64, len(done))
    chk('the accepted set is exactly the 64 planned units', done == want,
        'missing %d, unexpected %d' % (len(set(want) - set(done)),
                                       len(set(done) - set(want))))
    chk('one bundle per accepted unit', bund == want, len(bund))
    chk('no leftover .tmp files', not glob.glob(os.path.join(E.CKDIR, '*.tmp'))
        and not glob.glob(os.path.join(E.GRIDDIR, '*.tmp'))
        and not glob.glob(os.path.join(E.MODELDIR, '*.tmp')), 'none')
    chk('one persisted model per unit',
        len(glob.glob(os.path.join(E.MODELDIR, '*.joblib'))) == 64,
        len(glob.glob(os.path.join(E.MODELDIR, '*.joblib'))))

    B = {}
    for d, a in units:
        p = E.ck_path(d, a)
        if os.path.exists(p):
            B[(d, a)] = json.load(io.open(p, encoding='utf-8'))
    chk('all 64 bundles readable', len(B) == 64, len(B))
    if len(B) != 64:
        return report(False)

    # ---------------------------------------------------- 2. AUDIT 09-A
    print('\n2. AUDIT 09-A   (must pass BEFORE the seal is broken)')
    F = E.FinalData()
    bad_mem = [k for k, b in B.items() if not b['audit_09A_members_match']]
    bad_sha = [k for k, b in B.items() if b['audit_09A_checksum_match'] is not True]
    bad_all = [k for k, b in B.items() if b['audit_09A_pass'] is not True]
    chk('selector output equals E07 set in MEMBERS AND ORDER, all 64',
        not bad_mem, '%d offenders %s' % (len(bad_mem), bad_mem[:3]))
    chk('sha256 of the selected set matches the E07 checksum, all 64',
        not bad_sha, '%d offenders %s' % (len(bad_sha), bad_sha[:3]))
    chk('AUDIT 09-A verdict PASS for all 64 cells', not bad_all,
        '%d offenders %s' % (len(bad_all), bad_all[:3]))
    # independently re-verify against E07 on disk, not against the bundle's own claim
    indep = []
    for (d, a), b in B.items():
        e07 = list(F.e07_sets.get(d) or [])
        if list(b['selected_final']) != e07:
            indep.append((d, a))
        if L.fset_checksum(b['selected_final']) != F.e07_checksums.get(d):
            indep.append((d, a))
    chk('re-verified independently against E07 artefacts on disk', not indep,
        '%d offenders %s' % (len(indep), sorted(set(indep))[:3]))
    chk('every estimator reports classes_ == [0, 1, 2]',
        all(b['classes_is_0_1_2'] for b in B.values()),
        sum(1 for b in B.values() if b['classes_is_0_1_2']))

    # -------------------------------- 3. complete tuning-grid persistence
    print('\n3. COMPLETE TUNING-GRID PERSISTENCE   (the hard gate added for E10)')
    missing, wrong_n, gaps, dup, badcol = [], [], [], [], []
    REQ = ('dataset_id', 'algorithm', 'grid_position', 'config_id', 'imbalance',
           'inner_macro_roc_auc_ovr', 'n_selected_in_this_fit')
    grid_rows = {}
    for d, a in units:
        p = E.grid_path(d, a)
        if not os.path.exists(p):
            missing.append((d, a))
            continue
        with io.open(p, encoding='utf-8-sig', newline='') as fh:
            rr = list(csv.DictReader(fh))
        grid_rows[(d, a)] = rr
        gs = L.GRID_SIZE[a]
        if len(rr) != gs:
            wrong_n.append((d, a, len(rr), gs))
        pos = [int(r['grid_position']) for r in rr]
        if sorted(pos) != list(range(gs)):
            gaps.append((d, a))
        if len(set(pos)) != len(pos):
            dup.append((d, a))
        miss = [c for c in REQ if c not in (rr[0] if rr else {})]
        if miss:
            badcol.append((d, a, miss))
    chk('a grid file exists for all 64 units', not missing,
        '%d missing %s' % (len(missing), missing[:3]))
    chk('row count equals grid_size in every file', not wrong_n,
        '%d offenders %s' % (len(wrong_n), wrong_n[:3]))
    chk('grid_position covers exactly 0..grid_size-1, no gap', not gaps,
        '%d offenders %s' % (len(gaps), gaps[:3]))
    chk('no duplicate grid_position in any file', not dup,
        '%d offenders %s' % (len(dup), dup[:3]))
    chk('every required column present in every file', not badcol,
        '%d offenders %s' % (len(badcol), badcol[:3]))
    tot = sum(len(v) for v in grid_rows.values())
    chk('persisted configurations total 32,000 - the full final-tuning compute',
        tot == 32000, tot)
    nscore = sum(1 for v in grid_rows.values() for r in v
                 if r['inner_macro_roc_auc_ovr'] not in ('', None))
    chk('every persisted row carries an inner score', nscore == tot,
        '%d of %d' % (nscore, tot))
    arms = set(r['imbalance'] for v in grid_rows.values() for r in v)
    chk('both imbalance arms appear in the persisted grids',
        arms == {'smote', 'weight'}, sorted(arms))

    # ------------------- 4. the winner is re-derivable FROM THE PERSISTED GRID
    print('\n4. WINNER RE-DERIVABLE FROM DISK   (what E08 could not offer)')
    mismatch = []
    for (d, a), rr in grid_rows.items():
        gs = L.GRID_SIZE[a]
        grid = {g: (cfg, imb) for g, cfg, imb in L.enumerate_grid(a)}
        cand = []
        for r in rr:
            g = int(r['grid_position'])
            cfg, imb = grid[g]
            s = float(r['inner_macro_roc_auc_ovr'])
            cand.append((-s, L.tie_break_key(a, cfg, imb, g), g))
        cand.sort(key=lambda t: (t[0], t[1], t[2]))
        if L.config_id(a, cand[0][2]) != B[(d, a)]['final_config_id']:
            mismatch.append((d, a, L.config_id(a, cand[0][2]),
                             B[(d, a)]['final_config_id']))
    chk('re-applying the frozen tie-break to the persisted grid reproduces the '
        'recorded winner, all 64', not mismatch,
        '%d offenders %s' % (len(mismatch), mismatch[:2]))

    # ---------------------------------------------- 5. winner inside its grid
    print('\n5. CONFIGURATION LEGALITY')
    notin = []
    for (d, a), b in B.items():
        gp = b['final_grid_position']
        if not (0 <= gp <= L.GRID_SIZE[a] - 1):
            notin.append((d, a, gp))
        if b['final_config_id'] != L.config_id(a, gp):
            notin.append((d, a, 'config_id/grid_position disagree'))
        if b['final_imbalance'] not in ('smote', 'weight'):
            notin.append((d, a, b['final_imbalance']))
    chk('every final configuration belongs to its frozen grid', not notin,
        '%d offenders %s' % (len(notin), notin[:3]))
    chk('every unit evaluated its full grid', all(
        b['n_configs_evaluated'] == L.GRID_SIZE[b['algorithm']]
        for b in B.values()), 'all 64')
    chk('no configuration failed in any unit',
        all(b['n_configs_failed'] == 0 for b in B.values()),
        sum(b['n_configs_failed'] for b in B.values()))

    # ------------------------------------------------------ 6. seal intact
    print('\n6. THE SEAL IS STILL INTACT')
    tids = {}
    for d in C.DATASETS:
        tids[d] = set(str(x) for x in F.d.test.get(d, set()))
    nt = sum(len(v) for v in tids.values())
    chk('TEST id universe is non-empty, so this check is not vacuous', nt > 0,
        '%d test ids across 16 datasets' % nt)
    hits = []
    for p in (glob.glob(os.path.join(E.GRIDDIR, '*.csv'))
              + glob.glob(os.path.join(E.CKDIR, '*.json'))):
        txt = io.open(p, encoding='utf-8', errors='replace').read()
        d = os.path.basename(p).split('__')[0].replace('_LOGREG', '') \
            .replace('_RF', '').replace('_XGB', '').replace('_MLP', '')
        for t in tids.get(d, set()):
            if ('"%s"' % t) in txt or (',%s,' % t) in txt:
                hits.append((os.path.basename(p), t))
                break
    chk('no TEST identifier appears in any E10 pre-TEST artefact', not hits,
        '%d offenders %s' % (len(hits), hits[:3]))
    # These two are satisfiable ONLY ONCE, before the seal is broken. After the
    # single evaluation they fail permanently and BY DESIGN: e10_test.py re-runs
    # this gate and refuses to proceed on anything but a fresh PASS, so a failing
    # gate here is a second structural guard against a second evaluation,
    # independent of the write-once log. A post-TEST FAIL on exactly these two,
    # with every other assertion passing, is the CORRECT post-TEST state.
    npred = len(glob.glob(os.path.join(E.OUT, 'predictions', '*')))
    haslog = os.path.exists(os.path.join(E.OUT, 'test_evaluation_log.csv'))
    chk('no test-prediction artefact exists yet (pre-TEST only; expected to FAIL '
        'once the seal has been broken)', npred == 0,
        'none' if npred == 0 else '%d prediction file(s) present - the seal HAS '
        'been broken, as recorded' % npred)
    chk('the write-once test evaluation log does not exist yet (pre-TEST only; '
        'expected to FAIL once the seal has been broken)', not haslog,
        'absent, as required before the single evaluation' if not haslog
        else 'present - the single evaluation has been performed and logged')
    # Representation identity, read from the authoritative artefact. An earlier
    # version of this check pointed at e00_setup/ENVIRONMENT.json, which does not
    # exist - RUN_IDENTITY.json sits at the checkpoint root - and fell through to
    # an unconditional True, making the assertion vacuous.
    rid = json.load(io.open(os.path.join(E.CKPT, 'RUN_IDENTITY.json'),
                            encoding='utf-8'))
    chk('this run is the RAW representation, per RUN_IDENTITY.json',
        rid.get('representation_id') == 'RAW',
        '%s (%s)' % (rid.get('representation_id'),
                     rid.get('representation_label')))

    # ----------------------------------------- 7. frozen final inner split
    print('\n7. THE FINAL INNER SPLIT WAS THE FROZEN ONE')
    bad_split = []
    for d in C.DATASETS:
        itr = set(F.inner_ids(d, 'INNER_TRAIN'))
        iva = set(F.inner_ids(d, 'INNER_VAL'))
        tr = set(F.train_ids(d))
        if (itr | iva) != tr or (itr & iva):
            bad_split.append(d)
    chk('INNER_SPLIT_FINAL partitions the TRAIN rows exactly, all 16 datasets',
        not bad_split, bad_split or 'exact partition')
    nb = [(d, a) for (d, a), b in B.items()
          if b['n_inner_train'] + b['n_inner_val'] != b['n_train']]
    chk('every unit used the full TRAIN rows via that split', not nb,
        '%d offenders %s' % (len(nb), nb[:3]))

    # --------------------------------------------- 8. no E09 influence
    print('\n8. E09 HAD NO INFLUENCE ON E10')
    src = ''
    for f in ('e10_lib.py', 'e10_worker.py', 'e10_run.py'):
        for ln in io.open(os.path.join(HERE, f), encoding='utf-8'):
            t = ln.split('#')[0]
            src += t
    refs = [k for k in ('e09_cv_results', 'cv_summary', 'TABLE_C',
                        'outer_fold_metrics', 'feature_selection_stability')
            if k in src]
    chk('no E10 pre-TEST script references any E09 artefact', not refs, refs
        or 'no E09 reference in executable lines')

    return report(all(x['pass'] for x in A))


def report(ok):
    print()
    seal_only = all(x['pass'] for x in A
                    if 'pre-TEST only' not in x['assertion'])
    nf = sum(1 for x in A if not x['pass'])
    if ok:
        verdict = 'PASS - the seal MAY now be broken'
    elif seal_only:
        verdict = ('POST-TEST - the only failures are the two seal-state '
                   'assertions, which are satisfiable once and have correctly '
                   'flipped; every other assertion still passes, and this state '
                   'permanently prevents a second evaluation')
    else:
        verdict = 'FAIL - STOP, SEAL INTACT'
    print('E10 PRE-TEST GATE: %s   (%d assertions, %d failed)'
          % (verdict, len(A), nf))
    out = {'gate': 'E10 pre-TEST', 'all_pass': ok,
           'post_test_state_with_only_seal_assertions_failing': bool(
               not ok and seal_only),
           'n_assertions': len(A),
           'n_failed': sum(1 for x in A if not x['pass']), 'assertions': A}
    d = os.path.join(E.RUN, 'audit')
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(os.path.join(d, 'E10_PRETEST_GATE.json'), 'w', encoding='utf-8',
            newline='').write(json.dumps(out, indent=2) + '\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
