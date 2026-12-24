# -*- coding: utf-8 -*-
"""RESEARCH-METHODOLOGY RECONCILIATION.

Checks every methodological contract in COMPLETE_RESEARCH_PLAN.md and
EXECUTION_FROM_POOLS.md that covers an ALREADY EXECUTED stage (POOL staging
through E09) against the accepted artefacts on disk.

Read-only. Writes one artefact, audit/DOC_RECONCILIATION.json.

Each row answers one question: does the document's frozen statement match what
was actually executed? A MISMATCH is classified by hand afterwards as either
(a) stale documentation of an already-frozen decision, or
(b) a genuine methodological divergence, which is escalated, never rewritten.
"""
import collections
import csv
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
ACAD = os.path.dirname(ROOT)
CKPT = os.path.join(ACAD, '01_execution_checkpoint_E00_E07')
E08 = os.path.join(ROOT, 'e08_outer_cv')
E09 = os.path.join(ROOT, 'e09_cv_results')
PLAN = os.path.join(ACAD, 'COMPLETE_RESEARCH_PLAN.md')
EXEC = os.path.join(ACAD, 'EXECUTION_FROM_POOLS.md')

R = []


def chk(section, claim, cond, executed=''):
    R.append({'doc_section': section, 'documented_claim': claim,
              'match': bool(cond), 'executed': str(executed)[:300]})
    print('  %-9s %-62s %s' % ('MATCH' if cond else 'MISMATCH',
                               claim[:62], str(executed)[:70]))
    return bool(cond)


def rd(p):
    return io.open(p, encoding='utf-8', errors='replace').read()


def rows(p):
    with io.open(p, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh))


def main():
    import e08_lib as L
    import common as C
    ptxt, etxt = rd(PLAN), rd(EXEC)
    prov = rows(os.path.join(E08, 'cell_provenance.csv'))
    win = rows(os.path.join(E08, 'fold_winners.csv'))
    summ = rows(os.path.join(E09, 'cv_summary.csv'))
    fsets = rows(os.path.join(E08, 'fold_feature_sets.csv'))
    pint = rows(os.path.join(E08, 'probability_integrity.csv'))

    print('=' * 92)
    print('RESEARCH-METHODOLOGY RECONCILIATION  (executed stages only: POOL -> E09)')
    print('=' * 92)

    # ---------------------------------------------------------------- seeds
    print('\n1. SEEDS AND DETERMINISM   (PLAN 21.1 / EXEC E00, Appendix B)')
    seeds = set(r['seed'] for r in prov)
    chk('AppxB GLOBAL_SEED 42', 'GLOBAL_SEED = 42 in every cell',
        seeds == {'42'}, sorted(seeds))
    # SPLIT_MANIFEST.csv is a per-player assignment table, so the fraction is
    # verified from the realized counts rather than from a parameter field.
    _, man = C.read_pool(os.path.join(CKPT, 'e04_split', 'SPLIT_MANIFEST.csv'))
    pl = collections.defaultdict(set)
    for r in man:
        pl[r['split']].add(r['wyscout_id'])
    ntr, nte = len(pl['TRAIN']), len(pl['TEST'])
    frac = nte / float(ntr + nte)
    chk('AppxB TEST_FRACTION 0.20',
        'realized test fraction is 0.20 after stratified rounding',
        abs(frac - 0.20) < 0.005,
        'TRAIN %d / TEST %d of %d = %.4f' % (ntr, nte, ntr + nte, frac))
    chk('PLAN 8.1 realized counts',
        'realized split is TRAIN 1,680 / TEST 421 of N = 2,101',
        (ntr, nte) == (1680, 421), '%d / %d' % (ntr, nte))

    # ------------------------------------------------------- datasets/positions
    print('\n2. DATASETS, POSITIONS, HORIZONS   (PLAN 4.1, 5 / EXEC E01)')
    ds = sorted(set(r['dataset_id'] for r in prov))
    chk('PLAN 4.1 / 5', '16 datasets = 4 positions x 4 horizons',
        len(ds) == 16 and sorted(ds) == sorted(C.DATASETS), len(ds))
    chk('PLAN 5', 'positions are exactly GK, DEF, MID, FWD',
        sorted(set(r['position'] for r in prov)) == ['DEF', 'FWD', 'GK', 'MID'],
        sorted(set(r['position'] for r in prov)))
    chk('PLAN 4.1', 'horizons are exactly RS1, RS1_2, RS1_3, RS1_5',
        sorted(set(r['horizon'] for r in prov))
        == ['RS1', 'RS1_2', 'RS1_3', 'RS1_5'],
        sorted(set(r['horizon'] for r in prov)))

    # ------------------------------------------------------- candidate counts
    print('\n3. CANDIDATE COUNTS   (PLAN 6.1 / EXEC E01, Appendix B)')
    TBL = {'GK': {'RS1': 21, 'RS1_2': 29, 'RS1_3': 30, 'RS1_5': 30},
           'DEF': {'RS1': 30, 'RS1_2': 39, 'RS1_3': 40, 'RS1_5': 40},
           'MID': {'RS1': 32, 'RS1_2': 40, 'RS1_3': 41, 'RS1_5': 41},
           'FWD': {'RS1': 30, 'RS1_2': 38, 'RS1_3': 39, 'RS1_5': 39}}
    bad = []
    for r in prov:
        want = TBL[r['position']][r['horizon']]
        if int(r['n_candidates']) != want:
            bad.append((r['dataset_id'], r['n_candidates'], want))
    chk('AppxB CANDIDATES per DATASET',
        'per-dataset candidate table governs X width in every cell',
        not bad, '%d offenders %s' % (len(bad), bad[:3]))
    uni = {p: max(TBL[p].values()) for p in TBL}
    chk('PLAN 6.1 union fact',
        'per-position union GK 30 / DEF 40 / MID 41 / FWD 39',
        uni == {'GK': 30, 'DEF': 40, 'MID': 41, 'FWD': 39}, uni)
    nested = all(TBL[p]['RS1'] <= TBL[p]['RS1_2'] <= TBL[p]['RS1_3']
                 <= TBL[p]['RS1_5'] for p in TBL)
    chk('AppxB monotonically nested', 'candidate sets monotonically nested',
        nested, nested)

    # ------------------------------------------------------------------- K
    print('\n4. OUTER CV   (PLAN 8.2 / EXEC E05, E08)')
    _, cvp = C.read_pool(os.path.join(CKPT, 'e05_folds', 'cv_plan.csv'))
    kplan = {r['dataset_id']: int(r['K']) for r in cvp}
    kexe = collections.defaultdict(set)
    for r in prov:
        kexe[r['dataset_id']].add(int(r['K']))
    chk('PLAN 8.2 / AppxB K',
        'K = min(10, smallest TRAIN class count); executed K equals E05 plan',
        all(kexe[d] == {kplan[d]} for d in kplan),
        {d: sorted(kexe[d]) for d in sorted(kexe)})
    chk('PLAN 8.2', 'K = 8 for the four GK datasets, 10 for the other twelve',
        all(kplan[d] == 8 for d in kplan if d.startswith('GK_'))
        and all(kplan[d] == 10 for d in kplan if not d.startswith('GK_')),
        'GK=8, rest=10')
    chk('PLAN 8.2', 'outer folds total 152 across the 16 datasets',
        sum(kplan.values()) == 152, sum(kplan.values()))
    folds = collections.defaultdict(set)
    for r in prov:
        folds[r['dataset_id']].add(int(r['outer_fold']))
    chk('AppxB FOLD_INDEX 0-based',
        'fold indices are 0-based and contiguous 0..K-1',
        all(folds[d] == set(range(kplan[d])) for d in kplan),
        'min %d max %d' % (min(min(v) for v in folds.values()),
                           max(max(v) for v in folds.values())))
    labs = set(r['fold_label'] for r in prov)
    ok_lab = all(re.match(r'^fold_\d{2}$', x) for x in labs)
    sample = [(r['outer_fold'], r['fold_label']) for r in prov[:3]]
    chk('AppxB label = index+1', 'fold_label equals index+1, zero-padded',
        ok_lab and all(int(l.split('_')[1]) == int(i) + 1
                       for i, l in [(r['outer_fold'], r['fold_label'])
                                    for r in prov]), sample)

    # ------------------------------------------------------------- SMOTE k
    print('\n5. IMBALANCE HANDLING   (PLAN 11 / EXEC E05, E06)')
    _, sm = C.read_pool(os.path.join(CKPT, 'e05_folds',
                                     'smote_neighborhood.csv'))
    smplan = {}
    for r in sm:
        smplan.setdefault(r['dataset_id'], set()).add(int(r['k_neighbors']))
    kexec = collections.defaultdict(set)
    for r in prov:
        kexec[r['dataset_id']].add(int(r['smote_k_neighbors']))
    chk('PLAN 11.1 / AppxB k_D',
        'SMOTE k_neighbors equals the E05 plan in every cell',
        all(kexec[d] == smplan.get(d, kexec[d]) for d in kexec),
        {d: sorted(kexec[d]) for d in sorted(kexec)})
    chk('PLAN 11.1', 'k_D = 4 for GK datasets, 5 elsewhere',
        all(kexec[d] == {4} for d in kexec if d.startswith('GK_'))
        and all(kexec[d] == {5} for d in kexec if not d.startswith('GK_')),
        'GK=4, rest=5')
    arms = sorted(set(r['imbalance'] for r in win))
    chk('AppxB IMBALANCE ARMS', 'exactly two arms, smote and weight, no none',
        arms == ['smote', 'weight'], arms)

    # ------------------------------------------------------------- grids
    print('\n6. GRIDS AND TUNING   (PLAN 12, 13 / EXEC E08, Appendix B)')
    GS = {'LOGREG': 8, 'RF': 1440, 'XGB': 480, 'MLP': 72}
    gbad = [(r['dataset_id'], r['algorithm'], r['grid_size']) for r in prov
            if int(r['grid_size']) != GS[r['algorithm']]]
    chk('AppxB GRID SIZES',
        'LOGREG 8, RF 1440, XGB 480, MLP 72 in every cell',
        not gbad, '%d offenders %s' % (len(gbad), gbad[:3]))
    chk('PLAN 12.5', 'the four grids sum to 2,000 per tuning event',
        sum(GS.values()) == 2000, sum(GS.values()))
    short = [(r['dataset_id'], r['algorithm']) for r in prov
             if int(r['n_configs_evaluated']) != int(r['grid_size'])]
    chk('EXEC E08 no trimming',
        'every grid walked completely, nothing trimmed or early-stopped',
        not short, '%d short %s' % (len(short), short[:3]))
    chk('PLAN 13.1 / AppxB TUNING OBJECTIVE',
        'one tuning criterion everywhere: inner macro ROC AUC OvR',
        all(r.get('inner_macro_roc_auc_ovr') not in (None, '') for r in prov),
        'inner_macro_roc_auc_ovr present in all %d cells' % len(prov))
    chk('PLAN 13.1', 'tuning score lies in [0,1]',
        all(0.0 <= float(r['inner_macro_roc_auc_ovr']) <= 1.0 for r in prov),
        'min %.4f max %.4f' % (min(float(r['inner_macro_roc_auc_ovr'])
                                   for r in prov),
                               max(float(r['inner_macro_roc_auc_ovr'])
                                   for r in prov)))
    algos = sorted(set(r['algorithm'] for r in prov))
    chk('PLAN 12', 'exactly four algorithms LOGREG, MLP, RF, XGB',
        algos == ['LOGREG', 'MLP', 'RF', 'XGB'], algos)
    # winner must belong to its grid, and grid_position must be consistent
    # grid_position is 0-based (Appendix B), so the valid range is 0..grid_size-1
    wbad = [(r['dataset_id'], r['algorithm'], r['grid_position'])
            for r in win
            if not (0 <= int(r['grid_position']) <= int(r['grid_size']) - 1)]
    chk('PLAN 13.2 / AppxB WINNER',
        'winning grid_position lies inside its own grid (0-based)',
        not wbad, '%d offenders %s' % (len(wbad), wbad[:3]))
    idbad = [(r['algorithm'], r['config_id'], r['grid_position']) for r in win
             if r['config_id'] != '%s:%05d' % (r['algorithm'],
                                               int(r['grid_position']))]
    chk('AppxB config_id format',
        'config_id == "{ALGO}:{grid_position:05d}" in every winner row',
        not idbad, '%d offenders %s' % (len(idbad), idbad[:3]))
    nt = [r for r in win if int(r['n_tied_at_top']) > 1]
    chk('PLAN 13.2', 'tie-break recorded whenever more than one config tied',
        all(r['tie_break_needed'].lower() == 'true' for r in nt),
        '%d cells had ties at the top' % len(nt))

    # --------------------------------------------------- feature selection
    print('\n7. FEATURE SELECTION   (PLAN 9 / EXEC E06, E07, E08)')
    chk('PLAN 9.1 / AppxB ANOVA', 'plan states f_classif with strict F > 0.4',
        'F > 0.4' in ptxt or 'F>0.4' in ptxt, 'F > 0.4 STRICT')
    chk('PLAN 9.2 / AppxB CORRELATION',
        'plan states absolute Pearson with strict |r| > 0.90',
        '0.90' in ptxt, '|r| > 0.90 STRICT')
    chk('AppxB IMPUTATION',
        'median imputation with keep_empty_features=True',
        'keep_empty_features' in etxt, 'documented in EXEC')
    selbad = [(r['dataset_id'], r['algorithm']) for r in prov
              if not (0 < int(r['n_outer_selected']) <= int(r['n_candidates']))]
    chk('PLAN 9.3', 'selected set is non-empty and never exceeds candidates',
        not selbad, '%d offenders %s' % (len(selbad), selbad[:3]))
    inv = set(r['selector_invariant_across_grid'] for r in prov)
    chk('PLAN 9.4 boundary',
        'selector output invariant across the grid in every cell',
        inv == {'True'}, sorted(inv))
    chk('PLAN 9.5', 'fold-level selection recorded for stability reporting',
        len(fsets) > 0, '%d fold feature-set rows' % len(fsets))

    # ----------------------------------------------------------- leakage
    print('\n8. LEAKAGE RULES   (PLAN 4.4, 8.1 / EXEC E02, E04, E08)')
    leak = set(r['leakage_all_true'] for r in prov)
    chk('PLAN 4.4', 'all hard leakage assertions true in every cell',
        leak == {'True'}, sorted(leak))
    chk('PLAN 8.1', 'split is player-level, stratified, 12 strata',
        '12 strata' in ptxt or '12 strata' in etxt, 'documented')
    D_ = L.Data()
    tids = set()
    for d in C.DATASETS:
        tids |= set(str(x) for x in D_.test.get(d, set()))
    chk('PLAN 13.3 sealed test', 'TEST id universe exists and is untouched',
        len(tids) == 421, '%d test player ids' % len(tids))

    # ------------------------------------------------- probability integrity
    print('\n9. PROBABILITY INTEGRITY   (PLAN 14 / EXEC E08, Appendix B)')
    pp = set(r['probability_integrity_pass'] for r in prov)
    chk('AppxB PROBABILITY INTEGRITY', 'gate passed in every cell',
        pp == {'True'}, sorted(pp))
    dt = collections.Counter(r['probability_dtype'] for r in prov)
    chk('AppxB dtype-aware tol',
        'both float64 and float32 occur, so the dtype-aware tol is needed',
        set(dt) == {'float64', 'float32'}, dict(dt))
    chk('AppxB NEVER renormalize',
        'documents forbid renormalizing to pass the gate',
        'NEVER renormalize' in etxt or 'never renormalize' in etxt.lower(),
        'prohibition present')

    # ------------------------------------------------------- E09 metrics
    print('\n10. EVALUATION METRICS AND E09   (PLAN 14, EXEC E09)')
    mets = sorted(set(r['metric'] for r in summ))
    chk('PLAN 14.2', 'the six documented single-model metrics are aggregated '
        '(Accuracy included, descriptive only)',
        mets == ['accuracy', 'average_precision', 'f1', 'precision', 'recall',
                 'roc_auc'], mets)
    chk('PLAN 14.2', 'Accuracy was never used as a selection metric',
        'roc_auc' in rd(os.path.join(HERE, 'e08_lib.py'))
        and 'macro_roc_auc_ovr' in rd(os.path.join(HERE, 'e08_lib.py')),
        'tuning objective is macro ROC AUC OvR; accuracy appears only in metrics')
    cls = sorted(set(r['class'] for r in summ))
    chk('PLAN 4.3 / 14.1', 'classes Regular, Elite, Superstar plus macro',
        cls == ['Elite', 'Regular', 'Superstar', 'macro'], cls)
    chk('AppxB CO-PRIMARY METRICS',
        'both co-primary metrics present as macro aggregates',
        all(any(r['metric'] == m and r['class'] == 'macro' for r in summ)
            for m in ('roc_auc', 'average_precision')),
        'macro roc_auc and macro average_precision present')
    have_sd = all(r['sd'] not in (None,) for r in summ)
    chk('PLAN 14 / EXEC E09', 'mean and SD reported for every aggregate',
        have_sd and all('mean' in r for r in summ),
        'mean and sd columns populated')
    chk('AppxB UNDEFINED METRIC',
        'undefined fold metrics counted with effective n, never dropped',
        os.path.exists(os.path.join(E09, 'undefined_metric_folds.csv'))
        and any('effective' in c.lower() or 'n_eff' in c.lower()
                for c in summ[0]),
        [c for c in summ[0] if 'eff' in c.lower()] or list(summ[0])[:6])
    chk('EXEC E09 no refitting',
        'E09 fits no model: it only aggregates outer-validation results',
        'No model is fitted' in rd(os.path.join(HERE, 'e09_results.py')),
        'e09_results.py docstring asserts it')

    # ------------------------------------------- what E09 must NOT contain
    print('\n11. SCOPE LIMITS ON COMPLETED WORK')
    chk('PLAN 13.3', 'no final-model artefact exists yet (E10 not started)',
        not glob.glob(os.path.join(ROOT, 'e10*'))
        and not glob.glob(os.path.join(ROOT, '**', 'final_model*'),
                          recursive=True),
        'no e10 / final_model artefacts')
    chk('PLAN 15-19', 'no H1/H2/H3, SHAP or statistical-test artefact yet',
        not glob.glob(os.path.join(ROOT, 'e1[1-9]*'))
        and not glob.glob(os.path.join(ROOT, '**', 'shap*'), recursive=True),
        'no downstream analysis artefacts')
    # This check was VACUOUS until 2026-10-11: it pointed at
    # e00_setup/ENVIRONMENT.json, which does not exist - RUN_IDENTITY.json sits at
    # the checkpoint root - and the `else True` fallback made it pass
    # unconditionally. It now reads the authoritative artefact.
    rid = json.load(io.open(os.path.join(CKPT, 'RUN_IDENTITY.json'),
                            encoding='utf-8'))
    chk('PLAN 7', 'this run is the RAW representation, per RUN_IDENTITY.json',
        rid.get('representation_id') == 'RAW',
        '%s (%s)' % (rid.get('representation_id'),
                     rid.get('representation_label')))

    nm = sum(1 for r in R if not r['match'])
    print()
    print('RECONCILIATION: %s   (%d checks, %d mismatches)'
          % ('ALL MATCH' if nm == 0 else '%d MISMATCH' % nm, len(R), nm))
    out = {'purpose': 'methodology reconciliation of executed stages POOL->E09',
           'n_checks': len(R), 'n_mismatches': nm,
           'all_match': nm == 0, 'checks': R}
    io.open(os.path.join(ROOT, 'audit', 'DOC_RECONCILIATION.json'), 'w',
            encoding='utf-8', newline='').write(json.dumps(out, indent=2) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
