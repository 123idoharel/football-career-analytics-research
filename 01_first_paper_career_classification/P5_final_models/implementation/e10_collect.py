# -*- coding: utf-8 -*-
"""Collect the two remaining documented E10 outputs from the accepted bundles:
`final_configurations.csv` and `audit_09A.csv`. Reads only persisted artefacts.
Fits nothing, evaluates nothing."""
import csv, io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import e10_lib as E
import e08_lib as L

NEWLINE = chr(10)


def wcsv(path, cols, rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator=NEWLINE,
                       extrasaction='ignore')
    w.writeheader()
    for r in rows:
        w.writerow(r)
    E.write_atomic(path, buf.getvalue())


def main():
    fc, aud = [], []
    for d, a in E.all_units():
        b = json.load(io.open(E.ck_path(d, a), encoding='utf-8'))
        fc.append({
            'dataset_id': d, 'algorithm': a,
            'config_id': b['final_config_id'],
            'grid_position': b['final_grid_position'],
            'imbalance': b['final_imbalance'],
            'hyperparameters': json.dumps(b['final_hyperparameters'],
                                          sort_keys=True),
            'inner_score': '%.12f' % b['final_inner_macro_roc_auc_ovr'],
            'n_tied_at_top': b['n_tied_at_top'],
            'tie_break_applied': b['tie_break_needed'],
            'n_selected': b['n_selected_final'],
            'feature_set_sha': b['selected_final_sha256'],
            'grid_size': b['grid_size'],
            'n_configs_evaluated': b['n_configs_evaluated'],
            'smote_k_neighbors': b['smote_k_neighbors'],
            'n_train': b['n_train'], 'n_inner_train': b['n_inner_train'],
            'n_inner_val': b['n_inner_val'], 'seed': b['seed'],
            'wall_seconds': b.get('wall_seconds')})
        aud.append({
            'dataset_id': d, 'algorithm': a,
            'n_selected_final': b['n_selected_final'],
            'n_selected_e07': b['n_selected_e07'],
            'members_match': b['audit_09A_members_match'],
            'checksum_match': b['audit_09A_checksum_match'],
            'final_sha256': b['selected_final_sha256'],
            'e07_sha256': b['e07_sha256'],
            'verdict': 'PASS' if b['audit_09A_pass'] else 'FAIL'})
    wcsv(os.path.join(E.OUT, 'final_configurations.csv'),
         ['dataset_id', 'algorithm', 'config_id', 'grid_position', 'imbalance',
          'hyperparameters', 'inner_score', 'n_tied_at_top',
          'tie_break_applied', 'n_selected', 'feature_set_sha', 'grid_size',
          'n_configs_evaluated', 'smote_k_neighbors', 'n_train',
          'n_inner_train', 'n_inner_val', 'seed', 'wall_seconds'], fc)
    wcsv(os.path.join(E.OUT, 'audit_09A.csv'),
         ['dataset_id', 'algorithm', 'n_selected_final', 'n_selected_e07',
          'members_match', 'checksum_match', 'final_sha256', 'e07_sha256',
          'verdict'], aud)
    print('final_configurations.csv : %d rows' % len(fc))
    print('audit_09A.csv            : %d rows, %d PASS'
          % (len(aud), sum(1 for r in aud if r['verdict'] == 'PASS')))
    print('tie-breaks applied       : %d of 64 cells'
          % sum(1 for r in fc if r['tie_break_applied']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
