# -*- coding: utf-8 -*-
"""Collect the validated E08 cell bundles into the frozen machine-readable artefacts.

Writes the EXEC E08 output schemas:
  outer_fold_metrics.csv          dataset_id, algorithm, fold_index, metric, class,
                                  value, n_support
  fold_winners.csv                the tuning winner per cell, with tie information
  fold_feature_sets.csv           dataset_id, algorithm, fold_index, feature,
                                  position_in_set
  fold_predictions/<cell>.csv     wyscout_id, y_true, y_pred   (OUTER_VAL only)
  cell_provenance.csv             the full per-cell audit row
  probability_integrity.csv
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e08_lib as L
import common as C
import e08_worker as W

OUT = os.path.join(L.RUN, 'e08_outer_cv')
PRED = os.path.join(OUT, 'fold_predictions')
CM = os.path.join(OUT, 'fold_confusion_matrices')
for d in (PRED, CM):
    if not os.path.isdir(d):
        os.makedirs(d)

CLASSES = C.CLASSES
MET_CLASS = ['precision', 'recall', 'f1', 'roc_auc', 'average_precision']
MET_MACRO = ['precision_macro', 'recall_macro', 'f1_macro', 'roc_auc_macro',
             'average_precision_macro', 'accuracy']


def main():
    D, cells = L.all_cells()
    met_rows, win_rows, fs_rows, prov_rows, integ_rows, undef_rows = [], [], [], [], [], []
    missing = []
    for dsid, algo, fold in cells:
        k = W.cell_key(dsid, algo, fold)
        bp = W.bundle_path(k)
        if not (os.path.exists(bp) and os.path.exists(W.done_path(k))):
            missing.append(k)
            continue
        b = json.load(io.open(bp, encoding='utf-8'))
        ok, why = W.validate_bundle(b, dsid, algo, fold)
        if not ok:
            missing.append('%s (invalid: %s)' % (k, why))
            continue
        m = b['metrics']
        for base in MET_CLASS:
            for c in CLASSES:
                met_rows.append({'dataset_id': dsid, 'algorithm': algo,
                                 'fold_index': fold, 'metric': base, 'class': c,
                                 'value': m['%s_%s' % (base, c)],
                                 'n_support': m['support_%s' % c]})
        for mm in MET_MACRO:
            met_rows.append({'dataset_id': dsid, 'algorithm': algo, 'fold_index': fold,
                             'metric': mm.replace('_macro', ''), 'class': 'macro',
                             'value': m[mm],
                             'n_support': b['n_outer_val']})
        win_rows.append({
            'dataset_id': dsid, 'algorithm': algo, 'fold_index': fold,
            'config_id': b['winning_config_id'],
            'grid_position': b['winning_grid_position'],
            'imbalance': b['winning_imbalance'],
            'hyperparameters': json.dumps(b['winning_hyperparameters'],
                                          sort_keys=True),
            'inner_macro_roc_auc_ovr': b['winning_inner_macro_roc_auc_ovr'],
            'n_tied_at_top': b['n_tied_at_top'],
            'tie_break_needed': b['tie_break_needed'],
            'n_configs_evaluated': b['n_configs_evaluated'],
            'grid_size': b['grid_size'],
            'smote_k_neighbors': b['smote_k_neighbors'],
            'n_candidates': b['n_candidates'],
            'n_inner_selected': b['n_inner_selected'],
            'n_outer_selected': b['n_outer_selected'],
            'inner_selected_checksum': b['inner_selected_checksum'],
            'outer_selected_checksum': b['outer_selected_checksum'],
            'wall_seconds': round(b['wall_seconds'], 2)})
        for i, f in enumerate(b['outer_selected_features']):
            fs_rows.append({'dataset_id': dsid, 'algorithm': algo, 'fold_index': fold,
                            'feature': f, 'position_in_set': i + 1})
        prov_rows.append({
            'dataset_id': dsid, 'position': b['position'], 'horizon': b['horizon'],
            'algorithm': algo, 'outer_fold': fold, 'fold_label': b['fold_label'],
            'K': b['K'], 'n_outer_train': b['n_outer_train'],
            'n_outer_val': b['n_outer_val'], 'n_inner_train': b['n_inner_train'],
            'n_inner_val': b['n_inner_val'], 'n_candidates': b['n_candidates'],
            'grid_size': b['grid_size'],
            'n_configs_evaluated': b['n_configs_evaluated'],
            'smote_k_neighbors': b['smote_k_neighbors'],
            'winning_config_id': b['winning_config_id'],
            'winning_imbalance': b['winning_imbalance'],
            'inner_macro_roc_auc_ovr': b['winning_inner_macro_roc_auc_ovr'],
            'n_tied_at_top': b['n_tied_at_top'],
            'tie_break_needed': b['tie_break_needed'],
            'n_inner_selected': b['n_inner_selected'],
            'n_outer_selected': b['n_outer_selected'],
            'probability_dtype': b['probability_integrity']['dtype'],
            'probability_integrity_pass': L.integrity_pass(b['probability_integrity']),
            'leakage_all_true': all(b['leakage_assertions'].values()),
            'selector_invariant_across_grid':
                b.get('selector_invariant_across_grid'),
            'wall_seconds': round(b['wall_seconds'], 2),
            'seed': b['seed']})
        pi = b['probability_integrity']
        integ_rows.append({'dataset_id': dsid, 'algorithm': algo, 'fold_index': fold,
                           'dtype': pi['dtype'], 'tol': pi['tol'],
                           'all_finite': pi['all_finite'], 'min_ok': pi['min_ok'],
                           'max_ok': pi['max_ok'],
                           'max_abs_rowsum_dev': pi['max_abs_rowsum_dev'],
                           'rowsum_ok': pi['rowsum_ok'],
                           'classes_ok': pi['classes_ok'],
                           'pass': L.integrity_pass(pi)})
        for u in b['undefined_metrics']:
            undef_rows.append({'dataset_id': dsid, 'algorithm': algo,
                               'fold_index': fold, 'metric': u[0], 'class': u[1],
                               'reason': u[2]})
        C.write_csv(os.path.join(PRED, '%s.csv' % k),
                    ['wyscout_id', 'y_true', 'y_pred'],
                    [[i, t, p] for i, t, p in zip(b['outer_val_ids'], b['y_true'],
                                                  b['y_pred'])])
        # confusion matrix, labels=[0,1,2], from the saved predictions
        cm = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        for t, pz in zip(b['y_true'], b['y_pred']):
            cm[int(t)][int(pz)] += 1
        C.write_csv(os.path.join(CM, '%s.csv' % k),
                    ['true_class'] + ['pred_%s' % x for x in CLASSES],
                    [[CLASSES[i]] + cm[i] for i in range(3)])

    C.write_csv(os.path.join(OUT, 'outer_fold_metrics.csv'),
                ['dataset_id', 'algorithm', 'fold_index', 'metric', 'class', 'value',
                 'n_support'], met_rows)
    C.write_csv(os.path.join(OUT, 'fold_winners.csv'),
                ['dataset_id', 'algorithm', 'fold_index', 'config_id',
                 'grid_position', 'imbalance', 'hyperparameters',
                 'inner_macro_roc_auc_ovr', 'n_tied_at_top', 'tie_break_needed',
                 'n_configs_evaluated', 'grid_size', 'smote_k_neighbors',
                 'n_candidates', 'n_inner_selected', 'n_outer_selected',
                 'inner_selected_checksum', 'outer_selected_checksum',
                 'wall_seconds'], win_rows)
    C.write_csv(os.path.join(OUT, 'fold_feature_sets.csv'),
                ['dataset_id', 'algorithm', 'fold_index', 'feature',
                 'position_in_set'], fs_rows)
    C.write_csv(os.path.join(OUT, 'cell_provenance.csv'),
                list(prov_rows[0].keys()) if prov_rows else ['dataset_id'], prov_rows)
    C.write_csv(os.path.join(OUT, 'probability_integrity.csv'),
                ['dataset_id', 'algorithm', 'fold_index', 'dtype', 'tol',
                 'all_finite', 'min_ok', 'max_ok', 'max_abs_rowsum_dev', 'rowsum_ok',
                 'classes_ok', 'pass'], integ_rows)
    C.write_csv(os.path.join(OUT, 'undefined_metric_folds_e08.csv'),
                ['dataset_id', 'algorithm', 'fold_index', 'metric', 'class',
                 'reason'], undef_rows)
    print('collected cells        : %d' % len(prov_rows))
    print('missing/invalid        : %d %s' % (len(missing), missing[:5]))
    print('metric rows            : %d' % len(met_rows))
    print('fold feature-set rows  : %d' % len(fs_rows))
    print('undefined metric rows  : %d' % len(undef_rows))
    return 0 if not missing else 1


if __name__ == '__main__':
    sys.exit(main())
