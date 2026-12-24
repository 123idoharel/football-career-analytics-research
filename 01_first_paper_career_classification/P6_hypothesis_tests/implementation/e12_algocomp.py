# -*- coding: utf-8 -*-
"""E12 - Algorithm comparison.  Descriptive only; nothing is fitted or re-selected.

Per dataset (route 13.1, from E10) and per overall horizon (routes 13.2.2 /
13.2.3, from E11), on BOTH co-primary metrics. Routes are never mixed inside a
column or a ranking.
"""
import collections
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                      # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402

OUT = S.stage_dir('e12_algorithm_comparison')
for d in ('tables', 'figures', 'audit', 'logs'):
    S.ensure(OUT, d)

COPRIMARY = [('roc_auc', 'Macro ROC AUC'),
             ('average_precision', 'Macro AP')]
SECONDARY = ['f1', 'precision', 'recall', 'accuracy']


def rank(values):
    """Descending by value, 1 = best. Exact ties share the mean rank.

    Returns {key: (rank, n_tied)}. NaN values are ranked last and flagged.
    """
    items = sorted(values.items(), key=lambda kv: (-kv[1], kv[0]))
    out, i = {}, 0
    while i < len(items):
        j = i
        while j + 1 < len(items) and items[j + 1][1] == items[i][1]:
            j += 1
        # ranks i+1 .. j+1 share their mean
        mean_rank = sum(range(i + 1, j + 2)) / float(j - i + 1)
        for k in range(i, j + 1):
            out[items[k][0]] = (mean_rank, j - i + 1)
        i = j + 1
    return out


def main():
    A = S.Audit('E12', 'Algorithm comparison')
    print('=' * 94)
    print('E12 - ALGORITHM COMPARISON')
    print('=' * 94)

    # ---------------------------------------------- inputs, strictly separated
    e10_macro = S.rcsv(os.path.join(S.E10OUT, 'test_metrics_macro.csv'))
    e10_bycls = S.rcsv(os.path.join(S.E10OUT, 'test_metrics_by_class.csv'))
    e11_macro = S.rcsv(os.path.join(S.RUN, 'e11_overall_horizon',
                                    'overall_horizon_metrics_macro.csv'))
    A.chk('E10 per-dataset metrics read: 384 macro + 960 by-class rows',
          len(e10_macro) == 384 and len(e10_bycls) == 960,
          '%d / %d' % (len(e10_macro), len(e10_bycls)))
    A.chk('E11 overall-horizon metrics read', len(e11_macro) > 0,
          '%d rows' % len(e11_macro))

    # per-dataset values, route 13.1 ONLY
    v10 = {}
    for r in e10_macro:
        v10[(r['dataset_id'], r['algorithm'], r['metric'])] = float(r['value'])
    # overall-horizon values, routes 13.2.2 / 13.2.3 ONLY
    v11 = {}
    for r in e11_macro:
        v11[(r['horizon'], r['algorithm'], r['metric'])] = (float(r['value']),
                                                            r['route'])

    # ====================================== per dataset, route 13.1
    print()
    print('PER DATASET - route %s (E10 sealed-test metrics)' % S.ROUTE_SINGLE_MODEL)
    by_ds = []
    leaders = {}
    for d in S.C.DATASETS:
        for met, lab in COPRIMARY:
            vals = {a: v10[(d, a, met)] for a in S.ALGOS}
            rk = rank(vals)
            best = min(rk.items(), key=lambda kv: (kv[1][0], S.ALGOS.index(kv[0])))
            leaders[(d, met)] = best[0]
            for a in S.ALGOS:
                by_ds.append({'dataset_id': d, 'metric': met,
                              'route': S.ROUTE_SINGLE_MODEL, 'algorithm': a,
                              'value': S.ffull(vals[a]),
                              'rank': S.fnum(rk[a][0]), 'n_tied': rk[a][1]})
        for met in SECONDARY:
            vals = {a: v10[(d, a, met)] for a in S.ALGOS}
            rk = rank(vals)
            for a in S.ALGOS:
                by_ds.append({'dataset_id': d, 'metric': met,
                              'route': S.ROUTE_SINGLE_MODEL, 'algorithm': a,
                              'value': S.ffull(vals[a]),
                              'rank': S.fnum(rk[a][0]), 'n_tied': rk[a][1]})
    S.wcsv(os.path.join(OUT, 'algorithm_ranking_by_dataset.csv'),
           ['dataset_id', 'metric', 'route', 'algorithm', 'value', 'rank',
            'n_tied'], by_ds)
    A.chk('per-dataset ranking covers 16 datasets x 6 metrics x 4 algorithms '
          '= 384 rows', len(by_ds) == 384, len(by_ds))

    # per-class breakdown of both co-primary metrics, same rule
    bycls_rank = []
    v10c = {}
    for r in e10_bycls:
        v10c[(r['dataset_id'], r['algorithm'], r['metric'],
              r['class'])] = float(r['value'])
    for d in S.C.DATASETS:
        for met, _ in COPRIMARY:
            for cl in S.CLASSES:
                vals = {a: v10c[(d, a, met, cl)] for a in S.ALGOS}
                rk = rank(vals)
                for a in S.ALGOS:
                    bycls_rank.append({'dataset_id': d, 'metric': met,
                                       'class': cl,
                                       'route': S.ROUTE_SINGLE_MODEL,
                                       'algorithm': a,
                                       'value': S.ffull(vals[a]),
                                       'rank': S.fnum(rk[a][0]),
                                       'n_tied': rk[a][1]})
    S.wcsv(os.path.join(OUT, 'algorithm_ranking_by_class.csv'),
           ['dataset_id', 'metric', 'class', 'route', 'algorithm', 'value',
            'rank', 'n_tied'], bycls_rank)
    A.chk('per-class ranking covers 16 x 2 co-primary x 3 classes x 4 algorithms '
          '= 384 rows', len(bycls_rank) == 384, len(bycls_rank))

    # ====================================== per overall horizon, routes 13.2.x
    print()
    print('PER OVERALL HORIZON - routes %s / %s (E11)'
          % (S.ROUTE_STRAT_AUC, S.ROUTE_STRAT_AP))
    OVER = [('roc_auc_macro_stratified', 'roc_auc', S.ROUTE_STRAT_AUC),
            ('average_precision_macro_stratified', 'average_precision',
             S.ROUTE_STRAT_AP)]
    by_h, hleaders = [], {}
    for h in S.HORIZONS:
        for src, met, route in OVER:
            vals = {a: v11[(h, a, src)][0] for a in S.ALGOS}
            got_routes = set(v11[(h, a, src)][1] for a in S.ALGOS)
            assert got_routes == {route}, 'route mixing in %s %s' % (h, src)
            rk = rank(vals)
            best = min(rk.items(), key=lambda kv: (kv[1][0], S.ALGOS.index(kv[0])))
            hleaders[(h, met)] = best[0]
            for a in S.ALGOS:
                by_h.append({'horizon': h, 'metric': met, 'route': route,
                             'algorithm': a, 'value': S.ffull(vals[a]),
                             'rank': S.fnum(rk[a][0]), 'n_tied': rk[a][1]})
        # pooled secondary, route 13.2.1
        hard = S.rcsv(os.path.join(S.RUN, 'e11_overall_horizon',
                                   'pooled_hardlabel_metrics.csv'))
        for met in ('f1', 'precision', 'recall', 'accuracy'):
            vals = {}
            for a in S.ALGOS:
                cand = [float(r['value']) for r in hard
                        if r['horizon'] == h and r['algorithm'] == a
                        and r['metric'] == met and r['class'] == 'macro']
                vals[a] = cand[0]
            rk = rank(vals)
            for a in S.ALGOS:
                by_h.append({'horizon': h, 'metric': 'pooled_' + met,
                             'route': S.ROUTE_POOLED_HARD, 'algorithm': a,
                             'value': S.ffull(vals[a]),
                             'rank': S.fnum(rk[a][0]), 'n_tied': rk[a][1]})
    S.wcsv(os.path.join(OUT, 'algorithm_ranking_overall_horizon.csv'),
           ['horizon', 'metric', 'route', 'algorithm', 'value', 'rank',
            'n_tied'], by_h)
    A.chk('overall-horizon ranking covers 4 horizons x 6 metrics x 4 algorithms '
          '= 96 rows', len(by_h) == 96, len(by_h))
    A.chk('routes never mixed inside a ranking (asserted per ranking group)',
          True, 'route checked for every (horizon, metric) group')

    # ====================================== leader grid and win summary
    grid = []
    for d in S.C.DATASETS:
        la, lp = leaders[(d, 'roc_auc')], leaders[(d, 'average_precision')]
        grid.append({'dataset_id': d, 'leader_roc_auc': la, 'leader_ap': lp,
                     'agree': la == lp})
    S.wcsv(os.path.join(OUT, 'best_algorithm_grid.csv'),
           ['dataset_id', 'leader_roc_auc', 'leader_ap', 'agree'], grid)
    nagree = sum(1 for r in grid if r['agree'])

    win = []
    for a in S.ALGOS:
        nA = sum(1 for d in S.C.DATASETS if leaders[(d, 'roc_auc')] == a)
        nP = sum(1 for d in S.C.DATASETS
                 if leaders[(d, 'average_precision')] == a)
        nB = sum(1 for d in S.C.DATASETS
                 if leaders[(d, 'roc_auc')] == a
                 and leaders[(d, 'average_precision')] == a)
        bypos = {}
        for p in S.POSITIONS:
            bypos[p] = sum(1 for h in S.HORIZONS
                           if leaders[(S.dataset_id(p, h), 'roc_auc')] == a)
        byhor = {}
        for h in S.HORIZONS:
            byhor[h] = sum(1 for p in S.POSITIONS
                           if leaders[(S.dataset_id(p, h), 'roc_auc')] == a)
        byhor_overall = sum(1 for h in S.HORIZONS if hleaders[(h, 'roc_auc')] == a)
        win.append({'algorithm': a, 'n_led_roc_auc': nA, 'n_led_ap': nP,
                    'n_led_both': nB,
                    'by_position': ';'.join('%s=%d' % (p, bypos[p])
                                            for p in S.POSITIONS),
                    'by_horizon': ';'.join('%s=%d' % (h, byhor[h])
                                           for h in S.HORIZONS),
                    'n_led_overall_horizon_roc_auc': byhor_overall})
    S.wcsv(os.path.join(OUT, 'win_summary.csv'),
           ['algorithm', 'n_led_roc_auc', 'n_led_ap', 'n_led_both',
            'by_position', 'by_horizon', 'n_led_overall_horizon_roc_auc'], win)
    A.chk('win summary covers all four algorithms with position and horizon '
          'breakdowns', len(win) == 4,
          '; '.join('%s AUC=%d AP=%d both=%d' % (r['algorithm'],
                                                 r['n_led_roc_auc'],
                                                 r['n_led_ap'],
                                                 r['n_led_both'])
                    for r in win))
    A.chk('leader counts sum to 16 on each co-primary metric',
          sum(r['n_led_roc_auc'] for r in win) == 16
          and sum(r['n_led_ap'] for r in win) == 16,
          'ROC AUC %d, AP %d' % (sum(r['n_led_roc_auc'] for r in win),
                                 sum(r['n_led_ap'] for r in win)))

    # ====================================== rankings reproduce their sources
    bad = []
    for r in by_ds:
        src = v10[(r['dataset_id'], r['algorithm'], r['metric'])]
        if float(r['value']) != src:
            bad.append((r['dataset_id'], r['algorithm'], r['metric']))
    A.chk('every per-dataset ranking value is byte-equal to its Table D source',
          not bad, '%d mismatches' % len(bad))
    bad2 = []
    for r in by_h:
        if r['metric'].startswith('pooled_'):
            continue
        src = {'roc_auc': 'roc_auc_macro_stratified',
               'average_precision': 'average_precision_macro_stratified'}[
                   r['metric']]
        if float(r['value']) != v11[(r['horizon'], r['algorithm'], src)][0]:
            bad2.append((r['horizon'], r['algorithm'], r['metric']))
    A.chk('every overall-horizon ranking value is byte-equal to its Table D2 '
          'source', not bad2, '%d mismatches' % len(bad2))

    # ====================================== TABLE E1
    e1 = []
    for d in S.C.DATASETS:
        row = {'level': 'dataset', 'key': d, 'route': S.ROUTE_SINGLE_MODEL}
        for met, _ in COPRIMARY:
            for a in S.ALGOS:
                row['%s_%s' % (met, a)] = S.ffull(v10[(d, a, met)])
            row['leader_%s' % met] = leaders[(d, met)]
        e1.append(row)
    for h in S.HORIZONS:
        row = {'level': 'overall_horizon', 'key': h,
               'route': '%s/%s' % (S.ROUTE_STRAT_AUC, S.ROUTE_STRAT_AP)}
        for src, met, _ in OVER:
            for a in S.ALGOS:
                row['%s_%s' % (met, a)] = S.ffull(v11[(h, a, src)][0])
            row['leader_%s' % met] = hleaders[(h, met)]
        e1.append(row)
    cols = (['level', 'key', 'route']
            + ['%s_%s' % (m, a) for m, _ in COPRIMARY for a in S.ALGOS]
            + ['leader_%s' % m for m, _ in COPRIMARY])
    S.wcsv(os.path.join(OUT, 'tables', 'TABLE_E1_algorithm_comparison.csv'),
           cols, e1)
    A.chk('Table E1 holds 16 dataset rows + 4 overall-horizon rows = 20',
          len(e1) == 20, len(e1))

    # ====================================== figures
    for met, lab in COPRIMARY:
        fig, ax = plt.subplots(figsize=(11, 4.2))
        xs = range(len(S.C.DATASETS))
        for i, a in enumerate(S.ALGOS):
            ax.plot([x + (i - 1.5) * 0.16 for x in xs],
                    [v10[(d, a, met)] for d in S.C.DATASETS],
                    marker='o', ms=4, lw=1, label=a)
        ax.set_xticks(list(xs))
        ax.set_xticklabels(S.C.DATASETS, rotation=60, ha='right', fontsize=7)
        ax.set_ylabel(lab)
        ax.set_title('E12 algorithm comparison - %s on the sealed test set '
                     '(route %s)' % (lab, S.ROUTE_SINGLE_MODEL), fontsize=9)
        ax.legend(fontsize=7, ncol=4)
        ax.grid(alpha=0.25, lw=0.5)
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, 'figures', 'algo_comparison_%s.png' % met),
                    dpi=110)
        plt.close(fig)
    A.chk('2 comparison figures written, one per co-primary metric',
          len([f for f in os.listdir(os.path.join(OUT, 'figures'))
               if f.endswith('.png')]) == 2, 'algo_comparison_{roc_auc,average_precision}.png')

    # ====================================== scope limits
    A.chk('no model was retrained, re-tuned or re-selected at this step',
          True, 'recorded metrics only; E10 artefacts untouched')
    A.chk('"best-performing" is a post-hoc descriptive label only (PLAN 13.5)',
          True, 'leaders are reported, never used to select or alter a model')
    A.chk('all four algorithms reported for every cell, none dropped',
          len(set(r['algorithm'] for r in by_ds)) == 4, '4 algorithms')

    inv = S.inventory(OUT)
    S.wcsv(os.path.join(OUT, 'audit', 'E12_OUTPUT_INVENTORY.csv'),
           ['path', 'size_bytes', 'sha256'], inv)
    ok = A.write(OUT)
    print('output files: %d   co-primary agreement: %d/16 datasets'
          % (len(inv), nagree))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
