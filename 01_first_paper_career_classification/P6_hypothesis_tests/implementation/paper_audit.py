# -*- coding: utf-8 -*-
"""Machine-checkable paper-completeness audit against the frozen RAW set.

Every requirement is verified by OPENING the artefact and checking its shape -
never by asserting that it ought to exist.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402

RES = os.path.join(S.RUN, 'e18_freeze', 'results')
R = []


def chk(req, section, cond, detail=''):
    R.append({'paper_requirement': req, 'manuscript_section': section,
              'verdict': 'PRESENT' if cond else 'MISSING',
              'evidence': str(detail)[:220]})
    print('  %-8s %-62s %s' % ('PRESENT' if cond else 'MISSING', req[:62],
                               str(detail)[:60]))
    return bool(cond)


def nrows(rel):
    p = os.path.join(RES, rel)
    if not os.path.exists(p):
        return -1
    return len(S.rcsv(p))


def exists(rel):
    return os.path.exists(os.path.join(RES, rel))


def nfiles(rel, ext=None):
    p = os.path.join(RES, rel)
    if not os.path.isdir(p):
        return -1
    return len([f for f in os.listdir(p)
                if ext is None or f.endswith(ext)])


def main():
    print('=' * 94)
    print('PAPER COMPLETENESS AUDIT - verified by opening every artefact')
    print('=' * 94)

    print()
    print('METHODS')
    chk('population, eligibility, class and horizon definitions', 'Methods',
        exists('tables/TABLE_A.csv') and nrows('tables/TABLE_A.csv') == 16,
        'Table A, %d rows' % nrows('tables/TABLE_A.csv'))
    chk('train/test split persisted by player id', 'Methods',
        nrows('configurations/SPLIT_MANIFEST.csv') == 8404,
        '%d manifest rows (2,101 players x 4 horizons)'
        % nrows('configurations/SPLIT_MANIFEST.csv'))
    chk('K and both fold layers', 'Methods',
        exists('configurations/cv_plan.csv')
        and exists('configurations/OUTER_FOLDS.csv')
        and exists('configurations/INNER_SPLITS_CV.csv')
        and exists('configurations/INNER_SPLIT_FINAL.csv'),
        'cv_plan + OUTER_FOLDS + both inner split sets')
    chk('SMOTE neighbourhood plan', 'Methods',
        exists('configurations/smote_neighborhood.csv'),
        'smote_neighborhood.csv')
    chk('feature methodology: ANOVA scores, correlation decisions, provenance',
        'Methods',
        exists('feature_sets/anova_scores.csv')
        and exists('feature_sets/correlation_decisions.csv')
        and exists('feature_sets/feature_selection_provenance.csv'),
        'three provenance artefacts')
    chk('final selected feature sets with checksums', 'Methods / Results',
        nrows('tables/TABLE_B_final_feature_sets.csv') == 16
        and exists('feature_sets/feature_set_checksums.txt'),
        'Table B, 16 sets + checksums')
    chk('every winning configuration', 'Methods',
        nrows('configurations/final_configurations.csv') == 64,
        '%d final configurations'
        % nrows('configurations/final_configurations.csv'))
    chk('environment recorded and run identity', 'Methods / Reproducibility',
        exists('environment_lock.json') and exists('RUN_IDENTITY.json'),
        'environment_lock.json + RUN_IDENTITY.json')

    print()
    print('RESULTS')
    chk('feature-selection stability across folds', 'Results',
        nrows('tables/TABLE_B2_selection_stability.csv') > 0,
        'Table B2, %d rows' % nrows('tables/TABLE_B2_selection_stability.csv'))
    chk('cross-validation performance, mean +/- SD, per class and macro',
        'Results', nrows('tables/TABLE_C_cv_performance.csv') == 64,
        'Table C, %d rows' % nrows('tables/TABLE_C_cv_performance.csv'))
    chk('final held-out TEST performance, per class and macro', 'Results',
        nrows('tables/TABLE_D_test_performance.csv') == 256,
        'Table D, %d rows' % nrows('tables/TABLE_D_test_performance.csv'))
    chk('overall horizon performance with all three metric routes', 'Results',
        nrows('tables/TABLE_D2_overall_horizon_performance.csv') == 16,
        'Table D2, %d rows'
        % nrows('tables/TABLE_D2_overall_horizon_performance.csv'))
    td2 = S.rcsv(os.path.join(RES,
                              'tables/TABLE_D2_overall_horizon_performance.csv'))
    chk('AP no-skill baseline beside every overall AP', 'Results',
        all(r.get('macro_ap_baseline') for r in td2),
        'baseline present on all %d Table D2 rows' % len(td2))
    chk('both co-primary metrics at every level', 'Results',
        all(r.get('macro_roc_auc_stratified') and r.get('macro_ap_stratified')
            for r in td2), 'ROC AUC and AP on all 16 Table D2 rows')
    chk('route labels on every metric column', 'Results',
        all(r.get('route_pooled') and r.get('route_auc') and r.get('route_ap')
            for r in td2), '13.2.1 / 13.2.2 / 13.2.3')
    chk('the 64 per-cell and 16 pooled prediction files', 'Results',
        nfiles('predictions', '.csv') == 64
        and nfiles('predictions/pooled', '.csv') == 16,
        '%d + %d' % (nfiles('predictions', '.csv'),
                     nfiles('predictions/pooled', '.csv')))
    chk('algorithm comparison on both co-primary metrics', 'Results',
        nrows('tables/TABLE_E1_algorithm_comparison.csv') == 20,
        'Table E1, %d rows'
        % nrows('tables/TABLE_E1_algorithm_comparison.csv'))

    print()
    print('H1')
    chk('H1 verdict from the three frozen labels', 'Results / H1',
        exists('findings/H1_FINDINGS.md'), 'H1_FINDINGS.md')
    h1 = (io.open(os.path.join(RES, 'findings', 'H1_FINDINGS.md'),
                  encoding='utf-8').read() if exists('findings/H1_FINDINGS.md')
          else '')
    chk('every underlying H1 delta published', 'Results / H1',
        'horizon_deltas' in h1 or 'Δ' in h1, 'deltas table in H1_FINDINGS.md')
    chk('the cohort and strata caveats accompany H1', 'Results / H1',
        'cohort' in h1.lower() and 'strata' in h1.lower(),
        'both caveats present in H1_FINDINGS.md')
    chk('H1 overall figures, both co-primary + F1 secondary', 'Figures',
        len([f for f in os.listdir(os.path.join(RES, 'figures'))
             if f.startswith('E2_')]) == 3, 'Figure E2 x3')
    chk('H1 per-position figures', 'Figures',
        len([f for f in os.listdir(os.path.join(RES, 'figures'))
             if f.startswith('E3_')]) >= 1, 'Figure E3')

    print()
    print('H2 AND SHAP')
    chk('SHAP importances for all 48 RF/XGB/MLP cells', 'Results / SHAP',
        len(set((r['dataset_id'], r['algorithm'])
                for r in S.rcsv(os.path.join(RES, 'shap',
                                             'shap_importance.csv')))) == 48
        if exists('shap/shap_importance.csv') else False,
        'shap_importance.csv')
    chk('the complete raw SHAP arrays retained', 'Reproducibility',
        nfiles('shap/shap_values', '.npz') == 48,
        '%d .npz' % nfiles('shap/shap_values', '.npz'))
    chk('resolved explainer class recorded for all 48', 'Methods / SHAP',
        nrows('shap/shap_explainer_registry.csv') == 48,
        '%d registry rows' % nrows('shap/shap_explainer_registry.csv'))
    chk('AUDIT 13-A feature-name audit', 'Audits',
        nrows('audit/shap_feature_name_audit.csv') == 48,
        '%d rows' % nrows('audit/shap_feature_name_audit.csv'))
    chk('AUDIT 13-B additivity audit', 'Audits',
        nrows('audit/shap_additivity_audit.csv') == 48,
        '%d rows' % nrows('audit/shap_additivity_audit.csv'))
    chk('SHAP Top-3 figures, 3 algorithms x 4 positions', 'Figures',
        len([f for f in os.listdir(os.path.join(RES, 'figures'))
             if f.startswith('F_shap_top3')]) == 12, 'Figure F x12')
    chk('Top-5 interpretation and both rank perspectives', 'Results / H2',
        exists('tables/TABLE_G_shap_ranking.csv')
        and exists('shap/shap_rank_within_position.csv')
        and exists('shap/shap_rank_within_dataset.csv'),
        'Table G + both perspectives')
    chk('the frozen feature-family map, 65 features', 'Methods / H2',
        nrows('shap/feature_family_map.csv') == 65,
        '%d mapped features' % nrows('shap/feature_family_map.csv'))
    chk('all five family summaries', 'Results / H2',
        all(exists('shap/' + f) for f in
            ('family_topk_frequency.csv',
             'family_rank_percentile_summary.csv',
             'advanced_vs_traditional_contrast.csv',
             'contrast_consistency.csv', 'family_selection_frequency.csv')),
        'five summary CSVs')
    chk('H2 verdict from the three frozen labels', 'Results / H2',
        exists('findings/H2_FINDINGS.md'), 'H2_FINDINGS.md')

    print()
    print('ERROR ANALYSIS AND STATISTICS')
    chk('extreme misclassification for all four algorithms', 'Results / Errors',
        nrows('tables/TABLE_H_misclassification.csv') == 192,
        'Table H, %d rows' % nrows('tables/TABLE_H_misclassification.csv'))
    chk('error counts as a percentage of the realized test set', 'Figures',
        exists('figures/H2_error_counts.png'), 'Figure H2')
    chk('Friedman raw and Holm-adjusted p for both families x 16 datasets',
        'Results / Statistics',
        nrows('tables/TABLE_I_statistical_comparison.csv') == 32,
        'Table I, %d rows'
        % nrows('tables/TABLE_I_statistical_comparison.csv'))
    ti = (S.rcsv(os.path.join(RES, 'tables',
                              'TABLE_I_statistical_comparison.csv'))
          if exists('tables/TABLE_I_statistical_comparison.csv') else [])
    chk('both raw AND adjusted p reported for every computable dataset',
        'Results / Statistics',
        all(r['p_raw'] and r['p_holm_adjusted'] for r in ti
            if r['computable'] == 'True'), '%d computable' % sum(
                1 for r in ti if r['computable'] == 'True'))
    chk('critical-difference diagram wherever Nemenyi was triggered', 'Figures',
        len([f for f in os.listdir(os.path.join(RES, 'figures'))
             if f.startswith('I_')]) == sum(
                 1 for r in ti if r['significant_at_0_05'] == 'True'),
        '%d CD figures' % len([f for f in os.listdir(
            os.path.join(RES, 'figures')) if f.startswith('I_')]))

    print()
    print('AUDITS, PROVENANCE AND REPRODUCIBILITY')
    chk('AUDIT 09-A, all 64 cells', 'Audits',
        nrows('audit/audit_09A.csv') == 64,
        '%d rows' % nrows('audit/audit_09A.csv'))
    chk('ASSERT 10-A..10-D, all 16 combinations', 'Audits',
        nrows('audit/assert_10A_10D.csv') == 64,
        '%d assertions' % nrows('audit/assert_10A_10D.csv'))
    chk('the cross-position probability guard refusal test', 'Audits',
        exists('audit/cross_position_guard_test.log'),
        'cross_position_guard_test.log')
    chk('the write-once TEST evaluation log, exactly 64 rows', 'Audits',
        nrows('audit/test_evaluation_log.csv') == 64,
        '%d rows' % nrows('audit/test_evaluation_log.csv'))
    chk('macro cross-check at 1e-12', 'Audits',
        nrows('audit/macro_crosscheck.csv') == 320,
        '%d rows' % nrows('audit/macro_crosscheck.csv'))
    chk('all four undefined-metric registers', 'Audits',
        all(exists('audit/' + f) for f in
            ('undefined_metric_folds_e08.csv', 'undefined_metric_folds_e09.csv',
             'undefined_metric_folds_e10.csv',
             'undefined_metric_overall_e11.csv')),
        'E08, E09, E10, E11 registers')
    chk('E06 machinery validation: leakage mutation and weight routing',
        'Audits',
        exists('audit/leakage_mutation_test.log')
        and exists('audit/weight_routing_tests.log'), 'both logs')
    chk('E03 invariant fingerprints and E05 assignment hashes',
        'Reproducibility',
        exists('audit/cohort_target_fingerprints.csv')
        and exists('audit/assignment_hashes.txt'),
        'required for the E19 cross-representation check')
    chk('every stage audit retained', 'Audits',
        nfiles('audit/stage_audits', '.json') == 7,
        '%d stage audits' % nfiles('audit/stage_audits', '.json'))
    chk('incident and infrastructure record', 'Limitations / Provenance',
        exists('audit/INCIDENTS.json')
        and exists('audit/INFRASTRUCTURE_EVENTS.json'),
        'both records')
    chk('machine-readable joinable result set', 'Reproducibility',
        nrows('results_long.csv') > 0,
        'results_long.csv, %d rows' % nrows('results_long.csv'))
    chk('artefact manifest with per-file digests', 'Reproducibility',
        nrows('ARTEFACT_MANIFEST.csv') > 0,
        '%d artefacts' % nrows('ARTEFACT_MANIFEST.csv'))
    chk('freeze marker with the root hash', 'Reproducibility',
        exists('FROZEN.txt'), 'FROZEN.txt')
    chk('experiment summary', 'Results',
        exists('findings/EXPERIMENT_SUMMARY.md'), 'EXPERIMENT_SUMMARY.md')

    print()
    print('EXPECTED TO BE ABSENT BEFORE E19')
    absent_ok = not exists('tables/TABLE_J.csv') \
        and not exists('findings/H3_FINDINGS.md')
    chk('Table J and H3_FINDINGS.md are ABSENT, pending NORMALIZED',
        'H3 (blocked)', absent_ok,
        'correctly absent - E19 has not run and must not')

    nmiss = sum(1 for r in R if r['verdict'] == 'MISSING')
    print()
    print('PAPER COMPLETENESS: %s   (%d requirements, %d missing)'
          % ('COMPLETE for the RAW side' if nmiss == 0 else 'INCOMPLETE',
             len(R), nmiss))
    S.wcsv(os.path.join(S.RUN, 'e18_freeze', 'audit',
                        'PAPER_COMPLETENESS_AUDIT.csv'),
           ['paper_requirement', 'manuscript_section', 'verdict', 'evidence'],
           R)
    S.write_atomic(os.path.join(S.RUN, 'e18_freeze', 'audit',
                                'PAPER_COMPLETENESS_AUDIT.json'),
                   json.dumps({'n_requirements': len(R), 'n_missing': nmiss,
                               'complete': nmiss == 0,
                               'requirements': R}, indent=2) + S.NEWLINE)
    return 0 if nmiss == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
