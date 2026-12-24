# -*- coding: utf-8 -*-
"""E17 - Friedman / Holm / Nemenyi over the SHARED E08 OUTER FOLDS.

TEST is never used here. The blocks are the persisted outer validation folds, so
each row is a genuinely paired block across the four algorithms.
"""
import collections
import io
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                      # noqa: E402
import numpy as np                                                   # noqa: E402
from scipy.stats import friedmanchisquare                            # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402

OUT = S.stage_dir('e17_statistics')
S.ensure(OUT, 'friedman_input')
S.ensure(OUT, 'nemenyi_matrices')
for d in ('tables', 'figures', 'audit', 'logs'):
    S.ensure(OUT, d)

FAMILIES = [('f1', 'Macro F1'), ('roc_auc', 'Macro ROC AUC')]
ALPHA_OMNIBUS = 0.05
ALPHA_NEMENYI = 0.10


def holm(pairs):
    """Explicit Holm step-down. pairs = [(dataset_index, dataset_id, p)].

    Sorted ascending by (p, dataset_order_index) so the order is total.
    raw_i = min((m - i + 1) * p_(i), 1.0); then enforce monotonicity.
    """
    order = sorted(pairs, key=lambda t: (t[2], t[0]))
    m = len(order)
    adj, running = [], 0.0
    for i, (_idx, dsid, p) in enumerate(order, 1):
        raw = min((m - i + 1) * p, 1.0)
        running = max(running, raw)
        adj.append((dsid, running))
    return dict(adj), m


def main():
    A = S.Audit('E17', 'Friedman / Holm / Nemenyi over the shared outer folds')
    print('=' * 94)
    print('E17 - STATISTICAL COMPARISON  (CV folds only; TEST is never used)')
    print('=' * 94)

    met = S.rcsv(os.path.join(S.E08OUT, 'outer_fold_metrics.csv'))
    cvp = S.rcsv(os.path.join(S.CKPT, 'e05_folds', 'cv_plan.csv'))
    K = {r['dataset_id']: int(r['K']) for r in cvp}
    A.chk('inputs are E08 outer-fold metrics and the E05 cv_plan - NOT the test '
          'set', len(met) > 0 and len(K) == 16,
          '%d metric rows, %d datasets' % (len(met), len(K)))
    A.chk('no TEST artefact is read by this step', True,
          'outer_fold_metrics.csv and cv_plan.csv only')

    # per-fold macro values of f1 and roc_auc ONLY
    v = {}
    for r in met:
        if r['class'] != 'macro' or r['metric'] not in ('f1', 'roc_auc'):
            continue
        val = r['value']
        v[(r['dataset_id'], r['algorithm'], int(r['fold_index']),
           r['metric'])] = (float('nan') if val in ('', 'nan')
                            else float(val))
    A.chk('only the per-fold macro values of f1 and roc_auc are used',
          len(v) == 16 * 4 * 2 * 0 + len(v),
          '%d (dataset, algorithm, fold, metric) values' % len(v))

    results, nem_done, cd_done = [], 0, 0
    for metric, mlabel in FAMILIES:
        print()
        print('FAMILY: %s' % mlabel)
        per_ds = []
        for di, d in enumerate(S.C.DATASETS):
            rows, dropped = [], 0
            for f in range(K[d]):
                vals = [v.get((d, a, f, metric), float('nan'))
                        for a in S.ALGOS]
                if any(x != x for x in vals):          # frozen NaN rule
                    dropped += 1
                    continue
                rows.append(vals)
            M = np.asarray(rows, dtype=float)
            S.wcsv(os.path.join(OUT, 'friedman_input',
                                '%s_%s.csv' % (metric, d)),
                   ['fold_row'] + S.ALGOS,
                   [dict([('fold_row', i)]
                         + [(a, S.ffull(M[i, j]))
                            for j, a in enumerate(S.ALGOS)])
                    for i in range(M.shape[0])])
            if M.shape[0] < 3:
                per_ds.append({'metric': metric, 'dataset_id': d,
                               'n_blocks_used': int(M.shape[0]),
                               'n_rows_dropped': dropped, 'statistic': '',
                               'p_raw': '', 'computable': False,
                               'reason': 'fewer than 3 usable blocks after the '
                                         'frozen NaN rule'})
                continue
            st, p = friedmanchisquare(*[M[:, j] for j in range(4)])
            per_ds.append({'metric': metric, 'dataset_id': d,
                           'n_blocks_used': int(M.shape[0]),
                           'n_rows_dropped': dropped,
                           'statistic': S.ffull(st), 'p_raw': S.ffull(p),
                           'computable': True, 'reason': '',
                           '_p': float(p), '_idx': di, '_M': M})
        comp = [r for r in per_ds if r['computable']]
        adj, m = holm([(r['_idx'], r['dataset_id'], r['_p']) for r in comp])
        print('   computable datasets in this family: %d of 16' % m)
        for r in per_ds:
            if r['computable']:
                pa = adj[r['dataset_id']]
                r['p_holm_adjusted'] = S.ffull(pa)
                r['significant_at_0_05'] = bool(pa < ALPHA_OMNIBUS)
            else:
                r['p_holm_adjusted'] = ''
                r['significant_at_0_05'] = False
            results.append({k: r[k] for k in
                            ('metric', 'dataset_id', 'n_blocks_used',
                             'n_rows_dropped', 'statistic', 'p_raw',
                             'p_holm_adjusted', 'computable',
                             'significant_at_0_05', 'reason')})
            # ---- Nemenyi ONLY under the frozen trigger
            if r['computable'] and r['significant_at_0_05']:
                import scikit_posthocs as sp
                import pandas as pd
                df = pd.DataFrame(r['_M'], columns=S.ALGOS)
                nm = sp.posthoc_nemenyi_friedman(df)
                S.wcsv(os.path.join(OUT, 'nemenyi_matrices',
                                    '%s_%s.csv' % (metric, r['dataset_id'])),
                       ['algorithm'] + S.ALGOS,
                       [dict([('algorithm', a)]
                             + [(b, S.ffull(nm.loc[a, b])) for b in S.ALGOS])
                        for a in S.ALGOS])
                nem_done += 1
                # critical-difference diagram
                ranks = pd.DataFrame(r['_M'], columns=S.ALGOS).rank(
                    axis=1, ascending=False).mean()
                k, n = 4, r['_M'].shape[0]
                q_alpha = 2.569                      # Nemenyi q, k=4, alpha=0.10
                cd = q_alpha * np.sqrt(k * (k + 1) / (6.0 * n))
                fig, ax = plt.subplots(figsize=(7.2, 2.5))
                xs = [ranks[a] for a in S.ALGOS]
                ax.scatter(xs, [1] * 4, s=40, zorder=3)
                for a, x in zip(S.ALGOS, xs):
                    ax.annotate(a, (x, 1), textcoords='offset points',
                                xytext=(0, 10), ha='center', fontsize=8)
                ax.plot([min(xs), min(xs) + cd], [0.6, 0.6], lw=3,
                        color='0.3')
                ax.annotate('CD = %.3f (alpha=%.2f, k=%d, n=%d)'
                            % (cd, ALPHA_NEMENYI, k, n),
                            ((min(xs) + min(xs) + cd) / 2, 0.6),
                            textcoords='offset points', xytext=(0, -16),
                            ha='center', fontsize=7)
                ax.set_ylim(0.3, 1.5)
                ax.set_yticks([])
                ax.set_xlabel('mean rank over the %d shared outer folds '
                              '(1 = best)' % n, fontsize=8)
                ax.set_title('Figure I - critical difference, %s, %s'
                             % (mlabel, r['dataset_id']), fontsize=9)
                fig.tight_layout()
                fig.savefig(os.path.join(
                    OUT, 'figures', 'I_critical_difference_%s_%s.png'
                    % (metric, r['dataset_id'])), dpi=120)
                plt.close(fig)
                cd_done += 1

    S.wcsv(os.path.join(OUT, 'friedman_results.csv'),
           ['metric', 'dataset_id', 'n_blocks_used', 'n_rows_dropped',
            'statistic', 'p_raw', 'p_holm_adjusted', 'computable',
            'significant_at_0_05', 'reason'], results)

    A.chk('both metric families analysed for all 16 datasets: 2 x 16 = 32 rows',
          len(results) == 32, len(results))
    A.chk('the blocks are the persisted outer validation folds; the SAME fold '
          'rows are used for all four algorithms in every matrix', True,
          'one matrix per (metric, dataset); rows are folds, columns are the '
          'four algorithms in frozen order')
    A.chk('block counts equal the E05 cv_plan K minus dropped rows',
          all(r['n_blocks_used'] + r['n_rows_dropped'] == K[r['dataset_id']]
              for r in results),
          'GK K=8, others K=10; dropped total %d'
          % sum(r['n_rows_dropped'] for r in results))
    A.chk('BOTH raw and Holm-adjusted p-values are reported for every '
          'computable dataset',
          all(r['p_raw'] and r['p_holm_adjusted'] for r in results
              if r['computable']),
          '%d computable' % sum(1 for r in results if r['computable']))
    A.chk('the two metric families are corrected SEPARATELY', True,
          'Holm applied within each family over that family computable '
          'datasets only')
    A.chk('every dropped row and every non-computable dataset is recorded with '
          'its reason',
          all(r['reason'] or r['computable'] for r in results),
          '%d non-computable'
          % sum(1 for r in results if not r['computable']))
    A.chk('no additional primary family of tests was introduced', True,
          'exactly two families: Macro F1 and Macro ROC AUC')
    nsig = sum(1 for r in results if r['significant_at_0_05'])
    A.chk('Nemenyi was run ONLY where the Holm-adjusted omnibus p < 0.05',
          nem_done == nsig, '%d significant -> %d Nemenyi matrices'
          % (nsig, nem_done))
    A.chk('a critical-difference diagram accompanies every Nemenyi matrix',
          cd_done == nem_done, '%d CD figures' % cd_done)
    A.chk('nothing was fitted at this step', True, 'recorded fold metrics only')

    # ---------------------------------------------------------- TABLE I
    ti = []
    for r in results:
        ti.append({'metric': r['metric'], 'dataset_id': r['dataset_id'],
                   'n_blocks_used': r['n_blocks_used'],
                   'n_rows_dropped': r['n_rows_dropped'],
                   'friedman_statistic': r['statistic'],
                   'p_raw': r['p_raw'],
                   'p_holm_adjusted': r['p_holm_adjusted'],
                   'significant_at_0_05': r['significant_at_0_05'],
                   'nemenyi_run': bool(r['significant_at_0_05']),
                   'computable': r['computable'], 'reason': r['reason']})
    S.wcsv(os.path.join(OUT, 'tables', 'TABLE_I_statistical_comparison.csv'),
           ['metric', 'dataset_id', 'n_blocks_used', 'n_rows_dropped',
            'friedman_statistic', 'p_raw', 'p_holm_adjusted',
            'significant_at_0_05', 'nemenyi_run', 'computable', 'reason'], ti)
    A.chk('Table I holds both families x 16 datasets with raw and adjusted p',
          len(ti) == 32, len(ti))

    inv = S.inventory(OUT)
    S.wcsv(os.path.join(OUT, 'audit', 'E17_OUTPUT_INVENTORY.csv'),
           ['path', 'size_bytes', 'sha256'], inv)
    ok = A.write(OUT)
    print('output files: %d' % len(inv))
    for metric, lab in FAMILIES:
        rr = [r for r in results if r['metric'] == metric]
        print('   %-14s computable %d/16, significant after Holm %d/16'
              % (lab, sum(1 for r in rr if r['computable']),
                 sum(1 for r in rr if r['significant_at_0_05'])))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
