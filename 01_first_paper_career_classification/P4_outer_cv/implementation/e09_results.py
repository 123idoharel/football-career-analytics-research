# -*- coding: utf-8 -*-
"""E09 - CV results.  EXEC E09.

Uses ONLY outer-validation results. No model is fitted. No second CV is run.
TEST is never loaded.
"""
import collections
import io
import json
import math
import os
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e08_lib as L
import common as C
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from selector import AnovaCorrSelector

E08 = os.path.join(L.RUN, 'e08_outer_cv')
OUT = os.path.join(L.RUN, 'e09_cv_results')
FIG = os.path.join(OUT, 'figures')
for d in (OUT, FIG):
    if not os.path.isdir(d):
        os.makedirs(d)

CLASS_ORDER = C.CLASSES + ['macro']
METRICS = ['precision', 'recall', 'f1', 'roc_auc', 'average_precision']


def sd1(xs):
    """Sample standard deviation, ddof=1 (frozen)."""
    n = len(xs)
    if n < 2:
        return float('nan')
    mu = sum(xs) / n
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1))


def main():
    D, cells = L.all_cells()
    _, met = C.read_pool(os.path.join(E08, 'outer_fold_metrics.csv'))
    _, win = C.read_pool(os.path.join(E08, 'fold_winners.csv'))
    _, fsets = C.read_pool(os.path.join(E08, 'fold_feature_sets.csv'))

    # ---------------------------------------------------------- aggregation
    vals = collections.defaultdict(list)       # (ds, algo, metric, class) -> [values]
    sup = collections.defaultdict(list)
    for r in met:
        key = (r['dataset_id'], r['algorithm'], r['metric'], r['class'])
        v = float(r['value']) if r['value'] not in ('', 'nan') else float('nan')
        vals[key].append(v)
        sup[key].append(int(r['n_support']) if r['n_support'] else 0)

    summary, by_class, undef_rows = [], [], []
    for dsid in C.DATASETS:
        K = D.K[dsid]
        for algo in C.ALGOS:
            for m in METRICS + ['accuracy']:
                classes = ['macro'] if m == 'accuracy' else CLASS_ORDER
                for cl in classes:
                    key = (dsid, algo, m, cl)
                    if key not in vals:
                        continue
                    raw = vals[key]
                    defined = [v for v in raw if not (isinstance(v, float)
                                                      and math.isnan(v))]
                    n_def, n_und = len(defined), len(raw) - len(defined)
                    row = {'dataset_id': dsid, 'algorithm': algo, 'metric': m,
                           'class': cl,
                           'mean': (sum(defined) / n_def) if n_def else float('nan'),
                           'sd': sd1(defined),
                           'n_defined': n_def, 'n_folds': len(raw),
                           'n_undefined': n_und,
                           'effective_n': n_def,
                           'mean_support': (sum(sup[key]) / len(sup[key]))
                           if sup[key] else 0}
                    summary.append(row)
                    if cl != 'macro':
                        by_class.append(row)
                    if n_und:
                        undef_rows.append({'dataset_id': dsid, 'algorithm': algo,
                                           'metric': m, 'class': cl,
                                           'n_undefined': n_und,
                                           'n_folds': len(raw),
                                           'effective_n': n_def})

    # ------------------------------------------- independent macro cross-check
    # Recompute each macro as the unweighted mean of its three per-class values in
    # THAT fold, then average over folds - a different code path from E08's macro.
    perfold = collections.defaultdict(dict)
    for r in met:
        perfold[(r['dataset_id'], r['algorithm'], int(r['fold_index']),
                 r['metric'])][r['class']] = (
            float(r['value']) if r['value'] not in ('', 'nan') else float('nan'))
    cross = []
    for dsid in C.DATASETS:
        for algo in C.ALGOS:
            for m in METRICS:
                rec, e08m = [], []
                for f in range(D.K[dsid]):
                    d = perfold.get((dsid, algo, f, m), {})
                    pc = [d.get(c, float('nan')) for c in C.CLASSES]
                    if not any(math.isnan(v) for v in pc):
                        rec.append(sum(pc) / 3.0)
                    mv = d.get('macro', float('nan'))
                    if not math.isnan(mv):
                        e08m.append(mv)
                if rec and e08m and len(rec) == len(e08m):
                    a = sum(rec) / len(rec)
                    b = sum(e08m) / len(e08m)
                    cross.append({'dataset_id': dsid, 'algorithm': algo, 'metric': m,
                                  'macro_from_e08': b, 'macro_recomputed': a,
                                  'abs_diff': abs(a - b),
                                  'agrees_1e-12': abs(a - b) <= 1e-12})
    bad_cross = [c for c in cross if not c['agrees_1e-12']]

    # --------------------------------------------- feature-selection stability
    # The selector is algorithm-independent on a given fit scope, so the per-fold
    # provenance is recomputed ONCE per (dataset, fold) on OUTER_TRAIN, directly from
    # the persisted E05 assignments. No model is fitted; TEST is never touched.
    stab_rows = []
    for dsid in C.DATASETS:
        feat, _, _, _ = D.matrix(dsid)
        nK = D.K[dsid]
        surv_anova = collections.Counter()
        surv_corr = collections.Counter()
        retained = collections.Counter()
        fsum = collections.defaultdict(list)
        rsum = collections.defaultdict(list)
        for f in range(nK):
            Xotr, yotr, _ = D.slice_ids(dsid, D.outer[(dsid, f)]['OUTER_TRAIN'])
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                sel = AnovaCorrSelector(feature_names=feat).fit(Xotr, yotr)
            F = sel.f_scores_
            order = np.argsort(-np.nan_to_num(F, nan=-np.inf))
            rank = {feat[j]: i + 1 for i, j in enumerate(order)}
            kept_anova = set(feat[j] for j in sel.anova_kept_)
            final = set(sel.selected_)
            for j, nm in enumerate(feat):
                if np.isfinite(F[j]):
                    fsum[nm].append(float(F[j]))
                rsum[nm].append(rank[nm])
                if nm in kept_anova:
                    surv_anova[nm] += 1
                    if nm in final:
                        surv_corr[nm] += 1
                if nm in final:
                    retained[nm] += 1
        for nm in feat:
            stab_rows.append({
                'dataset_id': dsid, 'feature': nm, 'n_folds_eligible': nK,
                'n_survived_anova': surv_anova[nm],
                'n_survived_corr': surv_corr[nm],
                'n_retained': retained[nm],
                'frac_retained': retained[nm] / float(nK),
                'mean_F': (sum(fsum[nm]) / len(fsum[nm])) if fsum[nm] else float('nan'),
                'n_folds_F_finite': len(fsum[nm]),
                'mean_rank_by_F': sum(rsum[nm]) / float(len(rsum[nm]))})

    # per-algorithm retention breakdown, from the realized fold sets
    alg_stab = collections.Counter()
    alg_tot = collections.Counter()
    for r in fsets:
        alg_stab[(r['dataset_id'], r['algorithm'], r['feature'])] += 1
    alg_rows = []
    for dsid in C.DATASETS:
        feat, _, _, _ = D.matrix(dsid)
        for algo in C.ALGOS:
            for nm in feat:
                n = alg_stab[(dsid, algo, nm)]
                alg_rows.append({'dataset_id': dsid, 'algorithm': algo, 'feature': nm,
                                 'n_folds_retained': n, 'n_folds': D.K[dsid],
                                 'frac_retained': n / float(D.K[dsid])})

    # ------------------------------------------------------------- write out
    C.write_csv(os.path.join(OUT, 'cv_summary.csv'),
                ['dataset_id', 'algorithm', 'metric', 'class', 'mean', 'sd',
                 'n_defined', 'n_folds', 'n_undefined', 'effective_n',
                 'mean_support'], summary)
    C.write_csv(os.path.join(OUT, 'cv_by_class.csv'),
                ['dataset_id', 'algorithm', 'metric', 'class', 'mean', 'sd',
                 'n_defined', 'n_folds', 'n_undefined', 'effective_n',
                 'mean_support'], by_class)
    C.write_csv(os.path.join(OUT, 'undefined_metric_folds.csv'),
                ['dataset_id', 'algorithm', 'metric', 'class', 'n_undefined',
                 'n_folds', 'effective_n'], undef_rows)
    C.write_csv(os.path.join(OUT, 'macro_crosscheck.csv'),
                ['dataset_id', 'algorithm', 'metric', 'macro_from_e08',
                 'macro_recomputed', 'abs_diff', 'agrees_1e-12'], cross)
    C.write_csv(os.path.join(OUT, 'feature_selection_stability.csv'),
                ['dataset_id', 'feature', 'n_folds_eligible', 'n_survived_anova',
                 'n_survived_corr', 'n_retained', 'frac_retained', 'mean_F',
                 'n_folds_F_finite', 'mean_rank_by_F'], stab_rows)
    C.write_csv(os.path.join(OUT, 'feature_selection_stability_by_algorithm.csv'),
                ['dataset_id', 'algorithm', 'feature', 'n_folds_retained', 'n_folds',
                 'frac_retained'], alg_rows)

    # ---- TABLE C : F1 and ROC AUC mean +/- SD per class and macro; AP, P, R
    tc = []
    idx = {(r['dataset_id'], r['algorithm'], r['metric'], r['class']): r
           for r in summary}
    for dsid in C.DATASETS:
        for algo in C.ALGOS:
            row = {'dataset_id': dsid, 'algorithm': algo, 'K': D.K[dsid]}
            for m in METRICS:
                for cl in CLASS_ORDER:
                    r = idx.get((dsid, algo, m, cl))
                    if r is None:
                        continue
                    row['%s_%s_mean' % (m, cl)] = '%.6f' % r['mean']
                    row['%s_%s_sd' % (m, cl)] = ('' if math.isnan(r['sd'])
                                                 else '%.6f' % r['sd'])
                    row['%s_%s_effn' % (m, cl)] = r['effective_n']
            a = idx.get((dsid, algo, 'accuracy', 'macro'))
            if a:
                row['accuracy_mean'] = '%.6f' % a['mean']
                row['accuracy_sd'] = ('' if math.isnan(a['sd']) else '%.6f' % a['sd'])
            tc.append(row)
    cols = ['dataset_id', 'algorithm', 'K']
    for m in METRICS:
        for cl in CLASS_ORDER:
            cols += ['%s_%s_mean' % (m, cl), '%s_%s_sd' % (m, cl),
                     '%s_%s_effn' % (m, cl)]
    cols += ['accuracy_mean', 'accuracy_sd']
    C.write_csv(os.path.join(OUT, 'TABLE_C_cv_performance.csv'), cols, tc)

    # ---- TABLE B2 : selection stability
    C.write_csv(os.path.join(OUT, 'TABLE_B2_selection_stability.csv'),
                ['dataset_id', 'feature', 'n_folds_eligible', 'n_survived_anova',
                 'n_survived_corr', 'n_retained', 'frac_retained', 'mean_F',
                 'mean_rank_by_F'],
                [{k: r[k] for k in ['dataset_id', 'feature', 'n_folds_eligible',
                                    'n_survived_anova', 'n_survived_corr',
                                    'n_retained', 'frac_retained', 'mean_F',
                                    'mean_rank_by_F']} for r in stab_rows])

    # ---- figures
    for posn in C.POSITIONS:
        ds = ['%s_%s' % (posn, h) for h in C.HORIZONS]
        fr = [[r['frac_retained'] for r in stab_rows if r['dataset_id'] == d]
              for d in ds]
        plt.figure(figsize=(7.2, 3.4))
        plt.boxplot(fr, tick_labels=C.HORIZONS)
        plt.ylabel('fraction of outer folds retained')
        plt.ylim(-0.05, 1.05)
        plt.title('%s - feature-selection stability across outer folds' % posn,
                  fontsize=9)
        plt.tight_layout()
        plt.savefig(os.path.join(FIG, 'cv_stability_%s.png' % posn), dpi=110)
        plt.close()

    for m, lab in [('roc_auc', 'Macro ROC AUC (OvR)'),
                   ('average_precision', 'Macro Average Precision'),
                   ('f1', 'Macro F1')]:
        plt.figure(figsize=(9.5, 4.0))
        xs = np.arange(len(C.DATASETS))
        for ai, algo in enumerate(C.ALGOS):
            mu = [idx[(d, algo, m, 'macro')]['mean'] for d in C.DATASETS]
            sdv = [0 if math.isnan(idx[(d, algo, m, 'macro')]['sd'])
                   else idx[(d, algo, m, 'macro')]['sd'] for d in C.DATASETS]
            plt.errorbar(xs + (ai - 1.5) * 0.17, mu, yerr=sdv, fmt='o', capsize=2,
                         markersize=4, label=algo, lw=1)
        plt.xticks(xs, C.DATASETS, rotation=60, ha='right', fontsize=7)
        plt.ylabel(lab)
        plt.axhline(1.0 / 3 if m != 'roc_auc' else 0.5, color='#999', ls='--', lw=0.8)
        plt.legend(fontsize=7, ncol=4)
        plt.title('CV %s, mean +/- SD over outer folds' % lab, fontsize=9)
        plt.tight_layout()
        plt.savefig(os.path.join(FIG, 'cv_%s_by_dataset.png' % m), dpi=110)
        plt.close()

    st = {'cells_aggregated': len(set((r['dataset_id'], r['algorithm'],
                                      r['fold_index']) for r in met)),
          'summary_rows': len(summary),
          'undefined_metric_cells': len(undef_rows),
          'total_undefined_fold_metrics': sum(r['n_undefined'] for r in undef_rows),
          'macro_crosscheck_rows': len(cross),
          'macro_crosscheck_failures': len(bad_cross),
          'stability_rows': len(stab_rows),
          'ddof': 1}
    io.open(os.path.join(OUT, 'e09_state.json'), 'w', encoding='utf-8',
            newline='').write(json.dumps(st, indent=2) + '\n')
    print('cells aggregated          : %d' % st['cells_aggregated'])
    print('summary rows              : %d' % len(summary))
    print('undefined metric cells    : %d (total fold-metrics %d)'
          % (len(undef_rows), st['total_undefined_fold_metrics']))
    print('macro cross-check         : %d rows, %d failures'
          % (len(cross), len(bad_cross)))
    print('stability rows            : %d' % len(stab_rows))
    return 0 if not bad_cross else 1


if __name__ == '__main__':
    sys.exit(main())
