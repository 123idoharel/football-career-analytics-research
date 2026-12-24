# -*- coding: utf-8 -*-
"""Assemble the manuscript appendix from the two frozen arms and the sealed E19 comparison.

Read-only with respect to every frozen artefact. Writes one Markdown file.
"""
import csv, json, os, sys, collections
from decimal import Decimal, ROUND_HALF_UP

sys.stdout.reconfigure(encoding='utf-8')

BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
RAWR = os.path.join(BASE, 'research', 'academic_research', '04_raw_E11_E18', 'e18_freeze', 'results')
NRMR = os.path.join(BASE, 'sagi_pool', 'SAGI_NORMALIZED_E10_E18', 'e18_freeze', 'results')
E19 = os.path.join(BASE, 'research', 'academic_research', 'E19_RAW_VS_NORMALIZED')
OUT = os.path.join(BASE, 'research', 'academic_research', 'MANUSCRIPT_BACK_MATTER_2026-10-23')
os.makedirs(OUT, exist_ok=True)

POS = ['GK', 'DEF', 'MID', 'FWD']
HOR = ['RS1', 'RS1_2', 'RS1_3', 'RS1_5']
ALG = ['LOGREG', 'RF', 'XGB', 'MLP']
ALGN = {'LOGREG': 'LogReg', 'RF': 'RF', 'XGB': 'XGB', 'MLP': 'MLP'}
HORN = {'RS1': 'RS1', 'RS1_2': 'RS1-2', 'RS1_3': 'RS1-3', 'RS1_5': 'RS1-5'}
POSN = {'GK': 'GK', 'DEF': 'DEF', 'MID': 'MID', 'FWD': 'FWD'}
DS = [p + '_' + h for p in POS for h in HOR]


def rd(path):
    return list(csv.DictReader(open(path, encoding='utf-8-sig')))


def q(x, n=3):
    if x is None or x == '':
        return '--'
    return str(Decimal(str(float(x))).quantize(Decimal('1.' + '0' * n), rounding=ROUND_HALF_UP))


def sgn(x, n=4):
    v = float(x)
    s = q(abs(v), n)
    return ('+' if v >= 0 else '-') + s


L = []
w = L.append

# ---------------------------------------------------------------- front matter
w('# Appendix')
w('')
w('> Every table in this appendix is reproduced from the two frozen experiment result sets and')
w('> the sealed joint comparison. The RAW arm is frozen at root')
w('> `01075d5141587b274587cbe5fc5ebe3c87b9e6cb1a545c69fea7f6307960b4a5` (249 artefacts), the')
w('> NORMALIZED arm at `5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e071e10f`')
w('> (168 artefacts), and the joint comparison at')
w('> `1a88227d3c1448276a398bb9e2e034fbc4eaa0549b894d084590c9b662d19d41` (97 artefacts). No value')
w('> in this appendix was recomputed, re-tuned or re-evaluated; the source file for each table is')
w('> named beneath it. Throughout, **RAW** denotes the original representation and')
w('> **NORMALIZED** the season-and-position context-adjusted representation, and every reported')
w('> difference is defined as **NORMALIZED minus RAW**.')
w('')
w('**Contents**')
w('')
for a, b in [('A', 'Dataset, population and feature documentation'),
             ('B', 'Model training and tuning documentation'),
             ('C', 'Cross-validation results'),
             ('D', 'Held-out test-set results'),
             ('E', 'Explainability (SHAP) results'),
             ('F', 'Misclassification analysis'),
             ('G', 'Statistical comparison of algorithms'),
             ('H', 'Paired comparison of the two data representations'),
             ('I', 'Reproducibility record')]:
    w('- **Appendix %s** — %s' % (a, b))
w('')
w('---')
w('')

# ================================================================ APPENDIX A
w('## Appendix A — Dataset, population and feature documentation')
w('')

# A.1 universe
w('### A.1 Competition universe and research-season definitions')
w('')
w('| Element | Specification |')
w('|---|---|')
for k, v in [
    ('Study period', '2015/16 to 2025/26 (eleven seasons)'),
    ('Source corpus', '2,044 league-season files; 533,198 qualifying senior player-league-season rows; 150,238 players; 217 senior leagues'),
    ('Input competition universe (8)', 'Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie, Primeira Liga, EFL Championship'),
    ('Tier 1 (5)', 'Premier League, La Liga, Serie A, Bundesliga, Ligue 1'),
    ('Tier 2 (3)', 'Eredivisie, Primeira Liga, EFL Championship'),
    ('Domestic outcome universe', 'Tier 1 only. League-independent evidence (Ballon d\'Or, Yashin Trophy, FIFPRO World 11, Champions League awards, European Golden Shoe, worldwide market-value standing) applies regardless of domestic league'),
    ('Qualifying season', '>= 450 league minutes for a senior team in one of the eight competitions; youth, academy, reserve and B teams excluded'),
    ('Eligibility', '>= 6 qualifying research seasons'),
    ('Research-season clock', 'Dense consecutive numbering of a player\'s qualifying seasons inside the universe; calendar gaps are not filled'),
    ('Observation windows', 'RS1, RS1-2, RS1-3, RS1-5'),
    ('Nominal outcome window', 'RS6 to RS10'),
    ('Realized outcome window', 'RS6 to the last observed qualifying season, capped at RS10 (length 1 to 5)'),
    ('Class priority', 'Superstar, then Elite, then Regular; strict'),
    ('Eligible population', '2,101 players'),
]:
    w('| %s | %s |' % (k, v))
w('')
w('*Source: `POPULATION_AND_LEAGUE_SCOPE_CURRENT.md`; `FINAL_POPULATION_DEFINITION.md`;*')
w('*`data/verify_q1_player_level.csv` (2,101 rows).*')
w('')
w('The senior-team filter removed 77,836 player-seasons across 1,197 (league, club) pairs. One')
w('false positive was detected and corrected: the reserve-team name pattern also matched')
w('Willem II, a senior Eredivisie club, which had silently removed eight eligible players.')
w('')

# A.2 sequential universe construction
w('### A.2 Sequential construction of the input competition universe')
w('')
w('| Step | Universe | Leagues | Eligible players | Benchmark Superstars | % | Benchmark Elites | % |')
w('|---|---|---:|---:|---:|---:|---:|---:|')
for row in [('U0', 'Top five only', 5, '1,324', 73, '90.1', 222, '75.5'),
            ('U1', '+ Eredivisie', 6, '1,518', 73, '90.1', 232, '78.9'),
            ('U2', '+ Primeira Liga', 7, '1,685', 75, '92.6', 241, '82.0'),
            ('U3', '+ EFL Championship (final)', 8, '**2,101**', '**77**', '**95.1**', '**248**', '**84.4**')]:
    w('| %s | %s | %s | %s | %s | %s | %s | %s |' % row)
w('')
w('*Benchmark: 81 reference Superstars and 294 reference Elites, compiled on the all-senior-career*')
w('*chronology and used only as an external coverage yardstick, never to construct a candidate*')
w('*universe. The percentages are benchmark coverage, not classification accuracy.*')
w('')
w('The four benchmark Superstars the eight-competition universe does not reach, and the')
w('competitions that would be required to reach them:')
w('')
w('| Player | Position | Qualifying seasons inside the universe | Short by | Early-career leagues outside the universe |')
w('|---|---|---:|---:|---|')
for row in [('Khvicha Kvaratskhelia', 'FWD', 4, 2, 'Erovnuli Liga (x2), Russian Premier League (x3)'),
            ('Deniz Undav', 'FWD', 4, 2, '3. Liga (x2), Belgian First Division B (x1)'),
            ('Artem Dovbyk', 'FWD', 2, 4, 'Ukrainian Premier League (x4), Superliga (x1)'),
            ('Mateo Retegui', 'FWD', 2, 4, 'Argentine Primera Division (x5), Saudi Pro League (x1)')]:
    w('| %s | %s | %s | %s | %s |' % row)
w('')
w('Reaching 100% benchmark Superstar coverage would require four separate additional')
w('competitions, one player each, including a German third division, and would widen the')
w('cross-competition comparability band from 9.2x to 25.4x. No competition added beyond the')
w('Championship recovers a further benchmark Superstar.')
w('')

# A.3 class distribution tables
w('### A.3 Class distribution of the eligible population')
w('')
w('| Class | Players | % |')
w('|---|---:|---:|')
for c, n, p in [('Superstar', '74', '3.52'), ('Elite', '374', '17.80'),
                ('Regular', '1,653', '78.68'), ('**Total**', '**2,101**', '**100.00**')]:
    w('| %s | %s | %s |' % (c, n, p))
w('')
w('Class ratio 1 : 5.1 : 22.3 (Superstar : Elite : Regular).')
w('')
w('**By career-wide position** (the position used by the population definition, not the')
w('per-window modelling cohort):')
w('')
w('| Position | Eligible | Superstar | % | Elite | % | Regular | % |')
w('|---|---:|---:|---:|---:|---:|---:|---:|')
for row in [('GK', 135, 10, '7.41', 37, '27.41', 88, '65.19'),
            ('DEF', 823, 21, '2.55', 114, '13.85', 688, '83.60'),
            ('MID', 664, 24, '3.61', 125, '18.83', 515, '77.56'),
            ('FWD', 479, 19, '3.97', 98, '20.46', 362, '75.57')]:
    w('| %s | %s | %s | %s | %s | %s | %s | %s |' % row)
w('')
w('### A.4 Realized outcome-window length and class rates')
w('')
w('| Outcome seasons observed | Players | Superstar | % | Elite | % | Regular | % |')
w('|---:|---:|---:|---:|---:|---:|---:|---:|')
for row in [(1, 585, 2, '0.34', 31, '5.30', 552, '94.36'),
            (2, 485, 3, '0.62', 55, '11.34', 427, '88.04'),
            (3, 360, 14, '3.89', 63, '17.50', 283, '78.61'),
            (4, 293, 10, '3.41', 80, '27.30', 203, '69.28'),
            (5, 378, 45, '**11.90**', 145, '**38.36**', 188, '49.74')]:
    w('| %s | %s | %s | %s | %s | %s | %s | %s |' % row)
w('')
w('The Superstar rate spans 11.56 percentage points between the shortest and longest realized')
w('outcome window, a 35.0-fold difference; the Elite rate spans 33.06 points, a 7.24-fold')
w('difference. The progression is monotonically non-decreasing in outcome-window length. This is')
w('the steepest confounder in the design and it constrains how every absolute performance figure')
w('in this study is read. Because the population, the labels and the train/test split are')
w('identical in both representations, it cannot account for any difference between them.')
w('')

# A.5 feature dictionary
fam = rd(os.path.join(RAWR, 'shap', 'feature_family_map.csv'))
anova = rd(os.path.join(RAWR, 'feature_sets', 'anova_scores.csv'))
avail = collections.defaultdict(set)
firsth = {}
for r in anova:
    p, h = r['dataset_id'].rsplit('_', 1) if r['dataset_id'].count('_') == 1 else (r['dataset_id'].split('_')[0], '_'.join(r['dataset_id'].split('_')[1:]))
    avail[r['feature']].add(p)
    cur = firsth.get(r['feature'])
    idx = HOR.index(h)
    if cur is None or idx < cur:
        firsth[r['feature']] = idx

COMPD = set("""minutes_share_trend_horizon trend_aerial_won_pct trend_avg_long_pass_length
trend_clean_sheet_rate trend_defensive_duels_won_pct trend_dribbles trend_exits
trend_padj_interceptions trend_progressive_passes trend_save_rate trend_touches_in_box
trend_xa trend_xg mv_recent_change_horizon mv_vs_prior_peak_horizon
tier_direction_horizon""".split())

FAMLAB = {'TRADITIONAL_OUTPUT': 'Traditional', 'ADVANCED_PERFORMANCE': 'Advanced',
          'DEVELOPMENT_TREND': 'Development', 'CONTEXT_EXPOSURE': 'Context',
          'MARKET_VALUATION': 'Market', 'PHYSICAL_DEMOGRAPHIC': 'Physical'}

w('### A.5 The 65 candidate features')
w('')
w('`Component D` marks membership of the 16-feature development component used to evaluate the')
w('second part of H2; it is an overlay on the six families, not a seventh family, which is why')
w('three of its members carry Market or Context family labels. `Normalized` marks the features')
w('whose values are replaced by robust context-adjusted scores in the NORMALIZED representation.')
w('')
w('| # | Feature | Family | Component D | Positions | First window |')
w('|---:|---|---|:-:|---|---|')
order = {'TRADITIONAL_OUTPUT': 0, 'ADVANCED_PERFORMANCE': 1, 'DEVELOPMENT_TREND': 2,
         'CONTEXT_EXPOSURE': 3, 'MARKET_VALUATION': 4, 'PHYSICAL_DEMOGRAPHIC': 5}
i = 0
for r in sorted(fam, key=lambda r: (order[r['family']], r['feature'].lower())):
    i += 1
    f = r['feature']
    ps = ''.join('Y' if p in avail.get(f, set()) else '-' for p in POS)
    ps = ' '.join('%s %s' % (POSN[p], 'Y' if p in avail.get(f, set()) else '.') for p in POS)
    fh = HORN[HOR[firsth.get(f, 0)]]
    w('| %d | `%s` | %s | %s | %s | %s |' % (i, f, FAMLAB[r['family']],
                                             'Y' if f in COMPD else '', ps, fh))
w('')
w('*Source: `e18_freeze/results/shap/feature_family_map.csv` (65 rows, taxonomy version 2);*')
w('*`e18_freeze/results/feature_sets/anova_scores.csv` (559 rows) for positional availability.*')
w('')
w('**Family totals.** Traditional 22, Advanced 17, Development 13, Context 6, Market 5,')
w('Physical 2; total 65. The Advanced family comprises six derived quality or')
w('expectation-relative measures and eleven success-rate measures.')
w('')

# A.6 engineered feature construction
w('### A.6 Construction of the engineered features')
w('')
w('| Feature | Construction |')
w('|---|---|')
for k, v in [
    ('`minutes_share_horizon`', 'window minutes played divided by window available minutes, where available minutes are `max(matches played) * 90` per league-season; clipped to [0, 1.05]'),
    ('`weakest_season_minutes_share_horizon`', 'the minimum per-season minutes share over the window'),
    ('`minutes_per_appearance_horizon`', 'window minutes divided by window appearances'),
    ('`tier1_minutes_share_horizon`', 'window minutes in the top five divided by total window minutes; strictly between 0 and 1 for a season split across tiers'),
    ('`tier_direction_horizon`', 'direction of competitive-tier movement across the window'),
    ('`inj_days_out_horizon`', 'documented days absent through injury across the window'),
    ('`mv_log_last_horizon`', '`log1p` of the last market valuation observed inside the window'),
    ('`mv_recent_change_horizon`', 'most recent change in valuation inside the window'),
    ('`mv_vs_prior_peak_horizon`', 'current valuation against the prior peak inside the window; structurally undefined before three seasons, where it would restate the recent-change feature'),
    ('`prior_paid_transfers_horizon`', 'count of prior permanent fee-paying transfers at the window cutoff'),
    ('`prior_max_paid_transfer_fee_log_horizon`', '`log1p` of the highest prior fee, read at the last research season of the window'),
    ('`age_at_first_observed_rs`', 'age at the first observed research season; verified identical for 2,101 of 2,101 players across all four windows'),
    ('`height_cm`', 'height in centimetres'),
    ('`trend_*`, `minutes_share_trend_horizon`', 'value in the final research season of the window minus the mean of the preceding research seasons in the window; undefined at RS1'),
]:
    w('| %s | %s |' % (k, v))
w('')
w('Market-value features read only research seasons at or before the window cutoff; there is no')
w('future fallback. The only fallback is from end-of-season to start-of-season valuation within')
w('the same research season. The transfer-fee field was verified rather than assumed: zero nulls')
w('in 47,572 universe rows, `max_fee == 0` exactly when `paid_count == 0`, the running maximum')
w('never decreases for any of 14,014 players, every fee date at or before its row cutoff (zero')
w('violations in 28,604 dated rows), and recomputation from source matched 400 of 400 sampled')
w('rows. `log1p` reduces the raw fee skew from 5.12 to -0.33.')
w('')
w('**Two measurement limitations carried into the Limitations section.** The available-minutes')
w('denominator is inflated by play-offs in the Championship and the Eredivisie, which slightly')
w('deflates those players\' minutes shares; the convention is retained for consistency with the')
w('population artefact. Injury days are a lower bound: a zero means nothing documented, not')
w('never injured.')
w('')

w('### A.7 Observed missingness in the sixteen constructed datasets')
w('')
w('No imputation was performed at build time. Imputation occurs once, inside each fit, on the')
w('rows being fitted.')
w('')
w('| Column | Datasets affected | Missing values | Worst dataset | Cause |')
w('|---|---:|---:|---:|---|')
for row in [('`Accurate crosses, %`', 4, 98, '8.93%', 'structural - zero denominator over the window'),
            ('`mv_log_last_horizon`', 12, 58, '1.76%', 'source gap - no valuation inside the window'),
            ('`mv_recent_change_horizon`', 9, 52, '2.01%', 'source gap'),
            ('`mv_vs_prior_peak_horizon`', 6, 16, '0.61%', 'source gap'),
            ('`Aerial duels won, %`', 2, 3, '1.48%', 'structural - zero denominator')]:
    w('| %s | %s | %s | %s | %s |' % row)
w('')
w('A zero is always a real observed zero and never a fill. Structural absences — the trend')
w('features at RS1 and `mv_vs_prior_peak_horizon` at RS1 and RS1-2 — are absent columns, not')
w('zeros and not missing values.')
w('')

# A.8 dataset inventory
TA_R = {r['dataset_id']: r for r in rd(os.path.join(RAWR, 'tables', 'TABLE_A.csv'))}
TA_N = {r['dataset_id']: r for r in rd(os.path.join(NRMR, 'tables', 'TABLE_A.csv'))}
w('### A.8 The sixteen modelling datasets')
w('')
w('| Dataset | Position | Window | n | Regular | Elite | Superstar | Candidate features | Selected, RAW | Selected, NORMALIZED |')
w('|---|---|---|---:|---:|---:|---:|---:|---:|---:|')
for d in DS:
    r, n = TA_R[d], TA_N[d]
    w('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
        d.replace('_RS', ' RS'), r['position'], HORN[r['horizon']], r['n'], r['n_regular'],
        r['n_elite'], r['n_superstar'], r['n_candidates'], r['n_selected'], n['n_selected']))
w('')
w('*Source: `e18_freeze/results/tables/TABLE_A.csv` in each arm (16 rows each).*')
w('')
w('Cohort membership changes between windows because the positional group is reassigned from')
w('the minutes actually played inside each window. The class composition shown is that of the')
w('full cohort; the held-out portion of every cohort is given in Appendix B.4.')
w('')

# A.9 final feature sets
FFS_R = collections.defaultdict(list)
for r in rd(os.path.join(RAWR, 'feature_sets', 'final_feature_sets.csv')):
    FFS_R[r['dataset_id']].append(r['feature'])
FFS_N = collections.defaultdict(list)
for r in rd(os.path.join(NRMR, 'feature_sets', 'final_feature_sets.csv')):
    FFS_N[r['dataset_id']].append(r['feature'])

w('### A.9 Final selected feature sets')
w('')
w('The sets below are those fitted on the complete training cohort of each dataset after ANOVA')
w('screening and correlation pruning. Feature selection was additionally repeated inside every')
w('training fold during cross-validation; the per-fold retention frequencies are in the frozen')
w('stability artefacts.')
w('')
for d in DS:
    a, b = sorted(FFS_R[d]), sorted(FFS_N[d])
    only_r = [x for x in a if x not in b]
    only_n = [x for x in b if x not in a]
    w('**%s** — RAW %d features, NORMALIZED %d, intersection %d.' % (
        d.replace('_RS', ' RS'), len(a), len(b), len(set(a) & set(b))))
    w('')
    w('> *Shared:* %s' % ', '.join('`%s`' % x for x in a if x in b))
    if only_r:
        w('>')
        w('> *RAW only:* %s' % ', '.join('`%s`' % x for x in only_r))
    if only_n:
        w('>')
        w('> *NORMALIZED only:* %s' % ', '.join('`%s`' % x for x in only_n))
    w('')
w('*Source: `e18_freeze/results/feature_sets/final_feature_sets.csv` in each arm.*')
w('')

# A.10 correlation pruning
w('### A.10 Every correlation-pruning decision, RAW arm')
w('')
w('Pairs with absolute Pearson correlation above 0.90 were pruned, the pair list walked in')
w('descending correlation and recomputed after each removal. The concept-preference table was')
w('left deliberately empty, so no football assumption was encoded and every decision was')
w('resolved by the measured ANOVA F statistic. All thirteen removals carry the reason code')
w('`anova_higher_F`.')
w('')
w('| Dataset | Step | Feature A | Feature B | abs r | F(A) | F(B) | Removed |')
w('|---|---:|---|---|---:|---:|---:|---|')
for row in rd(os.path.join(RAWR, 'feature_sets', 'correlation_decisions.csv')):
    w('| %s | %s | `%s` | `%s` | %s | %s | %s | %s |' % (
        row.get('dataset_id', ''), row.get('step', ''), row.get('feature_a', ''),
        row.get('feature_b', ''), q(row.get('abs_r'), 5),
        q(row.get('F_a'), 4), q(row.get('F_b'), 4),
        '`%s`' % row.get('removed', '')))
w('')
w('*Source: `e18_freeze/results/feature_sets/correlation_decisions.csv` (13 rows).*')
w('')
w('Three of the fourteen pairs considered were resolved differently by the two')
w('representations, in every case at a correlation within 0.003 of the shared 0.90 threshold:')
w('`Crosses per 90` against `xA per 90` in DEF RS1-5, `Non-penalty goals per 90` against')
w('`xG per 90` in FWD RS1-5, and `Conceded goals per 90` against `xG against per 90` in')
w('GK RS1-2.')
w('')

# ================================================================ APPENDIX B
w('---')
w('')
w('## Appendix B — Model training and tuning documentation')
w('')
w('### B.1 Hyperparameter search spaces')
w('')
w('Every search space was applied identically to all four positional groups, all four')
w('observation windows and both data representations. Both class-imbalance treatments are an')
w('axis of the grid rather than a prior choice, which is why each algorithm\'s combination count')
w('is twice its hyperparameter count.')
w('')
w('| Algorithm | Axis | Values |')
w('|---|---|---|')
for row in [
    ('Logistic Regression', 'Regularization strength `C`', '0.01, 0.1, 1, 10'),
    ('', 'Class-imbalance treatment', 'SMOTE, inverse class-frequency weighting'),
    ('', 'Fixed', "`penalty='l2'`, `solver='lbfgs'`, `max_iter=1000`, `random_state=42`, StandardScaler in the pipeline"),
    ('', '**Combinations**', '**8**'),
    ('Random Forest', 'Trees `n_estimators`', '100, 200, 300, 400, 500'),
    ('', 'Maximum depth', 'None, 10, 20, 50'),
    ('', 'Minimum samples to split', '2, 5, 10'),
    ('', 'Minimum samples per leaf', '1, 2, 5'),
    ('', 'Maximum leaf nodes', '10, 20, 25, 30'),
    ('', 'Class-imbalance treatment', 'SMOTE, inverse class-frequency weighting'),
    ('', 'Fixed', "`criterion='gini'`, `bootstrap=True`, `max_features='sqrt'`, `random_state=42`, no scaling"),
    ('', '**Combinations**', '**1,440**'),
    ('XGBoost', 'Trees `n_estimators`', '100, 200, 300, 400, 500'),
    ('', 'Learning rate', '0.01, 0.1, 0.3, 0.4'),
    ('', 'Maximum depth', '3, 4, 5, 6'),
    ('', 'Row subsample', '0.8, 0.9, 1.0'),
    ('', 'Class-imbalance treatment', 'SMOTE, inverse class-frequency weighting'),
    ('', 'Fixed', "`eval_metric='mlogloss'`, `random_state=42`, no scaling; `objective` inferred as `multi:softprob`"),
    ('', '**Combinations**', '**480**'),
    ('Multilayer Perceptron', 'Architecture', '[64], [128], [300], [128, 64], [300, 128], [300, 128, 64]'),
    ('', 'Activation', 'ReLU, tanh'),
    ('', 'Batch size', '16, 32, 64'),
    ('', 'Class-imbalance treatment', 'SMOTE, inverse class-frequency weighting'),
    ('', 'Fixed', 'three-unit softmax output, sparse categorical cross-entropy, Adam with Keras defaults, Glorot-uniform initialization, 100 epochs, no dropout, no regularization, no early stopping, no callbacks, StandardScaler in the pipeline'),
    ('', '**Combinations**', '**72**'),
    ('**Total**', '', '**2,000 combinations per tuning procedure**'),
]:
    w('| %s | %s | %s |' % row)
w('')
w('The single tuning objective for all four algorithms was one-vs-rest macro ROC AUC on an')
w('internal validation split, never the held-out test set. Ties were resolved by pre-registered')
w('rules favouring the simpler structure. SMOTE was applied only to training rows, after')
w('imputation and feature selection and before standardization, with `k_neighbors = 5` reduced')
w('to 4 in the goalkeeper datasets where the realized minority count required it.')
w('')

# B.2 cv plan
cvp = {r['dataset_id']: r for r in rd(os.path.join(RAWR, 'configurations', 'cv_plan.csv'))}
cfg_R = {(r['dataset_id'], r['algorithm']): r for r in rd(os.path.join(RAWR, 'configurations', 'final_configurations.csv'))}
try:
    cfg_N = {(r['dataset_id'], r['algorithm']): r for r in rd(os.path.join(NRMR, 'configurations', 'final_configurations.csv'))}
except Exception:
    cfg_N = {}

w('### B.2 Cross-validation plan')
w('')
w('| Dataset | Training players | Smallest training class | Outer folds K | Reason |')
w('|---|---:|---:|---:|---|')
for d in DS:
    r = cvp[d]
    w('| %s | %s | %s | %s | %s |' % (d.replace('_RS', ' RS'), r['n_train'],
                                      r['min_class_count'], r['K'], r['reason'] or 'the protocol default'))
w('')
w('*Source: `e18_freeze/results/configurations/cv_plan.csv` (16 rows). The same folds, inner*')
w('*splits and SMOTE neighbourhood plan were persisted by player identifier and reused by all*')
w('*four algorithms and both representations.*')
w('')

w('### B.3 The sixty-four selected final configurations, RAW arm')
w('')
w('| Dataset | Algorithm | Imbalance arm | Hyperparameters | Inner macro ROC AUC | Tied at top | Tie-break applied |')
w('|---|---|---|---|---:|---:|:-:|')
for d in DS:
    for a in ALG:
        r = cfg_R.get((d, a))
        if not r:
            continue
        hp = json.loads(r['hyperparameters'])
        hps = ', '.join('`%s`=%s' % (k, json.dumps(v)) for k, v in sorted(hp.items()))
        w('| %s | %s | %s | %s | %s | %s | %s |' % (
            d.replace('_RS', ' RS'), ALGN[a], r['imbalance'], hps, q(r['inner_score'], 4),
            r['n_tied_at_top'], 'yes' if r['tie_break_applied'] == 'True' else ''))
w('')
w('*Source: `e18_freeze/results/configurations/final_configurations.csv` (64 rows).*')
w('')

if cfg_N:
    w('### B.4 The sixty-four selected final configurations, NORMALIZED arm')
    w('')
    w('| Dataset | Algorithm | Imbalance arm | Hyperparameters | Inner macro ROC AUC |')
    w('|---|---|---|---|---:|')
    for d in DS:
        for a in ALG:
            r = cfg_N.get((d, a))
            if not r:
                continue
            try:
                hp = json.loads(r['hyperparameters'])
                hps = ', '.join('`%s`=%s' % (k, json.dumps(v)) for k, v in sorted(hp.items()))
            except Exception:
                hps = r['hyperparameters']
            w('| %s | %s | %s | %s | %s |' % (d.replace('_RS', ' RS'), ALGN[a],
                                              r.get('imbalance', ''), hps,
                                              q(r.get('inner_score'), 4) if r.get('inner_score') else '--'))
    w('')
    w('*Source: the NORMALIZED arm\'s `e18_freeze/results/configurations/final_configurations.csv`.*')
    w('')
    w('The two arms selected the same configuration identifier in 13 of 64 cells, the same')
    w('imbalance arm in 51 of 64, the same hyperparameters in 14 of 64 and an identical final')
    w('feature-set digest in 32 of 64. Under the protocol these are results, not compatibility')
    w('failures: selected configurations were never required to match.')
    w('')

# ================================================================ APPENDIX C
CV_R = {(r['dataset_id'], r['algorithm']): r for r in rd(os.path.join(RAWR, 'tables', 'TABLE_C_cv_performance.csv'))}
CV_N = {(r['dataset_id'], r['algorithm']): r for r in rd(os.path.join(NRMR, 'tables', 'TABLE_C_cv_performance.csv'))}

w('---')
w('')
w('## Appendix C — Cross-validation results')
w('')
w('Every value is the mean and standard deviation across the outer cross-validation folds of')
w('the training set only (eight folds for goalkeepers, ten for the other three positional')
w('groups). These figures estimate the whole pipeline including per-fold feature selection, and')
w('are never mixed with the held-out test figures of Appendix D.')
w('')


def cvblock(label, CV, title):
    w('### %s' % title)
    w('')
    w('| Dataset | Algorithm | Macro ROC AUC | Macro AP | Macro F1 | Macro precision | Macro recall | Accuracy |')
    w('|---|---|---|---|---|---|---|---|')
    for d in DS:
        for a in ALG:
            r = CV[(d, a)]
            def ms(base):
                return '%s ± %s' % (q(r[base + '_mean']), q(r[base + '_sd']))
            w('| %s | %s | %s | %s | %s | %s | %s | %s |' % (
                d.replace('_RS', ' RS'), ALGN[a], ms('roc_auc_macro'), ms('average_precision_macro'),
                ms('f1_macro'), ms('precision_macro'), ms('recall_macro'), ms('accuracy')))
    w('')
    w('*Source: `%s`.*' % label)
    w('')


cvblock('04_raw_E11_E18/e18_freeze/results/tables/TABLE_C_cv_performance.csv',
        CV_R, 'C.1 Cross-validated performance, RAW representation (64 cells)')
cvblock('SAGI_NORMALIZED_E10_E18/e18_freeze/results/tables/TABLE_C_cv_performance.csv',
        CV_N, 'C.2 Cross-validated performance, NORMALIZED representation (64 cells)')

w('### C.3 Cross-validated per-class ROC AUC and F1')
w('')
w('| Dataset | Algorithm | ROC AUC Regular | ROC AUC Elite | ROC AUC Superstar | F1 Regular | F1 Elite | F1 Superstar |')
w('|---|---|---|---|---|---|---|---|')
for arm, CV in (('RAW', CV_R), ('NORMALIZED', CV_N)):
    w('| **%s representation** | | | | | | | |' % arm)
    for d in DS:
        for a in ALG:
            r = CV[(d, a)]
            def ms(base):
                return '%s ± %s' % (q(r[base + '_mean']), q(r[base + '_sd']))
            w('| %s | %s | %s | %s | %s | %s | %s | %s |' % (
                d.replace('_RS', ' RS'), ALGN[a], ms('roc_auc_Regular'), ms('roc_auc_Elite'),
                ms('roc_auc_Superstar'), ms('f1_Regular'), ms('f1_Elite'), ms('f1_Superstar')))
w('')
w('The Superstar standard deviations are wide by construction: the realized per-fold Superstar')
w('count is small, and in the goalkeeper datasets a single fold contains one or two positive')
w('cases. These dispersions describe fold-to-fold variability in a small minority class, not')
w('instability of the pipeline.')
w('')

# ================================================================ APPENDIX D
D_R = {}
for r in rd(os.path.join(RAWR, 'tables', 'TABLE_D_test_performance.csv')):
    D_R[(r['dataset_id'], r['algorithm'], r['class'])] = r
D_N = {}
for r in rd(os.path.join(NRMR, 'tables', 'TABLE_D_test_performance.csv')):
    D_N[(r['dataset_id'], r['algorithm'], r['class'])] = r
J1 = {}
for r in rd(os.path.join(E19, 'tables', 'TABLE_J1_coprimary_matched_cells.csv')):
    J1[(r['metric'], r['position'], r['horizon'], r['algorithm'])] = r
D2_R = {(r['horizon'], r['algorithm']): r for r in rd(os.path.join(RAWR, 'tables', 'TABLE_D2_overall_horizon_performance.csv'))}

w('---')
w('')
w('## Appendix D — Held-out test-set results')
w('')
w('Each of the 64 final models per representation was applied to the 421 held-out players')
w('exactly once, after hyperparameter tuning and final fitting were complete. The held-out set')
w('contains 332 Regular, 74 Elite and 15 Superstar players at every observation window. No')
w('parameter, feature set or model was changed in response to these results, and no confidence')
w('intervals were computed for them.')
w('')
w('### D.1 Macro performance, both representations (64 matched cells)')
w('')
w('| Dataset | Algorithm | ROC AUC RAW | ROC AUC NORM | Δ | AP RAW | AP NORM | Δ |')
w('|---|---|---:|---:|---:|---:|---:|---:|')
for p in POS:
    for h in HOR:
        for a in ALG:
            r1 = J1[('roc_auc', p, h, a)]
            r2 = J1[('average_precision', p, h, a)]
            w('| %s %s | %s | %s | %s | %s | %s | %s | %s |' % (
                p, HORN[h], ALGN[a], q(r1['raw']), q(r1['normalized']), sgn(r1['delta']),
                q(r2['raw']), q(r2['normalized']), sgn(r2['delta'])))
w('')
w('*Source: `E19_RAW_VS_NORMALIZED/tables/TABLE_J1_coprimary_matched_cells.csv` (128 rows).*')
w('')

w('### D.2 Aggregate performance by observation window and algorithm')
w('')
w('ROC AUC and average precision are aggregated across the four positional groups by')
w('position-stratified weighting — pair counts for ROC AUC and positive counts for average')
w('precision — because no calibration step was performed and probabilities from separately')
w('trained models are therefore not on a common scale. The categorical metrics are computed on')
w('the pooled predictions of all four groups. The average-precision prevalence baseline is')
w('reported beside every average-precision value, as the protocol requires.')
w('')
w('| Window | Algorithm | Representation | Macro ROC AUC | Macro AP | AP baseline | Macro F1 | Macro precision | Macro recall | Accuracy |')
w('|---|---|---|---:|---:|---:|---:|---:|---:|---:|')
J2 = rd(os.path.join(E19, 'tables', 'TABLE_J2_coprimary_overall_horizon.csv'))
JJ = {}
for r in J2:
    JJ[(r['canonical_metric_id'], r['horizon'], r['algorithm'])] = r
for h in HOR:
    for a in ALG:
        rr = D2_R[(h, a)]
        w('| %s | %s | RAW | %s | %s | %s | %s | %s | %s | %s |' % (
            HORN[h], ALGN[a], q(rr['macro_roc_auc_stratified']), q(rr['macro_ap_stratified']),
            q(rr['macro_ap_baseline']), q(rr['pooled_f1_macro']), q(rr['pooled_precision_macro']),
            q(rr['pooled_recall_macro']), q(rr['pooled_accuracy'])))
        rn_auc = JJ[('roc_auc_strat', h, a)]['normalized']
        rn_ap = JJ[('average_precision_strat', h, a)]['normalized']
        rn_f1 = JJ[('pooled_f1', h, a)]['normalized']
        rn_bl = JJ[('average_precision_baseline_strat', h, a)]['normalized']
        w('| %s | %s | NORMALIZED | %s | %s | %s | %s | -- | -- | -- |' % (
            HORN[h], ALGN[a], q(rn_auc), q(rn_ap), q(rn_bl), q(rn_f1)))
w('')
w('*Sources: `e18_freeze/results/tables/TABLE_D2_overall_horizon_performance.csv` (RAW, 16 rows);*')
w('*`E19_RAW_VS_NORMALIZED/tables/TABLE_J2_coprimary_overall_horizon.csv` for the NORMALIZED*')
w('*values on the harmonized metric identities. The prevalence baseline is identical in the two*')
w('*arms to within 1e-9 at every window.*')
w('')
w('Three cells are marked `--` for the context-adjusted representation. Its frozen aggregate')
w('table reports pooled precision, pooled recall and pooled F1 **per class** rather than as')
w('macro summaries, and does not report pooled accuracy at all. The per-class values are given')
w('in full in Appendix D.6. They were deliberately not averaged into macro figures here, because')
w('doing so would introduce a quantity that exists in neither frozen result set.')
w('')

w('### D.3 Mean aggregate performance across the four algorithms')
w('')
w('| Window | RAW macro ROC AUC | RAW macro AP | NORMALIZED macro ROC AUC | NORMALIZED macro AP |')
w('|---|---:|---:|---:|---:|')
for h in HOR:
    rv = [float(JJ[('roc_auc_strat', h, a)]['raw']) for a in ALG]
    nv = [float(JJ[('roc_auc_strat', h, a)]['normalized']) for a in ALG]
    rp = [float(JJ[('average_precision_strat', h, a)]['raw']) for a in ALG]
    np_ = [float(JJ[('average_precision_strat', h, a)]['normalized']) for a in ALG]
    w('| %s | %s | %s | %s | %s |' % (HORN[h], q(sum(rv) / 4, 4), q(sum(rp) / 4, 4),
                                      q(sum(nv) / 4, 4), q(sum(np_) / 4, 4)))
w('')
w('These are averages of the aggregate figures of Appendix D.2, computed after aggregation.')
w('They were not obtained by pooling probabilities from different models.')
w('')

w('### D.4 Per-class held-out performance, RAW representation')
w('')
w('| Dataset | Algorithm | Class | n | Precision | Recall | F1 | ROC AUC | AP |')
w('|---|---|---|---:|---:|---:|---:|---:|---:|')
for d in DS:
    for a in ALG:
        for c in ['Regular', 'Elite', 'Superstar']:
            r = D_R.get((d, a, c))
            if not r:
                continue
            w('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                d.replace('_RS', ' RS'), ALGN[a], c, r['n_support'], q(r['precision']),
                q(r['recall']), q(r['f1']), q(r['roc_auc']), q(r['average_precision'])))
w('')
w('*Source: `04_raw_E11_E18/e18_freeze/results/tables/TABLE_D_test_performance.csv`.*')
w('')

w('### D.5 Per-class held-out performance, NORMALIZED representation')
w('')
w('| Dataset | Algorithm | Class | n | Precision | Recall | F1 | ROC AUC | AP |')
w('|---|---|---|---:|---:|---:|---:|---:|---:|')
for d in DS:
    for a in ALG:
        for c in ['Regular', 'Elite', 'Superstar']:
            r = D_N.get((d, a, c))
            if not r:
                continue
            w('| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                d.replace('_RS', ' RS'), ALGN[a], c, r['n_support'], q(r['precision']),
                q(r['recall']), q(r['f1']), q(r['roc_auc']), q(r['average_precision'])))
w('')
w('*Source: the NORMALIZED arm\'s `TABLE_D_test_performance.csv`.*')
w('')
w('The realized held-out Superstar count is two in every goalkeeper dataset and four or five')
w('elsewhere. A single case therefore moves Superstar recall by 20 to 50 percentage points, and')
w('neither a zero nor a perfect Superstar recall in these tables supports an inference about a')
w('broader population. Superstar precision falls as low as 0.231 against a recall of 1.000 in')
w('one cell, which is the direct signature of the two minority-class treatments: both raise')
w('minority recall at the cost of minority precision.')
w('')

D2_N = {}
for r in rd(os.path.join(NRMR, 'tables', 'TABLE_D2_overall_horizon_performance.csv')):
    D2_N[(r['horizon'], r['algorithm'], r['class'])] = r

w('### D.6 Aggregate per-class performance, NORMALIZED representation')
w('')
w('| Window | Algorithm | Class | n | Pooled precision | Pooled recall | Pooled F1 | Stratified ROC AUC | Stratified AP | AP baseline | AP lift |')
w('|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
for h in HOR:
    for a in ALG:
        for c in ['Regular', 'Elite', 'Superstar']:
            r = D2_N.get((h, a, c))
            if not r:
                continue
            w('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                HORN[h], ALGN[a], c, r['n_support'], q(r['precision_pooled_13.2.1']),
                q(r['recall_pooled_13.2.1']), q(r['f1_pooled_13.2.1']),
                q(r['roc_auc_strat_13.2.2']), q(r['average_precision_strat_13.2.3']),
                q(r['ap_baseline_strat_13.2.3']), q(r['ap_lift_strat_13.2.3_descriptive'], 4)))
w('')
w("*Source: the NORMALIZED arm's `TABLE_D2_overall_horizon_performance.csv` (64 rows). The AP*")
w('*lift column is the ratio of stratified average precision to its prevalence baseline and is*')
w('*descriptive only; it carries no interval and no test.*')
w('')

TXT = '\n'.join(L) + '\n'
TXT = TXT.replace('FWD_RS1_3.png', '@@CDPNG@@')
for p_ in ('GK', 'DEF', 'MID', 'FWD'):
    TXT = TXT.replace(p_ + '_RS1', p_ + ' RS1')
for a, b in ((' RS1_2', ' RS1-2'), (' RS1_3', ' RS1-3'), (' RS1_5', ' RS1-5')):
    TXT = TXT.replace(a, b)
TXT = TXT.replace('@@CDPNG@@', 'FWD_RS1_3.png')
open(os.path.join(OUT, '_part1.md'), 'w', encoding='utf-8').write(TXT)
print('part 1 lines:', len(L))
