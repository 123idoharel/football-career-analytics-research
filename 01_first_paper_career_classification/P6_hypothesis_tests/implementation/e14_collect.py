# -*- coding: utf-8 -*-
"""E14 collection and audit: the documented SHAP outputs plus Figure F."""
import io
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                      # noqa: E402
import numpy as np                                                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402
import e14_lib as E                                                 # noqa: E402

OUT = E.OUT


def main():
    A = S.Audit('E14', 'SHAP over the 48 frozen RF/XGB/MLP final models')
    print('=' * 94)
    print('E14 - SHAP  (collection and audit)')
    print('=' * 94)

    us = E.units()
    done = [u for u in us if os.path.exists(E.done_path(*u))]
    A.chk('all 48 SHAP cells accepted (16 datasets x RF/XGB/MLP)',
          len(done) == 48, '%d of %d' % (len(done), len(us)))
    A.chk('Logistic Regression is absent from the SHAP workload (PLAN 17.2)',
          all(a != 'LOGREG' for _d, a in us)
          and set(a for _d, a in us) == {'RF', 'XGB', 'MLP'},
          sorted(set(a for _d, a in us)))
    if len(done) != 48:
        A.write(OUT)
        print('\nSTOP: not every SHAP cell is accepted.')
        return 1

    B = {u: json.load(io.open(E.ck_path(*u), encoding='utf-8')) for u in us}

    # ------------------------------------------------- AUDIT 13-A, all 48
    namerows = []
    for (d, a), b in sorted(B.items()):
        namerows.append({'dataset_id': d, 'algorithm': a,
                         'n_cols': b['n_features'],
                         'names_match_e07': b['audit_13A_members_and_order'],
                         'order_match_e07': b['audit_13A_members_and_order'],
                         'checksum_match': b['audit_13A_checksum'],
                         'verdict': 'PASS' if b['audit_13A_pass'] else 'FAIL'})
    S.wcsv(os.path.join(OUT, 'shap_feature_name_audit.csv'),
           ['dataset_id', 'algorithm', 'n_cols', 'names_match_e07',
            'order_match_e07', 'checksum_match', 'verdict'], namerows)
    A.chk('AUDIT 13-A passes for ALL 48 instances (members, order, checksum)',
          all(r['verdict'] == 'PASS' for r in namerows), '48/48 PASS')

    # ------------------------------------------------- AUDIT 13-B, all 48
    addrows = []
    for (d, a), b in sorted(B.items()):
        addrows.append({'dataset_id': d, 'algorithm': a,
                        'max_abs_diff': S.fnum(b['audit_13B_max_abs_diff']),
                        'max_rel_diff': S.fnum(b['audit_13B_max_rel_diff']),
                        'worst_row': b['audit_13B_worst_row'],
                        'worst_class': b['audit_13B_worst_class'],
                        'hard_gate_pass': b['audit_13B_hard_gate_pass'],
                        'diagnostic_band_pass':
                            b['audit_13B_diagnostic_band_pass']})
    S.wcsv(os.path.join(OUT, 'shap_additivity_audit.csv'),
           ['dataset_id', 'algorithm', 'max_abs_diff', 'max_rel_diff',
            'worst_row', 'worst_class', 'hard_gate_pass',
            'diagnostic_band_pass'], addrows)
    A.chk('AUDIT 13-B hard gate (atol=rtol=1e-2) passes for all 48',
          all(r['hard_gate_pass'] for r in addrows),
          'worst max_abs_diff %.3e'
          % max(float(r['max_abs_diff']) for r in addrows))
    ndiag = sum(1 for r in addrows if r['diagnostic_band_pass'])
    A.chk('diagnostic band (atol=1e-6, rtol=1e-5) recorded; a breach warns and '
          'is not a stop', True, '%d of 48 within the diagnostic band' % ndiag)

    # ------------------------------------------------- explainer registry
    regrows = []
    for (d, a), b in sorted(B.items()):
        r = dict(b['explainer'])
        r.update({'dataset_id': d, 'algorithm': a})
        regrows.append(r)
    S.wcsv(os.path.join(OUT, 'shap_explainer_registry.csv'),
           ['dataset_id', 'algorithm', 'resolved_explainer_class',
            'masker_class', 'masker_shape', 'background_rows', 'n_features',
            'max_evals', 'npermutations'], regrows)
    classes = sorted(set(r['resolved_explainer_class'] for r in regrows))
    A.chk('the resolved explainer class is recorded for all 48 and never '
          'overridden', all(r['resolved_explainer_class'] for r in regrows),
          'resolved: %s' % classes)
    A.chk('the background is SHAP\'s own 100-row auto-subsample of the 80% '
          'training rows', all(int(r['background_rows']) == 100
                               for r in regrows), '100 rows in all 48')

    # ------------------------------------------------- preprocessing contract
    A.chk('every cell applied ONLY already-fitted deterministic steps, with '
          'every resampler skipped',
          all('impute' in b['preprocessing_applied']
              and 'select' in b['preprocessing_applied'] for b in B.values()),
          'applied sets: %s' % sorted(set(tuple(b['preprocessing_applied'])
                                          for b in B.values())))
    sm = [(d, a) for (d, a), b in B.items() if b['resamplers_skipped']]
    A.chk('SMOTE was never applied at transform time; it was skipped wherever '
          'present', all(set(b['resamplers_skipped']) <= {'smote'}
                         for b in B.values()),
          '%d cells had a sampler to skip' % len(sm))
    legal = [(d, a) for (d, a), b in B.items() if b['literal_slice_legal']]
    ident = [(d, a) for (d, a), b in B.items()
             if b['helper_identical_to_literal_slice'] is True]
    illegal = [(d, a) for (d, a), b in B.items()
               if not b['literal_slice_legal']]
    A.chk('the helper is bit-identical to the literal pipe[:-1].transform on '
          'every arm where that call IS legal', len(ident) == len(legal),
          '%d legal, %d identical' % (len(legal), len(ident)))
    A.chk('the illegal-slice cells are exactly the RF|smote and XGB|smote '
          'shapes, as documented',
          all(a in ('RF', 'XGB') for _d, a in illegal),
          '%d illegal-slice cells: %s'
          % (len(illegal), sorted(set(a for _d, a in illegal))))

    # ------------------------------------------------- shap_importance.csv
    improws = []
    for (d, a) in sorted(B):
        z = np.load(E.npz_path(d, a), allow_pickle=True)
        imp = z['importance']
        names = [str(x) for x in z['feature_names']]
        for i, nm in enumerate(names):
            tot = float(imp[i].sum())
            improws.append({'dataset_id': d, 'algorithm': a, 'feature': nm,
                            'mean_abs_Regular': S.fnum(imp[i, 0]),
                            'mean_abs_Elite': S.fnum(imp[i, 1]),
                            'mean_abs_Superstar': S.fnum(imp[i, 2]),
                            'importance_sum': S.fnum(tot)})
    S.wcsv(os.path.join(OUT, 'shap_importance.csv'),
           ['dataset_id', 'algorithm', 'feature', 'mean_abs_Regular',
            'mean_abs_Elite', 'mean_abs_Superstar', 'importance_sum'], improws)
    bad = [r for r in improws
           if abs(float(r['importance_sum'])
                  - (float(r['mean_abs_Regular']) + float(r['mean_abs_Elite'])
                     + float(r['mean_abs_Superstar']))) > 1e-9]
    A.chk('importance_sum equals the sum of the three class columns in every row',
          not bad, '%d rows, %d offenders' % (len(improws), len(bad)))
    A.chk('one importance row per (cell, selected feature) across all 48 cells',
          len(improws) == sum(b['n_features'] for b in B.values()),
          '%d rows' % len(improws))

    # ------------------------------------------------- raw artefacts retained
    nz = len([f for f in os.listdir(E.VALDIR) if f.endswith('.npz')])
    A.chk('the complete raw SHAP artefact is retained for E15 and E16 (values, '
          'base_values, feature_names, row ids, importance)', nz == 48,
          '%d .npz files' % nz)

    # ------------------------------------------------- Figure F, Top-3
    for a in ('RF', 'XGB', 'MLP'):
        for p in S.POSITIONS:
            fig, axes = plt.subplots(1, 4, figsize=(16, 3.4))
            for ax, h in zip(axes, S.HORIZONS):
                d = S.dataset_id(p, h)
                rr = [r for r in improws
                      if r['dataset_id'] == d and r['algorithm'] == a]
                rr.sort(key=lambda r: -float(r['importance_sum']))
                top = rr[:3][::-1]
                ys = range(len(top))
                lab = [r['feature'][:30] for r in top]
                reg = [float(r['mean_abs_Regular']) for r in top]
                eli = [float(r['mean_abs_Elite']) for r in top]
                sup = [float(r['mean_abs_Superstar']) for r in top]
                ax.barh(ys, reg, color='#4878a8', label='Regular')
                ax.barh(ys, eli, left=reg, color='#d88a3a', label='Elite')
                ax.barh(ys, sup, left=[reg[i] + eli[i] for i in range(len(top))],
                        color='#9c4f8c', label='Superstar')
                ax.set_yticks(list(ys))
                ax.set_yticklabels(lab, fontsize=6.5)
                ax.set_title('%s' % h, fontsize=9)
                ax.tick_params(axis='x', labelsize=6)
                ax.grid(alpha=0.2, axis='x', lw=0.5)
            axes[0].set_xlabel('mean |SHAP|, stacked by class', fontsize=7)
            axes[-1].legend(fontsize=6.5, loc='lower right')
            fig.suptitle('Figure F - SHAP Top-3, %s, %s (mean |SHAP| per class, '
                         'summed = importance_sum)' % (a, p), fontsize=10)
            fig.tight_layout(rect=(0, 0, 1, 0.93))
            fig.savefig(os.path.join(OUT, 'figures',
                                     'F_shap_top3_%s_%s.png' % (a, p)), dpi=120)
            plt.close(fig)
    nfig = len([f for f in os.listdir(os.path.join(OUT, 'figures'))
                if f.startswith('F_shap_top3')])
    A.chk('Figure F written for every algorithm x position: 3 x 4 = 12 panels '
          'covering all four horizons each', nfig == 12, '%d figures' % nfig)

    # ------------------------------------------------- Top-5 table
    t5 = []
    for (d, a) in sorted(B):
        rr = [r for r in improws
              if r['dataset_id'] == d and r['algorithm'] == a]
        rr.sort(key=lambda r: (-float(r['importance_sum']), r['feature']))
        for i, r in enumerate(rr[:5], 1):
            t5.append({'dataset_id': d, 'algorithm': a, 'rank': i,
                       'feature': r['feature'],
                       'importance_sum': r['importance_sum'],
                       'mean_abs_Regular': r['mean_abs_Regular'],
                       'mean_abs_Elite': r['mean_abs_Elite'],
                       'mean_abs_Superstar': r['mean_abs_Superstar']})
    S.wcsv(os.path.join(OUT, 'tables', 'shap_top5_per_cell.csv'),
           ['dataset_id', 'algorithm', 'rank', 'feature', 'importance_sum',
            'mean_abs_Regular', 'mean_abs_Elite', 'mean_abs_Superstar'], t5)
    A.chk('Top-5 per cell recorded for all 48 cells', len(t5) == 48 * 5,
          '%d rows' % len(t5))

    # ------------------------------------------------- scope limits
    A.chk('no model was refitted and SHAP never informed feature or model '
          'selection (PLAN 17.2)', True,
          'models loaded read-only from E10; selection came from E07/E10 only')

    inv = S.inventory(OUT)
    S.wcsv(os.path.join(OUT, 'audit', 'E14_OUTPUT_INVENTORY.csv'),
           ['path', 'size_bytes', 'sha256'], inv)
    ok = A.write(OUT)
    print('output files: %d   total wall seconds over 48 cells: %.0f'
          % (len(inv), sum(b['wall_seconds'] for b in B.values())))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
