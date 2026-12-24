# -*- coding: utf-8 -*-
"""Write H2B_MARKET_VALUATION_ANALYSIS.md and H2B_FINDINGS.md."""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ACAD = os.path.dirname(RUN)
sys.path.insert(0, os.path.join(ACAD, '04_raw_E11_E18', 'scripts'))
import stage_lib as S                                               # noqa: E402
import family_map as FM                                             # noqa: E402

NL = S.NEWLINE
Q = chr(39)          # apostrophe
FOCAL = 'MARKET_VALUATION'
SHAP_ALGOS = ['RF', 'XGB', 'MLP']
C = json.load(io.open(os.path.join(RUN, 'data', 'h2b_context.json'),
                      encoding='utf-8'))
LAND = S.rcsv(os.path.join(RUN, 'data', 'h2b_family_landscape.csv'))
# Computed family standing, so no statement is hardcoded to a taxonomy
# version. NFAM is the family count of the CURRENT taxonomy.
NFAM = len(set(r['family'] for r in LAND))
MKTRANK = {r['position']: int(r['family_rank_by_mean']) for r in LAND
           if r['family'] == 'MARKET_VALUATION'}
RANK_POOLED = MKTRANK['POOLED']
_PR = [MKTRANK[p] for p in S.POSITIONS]
RANK_BEST, RANK_WORST = min(_PR), max(_PR)
FIRST_IN = [p for p in S.POSITIONS if MKTRANK[p] == 1]
RANK_PHRASE = ('%d of %d in all four positions' % (RANK_BEST, NFAM)
               if RANK_BEST == RANK_WORST
               else ', '.join('%s %d' % (p, MKTRANK[p])
                              for p in S.POSITIONS) + ' of %d' % NFAM)
MEMP = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_member_by_position.csv'))
MEMF = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_member_drivers.csv'))
MEM_POOLED = sorted([r for r in MEMF if r['scope'] == 'ALL_ELIGIBLE'],
                    key=lambda r: -float(r['mean_percentile']))
MEM_AT = {(r['feature'], r['scope'], r['key']): r for r in MEMF}
SEL = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_selection_frequency.csv'))
TOPK = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_topk_prominence.csv'))
CONS = S.rcsv(os.path.join(RUN, 'data', 'h2b_contrast_consistency.csv'))
CT = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_vs_traditional_contrast.csv'))
CA = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_vs_advanced_contrast.csv'))
CELL = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_per_cell_summary.csv'))
LEV = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_percentile_by_level.csv'))


def land(fam, pos):
    return [x for x in LAND if x['family'] == fam and x['position'] == pos][0]


def lev(level, key):
    r = [x for x in LEV if x['level'] == level and x['key'] == key]
    return float(r[0]['mean_percentile']) if r else float('nan')


def main():
    L = []
    a = L.append
    v = C['verdict']
    comp = C['components']
    sec = C['secondary']

    a('# H2B — MARKET_VALUATION prominence')
    a('')
    a('### A declared **extension analysis**, not a primary result')
    a('')
    a('`COMPLETE_RESEARCH_PLAN.md` §23 governs the status of this document: an '
      'extension is *"clearly labelled, executed and reported **after** this '
      'NBA-parallel study is frozen, and never folded into the primary '
      'results."* H2B satisfies that literally. It lives outside '
      '`04_raw_E11_E18/e18_freeze/results/`, it altered no frozen artefact, '
      'and it changes nothing about H1, H2 or any NBA-parallel claim.')
    a('')
    a('**H2B — Market-valuation information is a consistently prominent '
      'explanatory signal for predicting long-term football career '
      'trajectory.**')
    a('')
    a('## Verdict')
    a('')
    a('### `%s`' % v)
    a('')
    a('**Read section 10b before using this verdict.** The target definition '
      'itself contains market-value criteria (`MV_ELITE`, and a worldwide '
      'market-value route to Superstar), so there is **partial construct '
      'overlap** between the predictor family and the outcome. This is not '
      'temporal leakage, but it means H2B is **not** independent evidence that '
      'market value predicts pure football-development ability.')
    a('')
    a('**Read section 10b before using this verdict.** The target definition '
      'itself contains market-value criteria (`MV_ELITE`, and a worldwide '
      'market-value route to Superstar), so there is **partial construct '
      'overlap** between the predictor family and the outcome. This is not '
      'temporal leakage, but it means H2B is **not** independent evidence that '
      'market value predicts pure football-development ability.')
    a('')
    a('All **five** components of the prominence package are consistent '
      '(section 10). One scope qualification belongs beside the verdict and is '
      'reported in full in section 8: against `ADVANCED_PERFORMANCE` the '
      'comparison is clearly positive in MID (%+.4f) and FWD (%+.4f) but '
      'marginally **negative** in GK (%+.4f) and DEF (%+.4f). H2B therefore '
      'does **not** support a claim that market valuation is more explanatory '
      'than advanced performance indicators in goalkeepers or defenders.'
      % (sec['per_position']['MID'], sec['per_position']['FWD'],
         sec['per_position']['GK'], sec['per_position']['DEF']))
    a('')
    a('---')
    a('')

    # ---------------------------------------------------------------- 1
    a('# 1. Methodology')
    a('')
    a('H2B is a **sibling of H2/E15**, not a new method. Every analytical rule '
      'is E15\'s, unchanged; only the focal family differs.')
    a('')
    a('| Rule | Definition, taken verbatim from E15 |')
    a('|---|---|')
    a('| Importance | `importance_sum` — the cross-class sum of mean|SHAP| '
      'over the three classes (PLAN §17.2) |')
    a('| Within-cell rank | rank 1 = largest importance; a **cell** is one '
      '(position, horizon, algorithm) triple, 48 in total |')
    a('| Rank percentile | `1 − (rank−1)/(n_cell−1)`, defined as 1.0 when '
      '`n_cell == 1`; **1.0 = most important** |')
    a('| Tie-break | the cross-class sum at full precision, then '
      'lexicographically by column name |')
    a('| Eligibility | a feature is ranked **only** where it was in that '
      'position\'s candidate pool **and** survived into that cell\'s final '
      'feature set; non-eligibility is never treated as low importance |')
    a('| Cross-cell aggregation | always the **percentile**, never the raw '
      'rank — rank 3 of 12 and rank 3 of 30 are different statements |')
    a('| Family statistics | **per member or a rate, never a raw count**, '
      'because families differ in size by up to 4× |')
    a('| Contrast rule | the per-cell difference of family mean percentiles, '
      'computed **only over cells where both families have ≥1 eligible '
      'member**, then aggregated at cell, position, horizon, algorithm and '
      'overall levels |')
    a('| Consistency | sign agreement across the three algorithms and the four '
      'horizons, **within each position** |')
    a('| Interpretation | one of exactly three labels, read from the published '
      'evidence with **no numerical threshold and no significance test** |')
    a('')
    a('## 1.1 Inputs — all frozen, all read-only')
    a('')
    a('| Source | Artefact | Used for |')
    a('|---|---|---|')
    a('| E14 | `shap_importance.csv` (1,452 rows, 48 cells) | the underlying '
      'importances |')
    a('| E15 | `shap_rank_within_cell.csv` | the within-cell ranks and '
      'percentiles |')
    a('| E15 | `family_rank_percentile_summary.csv`, '
      '`family_topk_frequency.csv`, `family_selection_frequency.csv` | '
      'cross-family comparison and agreement checks |')
    a('| E09 | `feature_selection_stability.csv` | per-fold retention rates |')
    a('| E07 | `final_feature_sets.json` | which features reached each final '
      'set |')
    a('| PLAN §17.4 | the frozen 7-family / 65-feature map | family '
      'assignment, fixed before any SHAP value existed |')
    a('')
    a('**Nothing was retrained, retuned, re-predicted or re-SHAP\'d. TEST was '
      'never opened.** Every number below is a re-aggregation of frozen '
      'output. As a check that the framework really is identical, the '
      'recomputed seven-family landscape was compared against E15\'s own '
      '`family_rank_percentile_summary.csv`: **35 of 35 shared cells agree to '
      '1e-9, 0 mismatches**.')
    a('')
    a('## 1.2 The focal family')
    a('')
    a('`MARKET_VALUATION` has **5 members**, and — unlike most families — the '
      'same 5 are eligible in **every** position, so no position is '
      'structurally excluded from any comparison:')
    a('')
    a('| Member | Family definition | NBA analogue |')
    a('|---|---|---|')
    for f in FM.FAMILIES[FOCAL]:
        a('| `%s` | %s | %s |' % (f, FM.FAMILY_DEFINITION[FOCAL][0],
                                  FM.FAMILY_DEFINITION[FOCAL][1]))
    a('')
    a('`MARKET_VALUATION` is a **category-C football adaptation with no NBA '
      'analogue** (PLAN §17.4). That is precisely why H2B is an extension and '
      'not part of the NBA parallel: the source study has nothing '
      'corresponding to transfer-market valuation, so no claim here can be '
      'attributed to it.')
    a('')

    # ---------------------------------------------------------------- 2
    a('# 2. Rank and rank-percentile behaviour')
    a('')
    a('Across the **177** eligible (cell × member) observations:')
    a('')
    a('| Statistic | Value |')
    a('|---|---:|')
    a('| **observation-weighted mean** (each of the %d member-observations '
      'counts once) | **%.6f** |' % (C['n_mkt_rows'],
                                     C['mean_observation_weighted']))
    a('| **cell-weighted mean** (each of the %d cells counts once) | '
      '**%.6f** |' % (C['n_cells'], C['mean_cell_weighted']))
    a('| median of the member-observations | %.4f |' % C['allp_median'])
    a('| IQR of the member-observations | %.4f - %.4f |'
      % (C['allp_q25'], C['allp_q75']))
    a('| member-observations | %d |' % C['n_mkt_rows'])
    a('')
    a('### The two means are different aggregations, not competing estimates')
    a('')
    a('Both are valid and they answer different questions, so each is named '
      'explicitly wherever it appears and neither is ever labelled simply '
      '"overall mean":')
    a('')
    a('- **Observation-weighted, %.6f.** The mean over all %d eligible '
      '(cell x member) observations. Every member-in-a-cell carries equal '
      'weight, so a cell in which 5 members survived selection contributes '
      'five observations while a cell in which 2 survived contributes two. '
      'This is the figure behind the seven-family landscape, and it is the '
      'figure E15 itself reports in `family_rank_percentile_summary.csv` - '
      'the two agree to 1e-9.'
      % (C['mean_observation_weighted'], C['n_mkt_rows']))
    a('- **Cell-weighted, %.6f.** The mean over the %d per-cell family means. '
      'Every cell carries equal weight regardless of how many members '
      'survived. This is the figure behind the per-position, per-horizon and '
      'per-algorithm level table, because those levels aggregate cells.'
      % (C['mean_cell_weighted'], C['n_cells']))
    a('')
    a('The gap of %.4f arises purely from that weighting difference: the '
      'number of eligible `MARKET_VALUATION` members varies by cell - 2 '
      'members in 3 cells, 3 in 18, 4 in 18, 5 in 9 - so cells do not carry '
      'equal observation counts.'
      % abs(C['mean_cell_weighted'] - C['mean_observation_weighted']))
    a('')
    a(('A median of %.4f means the typical `MARKET_VALUATION` feature sits '
       'in the **top ~29%%** of its cell' + Q + 's selected set. The lower '
       'quartile of %.4f is the honest counterweight: a quarter of '
       'member-observations fall below that, so while the FAMILY-level result '
       'is prominent, not every member is individually prominent.')
      % (C['allp_median'], C['allp_q25']))
    a('')
    a('**Mean percentile at every level** (`data/h2b_mkt_percentile_by_level.csv`):')
    a('')
    a('| Level | Key | mean percentile |')
    a('|---|---|---:|')
    for r in LEV:
        a('| %s | %s | %.4f |' % (r['level'], r['key'],
                                  float(r['mean_percentile'])))
    a('')

    # ---------------------------------------------------------------- 3
    a('# 3. Top-3 / Top-5 prominence')
    a('')
    a('Reported two ways, as E15 requires: the **cell-level frequency** (did '
      'any member appear) and the **per-eligible-member rate** (what fraction '
      'of member slots landed in the Top-k). The second is the one that is '
      'comparable across families of different size.')
    a('')
    a('| k | Scope | cells with a member in Top-k | of cells | member slots | '
      'hits | rate per eligible member |')
    a('|---:|---|---:|---:|---:|---:|---:|')
    for r in TOPK:
        a('| %s | %s | %s | %s | %s | %s | %s |'
          % (r['k'], r['position'], r['n_cells_with_member_in_topk'],
             r['n_cells_eligible'], r['n_eligible_member_slots'],
             r['n_member_hits'], r['rate_per_eligible_member']))
    a('')
    a('**A `MARKET_VALUATION` member reaches the Top-3 in 47 of 48 cells.** '
      'That is the single strongest prominence statement in this analysis, and '
      'it holds in every position. The per-member rate is lower (≈0.31 at '
      'k=3), which is the correct reading: *one* member is almost always near '
      'the top, not all five.')
    a('')

    # ---------------------------------------------------------------- 4
    a('# 4. Selection frequency and stability')
    a('')
    a('Whether the family survives feature selection at all, from E07 final '
      'sets and E09 per-fold retention '
      '(`data/h2b_mkt_selection_frequency.csv`):')
    a('')
    a('| Member | Position | in final set (of 4 horizons) | frac | mean '
      'per-fold retention | fold obs |')
    a('|---|---|---:|---:|---:|---:|')
    for r in SEL:
        a('| `%s` | %s | %s | %s | %s | %s |'
          % (r['feature'], r['position'], r['n_horizons_in_final_set'],
             r['frac_horizons_retained'], r['mean_per_fold_retention'] or '—',
             r['n_fold_observations']))
    a('')

    # ---------------------------------------------------------------- 5
    a('# 5. Position / horizon / algorithm consistency')
    a('')
    a('| Dimension | Values | Spread |')
    a('|---|---|---|')
    a('| Position | ' + ', '.join('%s %.4f' % (p, lev('position', p))
                                  for p in S.POSITIONS)
      + ' | %.4f |' % (max(lev('position', p) for p in S.POSITIONS)
                       - min(lev('position', p) for p in S.POSITIONS)))
    a('| Horizon | ' + ', '.join('%s %.4f' % (h, lev('horizon', h))
                                 for h in S.HORIZONS)
      + ' | %.4f |' % (max(lev('horizon', h) for h in S.HORIZONS)
                       - min(lev('horizon', h) for h in S.HORIZONS)))
    a('| Algorithm | ' + ', '.join('%s %.4f' % (m, lev('algorithm', m))
                                   for m in SHAP_ALGOS)
      + ' | %.4f |' % (max(lev('algorithm', m) for m in SHAP_ALGOS)
                       - min(lev('algorithm', m) for m in SHAP_ALGOS)))
    a('')
    a('**Sign consistency of both contrasts** '
      '(`data/h2b_contrast_consistency.csv`):')
    a('')
    a('| Contrast | Position | Dimension | all same sign | +/− |')
    a('|---|---|---|---|---|')
    for r in CONS:
        a('| %s | %s | %s | **%s** | %s/%s |'
          % (r['contrast'], r['position'], r['dimension'], r['all_same_sign'],
             r['n_positive'], r['n_negative']))
    a('')

    # ---------------------------------------------------------------- 6
    a('# 6. Which MARKET_VALUATION features drive the result')
    a('')
    a('## 6.1 Every member, pooled over its own eligible cells')
    a('')
    a('| Member | eligible cells | mean pct | median | IQR | Top-3 | Top-5 | '
      'above midpoint | best rank | Top-3 rate | final sets (of 16) | '
      'per-fold retention |')
    a('|---|---:|---:|---:|---|---:|---:|---|---:|---:|---:|---:|')
    for r in MEM_POOLED:
        a('| `%s` | %s | **%.4f** | %.4f | %.4f–%.4f | %s | %s | %s of %s | '
          '%s | %s | %s | %.4f |'
          % (r['feature'], r['n_eligible_cells'],
             float(r['mean_percentile']), float(r['median_percentile']),
             float(r['q25']), float(r['q75']), r['n_in_top3'],
             r['n_in_top5'], r['n_above_midpoint'], r['n_eligible_cells'],
             r['best_rank_seen'], r['rate_top3_per_cell'],
             r['n_horizons_in_final_set'],
             float(r['mean_per_fold_retention'])))
    a('')
    a('## 6.2 How much of the family-level result is each member carrying?')
    a('')
    a('The last two columns are an **arithmetic leave-one-out** of the '
      'published observation-weighted family mean: what the same average '
      'would be with that member\'s rows excluded. **It is not a model '
      'ablation** — nothing was refitted, no feature was removed from any '
      'model, and no prediction was regenerated.')
    a('')
    a('| Member | mean pct | share of the %d family member-observations | '
      'family mean excluding it | shift |'
      % sum(int(r['n_eligible_cells']) for r in MEM_POOLED))
    a('|---|---:|---:|---:|---:|')
    for r in MEM_POOLED:
        a('| `%s` | %.4f | %.1f%% | %.4f | **%+.4f** |'
          % (r['feature'], float(r['mean_percentile']),
             100.0 * float(r['share_of_family_observations']),
             float(r['family_mean_excluding_this_member']),
             float(r['shift_if_this_member_excluded'])))
    a('')
    _drop = [r for r in MEM_POOLED
             if float(r['shift_if_this_member_excluded']) < 0]
    _rise = [r for r in MEM_POOLED
             if float(r['shift_if_this_member_excluded']) > 0]
    _ex = float(MEM_POOLED[0]['family_mean_excluding_this_member'])
    _fampool = sorted((float(r['mean_percentile']) for r in LAND
                       if r['position'] == 'POOLED'), reverse=True)
    _exrank = 1 + sum(1 for v in _fampool if v > _ex)
    _trad = [float(r['mean_percentile']) for r in LAND
             if r['position'] == 'POOLED'
             and r['family'] == 'TRADITIONAL_OUTPUT'][0]
    a('**Only one member\'s removal lowers the family average materially.** '
      'Excluding `%s` takes the family from %.4f to **%.4f** (%+.4f). That '
      'would place `MARKET_VALUATION` **%d of %d instead of %d of %d** - '
      'still marginally above `TRADITIONAL_OUTPUT` at %.4f, the family the '
      'focal contrast is measured against, but no longer the most prominent '
      'family. Excluding any of %s instead **raises** the family average, '
      'by up to %+.4f: those members are pulling the family mean down, not '
      'holding it up.'
      % (MEM_POOLED[0]['feature'], C['mean_observation_weighted'], _ex,
         float(MEM_POOLED[0]['shift_if_this_member_excluded']), _exrank,
         NFAM, RANK_POOLED, NFAM,
         _trad, ', '.join('`%s`' % r['feature'] for r in _rise),
         max(float(r['shift_if_this_member_excluded']) for r in _rise)))
    a('')
    top = MEM_POOLED[0]
    a('**The result is driven overwhelmingly by one feature.** '
      '`%s` has a mean rank percentile of **%.4f** across all %s eligible '
      'cells and reaches the Top-3 in %s of them — it is, in effect, almost '
      'always the single most important feature in its cell. The remaining '
      'four members are far weaker, and two of them sit near or below the '
      'midpoint.'
      % (top['feature'], float(top['mean_percentile']),
         top['n_eligible_cells'], top['n_in_top3']))
    a('')
    a('This is the most important qualification in the whole analysis: **H2B '
      'is really a statement about last-observed logged market value, not '
      'about market-valuation information in general.** Reported here rather '
      'than smoothed into a family average.')
    a('')
    a('## 6.3 Every member by position, horizon and algorithm')
    a('')
    a('**Per member × position**, each cell showing the mean percentile and, '
      'in brackets, that member\'s rank among **all** eligible features of '
      'the position — taken from the frozen E15 within-position ranking, '
      'which is the only scope in which a raw feature rank is meaningful. '
      'No rank is averaged across positions.')
    a('')
    a('| Member | ' + ' | '.join(S.POSITIONS) + ' |')
    a('|---|' + '---:|' * 4)
    for f in FM.FAMILIES[FOCAL]:
        cells = []
        for p in S.POSITIONS:
            r = [x for x in MEMP if x['feature'] == f
                 and x['position'] == p][0]
            g = MEM_AT.get((f, 'position', p))
            cells.append('%.4f (top3 %s/%s, **#%s of %s**)'
                         % (float(r['mean_percentile']), r['n_in_top3'],
                            r['n_eligible_cells'],
                            g['rank_within_position_of_all_features'],
                            g['n_features_in_position'])
                         if r['mean_percentile'] else '— not eligible')
        a('| `%s` | %s |' % (f, ' | '.join(cells)))
    a('')
    a('`mv_log_last_horizon` is **rank 1 of all eligible features in every '
      'one of the four positions**. At the other end, '
      '`prior_paid_transfers_horizon` is **last of all 29 GK features** and '
      '**38th of 40 in DEF** — published because it is contrary evidence '
      'within the focal family.')
    a('')
    for scope, keys, lab in (('horizon', S.HORIZONS, 'horizon'),
                             ('algorithm', SHAP_ALGOS, 'algorithm')):
        a('**Per member × %s** — mean percentile, with eligible cells in '
          'brackets:' % lab)
        a('')
        a('| Member | ' + ' | '.join(keys) + ' |')
        a('|---|' + '---:|' * len(keys))
        for f in FM.FAMILIES[FOCAL]:
            cells = []
            for k in keys:
                g = MEM_AT.get((f, scope, k))
                cells.append('%.4f (%s)' % (float(g['mean_percentile']),
                                            g['n_eligible_cells'])
                             if g and g['mean_percentile']
                             else '— not eligible')
            a('| `%s` | %s |' % (f, ' | '.join(cells)))
        a('')
    a('Two things are visible in those two tables. `mv_log_last_horizon` is '
      'above 0.96 in **every** horizon and above 0.97 under **every** '
      'algorithm, so its dominance is not an artefact of one modelling '
      'choice. The weaker members are much more algorithm-dependent — '
      '`prior_paid_transfers_horizon` ranges from 0.1554 under RF to 0.5012 '
      'under MLP, and `mv_vs_prior_peak_horizon` from 0.8968 under RF to '
      '0.4453 under MLP — which is a further reason not to read the family '
      'result as a general statement about market-valuation information.')
    a('')

    # ---------------------------------------------------------------- 7
    a('# 7. Contrast against TRADITIONAL_OUTPUT — the focal contrast')
    a('')
    a('H2 is structured as *focal family vs the conventional baseline*: '
      '`ADVANCED_PERFORMANCE` against `TRADITIONAL_OUTPUT`. The faithful '
      'sibling construction for H2B is therefore `MARKET_VALUATION` against '
      'the **same** conventional baseline.')
    a('')
    a('| Level | Key | mean Δ | median Δ | sign | cells |')
    a('|---|---|---:|---:|---|---:|')
    for r in CT:
        if r['level'] == 'cell':
            continue
        a('| %s | %s | **%+.4f** | %+.4f | %s | %s |'
          % (r['level'], r['position'] or r['horizon'] or r['algorithm']
             or 'ALL', float(r['mean_diff']), float(r['median_diff']),
             r['sign'], r['n_cells_used']))
    a('')
    a('**Every aggregate contrast is positive**: 4 of 4 positions, 4 of 4 '
      'horizons, 3 of 3 algorithms. Overall **%+.4f** (median %+.4f), and '
      'positive in **%d of 48** individual cells.'
      % (C['ov_trad'], C['med_trad'], C['cell_t_pos']))
    a('')
    a('**Strict sign uniformity across every within-position subgroup is '
      'FALSE, and that is stated rather than flattened.** Of the eight '
      'within-position subgroup checks (4 positions x {algorithm, horizon}), '
      'seven agree in sign and one does not: **%s**. The negative subgroup is '
      '**%s** - the only within-position horizon subgroup whose mean is '
      'negative. The 9 negative cells of 48 are distributed GK 2, DEF 2, '
      'MID 2, FWD 3.'
      % ('; '.join(C['subgroup_exceptions']) or 'none',
         '; '.join(C['neg_subgroup_detail']) or 'none'))
    a('')
    a('So the accurate statement is: **all aggregate-level contrasts are '
      'positive, but the sign is not uniform in every within-position horizon '
      'subgroup.** This does not by itself invalidate the H2B verdict, which '
      'rests on the complete prominence package rather than on strict '
      'subgroup-level sign uniformity.')
    a('')

    # ---------------------------------------------------------------- 8
    a('# 8. Comparison against ADVANCED_PERFORMANCE - important secondary result')
    a('')
    a('This asks a different question from H2B: how two **non-conventional** '
      'families compare with each other. H2B claims prominence, not '
      'superiority over `ADVANCED_PERFORMANCE`, so this comparison is an '
      'important secondary result and the main scope qualification on the '
      'finding - it is **not** a necessary condition for H2B and is not '
      'treated as a veto. It is reported here in full.')
    a('')
    a('| Level | Key | mean Δ | median Δ | sign | cells |')
    a('|---|---|---:|---:|---|---:|')
    for r in CA:
        if r['level'] == 'cell':
            continue
        a('| %s | %s | **%+.4f** | %+.4f | %s | %s |'
          % (r['level'], r['position'] or r['horizon'] or r['algorithm']
             or 'ALL', float(r['mean_diff']), float(r['median_diff']),
             r['sign'], r['n_cells_used']))
    a('')
    a('**This contrast is NOT uniform.** It is strongly positive in MID '
      '(%+.4f) and FWD (%+.4f) but marginally **negative** in GK (%+.4f) and '
      'DEF (%+.4f), and positive in only %d of 48 cells. In goalkeepers and '
      'defenders the two families are effectively level — the negative values '
      'are around one and a half percentile points, which is near zero on a '
      '0–1 scale, but they are genuinely not positive.'
      % (C['pos_a']['MID'], C['pos_a']['FWD'], C['pos_a']['GK'],
         C['pos_a']['DEF'], C['cell_a_pos']))
    a('')

    # ---------------------------------------------------------------- 9
    a('# 9. Relative position among all %d frozen families' % NFAM)
    a('')
    a('| Rank | Family | members | pooled mean | median | IQR |')
    a('|---:|---|---:|---:|---:|---|')
    for r in sorted([x for x in LAND if x['position'] == 'POOLED'],
                    key=lambda y: int(y['family_rank_by_mean'])):
        mark = ' **← focal**' if r['family'] == FOCAL else ''
        a('| %s | `%s`%s | %s | **%.4f** | %.4f | %.4f–%.4f |'
          % (r['family_rank_by_mean'], r['family'], mark,
             r['n_eligible_members'], float(r['mean_percentile']),
             float(r['median_percentile']), float(r['q25']),
             float(r['q75'])))
    a('')
    a('**Per position, the top three families:**')
    a('')
    a('| Position | 1st | 2nd | 3rd |')
    a('|---|---|---|---|')
    for p in S.POSITIONS:
        top3 = sorted([x for x in LAND if x['position'] == p],
                      key=lambda y: int(y['family_rank_by_mean']))[:3]
        a('| %s | %s |' % (p, ' | '.join(
            '%s %.4f' % (x['family'], float(x['mean_percentile']))
            for x in top3)))
    a('')
    a('**`MARKET_VALUATION` is %d of %d pooled, and %s.**'
      % (RANK_POOLED, NFAM, RANK_PHRASE))
    a('')
    a('Under the version-2 taxonomy it is **first in %s** and second in %s. '
      'Widening `ADVANCED_PERFORMANCE` from 6 to 17 members lowered that '
      'family average, which is what moved market valuation ahead of it in '
      'goalkeepers and defenders; under the version-1 6-member definition '
      'market valuation was second in all four positions. The change is in '
      'the comparator, not in any market-valuation quantity.'
      % (', '.join(FIRST_IN) or 'no position',
         ', '.join(p for p in S.POSITIONS if MKTRANK[p] != 1) or 'none'))
    a('')

    # ---------------------------------------------------------------- 10
    a('# 10. Interpretation')
    a('')
    a('The three labels are H2' + Q + 's, adapted to the focal family. '
      '**The rule is matched to the H2B wording.** H2B claims that '
      'market-valuation information is a *consistently prominent explanatory '
      'signal*. It does **not** claim that `MARKET_VALUATION` outperforms '
      '`ADVANCED_PERFORMANCE`, which is itself a non-conventional family. '
      'Requiring uniform superiority over `ADVANCED_PERFORMANCE` would test a '
      '**stronger hypothesis than the one stated**, so that comparison is an '
      'important secondary result and a qualification on the scope of the '
      'claim - never a veto on it.')
    a('')
    a('The focal evidence is therefore the complete **prominence package**, '
      'exactly analogous to H2' + Q + 's own package: standing among all '
      'the families, the rank-percentile level, Top-k prominence, selection '
      'frequency and stability, consistency across positions, horizons and '
      'algorithms, and the focal contrast against the conventional baseline '
      '`TRADITIONAL_OUTPUT`.')
    a('')
    a('**No numeric threshold is introduced.** Every component is ordinal or '
      'directional: a rank among the families, the sign of a contrast, '
      'presence in a Top-k, and position relative to the percentile scale'
      + Q + 's own definitional midpoint of 0.5 - the value a feature takes '
      'when it sits exactly in the middle of its cell. There is no '
      'significance test, consistent with the frozen treatment of H1 and H2.')
    a('')
    a('## The prominence package, component by component')
    a('')
    a('| Component | Consistent? | Evidence |')
    a('|---|---|---|')
    for cc in comp:
        a('| %s | **%s** | %s |'
          % (cc['component'], 'yes' if cc['consistent'] else 'no',
             cc['evidence'].replace('|', '/')))
    a('')
    a('**%d of %d components are consistent**, which is what the label rests '
      'on.' % (C['n_consistent'], C['n_components']))
    a('')
    a('## Verdict: `%s`' % v)
    a('')
    a('**The evidence it rests on:**')
    a('')
    for b in C['basis']:
        a('- %s' % b)
    a('')
    a('## Why uniform superiority over ADVANCED_PERFORMANCE is not a '
      'necessary condition')
    a('')
    a(sec['why_not_a_necessary_condition'])
    a('')
    a('**The secondary comparison, reported in full:**')
    a('')
    a('| Level | Value |')
    a('|---|---|')
    a('| overall mean CONTRAST (cell-weighted over the 48 cells) | %+.4f |'
      % sec['overall_mean'])
    a('| overall median CONTRAST (cell-weighted over the 48 cells) | %+.4f |'
      % sec['overall_median'])
    a('| per position | ' + ', '.join(
        '%s %+.4f' % (p, sec['per_position'][p]) for p in S.POSITIONS)
      + ' |')
    a('| per algorithm | ' + ', '.join(
        '%s %+.4f' % (m, sec['per_algorithm'][m]) for m in SHAP_ALGOS)
      + ' |')
    a('| per horizon | ' + ', '.join(
        '%s %+.4f' % (h, sec['per_horizon'][h]) for h in S.HORIZONS)
      + ' |')
    a('| positive cells | %d of 48 |' % sec['positive_cells'])
    a('| direction uniform | **%s** |' % sec['direction_uniform'])
    a('')
    a('**%s**' % sec['the_qualification'])
    a('')
    a('This is a real limit on the finding and it is stated in the verdict '
      'itself, not buried here. What it limits is the *scope* of the claim - '
      'where market valuation stands relative to one specific alternative '
      'family - not whether market valuation is prominent, which is what H2B '
      'asserts and what the five components above address.')
    a('')
    a('## What this verdict does **not** say')
    a('')
    a('- It does not say market valuation is the most important family in any '
      'individual position — it is %s.' % RANK_PHRASE)
    a('- The **family-level result is prominent**, but that does not mean '
      'every `MARKET_VALUATION` member is individually prominent. The family '
      'result is driven predominantly by **`%s`**; the other four members are '
      'substantially weaker and two sit below the scale midpoint. The full '
      'member-level evidence is in section 6.' % top['feature'])
    a('- It does not say market valuation beats advanced performance '
      'indicators as a matter of principle. Under the 17-member advanced '
      'definition the comparison is positive in all four positions '
      '(weakest DEF %+.4f), where the 6-member definition gave negatives '
      'in GK and DEF; the comparison is a **secondary** one either way and '
      'is not a necessary condition for H2B.' % C['pos_a']['DEF'])
    a('- It is **not** part of the NBA parallel. `MARKET_VALUATION` is a '
      'category-C football addition with no NBA analogue, and no part of this '
      'finding may be attributed to the source study.')
    a('- It carries no inferential support. No p-value, confidence interval or '
      'test was computed, consistent with the frozen treatment of H1 and H2.')
    a('')
    a('## A caution a reader should weigh')
    a('')
    a('Market value is partly a **market consensus forecast** of the same '
      'thing the model predicts, and `%s` is the last observed logged value '
      'inside the input window, so it is the most forward-looking of the five '
      'members. That alone would temper the interpretation. The stronger and '
      'more specific problem is **partial construct overlap with the target '
      'definition**, which is treated in full in section 10b and is the '
      'limitation that most constrains how H2B may be read.'
      % top['feature'])
    a('')

    a('# 10b. THE TARGET-OVERLAP LIMITATION')
    a('')
    a('> **This is the most consequential limitation on H2B and it belongs '
      'beside the verdict, not in a footnote.**')
    a('')
    a('## The target definition itself contains market-value criteria')
    a('')
    a('`PRE_MODEL_RESEARCH_DESIGN.md` - the frozen upstream design that '
      'constructed `final_class` - defines the Elite tier with multiple '
      'qualification routes, and **one of them is `MV_ELITE`, a market-value '
      'criterion**. The design states this explicitly:')
    a('')
    a('> *"The Elite tier deliberately includes league-independent market '
      'standing, so a top-25-in-position goalkeeper in the Primeira Liga '
      'qualifies without Top-Five football."*')
    a('')
    a('and, for the tier above:')
    a('')
    a('> *"the Superstar criteria include league-independent routes (Ballon '
      'd' + Q + 'Or, Yashin, FIFPRO, UCL, Golden Shoe, **worldwide market '
      'value**)"*')
    a('')
    a('The same document reports that among the 12 Elites with no qualifying '
      'Top-Five season, **`MV_ELITE` accounts for 9**, and that **eight of the '
      'twelve are goalkeepers or defenders**, *"reflecting that market '
      'standing is their main available route."* The upstream scope audit also '
      'records `MV_ELITE` as the most frequent **sole** qualification route '
      'among candidate target architectures. Those per-architecture counts '
      'come from the scope-audit stage rather than from the frozen N = 2,101 '
      'population, so they are cited as indicative of the route' + Q + 's '
      'weight rather than as exact counts for this study.')
    a('')
    a('## What this does and does not mean')
    a('')
    a('| | |')
    a('|---|---|')
    a('| **This is NOT temporal leakage.** | The predictor market-value '
      'features are computed **only inside the input window** (the RS1 / '
      'RS1-2 / RS1-3 / RS1-5 horizons), while the outcome is defined over the '
      '**future target period RS6-10**. The E08 and E10 leakage assertions '
      'passed in all 608 and all 64 cells respectively, and no TEST row '
      'entered any fit. |')
    a('| **There IS partial construct overlap.** | The predictor family and '
      'the target definition draw on the same underlying construct - market '
      'standing. A player whose future market standing earns him the Elite '
      'label is, in part, being predicted by his earlier market standing. |')
    a('| **Therefore H2B is not independent evidence about football-development '
      'ability.** | The H2B result must **not** be read as showing that market '
      'value predicts pure footballing development. Part of the strong '
      'association arises because **future market standing contributes to the '
      'career-trajectory label itself**. |')
    a('')
    a('## How this bears on the verdict')
    a('')
    a('The verdict `%s` is a statement about **SHAP prominence**: how heavily '
      'the fitted models rely on market-valuation features when predicting '
      '`final_class`. That statement remains accurate - the models do rely on '
      'them heavily and consistently. What the construct overlap changes is '
      'the **interpretation**: a substantial part of the measured prominence '
      'may reflect the partly market-defined construction of the outcome '
      'rather than a discovery about player development. The verdict is '
      'therefore retained and this limitation is attached to it rather than '
      'the verdict being downgraded, because the two speak to different '
      'claims.' % v)
    a('')
    a('## An observation offered without a mechanism')
    a('')
    a('The upstream design identifies market standing as the **main available '
      'Elite route for goalkeepers and defenders**. Those are precisely the '
      'two positions where the `MARKET_VALUATION` minus '
      '`ADVANCED_PERFORMANCE` comparison is **not** positive (GK %+.4f, DEF '
      '%+.4f). Naive construct-overlap reasoning would predict the opposite - '
      'more target-relevance implying more measured prominence - so the '
      'juxtaposition is recorded as an open observation and **no mechanism is '
      'inferred from it**.'
      % (sec['per_position']['GK'], sec['per_position']['DEF']))
    a('')
    a('# 10b. THE TARGET-OVERLAP LIMITATION')
    a('')
    a('> **This is the most consequential limitation on H2B and it belongs '
      'beside the verdict, not in a footnote.**')
    a('')
    a('## The target definition itself contains market-value criteria')
    a('')
    a('`PRE_MODEL_RESEARCH_DESIGN.md` - the frozen upstream design that '
      'constructed `final_class` - defines the Elite tier with multiple '
      'qualification routes, and **one of them is `MV_ELITE`, a market-value '
      'criterion**. The design states this explicitly:')
    a('')
    a('> *"The Elite tier deliberately includes league-independent market '
      'standing, so a top-25-in-position goalkeeper in the Primeira Liga '
      'qualifies without Top-Five football."*')
    a('')
    a('and, for the tier above:')
    a('')
    a('> *"the Superstar criteria include league-independent routes (Ballon '
      'd' + Q + 'Or, Yashin, FIFPRO, UCL, Golden Shoe, **worldwide market '
      'value**)"*')
    a('')
    a('The same document reports that among the 12 Elites with no qualifying '
      'Top-Five season, **`MV_ELITE` accounts for 9**, and that **eight of the '
      'twelve are goalkeepers or defenders**, *"reflecting that market '
      'standing is their main available route."* The upstream scope audit also '
      'records `MV_ELITE` as the most frequent **sole** qualification route '
      'among candidate target architectures. Those per-architecture counts '
      'come from the scope-audit stage rather than from the frozen N = 2,101 '
      'population, so they are cited as indicative of the route' + Q + 's '
      'weight rather than as exact counts for this study.')
    a('')
    a('## What this does and does not mean')
    a('')
    a('| | |')
    a('|---|---|')
    a('| **This is NOT temporal leakage.** | The predictor market-value '
      'features are computed **only inside the input window** (the RS1 / '
      'RS1-2 / RS1-3 / RS1-5 horizons), while the outcome is defined over the '
      '**future target period RS6-10**. The E08 and E10 leakage assertions '
      'passed in all 608 and all 64 cells respectively, and no TEST row '
      'entered any fit. |')
    a('| **There IS partial construct overlap.** | The predictor family and '
      'the target definition draw on the same underlying construct - market '
      'standing. A player whose future market standing earns him the Elite '
      'label is, in part, being predicted by his earlier market standing. |')
    a('| **Therefore H2B is not independent evidence about football-development '
      'ability.** | The H2B result must **not** be read as showing that market '
      'value predicts pure footballing development. Part of the strong '
      'association arises because **future market standing contributes to the '
      'career-trajectory label itself**. |')
    a('')
    a('## How this bears on the verdict')
    a('')
    a('The verdict `%s` is a statement about **SHAP prominence**: how heavily '
      'the fitted models rely on market-valuation features when predicting '
      '`final_class`. That statement remains accurate - the models do rely on '
      'them heavily and consistently. What the construct overlap changes is '
      'the **interpretation**: a substantial part of the measured prominence '
      'may reflect the partly market-defined construction of the outcome '
      'rather than a discovery about player development. The verdict is '
      'therefore retained and this limitation is attached to it rather than '
      'the verdict being downgraded, because the two speak to different '
      'claims.' % v)
    a('')
    a('## An observation offered without a mechanism')
    a('')
    a('The upstream design identifies market standing as the **main available '
      'Elite route for goalkeepers and defenders**. Those are precisely the '
      'two positions where the `MARKET_VALUATION` minus '
      '`ADVANCED_PERFORMANCE` comparison is **not** positive (GK %+.4f, DEF '
      '%+.4f). Naive construct-overlap reasoning would predict the opposite - '
      'more target-relevance implying more measured prominence - so the '
      'juxtaposition is recorded as an open observation and **no mechanism is '
      'inferred from it**.'
      % (sec['per_position']['GK'], sec['per_position']['DEF']))
    a('')
    # ---------------------------------------------------------------- 11
    a('# 11. Files')
    a('')
    a('| File | Content |')
    a('|---|---|')
    for f, d in (
            ('`H2B_MARKET_VALUATION_ANALYSIS.md`', 'this document'),
            ('`H2B_FINDINGS.md`', 'the verdict and its basis, H2-style'),
            ('`tables/TABLE_H2B1_market_valuation_prominence.csv`',
             'prominence and family rank, per position and pooled'),
            ('`tables/TABLE_H2B2_market_valuation_contrasts.csv`',
             'both contrasts at every level'),
            ('`tables/TABLE_H2B3_member_drivers.csv`', 'the five members'),
            ('`data/h2b_mkt_rank_within_cell.csv`',
             'every MKT rank row, 177 observations'),
            ('`data/h2b_mkt_per_cell_summary.csv`', 'all 48 cells'),
            ('`data/h2b_mkt_topk_prominence.csv`', 'Top-3 / Top-5'),
            ('`data/h2b_mkt_selection_frequency.csv`',
             'E07 final-set and E09 per-fold retention'),
            ('`data/h2b_mkt_percentile_by_level.csv`',
             'every position, horizon and algorithm level'),
            ('`data/h2b_mkt_member_drivers.csv`', 'per-member statistics'),
            ('`data/h2b_mkt_member_by_position.csv`',
             'every member × position'),
            ('`data/h2b_mkt_vs_traditional_contrast.csv`',
             'focal contrast, cell and aggregate'),
            ('`data/h2b_mkt_vs_advanced_contrast.csv`',
             'supplementary contrast'),
            ('`data/h2b_contrast_consistency.csv`', 'sign consistency'),
            ('`data/h2b_prominence_components.csv`',
             'the five prominence components and their evidence'),
            ('`data/h2b_secondary_comparison.json`',
             'the ADVANCED comparison in full, with why it is not a '
             'necessary condition'),
            ('`data/h2b_family_landscape.csv`',
             'all %d families, every scope, ranked' % NFAM),
            ('`figures/H2B_F1_family_landscape.png`',
             'MKT against all %d families' % NFAM),
            ('`figures/H2B_F2_contrasts.png`',
             'both contrasts by position and algorithm'),
            ('`figures/H2B_F3_member_drivers.png`', 'the five members'),
            ('`audit/H2B_AUDIT.csv`', 'the self-audit'),
            ('`audit/H2B_SELF_AUDIT.md`', 'the five required confirmations')):
        a('| %s | %s |' % (f, d))
    a('')
    S.write_atomic(os.path.join(RUN, 'H2B_MARKET_VALUATION_ANALYSIS.md'),
                   NL.join(L) + NL)
    print('wrote H2B_MARKET_VALUATION_ANALYSIS.md  (%d lines)' % len(L))

    # ============================================= H2B_FINDINGS.md
    F = []
    b = F.append
    b('# H2B FINDINGS — RAW representation')
    b('')
    b('**Status: declared EXTENSION analysis (PLAN §23).** Not a primary '
      'result, not part of the NBA parallel, and folded into nothing.')
    b('')
    b('## The hypothesis')
    b('')
    b('**H2B — Market-valuation information is a consistently prominent '
      'explanatory signal for predicting long-term football career '
      'trajectory.**')
    b('')
    b('## The interpretation rule')
    b('')
    b('H2/E15\'s rule, adapted only in which family is focal. One of exactly '
      'three labels, read from the published evidence, with **no counting '
      'threshold and no significance test**:')
    b('')
    b('- `consistent evidence supporting H2B`')
    b('- `mixed evidence`')
    b('- `no evidence supporting H2B`')
    b('')
    b('## Verdict')
    b('')
    b('### `%s`' % v)
    b('')
    b('**Read the target-overlap limitation below before using this '
      'verdict.** The target definition itself contains market-value criteria, '
      'so there is partial construct overlap between the predictor family and '
      'the outcome.')
    b('')
    b('**Why this label follows from the hypothesis.** H2B claims that '
      'market-valuation information is a *consistently prominent explanatory '
      'signal*. All five components of the prominence package are consistent: '
      'standing among the %d families (%d pooled, never worse than %d in '
      'any position), rank-percentile level (above the scale midpoint at every '
      'position, horizon and algorithm), Top-3 presence (47 of 48 cells), '
      'selection stability, and the focal contrast against the conventional '
      'baseline `TRADITIONAL_OUTPUT` (%+.4f, direction uniform across all '
      'three dimensions). H2B does **not** claim superiority over '
      '`ADVANCED_PERFORMANCE`, so that comparison is reported as an important '
      'secondary result and a scope qualification rather than as a necessary '
      'condition - requiring it would test a stronger hypothesis than the one '
      'stated.' % (NFAM, RANK_POOLED, RANK_WORST, C['ov_trad']))
    b('')
    _sp = sorted(S.POSITIONS, key=lambda p: -sec['per_position'][p])
    _sneg = [p for p in S.POSITIONS if sec['per_position'][p] < 0]
    b('**The scope qualification, stated with the verdict:** against '
      '`ADVANCED_PERFORMANCE` (now 17 members) the comparison is %+.4f '
      'overall, positive in %d of 48 cells, and %s: %s. %s H2B claims no '
      'superiority over advanced performance indicators either way - this '
      'is an **important secondary comparison**, not a necessary '
      'condition.'
      % (sec['overall_mean'], sec['positive_cells'],
         'positive in all four positions' if not _sneg
         else 'negative in ' + ', '.join(_sneg),
         ', '.join('%s %+.4f' % (p, sec['per_position'][p]) for p in _sp),
         ('Under the version-1 6-member advanced definition it was '
          'negative in GK and DEF; widening the comparator to the full '
          'advanced family removed both negatives, so this particular '
          'qualification is weaker than it was, and the change is in the '
          'comparator rather than in any market-valuation quantity.')
         if not _sneg else ''))
    b('')
    b('## Main numerical evidence')
    b('')
    b('| Evidence | Value |')
    b('|---|---|')
    b('| Family rank, pooled | **%d of %d** (mean percentile %.4f) |'
      % (RANK_POOLED, NFAM,
         float(land(FOCAL, 'POOLED')['mean_percentile'])))
    b('| Family rank, per position | %s |'
      % ', '.join('%s **%d of %d**' % (p, MKTRANK[p], NFAM)
                  for p in S.POSITIONS))
    b('| Mean rank percentile (observation-weighted, 177 '
      'member-observations) | %.6f |' % C['mean_observation_weighted'])
    b('| Mean rank percentile (cell-weighted, 48 cells) | %.6f |'
      % C['mean_cell_weighted'])
    b('| Median of the member-observations | %.4f |' % C['allp_median'])
    b('| Top-3 presence | a member in **47 of 48 cells** |')
    b('| Focal contrast vs TRADITIONAL_OUTPUT | **%+.4f**, positive at every '
      'position, algorithm and horizon; %d of 48 cells |'
      % (C['ov_trad'], C['cell_t_pos']))
    b('| Secondary comparison vs ADVANCED_PERFORMANCE (**not** a necessary '
      'condition) | %+.4f overall, not uniform: MID %+.4f, FWD %+.4f, GK '
      '%+.4f, DEF %+.4f; %d of 48 cells positive |'
      % (C['ov_adv'], C['pos_a']['MID'], C['pos_a']['FWD'],
         C['pos_a']['GK'], C['pos_a']['DEF'], sec['positive_cells']))
    b('| Prominence package | **%d of %d components consistent** |'
      % (C['n_consistent'], C['n_components']))
    b('| Dominant member | `%s`, mean percentile **%.4f**, Top-3 in %s of %s '
      'cells |' % (top['feature'], float(top['mean_percentile']),
                   top['n_in_top3'], top['n_eligible_cells']))
    b('')
    b('## The basis, in full')
    b('')
    for x in C['basis']:
        b('- %s' % x)
    b('')
    b('## The prominence package')
    b('')
    b('**%d of %d components are consistent**, which is what the label rests '
      'on: %s. The component-by-component construction, with the evidence '
      'behind each, is section 9 of `H2B_MARKET_VALUATION_ANALYSIS.md` and '
      'is not repeated here.'
      % (C['n_consistent'], C['n_components'],
         '; '.join(cc['component'] for cc in comp)))
    b('')
    b('## Qualifications that weaken H2B, reported because they are true')
    b('')
    b('1. **Not first in every position** — %s. `PHYSICAL_DEMOGRAPHIC` '
      'leads MID and FWD. (Under the version-1 6-member advanced '
      'definition it was second in all four; widening that comparator to '
      '17 members moved market valuation first in %s.)'
      % (RANK_PHRASE, ', '.join(FIRST_IN) or 'no position'))
    b('2. **The family-level result is prominent, but not every member is.** '
      'The result is driven predominantly by `%s` (mean percentile %.4f); the '
      'other four members are substantially weaker and two sit below the '
      'scale midpoint. H2B is supported at family level, and the practical '
      'signal within the family is concentrated in last-observed logged '
      'market value.'
      % (top['feature'], float(top['mean_percentile'])))
    b('3. **The comparison against `ADVANCED_PERFORMANCE` is '
      'position-dependent** - level in GK (%+.4f) and DEF (%+.4f), clearly '
      'positive only in MID (%+.4f) and FWD (%+.4f), and positive in just %d '
      'of 48 cells. H2B claims prominence, not superiority over that family, '
      'so this qualifies the scope of the finding rather than contradicting '
      'it - but it is a genuine limit.'
      % (sec['per_position']['GK'], sec['per_position']['DEF'],
         sec['per_position']['MID'], sec['per_position']['FWD'],
         sec['positive_cells']))
    b('4. **A quarter of member observations fall below percentile %.4f**, so '
      'the family is not uniformly prominent at member level.' % C['allp_q25'])
    b('5. **Partial construct overlap with the target definition** - the '
      'Elite and Superstar tiers each contain a market-value qualification '
      'route, so part of the association is definitional rather than '
      'predictive. See the target-overlap section below; this is the '
      'limitation that most constrains how H2B may be read.')
    b('')
    b('## The member-level result, at family and individual level')
    b('')
    b('H2B is supported **at family level**. Within the family the signal is '
      'concentrated in one member, and both levels are reported here so '
      'neither can be read without the other.')
    b('')
    b('| Member | cells | mean pct | median | Top-3 | Top-5 | above '
      'midpoint | final sets (of 16) | per-fold retention | family mean '
      'excluding it | shift |')
    b('|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|')
    for r in MEM_POOLED:
        b('| `%s` | %s | **%.4f** | %.4f | %s | %s | %s of %s | %s | %.4f | '
          '%.4f | **%+.4f** |'
          % (r['feature'], r['n_eligible_cells'],
             float(r['mean_percentile']), float(r['median_percentile']),
             r['n_in_top3'], r['n_in_top5'], r['n_above_midpoint'],
             r['n_eligible_cells'], r['n_horizons_in_final_set'],
             float(r['mean_per_fold_retention']),
             float(r['family_mean_excluding_this_member']),
             float(r['shift_if_this_member_excluded'])))
    b('')
    b('| Member | GK | DEF | MID | FWD |')
    b('|---|---:|---:|---:|---:|')
    for f in FM.FAMILIES[FOCAL]:
        cells = []
        for p in S.POSITIONS:
            g = MEM_AT.get((f, 'position', p))
            cells.append('%.4f (#%s/%s)'
                         % (float(g['mean_percentile']),
                            g['rank_within_position_of_all_features'],
                            g['n_features_in_position'])
                         if g and g['mean_percentile'] else '— not eligible')
        b('| `%s` | %s |' % (f, ' | '.join(cells)))
    b('')
    b('**The family-level prominence is driven predominantly by '
      '`%s`.** It is rank 1 of all eligible features in **all four '
      'positions**, in the Top-3 of **%s of its %s** cells, retained in all '
      '16 final sets at a per-fold rate of 1.0, and above 0.96 in every '
      'horizon and every algorithm. Excluding it takes the family mean from '
      '%.4f to **%.4f**, which would rank `MARKET_VALUATION` %d of %d '
      'rather than %d of %d - marginally above `TRADITIONAL_OUTPUT`, but no '
      'longer the most prominent family. Excluding '
      'any of the other four members instead **raises** the family mean. '
      'H2B is therefore best read as a statement about **last-observed '
      'logged market value**, not about market-valuation information in '
      'general. Full member detail: section 6 of '
      '`H2B_MARKET_VALUATION_ANALYSIS.md` and '
      '`tables/TABLE_H2B3_member_drivers.csv` (all 5 members x pooled + 4 '
      'positions + 4 horizons + 3 algorithms).'
      % (MEM_POOLED[0]['feature'], MEM_POOLED[0]['n_in_top3'],
         MEM_POOLED[0]['n_eligible_cells'], C['mean_observation_weighted'],
         float(MEM_POOLED[0]['family_mean_excluding_this_member']),
         1 + sum(1 for r in LAND if r['position'] == 'POOLED'
                 and float(r['mean_percentile'])
                 > float(MEM_POOLED[0]
                         ['family_mean_excluding_this_member'])),
         NFAM, RANK_POOLED, NFAM))
    b('')
    b('## The target-overlap limitation')
    b('')
    b('> **The most consequential limitation on H2B.**')
    b('')
    b('The target definition itself contains market-value criteria. '
      '`PRE_MODEL_RESEARCH_DESIGN.md` defines the Elite tier with multiple '
      'qualification routes, one of which is **`MV_ELITE`**, and states that '
      'the Elite tier *"deliberately includes league-independent market '
      'standing"*. The Superstar criteria likewise *"include '
      'league-independent routes (Ballon d' + Q + 'Or, Yashin, FIFPRO, UCL, '
      'Golden Shoe, worldwide market value)"*. Among the 12 Elites with no '
      'qualifying Top-Five season, `MV_ELITE` accounts for 9, and eight of '
      'the twelve are goalkeepers or defenders - market standing being, in '
      'the design' + Q + 's own words, *"their main available route"*.')
    b('')
    b('- **Not temporal leakage.** The predictor market-value features are '
      'observed only inside the input window; the outcome is defined over the '
      'future target period RS6-10. The E08 and E10 leakage assertions passed '
      'in all 608 and all 64 cells.')
    b('- **But partial construct overlap.** The predictor family and the '
      'target definition draw on the same underlying construct - market '
      'standing.')
    b('- **Therefore H2B must not be read as independent evidence** that '
      'market value predicts pure football-development ability. Part of the '
      'strong association may arise because **future market standing '
      'contributes to the career-trajectory label itself**.')
    b('- **The verdict is retained, not downgraded**, because it is a '
      'statement about SHAP prominence - how heavily the fitted models rely '
      'on these features - which remains accurate. The construct overlap '
      'governs how that prominence should be *interpreted*.')
    b('')
    b('## Scope limits')
    b('')
    b('- Derived **entirely** from frozen E07/E09/E14/E15 output. No model was '
      'retrained or retuned, no SHAP recomputed, no prediction regenerated, '
      'TEST never opened.')
    b('- The frozen RAW E00–E18 result set was **not modified**.')
    b('- No ablation was performed, consistent with H2.')
    b('- No inferential test was applied, consistent with H1 and H2.')
    b('- H2B does not alter the H1 or H2 verdicts and is not part of the '
      'NBA-paper parallel.')
    b('')
    S.write_atomic(os.path.join(RUN, 'H2B_FINDINGS.md'), NL.join(F) + NL)
    print('wrote H2B_FINDINGS.md  (%d lines)' % len(F))
    return 0


if __name__ == '__main__':
    sys.exit(main())
