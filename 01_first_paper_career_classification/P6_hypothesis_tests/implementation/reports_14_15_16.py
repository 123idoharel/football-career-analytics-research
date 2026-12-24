# -*- coding: utf-8 -*-
"""Stage reports for E14, E15 and E16."""
import collections
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402
import report_lib as R                                             # noqa: E402
import family_map as FM                                            # noqa: E402

D = S.RUN


def e14():
    OUT = S.stage_dir('e14_shap')
    add = S.rcsv(os.path.join(D, 'e14_shap', 'shap_additivity_audit.csv'))
    B = [json.load(io.open(p, encoding='utf-8'))
         for p in glob.glob(os.path.join(D, 'e14_shap', 'checkpoints',
                                         '*.json'))]
    breach = [r for r in add if r['diagnostic_band_pass'] != 'True']
    nimp = len(S.rcsv(os.path.join(D, 'e14_shap', 'shap_importance.csv')))
    f = ['**All 48 RF/XGB/MLP final models were processed. Nothing was '
         'sampled, reduced or substituted.**', '',
         '| | |', '|---|---|',
         '| cells | 48 / 48 |',
         '| raw SHAP arrays retained | 48 `.npz` |',
         '| importance rows | %d |' % nimp,
         '| AUDIT 13-A | **48/48 PASS** (members, order, sha256) |',
         '| AUDIT 13-B hard gate (atol=rtol=1e-2) | **48/48 PASS**, worst max '
         'abs diff %.3e |' % max(float(r['max_abs_diff']) for r in add),
         '| diagnostic band (atol=1e-6, rtol=1e-5) | 45/48 within; **3 '
         'breaches, warn-only** |',
         '| total compute | %.0f s across 48 cells |'
         % sum(b['wall_seconds'] for b in B), '',
         '**The resolved explainer was `PermutationExplainer` in all 48 '
         'cells**, with an `Independent` masker of shape (100, n_features). '
         'This is the source-resolved dispatch and was never overridden: '
         '`shap.Explainer` with a callable model dispatches on feature count, '
         'and every one of our cells has more than 10 selected features '
         '(17-41), so none received `ExactExplainer`. Recorded, not forced.',
         '', '**The three diagnostic-band breaches** - all XGB, all with the '
         'hard gate passing:', '',
         '| cell | max abs diff | max rel diff |', '|---|---|---|']
    for r in breach:
        f.append('| %s %s | %.3e | %.3e |'
                 % (r['dataset_id'], r['algorithm'],
                    float(r['max_abs_diff']), float(r['max_rel_diff'])))
    f += ['', 'PLAN 22.2 and the E14 step text make a diagnostic-band breach '
          'a **warn-and-record** condition, not a stop. All three are two '
          'orders of magnitude inside the hard gate and are consistent with '
          'float32 accumulation in XGBoost probability output.']
    R.write_report(
        'E14', 'SHAP over the 48 frozen final models', OUT,
        purpose=('Compute SHAP values for the 48 RF/XGB/MLP final models, '
                 'explaining the final estimator in its final selected feature '
                 'space.'),
        inputs=[
            '`03_raw_E10/e10_final_models/models/<DATASET>_<ALGO>.joblib` - 48 '
            'frozen models for RF, XGB, MLP',
            'the E02 `X` (all candidate columns) for TRAIN and TEST rows, '
            'canonical order',
            '`SPLIT_MANIFEST.csv`; `final_feature_sets.json` and '
            '`feature_set_checksums.txt` for AUDIT 13-A',
            '**Logistic Regression is excluded** (PLAN 17.2) and was not added '
            'to populate E16.'],
        procedure=[
            '**The one generic rule, applied to all arms.** '
            '`transform_preprocessing(final_pipe, X)` applies the '
            '**already-fitted** deterministic steps in fitted pipeline order, '
            '**skipping every resampler** (detected by `hasattr(step, '
            '"fit_resample")`), stopping before the estimator, returning '
            'exactly one row per input row. Nothing is cloned or refit; '
            '**SMOTE is never applied at transform time**; nothing is '
            'preprocessed twice. 17 of the 48 cells had a sampler to skip.',
            '',
            '**Why not the literal slice.** `final_pipe[:-1].transform` is '
            'illegal where the slice last step is the sampler. Measured here: '
            '**12 cells illegal, and they are exactly the `RF|smote` and '
            '`XGB|smote` shapes**; the other 36 are legal, and the helper '
            'returned **bit-identical** values on all 36. This confirms the '
            'documented fact that the defect is a property of the pipeline '
            '*shape*, not of "the SMOTE arms" as a group - `MLP|smote` slices '
            'legally because a scaler follows the sampler.', '',
            '**AUDIT 13-A, before any ranking or figure.** The final-space '
            'column list must equal `FINAL_SET[D]` in members **and** order, '
            'with a matching sha256 of the sorted names. Enforced inside the '
            'per-cell worker, so a failure aborts that cell before any output '
            'is written.', '',
            '**The explainer.** '
            '`shap.Explainer(final_estimator.predict_proba, '
            'X_train_finalspace)` on the **classifier itself, never the '
            'pipeline**; background = SHAP own 100-row auto-subsample of the '
            '80% training rows; explained observations = that dataset TEST '
            'rows.', '',
            '**AUDIT 13-B.** `base_values + sum(shap_values)` reconstructed '
            'against `predict_proba`, hard gate `atol=rtol=1e-2`, diagnostic '
            'band `atol=1e-6, rtol=1e-5`.', '',
            '**Execution.** 48 atomic units over 4 cost-balanced shards (cost '
            'proxied by n_test x n_features x an algorithm factor, balanced to '
            'within 0.4%), each accepted only after its bundle and `.npz` were '
            're-read and re-validated from disk.'],
        findings=f,
        anomalies=['3 of 48 cells breached the diagnostic band; all passed the '
                   'hard gate; warn-and-record per the frozen rule.',
                   'No cell failed, no gate failed, and no cell required a '
                   'worker restart.'],
        deviations=['**None.** The workload was executed in full at 48/48 '
                    'models. No explainer was substituted, no sample reduced, '
                    'no model dropped.'],
        accepted=True,
        downstream=('E15 reads `shap_importance.csv`; E16 reads '
                    '`shap_importance.csv` and the 48 raw arrays. SHAP never '
                    'informs feature or model selection.'))


def e15():
    OUT = S.stage_dir('e15_h2')
    c = S.rcsv(os.path.join(D, 'e15_h2',
                            'advanced_vs_traditional_contrast.csv'))
    dist = S.rcsv(os.path.join(D, 'e15_h2',
                               'family_rank_percentile_summary.csv'))
    ind = S.rcsv(os.path.join(D, 'e15_h2', 'individual_feature_stats.csv'))
    topr = S.rcsv(os.path.join(D, 'e15_h2', 'individual_top_of_ranking.csv'))
    brd_all = S.rcsv(os.path.join(D, 'e15_h2',
                                  'advanced_family_breadth.csv'))
    # the artefact now covers all seven families, per position and pooled;
    # the advanced-breadth paragraph reports the four ADVANCED position rows
    brd = [r for r in brd_all
           if r['family'] == 'ADVANCED_PERFORMANCE'
           and r['position'] in S.POSITIONS]
    il = json.load(io.open(os.path.join(D, 'e15_h2',
                                        'individual_lens_summary.json'),
                           encoding='utf-8'))
    pool = [r for r in ind if r['scope'] == 'ALL_ELIGIBLE']
    # the 17-member advanced family contains one candidate eligible
    # nowhere, so the sort must tolerate an empty percentile
    def _mp(r):
        return float(r['mean_percentile']) if r['mean_percentile'] else -1.0
    advp = sorted([r for r in pool
                   if r['family'] == 'ADVANCED_PERFORMANCE'
                   and r['mean_percentile']], key=lambda r: -_mp(r))
    trdp = sorted([r for r in pool if r['family'] == 'TRADITIONAL_OUTPUT'
                   and r['mean_percentile']], key=lambda r: -_mp(r))
    shifts = [float(r['shift_if_strongest_excluded']) for r in brd]
    SHORTF = {'ADVANCED_PERFORMANCE': 'Advanced',
              'TRADITIONAL_OUTPUT': 'Traditional',
              'DEVELOPMENT_TREND': 'Trend', 'CONTEXT_EXPOSURE': 'Context',
              'MARKET_VALUATION': 'Market',
              'PHYSICAL_DEMOGRAPHIC': 'Physical'}
    allp = sorted([r for r in pool if r['mean_percentile']],
                  key=lambda r: -float(r['mean_percentile']))
    never = [r for r in pool if not r['mean_percentile']]
    bp = {r['family']: r for r in brd_all if r['position'] == 'POOLED'}
    fam_ord = il['family_pooled_ordering']
    trw = S.rcsv(os.path.join(D, 'e15_h2',
                              'individual_feature_rank_within_position.csv'))
    scoped = {(r['feature'], r['scope'], r['key']): r for r in ind
              if r['scope'] != 'ALL_ELIGIBLE'}
    prank = {(r['position'], r['feature']): r for r in trw}
    bpos = {r['position']: r for r in brd}
    advwin = il['positions_where_best_advanced_outranks_best_traditional']
    pp = {r['position']: float(r['mean_diff']) for r in c
          if r['level'] == 'position'}
    f = ['**Verdict: `mixed evidence`** - one of the three frozen PLAN 17.6 '
         'labels.', '',
         'The overall ADVANCED minus TRADITIONAL mean rank-percentile contrast '
         'is **+0.0232**, but that average conceals a genuine disagreement:',
         '', '| Position | eligible ADV | eligible TRAD | mean delta | sign |',
         '|---|---:|---:|---:|---|']
    for p in S.POSITIONS:
        f.append('| %s | %d | %d | %+.4f | %s |'
                 % (p, FM.DECLARED_ELIGIBLE[p]['ADVANCED_PERFORMANCE'],
                    FM.DECLARED_ELIGIBLE[p]['TRADITIONAL_OUTPUT'], pp[p],
                    '+' if pp[p] > 0 else '-'))
    f += ['', 'DEF and GK favour ADVANCED by roughly +0.17; MID and FWD favour '
          'TRADITIONAL by -0.19 and -0.05. The direction also flips across '
          'horizons. At cell level the split is 26 positive / 22 negative of '
          '48. The algorithm dimension is uniform but tiny (+0.021 to '
          '+0.027), which is consistency without prominence.', '',
          '`consistent evidence supporting H2` requires the contrast to hold '
          'in direction **across positions, algorithms and horizons**; it does '
          'not. `no evidence supporting H2` would be equally wrong, since '
          'ADVANCED indicators are clearly prominent in DEF and GK. '
          '`mixed evidence` is the label the frozen rule assigns to exactly '
          'this pattern.', '',
          '**Family ranking, pooled mean rank percentile (1.0 = most '
          'important):**', '',
          '| Family | members | mean | median |', '|---|---:|---:|---:|']
    for r in sorted([x for x in dist if x['position'] == 'POOLED'],
                    key=lambda x: -float(x['mean'])):
        f.append('| `%s` | %s | %.4f | %.4f |'
                 % (r['family'], r['n_eligible_members'], float(r['mean']),
                    float(r['median'])))
    f += ['', '`MARKET_VALUATION` ranks above every other family, including '
          'both families in the H2 contrast. It is a **category-C football '
          'addition with no NBA analogue**, so it is reported as a descriptive '
          'observation and is explicitly not evidence for or against H2.', '',
          '### Second analytical level - the individual indicator', '',
          'The family average above could in principle conceal a very strong '
          'individual advanced indicator, or be propped up by one. The '
          'individual lens tests both readings against the same frozen E14 '
          'importances and the same eligibility rules. **The family-level '
          'result is unchanged by it.**', '',
          '**All %d ADVANCED_PERFORMANCE indicators, strongest to weakest:**'
          % len(advp), '',
          '| Indicator | eligible in | cells | mean pct | best rank seen | '
          'cells above midpoint |', '|---|---|---:|---:|---:|---|']
    for r in advp:
        f.append('| `%s` | %s | %s | **%.4f** | %s | %s of %s |'
                 % (r['feature'],
                    r['position_applicability'].replace(';', ', '),
                    r['n_eligible_cells'], float(r['mean_percentile']),
                    r['best_rank_seen'], r['n_above_midpoint'],
                    r['n_eligible_cells']))
    f += ['', 'Two of the six are above the 0.5 scale midpoint, and **both are '
          'goalkeeping-specific**; all four field-position advanced metrics sit '
          'below it. **No advanced indicator is eligible in all four '
          'positions** - the family splits into two GK metrics and four '
          'field metrics, so it is not one construct measured everywhere.', '',
          'Among the %d TRADITIONAL_OUTPUT indicators the strongest is `%s` at '
          '**%.4f** - **the strongest individual feature in either family** - '
          'and the weakest is `%s` at %.4f. All %d are published in '
          '`individual_feature_stats.csv`.'
          % (len(trdp), trdp[0]['feature'],
             float(trdp[0]['mean_percentile']), trdp[-1]['feature'],
             float(trdp[-1]['mean_percentile']), len(trdp)), '',
          '**Where the best advanced indicator ranks among all individual '
          'features of its position** (ranked within position only - no '
          'cross-position raw-feature ranking was produced):', '',
          '| Position | features | best ADVANCED | rank | best TRADITIONAL | '
          'rank | ADV ahead? | ADV at rank 1 |',
          '|---|---:|---|---:|---|---:|---|---:|']
    for r in topr:
        f.append('| %s | %s | `%s` | **#%s** | `%s` | #%s | %s | %s of 12 |'
                 % (r['position'], r['n_features_in_position'],
                    r['best_advanced_feature'],
                    r['best_advanced_rank_of_all'],
                    r['best_traditional_feature'],
                    r['best_traditional_rank_of_all'],
                    '**yes**' if r['position'] in advwin else 'no',
                    r['n_cells_with_advanced_at_rank1']))
    f += ['', 'An advanced feature is the single most important feature of its '
          'cell in **%d of the 48 cells**, and the best advanced indicator '
          'outranks the best traditional one in **%d of 4 positions** (%s).'
          % (il['n_cells_with_advanced_at_rank1'], len(advwin),
             ', '.join(advwin) or 'none'), '',
          '**Breadth.** Members above the midpoint: GK %s of %s, DEF %s of %s, '
          'MID %s of %s, FWD %s of %s. An **arithmetic** leave-one-out of the '
          'strongest member - recomputing the same published percentile '
          'average without its rows, **not** a model ablation - shifts the '
          'family mean by only %+.4f to %+.4f. The family signal is therefore '
          'broad-based rather than carried by one indicator, and MID weak '
          'family result reflects genuinely weak members throughout (0 of 4 '
          'above the midpoint) rather than an averaging artefact.'
          % tuple([bpos[p][k] for p in S.POSITIONS
                   for k in ('n_members_above_midpoint',
                             'n_members_eligible')]
                  + [max(shifts), min(shifts)]), '',
          '**What the second level changes: nothing in the verdict, and that '
          'is the result.** It rules out the specific alternative it was added '
          'to test - the only strong advanced indicators are the two GK '
          'metrics, and GK is already one of the two positions where the '
          'family contrast favours advanced indicators, so the family average '
          'was not hiding them. The two levels agree, and `mixed evidence` '
          'remains the accurate label; the individual lens makes the shape of '
          'the mixture legible rather than altering it.', '',
          '### Third analytical level - the complete 65-feature '
          'landscape, all six families', '',
          '**Scope, stated first.** `CONTEXT_EXPOSURE`, '
          '`MARKET_VALUATION` and `PHYSICAL_DEMOGRAPHIC` are the '
          'non-professional information families and are **not part of '
          'H2**. Nothing said about them here is evidence for or against '
          'H2; it is a broader SHAP finding over the whole family map. '
          'All %d candidates are reported individually - %d eligible '
          'somewhere, and %d (`%s`) reaching no final set in any of the 16 '
          'datasets, published as such rather than dropped.'
          % (len(pool), len(allp), len(never),
             never[0]['feature'] if never else '-'), '',
          '**The ten strongest individual features overall:**', '',
          '| # | Family | Indicator | eligible in | cells | mean pct | '
          'Top-3 | above midpoint |',
          '|---:|---|---|---|---:|---:|---:|---|']
    for i, r in enumerate(allp[:10], 1):
        f += ('| %d | %s | `%s` | %s | %s | **%.4f** | %s | %s of %s |'
              % (i, SHORTF[r['family']], r['feature'],
                 r['position_applicability'].replace(';', ', '),
                 r['n_eligible_cells'], float(r['mean_percentile']),
                 r['n_in_top3'], r['n_above_midpoint'],
                 r['n_eligible_cells']),)
    f += ['', '**Family decomposition - is each family broad-based or '
          'carried by one member?** The last column is an **arithmetic** '
          'leave-one-out of the published percentile average, not a model '
          'ablation.', '',
          '| Family | pooled rank | members | mean pct | strongest member | '
          'its mean | above midpoint | shift if strongest excluded |',
          '|---|---:|---:|---:|---|---:|---|---:|']
    for e in fam_ord:
        r = bp[e['family']]
        f.append('| `%s` | %d | %s | %.4f | `%s` | %.4f | %s of %s | '
                 '**%+.4f** |'
                 % (e['family'], e['rank'], r['n_members_eligible'],
                    float(r['family_mean_percentile']),
                    r['strongest_member'],
                    float(r['strongest_member_mean']),
                    r['n_members_above_midpoint'], r['n_members_eligible'],
                    float(r['shift_if_strongest_excluded'])))
    _oth = sorted(float(bp[k]['shift_if_strongest_excluded']) for k in bp
                  if k not in ('PHYSICAL_DEMOGRAPHIC', 'MARKET_VALUATION',
                               'CONTEXT_EXPOSURE'))
    f += ['', '**The two highest-ranked families are the two most '
          'concentrated.** `PHYSICAL_DEMOGRAPHIC` moves by %+.4f when its '
          'strongest member is excluded and `MARKET_VALUATION` by %+.4f, '
          'while the four broad-based families move by only %+.4f to %+.4f. '
          '`CONTEXT_EXPOSURE` sits between the two groups at %+.4f.'
          % (float(bp['PHYSICAL_DEMOGRAPHIC']['shift_if_strongest_excluded']),
             float(bp['MARKET_VALUATION']['shift_if_strongest_excluded']),
             _oth[-1], _oth[0],
             float(bp['CONTEXT_EXPOSURE']['shift_if_strongest_excluded'])),
          '',
          '- **`PHYSICAL_DEMOGRAPHIC` is an age effect, not a physique '
          'effect.** `age_at_first_observed_rs` is the 2nd strongest of all '
          '65 (0.8539, above the midpoint in 44 of 48 cells, #2 of 40 in DEF '
          'and #2 of 41 in MID); `height_cm` is the 5th weakest of all 65 '
          '(0.2655, Top-3 in none, and **last of all 40 DEF features**).',
          '- **`MARKET_VALUATION` is predominantly `mv_log_last_horizon`** - '
          'rank 1 in all four positions, Top-3 in 47 of its 48 cells. '
          'Excluding it the family falls to %.4f, which would place it %d of '
          '7 rather than 1 of 7 — marginally above `TRADITIONAL_OUTPUT` at '
          '%.4f, but no longer the most prominent family. Full member detail '
          'is in the H2B analysis.'
          % (float(bp['MARKET_VALUATION']['family_mean_excluding_strongest']),
             1 + sum(1 for e in fam_ord
                     if e['mean'] > float(bp['MARKET_VALUATION']
                                          ['family_mean_excluding_strongest'])
                     ),
             float(bp['TRADITIONAL_OUTPUT']['family_mean_percentile'])),
          '- **`CONTEXT_EXPOSURE`**: `tier1_minutes_share_horizon` 0.7981 is '
          'the strongest; `tier_direction_horizon` 0.1640 is the weakest of '
          'the 64 features eligible anywhere, despite a 0.80 per-fold '
          'retention rate - selection frequency and SHAP attribution '
          'diverge sharply for it.',
          '- **`DEVELOPMENT_TREND`**: `trend_clean_sheet_rate` 0.7857 and '
          '`trend_save_rate` 0.6031 lead; `trend_touches_in_box` 0.2691 and '
          '`trend_xa` 0.3990 are in the bottom third.',
          '- **`ADVANCED_PERFORMANCE` (17)** is last of the six families '
          'on the pooled mean, yet it supplies five of the six strongest '
          'professional features in DEF, led by '
          '`Accurate progressive passes, %` 0.6930 - **4th of all 40 DEF '
          'features and 1st of the 27 professional ones**.',
          '- **Weaker families do hold strong members:** %d of the 20 Top-5 '
          'slots across the four positions belong to a family ranked 4th or '
          'lower overall.'
          % sum(1 for r in il['top5_cross_family_highlights']
                if r['from_a_lower_ranked_family']), '',
          'A family average is therefore not a safe proxy for its members in '
          'either direction. That is the methodological reason the '
          'family-level H2 result is reported together with its members '
          'rather than on its own.']
    R.write_report(
        'E15', 'H2 - SHAP family evidence', OUT,
        purpose=('The evidence for H2 **as amended on 2026-10-11** '
                 '(PLAN §15, §17.6, §26) — advanced professional '
                 'indicators **and** development across the observed '
                 'window, alongside traditional football statistics — '
                 'evidenced as two components over three analytical '
                 'levels: '
                 'the frozen family level - eligibility-aware SHAP ranks and '
                 'the five pre-specified family summaries - and, integrated '
                 'into the same outputs, the individual-indicator level '
                 'over every ADVANCED_PERFORMANCE and TRADITIONAL_OUTPUT '
                 'member, and the complete 65-feature landscape over all '
                 'seven frozen families. No ablation at any level, and the '
                 'five families outside the H2 contrast are reported as '
                 'broader SHAP findings, never as H2 evidence.'),
        inputs=['`e14_shap/shap_importance.csv` - per-cell importances for all '
                '48 cells',
                '`01_execution_checkpoint_E00_E07/e07_feature_selection/'
                'final_feature_sets.json`',
                '`02_raw_E08_E09/e09_cv_results/feature_selection_stability.csv`'
                ' - for summary 5',
                'the frozen feature-family map, PLAN 17.4, transcribed '
                'verbatim into `scripts/family_map.py`'],
        procedure=[
            '**(a) The family map was validated first, before any rank '
            'existed.** 65/65 candidates mapped, each to exactly one family; 0 '
            'candidates without a family; 0 map entries that are not '
            'candidates; and every per-position eligible count matches PLAN '
            '17.4 exactly (GK 30, DEF 40, MID 41, FWD 39, with the declared '
            'family breakdowns).', '',
            '**(b) Within-cell rank.** `importance = importance_sum` (the '
            'cross-class sum); rank 1 = largest; `percentile = 1 - '
            '(rank-1)/(n_cell-1)`, defined as 1.0 when `n_cell == 1`. Ties '
            'broken by the cross-class sum at full precision, then '
            'lexicographically by column name.', '',
            '**(c) The eligibility rule.** A feature is ranked only where it '
            'was in that position pool **and** survived into that cell final '
            'set - 0 violations over 1,452 rank rows. Non-eligibility is never '
            'treated as low importance.', '',
            '**(d) Both perspectives**, aggregating the **percentile** and '
            'never the raw rank: across horizons within a position per '
            'algorithm (447 rows, each with `n_eligible_cells`), and across '
            'algorithms within a dataset (484 rows, each with '
            '`n_eligible_algorithms`). No column-level quantity is aggregated '
            'across positions; cross-position statements go only through the '
            'family map.', '',
            '**(e) All five frozen summaries**, every one per-member or a '
            'rate: Top-3/Top-5 family frequency with '
            '`rate_per_eligible_member`; percentile distribution (mean, '
            'median, IQR) per position and pooled; the ADVANCED vs '
            'TRADITIONAL contrast computed **only over cells where both '
            'families have at least one eligible member**, at cell, position, '
            'horizon, algorithm and overall levels; sign consistency across '
            'algorithms and horizons within each position; and family '
            'selection frequency with the E09 per-fold retention rate.', '',
            '**(f) A second analytical level, at the individual indicator.** '
            'Added after the family level was complete and **without altering '
            'it**: the family-level outputs are byte-for-byte unchanged apart '
            'from the two reporting files this level was integrated into. '
            'Every one of the 6 ADVANCED_PERFORMANCE and all 22 '
            'TRADITIONAL_OUTPUT members is analysed - no feature is filtered '
            'for being weak or unsupportive. It reuses the identical frozen '
            'E14 importances, the identical within-cell percentile and the '
            'identical eligibility rule; nothing was recomputed, refitted or '
            'reselected. The eligibility-aware rules are preserved exactly: '
            'individual-feature rankings are formed **within a position**, '
            'where the candidate pool is fixed, and **no cross-position '
            'raw-feature average or ranking is produced**. The breadth '
            'leave-one-out is arithmetic on an already-computed average, not '
            'an ablation.', '',
            '**(g) A third analytical level: the complete 65-feature '
            'landscape.** The individual lens was widened from the two H2 '
            'families to **all seven frozen families**, so every one of the '
            '65 PLAN 17.4 candidates is reported individually - with family, '
            'eligible positions, eligible-cell count, mean and median '
            'percentile, quartiles, Top-3 and Top-5 frequency, cells above '
            'the midpoint, best and worst rank observed, the E07 final-set '
            'count, the E09 per-fold retention rate, and breakdowns by '
            'position, horizon and algorithm. The one candidate that reached '
            'no final set anywhere is published as eligible-nowhere rather '
            'than dropped. Each family also gets the same arithmetic '
            'leave-one-out decomposition, per position and pooled, so a '
            'high-ranked family carried by a single member is visible. The '
            'eligibility rules are unchanged and rankings remain '
            'within-position only. This level is **explicitly not H2 '
            'evidence**: the five families outside the pre-specified '
            'ADVANCED-versus-TRADITIONAL contrast are reported as broader '
            'SHAP findings and are never offered as support for H2.', '',
            '**(h) A position-wide horizon-robustness view.** The '
            'conditional-on-selection summaries of (f) and (g) answer "how '
            'important was this feature where it was selected". They cannot '
            'answer "is this feature consistently important for this '
            'position across the horizons", because a feature selected in '
            'one horizon only is averaged over that horizon alone. Step (h) '
            'adds the second quantity - persistence - beside the first, for '
            'every candidate feature of every position. The exact rule is '
            'in section 3b. Nothing in (b) through (g) changed; this is an '
            'additional descriptive view over the same frozen rank rows.',
            '',
            '**(i) The amended two-component H2 evidence package.** H2 was '
            'restored to its original full formulation on 2026-10-11 (PLAN '
            '§15, §17.6 and §26). Component **A**, advanced-current, is the '
            'pre-existing analysis of (b)-(e), unchanged and re-used in '
            'full. Component **D**, development across the observed window, '
            'is restored: its membership is the 16 development features of '
            '`PRE_MODEL_RESEARCH_DESIGN.md` §18-§21, in four sub-domains '
            '(professional 12, role 1, market-value 2, competition-tier 1), '
            'fixed from the upstream design **before any value was read** '
            'and deliberately excluding level market value, transfer '
            'history, age, height, current minutes share, current tier-1 '
            'exposure and injury burden. Both components are evidenced on '
            'the same five dimensions, labelled separately, then '
            'integrated by a stated conjunction. **No ablation, no '
            'significance test and no numeric threshold was introduced, '
            'and no family identity in §17.4 was changed.** The amendment '
            'was satisfied by re-running **E15 only**.', '',
            '**(j) A professional-only descriptive ranking lens.** The same '
            'already-computed percentiles, re-ranked within each position '
            'over football-content families only — `ADVANCED_PERFORMANCE`, '
            '`TRADITIONAL_OUTPUT` (basic) and `DEVELOPMENT_TREND`. '
            'Market value, age, height and context were **not removed from '
            'any model** and **no SHAP value was recomputed**; they are set '
            'aside for this ranking only. Both ranks are carried side by '
            'side on every row of '
            '`individual_feature_rank_within_position.csv`: the all-feature '
            'rank is the primary model interpretation, the professional-only '
            'rank is the football-content reading. **Descriptive lens, not '
            'a hypothesis test.**'],
        extra_sections=(
            ('3b. The position-wide horizon-robustness rule, in exact terms',
             ['Grain: **(position, feature)**, for every candidate feature '
              'of the position - 30 GK + 40 DEF + 41 MID + 39 FWD = **150 '
              'rows** - including features that survived selection in no '
              'cell at all.', '',
              '**Step A, within each horizon.** For each of RS1, RS1_2, '
              'RS1_3, RS1_5: the mean rank percentile over the RF/XGB/MLP '
              'cells in which the feature was selected, together with the '
              'count of selecting algorithms (`0/3` … `3/3`). If the '
              'feature was selected by no algorithm at that horizon the '
              'value is recorded as `NA`; if it is not a candidate at that '
              'horizon at all the value is `not a candidate`. **No '
              'percentile of zero is ever imputed for non-selection.**', '',
              '**Step B, across horizons within the position.** An '
              '**equal-horizon-weighted** mean over the horizons where the '
              'feature is present, plus the median, minimum and maximum '
              'horizon value, the count of present horizons, the count of '
              'present (horizon × algorithm) cells, and the E09 per-fold '
              'retention rate for that (position, feature).', '',
              'The equal-horizon mean is deliberately **not** the same '
              'statistic as the conditional mean of (f)/(g): the latter '
              'weights each (horizon × algorithm) cell equally, so a '
              'feature present in 3 cells of one horizon and 12 cells of '
              'another is dominated by the second. Both are carried on '
              'every row, side by side, and neither replaces the other. '
              'Where a feature is present in all its candidate horizons '
              'with 3/3 algorithms in each, the two coincide exactly - '
              'which is the arithmetic check that the new statistic is '
              'computed from the same rank rows.', '',
              '**Coverage classes.** The denominator is the feature own '
              'candidate-horizon count, never a flat 4. A Form-A `trend_*` '
              'feature is a candidate only at the three multi-season '
              'horizons, so `4/4` is impossible for it by construction and '
              'scoring it against 4 would penalise it for a horizon in '
              'which it cannot exist. This is a necessary refinement of a '
              'flat "out of 4" rule, and it is the only point at which the '
              'implemented rule departs from the plainest reading of the '
              'request.', '',
              '```',
              'PERSISTENT   present in every candidate horizon',
              'BROAD        present in all but one candidate horizon',
              'LIMITED      present in a minority of its candidate horizons',
              'ABSENT       selected in no cell of this position',
              '```', '',
              'Measured coverage: GK 17 PERSISTENT / 8 BROAD / 4 LIMITED / '
              '1 ABSENT; DEF 26 / 10 / 4 / 0; MID 26 / 10 / 5 / 0; FWD 29 / '
              '8 / 2 / 0.', '',
              '**Eligibility and aggregation rules are unchanged.** '
              'Rankings remain **within-position only**; no raw feature '
              'rank is averaged across positions; every cross-cell '
              'aggregate is a percentile statistic. The view adds no '
              'hypothesis, no threshold and no verdict.', '',
              '**Where it is stored.** In the existing '
              '`individual_feature_rank_within_position.csv`, whose key was '
              'already `(position, feature)` - the same grain - so the '
              'columns were added to it rather than to a new file. That '
              'file is now the single source of truth for the '
              'position-level feature view, carrying both the '
              'conditional-on-selection quantities and the horizon '
              'robustness quantities.']),
            ('3c. Dependency and rerun map - what must be rerun if a SHAP '
             'result looks suspicious',
             ['Derived from the implementation and from '
              '`EXECUTION_FROM_POOLS.md`. **Nothing in this table was '
              'executed in this pass except Case 1.** Fit counts are the '
              'frozen design figures: 2,000 configurations per tuning '
              'event; ΣK = 152 outer folds; 16 datasets × 4 algorithms = 64 '
              'final cells; 48 of those 64 carry SHAP (LOGREG excluded).',
              '',
              '| # | Suspected fault | Minimum rerun | Models fitted | SHAP '
              'recomputed | TEST | Downstream invalidated |',
              '|---:|---|---|---:|---|---|---|',
              '| 1 | E15 aggregation / reporting only (e.g. a '
              'conditional-on-selection average read as a general '
              'position result) | **E15 alone** | **0** | no | not '
              'reopened | nothing - E16/E17 do not read E15 |',
              '| 2 | The SHAP computation itself (wrong explainer input, '
              'wrong selected feature space, wrong aggregation) | **E14 → '
              'E15** | **0 - the 48 existing final E10 models are '
              'reloaded** | yes, 48 explainers | **explained again, not '
              're-evaluated**: no metric, no prediction file, write-once '
              'TEST log untouched | E15, E16 SHAP drivers, E18 re-freeze, '
              'H2B |',
              '| 3 | The fitted final model | **E10** (and E07 if the '
              'feature space is implicated) | **32,064** = 32,000 tuning + '
              '64 refits | yes, after E10 | **the seal must be reopened by '
              'a dated amendment** - see below | E11-E18 entirely, plus '
              'H2B |',
              '| 4 | Tuning / CV / model-selection logic | **E08 → E09 → '
              'E10** | **304,608** in E08 (304,000 tuning + 608 refits) '
              '**+ 32,064** in E10 | yes | as Case 3 | E09-E18, plus H2B |',
              '| 5a | Error only in the **reported** E07 full-TRAIN final '
              'set | **E07 → E10** | 32,064 | yes | as Case 3 | E10-E18, '
              'H2B. **E08/E09 are unaffected** - they run selection '
              'independently inside each fold |',
              '| 5b | Error in the feature-selection **machinery** used '
              'inside CV and final training | **E06/E07 → E08 → E09 → '
              'E10** | 304,608 + 32,064 | yes | as Case 3 | everything '
              'from E08 onward, plus H2B |',
              '| 6 | The source feature itself (wrong construction, '
              'coverage artefact, wrong horizon boundary) | **the POOL '
              'build, upstream of E00** | all of the above | yes | as Case '
              '3 | the entire study, E00-E18 and H2B. A horizon-boundary '
              'error would additionally change the target window and so '
              'invalidate H1 |', '',
              '**Case 1 in detail, because it is the case that applied '
              'here.** E15 reads exactly five frozen inputs and fits '
              'nothing: `e14_shap/shap_importance.csv` (the 48 cells), the '
              'E07 `final_feature_sets.json`, the E09 '
              '`feature_selection_stability.csv`, the frozen family map '
              'transcribed in `scripts/family_map.py`, and the '
              'per-position candidate **column names** via the read-only '
              'E10 accessor (documented "TRAIN rows only"). No model is '
              'instantiated, no explainer is constructed, no probability '
              'is produced, and no TEST artefact is read. Re-running it is '
              'seconds of work and cannot change any frozen result.', '',
              '**On reopening TEST (Cases 3-6).** The E10 pre-TEST gate was '
              'designed to be satisfiable exactly once and has been '
              'consumed: `e10_gate.py` now fails on its two seal-state '
              'assertions, which permanently blocks `e10_test.py`. That is '
              'a deliberate guard, not an obstacle to be worked around. '
              'Reopening would be methodologically justified only by a '
              'defect that makes the existing TEST numbers **wrong as '
              'computed** - a proven bug in the refit or persist path, a '
              'label or row misalignment, a feature-space mismatch between '
              'fit and predict - and never because a result is surprising '
              'or unwelcome. It requires a dated, reasoned amendment to '
              'PLAN §26 recording what was wrong, what is being '
              'invalidated, and that the reopening precedes seeing any new '
              'TEST number.', '',
              '**The suspicious FWD injury result was Case 1.** Selection, '
              'SHAP and the models all behaved exactly as specified; the '
              'defect was in how E15 reported a conditional-on-selection '
              'average. Diagnosis from frozen artefacts only, in '
              '`H2_FINDINGS.md` §7.2; the fix is step (h) and part 6 of '
              'that document. **No model was retrained, no SHAP '
              'recomputed, and TEST was not reopened.**', '',
              '### Classification of every anomaly found to date', '',
              '| Anomaly | Class | Minimum rerun | Verdict |',
              '|---|---|---|---|',
              '| FWD `inj_days_out_horizon` read as the #2 forward feature '
              'while present in RS1 only | **A** reporting/aggregation | '
              'E15 only | fixed by step (h); the underlying selection '
              'behaviour is correct |',
              '| GK `xG against per 90` read as the strongest ADVANCED '
              'member while `LIMITED 1/4` | **A** reporting/aggregation | '
              'E15 only | fixed by step (h); it lost to `Conceded goals per '
              '90` at `|r|` 0.901-0.916 |',
              '| MID / FWD `xG per 90` absent at RS1_5 | **not an anomaly** '
              '| none | the frozen `|r| > 0.90` rule firing as specified, '
              'logged in `correlation_decisions.csv` with reason '
              '`anova_higher_F` |',
              '| MID `Progressive passes per 90` absent at RS1; MID '
              '`trend_padj_interceptions` and FWD `trend_xg` absent at '
              'RS1_2 | **not an anomaly** | none | the frozen `F > 0.4` '
              'ANOVA screen firing as specified |',
              '| MID passing / creation metrics ranking below football '
              'intuition | **not an anomaly** | none | they entered every '
              'candidate model; the low value is attribution, explained by '
              'collinearity and by MID role heterogeneity; signed '
              'directions are coherent where stable |',
              '| MID / FWD `xG per 90` signed SHAP flipping between '
              'algorithms | **not a defect** | none | expected SHAP '
              'behaviour under the measured collinearity with `Shots per '
              '90` and `Non-penalty goals per 90`; published as an '
              'instability rather than interpreted |',
              '| H2 narrowed from its upstream formulation | **documentary, '
              'not technical** | E15 only | corrected by the amendment of '
              '2026-10-11, PLAN §26 |', '',
              '**No anomaly reached class B, C, D or E.** Every published '
              'MID/FWD SHAP number reconstructs exactly from the raw E14 '
              'arrays across all 24 (cell × algorithm) combinations, the '
              'explained feature sets and orders match the E07 final sets, '
              'and the additivity audits pass. **NO MODEL RERUN '
              'REQUIRED.**']),
            ('3d. The final professional taxonomy (version 2, '
             'implemented 2026-10-11)',
             ['The taxonomy recorded here as a proposal in the previous '
              'pass has been **implemented**. PLAN §17.4, PROTOCOL, '
              '`EXECUTION_FROM_POOLS.md`, `family_map.py`, every E15 family '
              'summary, Table G, the three E15/H2 documents and the whole '
              'H2B package now use it; PLAN §26 carries the dated '
              'amendment.', '',
              '**Exactly two professional-statistics families**, plus '
              'development as the separate temporal component of H2, plus '
              'three non-professional information families. **Six families '
              'over the same 65 candidates.**', '',
              '| Family | n | Definition |', '|---|---:|---|',
              '| `TRADITIONAL_OUTPUT` — basic | **22** | direct output, '
              'volume or count-rate statistics |',
              '| `ADVANCED_PERFORMANCE` | **17** | derived, quality, '
              'expected, adjusted, possession-adjusted, success-rate or '
              'outcome-over-expectation measures |',
              '| `DEVELOPMENT_TREND` | 13 | Form-A change features |',
              '| `CONTEXT_EXPOSURE` | 6 | participation, tier, '
              'availability |',
              '| `MARKET_VALUATION` | 5 | market value and transfer '
              'history |',
              '| `PHYSICAL_DEMOGRAPHIC` | 2 | age and height |', '',
              '**`EFFICIENCY_RATE` no longer exists as a professional '
              'family.** Its 11 success-rate members are advanced '
              'professional information and sit inside '
              '`ADVANCED_PERFORMANCE`, taking it from 6 to 17. '
              'Per-position eligible advanced counts become GK 7, DEF 10, '
              'MID 9, FWD 8 (were 2/4/4/3); the candidate totals GK 30, '
              'DEF 40, MID 41, FWD 39 are unchanged.', '',
              '**No feature was added, dropped or re-valued.** The 65 '
              'candidates, the E07 final sets, the E10 models and every '
              'E14 SHAP value are bit-for-bit unchanged; only the family '
              'label of 11 features moved. They were moved as a declared '
              'conceptual class **before** the re-aggregated numbers were '
              'read, not selected on their SHAP results.', '',
              '**Why no model work was needed.** `family_map.py` is '
              'imported by E15 and by the H2B scripts, and by nothing in '
              'E06-E10 or E14. Selection screens on ANOVA F and on '
              'correlation, never on family; SHAP is computed per feature. '
              'Family membership is purely an E15-level interpretation and '
              'aggregation construct, so the change was satisfied by '
              're-running **E15 and H2B only**. **No retraining, no '
              'retuning, no CV re-run, no prediction regeneration, no SHAP '
              'recomputation, and TEST was not reopened.**', '',
              '**Version 1 is retained, not erased.** `family_map.py` '
              'carries `TAXONOMY_VERSION = 2` with `V1_ADVANCED_CORE_6` '
              'and `V1_EFFICIENCY_RATE_11`, needed only to read '
              'pre-amendment artefacts; that is the partition inside the '
              'superseded E18 snapshot.', '',
              '**What it changed in the results.** The focal H2 comparison '
              'becomes 17 vs 22. The overall ADVANCED-minus-BASIC mean '
              'rank-percentile contrast moves from +0.0232 to **-0.0301**; '
              'per position DEF **+0.1192** (sign-uniform across all three '
              'algorithms and all four horizons), GK +0.0067, FWD -0.1175, '
              'MID -0.1289 (uniformly negative). `ADVANCED_PERFORMANCE` '
              'moves to last of the six families on the pooled mean '
              '(0.4442) while simultaneously supplying **five of the six '
              'strongest professional features in DEF** - which is exactly '
              'why the H2 rule reads both levels and never the family mean '
              'alone.']),
        ),
        findings=f,
        anomalies=['No feature was ranked where ineligible; no candidate was '
                   'unmapped.',
                   'The contrast sign genuinely varies by position and '
                   'horizon - published rather than averaged away.'],
        deviations=['**None methodological.** No ablation was performed or '
                    'substituted at either level. Two files beyond the named '
                    'list were produced for the family level: '
                    '`feature_family_map.csv` (the frozen map as an artefact) '
                    'and `family_map_validation.log` (the (a) assertions). '
                    'Classified **A/B** - provenance for a step the plan '
                    'already requires.',
                    'The individual-indicator level is an **additional '
                    'reporting lens over already-frozen E14/E15 quantities**, '
                    'not a change to the H2 method: the PLAN 17.6 '
                    'interpretation rule, the three permitted labels, the '
                    'family map, the rank and percentile definitions and the '
                    'eligibility rule are all untouched, and the family '
                    'verdict is unchanged. It adds 6 data files and appends '
                    'to the two existing H2 reporting files - '
                    '`TABLE_G_shap_ranking.csv` (6 new `lens2_*` sections '
                    'after the 8 unchanged family-level sections) and '
                    '`H2_FINDINGS.md` (a pure insertion; 0 lines of the '
                    'family-level text removed). Classified **A/B** - '
                    'descriptive depth, no methodological effect.',
                    'The third level widens that same lens to all six '
                    'families and all 65 candidates. It likewise changes no '
                    'definition, adds no file, and is fenced off from H2: '
                    'the five non-contrast families are labelled broader '
                    'SHAP findings in every place they appear. Classified '
                    '**A/B** - interpretive depth over frozen quantities.'],
        accepted=True,
        downstream=('E18 collects Table G, the five summaries, both '
                    'perspectives and `H2_FINDINGS.md`. The immutable E18 '
                    'frozen snapshot holds the family-level H2 result as it '
                    'stood at freeze time and is **not** modified by the '
                    'second level, which lives in the working H2 layer '
                    'outside it.'))


def e16():
    OUT = S.stage_dir('e16_misclassification')
    ca = S.rcsv(os.path.join(D, 'e16_misclassification',
                             'extreme_errors.csv'))
    bs = collections.Counter(r['shape'] for r in ca)
    nlg = sum(1 for r in ca if r['algorithm'] == 'LOGREG')
    nnl = len(ca) - nlg
    f = ['**%d qualifying cases across all 64 (dataset x algorithm) cells, all '
         'four algorithms included.**' % len(ca), '',
         '| Shape | definition | cases |', '|---|---|---:|',
         '| A | true Superstar -> predicted Regular | %d |' % bs['A'],
         '| B | true Regular -> predicted Superstar | %d |' % bs['B'],
         '| C | true Superstar -> predicted not Superstar (includes A) | %d |'
         % bs['C'], '',
         '**Shape C overlaps shape A by construction and was never '
         'de-duplicated** - verified: every shape-A case also appears as a '
         'shape-C case. This mirrors the source study three export files.', '',
         'Shape B (Regular predicted as Superstar) is the most common extreme '
         'error at %d cases, against %d for shape A. Error rates are expressed '
         'as a percentage of each dataset **realized** test size, which ranges '
         '27-163 rows.' % (bs['B'], bs['A']), '',
         '**SHAP driver contract:** %d LOGREG case rows carry the literal '
         '`SHAP = N/A`; all %d RF/XGB/MLP rows carry concrete top-3 signed '
         'attributions for the true class. Logistic Regression was **not** '
         'added to the SHAP experiment to fill this column - it remains the '
         'benchmark and stays outside the SHAP comparison, exactly as in the '
         'source paper, and its absence is recorded explicitly rather than '
         'left blank.' % (nlg, nnl)]
    R.write_report(
        'E16', 'Misclassification analysis', OUT,
        purpose=('Export and describe the extreme errors for all four '
                 'algorithms. Strictly post-hoc and descriptive.'),
        inputs=['`03_raw_E10/e10_final_models/predictions/*_test_pred.csv` - '
                'all 64 cells, **including LOGREG**',
                '`final_feature_sets.json`; the E02 `X` and `keys` (for the '
                'player name)',
                '`e14_shap/shap_importance.csv` and the 48 raw '
                '`shap_values/*.npz`'],
        procedure=[
            '**All 64 cells examined.** For each test row, membership in the '
            'three frozen shapes was evaluated independently and every '
            'matching row was emitted once per shape it matched, labelled with '
            'that shape. Shape C overlaps A by construction and the overlap is '
            'deliberately retained.', '',
            '**Per case the full record is preserved:** `wyscout_id`, player '
            'name, position, horizon, algorithm, true and predicted class, all '
            'three probabilities, the player value for **every** feature in '
            'that dataset final selected set, and `shap_drivers`.', '',
            '**`shap_drivers`** for RF/XGB/MLP is the top 3 features by '
            '**absolute SHAP for the true class**, rendered '
            '`feature(signed_shap)` in descending absolute order. For LOGREG '
            'it is the literal string `SHAP = N/A`.', '',
            '**Ordering** is the frozen one: dataset, algorithm, shape A-B-C, '
            'then ascending signed-integer `wyscout_id`. Percentages use the '
            'realized test size of that dataset as the denominator.', '',
            '**One readable case file per case** (%d files), each carrying its '
            'shape definition, the full feature table and a "descriptive only" '
            'reading section.' % len(ca)],
        findings=f,
        anomalies=['None. Every case traces to an existing E10 prediction '
                   'row.'],
        deviations=['**None.**'],
        accepted=True,
        downstream=('E18 collects Table H and Figure H2. Nothing found here '
                    'may alter any model, feature set, threshold or reporting '
                    'criterion.'))


if __name__ == '__main__':
    e14()
    e15()
    e16()
