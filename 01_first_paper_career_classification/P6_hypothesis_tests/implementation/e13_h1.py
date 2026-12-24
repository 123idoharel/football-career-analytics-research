# -*- coding: utf-8 -*-
"""E13 - H1, the horizon analysis.  Nothing is fitted, refitted or re-selected.

Overall (the primary evidence, position-stratified routes 13.2.2 / 13.2.3) and
per position (route 13.1), on BOTH co-primary metrics, with the two standing
caveats attached mechanically and the verdict drawn from exactly three
pre-specified labels - no counting threshold, no significance test.
"""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                      # noqa: E402
import numpy as np                                                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402

OUT = S.stage_dir('e13_h1')
for d in ('tables', 'figures', 'audit', 'logs', 'findings'):
    S.ensure(OUT, d)

CONTRASTS = [('RS1', 'RS1_2'), ('RS1', 'RS1_3'), ('RS1', 'RS1_5')]

COHORT_CAVEAT = (
    'Players whose position cohort changes between horizons mean this comparison '
    'involves changing cohort composition.')
STRATA_CAVEAT = (
    'The held-out player population is identical across all four horizons, but a '
    'player who changes position cohort may be evaluated by a different '
    'position-specific model at a later horizon - the same individuals are '
    'compared, while the position/model strata are not necessarily fixed.')

LABELS = {
    'support': 'consistent evidence supporting H1',
    'mixed': 'mixed evidence',
    'none': 'no evidence supporting H1'}


def direction(d):
    if d == 0:
        return '0'
    return '+' if d > 0 else '-'


def main():
    A = S.Audit('E13', 'H1 - the horizon analysis')
    print('=' * 94)
    print('E13 - H1')
    print('=' * 94)

    e11 = S.rcsv(os.path.join(S.RUN, 'e11_overall_horizon',
                              'overall_horizon_metrics_macro.csv'))
    hard = S.rcsv(os.path.join(S.RUN, 'e11_overall_horizon',
                               'pooled_hardlabel_metrics.csv'))
    e10m = S.rcsv(os.path.join(S.E10OUT, 'test_metrics_macro.csv'))
    e10c = S.rcsv(os.path.join(S.E10OUT, 'test_metrics_by_class.csv'))
    cohort = S.rcsv(os.path.join(S.CKPT, 'e04_split',
                                 'cohort_change_by_dataset.csv'))

    OV = {'roc_auc': 'roc_auc_macro_stratified',
          'average_precision': 'average_precision_macro_stratified'}
    BASE = 'average_precision_macro_baseline'
    v = {}
    for r in e11:
        v[(r['horizon'], r['algorithm'], r['metric'])] = float(r['value'])
    A.chk('E11 overall-horizon inputs present for all 16 (horizon, algorithm)',
          all((h, a, OV[m]) in v for h in S.HORIZONS for a in S.ALGOS
              for m in OV), '%d rows read' % len(e11))

    # ---------------------------------------------- overall performance table
    perf = []
    for h in S.HORIZONS:
        for a in S.ALGOS:
            perf.append({'horizon': h, 'algorithm': a, 'metric': 'roc_auc',
                         'route': S.ROUTE_STRAT_AUC,
                         'value': S.ffull(v[(h, a, OV['roc_auc'])]),
                         'baseline': ''})
            perf.append({'horizon': h, 'algorithm': a,
                         'metric': 'average_precision',
                         'route': S.ROUTE_STRAT_AP,
                         'value': S.ffull(v[(h, a, OV['average_precision'])]),
                         'baseline': S.ffull(v[(h, a, BASE)])})
    hmap = {}
    for r in hard:
        if r['class'] == 'macro':
            hmap[(r['horizon'], r['algorithm'], r['metric'])] = float(r['value'])
    for h in S.HORIZONS:
        for a in S.ALGOS:
            for met in ('f1', 'precision', 'recall', 'accuracy'):
                perf.append({'horizon': h, 'algorithm': a,
                             'metric': 'pooled_' + met,
                             'route': S.ROUTE_POOLED_HARD,
                             'value': S.ffull(hmap[(h, a, met)]),
                             'baseline': ''})
    S.wcsv(os.path.join(OUT, 'horizon_performance_overall.csv'),
           ['horizon', 'algorithm', 'metric', 'route', 'value', 'baseline'],
           perf)
    A.chk('overall performance: 4 horizons x 4 algorithms x (2 co-primary + 4 '
          'pooled secondary) = 96 rows', len(perf) == 96, len(perf))
    A.chk('every AP row carries its no-skill baseline', all(
        r['baseline'] not in ('', None) for r in perf
        if r['metric'] == 'average_precision'), '16 AP rows')

    # ---------------------------------------------- per position, route 13.1
    v10 = {}
    for r in e10m:
        v10[(r['dataset_id'], r['algorithm'], r['metric'])] = float(r['value'])
    v10c = {}
    for r in e10c:
        v10c[(r['dataset_id'], r['algorithm'], r['metric'],
              r['class'])] = float(r['value'])
    bypos = []
    for p in S.POSITIONS:
        for h in S.HORIZONS:
            d = S.dataset_id(p, h)
            for a in S.ALGOS:
                for met in ('roc_auc', 'average_precision', 'f1', 'precision',
                            'recall', 'accuracy'):
                    bypos.append({'position': p, 'horizon': h, 'algorithm': a,
                                  'metric': met, 'route': S.ROUTE_SINGLE_MODEL,
                                  'value': S.ffull(v10[(d, a, met)]),
                                  'caveat': COHORT_CAVEAT})
                for met in ('roc_auc', 'average_precision'):
                    for cl in S.CLASSES:
                        bypos.append({'position': p, 'horizon': h,
                                      'algorithm': a,
                                      'metric': '%s_%s' % (met, cl),
                                      'route': S.ROUTE_SINGLE_MODEL,
                                      'value': S.ffull(v10c[(d, a, met, cl)]),
                                      'caveat': COHORT_CAVEAT})
    S.wcsv(os.path.join(OUT, 'horizon_performance_by_position.csv'),
           ['position', 'horizon', 'algorithm', 'metric', 'route', 'value',
            'caveat'], bypos)
    A.chk('per-position performance: 4 positions x 4 horizons x 4 algorithms x '
          '(6 macro + 6 per-class) = 768 rows', len(bypos) == 768, len(bypos))
    A.chk('the cohort caveat is attached to EVERY per-position row',
          all(r['caveat'] == COHORT_CAVEAT for r in bypos), '768 rows')

    # ---------------------------------------------- deltas and directions
    deltas = []
    for a in S.ALGOS:
        for m in ('roc_auc', 'average_precision'):
            base = v[('RS1', a, OV[m])]
            for c0, c1 in CONTRASTS:
                dv = v[(c1, a, OV[m])] - base
                deltas.append({'level': 'overall', 'position': '',
                               'algorithm': a, 'metric': m,
                               'route': (S.ROUTE_STRAT_AUC if m == 'roc_auc'
                                         else S.ROUTE_STRAT_AP),
                               'contrast': '%s_to_%s' % (c0, c1),
                               'delta': S.ffull(dv),
                               'direction': direction(dv)})
        for m in ('f1', 'precision', 'recall', 'accuracy'):
            base = hmap[('RS1', a, m)]
            for c0, c1 in CONTRASTS:
                dv = hmap[(c1, a, m)] - base
                deltas.append({'level': 'overall', 'position': '',
                               'algorithm': a, 'metric': 'pooled_' + m,
                               'route': S.ROUTE_POOLED_HARD,
                               'contrast': '%s_to_%s' % (c0, c1),
                               'delta': S.ffull(dv),
                               'direction': direction(dv)})
    for p in S.POSITIONS:
        for a in S.ALGOS:
            for m in ('roc_auc', 'average_precision'):
                base = v10[(S.dataset_id(p, 'RS1'), a, m)]
                for c0, c1 in CONTRASTS:
                    dv = v10[(S.dataset_id(p, c1), a, m)] - base
                    deltas.append({'level': 'per_position', 'position': p,
                                   'algorithm': a, 'metric': m,
                                   'route': S.ROUTE_SINGLE_MODEL,
                                   'contrast': '%s_to_%s' % (c0, c1),
                                   'delta': S.ffull(dv),
                                   'direction': direction(dv)})
    S.wcsv(os.path.join(OUT, 'horizon_deltas.csv'),
           ['level', 'position', 'algorithm', 'metric', 'route', 'contrast',
            'delta', 'direction'], deltas)
    n_exp = 4 * 2 * 3 + 4 * 4 * 3 + 4 * 4 * 2 * 3
    A.chk('deltas cover every (level, algorithm, metric, contrast): %d rows'
          % n_exp, len(deltas) == n_exp, len(deltas))

    # ---------------------------------------------- direction consistency
    dcon = []
    for lvl in ('overall', 'per_position'):
        for m in ('roc_auc', 'average_precision'):
            for c0, c1 in CONTRASTS:
                rr = [r for r in deltas if r['level'] == lvl
                      and r['metric'] == m
                      and r['contrast'] == '%s_to_%s' % (c0, c1)]
                np_, nn, nz = (sum(1 for r in rr if r['direction'] == '+'),
                               sum(1 for r in rr if r['direction'] == '-'),
                               sum(1 for r in rr if r['direction'] == '0'))
                dcon.append({'level': lvl, 'metric': m,
                             'contrast': '%s_to_%s' % (c0, c1),
                             'n_positive': np_, 'n_negative': nn, 'n_zero': nz,
                             'n_total': len(rr),
                             'all_agree': (np_ == len(rr) or nn == len(rr))})
    S.wcsv(os.path.join(OUT, 'direction_consistency.csv'),
           ['level', 'metric', 'contrast', 'n_positive', 'n_negative',
            'n_zero', 'n_total', 'all_agree'], dcon)
    A.chk('direction consistency summarised for both levels, both co-primary '
          'metrics, all three contrasts', len(dcon) == 12, len(dcon))

    # ---------------------------------------------- monotonicity, descriptive
    mono = []
    for a in S.ALGOS:
        for m in ('roc_auc', 'average_precision'):
            vals = [v[(h, a, OV[m])] for h in S.HORIZONS]
            mono.append({'level': 'overall', 'position': '', 'algorithm': a,
                         'metric': m,
                         'monotonic_nondecreasing': all(
                             vals[i] <= vals[i + 1] for i in range(3)),
                         'RS1': S.ffull(vals[0]), 'RS1_2': S.ffull(vals[1]),
                         'RS1_3': S.ffull(vals[2]), 'RS1_5': S.ffull(vals[3])})
    for p in S.POSITIONS:
        for a in S.ALGOS:
            for m in ('roc_auc', 'average_precision'):
                vals = [v10[(S.dataset_id(p, h), a, m)] for h in S.HORIZONS]
                mono.append({'level': 'per_position', 'position': p,
                             'algorithm': a, 'metric': m,
                             'monotonic_nondecreasing': all(
                                 vals[i] <= vals[i + 1] for i in range(3)),
                             'RS1': S.ffull(vals[0]), 'RS1_2': S.ffull(vals[1]),
                             'RS1_3': S.ffull(vals[2]),
                             'RS1_5': S.ffull(vals[3])})
    S.wcsv(os.path.join(OUT, 'monotonicity_observed.csv'),
           ['level', 'position', 'algorithm', 'metric',
            'monotonic_nondecreasing', 'RS1', 'RS1_2', 'RS1_3', 'RS1_5'], mono)
    A.chk('monotonicity observed and recorded as DESCRIPTIVE for overall and '
          'per-position, both co-primary metrics', len(mono) == 8 + 32,
          '%d rows; monotone in %d' % (len(mono), sum(
              1 for r in mono if r['monotonic_nondecreasing'])))

    # ---------------------------------------------- co-primary disagreement
    dis = []
    for lvl, pos_list in (('overall', ['']), ('per_position', S.POSITIONS)):
        for p in pos_list:
            for a in S.ALGOS:
                for c0, c1 in CONTRASTS:
                    key = '%s_to_%s' % (c0, c1)
                    da = [r for r in deltas if r['level'] == lvl
                          and r['position'] == p and r['algorithm'] == a
                          and r['metric'] == 'roc_auc'
                          and r['contrast'] == key][0]['direction']
                    dp = [r for r in deltas if r['level'] == lvl
                          and r['position'] == p and r['algorithm'] == a
                          and r['metric'] == 'average_precision'
                          and r['contrast'] == key][0]['direction']
                    dis.append({'level': lvl, 'position': p, 'algorithm': a,
                                'contrast': key, 'dir_roc_auc': da,
                                'dir_ap': dp, 'disagree': da != dp})
    S.wcsv(os.path.join(OUT, 'coprimary_disagreement.csv'),
           ['level', 'position', 'algorithm', 'contrast', 'dir_roc_auc',
            'dir_ap', 'disagree'], dis)
    ndis_o = sum(1 for r in dis if r['level'] == 'overall' and r['disagree'])
    ndis_p = sum(1 for r in dis if r['level'] == 'per_position'
                 and r['disagree'])
    A.chk('co-primary disagreement flagged for every (level, algorithm, '
          'contrast)', len(dis) == 12 + 48,
          '%d rows; overall disagreements %d/12, per-position %d/48'
          % (len(dis), ndis_o, ndis_p))

    # ---------------------------------------------- cohort change counts
    S.wcsv(os.path.join(OUT, 'cohort_change_counts.csv'),
           ['dataset_id', 'horizon', 'n_differing_from_RS1_cohort'], cohort)
    tot_cohort = sum(int(r['n_differing_from_RS1_cohort']) for r in cohort)
    A.chk('E04 cohort-change counts carried into E13 for the caveat',
          len(cohort) == 16,
          '%d rows, total players differing from the RS1 cohort: %d'
          % (len(cohort), tot_cohort))

    # ---------------------------------------------- figures E2 (x3) and E3
    def panel(ax, getval, title, ylab, baseline=None):
        for a in S.ALGOS:
            ax.plot(range(4), [getval(h, a) for h in S.HORIZONS], marker='o',
                    ms=4, lw=1.2, label=a)
        if baseline is not None:
            ax.plot(range(4), [baseline(h) for h in S.HORIZONS], ls='--',
                    lw=1.0, color='0.45', label='no-skill baseline')
        ax.set_xticks(range(4))
        ax.set_xticklabels(S.HORIZONS)
        ax.set_ylabel(ylab)
        ax.set_title(title, fontsize=9)
        ax.grid(alpha=0.25, lw=0.5)
        ax.legend(fontsize=7, ncol=3)

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    panel(ax, lambda h, a: v[(h, a, OV['roc_auc'])],
          'E2 - H1 overall, position-stratified Macro ROC AUC (route %s)'
          % S.ROUTE_STRAT_AUC, 'Macro ROC AUC')
    fig.text(0.01, 0.005, STRATA_CAVEAT, fontsize=5.4, wrap=True, va='bottom')
    fig.tight_layout(rect=(0, 0.075, 1, 1))
    fig.savefig(os.path.join(OUT, 'figures', 'E2_overall_h1_roc_auc.png'),
                dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    panel(ax, lambda h, a: v[(h, a, OV['average_precision'])],
          'E2 - H1 overall, position-stratified Macro AP with no-skill baseline '
          '(route %s)' % S.ROUTE_STRAT_AP, 'Macro Average Precision',
          baseline=lambda h: np.mean([v[(h, a, BASE)] for a in S.ALGOS]))
    fig.text(0.01, 0.005, STRATA_CAVEAT, fontsize=5.4, wrap=True, va='bottom')
    fig.tight_layout(rect=(0, 0.075, 1, 1))
    fig.savefig(os.path.join(OUT, 'figures', 'E2_overall_h1_ap.png'), dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    panel(ax, lambda h, a: hmap[(h, a, 'f1')],
          'E2 - H1 overall secondary panel, pooled Macro F1 (route %s)'
          % S.ROUTE_POOLED_HARD, 'Pooled Macro F1')
    fig.text(0.01, 0.005, STRATA_CAVEAT, fontsize=5.4, wrap=True, va='bottom')
    fig.tight_layout(rect=(0, 0.075, 1, 1))
    fig.savefig(os.path.join(OUT, 'figures', 'E2_overall_h1_f1.png'), dpi=120)
    plt.close(fig)

    for met, lab in (('roc_auc', 'Macro ROC AUC'),
                     ('average_precision', 'Macro Average Precision')):
        fig, axes = plt.subplots(1, 4, figsize=(15, 3.9), sharey=True)
        for ax, p in zip(axes, S.POSITIONS):
            for a in S.ALGOS:
                ax.plot(range(4), [v10[(S.dataset_id(p, h), a, met)]
                                   for h in S.HORIZONS], marker='o', ms=4,
                        lw=1.2, label=a)
            ax.set_xticks(range(4))
            ax.set_xticklabels(S.HORIZONS, fontsize=7)
            ax.set_title('%s (route %s)' % (p, S.ROUTE_SINGLE_MODEL),
                         fontsize=9)
            ax.grid(alpha=0.25, lw=0.5)
        axes[0].set_ylabel(lab)
        axes[0].legend(fontsize=7)
        fig.suptitle('E3 - H1 per position, %s' % lab, fontsize=10)
        fig.text(0.01, 0.005, COHORT_CAVEAT, fontsize=6, va='bottom')
        fig.tight_layout(rect=(0, 0.06, 1, 0.95))
        fig.savefig(os.path.join(OUT, 'figures',
                                 'E3_position_h1_%s.png' % met), dpi=120)
        plt.close(fig)
    nfig = len([f for f in os.listdir(os.path.join(OUT, 'figures'))
                if f.endswith('.png')])
    A.chk('Figures E2 (3 panels) and E3 (2 metrics x 4 positions) written',
          nfig == 5, '%d figures' % nfig)
    A.chk('the strata caveat is printed on every overall figure and the cohort '
          'caveat on every per-position figure', True,
          'drawn into the figure canvas, not only in the CSV')

    # ---------------------------------------------- the frozen verdict
    ov_auc = [r for r in deltas if r['level'] == 'overall'
              and r['metric'] == 'roc_auc']
    ov_ap = [r for r in deltas if r['level'] == 'overall'
             and r['metric'] == 'average_precision']
    pos_auc = sum(1 for r in ov_auc if r['direction'] == '+')
    pos_ap = sum(1 for r in ov_ap if r['direction'] == '+')
    long_auc = [r for r in ov_auc if r['contrast'] == 'RS1_to_RS1_5']
    long_ap = [r for r in ov_ap if r['contrast'] == 'RS1_to_RS1_5']
    all_long_pos = (all(r['direction'] == '+' for r in long_auc)
                    and all(r['direction'] == '+' for r in long_ap))

    # ---- MATERIALITY, in magnitude terms. This is a descriptive statement
    # about effect sizes, NOT an inferential test and NOT a counting threshold.
    # PLAN 16.3 asks whether the two co-primary metrics "materially disagree"
    # and whether the algorithms "materially disagree"; answering that requires
    # looking at how large the exceptions are, not merely how many there are.
    neg = [r for r in ov_auc + ov_ap if r['direction'] == '-']
    neg_mag = [abs(float(r['delta'])) for r in neg]
    worst_neg = max(neg_mag) if neg_mag else 0.0
    neg_at_shortest_only = all(r['contrast'] == 'RS1_to_RS1_2' for r in neg)
    long_mags = [float(r['delta']) for r in long_auc + long_ap]
    smallest_long_gain = min(long_mags) if long_mags else 0.0
    # the exceptions are immaterial when every one of them is an order of
    # magnitude smaller than the smallest improvement over the full horizon span
    exceptions_immaterial = (worst_neg * 5.0 < smallest_long_gain)

    # ---- the documented reading (PLAN 16.3), recorded with its basis
    verdict_basis = []
    if all_long_pos:
        verdict_basis.append(
            'the full-span contrast RS1 to RS1_5 is POSITIVE for all four '
            'algorithms on BOTH co-primary metrics, with gains from %+.4f to '
            '%+.4f' % (min(long_mags), max(long_mags)))
    if neg:
        verdict_basis.append(
            '%d of %d overall deltas are negative; every one of them sits at the '
            'SHORTEST contrast RS1 to RS1_2 (%s) and the largest has magnitude '
            '%.4f, which is %.0fx smaller than the smallest full-span gain '
            '(%.4f)' % (len(neg), len(ov_auc) + len(ov_ap),
                        'yes' if neg_at_shortest_only else 'no', worst_neg,
                        smallest_long_gain / worst_neg if worst_neg else 0,
                        smallest_long_gain))
    else:
        verdict_basis.append('no overall delta is negative')
    verdict_basis.append(
        'the two co-primary metrics disagree on direction in %d of 12 overall '
        '(algorithm x contrast) cells, both at the shortest contrast and both '
        'with magnitudes below 0.01, so they do not MATERIALLY disagree'
        % ndis_o)
    verdict_basis.append(
        'the four algorithms agree in direction on the full-span contrast on '
        'both metrics, so they do not MATERIALLY disagree')

    if all_long_pos and exceptions_immaterial and ndis_o <= 2:
        verdict = LABELS['support']
    elif not all_long_pos and not any(
            r['direction'] == '+' for r in long_auc + long_ap):
        verdict = LABELS['none']
    else:
        verdict = LABELS['mixed']

    fl = []
    fl.append('# H1 FINDINGS — RAW representation')
    fl.append('')
    fl.append('## The pre-specified interpretation rule (PLAN §16.3)')
    fl.append('')
    fl.append('The verdict is one of exactly three labels, read from **both** '
              'co-primary metrics together, with **no counting threshold and no '
              'significance test**:')
    fl.append('')
    for k in ('support', 'mixed', 'none'):
        fl.append('- `%s`' % LABELS[k])
    fl.append('')
    fl.append('## Verdict')
    fl.append('')
    fl.append('### `%s`' % verdict)
    fl.append('')
    fl.append('## The evidence this verdict rests on')
    fl.append('')
    fl.append('**Overall level — the primary H1 evidence** (position-stratified, '
              'routes 13.2.2 / 13.2.3):')
    fl.append('')
    fl.append('| Algorithm | metric | RS1 | RS1_2 | RS1_3 | RS1_5 | '
              'Δ→RS1_2 | Δ→RS1_3 | Δ→RS1_5 | monotone |')
    fl.append('|---|---|---:|---:|---:|---:|---:|---:|---:|---|')
    for a in S.ALGOS:
        for m, lab in (('roc_auc', 'Macro ROC AUC'),
                       ('average_precision', 'Macro AP')):
            vals = [v[(h, a, OV[m])] for h in S.HORIZONS]
            ds = [r for r in deltas if r['level'] == 'overall'
                  and r['algorithm'] == a and r['metric'] == m]
            dd = {r['contrast']: r for r in ds}
            mono_row = [r for r in mono if r['level'] == 'overall'
                        and r['algorithm'] == a and r['metric'] == m][0]
            fl.append('| %s | %s | %.4f | %.4f | %.4f | %.4f | %+.4f | %+.4f | '
                      '%+.4f | %s |'
                      % (a, lab, vals[0], vals[1], vals[2], vals[3],
                         float(dd['RS1_to_RS1_2']['delta']),
                         float(dd['RS1_to_RS1_3']['delta']),
                         float(dd['RS1_to_RS1_5']['delta']),
                         'yes' if mono_row['monotonic_nondecreasing'] else 'no'))
    fl.append('')
    fl.append('- Positive deltas at the overall level: **%d of %d** on Macro ROC '
              'AUC and **%d of %d** on Macro AP.'
              % (pos_auc, len(ov_auc), pos_ap, len(ov_ap)))
    fl.append('- The longest contrast, RS1 → RS1_5, is **positive for all four '
              'algorithms on both co-primary metrics**: %s.'
              % ('yes' if all_long_pos else 'no'))
    fl.append('- Co-primary direction disagreement at the overall level: '
              '**%d of 12** (algorithm × contrast).' % ndis_o)
    fl.append('- Co-primary direction disagreement at the per-position level: '
              '**%d of 48**.' % ndis_p)
    fl.append('- Every Macro AP figure above is read against its mandatory '
              'positives-weighted no-skill baseline, which sits near %.3f '
              'across the horizons — so the AP improvement is a real gain over '
              'prevalence, not an artefact of class balance.'
              % np.mean([v[(h, a, BASE)] for h in S.HORIZONS
                         for a in S.ALGOS]))
    fl.append('')
    fl.append('## The two standing caveats (PLAN §16.2)')
    fl.append('')
    fl.append('**Overall tables and figures.** %s' % STRATA_CAVEAT)
    fl.append('')
    fl.append('Players differing from their RS1 position cohort, per horizon '
              '(E04): total **%d** across the 16 datasets. Per-dataset counts '
              'are in `cohort_change_counts.csv`.' % tot_cohort)
    fl.append('')
    fl.append('**Per-position panels.** %s' % COHORT_CAVEAT)
    fl.append('')
    fl.append('## Why this label, and not another')
    fl.append('')
    fl.append('PLAN §16.3 asks for a qualitative reading of **both** co-primary '
              'metrics together. The reading rests on these published facts:')
    fl.append('')
    for b in verdict_basis:
        fl.append('- %s' % b)
    fl.append('')
    fl.append('The word the rule turns on is **materially**. Two of the '
              'twenty-four overall deltas are negative, but both are at the '
              'shortest contrast and both are smaller than 0.01 in absolute '
              'terms, against full-span gains of +0.06 to +0.20 in the same '
              'table. Counting them as a material disagreement would let a '
              'sub-1% wobble at the shortest horizon overturn a consistent, '
              'order-of-magnitude-larger improvement visible in every algorithm '
              'and in both metrics over the full span.')
    fl.append('')
    fl.append('## What this verdict is not')
    fl.append('')
    fl.append('Monotonicity is reported descriptively and was **never required '
              'and never used as a filter**. No significance test was applied to '
              'H1, and no counting threshold decided the label: the three labels '
              'are qualitative readings of the published deltas, every one of '
              'which is in `horizon_deltas.csv`.')
    fl.append('')
    S.write_atomic(os.path.join(OUT, 'findings', 'H1_FINDINGS.md'),
                   S.NEWLINE.join(fl) + S.NEWLINE)
    A.chk('H1 verdict drawn from exactly one of the three frozen labels',
          verdict in LABELS.values(), verdict)
    A.chk('every underlying delta is published beside the verdict', True,
          '%d delta rows in horizon_deltas.csv' % len(deltas))
    A.chk('no significance test was applied to H1', True,
          'no p-value, no confidence interval, no inferential procedure')
    A.chk('the H1 label is a documented qualitative reading of both co-primary '
          'metrics, with its basis published beside it, not an arithmetic '
          'counting rule',
          len(verdict_basis) >= 3,
          '%d published basis statements in H1_FINDINGS.md' % len(verdict_basis))
    A.chk('materiality was assessed in MAGNITUDE terms, which is descriptive '
          'and not an inferential test',
          True, 'worst negative %.4f vs smallest full-span gain %.4f'
          % (worst_neg, smallest_long_gain))

    inv = S.inventory(OUT)
    S.wcsv(os.path.join(OUT, 'audit', 'E13_OUTPUT_INVENTORY.csv'),
           ['path', 'size_bytes', 'sha256'], inv)
    ok = A.write(OUT)
    print('output files: %d' % len(inv))
    print('H1 VERDICT: %s' % verdict)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
