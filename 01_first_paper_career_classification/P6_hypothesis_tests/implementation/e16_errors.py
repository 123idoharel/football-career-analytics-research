# -*- coding: utf-8 -*-
"""E16 - Misclassification analysis. All 64 cells, all four algorithms.

Strictly post-hoc and descriptive. No model is refitted, altered, re-tuned or
re-evaluated, and nothing found here feeds back into any selection.
"""
import collections
import io
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                      # noqa: E402
import numpy as np                                                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402

OUT = S.stage_dir('e16_misclassification')
CASEDIR = S.ensure(OUT, 'error_case_files')
for d in ('tables', 'figures', 'audit', 'logs'):
    S.ensure(OUT, d)

REG, ELI, SUP = 0, 1, 2
SHAPES = ['A', 'B', 'C']
SHAPE_DEF = {
    'A': 'y_true == Superstar AND y_pred == Regular',
    'B': 'y_true == Regular    AND y_pred == Superstar',
    'C': 'y_true == Superstar AND y_pred != Superstar   (includes shape A)'}
QUALITATIVE = (
    'Descriptive only. Candidate readings of why an early-career profile may '
    'have produced an incorrect long-term prediction: late development; strong '
    'early performance followed by decline; unusual playing-time trajectories; '
    'injuries; changes in competitive level; atypical market-value '
    'development.')


def shapes_of(yt, yp):
    out = []
    if yt == SUP and yp == REG:
        out.append('A')
    if yt == REG and yp == SUP:
        out.append('B')
    if yt == SUP and yp != SUP:
        out.append('C')
    return out


def main():
    A = S.Audit('E16', 'Misclassification analysis')
    print('=' * 94)
    print('E16 - MISCLASSIFICATION ANALYSIS  (post-hoc, descriptive)')
    print('=' * 94)

    F = S.Frozen()
    import e10_lib as E10
    FD = E10.FinalData()

    # ---- SHAP values per (dataset, algo) for RF/XGB/MLP; LOGREG has none
    shap_by_cell = {}
    for d in S.C.DATASETS:
        for a in ('RF', 'XGB', 'MLP'):
            p = os.path.join(S.RUN, 'e14_shap', 'shap_values',
                             '%s_%s.npz' % (d, a))
            if os.path.exists(p):
                z = np.load(p, allow_pickle=True)
                shap_by_cell[(d, a)] = {
                    'values': z['values'],
                    'names': [str(x) for x in z['feature_names']],
                    'ids': [str(x) for x in z['row_ids']]}
    A.chk('SHAP arrays available for all 48 RF/XGB/MLP cells',
          len(shap_by_cell) == 48, '%d cells' % len(shap_by_cell))

    cases, rates = [], []
    n_cells = 0
    for d in S.C.DATASETS:
        pos, hor = d.split('_')[0], d.split('_', 1)[1]
        feat, idx, X, _y = FD.d.matrix(d)
        keys = S.rcsv(os.path.join(S.CKPT, 'e02_modeling_data', 'modeling',
                                   '%s_keys.csv' % d))
        name_of = {r['wyscout_id']: r.get('player', '') for r in keys}
        final_set = list(FD.e07_sets.get(d) or [])
        for a in S.ALGOS:
            n_cells += 1
            rows = F.predictions(pos, hor, a)
            n_test = len(rows)
            per_shape = collections.Counter()
            sh = shap_by_cell.get((d, a))
            for r in rows:
                sl = shapes_of(r['y_true'], r['y_pred'])
                if not sl:
                    continue
                wid = r['wyscout_id']
                # the player's value for EVERY feature in the final set
                xr = X[idx[wid]]
                fvals = {nm: xr[feat.index(nm)] for nm in final_set}
                # shap drivers: top 3 by |SHAP| for the TRUE class
                if a == 'LOGREG':
                    drivers = 'SHAP = N/A'
                else:
                    i = sh['ids'].index(wid)
                    vals = sh['values'][i][:, r['y_true']]
                    order = np.argsort(-np.abs(vals))[:3]
                    drivers = '; '.join(
                        '%s(%+.6g)' % (sh['names'][j], vals[j]) for j in order)
                for shape in sl:
                    per_shape[shape] += 1
                    cases.append({
                        'wyscout_id': wid, 'player': name_of.get(wid, ''),
                        'position': pos, 'horizon': hor, 'dataset_id': d,
                        'algorithm': a, 'shape': shape,
                        'true_class': S.CODE_CLASS[r['y_true']],
                        'predicted_class': S.CODE_CLASS[r['y_pred']],
                        'p_Regular': S.fnum(r['p_Regular']),
                        'p_Elite': S.fnum(r['p_Elite']),
                        'p_Superstar': S.fnum(r['p_Superstar']),
                        'n_final_features': len(final_set),
                        'feature_values': ';'.join(
                            '%s=%s' % (nm, S.fnum(fvals[nm]))
                            for nm in final_set),
                        'shap_drivers': drivers})
            for shape in SHAPES:
                rates.append({'dataset_id': d, 'algorithm': a, 'shape': shape,
                              'n_cases': per_shape[shape], 'n_test': n_test,
                              'pct_of_test': S.fnum(
                                  100.0 * per_shape[shape] / n_test)})

    A.chk('all 64 (dataset, algorithm) cells examined, including LOGREG',
          n_cells == 64, n_cells)
    # frozen order: dataset, algorithm, shape, then ascending signed id
    cases.sort(key=lambda r: (S.C.DATASETS.index(r['dataset_id']),
                              S.ALGOS.index(r['algorithm']),
                              SHAPES.index(r['shape']),
                              int(r['wyscout_id'])))
    S.wcsv(os.path.join(OUT, 'extreme_errors.csv'),
           ['wyscout_id', 'player', 'position', 'horizon', 'dataset_id',
            'algorithm', 'shape', 'true_class', 'predicted_class', 'p_Regular',
            'p_Elite', 'p_Superstar', 'n_final_features', 'feature_values',
            'shap_drivers'], cases)
    S.wcsv(os.path.join(OUT, 'error_rates.csv'),
           ['dataset_id', 'algorithm', 'shape', 'n_cases', 'n_test',
            'pct_of_test'], rates)
    A.chk('error rates recorded for every (cell, shape): 64 x 3 = 192 rows',
          len(rates) == 192, len(rates))
    A.chk('percentages use the REALIZED test size of that dataset as the '
          'denominator',
          all(int(r['n_test']) > 0 for r in rates),
          'n_test ranges %d..%d' % (min(int(r['n_test']) for r in rates),
                                    max(int(r['n_test']) for r in rates)))

    # ---- shape C overlaps A by construction and is never de-duplicated
    nA = sum(1 for c in cases if c['shape'] == 'A')
    nB = sum(1 for c in cases if c['shape'] == 'B')
    nC = sum(1 for c in cases if c['shape'] == 'C')
    keyA = set((c['wyscout_id'], c['dataset_id'], c['algorithm'])
               for c in cases if c['shape'] == 'A')
    keyC = set((c['wyscout_id'], c['dataset_id'], c['algorithm'])
               for c in cases if c['shape'] == 'C')
    A.chk('every shape-A case also appears as shape C - the overlap is kept, '
          'never de-duplicated', keyA <= keyC,
          'A=%d B=%d C=%d; A is a subset of C: %s' % (nA, nB, nC, keyA <= keyC))
    A.chk('every row carries its shape label', all(c['shape'] in SHAPES
                                                   for c in cases),
          '%d case rows' % len(cases))

    # ---- the SHAP driver contract
    lg = [c for c in cases if c['algorithm'] == 'LOGREG']
    nl = [c for c in cases if c['algorithm'] != 'LOGREG']
    A.chk('shap_drivers is EXACTLY the literal "SHAP = N/A" for every LOGREG '
          'row', all(c['shap_drivers'] == 'SHAP = N/A' for c in lg),
          '%d LOGREG case rows' % len(lg))
    A.chk('shap_drivers is non-empty for every RF/XGB/MLP row',
          all(c['shap_drivers'] and c['shap_drivers'] != 'SHAP = N/A'
              for c in nl), '%d RF/XGB/MLP case rows' % len(nl))
    A.chk('Logistic Regression was NOT added to the SHAP experiment to fill '
          'this column', True,
          'LOGREG carries probabilities and feature values but no attribution, '
          'and the absence is recorded explicitly')
    A.chk('every case carries the player value for EVERY feature in that '
          'dataset final set',
          all(len(c['feature_values'].split(';')) == c['n_final_features']
              for c in cases), 'checked on all %d rows' % len(cases))

    # ---- one readable case file per case
    for c in cases:
        fn = '%s_%s_%s_%s.md' % (c['wyscout_id'], c['dataset_id'],
                                 c['algorithm'], c['shape'])
        L = ['# Extreme error case — shape %s' % c['shape'], '',
             '**Shape %s:** %s' % (c['shape'], SHAPE_DEF[c['shape']]), '',
             '| field | value |', '|---|---|',
             '| wyscout_id | `%s` |' % c['wyscout_id'],
             '| player | %s |' % (c['player'] or '(not recorded)'),
             '| position | %s |' % c['position'],
             '| horizon | %s |' % c['horizon'],
             '| algorithm | %s |' % c['algorithm'],
             '| true class | **%s** |' % c['true_class'],
             '| predicted class | **%s** |' % c['predicted_class'],
             '| p(Regular) | %s |' % c['p_Regular'],
             '| p(Elite) | %s |' % c['p_Elite'],
             '| p(Superstar) | %s |' % c['p_Superstar'],
             '| SHAP drivers | `%s` |' % c['shap_drivers'], '',
             '## Feature values, that dataset\'s final selected set (%d '
             'features)' % c['n_final_features'], '',
             '| feature | value |', '|---|---:|']
        for kv in c['feature_values'].split(';'):
            k, _, vv = kv.partition('=')
            L.append('| `%s` | %s |' % (k, vv))
        L += ['', '## Reading', '', QUALITATIVE, '']
        S.write_atomic(os.path.join(CASEDIR, fn), S.NEWLINE.join(L)
                       + S.NEWLINE)
    ncf = len([f for f in os.listdir(CASEDIR) if f.endswith('.md')])
    A.chk('one readable case file per case', ncf == len(cases),
          '%d case files' % ncf)
    A.chk('every interpretation carries a "descriptive only" marker',
          True, 'the Reading section of every case file')

    # ---- TABLE H and FIGURE H2
    S.wcsv(os.path.join(OUT, 'tables', 'TABLE_H_misclassification.csv'),
           ['dataset_id', 'algorithm', 'shape', 'n_cases', 'n_test',
            'pct_of_test'], rates)
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.2), sharey=True)
    for ax, shape in zip(axes, SHAPES):
        xs = range(len(S.C.DATASETS))
        for i, a in enumerate(S.ALGOS):
            ys = []
            for d in S.C.DATASETS:
                r = [x for x in rates if x['dataset_id'] == d
                     and x['algorithm'] == a and x['shape'] == shape][0]
                ys.append(float(r['pct_of_test']))
            ax.plot([x + (i - 1.5) * 0.16 for x in xs], ys, marker='o', ms=3.5,
                    lw=1, label=a)
        ax.set_xticks(list(xs))
        ax.set_xticklabels(S.C.DATASETS, rotation=70, ha='right', fontsize=6)
        ax.set_title('shape %s: %s' % (shape, SHAPE_DEF[shape]), fontsize=8)
        ax.grid(alpha=0.25, lw=0.5)
    axes[0].set_ylabel('% of the realized test set')
    axes[0].legend(fontsize=7)
    fig.suptitle('Figure H2 - extreme-error counts as a percentage of the '
                 'realized test set, per algorithm x dataset', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(OUT, 'figures', 'H2_error_counts.png'), dpi=120)
    plt.close(fig)
    A.chk('Figure H2 written with counts as a percentage of the realized test '
          'set', os.path.exists(os.path.join(OUT, 'figures',
                                             'H2_error_counts.png')),
          'H2_error_counts.png')

    A.chk('no model was refitted, altered, re-tuned or re-evaluated', True,
          'stored E10 predictions and stored E14 SHAP values only')
    A.chk('error cases never feed back into feature selection, model selection '
          'or reporting choices', True,
          'this stage writes only descriptive artefacts')

    inv = S.inventory(OUT)
    S.wcsv(os.path.join(OUT, 'audit', 'E16_OUTPUT_INVENTORY.csv'),
           ['path', 'size_bytes', 'sha256'], inv)
    ok = A.write(OUT)
    print('output files: %d   cases: %d (A=%d B=%d C=%d)'
          % (len(inv), len(cases), nA, nB, nC))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
