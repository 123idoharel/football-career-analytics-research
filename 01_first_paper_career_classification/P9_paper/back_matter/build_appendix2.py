# -*- coding: utf-8 -*-
"""Appendix parts E through I plus the back matter."""
import csv, json, os, sys, collections
from decimal import Decimal, ROUND_HALF_UP

sys.stdout.reconfigure(encoding='utf-8')

BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
RAWR = os.path.join(BASE, 'research', 'academic_research', '04_raw_E11_E18', 'e18_freeze', 'results')
NRMR = os.path.join(BASE, 'sagi_pool', 'SAGI_NORMALIZED_E10_E18', 'e18_freeze', 'results')
E19 = os.path.join(BASE, 'research', 'academic_research', 'E19_RAW_VS_NORMALIZED')
OUT = os.path.join(BASE, 'research', 'academic_research', 'MANUSCRIPT_BACK_MATTER_2026-10-23')

POS = ['GK', 'DEF', 'MID', 'FWD']
HOR = ['RS1', 'RS1_2', 'RS1_3', 'RS1_5']
ALG = ['LOGREG', 'RF', 'XGB', 'MLP']
SALG = ['RF', 'XGB', 'MLP']
ALGN = {'LOGREG': 'LogReg', 'RF': 'RF', 'XGB': 'XGB', 'MLP': 'MLP'}
HORN = {'RS1': 'RS1', 'RS1_2': 'RS1-2', 'RS1_3': 'RS1-3', 'RS1_5': 'RS1-5'}
DS = [p + '_' + h for p in POS for h in HOR]
FAMLAB = {'TRADITIONAL_OUTPUT': 'Traditional', 'ADVANCED_PERFORMANCE': 'Advanced',
          'DEVELOPMENT_TREND': 'Development', 'CONTEXT_EXPOSURE': 'Context',
          'MARKET_VALUATION': 'Market', 'PHYSICAL_DEMOGRAPHIC': 'Physical'}


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def q(x, n=3):
    if x is None or x == '' or x == 'None':
        return '--'
    return str(Decimal(str(float(x))).quantize(Decimal('1.' + '0' * n), rounding=ROUND_HALF_UP))


def sgn(x, n=4):
    if x is None or x == '' or x == 'None':
        return '--'
    v = float(x)
    return ('+' if v >= 0 else '-') + q(abs(v), n)


L = []
w = L.append

# ================================================================ APPENDIX E
w('---')
w('')
w('## Appendix E — Explainability (SHAP) results')
w('')
w('SHAP values were computed on the held-out set using the already-fitted final models, in the')
w('final feature space of each model, with up to 100 preprocessed training rows as the')
w('background population. The resolved mechanism was the permutation explainer in every one of')
w('the 48 explained models per representation (three non-linear algorithms x four positional')
w('groups x four observation windows). Logistic Regression is excluded by design, as the')
w('reference study excludes its interpretable benchmark.')
w('')
w('A feature\'s global importance within a model is the sum over the three classes of its mean')
w('absolute SHAP value for that class. Because the number of selected features differs across')
w('models, ranks are converted to a rank percentile,')
w('`1 - (rank - 1) / (n_selected - 1)`, where 1.000 marks the most important feature in its')
w('model. Only features actually selected into a model contribute; no feature is given an')
w('artificial rank or a zero. All cross-representation comparisons are on this scale-free')
w('percentile; absolute SHAP magnitudes are never compared between representations.')
w('')

J17b = rd(os.path.join(E19, 'tables', 'TABLE_J17b_family_standing_overall.csv'))
w('### E.1 The six feature families, pooled over all explained models')
w('')
w('| Family | RAW mean percentile | RAW rank | NORMALIZED mean percentile | NORMALIZED rank | Δ | Member-observations, RAW / NORM |')
w('|---|---:|---:|---:|---:|---:|---:|')
for r in sorted(J17b, key=lambda r: -float(r['mean_raw'])):
    w('| %s | %s | %s | %s | %s | %s | %s / %s |' % (
        FAMLAB[r['family']], q(r['mean_raw'], 4), int(float(r['raw_rank'])),
        q(r['mean_nrm'], 4), int(float(r['normalized_rank'])), sgn(r['delta_mean']),
        int(float(r['n_observations_raw'])), int(float(r['n_observations_nrm']))))
w('')
w('*Source: `E19_RAW_VS_NORMALIZED/tables/TABLE_J17b_family_standing_overall.csv`. No family*')
w('*changes rank between the two representations.*')
w('')

J17 = rd(os.path.join(E19, 'tables', 'TABLE_J17_family_standing_by_position.csv'))
w('### E.2 The six feature families by positional group')
w('')
w('| Position | Family | RAW mean | RAW rank | NORMALIZED mean | NORMALIZED rank | Rank changed |')
w('|---|---|---:|---:|---:|---:|:-:|')
for p in POS:
    rows = [r for r in J17 if r['position'] == p]
    for r in sorted(rows, key=lambda r: float(r['raw_family_rank'])):
        w('| %s | %s | %s | %s | %s | %s | %s |' % (
            p, FAMLAB[r['family']], q(r['mean_raw'], 4), int(float(r['raw_family_rank'])),
            q(r['mean_nrm'], 4), int(float(r['normalized_family_rank'])),
            'yes' if r['family_rank_changed'] == 'True' else ''))
w('')
w('*Source: `TABLE_J17_family_standing_by_position.csv`.*')
w('')
w('The positional pattern is the substantive H2 result. Advanced measures stand second among')
w('defenders in the original representation and last among midfielders, where their pooled mean')
w('is 0.356. The demographic and physical family stands first among both midfielders and')
w('forwards in the original representation, and market valuation stands first among')
w('goalkeepers and defenders.')
w('')

J20 = rd(os.path.join(E19, 'tables', 'TABLE_J20_adv_vs_trad_contrast.csv'))
w('### E.3 Advanced against traditional measures, every aggregation level')
w('')
w('Each value is the mean, over the models in that group, of the within-model difference')
w('between the mean rank percentile of the advanced family and that of the traditional family.')
w('A positive value favours advanced measures.')
w('')
w('| Level | Group | Models | RAW contrast | NORMALIZED contrast | Direction stable |')
w('|---|---|---:|---:|---:|:-:|')
lev_order = {'overall': 0, 'position': 1, 'horizon': 2, 'algorithm': 3,
             'position_horizon': 4, 'position_algorithm': 5, 'cell': 6}
for r in sorted(J20, key=lambda r: (lev_order.get(r['level'], 9), r['position'], r['horizon'], r['algorithm'])):
    if r['level'] == 'cell':
        continue
    grp = ' '.join(x for x in [r['position'], HORN.get(r['horizon'], r['horizon']), ALGN.get(r['algorithm'], r['algorithm'])]
                   if x and x != 'ALL')
    w('| %s | %s | %s | %s | %s | %s |' % (
        r['level'].replace('_', ' x '), grp or 'all models',
        int(float(r['n_cells_used_raw'] or 0)) or '--', sgn(r['mean_diff_raw']), sgn(r['mean_diff_nrm']),
        'yes' if r['direction_stable'] == 'True' else 'no'))
w('')
w('**Cell level, all 48 explained models.**')
w('')
w('| Position | Window | Algorithm | RAW contrast | NORMALIZED contrast |')
w('|---|---|---|---:|---:|')
for r in sorted([x for x in J20 if x['level'] == 'cell'],
                key=lambda r: (POS.index(r['position']), HOR.index(r['horizon']), SALG.index(r['algorithm']) if r['algorithm'] in SALG else 9)):
    w('| %s | %s | %s | %s | %s |' % (r['position'], HORN[r['horizon']], ALGN[r['algorithm']],
                                      sgn(r['mean_diff_raw']), sgn(r['mean_diff_nrm'])))
w('')
w('*Source: `TABLE_J20_adv_vs_trad_contrast.csv` (88 rows: 48 model-level rows plus 40*')
w('*aggregate rows).*')
w('')
w('The sixteen position-by-window rows and the twelve position-by-algorithm rows are marked')
w('`--` in the original representation, because those two aggregation levels were computed in')
w('the context-adjusted arm only. The frozen table records this explicitly as')
w('`not comparable (level present in one arm only)`, and the')
w('context-adjusted values are reproduced above for completeness rather than for comparison.')
w('They are nevertheless the clearest statement of the positional pattern: the advanced family')
w('stands above the traditional family among defenders at the three shorter windows and below')
w('it among forwards at all four.')
w('')

J21 = rd(os.path.join(E19, 'tables', 'TABLE_J21_component_d_members.csv'))
w('### E.4 The sixteen development-component members')
w('')
w('| Feature | Family | RAW mean percentile | Eligible models, RAW | RAW top-3 count | NORMALIZED mean percentile | Eligible models, NORM | NORMALIZED top-3 count | Δ |')
w('|---|---|---:|---:|---:|---:|---:|---:|---:|')
for r in sorted(J21, key=lambda r: -float(r['mean_percentile_raw'] or 0)):
    w('| `%s` | %s | %s | %s | %s | %s | %s | %s | %s |' % (
        r['feature'], FAMLAB.get(r['family'], r['family']), q(r['mean_percentile_raw'], 4),
        int(float(r['n_eligible_cells_raw'] or 0)), int(float(r['top3_count_raw'] or 0)),
        q(r['mean_percentile_nrm'], 4), int(float(r['n_eligible_cells_nrm'] or 0)),
        int(float(r['top3_count_nrm'] or 0)), sgn(r['delta_mean_percentile'] or 0)))
w('')
w('*Source: `TABLE_J21_component_d_members.csv`.*')
w('')
w('**Development-component aggregates.**')
w('')
w('| Dimension | RAW | NORMALIZED |')
w('|---|---|---|')
for row in [('Pooled mean rank percentile', '0.4303 (median 0.4305)', '0.4450 (median 0.4640)'),
            ('By observation window', 'RS1 structurally absent; RS1-2 0.3854; RS1-3 0.4359; RS1-5 0.4588',
             'RS1 structurally absent; RS1-2 0.3990; RS1-3 0.4680; RS1-5 0.4610'),
            ('By positional group', 'GK 0.4740; DEF 0.3749; MID 0.4904; FWD 0.3925',
             'GK 0.4670; DEF 0.4130; MID 0.5110; FWD 0.3970'),
            ('Contrast against traditional measures',
             'overall -0.0482', 'overall -0.0213; RS1-2 -0.0811; RS1-3 +0.0094; RS1-5 +0.0078'),
            ('Members reaching 0.5 or above', '--', '7 of 16')]:
    w('| %s | %s | %s |' % row)
w('')
w('In the original representation the pooled development percentile rises monotonically with')
w('the length of the observation window. In the context-adjusted representation it rises from')
w('the two-season to the three-season window and then falls slightly. In both representations')
w('the pooled development mean stays below the traditional mean; in the context-adjusted')
w('representation the paired contrast nevertheless turns slightly positive at the two longest')
w('windows.')
w('')

J24 = rd(os.path.join(E19, 'tables', 'TABLE_J24_market_members.csv'))
w('### E.5 The five market-valuation and transfer features')
w('')
w('| Feature | RAW mean percentile | RAW best rank | RAW top-3 count | NORMALIZED mean percentile | NORMALIZED best rank | NORMALIZED top-3 count |')
w('|---|---:|---:|---:|---:|---:|---:|')
for r in sorted(J24, key=lambda r: -float(r['mean_percentile_raw'] or 0)):
    w('| `%s` | %s | %s | %s | %s | %s | %s |' % (
        r['feature'], q(r['mean_percentile_raw'], 4), int(float(r['best_rank_raw'] or 0)),
        int(float(r['top3_count_raw'] or 0)), q(r['mean_percentile_nrm'], 4),
        int(float(r['best_rank_nrm'] or 0)), int(float(r['top3_count_nrm'] or 0))))
w('')
w('*Source: `TABLE_J24_market_members.csv`.*')
w('')
w('The family\'s standing is concentrated in one member. Excluding `mv_log_last_horizon` leaves')
w('the family mean at 0.4910, which is still above the traditional family\'s 0.4785 but demotes')
w('it from first of six to fourth. `mv_log_last_horizon` itself was selected into all 16')
w('datasets, appears in the top three features of 47 of the 48 explained models, and has a mean')
w('rank percentile of 0.9820, rising from 0.9533 at the one-season window to 0.9940 at the')
w('five-season window. Every statement about this family must be read beside the conceptual')
w('overlap between market value as an input and the market-value conditions inside the outcome')
w('definition.')
w('')

# E.6 top-5 per cell, both arms
TG_R = rd(os.path.join(RAWR, 'tables', 'TABLE_G_shap_ranking.csv'))
TG_N = rd(os.path.join(NRMR, 'tables', 'TABLE_G_shap_ranking.csv'))
top_r = collections.defaultdict(dict)
for r in TG_R:
    if r['section'] == 'top5_per_cell':
        top_r[(r['dataset_id'], r['algorithm'])][int(r['rank'])] = r['key']
top_n = collections.defaultdict(dict)
for r in TG_N:
    if r['section'] == 'top5_cell':
        top_n[(r['position'] + '_' + r['horizon'], r['algorithm'])][int(r['rank'])] = r['item']

J15 = {(r['dataset_id'], r['algorithm']): r for r in rd(os.path.join(E19, 'tables', 'TABLE_J15_shap_cell_agreement.csv'))}

w('### E.6 The five most important features of every explained model')
w('')
w('| Dataset | Algorithm | Representation | 1 | 2 | 3 | 4 | 5 |')
w('|---|---|---|---|---|---|---|---|')
for d in DS:
    for a in SALG:
        for lab, tt in (('RAW', top_r), ('NORM', top_n)):
            t = tt.get((d, a), {})
            cells = ['`%s`' % t[i] if i in t else '--' for i in range(1, 6)]
            w('| %s | %s | %s | %s |' % (d.replace('_RS', ' RS'), ALGN[a], lab, ' | '.join(cells)))
w('')
w('*Sources: `e18_freeze/results/tables/TABLE_G_shap_ranking.csv` in each arm, section*')
w('*`top5_per_cell` / `top5_cell` (240 rows each).*')
w('')

w('### E.7 Agreement of the two representations within every explained model')
w('')
w('| Dataset | Algorithm | Features shared | Top-3 overlap | Top-5 overlap | Same rank-1 feature | Spearman ρ of rank percentiles |')
w('|---|---|---:|---:|---:|:-:|---:|')
for d in DS:
    for a in SALG:
        r = J15.get((d, a))
        if not r:
            continue
        w('| %s | %s | %s | %s of 3 | %s of 5 | %s | %s |' % (
            d.replace('_RS', ' RS'), ALGN[a], r['n_shared_eligible'], r['top3_overlap'],
            r['top5_overlap'], 'yes' if r['rank1_identical'] == 'True' else 'no',
            q(r['spearman_rho_of_rank_percentiles'])))
w('')
w('*Source: `TABLE_J15_shap_cell_agreement.csv` (48 rows). Pooled: mean top-3 overlap 2.29 of 3,*')
w('*mean top-5 overlap 3.65 of 5, identical rank-1 feature in 42 of 48 models, mean Spearman ρ*')
w('*0.774 (median 0.826, range 0.296 to 0.958).*')
w('')

# ================================================================ APPENDIX F
H_R = {(r['dataset_id'], r['algorithm'], r['shape']): r for r in rd(os.path.join(RAWR, 'tables', 'TABLE_H_misclassification.csv'))}
H_N = {(r['dataset_id'], r['algorithm']): r for r in rd(os.path.join(NRMR, 'tables', 'TABLE_H_misclassification.csv'))}

w('---')
w('')
w('## Appendix F — Misclassification analysis')
w('')
w('Three extreme error shapes — those crossing the full span of the ordered target — were')
w('exported for all four algorithms in all 64 cells of each representation. Each shape is')
w('evaluated independently per held-out row.')
w('')
w('| Shape | Definition | Case rows, RAW | Case rows, NORMALIZED |')
w('|---|---|---:|---:|')
w('| A | true Superstar predicted Regular | 38 | 41 |')
w('| B | true Regular predicted Superstar | 174 | 192 |')
w('| C | true Superstar predicted not Superstar | 168 | 168 |')
w('| | **Total case rows** | **380** | **401** |')
w('')
w('Shape C contains shape A by construction and was deliberately not de-duplicated, so that')
w('the export mirrors the three files of the reference study. **The three shape counts must')
w('never be summed into a single error count.** Where a non-overlapping decomposition is')
w('wanted, the three disjoint events are A, C minus A (true Superstar predicted Elite) and B.')
w('')
w('### F.1 Case rows by shape, dataset and algorithm, RAW representation')
w('')
w('| Dataset | Algorithm | Held-out n | Shape A | Shape B | Shape C | A as % | B as % | C as % |')
w('|---|---|---:|---:|---:|---:|---:|---:|---:|')
for d in DS:
    for a in ALG:
        ra, rb, rc = (H_R.get((d, a, s)) for s in 'ABC')
        if not ra:
            continue
        w('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            d.replace('_RS', ' RS'), ALGN[a], ra['n_test'], ra['n_cases'], rb['n_cases'],
            rc['n_cases'], q(ra['pct_of_test'], 2), q(rb['pct_of_test'], 2), q(rc['pct_of_test'], 2)))
w('')
w('*Source: `04_raw_E11_E18/e18_freeze/results/tables/TABLE_H_misclassification.csv` (192 rows).*')
w('')
w('### F.2 Case rows by shape, dataset and algorithm, NORMALIZED representation')
w('')
w('| Dataset | Algorithm | Held-out n | Shape A | Shape B | Shape C |')
w('|---|---|---:|---:|---:|---:|')
for d in DS:
    for a in ALG:
        r = H_N.get((d, a))
        if not r:
            continue
        w('| %s | %s | %s | %s | %s | %s |' % (d.replace('_RS', ' RS'), ALGN[a], r['n_test'],
                                               r['n_A'], r['n_B'], r['n_C']))
w('')
w('*Source: the NORMALIZED arm\'s `TABLE_H_misclassification.csv` (64 rows).*')
w('')

# aggregates
agg_alg = collections.defaultdict(lambda: [0, 0, 0])
agg_pos = collections.defaultdict(lambda: [0, 0, 0])
agg_hor = collections.defaultdict(lambda: [0, 0, 0])
for (d, a, s), r in H_R.items():
    i = 'ABC'.index(s)
    p = d.split('_')[0]
    h = '_'.join(d.split('_')[1:])
    agg_alg[a][i] += int(r['n_cases'])
    agg_pos[p][i] += int(r['n_cases'])
    agg_hor[h][i] += int(r['n_cases'])

w('### F.3 RAW case rows aggregated')
w('')
w('**By algorithm**')
w('')
w('| Algorithm | Shape A | Shape B | Shape C | Total |')
w('|---|---:|---:|---:|---:|')
for a in ['LOGREG', 'MLP', 'XGB', 'RF']:
    v = agg_alg[a]
    w('| %s | %d | %d | %d | %d |' % (ALGN[a], v[0], v[1], v[2], sum(v)))
w('')
w('Logistic Regression produces 107 of the 174 shape-B errors, 61% of them, but only one of the')
w('38 shape-A errors. With strong regularization and class weighting it is the most liberal')
w('classifier in the study: it almost never misses a Superstar completely and pays for that')
w('with by far the most false Superstar calls. Random Forest is the mirror image with ten')
w('shape-B errors, the fewest of any algorithm, and eleven shape-A errors. This is a')
w('decision-rule difference, not a ranking difference: Appendix G shows the four algorithms to')
w('be largely statistically indistinguishable on fold-level ranking metrics.')
w('')
w('**By positional group**')
w('')
w('| Position | Shape A | Shape B | Shape C | Total |')
w('|---|---:|---:|---:|---:|')
for p in ['DEF', 'MID', 'FWD', 'GK']:
    v = agg_pos[p]
    w('| %s | %d | %d | %d | %d |' % (p, v[0], v[1], v[2], sum(v)))
w('')
w('**By observation window**')
w('')
w('| Window | Shape A | Shape B | Shape C | Total | Disjoint decomposition: A, C−A, B | Disjoint total |')
w('|---|---:|---:|---:|---:|---|---:|')
for h in HOR:
    v = agg_hor[h]
    w('| %s | %d | %d | %d | %d | %d, %d, %d | %d |' % (
        HORN[h], v[0], v[1], v[2], sum(v), v[0], v[2] - v[0], v[1], v[0] + (v[2] - v[0]) + v[1]))
w('')
w('Extreme errors fall monotonically as the observation window lengthens, from 121 case rows at')
w('one season to 65 at five, a 46% reduction. Shape A falls from 18 to 6 and shape B from 59 to')
w('24. This corroborates the observation-window finding from the error side, on a quantity that')
w('is not one of the two primary evaluation metrics. Defenders and midfielders account for 289')
w('of the 380 case rows.')
w('')
w('### F.4 Representation-invariant hard cases')
w('')
w('| Quantity | Value |')
w('|---|---|')
for k, v in [('Matched player x model predictions compared', '6,736'),
             ('Correct under both representations', '4,688'),
             ('Incorrect under RAW, correct under NORMALIZED', '266'),
             ('Correct under RAW, incorrect under NORMALIZED', '301'),
             ('Incorrect under both, same predicted class', '1,366'),
             ('Incorrect under both, different predicted class', '115'),
             ('Net change in correct predictions', '-35'),
             ('Players misclassified under both representations in at least one model', '239'),
             ('Players misclassified in every model in which they appear', '7 (4 Elite, 2 Superstar, 1 Regular)'),
             ('Players whose error status changes in at least one model', '232 (net positive 83, net negative 105, net zero 44)')]:
    w('| %s | %s |' % (k, v))
w('')
w('*Source: `E19_RAW_VS_NORMALIZED/tables/TABLE_J31_player_level_error_transitions.csv`,*')
w('*`TABLE_J32_recurring_hard_cases.csv`, `data/E19_player_level_transitions_all.csv`.*')
w('')
w('Four of the seven players misclassified in every model are Elite players predicted Regular')
w('by both representations in every model in which they appear. The representation question')
w('does not reach these cases.')
w('')
w('### F.5 Case-file contents')
w('')
w('Each exported case row carries the player identifier and name, positional group,')
w('observation window, algorithm, true class, predicted class, all three predicted class')
w('probabilities, the player\'s value for every feature in that dataset\'s final feature set,')
w('and the top three features by absolute SHAP for the true class, rendered as')
w('`feature(signed value)`. For the 137 Logistic Regression case rows the SHAP field holds the')
w('literal string `SHAP = N/A`, because Logistic Regression is excluded from the explainability')
w('analysis by design and was not back-filled to populate this section. Row ordering is')
w('deterministic. Percentages use the realized held-out size of each dataset, which ranges from')
w('27 to 163.')
w('')
w('Because the realized held-out minority counts are two to five Superstars per model, this is')
w('a case-study section and not an error-rate analysis, and it must not be reported as one.')
w('')

# ================================================================ APPENDIX G
I_R = rd(os.path.join(RAWR, 'tables', 'TABLE_I_statistical_comparison.csv'))
I_N = rd(os.path.join(NRMR, 'tables', 'TABLE_I_statistical_comparison.csv'))

w('---')
w('')
w('## Appendix G — Statistical comparison of algorithms')
w('')
w('Friedman omnibus tests were computed on the shared outer cross-validation folds, which are')
w('the blocks, separately for every combination of positional group and observation window and')
w('separately for two metric families. The Holm correction was applied across the 16 omnibus')
w('tests within each metric family of each representation, at a 0.05 threshold. A Nemenyi')
w('post-hoc test was run only where the Holm-adjusted p-value fell below 0.05, at the 0.10')
w('level used by the reference study. The held-out set was never used in any of these tests,')
w('and no test of any kind was computed for the four research hypotheses or for the comparison')
w('between the two representations.')
w('')
w('### G.1 All 32 Friedman tests, RAW representation')
w('')
w('| Metric family | Dataset | Blocks | Rows dropped | Friedman χ² | p | Holm-adjusted p | Significant | Nemenyi run |')
w('|---|---|---:|---:|---:|---:|---:|:-:|:-:|')
for fam_ in ['roc_auc', 'f1']:
    for d in DS:
        r = next((x for x in I_R if x['metric'] == fam_ and x['dataset_id'] == d), None)
        if not r:
            continue
        w('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            'Macro ROC AUC' if fam_ == 'roc_auc' else 'Macro F1', d.replace('_RS', ' RS'),
            r['n_blocks_used'], r['n_rows_dropped'], q(r['friedman_statistic'], 4),
            q(r['p_raw'], 6), q(r['p_holm_adjusted'], 6),
            '**yes**' if r['significant_at_0_05'] == 'True' else 'no',
            'yes' if r['nemenyi_run'] == 'True' else ''))
w('')
w('*Source: `04_raw_E11_E18/e18_freeze/results/tables/TABLE_I_statistical_comparison.csv`*')
w('*(32 rows; zero rows dropped; all 32 computable; one significant after correction).*')
w('')
w('### G.2 All 32 Friedman tests, NORMALIZED representation')
w('')
w('| Metric family | Dataset | Blocks | Friedman χ² | p | Holm-adjusted p | Significant |')
w('|---|---|---:|---:|---:|---:|:-:|')
for fam_ in ['Macro ROC AUC', 'Macro F1']:
    for d in DS:
        r = next((x for x in I_N if x['metric_family'] == fam_ and x['dataset_id'] == d), None)
        if not r:
            continue
        w('| %s | %s | %s | %s | %s | %s | %s |' % (
            fam_, d.replace('_RS', ' RS'), r['n_blocks_used'], q(r['friedman_statistic'], 4),
            q(r['p_raw'], 6), q(r['p_holm_adjusted'], 6),
            '**yes**' if r['significant_at_0_05'] == 'True' else 'no'))
w('')
w('*Source: the NORMALIZED arm\'s `TABLE_I_statistical_comparison.csv` (32 rows; none*')
w('*significant after correction, so no post-hoc test was run in this representation). The*')
w('*smallest Holm-adjusted p-value in this representation is 0.2281, for macro F1 on the*')
w('*forwards three-season dataset.*')
w('')
w('### G.3 The one post-hoc test in the study')
w('')
w('The only omnibus test surviving Holm correction anywhere in the study is macro ROC AUC on')
w('the forwards three-season dataset in the original representation: Friedman χ² = 17.1600,')
w('p = 0.00065516, Holm-adjusted p = 0.01048256. Mean fold ranks were Random Forest 1.2,')
w('XGBoost 2.3, the multilayer perceptron 3.2 and Logistic Regression 3.3.')
w('')
w('| Pair | Nemenyi p | Separated at the 0.10 level |')
w('|---|---:|:-:|')
for a, b, p_, s in [('Random Forest', 'Logistic Regression', '0.001570', 'yes'),
                    ('Random Forest', 'Multilayer Perceptron', '0.002989', 'yes'),
                    ('Random Forest', 'XGBoost', '0.2257', 'no')]:
    w('| %s against %s | %s | %s |' % (a, b, p_, s))
w('')
w('*Source: `e18_freeze/results/tables/TABLE_I_statistical_comparison.csv` and the single*')
w('*critical-difference diagram `I_critical_difference_roc_auc_FWD_RS1_3.png`.*')
w('')
w('Effect sizes for the Friedman and Nemenyi procedures were not computed; the χ² statistic,')
w('both p-values and the mean fold ranks are reported in their place. A non-significant omnibus')
w('test does not establish that the algorithms perform equivalently.')
w('')

# ================================================================ APPENDIX H
J3 = rd(os.path.join(E19, 'tables', 'TABLE_J3_delta_summaries.csv'))
J4b = rd(os.path.join(E19, 'tables', 'TABLE_J4b_coprimary_agreement_overall.csv'))
J5 = rd(os.path.join(E19, 'tables', 'TABLE_J5_direction_consistency.csv'))
J6 = {(r['metric'], r['dataset_id'], r['algorithm']): r for r in rd(os.path.join(E19, 'tables', 'TABLE_J6_cv_comparison.csv'))}
J7 = {(r['metric'], r['dataset_id'], r['algorithm']): r for r in rd(os.path.join(E19, 'tables', 'TABLE_J7_cv_vs_test_agreement.csv'))}
J11 = {r['dataset_id']: r for r in rd(os.path.join(E19, 'tables', 'TABLE_J11_feature_set_overlap.csv'))}
J9 = {}
for r in rd(os.path.join(E19, 'tables', 'TABLE_J9_perclass_comparison.csv')):
    J9[(r['metric'], r['class'], r['dataset_id'], r['algorithm'])] = r
J9b = rd(os.path.join(E19, 'tables', 'TABLE_J9b_perclass_delta_summaries.csv'))

w('---')
w('')
w('## Appendix H — Paired comparison of the two data representations')
w('')
w('Every difference is defined as NORMALIZED minus RAW, so a positive value favours the')
w('context-adjusted representation. The comparison is paired on an identical cohort of 2,101')
w('players, an identical label set, an identical 1,680/421 split, identical outer folds and')
w('inner splits, identical search spaces and tuning rules, and identical metric definitions.')
w('The pre-registered interpretation label for the result is `mixed / partial evidence`.')
w('')
w('### H.1 Difference summaries by grouping')
w('')
w('| Comparison set | Metric | Grouping | Group | n | Mean Δ | Median Δ | SD | Min | Max | Positive |')
w('|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|')
for r in J3:
    w('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s of %s |' % (
        r['comparison_set'], r['metric'], r['grouping'].replace('_', ' '), r['group_value'],
        r['n'], sgn(r['mean_delta']), sgn(r['median_delta']), q(r['sd_delta'], 4),
        sgn(r['min_delta']), sgn(r['max_delta']), r['n_positive'], r['n']))
w('')
w('*Source: `TABLE_J3_delta_summaries.csv`.*')
w('')
w('### H.2 Agreement of the two primary metrics at the aggregate level')
w('')
w('| Window | Algorithm | Δ macro ROC AUC | Δ macro AP | Agreement |')
w('|---|---|---:|---:|---|')
for r in J4b:
    w('| %s | %s | %s | %s | %s |' % (HORN[r['horizon']], ALGN[r['algorithm']],
                                      sgn(r['delta_roc_auc_strat']), sgn(r['delta_average_precision_strat']),
                                      r['agreement']))
w('')
w('*Source: `TABLE_J4b_coprimary_agreement_overall.csv`. The two primary metrics disagree in 7*')
w('*of 16 aggregate comparisons and in 17 of 64 model-level comparisons.*')
w('')
w('### H.3 Direction consistency across the four algorithms')
w('')
w('| Metric | Window | Signs by algorithm | Positive | Negative | All four agree | Mean Δ |')
w('|---|---|---|---:|---:|:-:|---:|')
for r in J5:
    w('| %s | %s | %s | %s | %s | %s | %s |' % (
        r['canonical_metric_id'], HORN.get(r['horizon'], r['horizon']), r['signs_by_algorithm'],
        r['n_positive'], r['n_negative'], 'yes' if r['all_four_agree'] == 'True' else '**no**',
        sgn(r['mean_delta'])))
w('')
w('*Source: `TABLE_J5_direction_consistency.csv`. No window shows four-way algorithm agreement*')
w('*on either primary metric.*')
w('')
w('### H.4 Cross-validation differences and their agreement with the held-out differences')
w('')
w('| Dataset | Algorithm | Δ CV ROC AUC | Δ test ROC AUC | Signs agree | Δ CV AP | Δ test AP | Signs agree |')
w('|---|---|---:|---:|:-:|---:|---:|:-:|')
for d in DS:
    for a in ALG:
        c1 = J6.get(('roc_auc', d, a))
        c2 = J6.get(('average_precision', d, a))
        a1 = J7.get(('roc_auc', d, a))
        a2 = J7.get(('average_precision', d, a))
        if not (c1 and a1):
            continue
        w('| %s | %s | %s | %s | %s | %s | %s | %s |' % (
            d.replace('_RS', ' RS'), ALGN[a], sgn(c1['delta_cv_mean']), sgn(a1['delta_test']),
            'yes' if a1['cv_test_agree'] == 'True' else 'no',
            sgn(c2['delta_cv_mean']), sgn(a2['delta_test']),
            'yes' if a2['cv_test_agree'] == 'True' else 'no'))
w('')
w('*Sources: `TABLE_J6_cv_comparison.csv`, `TABLE_J7_cv_vs_test_agreement.csv`.*')
w('')
w('Across the 64 models the cross-validation differences average +0.0036 on macro ROC AUC')
w('(37 of 64 positive) and +0.0034 on macro average precision (36 of 64 positive), whereas the')
w('held-out differences average -0.0026 and +0.0034. The sign of the difference agrees between')
w('the two evaluation stages in only 22 of 64 comparisons on ROC AUC and 26 of 64 on average')
w('precision. An improvement observed in cross-validation therefore does not carry over to the')
w('held-out evaluation.')
w('')
w('### H.5 Per-class differences, summary')
w('')
w('| Metric and class | n | Mean Δ | Median Δ | Min | Max | Positive |')
w('|---|---:|---:|---:|---:|---:|---:|')
for r in J9b:
    if r.get('grouping') not in (None, '', 'ALL', 'class'):
        continue
    w('| %s | %s | %s | %s | %s | %s | %s of %s |' % (
        r.get('metric', ''), r.get('n', ''),
        sgn(r.get('mean_delta', 0)), sgn(r.get('median_delta', 0)),
        sgn(r.get('min_delta', 0)), sgn(r.get('max_delta', 0)),
        r.get('n_positive', ''), r.get('n', '')))
w('')
w('*Source: `TABLE_J9b_perclass_delta_summaries.csv`. Every Superstar figure in this table rests*')
w('*on two to five held-out positive cases per model; the wide ranges are the signature of*')
w('*single-case movements, not of a stable representation effect.*')
w('')
w('### H.6 Final feature-set overlap, by dataset')
w('')
w('| Dataset | Selected, RAW | Selected, NORM | Intersection | RAW only | NORM only | Jaccard |')
w('|---|---:|---:|---:|---|---|---:|')
for d in DS:
    r = J11[d]
    w('| %s | %s | %s | %s | %s | %s | %s |' % (
        d.replace('_RS', ' RS'), r['raw_selected'], r['normalized_selected'], r['intersection'],
        r['raw_only_features'].replace(' | ', ', ') or '--',
        r['normalized_only_features'].replace(' | ', ', ') or '--', q(r['jaccard'], 4)))
w('')
w('*Source: `TABLE_J11_feature_set_overlap.csv`. Mean Jaccard 0.9627; minimum 0.8421 on the*')
w('*goalkeeper one-season dataset; identical sets in 8 of 16 datasets; 484 selections in the*')
w('*original representation against 494 in the context-adjusted one; three features selected*')
w('*only in the original representation and thirteen only in the context-adjusted one.*')
w('')
w('A `--` in either arm-only column means that the arm selected no feature the other arm did')
w('not; the eight datasets with `--` in both columns selected identical sets.')
w('')
w('### H.7 What the comparison does and does not license')
w('')
w('| Can be stated | Cannot be stated |')
w('|---|---|')
for a, b in [
    ('That the two representations were compared paired, with every difference confined to how the input statistics are expressed.',
     'That context adjustment causes any change in performance, feature selection or attributed importance.'),
    ('That the context-adjusted representation did not produce a broadly consistent improvement, and that the pre-registered label is therefore mixed or partial evidence.',
     'That any difference between the representations is statistically significant, non-significant or within noise. No representation-level test, interval or effect size exists.'),
    ('That the direction of the effect depends on the subgroup, and which subgroups: defenders and XGBoost lean positive, forwards and the multilayer perceptron lean negative.',
     'That any feature family adds incremental predictive value. No ablation was run in either representation.'),
    ('That the two representations agree far more about which features matter than about how well the models score.',
     'That market-valuation information carries independent predictive value, given its overlap with the outcome definition.'),
    ('That a substantial set of players is misclassified under both representations and is therefore representation-invariant.',
     'That either representation is superior overall, or that the two are equivalent.'),
]:
    w('| %s | %s |' % (a, b))
w('')

# ================================================================ APPENDIX I
w('---')
w('')
w('## Appendix I — Reproducibility record')
w('')
w('### I.1 Freeze manifests')
w('')
w('| | RAW arm | NORMALIZED arm | Joint comparison |')
w('|---|---|---|---|')
for row in [('Frozen (UTC)', '2026-10-11T14:38:38Z, amended 2026-10-20T16:33:33Z', '2026-10-20T08:50:28Z', '2026-10-21'),
            ('Artefacts', '249', '168', '97'),
            ('Root digest (SHA-256)', '`01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5`', '`5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f`', '`1a88227d3c1448276a398bb9e2e034fbc4eaa0549b894d084590c9b662d19d41`'),
            ('Long-form result rows', '17,800', '19,612', '1,152 paired rows'),
            ('Feature taxonomy version', '2', '2', '2'),
            ('Executed by', 'first author', 'second author', 'first author')]:
    w('| %s | %s | %s | %s |' % row)
w('')
w('One serialization amendment is recorded against the original representation: on 2026-10-20,')
w('64 redundant duplicate aggregate rows were removed from the long-form results file, reducing')
w('it from 17,864 to 17,800 rows. The amendment is serialization only; no value, model, method')
w('or conclusion changed.')
w('')
w('### I.2 Software environments')
w('')
w('The protocol deliberately excluded the computing environment from the set of properties')
w('required to be identical across the two representations, and the two arms were executed by')
w('two researchers on two machines. The environments are therefore disclosed rather than')
w('matched. Agreement between the arms is established instead by digest equality on the shared')
w('inputs: identical cohort, labels, split manifest, outer folds, inner splits, tuning plan and')
w('feature package, and 16 of 16 identical dataset fingerprints.')
w('')
w('| | RAW arm | NORMALIZED arm |')
w('|---|---|---|')
for row in [('Python', '3.11.9 (CPython)', '3.10.11 (CPython)'),
            ('numpy', '2.4.2', '2.2.6'), ('pandas', '2.3.3', '2.3.3'),
            ('scikit-learn', '1.8.0', '1.7.2'), ('scipy', '1.17.1', '1.15.3'),
            ('imbalanced-learn', '0.14.2', '0.14.2'), ('xgboost', '3.2.0', '3.2.0'),
            ('tensorflow', '2.21.0', '2.21.0'), ('keras', '3.15.1', '3.12.4'),
            ('scikeras', '0.13.0', '0.13.0'), ('shap', '0.51.0', '0.49.1'),
            ('scikit-posthocs', '0.17.0', '0.17.1'),
            ('Operating system', 'Windows 10.0.26200, AMD64', 'Windows 10.0.26200, AMD64'),
            ('Processor', 'Intel 12 logical cores', 'Intel i7-1165G7, 4 physical / 8 logical cores'),
            ('Accelerator', 'CPU only, `CUDA_VISIBLE_DEVICES=-1`', 'CPU only, `CUDA_VISIBLE_DEVICES=-1`')]:
    w('| %s | %s | %s |' % row)
w('')
w('### I.3 Seeds and determinism')
w('')
w('| Element | Setting |')
w('|---|---|')
for k, v in [('Global seed', '42'), ('`PYTHONHASHSEED`', '42'),
             ('Estimator `random_state`', '42'), ('SMOTE `random_state`', '42'),
             ('Train/test split', '`random_state=42`, stratified on the one-season positional group crossed with the career class, 20% held out'),
             ('Outer folds', '`StratifiedKFold(n_splits=K, shuffle=True, random_state=42)`'),
             ('Inner cross-validation splits', '`random_state = 42 + fold index`'),
             ('Final inner split', '`random_state=42`, an 80/20 split of the complete training cohort'),
             ('Neural-network determinism', '`tf.keras.utils.set_random_seed(42)` and `enable_op_determinism()` before each fit; outcome recorded as `success` rather than assumed; the network is reseeded before every fit'),
             ('Re-execution check', 'four cells deleted and re-run; all four reproduced within the per-algorithm tolerance (1e-6 for Random Forest, 1e-9 for the other three)')]:
    w('| %s | %s |' % (k, v))
w('')
w('### I.4 How the held-out evaluation was sealed')
w('')
w('All 64 final models of the original representation were applied to the 421 held-out players')
w('once, on 2026-10-10 at 20:56:28Z, after a 30-assertion pre-evaluation gate returned 30 of 30')
w('passes. The write-once evaluation log holds exactly 64 rows with no duplicates, and no model,')
w('grid or bundle was modified afterwards. Imputation, feature screening, correlation pruning,')
w('standardization and class-imbalance handling are all inside the fitted pipeline, so none of')
w('them ever saw a validation or held-out row. No calibration step and no decision-threshold')
w('adjustment was performed at any point, by design.')
w('')
w('### I.5 Principal frozen artefacts')
w('')
w('| Content | Path within each arm\'s freeze |')
w('|---|---|')
for k, v in [('Dataset inventory', '`results/tables/TABLE_A.csv`'),
             ('Final feature sets', '`results/tables/TABLE_B_final_feature_sets.csv`, `results/feature_sets/final_feature_sets.csv`'),
             ('Feature-selection stability', '`results/tables/TABLE_B2_selection_stability.csv`'),
             ('ANOVA screening scores', '`results/feature_sets/anova_scores.csv`'),
             ('Correlation-pruning decisions', '`results/feature_sets/correlation_decisions.csv`'),
             ('Cross-validated performance', '`results/tables/TABLE_C_cv_performance.csv`'),
             ('Held-out performance, per class', '`results/tables/TABLE_D_test_performance.csv`'),
             ('Held-out performance, aggregate', '`results/tables/TABLE_D2_overall_horizon_performance.csv`'),
             ('Algorithm comparison', '`results/tables/TABLE_E1_algorithm_comparison.csv`'),
             ('SHAP rankings', '`results/tables/TABLE_G_shap_ranking.csv`'),
             ('Misclassification case counts', '`results/tables/TABLE_H_misclassification.csv`'),
             ('Statistical tests', '`results/tables/TABLE_I_statistical_comparison.csv`'),
             ('Selected configurations', '`results/configurations/final_configurations.csv`'),
             ('Split, folds and inner splits', '`results/configurations/SPLIT_MANIFEST.csv`, `OUTER_FOLDS.csv`, `INNER_SPLITS_CV.csv`, `INNER_SPLIT_FINAL.csv`'),
             ('Environment and run identity', '`results/environment_lock.json`, `results/RUN_IDENTITY.json`'),
             ('Freeze header and manifest', '`results/FROZEN.txt`, `results/ARTEFACT_MANIFEST.csv`'),
             ('Joint comparison tables', '`E19_RAW_VS_NORMALIZED/tables/TABLE_J*.csv` (44 tables)'),
             ('Joint comparison long form', '`E19_RAW_VS_NORMALIZED/data/E19_COMPARISON_LONG.csv` (1,152 rows)')]:
    w('| %s | %s |' % (k, v))
w('')

TXT = '\n'.join(L) + '\n'
TXT = TXT.replace('FWD_RS1_3.png', '@@CDPNG@@')
for p_ in ('GK', 'DEF', 'MID', 'FWD'):
    TXT = TXT.replace(p_ + '_RS1', p_ + ' RS1')
for a, b in ((' RS1_2', ' RS1-2'), (' RS1_3', ' RS1-3'), (' RS1_5', ' RS1-5')):
    TXT = TXT.replace(a, b)
TXT = TXT.replace('@@CDPNG@@', 'FWD_RS1_3.png')
open(os.path.join(OUT, '_part2.md'), 'w', encoding='utf-8').write(TXT)
print('part 2 lines:', len(L))
