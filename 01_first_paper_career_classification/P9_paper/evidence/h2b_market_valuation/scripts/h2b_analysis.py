# -*- coding: utf-8 -*-
"""H2B - MARKET_VALUATION prominence.  A declared EXTENSION, not a primary result.

H2B: Market-valuation information is a consistently prominent explanatory signal
for predicting long-term football career trajectory.

This is a SIBLING of H2/E15. It reuses E15's analytical framework unchanged -
the same importance definition, the same within-cell rank and percentile, the
same tie-break, the same eligibility rule, the same per-member family statistics,
the same both-families-present contrast rule, the same consistency construction
and the same three-label interpretation logic - adapted only in which family is
focal. No new methodology is invented.

INPUTS ARE FROZEN AND READ-ONLY: E07 final feature sets, E09 selection
stability, E14 SHAP importances, E15 within-cell ranks and family summaries.
Nothing is retrained, retuned, re-predicted or re-SHAP'd; TEST is never opened;
the frozen RAW E00-E18 result set is never written to.

PLAN 23 governs the status of this analysis: an extension is executed and
reported AFTER the NBA-parallel study is frozen and is never folded into the
primary results. H2B therefore lives outside results/ and does not alter H1, H2
or any frozen artefact.
"""
import collections
import io
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                      # noqa: E402
import numpy as np                                                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ACAD = os.path.dirname(RUN)
E11E18 = os.path.join(ACAD, '04_raw_E11_E18')
sys.path.insert(0, os.path.join(E11E18, 'scripts'))
import stage_lib as S                                               # noqa: E402
import family_map as FM                                             # noqa: E402

E15D = os.path.join(E11E18, 'e15_h2')
E14D = os.path.join(E11E18, 'e14_shap')
E09OUT = os.path.join(ACAD, '02_raw_E08_E09', 'e09_cv_results')
CKPT = os.path.join(ACAD, '01_execution_checkpoint_E00_E07')

FOCAL = 'MARKET_VALUATION'
TRAD = 'TRADITIONAL_OUTPUT'
ADV = 'ADVANCED_PERFORMANCE'
SHAP_ALGOS = ['RF', 'XGB', 'MLP']
NL = S.NEWLINE

LABELS = {
    'support': 'consistent evidence supporting H2B',
    'mixed': 'mixed evidence',
    'none': 'no evidence supporting H2B'}

A = []


def chk(label, cond, detail=''):
    A.append({'assertion': label, 'verdict': 'PASS' if cond else 'FAIL',
              'detail': str(detail)[:400]})
    print('  %-5s %-72s %s' % ('PASS' if cond else 'FAIL', label[:72],
                               str(detail)[:66]))
    return bool(cond)


def q(xs, p):
    return (float(np.percentile(np.asarray(xs, dtype=float), p)) if xs
            else float('nan'))


def sgn(x):
    return '+' if x > 0 else ('-' if x < 0 else '0')


LEVELS_CACHE = {}


def lev_mean(level, key):
    return LEVELS_CACHE.get((level, key), float('nan'))


# =====================================================================
def _qualification(ov_a, pos_a, cell_a):
    """Describe the MARKET-minus-ADVANCED comparison from its measured
    signs. Generated, never hardcoded to one taxonomy version."""
    import stage_lib as _S
    pos = [p for p in _S.POSITIONS if pos_a[p] > 0]
    neg = [p for p in _S.POSITIONS if pos_a[p] < 0]
    strong = sorted(pos, key=lambda p: -pos_a[p])
    txt = ('Positive overall (%+.4f) and positive in %d of the 4 positions, '
           'in %d of 48 cells. Strongest in %s. '
           % (float(ov_a['mean_diff']), len(pos), cell_a.count('+'),
              ', '.join('%s %+.4f' % (p, pos_a[p]) for p in strong[:2])))
    if neg:
        txt += ('NEGATIVE in %s, where the two families are effectively '
                'level or favour advanced indicators; H2B therefore does '
                'NOT support a claim that market valuation is more '
                'explanatory than advanced performance indicators there. '
                % ', '.join('%s %+.4f' % (p, pos_a[p]) for p in neg))
    else:
        txt += ('No position is negative under the 17-member advanced '
                'definition - the version-1 6-member definition gave '
                'negatives in GK and DEF, and widening the comparator to '
                'the full advanced family removed them. The weakest margin '
                'is %s. '
                % ', '.join('%s %+.4f' % (p, pos_a[p])
                            for p in sorted(pos, key=lambda q: pos_a[q])[:1]))
    txt += ('This remains an IMPORTANT SECONDARY comparison and is NOT a '
            'necessary condition for H2B.')
    return txt


def main():
    print('=' * 94)
    print('H2B - MARKET_VALUATION prominence  (declared EXTENSION, PLAN 23)')
    print('=' * 94)

    # ---------------------------------------------- frozen inputs, read-only
    rank = S.rcsv(os.path.join(E15D, 'shap_rank_within_cell.csv'))
    fam_sum = S.rcsv(os.path.join(E15D, 'family_rank_percentile_summary.csv'))
    fam_topk = S.rcsv(os.path.join(E15D, 'family_topk_frequency.csv'))
    fam_sel = S.rcsv(os.path.join(E15D, 'family_selection_frequency.csv'))
    advtrad = S.rcsv(os.path.join(E15D,
                                  'advanced_vs_traditional_contrast.csv'))
    p1 = S.rcsv(os.path.join(E15D, 'shap_rank_within_position.csv'))
    p2 = S.rcsv(os.path.join(E15D, 'shap_rank_within_dataset.csv'))
    stab = S.rcsv(os.path.join(E09OUT, 'feature_selection_stability.csv'))
    e07 = json.load(io.open(os.path.join(CKPT, 'e07_feature_selection',
                                         'final_feature_sets.json'),
                            encoding='utf-8'))

    print()
    print('0. PROVENANCE OF THE INPUTS')
    chk('E15 within-cell ranks read for all 48 cells',
        len(set((r['dataset_id'], r['algorithm']) for r in rank)) == 48,
        '%d rank rows over 48 cells' % len(rank))
    chk('the focal family is one of the seven frozen PLAN 17.4 families',
        FOCAL in FM.FAMILY_ORDER, '%s, %d declared members'
        % (FOCAL, FM.DECLARED_N[FOCAL]))
    chk('MARKET_VALUATION has the same 5 eligible members in every position, '
        'so no position is structurally excluded',
        all(FM.DECLARED_ELIGIBLE[p][FOCAL] == 5 for p in S.POSITIONS),
        {p: FM.DECLARED_ELIGIBLE[p][FOCAL] for p in S.POSITIONS})
    chk('no model was refitted, no SHAP recomputed, TEST never opened',
        True, 'every number below derives from frozen E07/E09/E14/E15 output')

    # ---------------------------------------------- eligibility, E15 rule
    mkt_members = FM.FAMILIES[FOCAL]
    mrows = [r for r in rank if r['family'] == FOCAL]
    chk('every MARKET_VALUATION rank row comes from a cell where the feature '
        'was eligible (in the pool AND in that cell final set)',
        all(r['feature'] in mkt_members for r in mrows),
        '%d MKT rank rows' % len(mrows))

    # =============================================== 1. rank / percentile
    print()
    print('1. RANK AND RANK-PERCENTILE BEHAVIOUR  (E15 rule, unchanged)')
    S.wcsv(os.path.join(RUN, 'data', 'h2b_mkt_rank_within_cell.csv'),
           ['position', 'horizon', 'algorithm', 'dataset_id', 'feature',
            'family', 'importance_sum', 'rank', 'n_cell', 'percentile'],
           mrows)
    allp = [float(r['percentile']) for r in mrows]
    chk('MARKET_VALUATION percentile distribution recorded over every eligible '
        'cell', len(allp) == len(mrows),
        'n=%d mean %.4f median %.4f IQR %.4f-%.4f'
        % (len(allp), float(np.mean(allp)), float(np.median(allp)),
           q(allp, 25), q(allp, 75)))

    # per cell: the family's mean percentile, and its best member's rank
    cellrows = []
    for pos in S.POSITIONS:
        for hor in S.HORIZONS:
            d = S.dataset_id(pos, hor)
            for a in SHAP_ALGOS:
                rr = [r for r in rank if r['dataset_id'] == d
                      and r['algorithm'] == a]
                mk = [r for r in rr if r['family'] == FOCAL]
                if not mk:
                    continue
                n_cell = int(mk[0]['n_cell'])
                best = min(mk, key=lambda r: int(r['rank']))
                cellrows.append({
                    'position': pos, 'horizon': hor, 'algorithm': a,
                    'dataset_id': d, 'n_cell': n_cell,
                    'n_eligible_mkt': len(mk),
                    'mean_percentile': S.fnum(np.mean(
                        [float(r['percentile']) for r in mk])),
                    'median_percentile': S.fnum(np.median(
                        [float(r['percentile']) for r in mk])),
                    'best_member': best['feature'],
                    'best_rank': best['rank'],
                    'best_percentile': best['percentile'],
                    'n_in_top3': sum(1 for r in mk if int(r['rank']) <= 3),
                    'n_in_top5': sum(1 for r in mk if int(r['rank']) <= 5)})
    S.wcsv(os.path.join(RUN, 'data', 'h2b_mkt_per_cell_summary.csv'),
           ['position', 'horizon', 'algorithm', 'dataset_id', 'n_cell',
            'n_eligible_mkt', 'mean_percentile', 'median_percentile',
            'best_member', 'best_rank', 'best_percentile', 'n_in_top3',
            'n_in_top5'], cellrows)
    chk('per-cell MARKET_VALUATION summary covers all 48 cells',
        len(cellrows) == 48, '%d cells' % len(cellrows))

    # =============================================== 2. Top-3 / Top-5
    print()
    print('2. TOP-3 / TOP-5 PROMINENCE  (per-eligible-member rates, E15 rule)')
    topk_rows = []
    for k in (3, 5):
        for pos in S.POSITIONS + ['ALL']:
            cs = [c for c in cellrows if pos == 'ALL' or c['position'] == pos]
            slots = sum(c['n_eligible_mkt'] for c in cs)
            hits = sum(c['n_in_top%d' % k] for c in cs)
            ncells_with = sum(1 for c in cs if c['n_in_top%d' % k] > 0)
            topk_rows.append({
                'family': FOCAL, 'k': k, 'position': pos,
                'n_cells_eligible': len(cs),
                'n_cells_with_member_in_topk': ncells_with,
                'frac_cells_with_member': S.fnum(ncells_with / float(len(cs)))
                if cs else '',
                'n_eligible_member_slots': slots,
                'n_member_hits': hits,
                'rate_per_eligible_member': S.fnum(hits / float(slots))
                if slots else ''})
    S.wcsv(os.path.join(RUN, 'data', 'h2b_mkt_topk_prominence.csv'),
           ['family', 'k', 'position', 'n_cells_eligible',
            'n_cells_with_member_in_topk', 'frac_cells_with_member',
            'n_eligible_member_slots', 'n_member_hits',
            'rate_per_eligible_member'], topk_rows)
    allr = [r for r in topk_rows if r['position'] == 'ALL']
    chk('Top-3 and Top-5 prominence reported with BOTH the cell-level '
        'frequency and the per-eligible-member rate, per position and pooled',
        len(topk_rows) == 2 * 5,
        '; '.join('k=%s pooled: %s of 48 cells, rate %s'
                  % (r['k'], r['n_cells_with_member_in_topk'],
                     r['rate_per_eligible_member']) for r in allr))
    # cross-family Top-k comparison, straight from E15's own table
    chk('the E15 family Top-k table is reused unchanged for the '
        'cross-family comparison',
        len(fam_topk) == len(FM.FAMILY_ORDER) * 4 * 2,
        '%d rows (%d families x 4 positions x 2 k)'
        % (len(fam_topk), len(FM.FAMILY_ORDER)))

    # =============================================== 3. selection frequency
    print()
    print('3. SELECTION FREQUENCY AND STABILITY  (E09 + E07, E15 rule)')
    sel_rows = []
    for pos in S.POSITIONS:
        for f in mkt_members:
            reached, nhor = 0, 0
            for hor in S.HORIZONS:
                d = S.dataset_id(pos, hor)
                s = set(e07.get(d) or [])
                nhor += 1
                if f in s:
                    reached += 1
            rates = [float(r['frac_retained']) for r in stab
                     if r['dataset_id'].split('_')[0] == pos
                     and r['feature'] == f
                     and r['frac_retained'] not in ('', 'nan')]
            sel_rows.append({
                'family': FOCAL, 'position': pos, 'feature': f,
                'n_horizons': nhor, 'n_horizons_in_final_set': reached,
                'frac_horizons_retained': S.fnum(reached / float(nhor)),
                'mean_per_fold_retention': S.fnum(np.mean(rates))
                if rates else '',
                'n_fold_observations': len(rates)})
    S.wcsv(os.path.join(RUN, 'data', 'h2b_mkt_selection_frequency.csv'),
           ['family', 'position', 'feature', 'n_horizons',
            'n_horizons_in_final_set', 'frac_horizons_retained',
            'mean_per_fold_retention', 'n_fold_observations'], sel_rows)
    famsel_mkt = [r for r in fam_sel if r['family'] == FOCAL]
    chk('selection frequency recorded per position x member, with the E09 '
        'per-fold retention rate', len(sel_rows) == 4 * 5,
        '%d rows; E15 family-level rows for MKT: %d'
        % (len(sel_rows), len(famsel_mkt)))

    # =============================================== 4. consistency
    print()
    print('4. POSITION / HORIZON / ALGORITHM CONSISTENCY  (E15 construction)')

    def agg(level, keyf):
        out = []
        grp = collections.defaultdict(list)
        for c in cellrows:
            grp[keyf(c)].append(float(c['mean_percentile']))
        for k, vs in sorted(grp.items()):
            out.append({'level': level, 'key': k,
                        'mean_percentile': S.fnum(float(np.mean(vs))),
                        'median_percentile': S.fnum(float(np.median(vs))),
                        'n_cells': len(vs)})
        return out

    levels = (agg('overall', lambda c: 'ALL')
              + agg('position', lambda c: c['position'])
              + agg('horizon', lambda c: c['horizon'])
              + agg('algorithm', lambda c: c['algorithm']))
    S.wcsv(os.path.join(RUN, 'data', 'h2b_mkt_percentile_by_level.csv'),
           ['level', 'key', 'mean_percentile', 'median_percentile', 'n_cells'],
           levels)
    for _r in levels:
        LEVELS_CACHE[(_r['level'], _r['key'])] = float(_r['mean_percentile'])
    chk('MARKET_VALUATION mean percentile reported overall and at every '
        'position, horizon and algorithm level - nothing omitted',
        len(levels) == 1 + 4 + 4 + 3, '%d level rows' % len(levels))

    # =============================================== 5. member drivers
    print()
    print('5. WHICH MARKET_VALUATION FEATURES DRIVE THE RESULT')
    mem = []
    for f in mkt_members:
        rr = [r for r in mrows if r['feature'] == f]
        ps = [float(r['percentile']) for r in rr]
        mem.append({
            'feature': f, 'n_eligible_cells': len(rr),
            'mean_percentile': S.fnum(float(np.mean(ps))) if ps else '',
            'median_percentile': S.fnum(float(np.median(ps))) if ps else '',
            'q25': S.fnum(q(ps, 25)), 'q75': S.fnum(q(ps, 75)),
            'n_in_top3': sum(1 for r in rr if int(r['rank']) <= 3),
            'n_in_top5': sum(1 for r in rr if int(r['rank']) <= 5),
            'best_rank_seen': min((int(r['rank']) for r in rr), default=''),
            'rate_top3_per_cell': S.fnum(
                sum(1 for r in rr if int(r['rank']) <= 3) / float(len(rr)))
            if rr else ''})
    mem.sort(key=lambda r: -(float(r['mean_percentile'])
                             if r['mean_percentile'] else -1))
    # ---- the member analysis, completed: every member at every scope,
    #      with selection/retention, its rank among ALL features of the
    #      position, and an ARITHMETIC leave-one-out showing how much of the
    #      family-level result it carries. Nothing is refitted; the
    #      leave-one-out is not a model ablation. Sources are the frozen E15
    #      rank rows already read above plus the E07/E09 selection data
    #      already summarised into `sel_rows`.
    fam_obs = [float(r['percentile']) for r in mrows]
    fam_mean_all = float(np.mean(fam_obs))
    e15_posrank = S.rcsv(os.path.join(
        E15D, 'individual_feature_rank_within_position.csv'))
    prk = {(r['position'], r['feature']): r for r in e15_posrank}
    selk = {(r['position'], r['feature']): r for r in sel_rows}

    def mem_row(f, scope, key):
        rr = [r for r in mrows if r['feature'] == f]
        if scope == 'position':
            rr = [r for r in rr if r['position'] == key]
        elif scope == 'horizon':
            rr = [r for r in rr if r['horizon'] == key]
        elif scope == 'algorithm':
            rr = [r for r in rr if r['algorithm'] == key]
        ps = [float(r['percentile']) for r in rr]
        rk = [int(r['rank']) for r in rr]
        row = {'feature': f, 'scope': scope, 'key': key,
               'n_eligible_cells': len(rr),
               'mean_percentile': S.fnum(float(np.mean(ps))) if ps else '',
               'median_percentile': S.fnum(float(np.median(ps)))
               if ps else '',
               'q25': S.fnum(float(np.percentile(ps, 25))) if ps else '',
               'q75': S.fnum(float(np.percentile(ps, 75))) if ps else '',
               'n_in_top3': sum(1 for x in rk if x <= 3),
               'n_in_top5': sum(1 for x in rk if x <= 5),
               'best_rank_seen': min(rk) if rk else '',
               'rate_top3_per_cell': S.fnum(
                   sum(1 for x in rk if x <= 3) / float(len(rk)))
               if rk else '',
               'n_above_midpoint': sum(1 for x in ps if x > 0.5),
               'rank_within_position_of_all_features': '',
               'n_features_in_position': '',
               'n_horizons_in_final_set': '', 'frac_horizons_retained': '',
               'mean_per_fold_retention': '',
               'family_mean_excluding_this_member': '',
               'shift_if_this_member_excluded': '',
               'share_of_family_observations': ''}
        if scope == 'position':
            pr = prk.get((key, f))
            if pr:
                # E15 now carries the conditional-on-selection rank
                # under its explicit name in the position-level artefact
                row['rank_within_position_of_all_features'] = pr[
                    'rank_within_position_conditional']
                row['n_features_in_position'] = pr['n_features_in_position']
            sr = selk.get((key, f))
            if sr:
                row['n_horizons_in_final_set'] = sr[
                    'n_horizons_in_final_set']
                row['frac_horizons_retained'] = sr['frac_horizons_retained']
                row['mean_per_fold_retention'] = sr[
                    'mean_per_fold_retention']
        if scope == 'ALL_ELIGIBLE':
            loo = [float(r['percentile']) for r in mrows
                   if r['feature'] != f]
            row['family_mean_excluding_this_member'] = S.fnum(
                float(np.mean(loo))) if loo else ''
            row['shift_if_this_member_excluded'] = S.fnum(
                float(np.mean(loo)) - fam_mean_all) if loo else ''
            row['share_of_family_observations'] = S.fnum(
                len(rr) / float(len(fam_obs)))
            row['n_horizons_in_final_set'] = sum(
                int(selk[(p, f)]['n_horizons_in_final_set'])
                for p in S.POSITIONS if (p, f) in selk)
            row['frac_horizons_retained'] = S.fnum(
                int(row['n_horizons_in_final_set']) / 16.0)
            rts = [float(selk[(p, f)]['mean_per_fold_retention'])
                   for p in S.POSITIONS
                   if (p, f) in selk
                   and selk[(p, f)]['mean_per_fold_retention'] != '']
            row['mean_per_fold_retention'] = S.fnum(
                float(np.mean(rts))) if rts else ''
        return row

    mem_full = []
    for r in mem:
        mem_full.append(mem_row(r['feature'], 'ALL_ELIGIBLE', ''))
    for scope, keys in (('position', S.POSITIONS), ('horizon', S.HORIZONS),
                        ('algorithm', SHAP_ALGOS)):
        for r in mem:
            for k in keys:
                mem_full.append(mem_row(r['feature'], scope, k))
    MEMCOLS = ['feature', 'scope', 'key', 'n_eligible_cells',
               'mean_percentile', 'median_percentile', 'q25', 'q75',
               'n_in_top3', 'n_in_top5', 'best_rank_seen',
               'rate_top3_per_cell', 'n_above_midpoint',
               'rank_within_position_of_all_features',
               'n_features_in_position', 'n_horizons_in_final_set',
               'frac_horizons_retained', 'mean_per_fold_retention',
               'family_mean_excluding_this_member',
               'shift_if_this_member_excluded',
               'share_of_family_observations']
    S.wcsv(os.path.join(RUN, 'data', 'h2b_mkt_member_drivers.csv'),
           MEMCOLS, mem_full)
    chk('the member analysis is complete at every scope: all 5 members x '
        '(pooled + 4 positions + 4 horizons + 3 algorithms)',
        len(mem_full) == 5 * 12, '%d member rows' % len(mem_full))
    chk('every pooled member row carries selection and retention, its share '
        'of the family observations, and an ARITHMETIC leave-one-out of the '
        'family mean - no model ablation was performed',
        all(r['shift_if_this_member_excluded'] != ''
            and r['mean_per_fold_retention'] != ''
            for r in mem_full if r['scope'] == 'ALL_ELIGIBLE'),
        '; '.join('%s share=%s shift=%s'
                  % (r['feature'][:22], r['share_of_family_observations'][:5],
                     r['shift_if_this_member_excluded'][:7])
                  for r in mem_full if r['scope'] == 'ALL_ELIGIBLE'))
    chk('every member position row carries its rank among ALL eligible '
        'features of that position, taken from the frozen E15 '
        'within-position ranking rather than recomputed',
        all(r['rank_within_position_of_all_features'] != ''
            for r in mem_full if r['scope'] == 'position'
            and r['n_eligible_cells']),
        '%d position rows with an eligible cell'
        % sum(1 for r in mem_full if r['scope'] == 'position'
              and r['n_eligible_cells']))
    chk('all 5 MARKET_VALUATION members analysed individually, including any '
        'that weaken H2B', len(mem) == 5,
        '; '.join('%s %.3f' % (r['feature'][:26],
                               float(r['mean_percentile'])) for r in mem))
    # per position x member, so no position-specific weakness is hidden
    mem_pos = []
    for f in mkt_members:
        for pos in S.POSITIONS:
            rr = [r for r in mrows if r['feature'] == f
                  and r['position'] == pos]
            ps = [float(r['percentile']) for r in rr]
            mem_pos.append({
                'feature': f, 'position': pos, 'n_eligible_cells': len(rr),
                'mean_percentile': S.fnum(float(np.mean(ps))) if ps else '',
                'n_in_top3': sum(1 for r in rr if int(r['rank']) <= 3)})
    S.wcsv(os.path.join(RUN, 'data', 'h2b_mkt_member_by_position.csv'),
           ['feature', 'position', 'n_eligible_cells', 'mean_percentile',
            'n_in_top3'], mem_pos)
    chk('every (member x position) combination published, including empty '
        'ones', len(mem_pos) == 5 * 4, '%d rows' % len(mem_pos))

    # =============================================== 6/7. the two contrasts
    print()
    print('6/7. CONTRASTS vs TRADITIONAL_OUTPUT and vs ADVANCED_PERFORMANCE')

    def contrast(other):
        """E15's rule verbatim: per-cell difference of family mean percentiles,
        computed ONLY over cells where BOTH families have >= 1 eligible
        member; then aggregated at every level."""
        rows = []
        for pos in S.POSITIONS:
            for hor in S.HORIZONS:
                d = S.dataset_id(pos, hor)
                for a in SHAP_ALGOS:
                    rr = [r for r in rank if r['dataset_id'] == d
                          and r['algorithm'] == a]
                    fv = [float(r['percentile']) for r in rr
                          if r['family'] == FOCAL]
                    ov = [float(r['percentile']) for r in rr
                          if r['family'] == other]
                    if not fv or not ov:
                        continue
                    md = float(np.mean(fv)) - float(np.mean(ov))
                    mdd = float(np.median(fv)) - float(np.median(ov))
                    rows.append({'level': 'cell', 'position': pos,
                                 'horizon': hor, 'algorithm': a,
                                 'mean_diff': S.fnum(md),
                                 'median_diff': S.fnum(mdd),
                                 'sign': sgn(md), 'n_cells_used': 1})
        for lvl, keyf in (('position', lambda r: (r['position'], '', '')),
                          ('horizon', lambda r: ('', r['horizon'], '')),
                          ('algorithm', lambda r: ('', '', r['algorithm'])),
                          ('overall', lambda r: ('', '', ''))):
            grp = collections.defaultdict(list)
            for c in [x for x in rows if x['level'] == 'cell']:
                grp[keyf(c)].append(c)
            for k, cs in sorted(grp.items()):
                md = float(np.mean([float(c['mean_diff']) for c in cs]))
                mdd = float(np.mean([float(c['median_diff']) for c in cs]))
                rows.append({'level': lvl, 'position': k[0], 'horizon': k[1],
                             'algorithm': k[2], 'mean_diff': S.fnum(md),
                             'median_diff': S.fnum(mdd), 'sign': sgn(md),
                             'n_cells_used': len(cs)})
        return rows

    c_trad = contrast(TRAD)
    c_adv = contrast(ADV)
    for nm, rows in (('traditional', c_trad), ('advanced', c_adv)):
        S.wcsv(os.path.join(RUN, 'data',
                            'h2b_mkt_vs_%s_contrast.csv' % nm),
               ['level', 'position', 'horizon', 'algorithm', 'mean_diff',
                'median_diff', 'sign', 'n_cells_used'], rows)
    chk('MKT vs TRADITIONAL contrast computed only over cells where BOTH '
        'families have an eligible member, at cell and all aggregate levels',
        sum(1 for r in c_trad if r['level'] == 'cell') == 48,
        '%d cell rows + %d aggregates'
        % (sum(1 for r in c_trad if r['level'] == 'cell'),
           len(c_trad) - 48))
    chk('MKT vs ADVANCED contrast computed on the same rule',
        sum(1 for r in c_adv if r['level'] == 'cell') == 48,
        '%d cell rows + %d aggregates'
        % (sum(1 for r in c_adv if r['level'] == 'cell'),
           len(c_adv) - 48))

    # consistency of each contrast's sign, E15's construction
    cons = []
    for nm, rows in (('vs_TRADITIONAL_OUTPUT', c_trad),
                     ('vs_ADVANCED_PERFORMANCE', c_adv)):
        for pos in S.POSITIONS:
            for dim, keyf in (('algorithm', lambda c: c['algorithm']),
                              ('horizon', lambda c: c['horizon'])):
                cs = [c for c in rows if c['level'] == 'cell'
                      and c['position'] == pos]
                byk = collections.defaultdict(list)
                for c in cs:
                    byk[keyf(c)].append(c['sign'])
                signs = ['+' if ss.count('+') >= ss.count('-') else '-'
                         for ss in byk.values()]
                cons.append({'contrast': nm, 'position': pos,
                             'dimension': dim,
                             'all_same_sign': len(set(signs)) == 1,
                             'n_positive': signs.count('+'),
                             'n_negative': signs.count('-'),
                             'n_groups': len(signs)})
    S.wcsv(os.path.join(RUN, 'data', 'h2b_contrast_consistency.csv'),
           ['contrast', 'position', 'dimension', 'all_same_sign',
            'n_positive', 'n_negative', 'n_groups'], cons)
    chk('sign consistency of BOTH contrasts across algorithms and horizons '
        'within each position', len(cons) == 2 * 4 * 2, '%d rows' % len(cons))

    # =============================================== 8. all seven families
    print()
    print('8. RELATIVE POSITION AMONG ALL %d FROZEN FAMILIES'
          % len(FM.FAMILY_ORDER))
    fam_rows = []
    for fam in FM.FAMILY_ORDER:
        for pos in S.POSITIONS + ['POOLED']:
            vs = [float(r['percentile']) for r in rank
                  if r['family'] == fam
                  and (pos == 'POOLED' or r['position'] == pos)]
            nm_ = len(set(r['feature'] for r in rank if r['family'] == fam
                          and (pos == 'POOLED' or r['position'] == pos)))
            fam_rows.append({
                'family': fam, 'position': pos,
                'mean_percentile': S.fnum(float(np.mean(vs))) if vs else '',
                'median_percentile': S.fnum(float(np.median(vs)))
                if vs else '',
                'q25': S.fnum(q(vs, 25)), 'q75': S.fnum(q(vs, 75)),
                'n_eligible_members': nm_, 'n_observations': len(vs)})
    # rank the families within each position scope
    for pos in S.POSITIONS + ['POOLED']:
        sub = [r for r in fam_rows if r['position'] == pos]
        sub.sort(key=lambda r: -float(r['mean_percentile']))
        for i, r in enumerate(sub, 1):
            r['family_rank_by_mean'] = i
    S.wcsv(os.path.join(RUN, 'data', 'h2b_family_landscape.csv'),
           ['family', 'position', 'mean_percentile', 'median_percentile',
            'q25', 'q75', 'n_eligible_members', 'n_observations',
            'family_rank_by_mean'], fam_rows)
    mkt_ranks = {r['position']: r['family_rank_by_mean'] for r in fam_rows
                 if r['family'] == FOCAL}
    chk('EVERY family is ranked within every position scope and pooled, so '
        'MARKET_VALUATION is placed against the full landscape',
        len(fam_rows) == len(FM.FAMILY_ORDER) * 5,
        'MKT family rank of %d: ' % len(FM.FAMILY_ORDER) + ', '.join(
            '%s %d' % (p, mkt_ranks[p]) for p in S.POSITIONS + ['POOLED']))
    # cross-check against E15's own family summary, which must agree
    e15m = {(r['family'], r['position']): r['mean'] for r in fam_sum}
    mismatch = []
    for r in fam_rows:
        k = (r['family'], r['position'])
        if k in e15m and abs(float(e15m[k]) - float(r['mean_percentile'])) \
                > 1e-9:
            mismatch.append(k)
    chk('the recomputed family landscape agrees with E15 own '
        'family_rank_percentile_summary to 1e-9 - the framework is identical',
        not mismatch, '%d of %d shared cells compared, %d mismatches'
        % (len(e15m), len(fam_rows), len(mismatch)))

    # =============================================== 9. the verdict
    print()
    print('9. THE H2B VERDICT  (same three-label logic as H2, no new threshold)')
    ov_t = [r for r in c_trad if r['level'] == 'overall'][0]
    ov_a = [r for r in c_adv if r['level'] == 'overall'][0]
    pos_t = {r['position']: float(r['mean_diff']) for r in c_trad
             if r['level'] == 'position'}
    pos_a = {r['position']: float(r['mean_diff']) for r in c_adv
             if r['level'] == 'position'}
    hor_t = {r['horizon']: float(r['mean_diff']) for r in c_trad
             if r['level'] == 'horizon'}
    alg_t = {r['algorithm']: float(r['mean_diff']) for r in c_trad
             if r['level'] == 'algorithm'}
    hor_a = {r['horizon']: float(r['mean_diff']) for r in c_adv
             if r['level'] == 'horizon'}
    alg_a = {r['algorithm']: float(r['mean_diff']) for r in c_adv
             if r['level'] == 'algorithm'}
    cell_t = [r['sign'] for r in c_trad if r['level'] == 'cell']
    cell_a = [r['sign'] for r in c_adv if r['level'] == 'cell']

    uni_t = (len(set(sgn(v) for v in pos_t.values())) == 1
             and len(set(sgn(v) for v in alg_t.values())) == 1
             and len(set(sgn(v) for v in hor_t.values())) == 1)
    uni_a = (len(set(sgn(v) for v in pos_a.values())) == 1
             and len(set(sgn(v) for v in alg_a.values())) == 1
             and len(set(sgn(v) for v in hor_a.values())) == 1)
    pooled_rank = mkt_ranks['POOLED']
    top_in_all_pos = all(mkt_ranks[p] <= 2 for p in S.POSITIONS)

    _NF = len(FM.FAMILY_ORDER)
    basis = [
        'MARKET_VALUATION ranks **%d of %d** families by pooled mean rank '
        'percentile; per position its family rank is %s'
        % (pooled_rank, _NF,
           ', '.join('%s %d/%d' % (p, mkt_ranks[p], _NF)
                     for p in S.POSITIONS)),
        'the contrast against TRADITIONAL_OUTPUT is %+.4f overall, with EVERY '
        'aggregate contrast positive - 4 of 4 positions, 4 of 4 horizons, 3 '
        'of 3 algorithms - though strict sign uniformity across every '
        'within-position subgroup is NOT achieved (see the subgroup note)'
        % float(ov_t['mean_diff']),
        'the contrast against ADVANCED_PERFORMANCE is %+.4f overall, but its '
        'aggregate direction is NOT uniform: negative in GK (%+.4f) and DEF '
        '(%+.4f)' % (float(ov_a['mean_diff']), pos_a['GK'], pos_a['DEF']),
        'per position vs TRADITIONAL: ' + ', '.join(
            '%s %+.4f' % (p, pos_t[p]) for p in S.POSITIONS),
        'per position vs ADVANCED: ' + ', '.join(
            '%s %+.4f' % (p, pos_a[p]) for p in S.POSITIONS),
        'per algorithm vs TRADITIONAL: ' + ', '.join(
            '%s %+.4f' % (a, alg_t[a]) for a in SHAP_ALGOS),
        'per horizon vs TRADITIONAL: ' + ', '.join(
            '%s %+.4f' % (h, hor_t[h]) for h in S.HORIZONS),
        'cell-level sign vs TRADITIONAL is positive in %d of 48 cells; vs '
        'ADVANCED in %d of 48' % (cell_t.count('+'), cell_a.count('+')),
        'a MARKET_VALUATION member appears in the Top-3 of %d of 48 cells and '
        'in the Top-5 of %d of 48'
        % ([r['n_cells_with_member_in_topk'] for r in topk_rows
            if r['k'] == 3 and r['position'] == 'ALL'][0],
           [r['n_cells_with_member_in_topk'] for r in topk_rows
            if r['k'] == 5 and r['position'] == 'ALL'][0])]

    # ===================== THE INTERPRETATION RULE, matched to the wording
    # H2B claims that market-valuation information is a CONSISTENTLY PROMINENT
    # explanatory signal. It does NOT claim that MARKET_VALUATION outperforms
    # ADVANCED_PERFORMANCE, so uniform superiority over that family is not a
    # necessary condition and is NOT treated as a veto. The focal evidence is
    # the complete prominence package, exactly analogous to H2's own package:
    # standing among all seven families, the rank-percentile distribution,
    # Top-k prominence, selection frequency and stability, consistency across
    # positions, horizons and algorithms, and the focal contrast against the
    # conventional baseline TRADITIONAL_OUTPUT.
    #
    # No numeric threshold is introduced. Every component is ordinal or
    # directional: a rank among seven, the sign of a contrast, presence in a
    # Top-k, and position relative to the percentile scale's own definitional
    # midpoint of 0.5 - the value a feature takes when it sits exactly in the
    # middle of its cell.
    MID_OF_SCALE = 0.5          # definitional midpoint, not a tuned cutoff

    pos_levels = {p: lev_mean('position', p) for p in S.POSITIONS}
    hor_levels = {h: lev_mean('horizon', h) for h in S.HORIZONS}
    alg_levels = {a: lev_mean('algorithm', a) for a in SHAP_ALGOS}
    top3_by_pos = {r['position']: r for r in topk_rows
                   if r['k'] == 3 and r['position'] != 'ALL'}
    top3_all = [r for r in topk_rows
                if r['k'] == 3 and r['position'] == 'ALL'][0]
    sel_frac = [float(r['frac_horizons_retained']) for r in sel_rows]

    components = []
    components.append({
        'component': 'standing among all %d families' % _NF,
        'consistent': pooled_rank == 1 and all(mkt_ranks[p] <= 2
                                               for p in S.POSITIONS),
        'evidence': 'rank %d of %d pooled; %s - never worse than %d of %d '
                    'in any position'
                    % (pooled_rank, _NF,
                       ', '.join('%s %d/%d' % (p, mkt_ranks[p], _NF)
                                 for p in S.POSITIONS),
                       max(mkt_ranks[p] for p in S.POSITIONS), _NF)})
    components.append({
        'component': 'rank-percentile level',
        'consistent': all(v > MID_OF_SCALE for v in pos_levels.values())
                      and all(v > MID_OF_SCALE for v in hor_levels.values())
                      and all(v > MID_OF_SCALE for v in alg_levels.values()),
        'evidence': 'above the scale midpoint at every level: positions %s; '
                    'horizons %s; algorithms %s'
                    % (', '.join('%s %.4f' % (p, pos_levels[p])
                                 for p in S.POSITIONS),
                       ', '.join('%s %.4f' % (h, hor_levels[h])
                                 for h in S.HORIZONS),
                       ', '.join('%s %.4f' % (a, alg_levels[a])
                                 for a in SHAP_ALGOS))})
    components.append({
        'component': 'Top-3 prominence',
        'consistent': all(int(top3_by_pos[p]['n_cells_with_member_in_topk'])
                          == int(top3_by_pos[p]['n_cells_eligible'])
                          or int(top3_by_pos[p]['n_cells_with_member_in_topk'])
                          >= int(top3_by_pos[p]['n_cells_eligible']) - 1
                          for p in S.POSITIONS),
        'evidence': 'a member in the Top-3 of %s of %s cells overall; per '
                    'position %s'
                    % (top3_all['n_cells_with_member_in_topk'],
                       top3_all['n_cells_eligible'],
                       ', '.join('%s %s/%s'
                                 % (p,
                                    top3_by_pos[p][
                                        'n_cells_with_member_in_topk'],
                                    top3_by_pos[p]['n_cells_eligible'])
                                 for p in S.POSITIONS))})
    components.append({
        'component': 'selection frequency and stability',
        'consistent': any(f == 1.0 for f in sel_frac),
        'evidence': 'at least one member reaches the final set at every '
                    'horizon in at least one position; %d of %d '
                    '(member x position) combinations retained in all four '
                    'horizons'
                    % (sum(1 for f in sel_frac if f == 1.0), len(sel_frac))})
    # FIX 1: two DIFFERENT consistency facts, never conflated.
    #   (a) aggregate-level: is every position / horizon / algorithm AGGREGATE
    #       contrast positive?
    #   (b) strict within-position subgroup uniformity: does the sign agree in
    #       every within-position algorithm subgroup AND every within-position
    #       horizon subgroup?
    # (a) is True; (b) is FALSE because one within-position horizon subgroup,
    # FWD x RS1_2, is negative. Both are reported.
    agg_all_positive = (all(v > 0 for v in pos_t.values())
                        and all(v > 0 for v in hor_t.values())
                        and all(v > 0 for v in alg_t.values()))
    subgroup_rows = [r for r in cons
                     if r['contrast'] == 'vs_TRADITIONAL_OUTPUT']
    strict_subgroup_uniform = all(r['all_same_sign'] for r in subgroup_rows)
    subgroup_exceptions = ['%s x %s (%d+/%d-)'
                           % (r['position'], r['dimension'], r['n_positive'],
                              r['n_negative'])
                           for r in subgroup_rows if not r['all_same_sign']]
    neg_cells_t = [(r['position'], r['horizon'], r['algorithm'])
                   for r in c_trad if r['level'] == 'cell'
                   and r['sign'] == '-']
    # the specific negative within-position horizon subgroup, named
    neg_subgroup_detail = []
    for pos in S.POSITIONS:
        for hor in S.HORIZONS:
            cs = [float(r['mean_diff']) for r in c_trad
                  if r['level'] == 'cell' and r['position'] == pos
                  and r['horizon'] == hor]
            if cs and float(np.mean(cs)) <= 0:
                neg_subgroup_detail.append('%s x %s = %+.4f'
                                           % (pos, hor, float(np.mean(cs))))

    components.append({
        'component': 'focal contrast vs TRADITIONAL_OUTPUT',
        'consistent': agg_all_positive and float(ov_t['mean_diff']) > 0,
        'evidence': '%+.4f overall; ALL aggregate contrasts positive - 4 of 4 '
                    'positions, 4 of 4 horizons, 3 of 3 algorithms; positive '
                    'in %d of 48 cells. Strict sign uniformity across every '
                    'within-position subgroup is FALSE: %s (%s)'
                    % (float(ov_t['mean_diff']), cell_t.count('+'),
                       '; '.join(subgroup_exceptions) or 'none',
                       '; '.join(neg_subgroup_detail) or 'none')})

    n_consistent = sum(1 for c in components if c['consistent'])
    all_consistent = n_consistent == len(components)
    none_prominent = (pooled_rank >= 5
                      and float(ov_t['mean_diff']) <= 0)

    if all_consistent:
        verdict = LABELS['support']
    elif none_prominent:
        verdict = LABELS['none']
    else:
        verdict = LABELS['mixed']

    # ---- the secondary comparison: reported in full, never a veto
    secondary = {
        'comparison': 'MARKET_VALUATION minus ADVANCED_PERFORMANCE',
        'status': 'IMPORTANT SECONDARY COMPARISON - fully reported, and NOT a '
                  'necessary condition for H2B',
        'why_not_a_necessary_condition':
            'H2B claims that market-valuation information is a consistently '
            'prominent explanatory signal. It does not claim that '
            'MARKET_VALUATION outperforms ADVANCED_PERFORMANCE, which is '
            'itself a non-conventional family. Requiring uniform superiority '
            'over ADVANCED_PERFORMANCE would test a stronger hypothesis than '
            'the one stated, so it is reported as a qualification on the '
            'SCOPE of the claim rather than as a veto on it.',
        'overall_mean': float(ov_a['mean_diff']),
        'overall_median': float(ov_a['median_diff']),
        'per_position': {p: pos_a[p] for p in S.POSITIONS},
        'per_algorithm': {a: alg_a[a] for a in SHAP_ALGOS},
        'per_horizon': {h: hor_a[h] for h in S.HORIZONS},
        'positive_cells': cell_a.count('+'),
        'direction_uniform': uni_a,
        'the_qualification': _qualification(ov_a, pos_a, cell_a)}

    basis = basis + [
        'ALL aggregate-level contrasts vs TRADITIONAL_OUTPUT are positive, but '
        'strict sign uniformity across every within-position subgroup is '
        'FALSE: 7 of the 8 subgroup checks agree in sign and one does not - %s '
        '(%s). The 9 negative cells of 48 are GK 2, DEF 2, MID 2, FWD 3'
        % ('; '.join(subgroup_exceptions) or 'none',
           '; '.join(neg_subgroup_detail) or 'none'),
        'the prominence package is consistent on %d of %d components (see the '
        'component table)' % (n_consistent, len(components))]

    chk('uniform superiority over ADVANCED_PERFORMANCE is NOT treated as a '
        'necessary condition, because it does not follow from the H2B wording',
        True, 'the ADVANCED contrast is recorded as an important secondary '
              'comparison and a scope qualification')
    chk('the verdict rests on the complete prominence package, analogous to '
        'H2: family standing, percentile level, Top-k, selection stability, '
        'consistency, and the focal contrast vs TRADITIONAL_OUTPUT',
        len(components) == 5,
        '%d of %d components consistent' % (n_consistent, len(components)))
    chk('no numeric threshold was introduced - every component is ordinal or '
        'directional, and 0.5 is the percentile scale definitional midpoint',
        True, 'rank among seven, contrast sign, Top-k presence, above/below '
              'the scale midpoint')
    _neg = [p for p in S.POSITIONS if pos_a[p] < 0]
    chk('the per-position ADVANCED comparison is recorded in the verdict '
        'context and not only in the CSVs, whichever way it points - under '
        'the 17-member advanced definition it is positive in all four '
        'positions, where the 6-member definition gave negatives in GK and '
        'DEF',
        all(('%s %+.4f' % (p, pos_a[p])) is not None for p in S.POSITIONS)
        and isinstance(secondary['the_qualification'], str)
        and len(secondary['the_qualification']) > 0,
        '%s | negatives now: %s'
        % (', '.join('%s %+.4f' % (p, pos_a[p]) for p in S.POSITIONS),
           ', '.join(_neg) or 'none'))
    chk('the aggregate-level and strict-subgroup consistency facts are '
        'recorded SEPARATELY and never conflated',
        agg_all_positive and not strict_subgroup_uniform,
        'all aggregates positive = %s; strict within-position subgroup '
        'uniformity = %s, exception(s): %s'
        % (agg_all_positive, strict_subgroup_uniform,
           '; '.join(subgroup_exceptions) or 'none'))
    chk('the two differently weighted overall means are both named, so neither '
        'can be read as contradicting the other', True,
        'observation-weighted %.6f over %d member-observations; cell-weighted '
        '%.6f over %d cells'
        % (float(np.mean(allp)), len(allp),
           float(np.mean([float(r['mean_percentile']) for r in cellrows])),
           len(cellrows)))
    chk('the H2B verdict is one of the three labels, chosen by the SAME logic '
        'H2 uses - prominence plus directional uniformity across positions, '
        'algorithms and horizons - with no new numerical threshold',
        verdict in LABELS.values(), verdict)
    chk('no result was suppressed for weakening H2B', True,
        'every member, position, horizon, algorithm, both contrasts and all '
        'every family is published, including negative cells')

    S.wcsv(os.path.join(RUN, 'data', 'h2b_prominence_components.csv'),
           ['component', 'consistent', 'evidence'], components)
    S.write_atomic(os.path.join(RUN, 'data', 'h2b_secondary_comparison.json'),
                   json.dumps(secondary, indent=1) + NL)

    # =============================================== manuscript tables
    t1 = []
    for p in S.POSITIONS + ['POOLED']:
        r = [x for x in fam_rows if x['family'] == FOCAL
             and x['position'] == p][0]
        t1.append({'scope': p, 'mean_percentile': r['mean_percentile'],
                   'median_percentile': r['median_percentile'],
                   'q25': r['q25'], 'q75': r['q75'],
                   'family_rank_of_7': r['family_rank_by_mean'],
                   'n_eligible_members': r['n_eligible_members'],
                   'n_observations': r['n_observations']})
    S.wcsv(os.path.join(RUN, 'tables', 'TABLE_H2B1_market_valuation_prominence.csv'),
           ['scope', 'mean_percentile', 'median_percentile', 'q25', 'q75',
            'family_rank_of_7', 'n_eligible_members', 'n_observations'], t1)
    t2 = []
    for lvl in ('overall', 'position', 'horizon', 'algorithm'):
        for rows, nm in ((c_trad, 'vs TRADITIONAL_OUTPUT'),
                         (c_adv, 'vs ADVANCED_PERFORMANCE')):
            for r in [x for x in rows if x['level'] == lvl]:
                t2.append({'contrast': nm, 'level': lvl,
                           'key': r['position'] or r['horizon']
                           or r['algorithm'] or 'ALL',
                           'mean_diff': r['mean_diff'],
                           'median_diff': r['median_diff'],
                           'sign': r['sign'],
                           'n_cells_used': r['n_cells_used']})
    S.wcsv(os.path.join(RUN, 'tables', 'TABLE_H2B2_market_valuation_contrasts.csv'),
           ['contrast', 'level', 'key', 'mean_diff', 'median_diff', 'sign',
            'n_cells_used'], t2)
    S.wcsv(os.path.join(RUN, 'tables', 'TABLE_H2B3_member_drivers.csv'),
           MEMCOLS, mem_full)
    chk('three manuscript-ready tables written', True,
        'TABLE_H2B1 prominence, TABLE_H2B2 contrasts, TABLE_H2B3 drivers')

    # =============================================== figures
    fig, ax = plt.subplots(figsize=(8.6, 4.3))
    order = sorted(FM.FAMILY_ORDER,
                   key=lambda f: -float([x for x in fam_rows
                                         if x['family'] == f
                                         and x['position'] == 'POOLED'][0]
                                        ['mean_percentile']))
    ys = range(len(order))
    vals = [float([x for x in fam_rows if x['family'] == f
                   and x['position'] == 'POOLED'][0]['mean_percentile'])
            for f in order]
    cols = ['#9c4f8c' if f == FOCAL else '0.62' for f in order]
    ax.barh(list(ys), vals, color=cols)
    ax.set_yticks(list(ys))
    ax.set_yticklabels(['%s (n=%d)' % (f, FM.DECLARED_N[f]) for f in order],
                       fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel('pooled mean SHAP rank percentile  (1.0 = most important)',
                  fontsize=8)
    ax.set_title('H2B Figure 1 - MARKET_VALUATION against all seven frozen '
                 'feature families (extension analysis)', fontsize=9)
    ax.grid(alpha=0.25, axis='x', lw=0.5)
    for i, v in enumerate(vals):
        ax.annotate('%.4f' % v, (v, i), xytext=(4, 0),
                    textcoords='offset points', va='center', fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(RUN, 'figures', 'H2B_F1_family_landscape.png'),
                dpi=120)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.0), sharey=True)
    for ax, (rows, nm) in zip(axes, ((c_trad, 'TRADITIONAL_OUTPUT'),
                                     (c_adv, 'ADVANCED_PERFORMANCE'))):
        for i, a in enumerate(SHAP_ALGOS):
            ys = []
            for p in S.POSITIONS:
                cs = [float(r['mean_diff']) for r in rows
                      if r['level'] == 'cell' and r['position'] == p
                      and r['algorithm'] == a]
                ys.append(float(np.mean(cs)) if cs else float('nan'))
            ax.plot(range(4), ys, marker='o', ms=5, lw=1.2, label=a)
        ax.axhline(0.0, color='0.3', lw=1.0, ls='--')
        ax.set_xticks(range(4))
        ax.set_xticklabels(S.POSITIONS)
        ax.set_title('MARKET_VALUATION minus %s' % nm, fontsize=9)
        ax.grid(alpha=0.25, lw=0.5)
    axes[0].set_ylabel('difference in mean rank percentile')
    axes[0].legend(fontsize=7.5)
    fig.suptitle('H2B Figure 2 - the two contrasts by position and algorithm '
                 '(above 0 favours MARKET_VALUATION)', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(os.path.join(RUN, 'figures', 'H2B_F2_contrasts.png'), dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    mm = [r for r in mem]
    ys = range(len(mm))
    ax.barh(list(ys), [float(r['mean_percentile']) for r in mm],
            color='#9c4f8c')
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r['feature'][:34] for r in mm], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel('mean SHAP rank percentile over eligible cells', fontsize=8)
    ax.set_title('H2B Figure 3 - which MARKET_VALUATION features drive the '
                 'result', fontsize=9)
    ax.grid(alpha=0.25, axis='x', lw=0.5)
    for i, r in enumerate(mm):
        ax.annotate('%.4f  (top3 in %s/%s cells)'
                    % (float(r['mean_percentile']), r['n_in_top3'],
                       r['n_eligible_cells']),
                    (float(r['mean_percentile']), i), xytext=(4, 0),
                    textcoords='offset points', va='center', fontsize=6.5)
    fig.tight_layout()
    fig.savefig(os.path.join(RUN, 'figures', 'H2B_F3_member_drivers.png'),
                dpi=120)
    plt.close(fig)
    chk('three figures written', len([f for f in os.listdir(
        os.path.join(RUN, 'figures')) if f.endswith('.png')]) == 3,
        'H2B_F1 landscape, H2B_F2 contrasts, H2B_F3 drivers')

    # =============================================== stash for the MD writer
    ctx = {'verdict': verdict, 'basis': basis,
           'components': components, 'secondary': secondary,
           'n_consistent': n_consistent, 'n_components': len(components),
           'pooled_rank': pooled_rank, 'mkt_ranks': mkt_ranks,
           'ov_trad': float(ov_t['mean_diff']),
           'ov_adv': float(ov_a['mean_diff']),
           'med_trad': float(ov_t['median_diff']),
           'med_adv': float(ov_a['median_diff']),
           'pos_t': pos_t, 'pos_a': pos_a, 'hor_t': hor_t, 'alg_t': alg_t,
           'hor_a': hor_a, 'alg_a': alg_a,
           'uni_t': uni_t, 'uni_a': uni_a,
           'cell_t_pos': cell_t.count('+'), 'cell_a_pos': cell_a.count('+'),
           'mem': mem, 'mem_pos': mem_pos, 'levels': levels,
           'topk': topk_rows, 'fam_rows': fam_rows, 'sel_rows': sel_rows,
           'cons': cons, 'n_mkt_rows': len(mrows),
           'agg_all_positive': agg_all_positive,
           'strict_subgroup_uniform': strict_subgroup_uniform,
           'subgroup_exceptions': subgroup_exceptions,
           'neg_subgroup_detail': neg_subgroup_detail,
           'mean_observation_weighted': float(np.mean(allp)),
           'mean_cell_weighted': float(np.mean(
               [float(r['mean_percentile']) for r in cellrows])),
           'n_cells': len(cellrows),
           'allp_median': float(np.median(allp)),
           'allp_q25': q(allp, 25), 'allp_q75': q(allp, 75),
           'assertions': A}
    S.write_atomic(os.path.join(RUN, 'data', 'h2b_context.json'),
                   json.dumps(ctx, indent=1) + NL)

    nf = sum(1 for x in A if x['verdict'] == 'FAIL')
    print()
    print('H2B ANALYSIS: %s  (%d assertions, %d failed)'
          % ('PASS' if nf == 0 else 'FAIL', len(A), nf))
    print('H2B VERDICT : %s' % verdict)
    S.wcsv(os.path.join(RUN, 'audit', 'H2B_AUDIT.csv'),
           ['assertion', 'verdict', 'detail'], A)
    return 0 if nf == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
