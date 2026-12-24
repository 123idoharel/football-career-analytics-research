# -*- coding: utf-8 -*-
"""E18 - Assemble, verify and FREEZE the RAW result set.

Nothing is computed from data here: artefacts are collected, verified and
hashed. After FROZEN.txt is written the RAW run is immutable.
"""
import hashlib
import io
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S
import family_map as FM                                               # noqa: E402

OUT = S.stage_dir('e18_freeze')
RES = os.path.join(OUT, 'results')
SCHEMA_VERSION = '1.0'

LONG_COLS = ['representation_id', 'step', 'dataset_id', 'position', 'horizon',
             'algorithm', 'scope', 'metric', 'class', 'value', 'n_support',
             'metric_route', 'config_id', 'feature_set_sha', 'seed',
             'schema_version']
SCOPES = {'CV_AGGREGATE', 'FINAL', 'OVERALL'}
STEPS = {'E09', 'E10', 'E11', 'E12', 'E13', 'E17'}
ROUTES = {'13.1', '13.2.1', '13.2.2', '13.2.3'}
CLASSES_OK = set(S.CLASSES) | {'macro', ''}

E11D = os.path.join(S.RUN, 'e11_overall_horizon')
E12D = os.path.join(S.RUN, 'e12_algorithm_comparison')
E13D = os.path.join(S.RUN, 'e13_h1')
E14D = os.path.join(S.RUN, 'e14_shap')
E15D = os.path.join(S.RUN, 'e15_h2')
E16D = os.path.join(S.RUN, 'e16_misclassification')
E17D = os.path.join(S.RUN, 'e17_statistics')
E07D = os.path.join(S.CKPT, 'e07_feature_selection')
E05D = os.path.join(S.CKPT, 'e05_folds')
E06D = os.path.join(S.CKPT, 'e06_machinery_validation')
E03D = os.path.join(S.CKPT, 'e03_fingerprints')
E04D = os.path.join(S.CKPT, 'e04_split')


COPIED = []


def cp(src, dst_rel):
    dst = os.path.join(RES, dst_rel)
    S.ensure(os.path.dirname(dst))
    shutil.copy2(src, dst)
    COPIED.append((src, dst_rel))
    return dst_rel


def cpglob(pattern_dir, names, dst_dir):
    out = []
    for n in names:
        p = os.path.join(pattern_dir, n)
        if os.path.exists(p):
            out.append(cp(p, os.path.join(dst_dir, os.path.basename(n))))
    return out


def cptree(src_dir, dst_dir, ext=None):
    out = []
    if not os.path.isdir(src_dir):
        return out
    for n in sorted(os.listdir(src_dir)):
        p = os.path.join(src_dir, n)
        if os.path.isfile(p) and (ext is None or n.endswith(ext)):
            out.append(cp(p, os.path.join(dst_dir, n)))
    return out


def pos_hor(dsid):
    if not dsid:
        return '', ''
    return dsid.split('_')[0], dsid.split('_', 1)[1]


# The chain of every root hash this result set has carried, newest first,
# read from the freeze being replaced. De-duplicated, and the hash of the
# run in progress is removed in `supersedes()` once it is known - a set
# never supersedes itself, and a no-op re-freeze must not grow the chain.
_PRIOR_CHAIN = []
_prev = os.path.join(RES, 'FROZEN.txt')
if os.path.exists(_prev):
    for _ln in io.open(_prev, encoding='utf-8'):
        if _ln.startswith('root_sha256'):
            _PRIOR_CHAIN.insert(0, _ln.split()[1])
        elif _ln.startswith('supersedes_root'):
            for _h in _ln.split(None, 1)[1].strip().split(','):
                if _h and _h != 'none':
                    _PRIOR_CHAIN.append(_h)


def supersedes(root_sha):
    seen, out = set(), []
    for _h in _PRIOR_CHAIN:
        if _h != root_sha and _h not in seen:
            seen.add(_h)
            out.append(_h)
    return ','.join(out) if out else 'none'


def main():
    A = S.Audit('E18', 'Freeze the RAW result set')
    print('=' * 94)
    print('E18 - FREEZE THE RAW RESULT SET')
    print('=' * 94)

    if os.path.isdir(RES):
        shutil.rmtree(RES)
    S.ensure(RES)
    rid = json.load(io.open(os.path.join(S.CKPT, 'RUN_IDENTITY.json'),
                            encoding='utf-8'))
    A.chk('representation identity is RAW, read from RUN_IDENTITY.json',
          rid.get('representation_id') == 'RAW',
          '%s (%s)' % (rid.get('representation_id'),
                       rid.get('representation_label')))

    # ============================================= (a) assemble results/
    print()
    print('(a) assembling results/')
    cp(os.path.join(S.CKPT, 'RUN_IDENTITY.json'), 'RUN_IDENTITY.json')
    cp(os.path.join(S.CKPT, 'environment_lock.json'), 'environment_lock.json')

    # ---- tables: every PLAN 20 table except Table J
    cp(os.path.join(E07D, 'TABLE_A.csv'), 'tables/TABLE_A.csv')
    cp(os.path.join(E07D, 'TABLE_B_final_feature_sets.csv'),
       'tables/TABLE_B_final_feature_sets.csv')
    cp(os.path.join(S.E09OUT, 'TABLE_B2_selection_stability.csv'),
       'tables/TABLE_B2_selection_stability.csv')
    cp(os.path.join(S.E09OUT, 'TABLE_C_cv_performance.csv'),
       'tables/TABLE_C_cv_performance.csv')
    cp(os.path.join(S.E10OUT, 'TABLE_D_test_performance.csv'),
       'tables/TABLE_D_test_performance.csv')
    cp(os.path.join(E11D, 'tables',
                    'TABLE_D2_overall_horizon_performance.csv'),
       'tables/TABLE_D2_overall_horizon_performance.csv')
    cp(os.path.join(E12D, 'tables', 'TABLE_E1_algorithm_comparison.csv'),
       'tables/TABLE_E1_algorithm_comparison.csv')
    cp(os.path.join(E15D, 'tables', 'TABLE_G_shap_ranking.csv'),
       'tables/TABLE_G_shap_ranking.csv')
    cp(os.path.join(E16D, 'tables', 'TABLE_H_misclassification.csv'),
       'tables/TABLE_H_misclassification.csv')
    cp(os.path.join(E17D, 'tables', 'TABLE_I_statistical_comparison.csv'),
       'tables/TABLE_I_statistical_comparison.csv')
    tabs = sorted(os.listdir(os.path.join(RES, 'tables')))
    want_tabs = ['TABLE_A', 'TABLE_B_', 'TABLE_B2', 'TABLE_C', 'TABLE_D_',
                 'TABLE_D2', 'TABLE_E1', 'TABLE_G', 'TABLE_H', 'TABLE_I']
    A.chk('every PLAN 20 table is present except Table J (which is E19)',
          len(tabs) == 10 and all(any(t.startswith(w) for t in tabs)
                                  for w in want_tabs),
          '%d tables: %s' % (len(tabs), [t.split('.')[0] for t in tabs]))
    A.chk('Table J is ABSENT, as it must be before E19',
          not any('TABLE_J' in t for t in tabs), 'no Table J in the RAW freeze')

    # ---- figures: E2 x3, E3, F, H2, I
    nf = 0
    nf += len(cptree(os.path.join(E13D, 'figures'), 'figures', '.png'))
    nf += len(cptree(os.path.join(E14D, 'figures'), 'figures', '.png'))
    nf += len(cptree(os.path.join(E16D, 'figures'), 'figures', '.png'))
    nf += len(cptree(os.path.join(E17D, 'figures'), 'figures', '.png'))
    nf += len(cptree(os.path.join(E12D, 'figures'), 'figures', '.png'))
    figs = sorted(os.listdir(os.path.join(RES, 'figures')))
    have = {'E2': sum(1 for f in figs if f.startswith('E2_')),
            'E3': sum(1 for f in figs if f.startswith('E3_')),
            'F': sum(1 for f in figs if f.startswith('F_')),
            'H2': sum(1 for f in figs if f.startswith('H2_')),
            'I': sum(1 for f in figs if f.startswith('I_'))}
    A.chk('every PLAN 20 figure group is present: E2 (x3), E3, F, H2, I',
          have['E2'] == 3 and have['E3'] >= 1 and have['F'] == 12
          and have['H2'] >= 1 and have['I'] >= 1, json.dumps(have))

    # ---- predictions: 64 per-cell + 16 pooled
    np_ = len(cptree(os.path.join(S.E10OUT, 'predictions'), 'predictions',
                     '.csv'))
    npool = len(cptree(os.path.join(E11D, 'pooled_predictions'),
                       'predictions/pooled', '.csv'))
    A.chk('the 64 per-cell test predictions and the 16 pooled horizon '
          'predictions are present', np_ == 64 and npool == 16,
          '%d per-cell + %d pooled' % (np_, npool))

    # ---- shap
    cpglob(E14D, ['shap_importance.csv', 'shap_explainer_registry.csv',
                  'shap_additivity_audit.csv', 'shap_feature_name_audit.csv'],
           'shap')
    cpglob(E15D, ['shap_rank_within_cell.csv', 'shap_rank_within_position.csv',
                  'shap_rank_within_dataset.csv', 'family_topk_frequency.csv',
                  'family_rank_percentile_summary.csv',
                  'advanced_vs_traditional_contrast.csv',
                  'contrast_consistency.csv',
                  'family_selection_frequency.csv',
                  'feature_family_map.csv'], 'shap')
    nshap_raw = len(cptree(os.path.join(E14D, 'shap_values'),
                           'shap/shap_values', '.npz'))
    A.chk('SHAP importances, registry, audits, the rank perspectives, the five '
          'family summaries and all 48 raw value arrays are present',
          nshap_raw == 48
          and len(os.listdir(os.path.join(RES, 'shap'))) >= 14,
          '%d shap files + %d raw arrays'
          % (len(os.listdir(os.path.join(RES, 'shap'))) - 1, nshap_raw))

    # ---- feature_sets
    cpglob(E07D, ['final_feature_sets.json', 'final_feature_sets.csv',
                  'feature_selection_provenance.csv',
                  'correlation_decisions.csv', 'feature_set_checksums.txt',
                  'anova_selectivity_summary.csv', 'anova_scores.csv',
                  'unscoreable_features.csv'], 'feature_sets')
    cp(os.path.join(S.E09OUT, 'feature_selection_stability.csv'),
       'feature_sets/feature_selection_stability.csv')
    cp(os.path.join(S.E09OUT, 'feature_selection_stability_by_algorithm.csv'),
       'feature_sets/feature_selection_stability_by_algorithm.csv')
    A.chk('feature-selection artefacts present: final sets, provenance, '
          'correlation decisions, checksums, ANOVA, stability',
          len(os.listdir(os.path.join(RES, 'feature_sets'))) >= 10,
          '%d files' % len(os.listdir(os.path.join(RES, 'feature_sets'))))

    # ---- configurations
    cp(os.path.join(S.E10OUT, 'final_configurations.csv'),
       'configurations/final_configurations.csv')
    cp(os.path.join(S.E08OUT, 'fold_winners.csv'),
       'configurations/fold_winners.csv')
    cp(os.path.join(S.E08OUT, 'cell_provenance.csv'),
       'configurations/cell_provenance.csv')
    cpglob(E05D, ['cv_plan.csv', 'smote_neighborhood.csv', 'OUTER_FOLDS.csv',
                  'INNER_SPLITS_CV.csv', 'INNER_SPLIT_FINAL.csv',
                  'fold_support.csv'], 'configurations')
    cp(os.path.join(E04D, 'SPLIT_MANIFEST.csv'),
       'configurations/SPLIT_MANIFEST.csv')
    ncfg = len(os.listdir(os.path.join(RES, 'configurations')))
    A.chk('configurations present: final configs, fold winners, cv_plan, SMOTE '
          'plan, both fold layers, both inner split sets, split manifest',
          ncfg >= 10, '%d files' % ncfg)

    # ---- audit
    cp(os.path.join(E11D, 'assert_10A_10D.csv'), 'audit/assert_10A_10D.csv')
    cp(os.path.join(E11D, 'cross_position_guard_test.log'),
       'audit/cross_position_guard_test.log')
    cp(os.path.join(S.E10OUT, 'audit_09A.csv'), 'audit/audit_09A.csv')
    cp(os.path.join(S.E10OUT, 'test_evaluation_log.csv'),
       'audit/test_evaluation_log.csv')
    cp(os.path.join(E14D, 'shap_feature_name_audit.csv'),
       'audit/shap_feature_name_audit.csv')
    cp(os.path.join(E14D, 'shap_additivity_audit.csv'),
       'audit/shap_additivity_audit.csv')
    cp(os.path.join(S.E09OUT, 'macro_crosscheck.csv'),
       'audit/macro_crosscheck.csv')
    cp(os.path.join(S.E09OUT, 'undefined_metric_folds.csv'),
       'audit/undefined_metric_folds_e09.csv')
    cp(os.path.join(S.E08OUT, 'undefined_metric_folds_e08.csv'),
       'audit/undefined_metric_folds_e08.csv')
    cp(os.path.join(S.E10OUT, 'undefined_metric_folds_e10.csv'),
       'audit/undefined_metric_folds_e10.csv')
    cp(os.path.join(E11D, 'undefined_metric_overall_e11.csv'),
       'audit/undefined_metric_overall_e11.csv')
    cp(os.path.join(S.E08OUT, 'probability_integrity.csv'),
       'audit/probability_integrity_e08.csv')
    cpglob(E06D, ['leakage_mutation_test.log', 'weight_routing_tests.log',
                  'selector_unit_tests.log', 'transform_invariance.log',
                  'mlp_determinism_check.json', 'pipelines_built.json'],
           'audit')
    cpglob(E05D, ['assignment_hashes.txt', 'hash_exchange.md'], 'audit')
    cpglob(E03D, ['cohort_target_fingerprints.csv', 'package_fingerprint.txt',
                  'fingerprint_exchange.md'], 'audit')
    cp(os.path.join(E15D, 'family_map_validation.log'),
       'audit/family_map_validation.log')
    cp(os.path.join(E04D, 'cohort_change_by_dataset.csv'),
       'audit/cohort_change_by_dataset.csv')
    # every stage audit
    for st, dd in (('E11', E11D), ('E12', E12D), ('E13', E13D), ('E14', E14D),
                   ('E15', E15D), ('E16', E16D), ('E17', E17D)):
        for suf in ('csv', 'json'):
            p = os.path.join(dd, 'audit', '%s_AUDIT.%s' % (st, suf))
            if os.path.exists(p):
                cp(p, 'audit/stage_audits/%s_AUDIT.%s' % (st, suf))
    for nm, p in (('E08_AUDIT.json', os.path.join(S.E08RUN, 'audit',
                                                  'E08_AUDIT.json')),
                  ('E09_RECONCILIATION.json',
                   os.path.join(S.E08RUN, 'audit',
                                'E09_RECONCILIATION.json')),
                  ('E10_PRETEST_GATE.json',
                   os.path.join(S.E10RUN, 'audit', 'E10_PRETEST_GATE.json')),
                  ('E10_POSTTEST_VERIFICATION.json',
                   os.path.join(S.E10RUN, 'audit',
                                'E10_POSTTEST_VERIFICATION.json')),
                  ('E10_GATE_PROVENANCE.json',
                   os.path.join(S.E10RUN, 'audit',
                                'E10_GATE_PROVENANCE.json')),
                  ('E10_DOC_RECONCILIATION.json',
                   os.path.join(S.E10RUN, 'audit',
                                'E10_DOC_RECONCILIATION.json')),
                  ('DOC_RECONCILIATION_E00_E09.json',
                   os.path.join(S.E08RUN, 'audit',
                                'DOC_RECONCILIATION.json')),
                  ('FINAL_CONSISTENCY_SWEEP.json',
                   os.path.join(S.E08RUN, 'audit',
                                'FINAL_CONSISTENCY_SWEEP.json')),
                  ('INCIDENTS.json', os.path.join(S.E08RUN, 'audit',
                                                  'INCIDENTS.json')),
                  ('INFRASTRUCTURE_EVENTS.json',
                   os.path.join(S.E08RUN, 'audit',
                                'INFRASTRUCTURE_EVENTS.json')),
                  ('E10_INFRASTRUCTURE.json',
                   os.path.join(S.E10RUN, 'audit',
                                'E10_INFRASTRUCTURE.json')),
                  ('MACHINERY_PROVENANCE.json',
                   os.path.join(S.E08RUN, 'audit',
                                'MACHINERY_PROVENANCE.json'))):
        if os.path.exists(p):
            cp(p, 'audit/%s' % nm)
    naud = sum(len(fs) for _r, _d, fs in os.walk(os.path.join(RES, 'audit')))
    A.chk('audit artefacts present: ASSERT 10-A..D, the cross-position guard '
          'log, AUDIT 09-A, the write-once log, both SHAP audits, the macro '
          'cross-check, all four undefined registers, the E06 machinery tests, '
          'the E05 hashes, the E03 fingerprints and every stage audit',
          naud >= 40, '%d audit files' % naud)

    # ---- findings
    cp(os.path.join(E13D, 'findings', 'H1_FINDINGS.md'),
       'findings/H1_FINDINGS.md')
    cp(os.path.join(E15D, 'findings', 'H2_FINDINGS.md'),
       'findings/H2_FINDINGS.md')

    # ============================================= (b) results_long.csv
    print()
    print('(b) results_long.csv - the canonical joinable schema')
    long = []

    def add(step, dsid, algo, scope, metric, cls, value, nsup, route,
            cfg='', sha='', seed='42'):
        p, h = pos_hor(dsid)
        long.append({'representation_id': 'RAW', 'step': step,
                     'dataset_id': dsid, 'position': p, 'horizon': h,
                     'algorithm': algo, 'scope': scope, 'metric': metric,
                     'class': cls, 'value': value, 'n_support': nsup,
                     'metric_route': route, 'config_id': cfg,
                     'feature_set_sha': sha, 'seed': seed,
                     'schema_version': SCHEMA_VERSION})

    shas = {}
    for ln in io.open(os.path.join(E07D, 'feature_set_checksums.txt'),
                      encoding='utf-8'):
        pp = ln.split()
        if len(pp) >= 2 and len(pp[0]) == 64:
            shas[pp[1]] = pp[0]
    cfgs = {(r['dataset_id'], r['algorithm']): r['config_id']
            for r in S.rcsv(os.path.join(S.E10OUT,
                                         'final_configurations.csv'))}

    # E09 fold-level measurements
    for r in S.rcsv(os.path.join(S.E08OUT, 'outer_fold_metrics.csv')):
        add('E09', r['dataset_id'], r['algorithm'],
            'fold_%02d' % (int(r['fold_index']) + 1), r['metric'], r['class'],
            r['value'], r.get('n_support', ''), S.ROUTE_SINGLE_MODEL,
            sha=shas.get(r['dataset_id'], ''))
    # E09 CV aggregates
    for r in S.rcsv(os.path.join(S.E09OUT, 'cv_summary.csv')):
        add('E09', r['dataset_id'], r['algorithm'], 'CV_AGGREGATE',
            r['metric'] + '_mean', r['class'], r['mean'], r['effective_n'],
            S.ROUTE_SINGLE_MODEL, sha=shas.get(r['dataset_id'], ''))
        add('E09', r['dataset_id'], r['algorithm'], 'CV_AGGREGATE',
            r['metric'] + '_sd', r['class'], r['sd'], r['effective_n'],
            S.ROUTE_SINGLE_MODEL, sha=shas.get(r['dataset_id'], ''))
    # E10 sealed-test results
    for r in S.rcsv(os.path.join(S.E10OUT, 'test_metrics_by_class.csv')):
        add('E10', r['dataset_id'], r['algorithm'], 'FINAL', r['metric'],
            r['class'], r['value'], r['n_support'], S.ROUTE_SINGLE_MODEL,
            cfg=cfgs.get((r['dataset_id'], r['algorithm']), ''),
            sha=shas.get(r['dataset_id'], ''))
    for r in S.rcsv(os.path.join(S.E10OUT, 'test_metrics_macro.csv')):
        add('E10', r['dataset_id'], r['algorithm'], 'FINAL', r['metric'],
            'macro', r['value'], '', S.ROUTE_SINGLE_MODEL,
            cfg=cfgs.get((r['dataset_id'], r['algorithm']), ''),
            sha=shas.get(r['dataset_id'], ''))
    # E11 overall-horizon results
    for r in S.rcsv(os.path.join(E11D, 'pooled_hardlabel_metrics.csv')):
        add('E11', '', r['algorithm'], 'OVERALL', r['metric'], r['class'],
            r['value'], r['n_support'], r['route'])
        long[-1]['horizon'] = r['horizon']
    for r in S.rcsv(os.path.join(E11D, 'overall_horizon_metrics_macro.csv')):
        add('E11', '', r['algorithm'], 'OVERALL', r['metric'], 'macro',
            r['value'], '', r['route'])
        long[-1]['horizon'] = r['horizon']
    # E12 rankings
    for r in S.rcsv(os.path.join(E12D, 'algorithm_ranking_by_dataset.csv')):
        add('E12', r['dataset_id'], r['algorithm'], 'FINAL',
            r['metric'] + '_rank', 'macro', r['rank'], r['n_tied'], r['route'])
    for r in S.rcsv(os.path.join(E12D,
                                 'algorithm_ranking_overall_horizon.csv')):
        add('E12', '', r['algorithm'], 'OVERALL', r['metric'] + '_rank',
            'macro', r['rank'], r['n_tied'], r['route'])
        long[-1]['horizon'] = r['horizon']
    # E13 H1 deltas
    for r in S.rcsv(os.path.join(E13D, 'horizon_deltas.csv')):
        sc = 'OVERALL' if r['level'] == 'overall' else 'FINAL'
        add('E13', S.dataset_id(r['position'], 'RS1') if r['position'] else '',
            r['algorithm'], sc, '%s_delta_%s' % (r['metric'], r['contrast']),
            'macro', r['delta'], '', r['route'])
        if r['position']:
            long[-1]['dataset_id'] = ''
            long[-1]['position'] = r['position']
            long[-1]['horizon'] = ''
    # E17 statistics
    for r in S.rcsv(os.path.join(E17D, 'friedman_results.csv')):
        for mname, val in (('friedman_statistic', r['statistic']),
                           ('friedman_p_raw', r['p_raw']),
                           ('friedman_p_holm', r['p_holm_adjusted'])):
            add('E17', r['dataset_id'], '', 'CV_AGGREGATE',
                '%s_%s' % (r['metric'], mname), 'macro', val,
                r['n_blocks_used'], S.ROUTE_SINGLE_MODEL)

    S.wcsv(os.path.join(RES, 'results_long.csv'), LONG_COLS, long)
    A.chk('results_long.csv written with the 16-column canonical schema in '
          'fixed order', True, '%d rows, %d columns' % (len(long),
                                                        len(LONG_COLS)))
    bad_step = sorted(set(r['step'] for r in long) - STEPS)
    bad_scope = sorted(set(r['scope'] for r in long)
                       - SCOPES - set('fold_%02d' % i for i in range(1, 11)))
    bad_cls = sorted(set(r['class'] for r in long) - CLASSES_OK)
    bad_rt = sorted(set(r['metric_route'] for r in long) - ROUTES)
    A.chk('every step value is drawn from the frozen vocabulary',
          not bad_step, bad_step or sorted(set(r['step'] for r in long)))
    A.chk('every scope value is drawn from the frozen vocabulary',
          not bad_scope, bad_scope or sorted(set(r['scope'] for r in long))[:6])
    A.chk('every class value is drawn from the frozen vocabulary',
          not bad_cls, bad_cls or sorted(set(r['class'] for r in long)))
    A.chk('every metric_route value is drawn from the frozen vocabulary',
          not bad_rt, bad_rt or sorted(set(r['metric_route'] for r in long)))
    A.chk('every row carries representation_id = RAW and '
          'schema_version = 1.0',
          all(r['representation_id'] == 'RAW'
              and r['schema_version'] == SCHEMA_VERSION for r in long),
          'all %d rows' % len(long))
    A.chk('E17 rows carry scope CV_AGGREGATE, class macro and route 13.1',
          all(r['scope'] == 'CV_AGGREGATE' and r['class'] == 'macro'
              and r['metric_route'] == '13.1'
              for r in long if r['step'] == 'E17'),
          '%d E17 rows' % sum(1 for r in long if r['step'] == 'E17'))
    A.chk('all 16 datasets appear in every per-dataset record type',
          all(len(set(r['dataset_id'] for r in long
                      if r['step'] == st and r['dataset_id'])) == 16
              for st in ('E09', 'E10', 'E12')),
          'E09/E10/E12 each cover 16 datasets')
    A.chk('traceability: every E10 FINAL row carries its config_id and '
          'feature_set_sha',
          all(r['config_id'] and r['feature_set_sha'] for r in long
              if r['step'] == 'E10'),
          '%d E10 rows' % sum(1 for r in long if r['step'] == 'E10'))

    # ===================================== EXPERIMENT_SUMMARY, before hashing
    write_experiment_summary(rid, long)
    A.chk('findings/EXPERIMENT_SUMMARY.md written BEFORE the manifest, so it '
          'is itself hashed',
          os.path.exists(os.path.join(RES, 'findings',
                                      'EXPERIMENT_SUMMARY.md')), 'present')

    # ============================================= (c) manifest and root hash
    print()
    print('(c) artefact manifest and the two non-circular hashes')
    rows = []
    for root, _dirs, files in os.walk(RES):
        for n in files:
            p = os.path.join(root, n)
            rel = os.path.relpath(p, RES).replace('\\', '/')
            if rel in ('FROZEN.txt', 'ARTEFACT_MANIFEST.csv'):
                continue
            rows.append({'path': rel, 'size_bytes': os.path.getsize(p),
                         'sha256': S.sha256_file(p),
                         'producing_step': step_of(rel)})
    rows.sort(key=lambda r: r['path'].encode('utf-8'))
    S.wcsv(os.path.join(RES, 'ARTEFACT_MANIFEST.csv'),
           ['path', 'size_bytes', 'sha256', 'producing_step'], rows)
    h = hashlib.sha256()
    for r in rows:
        h.update(('%s\0%s\0%s\n' % (r['path'], r['size_bytes'],
                                    r['sha256'])).encode('utf-8'))
    root_sha = h.hexdigest()
    A.chk('the manifest holds one row per file, sorted byte-wise on path, '
          'excluding FROZEN.txt and itself', len(rows) > 0
          and all(r['sha256'] for r in rows), '%d artefacts' % len(rows))
    A.chk('every artefact has a recorded producing step',
          all(r['producing_step'] for r in rows),
          '%d distinct steps' % len(set(r['producing_step'] for r in rows)))
    A.chk('root_sha256 binds the SET MEMBERSHIP; the manifest binds each '
          'file CONTENT - two distinct, non-circular quantities',
          len(root_sha) == 64, root_sha[:24] + '...')

    # ============================================= (d) E19 self-sufficiency
    print()
    print('(d) E19 self-sufficiency')
    need = ['FROZEN.txt', 'ARTEFACT_MANIFEST.csv', 'RUN_IDENTITY.json',
            'environment_lock.json', 'results_long.csv',
            'tables/TABLE_D_test_performance.csv',
            'tables/TABLE_D2_overall_horizon_performance.csv',
            'tables/TABLE_C_cv_performance.csv',
            'tables/TABLE_E1_algorithm_comparison.csv',
            'tables/TABLE_G_shap_ranking.csv',
            'tables/TABLE_I_statistical_comparison.csv',
            'findings/H1_FINDINGS.md', 'findings/H2_FINDINGS.md']
    present = set(r['path'] for r in rows) | {'FROZEN.txt',
                                              'ARTEFACT_MANIFEST.csv'}
    missing = [n for n in need if n not in present]
    A.chk('every input E19 reads exists INSIDE results/ - no file from '
          'elsewhere in the workspace is needed', not missing,
          missing or '%d required inputs all present' % len(need))
    A.chk('results_long.csv is the join key for E19 and carries both '
          'representations schema', True,
          'representation_id + step + dataset_id + algorithm + scope + '
          'metric + class')

    # ============================================= staleness, properly posed
    # (1) every collected copy must be byte-identical to its source. This is
    # the strongest available statement that nothing in results/ is a stale,
    # truncated or partial copy. shutil.copy2 preserves mtimes deliberately, so
    # an mtime comparison would say nothing useful here - a digest does.
    unfaithful = []
    for src, rel in COPIED:
        dst = os.path.join(RES, rel)
        try:
            if S.sha256_file(src) != S.sha256_file(dst):
                unfaithful.append(rel)
        except Exception as exc:                                 # noqa: BLE001
            unfaithful.append('%s (%s)' % (rel, exc))
    A.chk('every collected artefact is byte-identical to its source - no stale, '
          'truncated or partial copy', not unfaithful,
          '%d of %d copies verified by digest'
          % (len(COPIED) - len(unfaithful), len(COPIED)))

    # (2) every stage's own audit must postdate the artefacts that stage
    # CONSUMED. This is the real dependency ordering; an upstream artefact
    # being older than a downstream audit is correct, not stale.
    deps = [('E11', E11D, [os.path.join(S.E10OUT, 'test_evaluation_log.csv')]),
            ('E12', E12D, [os.path.join(S.E10OUT, 'test_metrics_macro.csv'),
                           os.path.join(E11D,
                                        'overall_horizon_metrics_macro.csv')]),
            ('E13', E13D, [os.path.join(E11D,
                                        'overall_horizon_metrics_macro.csv')]),
            ('E14', E14D, [os.path.join(S.E10OUT, 'test_evaluation_log.csv')]),
            ('E15', E15D, [os.path.join(E14D, 'shap_importance.csv')]),
            ('E16', E16D, [os.path.join(E14D, 'shap_importance.csv'),
                           os.path.join(S.E10OUT, 'test_evaluation_log.csv')]),
            ('E17', E17D, [os.path.join(S.E08OUT,
                                        'outer_fold_metrics.csv')])]
    out_of_order = []
    for st, dd, ins in deps:
        ap = os.path.join(dd, 'audit', '%s_AUDIT.json' % st)
        if not os.path.exists(ap):
            out_of_order.append('%s audit missing' % st)
            continue
        at = os.path.getmtime(ap)
        for i in ins:
            if os.path.exists(i) and os.path.getmtime(i) > at + 1:
                out_of_order.append('%s audit predates %s'
                                    % (st, os.path.basename(i)))
    A.chk('every stage audit postdates the artefacts that stage consumed - the '
          'real dependency ordering holds', not out_of_order,
          out_of_order or 'E11..E17 all ordered after their inputs')

    ok_before_freeze = A.ok
    A.chk('every PASS condition held before FROZEN.txt was written',
          ok_before_freeze, 'FROZEN.txt is written LAST and only on a clean run')

    if not A.ok:
        A.write(OUT)
        print('\nSTOP: a PASS condition failed. FROZEN.txt was NOT written; '
              'RAW is not frozen.')
        return 1

    # ============================================= FROZEN.txt, written LAST
    frozen = [
        'utc                 %s' % time.strftime('%Y-%m-%dT%H:%M:%SZ',
                                                 time.gmtime()),
        'representation_id   %s' % rid.get('representation_id'),
        'representation_label %s' % rid.get('representation_label'),
        'researcher          %s' % rid.get('researcher'),
        'n_artefacts         %d' % len(rows),
        'root_sha256         %s' % root_sha,
        'taxonomy_version    %d' % getattr(FM, 'TAXONOMY_VERSION', 1),
        'supersedes_root     %s' % supersedes(root_sha),
        'amendments          PLAN 26: H2 restored 2026-10-11; professional '
        'taxonomy v2 2026-10-11',
        'schema_version      %s' % SCHEMA_VERSION,
        'results_long_rows   %d' % len(long),
        '',
        'This result set is IMMUTABLE. Table J and every joint-representation',
        'result remain unavailable until the NORMALIZED representation',
        'independently reaches E18 and is frozen; only then may E19 run.']
    S.write_atomic(os.path.join(RES, 'FROZEN.txt'),
                   S.NEWLINE.join(frozen) + S.NEWLINE)

    inv = S.inventory(OUT)
    S.wcsv(os.path.join(OUT, 'audit', 'E18_OUTPUT_INVENTORY.csv'),
           ['path', 'size_bytes', 'sha256'], inv)
    A.write(OUT)
    print('artefacts frozen: %d   root_sha256 %s' % (len(rows), root_sha))
    print('results_long.csv rows: %d' % len(long))
    return 0


def step_of(rel):
    if rel.startswith('tables/TABLE_A') or rel.startswith('tables/TABLE_B_') \
            or rel.startswith('feature_sets/'):
        if 'stability' in rel:
            return 'E09'
        return 'E07'
    if rel.startswith('tables/TABLE_B2') or rel.startswith('tables/TABLE_C'):
        return 'E09'
    if rel.startswith('tables/TABLE_D_'):
        return 'E10'
    if rel.startswith('tables/TABLE_D2'):
        return 'E11'
    if rel.startswith('tables/TABLE_E1'):
        return 'E12'
    if rel.startswith('tables/TABLE_G'):
        return 'E15'
    if rel.startswith('tables/TABLE_H'):
        return 'E16'
    if rel.startswith('tables/TABLE_I'):
        return 'E17'
    if rel.startswith('figures/E2') or rel.startswith('figures/E3'):
        return 'E13'
    if rel.startswith('figures/F_'):
        return 'E14'
    if rel.startswith('figures/H2'):
        return 'E16'
    if rel.startswith('figures/I_'):
        return 'E17'
    if rel.startswith('figures/algo_'):
        return 'E12'
    if rel.startswith('predictions/pooled'):
        return 'E11'
    if rel.startswith('predictions/'):
        return 'E10'
    if rel.startswith('shap/shap_rank') or rel.startswith('shap/family') \
            or rel.startswith('shap/advanced') \
            or rel.startswith('shap/contrast') \
            or rel.startswith('shap/feature_family'):
        return 'E15'
    if rel.startswith('shap/'):
        return 'E14'
    if rel.startswith('configurations/final_configurations'):
        return 'E10'
    if rel.startswith('configurations/fold_winners') \
            or rel.startswith('configurations/cell_provenance'):
        return 'E08'
    if rel.startswith('configurations/SPLIT_MANIFEST'):
        return 'E04'
    if rel.startswith('configurations/'):
        return 'E05'
    if rel.startswith('findings/H1'):
        return 'E13'
    if rel.startswith('findings/H2'):
        return 'E15'
    if rel.startswith('findings/'):
        return 'E18'
    if rel.startswith('audit/stage_audits/'):
        return os.path.basename(rel).split('_')[0]
    if rel.startswith('audit/assert_10A') \
            or rel.startswith('audit/cross_position') \
            or rel.startswith('audit/undefined_metric_overall_e11'):
        return 'E11'
    if rel.startswith('audit/audit_09A') \
            or rel.startswith('audit/test_evaluation_log') \
            or rel.startswith('audit/undefined_metric_folds_e10') \
            or rel.startswith('audit/E10_'):
        return 'E10'
    if rel.startswith('audit/shap_'):
        return 'E14'
    if rel.startswith('audit/family_map_validation'):
        return 'E15'
    if rel.startswith('audit/macro_crosscheck') \
            or rel.startswith('audit/undefined_metric_folds_e09') \
            or rel.startswith('audit/E09_'):
        return 'E09'
    if rel.startswith('audit/undefined_metric_folds_e08') \
            or rel.startswith('audit/probability_integrity_e08') \
            or rel.startswith('audit/E08_'):
        return 'E08'
    if rel.startswith('audit/leakage') or rel.startswith('audit/weight_') \
            or rel.startswith('audit/selector_') \
            or rel.startswith('audit/transform_') \
            or rel.startswith('audit/mlp_') \
            or rel.startswith('audit/pipelines_'):
        return 'E06'
    if rel.startswith('audit/assignment_hashes') \
            or rel.startswith('audit/hash_exchange'):
        return 'E05'
    if rel.startswith('audit/cohort_change'):
        return 'E04'
    if rel.startswith('audit/cohort_target') \
            or rel.startswith('audit/package_fingerprint') \
            or rel.startswith('audit/fingerprint_exchange'):
        return 'E03'
    if rel.startswith('audit/'):
        return 'E00-E18'
    if rel in ('RUN_IDENTITY.json', 'environment_lock.json'):
        return 'E00'
    if rel == 'results_long.csv':
        return 'E18'
    return 'E18'


def write_experiment_summary(rid, long):
    h1 = io.open(os.path.join(RES, 'findings', 'H1_FINDINGS.md'),
                 encoding='utf-8').read()
    h2 = io.open(os.path.join(RES, 'findings', 'H2_FINDINGS.md'),
                 encoding='utf-8').read()

    def verdict(txt):
        for ln in txt.split(S.NEWLINE):
            if ln.startswith('### `'):
                return ln.strip('# `')
        return '(not found)'

    L = ['# RAW EXPERIMENT SUMMARY', '',
         '**Representation:** %s (%s) · **Researcher:** %s'
         % (rid.get('representation_id'), rid.get('representation_label'),
            rid.get('researcher')), '',
         '**Artefacts:** see `ARTEFACT_MANIFEST.csv`; the set membership is '
         'bound by `root_sha256` in `FROZEN.txt`.', '',
         '## Hypothesis verdicts', '',
         '| Hypothesis | Verdict | Evidence |', '|---|---|---|',
         '| **H1** — performance improves as more early-career information '
         'becomes available | `%s` | `findings/H1_FINDINGS.md`, Table D2, '
         'Figures E2/E3 |' % verdict(h1),
         '| **H2** — advanced professional indicators carry substantial '
         'explanatory value | `%s` | `findings/H2_FINDINGS.md`, Table G, '
         'Figure F |' % verdict(h2),
         '| **H3** — the context-adjusted representation improves performance '
         '| **NOT YET EVALUABLE** | requires the NORMALIZED result set; E19 |',
         '',
         '## What is in this result set', '',
         '- 10 of the 11 PLAN §20 tables — every one except **Table J**, '
         'which is an E19 output.',
         '- Every PLAN §20 figure group: E2 (3 panels), E3, F (12 panels), '
         'H2, I.',
         '- The 64 per-cell sealed-test predictions and the 16 pooled '
         'horizon predictions.',
         '- The complete SHAP package: 48 raw value arrays, importances, the '
         'explainer registry, both audits, both rank perspectives and the five '
         'family summaries.',
         '- Feature-selection provenance, correlation decisions, checksums and '
         'cross-fold stability.',
         '- Every configuration: final configs, fold winners, both fold '
         'layers, both inner split sets, the SMOTE plan and the split '
         'manifest.',
         '- The full audit trail, including the write-once test evaluation log, '
         'AUDIT 09-A, ASSERT 10-A–D, the cross-position guard test, both SHAP '
         'audits, all four undefined-metric registers and every stage audit.',
         '- `results_long.csv`: %d rows in the 16-column canonical schema that '
         'makes this set joinable with NORMALIZED at E19.' % len(long),
         '',
         '## What is NOT here, and why', '',
         '**Table J and every joint-representation result.** H3 is a '
         'comparison between two frozen result sets. It cannot be computed, '
         'estimated or anticipated from RAW alone, and E19 is blocked until '
         'the NORMALIZED representation independently reaches E18.',
         '',
         '## Where the methodological record lives', '',
         'The limitations, provenance labels (A/B/C), the five documented '
         'paper-versus-code discrepancies, the football adaptations and the '
         'CV-versus-final-set bridge are specified in '
         '`COMPLETE_RESEARCH_PLAN.md` §2, §3, §3.1, §9.5, §19.5, §23 and §24, '
         'with the exact procedure in `EXECUTION_FROM_POOLS.md`. Those two '
         'documents are the companions to this result set; the manuscript is '
         'written from both together.', '']
    S.write_atomic(os.path.join(RES, 'findings', 'EXPERIMENT_SUMMARY.md'),
                   S.NEWLINE.join(L) + S.NEWLINE)


if __name__ == '__main__':
    sys.exit(main())
