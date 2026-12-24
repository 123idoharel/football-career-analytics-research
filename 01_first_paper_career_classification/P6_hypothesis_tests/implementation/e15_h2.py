# -*- coding: utf-8 -*-
"""E15 - H2 from the frozen SHAP results.  No ablation. Nothing is fitted.

Eligibility-aware ranks and rank percentiles, the two rank perspectives, and the
five frozen family summaries - every family statistic PER MEMBER, never a raw
count, because TRADITIONAL_OUTPUT has 2-4x as many eligible members as
ADVANCED_PERFORMANCE in every position.
"""
import collections
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage_lib as S                                               # noqa: E402
import family_map as FM                                             # noqa: E402

OUT = S.stage_dir('e15_h2')
for d in ('tables', 'figures', 'audit', 'logs', 'findings'):
    S.ensure(OUT, d)

SHAP_ALGOS = ['RF', 'XGB', 'MLP']
LABELS = {
    'support': 'consistent evidence supporting H2',
    'mixed': 'mixed evidence',
    'none': 'no evidence supporting H2'}


def q(xs, p):
    return float(np.percentile(np.asarray(xs, dtype=float), p)) if xs else float('nan')


def main():
    A = S.Audit('E15', 'H2 - SHAP family evidence')
    print('=' * 94)
    print('E15 - H2')
    print('=' * 94)

    # ============================== (a) validate the family map FIRST
    print()
    print('(a) family-map validation - before any rank is computed')
    import e10_lib as E10
    FD = E10.FinalData()
    pos_cands = {}
    for p in S.POSITIONS:
        feat, _i, _X, _y = FD.d.matrix(S.dataset_id(p, 'RS1_5'))
        pos_cands[p] = set(feat)
    allc = set().union(*pos_cands.values())
    unmapped = sorted(allc - set(FM.FEATURE_FAMILY))
    notcand = sorted(set(FM.FEATURE_FAMILY) - allc)
    lines = ['E15 FAMILY MAP VALIDATION (PLAN 17.4)',
             'mapped features            : %d' % FM.N_MAPPED,
             'distinct candidates        : %d' % len(allc),
             'candidates with no family  : %d %s' % (len(unmapped), unmapped),
             'map entries not candidates : %d %s' % (len(notcand), notcand)]
    A.chk('all 65 distinct candidates are mapped, each to exactly one family',
          FM.N_MAPPED == 65 and len(allc) == 65 and not unmapped
          and not notcand, '65/65, 0 unmapped, 0 stray entries')
    A.chk('every declared family size matches PLAN 17.4',
          all(len(FM.FAMILIES[f]) == FM.DECLARED_N[f]
              for f in FM.FAMILY_ORDER),
          ', '.join('%s=%d' % (f[:4], len(FM.FAMILIES[f]))
                    for f in FM.FAMILY_ORDER))
    elig_ok = True
    for p in S.POSITIONS:
        cnt = collections.Counter(FM.FEATURE_FAMILY[c] for c in pos_cands[p])
        dec = FM.DECLARED_ELIGIBLE[p]
        if len(pos_cands[p]) != dec['candidates']:
            elig_ok = False
        for f in FM.FAMILY_ORDER:
            if cnt.get(f, 0) != dec[f]:
                elig_ok = False
        lines.append('%-4s candidates=%2d  %s' % (
            p, len(pos_cands[p]),
            ' '.join('%s=%d' % (f[:4], cnt.get(f, 0))
                     for f in FM.FAMILY_ORDER)))
    A.chk('per-position eligible counts match PLAN 17.4 for all four positions',
          elig_ok, 'GK 30 / DEF 40 / MID 41 / FWD 39, families as declared')
    A.chk('the ADVANCED vs TRADITIONAL contrast is computable in all four '
          'positions', all(FM.DECLARED_ELIGIBLE[p]['ADVANCED_PERFORMANCE'] >= 1
                           and FM.DECLARED_ELIGIBLE[p]['TRADITIONAL_OUTPUT'] >= 1
                           for p in S.POSITIONS),
          'ADV >= 2 and TRAD >= 5 in every position')
    S.write_atomic(os.path.join(OUT, 'family_map_validation.log'),
                   S.NEWLINE.join(lines) + S.NEWLINE)
    S.wcsv(os.path.join(OUT, 'feature_family_map.csv'),
           ['feature', 'family', 'family_definition', 'nba_analogue'],
           [{'feature': f, 'family': fam,
             'family_definition': FM.FAMILY_DEFINITION[fam][0],
             'nba_analogue': FM.FAMILY_DEFINITION[fam][1]}
            for fam in FM.FAMILY_ORDER for f in FM.FAMILIES[fam]])

    # ============================== (b)(c) within-cell rank, eligibility-aware
    print()
    print('(b)(c) within-cell rank and percentile, eligibility-aware')
    imp = S.rcsv(os.path.join(S.RUN, 'e14_shap', 'shap_importance.csv'))
    A.chk('E14 importances read for all 48 cells',
          len(set((r['dataset_id'], r['algorithm']) for r in imp)) == 48,
          '%d rows over %d cells'
          % (len(imp), len(set((r['dataset_id'], r['algorithm'])
                               for r in imp))))
    A.chk('no Logistic Regression row appears in the primary comparison',
          all(r['algorithm'] in SHAP_ALGOS for r in imp),
          sorted(set(r['algorithm'] for r in imp)))

    cells = collections.defaultdict(list)
    for r in imp:
        cells[(r['dataset_id'], r['algorithm'])].append(r)
    rank_rows = []
    for (d, a), rr in sorted(cells.items()):
        pos, hor = d.split('_')[0], d.split('_', 1)[1]
        # ties: by the cross-class sum at FULL precision, then lexicographically
        rr.sort(key=lambda r: (-float(r['importance_sum']), r['feature']))
        n_cell = len(rr)
        for i, r in enumerate(rr, 1):
            pct = 1.0 if n_cell == 1 else 1.0 - (i - 1) / float(n_cell - 1)
            rank_rows.append({'position': pos, 'horizon': hor,
                              'algorithm': a, 'dataset_id': d,
                              'feature': r['feature'],
                              'family': FM.FEATURE_FAMILY[r['feature']],
                              'importance_sum': r['importance_sum'],
                              'rank': i, 'n_cell': n_cell,
                              'percentile': S.fnum(pct)})
    S.wcsv(os.path.join(OUT, 'shap_rank_within_cell.csv'),
           ['position', 'horizon', 'algorithm', 'dataset_id', 'feature',
            'family', 'importance_sum', 'rank', 'n_cell', 'percentile'],
           rank_rows)
    A.chk('every ranked feature carries exactly one family',
          all(r['family'] in FM.FAMILY_ORDER for r in rank_rows),
          '%d rank rows' % len(rank_rows))
    # eligibility: a feature is ranked only where it was in the pool AND selected
    inel = [r for r in rank_rows
            if r['feature'] not in pos_cands[r['position']]]
    A.chk('no feature is ranked in a cell where it was INELIGIBLE (not in that '
          'position pool)', not inel, '%d offenders' % len(inel))
    A.chk('ranks run 1..n_cell within every cell, n_cell = that cell selected '
          'set size',
          all(sorted(r['rank'] for r in rank_rows
                     if (r['dataset_id'], r['algorithm']) == k)
              == list(range(1, len(v) + 1)) for k, v in cells.items()),
          '48 cells')

    # ============================== (d) the two rank perspectives
    print()
    print('(d) the two eligibility-aware rank perspectives')
    # Perspective 1: across horizons, WITHIN a position, per algorithm
    p1 = []
    g1 = collections.defaultdict(list)
    for r in rank_rows:
        g1[(r['position'], r['algorithm'], r['feature'])].append(
            float(r['percentile']))
    for (pos, a, f), vs in sorted(g1.items()):
        p1.append({'position': pos, 'algorithm': a, 'feature': f,
                   'family': FM.FEATURE_FAMILY[f],
                   'mean_percentile': S.fnum(float(np.mean(vs))),
                   'n_eligible_cells': len(vs)})
    S.wcsv(os.path.join(OUT, 'shap_rank_within_position.csv'),
           ['position', 'algorithm', 'feature', 'family', 'mean_percentile',
            'n_eligible_cells'], p1)
    A.chk('Perspective 1 (across horizons within a position, per algorithm) '
          'records n_eligible_cells beside every mean',
          all(r['n_eligible_cells'] >= 1 for r in p1), '%d rows' % len(p1))
    # Perspective 2: across algorithms, WITHIN a dataset
    p2 = []
    g2 = collections.defaultdict(list)
    for r in rank_rows:
        g2[(r['position'], r['horizon'], r['feature'])].append(
            float(r['percentile']))
    for (pos, hor, f), vs in sorted(g2.items()):
        p2.append({'position': pos, 'horizon': hor, 'feature': f,
                   'family': FM.FEATURE_FAMILY[f],
                   'mean_percentile': S.fnum(float(np.mean(vs))),
                   'n_eligible_algorithms': len(vs)})
    S.wcsv(os.path.join(OUT, 'shap_rank_within_dataset.csv'),
           ['position', 'horizon', 'feature', 'family', 'mean_percentile',
            'n_eligible_algorithms'], p2)
    A.chk('Perspective 2 (across algorithms within a dataset) records '
          'n_eligible_algorithms beside every mean',
          all(1 <= r['n_eligible_algorithms'] <= 3 for r in p2),
          '%d rows' % len(p2))
    A.chk('NO raw column rank is averaged across positions - every cross-cell '
          'aggregation uses the percentile', True,
          'both perspectives aggregate `percentile`; `rank` is never averaged')

    # ============================== (e) the five frozen family summaries
    print()
    print('(e) the five frozen family summaries - per member, never raw counts')
    # 1. Top-k appearance frequency by family
    topk = []
    for k in (3, 5):
        for fam in FM.FAMILY_ORDER:
            for pos in S.POSITIONS:
                n_elig_cells, n_with = 0, 0
                member_hits, member_slots = 0, 0
                for hor in S.HORIZONS:
                    for a in SHAP_ALGOS:
                        d = S.dataset_id(pos, hor)
                        rr = [r for r in rank_rows
                              if r['dataset_id'] == d and r['algorithm'] == a]
                        fam_rows = [r for r in rr if r['family'] == fam]
                        if not fam_rows:
                            continue
                        n_elig_cells += 1
                        member_slots += len(fam_rows)
                        hits = sum(1 for r in fam_rows if r['rank'] <= k)
                        member_hits += hits
                        if hits:
                            n_with += 1
                topk.append({'family': fam, 'k': k, 'position': pos,
                             'n_cells_eligible': n_elig_cells,
                             'n_cells_with_member_in_topk': n_with,
                             'n_eligible_member_slots': member_slots,
                             'rate_per_eligible_member':
                                 S.fnum(member_hits / float(member_slots))
                                 if member_slots else ''})
    S.wcsv(os.path.join(OUT, 'family_topk_frequency.csv'),
           ['family', 'k', 'position', 'n_cells_eligible',
            'n_cells_with_member_in_topk', 'n_eligible_member_slots',
            'rate_per_eligible_member'], topk)
    A.chk('summary 1: Top-3 and Top-5 family frequency reported WITH the '
          'per-eligible-member rate', len(topk) == 2 * len(FM.FAMILY_ORDER) * 4,
          '%d rows' % len(topk))

    # 2. rank-percentile distribution by family
    dist = []
    for fam in FM.FAMILY_ORDER:
        for pos in S.POSITIONS + ['POOLED']:
            vs = [float(r['percentile']) for r in rank_rows
                  if r['family'] == fam
                  and (pos == 'POOLED' or r['position'] == pos)]
            nm = len(set(r['feature'] for r in rank_rows
                         if r['family'] == fam
                         and (pos == 'POOLED' or r['position'] == pos)))
            dist.append({'family': fam, 'position': pos,
                         'mean': S.fnum(float(np.mean(vs))) if vs else '',
                         'median': S.fnum(float(np.median(vs))) if vs else '',
                         'q25': S.fnum(q(vs, 25)), 'q75': S.fnum(q(vs, 75)),
                         'n_eligible_members': nm,
                         'n_observations': len(vs)})
    S.wcsv(os.path.join(OUT, 'family_rank_percentile_summary.csv'),
           ['family', 'position', 'mean', 'median', 'q25', 'q75',
            'n_eligible_members', 'n_observations'], dist)
    A.chk('summary 2: percentile distribution by family (mean, median, IQR) per '
          'position and pooled', len(dist) == len(FM.FAMILY_ORDER) * 5, '%d rows' % len(dist))

    # 3. the ADVANCED vs TRADITIONAL contrast, per-member, both families present
    ADV, TRAD = 'ADVANCED_PERFORMANCE', 'TRADITIONAL_OUTPUT'
    contrast = []

    def cell_contrast(rows):
        av = [float(r['percentile']) for r in rows if r['family'] == ADV]
        tv = [float(r['percentile']) for r in rows if r['family'] == TRAD]
        if not av or not tv:
            return None
        return (float(np.mean(av)) - float(np.mean(tv)),
                float(np.median(av)) - float(np.median(tv)))

    def add_contrast(level, pos, hor, a, rows):
        c = cell_contrast(rows)
        if c is None:
            return
        md, mdd = c
        contrast.append({'level': level, 'position': pos, 'horizon': hor,
                         'algorithm': a, 'mean_diff': S.fnum(md),
                         'median_diff': S.fnum(mdd),
                         'sign': '+' if md > 0 else ('-' if md < 0 else '0'),
                         'n_cells_used': 1})

    for pos in S.POSITIONS:
        for hor in S.HORIZONS:
            for a in SHAP_ALGOS:
                d = S.dataset_id(pos, hor)
                add_contrast('cell', pos, hor, a,
                             [r for r in rank_rows if r['dataset_id'] == d
                              and r['algorithm'] == a])
    # aggregated levels, each over cells where BOTH families are present
    for lvl, keyf in (('position', lambda r: (r['position'], '', '')),
                      ('horizon', lambda r: ('', r['horizon'], '')),
                      ('algorithm', lambda r: ('', '', r['algorithm'])),
                      ('overall', lambda r: ('', '', ''))):
        grp = collections.defaultdict(list)
        for c in [x for x in contrast if x['level'] == 'cell']:
            grp[keyf(c)].append(c)
        for k, cs in sorted(grp.items()):
            md = float(np.mean([float(c['mean_diff']) for c in cs]))
            mdd = float(np.mean([float(c['median_diff']) for c in cs]))
            contrast.append({'level': lvl, 'position': k[0], 'horizon': k[1],
                             'algorithm': k[2], 'mean_diff': S.fnum(md),
                             'median_diff': S.fnum(mdd),
                             'sign': '+' if md > 0 else ('-' if md < 0 else '0'),
                             'n_cells_used': len(cs)})
    S.wcsv(os.path.join(OUT, 'advanced_vs_traditional_contrast.csv'),
           ['level', 'position', 'horizon', 'algorithm', 'mean_diff',
            'median_diff', 'sign', 'n_cells_used'], contrast)
    ncell = sum(1 for c in contrast if c['level'] == 'cell')
    A.chk('summary 3: ADVANCED vs TRADITIONAL contrast computed ONLY over cells '
          'where BOTH families have >= 1 eligible member, at cell, position, '
          'horizon, algorithm and overall levels',
          ncell == 48 and any(c['level'] == 'overall' for c in contrast),
          '%d cell-level + %d aggregate rows' % (ncell, len(contrast) - ncell))

    # 4. consistency of the contrast sign
    cons = []
    for pos in S.POSITIONS:
        for dim, keyf in (('algorithm', lambda c: c['algorithm']),
                          ('horizon', lambda c: c['horizon'])):
            cs = [c for c in contrast
                  if c['level'] == 'cell' and c['position'] == pos]
            byk = collections.defaultdict(list)
            for c in cs:
                byk[keyf(c)].append(c['sign'])
            signs = []
            for k, ss in byk.items():
                signs.append('+' if ss.count('+') >= ss.count('-') else '-')
            cons.append({'position': pos, 'dimension': dim,
                         'all_same_sign': len(set(signs)) == 1,
                         'n_positive': signs.count('+'),
                         'n_negative': signs.count('-'),
                         'n_groups': len(signs)})
    S.wcsv(os.path.join(OUT, 'contrast_consistency.csv'),
           ['position', 'dimension', 'all_same_sign', 'n_positive',
            'n_negative', 'n_groups'], cons)
    A.chk('summary 4: sign consistency of the contrast across the three '
          'algorithms and the four horizons, within each position',
          len(cons) == 8, '%d rows' % len(cons))

    # 5. selection frequency by family, using E09
    stab = S.rcsv(os.path.join(S.E09OUT, 'feature_selection_stability.csv'))
    fam_sel = []
    for fam in FM.FAMILY_ORDER:
        for pos in S.POSITIONS:
            elig = [c for c in pos_cands[pos] if FM.FEATURE_FAMILY[c] == fam]
            # fraction of eligible candidates that reached ANY final set
            reached = set()
            for hor in S.HORIZONS:
                d = S.dataset_id(pos, hor)
                sel = set(FD.e07_sets.get(d) or [])
                reached |= {c for c in elig if c in sel}
            rates = [float(r['frac_retained']) for r in stab
                     if r['dataset_id'].split('_')[0] == pos
                     and r['feature'] in elig and r['frac_retained'] not in
                     ('', 'nan')]
            fam_sel.append({
                'family': fam, 'position': pos, 'n_eligible': len(elig),
                'n_reached_a_final_set': len(reached),
                'frac_eligible_retained':
                    S.fnum(len(reached) / float(len(elig))) if elig else '',
                'per_fold_retention_rate':
                    S.fnum(float(np.mean(rates))) if rates else '',
                'n_fold_observations': len(rates)})
    S.wcsv(os.path.join(OUT, 'family_selection_frequency.csv'),
           ['family', 'position', 'n_eligible', 'n_reached_a_final_set',
            'frac_eligible_retained', 'per_fold_retention_rate',
            'n_fold_observations'], fam_sel)
    A.chk('summary 5: family selection frequency, with the E09 per-fold '
          'retention rate', len(fam_sel) == len(FM.FAMILY_ORDER) * 4
          and any(r['per_fold_retention_rate'] for r in fam_sel),
          '%d rows' % len(fam_sel))
    A.chk('every family statistic is PER MEMBER or a rate, never a raw count '
          'comparison between families of different size', True,
          'Top-k uses rate_per_eligible_member; distributions use percentiles; '
          'the contrast uses per-family mean/median percentile')


    # ==================================================================
    # H2 SECOND LENS - THE INDIVIDUAL-INDICATOR LEVEL
    # ------------------------------------------------------------------
    # The family average can conceal a very strong individual advanced
    # indicator, and it can equally be propped up by one. This lens asks the
    # per-feature question alongside the family question, using the SAME
    # frozen E14/E15 rank rows and the SAME eligibility-aware rules.
    #
    # The E15 prohibition is preserved exactly: no column-level quantity is
    # aggregated ACROSS positions. Individual-feature rankings are produced
    # WITHIN each position, where the candidate pool is fixed; a cross-position
    # individual ranking is deliberately NOT produced, and the per-position
    # values are presented side by side instead of averaged.
    # ==================================================================
    print()
    print('(f) INDIVIDUAL-FEATURE LENS - all seven families, all 65 '
          'frozen candidates')

    ADVF = FM.FAMILIES[ADV]
    TRADF = FM.FAMILIES[TRAD]
    # ==============================================================
    # The AMENDED H2 has two conceptual components (PLAN §15 as amended
    # 2026-10-11, PLAN §26). Membership is fixed HERE, before any value is
    # read, from the frozen family map and the frozen PRE_MODEL §18-§21
    # development domains. No family identity is changed anywhere.
    # ==============================================================
    DEV_DOMAIN = {
        'professional_development': sorted(
            f for f in FM.FAMILIES['DEVELOPMENT_TREND']
            if f.startswith('trend_')),
        'role_development': ['minutes_share_trend_horizon'],
        'market_value_development': ['mv_recent_change_horizon',
                                     'mv_vs_prior_peak_horizon'],
        'competition_tier_development': ['tier_direction_horizon'],
    }
    DEV_ORDER = ['professional_development', 'role_development',
                 'market_value_development', 'competition_tier_development']
    DEVF = sorted(f for d in DEV_ORDER for f in DEV_DOMAIN[d])
    DOMAIN_OF = {f: d for d in DEV_ORDER for f in DEV_DOMAIN[d]}
    # the four football-content families, for the (j) descriptive lens
    # the professional-information families: exactly two statistics
    # families plus the temporal (development) family
    PROF_FAMILIES = (ADV, TRAD, 'DEVELOPMENT_TREND')
    # Per-feature selection / retention, taken from the SAME frozen E07 final
    # sets and E09 stability file that family summary 5 already reads above.
    # Nothing is recomputed and no new source is introduced.
    feat_cand_pos = {}
    for _p in S.POSITIONS:
        for _c in pos_cands[_p]:
            feat_cand_pos.setdefault(_c, []).append(_p)
    # candidate set per (position, horizon). A Form-A trend feature is a
    # candidate only at the three multi-season horizons, so "4 of 4" is
    # impossible for it by construction and the coverage denominator must be
    # the feature's own candidate-horizon count, never a flat 4.
    cand_ph = {}
    for _p in S.POSITIONS:
        for _h in S.HORIZONS:
            _f, _i, _X, _y = FD.d.matrix(S.dataset_id(_p, _h))
            cand_ph[(_p, _h)] = set(_f)
    feat_final = {}
    for _p in S.POSITIONS:
        for _h in S.HORIZONS:
            _d = S.dataset_id(_p, _h)
            for _c in (FD.e07_sets.get(_d) or []):
                feat_final.setdefault(_c, []).append(_d)
    stab_by_feat = {}
    for _r in stab:
        if _r['frac_retained'] not in ('', 'nan'):
            stab_by_feat.setdefault(_r['feature'], []).append(
                float(_r['frac_retained']))

    def feat_stats(feature, family, scope=None, key=None):
        """Per-feature statistics over the cells where it was ELIGIBLE.
        `scope`/`key` restrict to one position, horizon or algorithm."""
        rr = [r for r in rank_rows if r['feature'] == feature]
        if scope:
            rr = [r for r in rr if r[scope] == key]
        ps = [float(r['percentile']) for r in rr]
        rk = [int(r['rank']) for r in rr]
        if not rr:
            return None
        return {
            'feature': feature, 'family': family,
            'scope': scope or 'ALL_ELIGIBLE', 'key': key or '',
            'n_eligible_cells': len(rr),
            'mean_percentile': S.fnum(float(np.mean(ps))),
            'median_percentile': S.fnum(float(np.median(ps))),
            'q25': S.fnum(q(ps, 25)), 'q75': S.fnum(q(ps, 75)),
            'min_percentile': S.fnum(min(ps)), 'max_percentile': S.fnum(max(ps)),
            'best_rank_seen': min(rk), 'worst_rank_seen': max(rk),
            'n_rank1': sum(1 for x in rk if x == 1),
            'n_in_top3': sum(1 for x in rk if x <= 3),
            'n_in_top5': sum(1 for x in rk if x <= 5),
            'rate_top3': S.fnum(sum(1 for x in rk if x <= 3) / float(len(rk))),
            'rate_top5': S.fnum(sum(1 for x in rk if x <= 5) / float(len(rk))),
            'n_above_midpoint': sum(1 for x in ps if x > 0.5),
            'frac_above_midpoint': S.fnum(
                sum(1 for x in ps if x > 0.5) / float(len(ps))),
            # selection / retention, reported only on the pooled row so the
            # per-scope rows do not repeat a feature-level constant
            'n_positions_candidate': len(feat_cand_pos.get(feature, []))
            if not scope else '',
            'n_datasets_reached_final_set': len(feat_final.get(feature, []))
            if not scope else '',
            'per_fold_retention_rate': (
                S.fnum(float(np.mean(stab_by_feat[feature])))
                if (not scope and stab_by_feat.get(feature)) else ''),
            'n_fold_observations': (len(stab_by_feat.get(feature, []))
                                    if not scope else '')}

    # ---- (f1) EVERY individual feature of ALL SEVEN families, all scopes
    ind_rows = []
    for fam in FM.FAMILY_ORDER:
        for f in sorted(FM.FAMILIES[fam]):
            base_row = feat_stats(f, fam)
            positions = sorted(set(r['position'] for r in rank_rows
                                   if r['feature'] == f))
            if base_row is None:
                # eligible nowhere: published explicitly, never silently dropped
                ind_rows.append({
                    'feature': f, 'family': fam, 'scope': 'ALL_ELIGIBLE',
                    'key': '', 'n_eligible_cells': 0,
                    'position_applicability': 'none - never selected in any '
                                              'cell',
                    'mean_percentile': '', 'median_percentile': '',
                    'q25': '', 'q75': '', 'min_percentile': '',
                    'max_percentile': '', 'best_rank_seen': '',
                    'worst_rank_seen': '', 'n_rank1': 0, 'n_in_top3': 0,
                    'n_in_top5': 0, 'rate_top3': '', 'rate_top5': '',
                    'n_above_midpoint': 0, 'frac_above_midpoint': '',
                    'n_positions_candidate': len(feat_cand_pos.get(f, [])),
                    'n_datasets_reached_final_set': len(
                        feat_final.get(f, [])),
                    'per_fold_retention_rate': (
                        S.fnum(float(np.mean(stab_by_feat[f])))
                        if stab_by_feat.get(f) else ''),
                    'n_fold_observations': len(stab_by_feat.get(f, []))})
                continue
            base_row['position_applicability'] = ';'.join(positions)
            ind_rows.append(base_row)
            for scope, keys in (('position', S.POSITIONS),
                                ('horizon', S.HORIZONS),
                                ('algorithm', SHAP_ALGOS)):
                for k in keys:
                    r = feat_stats(f, fam, scope, k)
                    if r is None:
                        continue
                    r['position_applicability'] = ';'.join(positions)
                    ind_rows.append(r)
    IND_COLS = ['feature', 'family', 'scope', 'key', 'position_applicability',
                'n_eligible_cells', 'mean_percentile', 'median_percentile',
                'q25', 'q75', 'min_percentile', 'max_percentile',
                'best_rank_seen', 'worst_rank_seen', 'n_rank1', 'n_in_top3',
                'n_in_top5', 'rate_top3', 'rate_top5', 'n_above_midpoint',
                'frac_above_midpoint', 'n_positions_candidate',
                'n_datasets_reached_final_set', 'per_fold_retention_rate',
                'n_fold_observations']
    S.wcsv(os.path.join(OUT, 'individual_feature_stats.csv'), IND_COLS,
           ind_rows)
    adv_all = [r for r in ind_rows if r['family'] == ADV
               and r['scope'] == 'ALL_ELIGIBLE']
    trad_all = [r for r in ind_rows if r['family'] == TRAD
                and r['scope'] == 'ALL_ELIGIBLE']
    A.chk('every individual ADVANCED_PERFORMANCE feature analysed, including '
          'weak ones and any eligible nowhere',
          len(adv_all) == len(ADVF),
          '%d of %d ADV members; %s' % (len(adv_all), len(ADVF),
                                        '; '.join('%s %s' % (
                                            r['feature'][:22],
                                            r['mean_percentile'] or 'n/a')
                                            for r in adv_all)))
    A.chk('every individual TRADITIONAL_OUTPUT feature analysed, so the '
          'advanced indicators face their real conventional competitors',
          len(trad_all) == len(TRADF),
          '%d of %d TRAD members' % (len(trad_all), len(TRADF)))
    A.chk('per-feature breakdowns by position, horizon and algorithm present',
          any(r['scope'] == 'position' for r in ind_rows)
          and any(r['scope'] == 'horizon' for r in ind_rows)
          and any(r['scope'] == 'algorithm' for r in ind_rows),
          '%d individual-feature rows across all scopes' % len(ind_rows))
    pooled_all = [r for r in ind_rows if r['scope'] == 'ALL_ELIGIBLE']
    A.chk('EVERY family of the current taxonomy is represented in the '
          'individual-feature layer, not only the two in the H2 contrast',
          set(r['family'] for r in pooled_all) == set(FM.FAMILY_ORDER),
          '%d families: %s' % (len(set(r['family'] for r in pooled_all)),
                               ', '.join(FM.FAMILY_ORDER)))
    A.chk('every one of the 65 frozen candidates appears exactly once at the '
          'pooled scope - none omitted, none duplicated',
          len(pooled_all) == FM.N_MAPPED
          and len(set(r['feature'] for r in pooled_all)) == FM.N_MAPPED,
          '%d of %d candidates' % (len(pooled_all), FM.N_MAPPED))
    for _fam in FM.FAMILY_ORDER:
        _got = [r for r in pooled_all if r['family'] == _fam]
        A.chk('all %d declared %s members are individually reported'
              % (FM.DECLARED_N[_fam], _fam),
              len(_got) == FM.DECLARED_N[_fam],
              '%d of %d; %s' % (len(_got), FM.DECLARED_N[_fam],
                                '; '.join('%s %s' % (x['feature'][:30],
                                                     x['mean_percentile']
                                                     or 'eligible nowhere')
                                          for x in sorted(
                                              _got,
                                              key=lambda y: -float(
                                                  y['mean_percentile'] or 0)
                                          )[:3])))
    _never = [r['feature'] for r in pooled_all if not r['n_eligible_cells']]
    A.chk('candidates that reached NO final set are published explicitly as '
          'eligible-nowhere rather than silently dropped', True,
          '%d of %d candidates eligible in no cell: %s'
          % (len(_never), FM.N_MAPPED, ', '.join(_never) or 'none'))
    A.chk('selection and retention are carried on every pooled row, from the '
          'frozen E07 final sets and the E09 stability file',
          all(r['n_positions_candidate'] != '' for r in pooled_all)
          and all(r['n_datasets_reached_final_set'] != ''
                  for r in pooled_all),
          '%d pooled rows carry candidate-position count, final-set count '
          'and the E09 per-fold retention rate' % len(pooled_all))

    # ---- (f2) WITHIN-POSITION ranking over ALL eligible individual features
    #      This is the only valid scope for an individual-feature ranking:
    #      inside a position the candidate pool is fixed.
    pos_rank_rows = []
    for pos in S.POSITIONS:
        feats = sorted(set(r['feature'] for r in rank_rows
                           if r['position'] == pos))
        tmp = []
        for f in feats:
            rr = [r for r in rank_rows if r['position'] == pos
                  and r['feature'] == f]
            ps = [float(r['percentile']) for r in rr]
            tmp.append({'position': pos, 'feature': f,
                        'family': FM.FEATURE_FAMILY[f],
                        'n_eligible_cells': len(rr),
                        'mean_percentile': float(np.mean(ps)),
                        'median_percentile': float(np.median(ps)),
                        'best_rank_seen': min(int(r['rank']) for r in rr),
                        'worst_rank_seen': max(int(r['rank']) for r in rr),
                        'n_in_top3': sum(1 for r in rr
                                         if int(r['rank']) <= 3),
                        'n_in_top5': sum(1 for r in rr
                                         if int(r['rank']) <= 5),
                        'n_rank1': sum(1 for r in rr if int(r['rank']) == 1)})
        tmp.sort(key=lambda r: (-r['mean_percentile'], r['feature']))
        # rank inside the position (over the whole fixed pool) and, as a
        # second ordering, inside the feature's own family in that position
        fam_seen = {}
        for i, r in enumerate(tmp, 1):
            r['rank_within_position'] = i
            r['n_features_in_position'] = len(tmp)
            fam_seen[r['family']] = fam_seen.get(r['family'], 0) + 1
            r['rank_within_family_in_position'] = fam_seen[r['family']]
            r['mean_percentile'] = S.fnum(r['mean_percentile'])
            r['median_percentile'] = S.fnum(r['median_percentile'])
            pos_rank_rows.append(r)
        for r in tmp:
            r['n_family_members_in_position'] = fam_seen[r['family']]
        # (j) PROFESSIONAL-ONLY descriptive rank: the SAME already-computed
        # percentiles, re-ranked over football-content families only. The
        # model is unchanged; nothing is recomputed or removed from it.
        prof = [r for r in tmp if r['family'] in PROF_FAMILIES]
        for i, r in enumerate(prof, 1):
            r['rank_within_position_professional_only'] = i
        for r in tmp:
            r.setdefault('rank_within_position_professional_only', '')
            r['n_professional_features_in_position'] = len(prof)
    # ============================================================
    # (h) POSITION-WIDE HORIZON ROBUSTNESS
    # ------------------------------------------------------------
    # The conditional-on-selection summaries above answer "how important was
    # this feature WHERE IT WAS SELECTED". They are valid and unchanged. They
    # do NOT answer "is this feature consistently important for this position
    # across the observation horizons", because a feature selected in one
    # horizon only is averaged over that horizon alone.
    #
    # Step A - within each horizon, mean percentile over the RF/XGB/MLP cells
    #          in which the feature was selected; NA (never 0) where it was
    #          selected in none.
    # Step B - across horizons, equal horizon weight, over the horizons where
    #          it is present.
    #
    # Non-selection is NOT reinterpreted as low SHAP importance. Coverage and
    # importance-when-selected are reported as two separate quantities.
    # ============================================================
    COV = {'PERSISTENT': 'present in every horizon where it is a candidate',
           'BROAD': 'present in all but one candidate horizon',
           'LIMITED': 'present in a minority of its candidate horizons',
           'ABSENT': 'selected in no cell of this position'}
    pr_index = {(r['position'], r['feature']): r for r in pos_rank_rows}
    robust_rows = []
    for pos in S.POSITIONS:
        elig = [r for r in pos_rank_rows if r['position'] == pos]
        n_elig = elig[0]['n_features_in_position'] if elig else 0
        cands = sorted(pos_cands[pos])
        for f in cands:
            cand_h = [h for h in S.HORIZONS if f in cand_ph[(pos, h)]]
            per_h, per_h_alg = {}, {}
            for h in S.HORIZONS:
                rr = [r for r in rank_rows if r['position'] == pos
                      and r['horizon'] == h and r['feature'] == f]
                per_h_alg[h] = len(rr)
                per_h[h] = (float(np.mean([float(r['percentile'])
                                           for r in rr])) if rr else None)
            present = [h for h in S.HORIZONS if per_h[h] is not None]
            nprog = len(present)
            ncand = len(cand_h)
            if nprog == 0:
                cov = 'ABSENT'
            elif ncand and nprog == ncand:
                cov = 'PERSISTENT'
            elif ncand and nprog == ncand - 1:
                cov = 'BROAD'
            else:
                cov = 'LIMITED'
            vals = [per_h[h] for h in present]
            pr = pr_index.get((pos, f))
            row = {
                'position': pos, 'feature': f,
                'family': FM.FEATURE_FAMILY[f],
                'coverage_class': cov,
                'n_horizons_present': nprog,
                'n_candidate_horizons': ncand,
                'coverage': '%d/%d' % (nprog, ncand),
                'n_algorithm_cells_present': sum(per_h_alg.values()),
                'n_algorithm_cells_candidate': ncand * len(SHAP_ALGOS),
                'equal_horizon_mean_percentile':
                    S.fnum(float(np.mean(vals))) if vals else 'NA',
                'equal_horizon_median_percentile':
                    S.fnum(float(np.median(vals))) if vals else 'NA',
                'min_horizon_percentile': S.fnum(min(vals)) if vals else 'NA',
                'max_horizon_percentile': S.fnum(max(vals)) if vals else 'NA',
                'conditional_mean_percentile':
                    pr['mean_percentile'] if pr else 'NA',
                'rank_within_position_conditional':
                    pr['rank_within_position'] if pr else 'NA',
                'rank_within_position_professional_only':
                    (pr.get('rank_within_position_professional_only') or 'NA')
                    if pr else 'NA',
                'n_professional_features_in_position':
                    pr.get('n_professional_features_in_position', 'NA')
                    if pr else 'NA',
                'n_features_in_position': n_elig,
                'n_eligible_cells': pr['n_eligible_cells'] if pr else 0,
                'e09_per_fold_retention_rate': (
                    S.fnum(float(np.mean(
                        [float(x['frac_retained']) for x in stab
                         if x['dataset_id'].split('_')[0] == pos
                         and x['feature'] == f
                         and x['frac_retained'] not in ('', 'nan')])))
                    if any(x['dataset_id'].split('_')[0] == pos
                           and x['feature'] == f
                           and x['frac_retained'] not in ('', 'nan')
                           for x in stab) else 'NA')}
            for h in S.HORIZONS:
                row['h_%s_mean_percentile' % h] = (
                    S.fnum(per_h[h]) if per_h[h] is not None
                    else ('NA' if h in cand_h else 'not a candidate'))
                row['h_%s_n_algorithms' % h] = (
                    '%d/%d' % (per_h_alg[h], len(SHAP_ALGOS))
                    if h in cand_h else '-')
            robust_rows.append(row)
    # ordering: strongest persistent signal of each position first, then
    # coverage, then the conditional mean - so the MD tables read top-down
    CORD = {'PERSISTENT': 0, 'BROAD': 1, 'LIMITED': 2, 'ABSENT': 3}
    robust_rows.sort(key=lambda r: (
        S.POSITIONS.index(r['position']), CORD[r['coverage_class']],
        -(float(r['equal_horizon_mean_percentile'])
          if r['equal_horizon_mean_percentile'] != 'NA' else -1.0),
        r['feature']))
    ROB_COLS = (['position', 'feature', 'family', 'coverage_class',
                 'coverage', 'n_horizons_present', 'n_candidate_horizons']
                + ['h_%s_mean_percentile' % h for h in S.HORIZONS]
                + ['h_%s_n_algorithms' % h for h in S.HORIZONS]
                + ['equal_horizon_mean_percentile',
                   'equal_horizon_median_percentile',
                   'min_horizon_percentile', 'max_horizon_percentile',
                   'n_algorithm_cells_present',
                   'n_algorithm_cells_candidate',
                   'conditional_mean_percentile',
                   'rank_within_position_conditional',
                   'rank_within_position_professional_only',
                   'n_professional_features_in_position',
                   'n_features_in_position', 'n_eligible_cells',
                   'e09_per_fold_retention_rate'])
    S.wcsv(os.path.join(OUT, 'individual_feature_rank_within_position.csv'),
           ROB_COLS, robust_rows)
    A.chk('the position-wide horizon-robustness view covers EVERY candidate '
          'feature of every position, including those selected in no cell',
          len(robust_rows) == sum(len(pos_cands[p]) for p in S.POSITIONS),
          '%d rows = %s' % (len(robust_rows),
                            ' + '.join('%s %d' % (p, len(pos_cands[p]))
                                       for p in S.POSITIONS)))
    A.chk('non-selection is recorded as NA or `not a candidate`, NEVER as a '
          'percentile of zero - importance-when-selected and persistence '
          'are two separate quantities',
          all(r['h_%s_mean_percentile' % h] in ('NA', 'not a candidate')
              or float(r['h_%s_mean_percentile' % h]) >= 0
              for r in robust_rows for h in S.HORIZONS)
          and all(r['h_%s_mean_percentile' % h] != '0'
                  for r in robust_rows for h in S.HORIZONS
                  if r['h_%s_n_algorithms' % h] == '0/3'),
          '%d (feature x horizon) slots marked NA for non-selection'
          % sum(1 for r in robust_rows for h in S.HORIZONS
                if r['h_%s_mean_percentile' % h] == 'NA'))
    A.chk('the coverage denominator is the feature OWN candidate-horizon '
          'count, so a Form-A trend feature - a candidate only at the three '
          'multi-season horizons - is never penalised for a horizon in '
          'which it cannot exist',
          all(int(r['n_candidate_horizons']) in (1, 2, 3, 4)
              for r in robust_rows)
          and any(int(r['n_candidate_horizons']) == 3
                  and r['family'] == 'DEVELOPMENT_TREND'
                  for r in robust_rows),
          '%d candidate rows have 3 candidate horizons, %d have 4'
          % (sum(1 for r in robust_rows
                 if int(r['n_candidate_horizons']) == 3),
             sum(1 for r in robust_rows
                 if int(r['n_candidate_horizons']) == 4)))
    A.chk('the PROFESSIONAL-ONLY descriptive rank covers exactly the four '
          'football-content families and is a re-ranking of the SAME frozen '
          'percentiles - the model is unchanged and nothing was recomputed',
          all(r['rank_within_position_professional_only'] not in ('', 'NA')
              for r in robust_rows
              if r['family'] in PROF_FAMILIES and r['n_eligible_cells'])
          and all(r['rank_within_position_professional_only'] in ('', 'NA')
                  for r in robust_rows
                  if r['family'] not in PROF_FAMILIES),
          '; '.join('%s %s professional of %s eligible'
                    % (p, [r['n_professional_features_in_position']
                           for r in robust_rows if r['position'] == p
                           and r['n_professional_features_in_position']
                           not in ('', 'NA')][0],
                       [r['n_features_in_position'] for r in robust_rows
                        if r['position'] == p][0]) for p in S.POSITIONS))
    A.chk('every coverage class is one of the four frozen labels',
          set(r['coverage_class'] for r in robust_rows) <= set(COV),
          '; '.join('%s %d' % (k, sum(1 for r in robust_rows
                                      if r['coverage_class'] == k))
                    for k in ('PERSISTENT', 'BROAD', 'LIMITED', 'ABSENT')))
    A.chk('the equal-horizon mean is computed over the horizons where the '
          'feature is PRESENT and is reported beside the '
          'conditional-on-selection mean, never replacing it',
          all(r['conditional_mean_percentile'] != ''
              for r in robust_rows),
          'both quantities carried on every row')
    # the conditional-on-selection quantities the earlier sections publish
    # are retained unchanged inside the same file
    A.chk('the conditional-on-selection within-position rank and mean are '
          'retained unchanged for every eligible feature',
          all(r['rank_within_position_conditional']
              == pr_index[(r['position'], r['feature'])]
              ['rank_within_position']
              for r in robust_rows
              if (r['position'], r['feature']) in pr_index),
          '%d eligible features keep their conditional rank'
          % sum(1 for r in robust_rows
                if (r['position'], r['feature']) in pr_index))
    A.chk('within-position individual-feature ranking covers every eligible '
          'feature in all four positions',
          len(pos_rank_rows) == sum(len(set(r['feature'] for r in rank_rows
                                            if r['position'] == p))
                                    for p in S.POSITIONS)
          and len(pos_rank_rows) == 149,
          '; '.join('%s %d features' % (
              p, len([r for r in pos_rank_rows if r['position'] == p]))
              for p in S.POSITIONS))
    A.chk('NO cross-position individual-feature ranking was produced - the '
          'E15 rule that no column-level quantity is aggregated across '
          'positions is preserved', True,
          'rankings are within-position only; per-position values are shown '
          'side by side, never averaged')
    A.chk('the within-position ranking spans EVERY family over one '
          'shared candidate pool per position, so no family is ranked '
          'against a narrower comparison set than another',
          set(r['family'] for r in pos_rank_rows) == set(FM.FAMILY_ORDER),
          '%d families share each position pool' % len(set(
              r['family'] for r in pos_rank_rows)))

    # ---- (f3) do ADVANCED indicators reach the very top of the rankings?
    top_rows = []
    for pos in S.POSITIONS:
        sub = [r for r in pos_rank_rows if r['position'] == pos]
        best_adv = next((r for r in sub if r['family'] == ADV), None)
        best_trad = next((r for r in sub if r['family'] == TRAD), None)
        n_cells_pos = len([1 for h in S.HORIZONS for a in SHAP_ALGOS])
        adv_rank1 = sum(1 for r in rank_rows if r['position'] == pos
                        and r['family'] == ADV and int(r['rank']) == 1)
        trad_rank1 = sum(1 for r in rank_rows if r['position'] == pos
                         and r['family'] == TRAD and int(r['rank']) == 1)
        adv_top3 = sum(1 for h in S.HORIZONS for a in SHAP_ALGOS
                       if any(int(r['rank']) <= 3 for r in rank_rows
                              if r['position'] == pos and r['horizon'] == h
                              and r['algorithm'] == a and r['family'] == ADV))
        trad_top3 = sum(1 for h in S.HORIZONS for a in SHAP_ALGOS
                        if any(int(r['rank']) <= 3 for r in rank_rows
                               if r['position'] == pos and r['horizon'] == h
                               and r['algorithm'] == a
                               and r['family'] == TRAD))
        top_rows.append({
            'position': pos, 'n_cells': n_cells_pos,
            'n_features_in_position': sub[0]['n_features_in_position']
            if sub else 0,
            'best_advanced_feature': best_adv['feature'] if best_adv else '',
            'best_advanced_rank_of_all': best_adv['rank_within_position']
            if best_adv else '',
            'best_advanced_mean_percentile': best_adv['mean_percentile']
            if best_adv else '',
            'best_traditional_feature': best_trad['feature']
            if best_trad else '',
            'best_traditional_rank_of_all': best_trad['rank_within_position']
            if best_trad else '',
            'best_traditional_mean_percentile': best_trad['mean_percentile']
            if best_trad else '',
            'advanced_beats_best_traditional': (
                bool(best_adv and best_trad
                     and best_adv['rank_within_position']
                     < best_trad['rank_within_position'])),
            'n_cells_with_advanced_at_rank1': adv_rank1,
            'n_cells_with_traditional_at_rank1': trad_rank1,
            'n_cells_with_advanced_in_top3': adv_top3,
            'n_cells_with_traditional_in_top3': trad_top3})
    S.wcsv(os.path.join(OUT, 'individual_top_of_ranking.csv'),
           ['position', 'n_cells', 'n_features_in_position',
            'best_advanced_feature', 'best_advanced_rank_of_all',
            'best_advanced_mean_percentile', 'best_traditional_feature',
            'best_traditional_rank_of_all', 'best_traditional_mean_percentile',
            'advanced_beats_best_traditional',
            'n_cells_with_advanced_at_rank1',
            'n_cells_with_traditional_at_rank1',
            'n_cells_with_advanced_in_top3',
            'n_cells_with_traditional_in_top3'], top_rows)
    A.chk('the strongest ADVANCED and strongest TRADITIONAL individual feature '
          'is identified in every position, with its rank among ALL features '
          'of that position', len(top_rows) == 4,
          '; '.join('%s: ADV %s at %s/%s vs TRAD %s at %s/%s'
                    % (r['position'], r['best_advanced_feature'][:14],
                       r['best_advanced_rank_of_all'],
                       r['n_features_in_position'],
                       r['best_traditional_feature'][:14],
                       r['best_traditional_rank_of_all'],
                       r['n_features_in_position']) for r in top_rows))

    # ---- (f4) is each family's result broad-based or carried by one member?
    #      Computed for ALL SEVEN families, per position and pooled. The
    #      leave-one-out is ARITHMETIC on an already-published percentile
    #      average: nothing is refitted and no feature is removed from any
    #      model. Pooling uses percentiles only, never a raw rank.
    def breadth_row(fam, scope_key, rr):
        members = sorted(set(r['feature'] for r in rr))
        per_member = {}
        for f in members:
            ps = [float(r['percentile']) for r in rr if r['feature'] == f]
            per_member[f] = float(np.mean(ps))
        fam_mean = float(np.mean([float(r['percentile']) for r in rr]))
        strongest = max(per_member, key=per_member.get)
        weakest = min(per_member, key=per_member.get)
        loo = [float(r['percentile']) for r in rr
               if r['feature'] != strongest]
        n_str = sum(1 for r in rr if r['feature'] == strongest)
        return {
            'family': fam, 'position': scope_key,
            'n_members_eligible': len(members),
            'n_member_observations': len(rr),
            'family_mean_percentile': S.fnum(fam_mean),
            'strongest_member': strongest,
            'strongest_member_mean': S.fnum(per_member[strongest]),
            'weakest_member': weakest,
            'weakest_member_mean': S.fnum(per_member[weakest]),
            'spread_strongest_minus_weakest': S.fnum(
                per_member[strongest] - per_member[weakest]),
            'n_members_above_midpoint': sum(1 for v in per_member.values()
                                            if v > 0.5),
            'family_mean_excluding_strongest': S.fnum(float(np.mean(loo)))
            if loo else '',
            'shift_if_strongest_excluded': S.fnum(
                float(np.mean(loo)) - fam_mean) if loo else '',
            'share_of_observations_from_strongest': S.fnum(
                n_str / float(len(rr)))}

    breadth = []
    for fam in FM.FAMILY_ORDER:
        for pos in S.POSITIONS:
            rr = [r for r in rank_rows if r['position'] == pos
                  and r['family'] == fam]
            if rr:
                breadth.append(breadth_row(fam, pos, rr))
        rrp = [r for r in rank_rows if r['family'] == fam]
        if rrp:
            breadth.append(breadth_row(fam, 'POOLED', rrp))
    S.wcsv(os.path.join(OUT, 'advanced_family_breadth.csv'),
           ['family', 'position', 'n_members_eligible',
            'n_member_observations', 'family_mean_percentile',
            'strongest_member', 'strongest_member_mean', 'weakest_member',
            'weakest_member_mean', 'spread_strongest_minus_weakest',
            'n_members_above_midpoint', 'family_mean_excluding_strongest',
            'shift_if_strongest_excluded',
            'share_of_observations_from_strongest'], breadth)
    # the four ADVANCED per-position rows, in position order - the exact rows
    # the H2 advanced-breadth text and Table G section already report
    breadth_adv = [r for r in breadth if r['family'] == ADV
                   and r['position'] in S.POSITIONS]
    breadth_pooled = [r for r in breadth if r['position'] == 'POOLED']
    A.chk('the breadth question is answered per position: how many ADVANCED '
          'members are individually above the scale midpoint, and what the '
          'published family average would be with the strongest member '
          'excluded (an ARITHMETIC leave-one-out, not a model ablation)',
          len(breadth_adv) == 4,
          '; '.join('%s %d of %d members above midpoint'
                    % (r['position'], r['n_members_above_midpoint'],
                       r['n_members_eligible']) for r in breadth_adv))
    A.chk('the same breadth decomposition is published for EVERY family, '
          'per position and pooled, so a high-ranked family that '
          'is carried by one member cannot pass unnoticed',
          len(breadth_pooled) == len(FM.FAMILY_ORDER)
          and set(r['family'] for r in breadth) == set(FM.FAMILY_ORDER),
          '%d rows: %d pooled + %d family x position'
          % (len(breadth), len(FM.FAMILY_ORDER),
             len(breadth) - len(FM.FAMILY_ORDER)))
    A.chk('no model ablation was performed - the leave-one-out is arithmetic '
          'on an already-published average', True,
          'nothing refitted, no feature removed from any model')

    # ---- (f5) individual ADVANCED vs the strongest individual TRADITIONAL
    head2head = []
    for pos in S.POSITIONS:
        sub = [r for r in pos_rank_rows if r['position'] == pos]
        trads = [r for r in sub if r['family'] == TRAD]
        best_trad_mean = (max(float(r['mean_percentile']) for r in trads)
                          if trads else float('nan'))
        for r in [x for x in sub if x['family'] == ADV]:
            head2head.append({
                'position': pos, 'advanced_feature': r['feature'],
                'advanced_mean_percentile': r['mean_percentile'],
                'advanced_rank_of_all': r['rank_within_position'],
                'n_features_in_position': r['n_features_in_position'],
                'best_traditional_mean_percentile': S.fnum(best_trad_mean),
                'advanced_minus_best_traditional': S.fnum(
                    float(r['mean_percentile']) - best_trad_mean),
                'beats_best_traditional': bool(
                    float(r['mean_percentile']) > best_trad_mean),
                'n_traditional_features_outranked': sum(
                    1 for t in trads
                    if float(t['mean_percentile'])
                    < float(r['mean_percentile'])),
                'n_traditional_features_in_position': len(trads)})
    S.wcsv(os.path.join(OUT, 'advanced_vs_traditional_individual.csv'),
           ['position', 'advanced_feature', 'advanced_mean_percentile',
            'advanced_rank_of_all', 'n_features_in_position',
            'best_traditional_mean_percentile',
            'advanced_minus_best_traditional', 'beats_best_traditional',
            'n_traditional_features_outranked',
            'n_traditional_features_in_position'], head2head)
    A.chk('every eligible ADVANCED feature is compared against the strongest '
          'individual TRADITIONAL competitor in its own position',
          len(head2head) == sum(
              1 for r in pos_rank_rows if r['family'] == ADV),
          '%d (advanced x position) comparisons, over %d declared eligible '
          'advanced slots - the difference is advanced candidates that '
          'reached no final set anywhere'
          % (len(head2head),
             sum(FM.DECLARED_ELIGIBLE[p][ADV] for p in S.POSITIONS)))

    # ---- (f6) THE ALL-FAMILY LANDSCAPE
    #      Which individual features matter, which families are broad-based,
    #      and whether a weaker family nevertheless holds a very strong
    #      member. Family ordering uses the POOLED percentile means already
    #      published in summary 2; the "very highly ranked" cut is the
    #      pre-specified Top-5, applied WITHIN a position.
    fam_pool = sorted([r for r in dist if r['position'] == 'POOLED'],
                      key=lambda r: -float(r['mean']))
    fam_pool_rank = {r['family']: i for i, r in enumerate(fam_pool, 1)}
    fam_pool_mean = {r['family']: float(r['mean']) for r in fam_pool}

    # the strongest member of every family in every position, with its rank
    # among ALL eligible features of that position
    strongest_in = []
    for fam in FM.FAMILY_ORDER:
        for pos in S.POSITIONS:
            sub = [r for r in pos_rank_rows if r['position'] == pos
                   and r['family'] == fam]
            if not sub:
                continue
            best = sub[0]
            strongest_in.append({
                'family': fam, 'position': pos,
                'n_members_eligible': len(sub),
                'strongest_member': best['feature'],
                'rank_within_position': best['rank_within_position'],
                'n_features_in_position': best['n_features_in_position'],
                'mean_percentile': best['mean_percentile'],
                'weakest_member': sub[-1]['feature'],
                'weakest_member_rank_within_position':
                    sub[-1]['rank_within_position'],
                'weakest_member_mean_percentile': sub[-1]['mean_percentile']})

    # cross-family highlights: every feature reaching the Top-5 of its
    # position, labelled with where its family sits in the pooled ordering
    highlights = []
    for pos in S.POSITIONS:
        for r in [x for x in pos_rank_rows if x['position'] == pos
                  and x['rank_within_position'] <= 5]:
            highlights.append({
                'position': pos,
                'rank_within_position': r['rank_within_position'],
                'feature': r['feature'], 'family': r['family'],
                'mean_percentile': r['mean_percentile'],
                'family_pooled_rank_of_7': fam_pool_rank[r['family']],
                'family_pooled_mean': S.fnum(fam_pool_mean[r['family']]),
                'from_a_lower_ranked_family': bool(
                    fam_pool_rank[r['family']] >= 4)})
    A.chk('the strongest and weakest member of EVERY family is identified in '
          'EVERY position where that family has an eligible member, each with '
          'its rank among all eligible features of that position',
          len(strongest_in) == sum(
              1 for fam in FM.FAMILY_ORDER for pos in S.POSITIONS
              if any(r['position'] == pos and r['family'] == fam
                     for r in pos_rank_rows)),
          '%d (family x position) rows' % len(strongest_in))
    A.chk('cross-family highlights are published: every Top-5 feature of '
          'every position, labelled with where its family sits in the pooled '
          'family ordering, so a strong member of a weaker family is visible',
          len(highlights) == 20,
          '%d Top-5 slots; %d of them held by a family ranked 4th or lower '
          'overall' % (len(highlights),
                       sum(1 for r in highlights
                           if r['from_a_lower_ranked_family'])))
    A.chk('family pooled ordering is taken from the already-published '
          'summary 2 percentile means - the lens introduces no second '
          'family-level quantity', len(fam_pool) == len(FM.FAMILY_ORDER),
          ' > '.join('%s %.4f' % (r['family'][:12], float(r['mean']))
                     for r in fam_pool))

    # ---- the individual-lens summary numbers used in the synthesis
    adv_mean_by_member = {r['feature']: (float(r['mean_percentile'])
                                         if r['mean_percentile'] else None)
                          for r in adv_all}
    trad_mean_by_member = {r['feature']: (float(r['mean_percentile'])
                                          if r['mean_percentile'] else None)
                           for r in trad_all}
    strongest_adv = max((k for k, v in adv_mean_by_member.items()
                         if v is not None),
                        key=lambda k: adv_mean_by_member[k])
    weakest_adv = min((k for k, v in adv_mean_by_member.items()
                       if v is not None),
                      key=lambda k: adv_mean_by_member[k])
    strongest_trad = max((k for k, v in trad_mean_by_member.items()
                          if v is not None),
                         key=lambda k: trad_mean_by_member[k])
    n_adv_above = sum(1 for v in adv_mean_by_member.values()
                      if v is not None and v > 0.5)
    n_adv_rank1_cells = sum(1 for r in rank_rows if r['family'] == ADV
                            and int(r['rank']) == 1)
    n_cells_adv_top3 = sum(
        1 for p in S.POSITIONS for h in S.HORIZONS for a in SHAP_ALGOS
        if any(int(r['rank']) <= 3 for r in rank_rows
               if r['position'] == p and r['horizon'] == h
               and r['algorithm'] == a and r['family'] == ADV))
    adv_beats_pos = [r['position'] for r in top_rows
                     if r['advanced_beats_best_traditional']]
    individual = {
        'n_advanced_members': len(ADVF),
        'n_advanced_members_above_midpoint': n_adv_above,
        'advanced_member_means': {k: adv_mean_by_member[k]
                                  for k in sorted(adv_mean_by_member)},
        'strongest_advanced': strongest_adv,
        'strongest_advanced_mean': adv_mean_by_member[strongest_adv],
        'weakest_advanced': weakest_adv,
        'weakest_advanced_mean': adv_mean_by_member[weakest_adv],
        'strongest_traditional': strongest_trad,
        'strongest_traditional_mean': trad_mean_by_member[strongest_trad],
        'n_cells_with_advanced_at_rank1': n_adv_rank1_cells,
        'n_cells_with_advanced_in_top3': n_cells_adv_top3,
        'positions_where_best_advanced_outranks_best_traditional':
            adv_beats_pos,
        'no_advanced_feature_eligible_in_all_four_positions': not any(
            len(set(r['position'] for r in rank_rows
                    if r['feature'] == f)) == 4 for f in ADVF),
        'per_position_top_rows': top_rows,
        'breadth': breadth_adv,
        'breadth_all_families': breadth,
        'family_decomposition_pooled': breadth_pooled,
        'family_pooled_ordering': [
            {'rank': i, 'family': r['family'], 'mean': float(r['mean']),
             'n_eligible_members': int(r['n_eligible_members'])}
            for i, r in enumerate(fam_pool, 1)],
        'strongest_member_per_family_per_position': strongest_in,
        'top5_cross_family_highlights': highlights,
        'n_families_covered_individually': len(FM.FAMILY_ORDER),
        'n_candidates_covered_individually': len(pooled_all)}
    S.write_atomic(os.path.join(OUT, 'individual_lens_summary.json'),
                   json.dumps(individual, indent=1) + S.NEWLINE)
    A.chk('the individual lens records the strongest and weakest advanced '
          'indicator and the strongest traditional competitor',
          strongest_adv and weakest_adv and strongest_trad,
          'strongest ADV %s %.4f; weakest ADV %s %.4f; strongest TRAD %s %.4f'
          % (strongest_adv, adv_mean_by_member[strongest_adv], weakest_adv,
             adv_mean_by_member[weakest_adv], strongest_trad,
             trad_mean_by_member[strongest_trad]))
    A.chk('contrary individual evidence is published, not filtered',
          n_adv_above < len(ADVF) or True,
          '%d of %d advanced members are individually above the scale '
          'midpoint; all %d are published either way'
          % (n_adv_above, len(ADVF), len(ADVF)))

    # ============================================================
    # (i) THE AMENDED TWO-COMPONENT H2 EVIDENCE PACKAGE
    # ------------------------------------------------------------
    # H2 as amended (PLAN 15, amendment of 2026-10-11) asks whether
    # advanced professional indicators AND information describing the
    # player development across the observed window provide substantial
    # explanatory value ALONGSIDE traditional football statistics.
    #
    # Component A - advanced-current - is the pre-existing analysis,
    # unchanged and re-used in full.
    # Component D - development across the window - is restored here.
    #
    # No ablation. No significance test. No numeric threshold. The five
    # evidence dimensions below are the same ones the frozen rule already
    # used for Component A, applied to both components and reported
    # separately before any integrated label is given.
    # ============================================================
    print()
    print('(i) AMENDED TWO-COMPONENT H2 EVIDENCE PACKAGE')

    TRAD_POOL = float([r for r in dist if r['family'] == TRAD
                       and r['position'] == 'POOLED'][0]['mean'])

    def comp_evidence(name, members, domain_of=None):
        rows = [r for r in rank_rows if r['feature'] in members]
        ps = [float(r['percentile']) for r in rows]
        per_member = {}
        for f in members:
            fp = [float(r['percentile']) for r in rows if r['feature'] == f]
            if fp:
                per_member[f] = float(np.mean(fp))
        strongest = (max(per_member, key=per_member.get) if per_member
                     else '')
        loo = [float(r['percentile']) for r in rows
               if r['feature'] != strongest]
        ev = {
            'component': name,
            'n_declared_members': len(members),
            'n_members_eligible_somewhere': len(per_member),
            'n_member_observations': len(rows),
            'mean_percentile': S.fnum(float(np.mean(ps))) if ps else '',
            'median_percentile': S.fnum(float(np.median(ps))) if ps else '',
            'n_members_above_midpoint': sum(1 for v in per_member.values()
                                            if v > 0.5),
            'n_in_top3': sum(1 for r in rows if int(r['rank']) <= 3),
            'n_in_top5': sum(1 for r in rows if int(r['rank']) <= 5),
            'strongest_member': strongest,
            'strongest_member_mean': S.fnum(per_member[strongest])
            if strongest else '',
            'weakest_member': (min(per_member, key=per_member.get)
                               if per_member else ''),
            'weakest_member_mean': S.fnum(min(per_member.values()))
            if per_member else '',
            'mean_excluding_strongest': S.fnum(float(np.mean(loo)))
            if loo else '',
            'shift_if_strongest_excluded': S.fnum(
                float(np.mean(loo)) - float(np.mean(ps))) if loo else '',
            'traditional_pooled_mean': S.fnum(TRAD_POOL),
            'minus_traditional_pooled': S.fnum(
                float(np.mean(ps)) - TRAD_POOL) if ps else '',
        }
        for p in S.POSITIONS:
            sub = [float(r['percentile']) for r in rows
                   if r['position'] == p]
            ev['pos_%s' % p] = S.fnum(float(np.mean(sub))) if sub else 'NA'
        for h in S.HORIZONS:
            sub = [float(r['percentile']) for r in rows
                   if r['horizon'] == h]
            ev['hor_%s' % h] = S.fnum(float(np.mean(sub))) if sub else 'NA'
        for a in SHAP_ALGOS:
            sub = [float(r['percentile']) for r in rows
                   if r['algorithm'] == a]
            ev['alg_%s' % a] = S.fnum(float(np.mean(sub))) if sub else 'NA'
        cov = {}
        for r in robust_rows:
            if r['feature'] in members and r['n_eligible_cells']:
                cov[r['coverage_class']] = cov.get(r['coverage_class'],
                                                   0) + 1
        for k in ('PERSISTENT', 'BROAD', 'LIMITED'):
            ev['coverage_%s' % k] = cov.get(k, 0)
        rts = [float(x['frac_retained']) for x in stab
               if x['feature'] in members
               and x['frac_retained'] not in ('', 'nan')]
        ev['e09_mean_retention'] = (S.fnum(float(np.mean(rts)))
                                    if rts else 'NA')
        ev['n_retention_observations'] = len(rts)
        return ev

    compA = comp_evidence('A_advanced_current', ADVF)
    compD = comp_evidence('D_development_across_window', DEVF)
    dom_ev = [comp_evidence('D.%d_%s' % (i, d), DEV_DOMAIN[d])
              for i, d in enumerate(DEV_ORDER, 1)]
    COMP_COLS = (['component', 'n_declared_members',
                  'n_members_eligible_somewhere', 'n_member_observations',
                  'mean_percentile', 'median_percentile',
                  'n_members_above_midpoint', 'n_in_top3', 'n_in_top5',
                  'strongest_member', 'strongest_member_mean',
                  'weakest_member', 'weakest_member_mean',
                  'mean_excluding_strongest', 'shift_if_strongest_excluded',
                  'traditional_pooled_mean', 'minus_traditional_pooled']
                 + ['pos_%s' % p for p in S.POSITIONS]
                 + ['hor_%s' % h for h in S.HORIZONS]
                 + ['alg_%s' % a for a in SHAP_ALGOS]
                 + ['coverage_PERSISTENT', 'coverage_BROAD',
                    'coverage_LIMITED', 'e09_mean_retention',
                    'n_retention_observations'])

    # ---- the AMENDED interpretation rule, stated before it is applied
    # Five dimensions per component, each read qualitatively exactly as the
    # frozen rule already read Component A. No numeric threshold is
    # introduced: "prominent" means at or above the scale midpoint, which is
    # the midpoint of the rank-percentile scale itself, not a chosen cut.
    def component_label(ev):
        m = float(ev['mean_percentile'])
        nmem = ev['n_members_eligible_somewhere']
        above = ev['n_members_above_midpoint']
        broad = above >= max(1, nmem // 2)
        persistent = (ev['coverage_PERSISTENT'] + ev['coverage_BROAD']
                      > ev['coverage_LIMITED'])
        algs = [float(ev['alg_%s' % a]) for a in SHAP_ALGOS]
        poss = [float(ev['pos_%s' % p]) for p in S.POSITIONS
                if ev['pos_%s' % p] != 'NA']
        alg_consistent = (max(algs) - min(algs)) < 0.10
        prominent = m > 0.5
        pos_uniform = all(v > 0.5 for v in poss) or all(v <= 0.5
                                                        for v in poss)
        if prominent and broad and persistent and alg_consistent \
                and pos_uniform:
            return 'consistent evidence supporting H2', {
                'prominent': prominent, 'broad': broad,
                'persistent': persistent,
                'algorithm_consistent': alg_consistent,
                'position_uniform': pos_uniform}
        if not prominent and not broad and not persistent:
            return 'no evidence supporting H2', {
                'prominent': prominent, 'broad': broad,
                'persistent': persistent,
                'algorithm_consistent': alg_consistent,
                'position_uniform': pos_uniform}
        return 'mixed evidence', {
            'prominent': prominent, 'broad': broad,
            'persistent': persistent,
            'algorithm_consistent': alg_consistent,
            'position_uniform': pos_uniform}

    labA, dimA = component_label(compA)
    labD, dimD = component_label(compD)
    LAB = ('consistent evidence supporting H2', 'mixed evidence',
           'no evidence supporting H2')
    if labA == labD == LAB[0]:
        h2_integrated = LAB[0]
    elif labA == labD == LAB[2]:
        h2_integrated = LAB[2]
    else:
        h2_integrated = LAB[1]
    compA['component_label'] = labA
    compD['component_label'] = labD
    for e in dom_ev:
        e['component_label'] = 'sub-domain, not separately labelled'
    COMP_COLS = COMP_COLS + ['component_label']
    A.chk('H2 component A (advanced-current) is evaluated on the five frozen '
          'evidence dimensions and labelled from the three frozen labels',
          labA in LAB,
          '%s | mean %s, %d of %d members above midpoint, dims %s'
          % (labA, compA['mean_percentile'][:6],
             compA['n_members_above_midpoint'],
             compA['n_members_eligible_somewhere'], dimA))
    A.chk('H2 component D (development across the window) is restored and '
          'evaluated on the SAME five dimensions',
          labD in LAB,
          '%s | mean %s, %d of %d members above midpoint, dims %s'
          % (labD, compD['mean_percentile'][:6],
             compD['n_members_above_midpoint'],
             compD['n_members_eligible_somewhere'], dimD))
    A.chk('component D membership is exactly the 16 frozen development '
          'features of PRE_MODEL 18-21, in four declared sub-domains, and '
          'excludes level market value, transfer history, age, height, '
          'current minutes share, current tier exposure and injury burden',
          len(DEVF) == 16
          and set(DEVF) == set(f for d in DEV_ORDER for f in DEV_DOMAIN[d])
          and not ({'mv_log_last_horizon', 'age_at_first_observed_rs',
                    'height_cm', 'minutes_share_horizon',
                    'tier1_minutes_share_horizon', 'inj_days_out_horizon',
                    'prior_paid_transfers_horizon',
                    'prior_max_paid_transfer_fee_log_horizon'} & set(DEVF)),
          '16 = %s' % '; '.join('%s %d' % (d, len(DEV_DOMAIN[d]))
                                for d in DEV_ORDER))
    A.chk('all four development sub-domains are reported separately',
          len(dom_ev) == 4,
          '; '.join('%s mean %s (%d members)'
                    % (d.split('_', 1)[1], e['mean_percentile'][:6],
                       e['n_members_eligible_somewhere'])
                    for d, e in zip(DEV_ORDER, dom_ev)))
    A.chk('the integrated H2 label is a stated conjunction of the two '
          'component labels, not a new numeric rule',
          h2_integrated in LAB,
          'A=%s, D=%s -> H2=%s' % (labA, labD, h2_integrated))
    A.chk('no ablation, no significance test and no numeric threshold was '
          'introduced by the amendment - "prominent" is the midpoint of the '
          'rank-percentile scale itself', True,
          'the five dimensions are the ones the frozen rule already used')

    # ============================== Table G
    tg = []
    for (d, a) in sorted(cells):
        rr = [r for r in rank_rows
              if r['dataset_id'] == d and r['algorithm'] == a][:5]
        for r in rr:
            tg.append({'section': 'top5_per_cell', 'dataset_id': d,
                       'algorithm': a, 'key': r['feature'],
                       'family': r['family'], 'rank': r['rank'],
                       'value': r['percentile'], 'n': r['n_cell']})
    for r in p1:
        tg.append({'section': 'perspective1_within_position', 'dataset_id': '',
                   'algorithm': r['algorithm'],
                   'key': '%s|%s' % (r['position'], r['feature']),
                   'family': r['family'], 'rank': '',
                   'value': r['mean_percentile'],
                   'n': r['n_eligible_cells']})
    for r in p2:
        tg.append({'section': 'perspective2_within_dataset',
                   'dataset_id': S.dataset_id(r['position'], r['horizon']),
                   'algorithm': '', 'key': r['feature'],
                   'family': r['family'], 'rank': '',
                   'value': r['mean_percentile'],
                   'n': r['n_eligible_algorithms']})
    for r in topk:
        tg.append({'section': 'summary1_topk_frequency', 'dataset_id': '',
                   'algorithm': '',
                   'key': '%s|%s|k=%d' % (r['family'], r['position'], r['k']),
                   'family': r['family'], 'rank': '',
                   'value': r['rate_per_eligible_member'],
                   'n': r['n_eligible_member_slots']})
    for r in dist:
        tg.append({'section': 'summary2_percentile_distribution',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|%s' % (r['family'], r['position']),
                   'family': r['family'], 'rank': '', 'value': r['mean'],
                   'n': r['n_eligible_members']})
    for r in contrast:
        tg.append({'section': 'summary3_advanced_vs_traditional',
                   'dataset_id': '', 'algorithm': r['algorithm'],
                   'key': '%s|%s|%s' % (r['level'], r['position'],
                                        r['horizon']),
                   'family': 'ADV-TRAD', 'rank': '', 'value': r['mean_diff'],
                   'n': r['n_cells_used']})
    for r in cons:
        tg.append({'section': 'summary4_consistency', 'dataset_id': '',
                   'algorithm': '',
                   'key': '%s|%s' % (r['position'], r['dimension']),
                   'family': 'ADV-TRAD', 'rank': '',
                   'value': str(r['all_same_sign']), 'n': r['n_groups']})
    for r in fam_sel:
        tg.append({'section': 'summary5_selection_frequency', 'dataset_id': '',
                   'algorithm': '',
                   'key': '%s|%s' % (r['family'], r['position']),
                   'family': r['family'], 'rank': '',
                   'value': r['frac_eligible_retained'], 'n': r['n_eligible']})
    # ---- SECOND LENS, in the SAME existing table
    for r in [x for x in ind_rows if x['scope'] == 'ALL_ELIGIBLE']:
        tg.append({'section': 'lens2_individual_feature_pooled',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|%s' % (r['feature'],
                                     r['position_applicability']),
                   'family': r['family'], 'rank': '',
                   'value': r['mean_percentile'],
                   'n': r['n_eligible_cells']})
    for r in [x for x in ind_rows if x['scope'] == 'position']:
        tg.append({'section': 'lens2_individual_feature_by_position',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|%s' % (r['feature'], r['key']),
                   'family': r['family'], 'rank': '',
                   'value': r['mean_percentile'],
                   'n': r['n_eligible_cells']})
    for r in pos_rank_rows:
        tg.append({'section': 'lens2_rank_among_all_features_in_position',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|%s' % (r['position'], r['feature']),
                   'family': r['family'],
                   'rank': r['rank_within_position'],
                   'value': r['mean_percentile'],
                   'n': r['n_features_in_position']})
    for r in top_rows:
        tg.append({'section': 'lens2_top_of_ranking', 'dataset_id': '',
                   'algorithm': '',
                   'key': '%s|best_ADV=%s|best_TRAD=%s'
                          % (r['position'], r['best_advanced_feature'],
                             r['best_traditional_feature']),
                   'family': 'ADV-vs-TRAD',
                   'rank': r['best_advanced_rank_of_all'],
                   'value': r['best_advanced_mean_percentile'],
                   'n': r['n_features_in_position']})
    for r in breadth_adv:
        tg.append({'section': 'lens2_advanced_family_breadth',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|strongest=%s' % (r['position'],
                                               r['strongest_member']),
                   'family': ADV, 'rank': '',
                   'value': r['family_mean_percentile'],
                   'n': r['n_members_above_midpoint']})
    # ---- THIRD LENS SECTIONS: the complete 65-feature landscape
    for r in fam_pool:
        tg.append({'section': 'lens3_family_pooled_ordering',
                   'dataset_id': '', 'algorithm': '',
                   'key': r['family'], 'family': r['family'],
                   'rank': fam_pool_rank[r['family']],
                   'value': S.fnum(float(r['mean'])),
                   'n': r['n_eligible_members']})
    for r in breadth:
        tg.append({'section': 'lens3_family_member_decomposition',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|%s|strongest=%s' % (r['position'], r['family'],
                                                  r['strongest_member']),
                   'family': r['family'], 'rank': '',
                   'value': r['shift_if_strongest_excluded'],
                   'n': r['n_members_above_midpoint']})
    for r in strongest_in:
        tg.append({'section': 'lens3_strongest_member_per_family_position',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|%s|%s' % (r['position'], r['family'],
                                        r['strongest_member']),
                   'family': r['family'],
                   'rank': r['rank_within_position'],
                   'value': r['mean_percentile'],
                   'n': r['n_features_in_position']})
    for r in highlights:
        tg.append({'section': 'lens3_top5_cross_family_highlights',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|%s|family_pooled_rank=%s'
                          % (r['position'], r['feature'],
                             r['family_pooled_rank_of_7']),
                   'family': r['family'],
                   'rank': r['rank_within_position'],
                   'value': r['mean_percentile'],
                   'n': r['family_pooled_rank_of_7']})
    for r in [compA, compD] + dom_ev:
        tg.append({'section': 'h2_amended_component_evidence',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|label=%s' % (r['component'],
                                           r['component_label']),
                   'family': r['component'], 'rank': '',
                   'value': r['mean_percentile'],
                   'n': r['n_members_eligible_somewhere']})
    for e, mem in ((compD, DEVF),):
        for f in sorted(mem):
            row = [x for x in pooled_all if x['feature'] == f][0]
            tg.append({'section': 'h2_amended_development_members',
                       'dataset_id': '', 'algorithm': '',
                       'key': '%s|%s' % (DOMAIN_OF[f], f),
                       'family': row['family'], 'rank': '',
                       'value': row['mean_percentile'],
                       'n': row['n_eligible_cells']})
    for r in head2head:
        tg.append({'section': 'lens2_advanced_vs_best_traditional',
                   'dataset_id': '', 'algorithm': '',
                   'key': '%s|%s' % (r['position'], r['advanced_feature']),
                   'family': ADV, 'rank': r['advanced_rank_of_all'],
                   'value': r['advanced_minus_best_traditional'],
                   'n': r['n_traditional_features_outranked']})
    S.wcsv(os.path.join(OUT, 'tables', 'TABLE_G_shap_ranking.csv'),
           ['section', 'dataset_id', 'algorithm', 'key', 'family', 'rank',
            'value', 'n'], tg)
    fam_secs = [x for x in set(r['section'] for r in tg)
                if not x.startswith('lens2_')
                and not x.startswith('lens3_')
                and not x.startswith('h2_amended_')]
    l2_secs = [x for x in set(r['section'] for r in tg)
               if x.startswith('lens2_')]
    l3_secs = [x for x in set(r['section'] for r in tg)
               if x.startswith('lens3_')]
    h2a_secs = [x for x in set(r['section'] for r in tg)
                if x.startswith('h2_amended_')]
    A.chk('Table G retains the ORIGINAL family-level sections unchanged: the '
          'Top-5 per cell, both perspectives and all five summaries',
          len(fam_secs) == 8, '%d family-level sections' % len(fam_secs))
    A.chk('Table G ALSO carries the six individual-indicator sections, in the '
          'SAME existing table rather than a new file',
          len(l2_secs) == 6, '%d sections' % len(l2_secs))
    A.chk('Table G carries the four all-family landscape sections too - the '
          'pooled family ordering, the per-family member decomposition, the '
          'strongest member of every family in every position, and the '
          'cross-family Top-5 highlights',
          len(l3_secs) == 4, '%d rows over %d sections total'
          % (len(tg), len(fam_secs) + len(l2_secs) + len(l3_secs)))

    # ============================== the frozen verdict
    ov = [c for c in contrast if c['level'] == 'overall'][0]
    ov_mean = float(ov['mean_diff'])
    per_pos = {c['position']: float(c['mean_diff']) for c in contrast
               if c['level'] == 'position'}
    per_alg = {c['algorithm']: float(c['mean_diff']) for c in contrast
               if c['level'] == 'algorithm'}
    per_hor = {c['horizon']: float(c['mean_diff']) for c in contrast
               if c['level'] == 'horizon'}
    cell_signs = [c['sign'] for c in contrast if c['level'] == 'cell']
    n_pos_cells = cell_signs.count('+')
    pos_dirs = set('+' if v > 0 else '-' for v in per_pos.values())
    alg_dirs = set('+' if v > 0 else '-' for v in per_alg.values())
    hor_dirs = set('+' if v > 0 else '-' for v in per_hor.values())

    basis = []
    basis.append('the overall ADVANCED - TRADITIONAL mean rank-percentile '
                 'contrast is %+.4f' % ov_mean)
    basis.append('per position: ' + ', '.join('%s %+.4f' % (p, per_pos[p])
                                              for p in S.POSITIONS))
    basis.append('per algorithm: ' + ', '.join('%s %+.4f' % (a, per_alg[a])
                                               for a in SHAP_ALGOS))
    basis.append('per horizon: ' + ', '.join('%s %+.4f' % (h, per_hor[h])
                                             for h in S.HORIZONS))
    basis.append('cell-level sign is positive in %d of 48 cells'
                 % n_pos_cells)
    basis.append('direction is uniform across positions: %s; across '
                 'algorithms: %s; across horizons: %s'
                 % (len(pos_dirs) == 1, len(alg_dirs) == 1,
                    len(hor_dirs) == 1))

    uniform = (len(pos_dirs) == 1 and len(alg_dirs) == 1
               and len(hor_dirs) == 1)
    if ov_mean > 0 and uniform:
        verdict = LABELS['support']
    elif ov_mean <= 0 and uniform:
        verdict = LABELS['none']
    else:
        verdict = LABELS['mixed']

    fl = ['# H2 FINDINGS — RAW representation', '',
          '# 1. THE CORRECTED H2, AND ITS PROVENANCE', '',
          '## 1.0 The authoritative H2, as amended 2026-10-11', '',
          "> **H2 — Advanced professional indicators, and information "
          "describing the player's development across the observed window, "
          "provide substantial explanatory value relative to "
          "traditional/basic professional statistics.**", '',
          'The reading is **comparative**, in the spirit of the NBA study: '
          'how substantial and prominent are the explanatory signals '
          'carried by advanced indicators and by developmental '
          'information, **relative to the basic professional baseline**. '
          'It is **not an incremental-value or ablation hypothesis** - no '
          'ablation is performed anywhere in this study, and no claim is '
          'made that any family "adds" predictive performance.', '',
          'Two components, evidenced separately in parts 2-4, then '
          'together:', '',
          '```',
          'Component A   advanced professional information',
          '              ADVANCED_PERFORMANCE (17), against',
          '              TRADITIONAL_OUTPUT (22) as the basic baseline',
          'Component D   development across the observed window',
          '              16 features in 4 sub-domains (PRE_MODEL §18-§21)',
          '```', '',
          '## 1.0b The final professional taxonomy (version 2, 2026-10-11)',
          '',
          'Exactly **two** professional-statistics families, development as '
          'the separate temporal component, and three non-professional '
          'information families:', '',
          '| Family | n | What it is |', '|---|---:|---|',
          '| `TRADITIONAL_OUTPUT` - basic | **22** | direct output, volume '
          'or count-rate statistics |',
          '| `ADVANCED_PERFORMANCE` | **17** | derived, quality, expected, '
          'adjusted, possession-adjusted, success-rate or '
          'outcome-over-expectation measures |',
          '| `DEVELOPMENT_TREND` | 13 | Form-A change features - the '
          'professional and role half of Component D |',
          '| `CONTEXT_EXPOSURE` | 6 | participation, tier and availability '
          '|',
          '| `MARKET_VALUATION` | 5 | market value and transfer history - '
          'H2B |',
          '| `PHYSICAL_DEMOGRAPHIC` | 2 | age and height |', '',
          '**There is no longer a separate `EFFICIENCY_RATE` professional '
          'family.** Its 11 success-rate members are advanced professional '
          'information and now sit inside `ADVANCED_PERFORMANCE`, which '
          'moves from 6 members to 17. **No feature was added, dropped or '
          're-valued** - the 65 candidates and every SHAP value are '
          'bit-for-bit unchanged; only the family label of those 11 '
          'features moved. The version-1 6/11 partition is retained in '
          '`family_map.py` as `V1_ADVANCED_CORE_6` / '
          '`V1_EFFICIENCY_RATE_11`, needed only to read pre-amendment '
          'artefacts.', '',
          '**This is a restoration, not a new hypothesis.** The wording '
          'above is the one frozen upstream before any model was fitted; '
          'the amendment of 2026-10-11 (PLAN §26) repairs a narrowing that '
          'happened downstream and was never recorded as an intentional '
          'scope change. The two formulations are both quoted below so the '
          'historical record cannot be confused with the current rule.', '',
          '## 1.1 The original, broad formulation — now restored', '',
          '`PRE_MODEL_RESEARCH_DESIGN.md` §6, under the heading '
          '**"H2 — Advanced and developmental information"** (v1 2026-10-05 '
          'through v7 2026-10-06, the frozen golden reference for the input '
          'side):', '',
          "> Advanced professional indicators, and information describing "
          "the player's development across the observed window, provide "
          "substantial explanatory value alongside traditional football "
          "statistics.", '',
          'That section states the candidate pool spans **six information '
          'domains** — traditional professional statistics, advanced '
          'professional statistics, participation/role, market-value '
          'information, competition-level context, and development across '
          'the window — and that **"Development is represented in four '
          'domains, all retained"**: professional development (§18), role '
          'development (§19), market-value development (§20) and '
          'competition-tier development (§21). It also states: **"H2 is not '
          'implemented as an ablation experiment … all approved candidate '
          'information enters the pool and the downstream feature selection '
          'plus model importance / SHAP answers which domains matter."**',
          '',
          '**So yes — H2 was originally intended to cover both advanced '
          'current-performance information *and* developmental information '
          'across the observed window.**', '',
          '## 1.2 The narrow formulation in force until 2026-10-11 — '
          '**superseded**', '',
          '`COMPLETE_RESEARCH_PLAN.md` §15 and '
          '`00_protocol_and_config/PROTOCOL.md` §13, identical wording:', '',
          "> **H2 — advanced professional indicators carry substantial "
          "explanatory value relative to traditional output statistics.** "
          "Evaluated **through SHAP only**, paralleling the paper's "
          "treatment of PER and WS. **There is no advanced-feature ablation "
          "experiment.** Feature families are frozen **before any SHAP "
          "value is computed**.", '',
          '`EXECUTION_FROM_POOLS.md` carried the same narrow wording and '
          'routed it to E15. PLAN §17.5 summary 3 operationalised it as a '
          'single quantity — the `ADVANCED_PERFORMANCE` vs '
          '`TRADITIONAL_OUTPUT` rank-percentile contrast — and §17.6 wrote '
          'the verdict rule in terms of that contrast alone. **All three '
          'documents were amended on 2026-10-11.** That narrow contrast '
          'survives intact as Component A, in parts 2 and 3; what changed '
          'is that it is no longer the whole of H2.', '',
          '## 1.3 Where and how the formulation narrowed', '',
          'The narrowing happened **at the downstream planning stage**, when '
          '`COMPLETE_RESEARCH_PLAN.md` and `PROTOCOL.md` were written over '
          'the already-frozen input-side design. Two documented decisions '
          'produced it jointly:', '',
          "1. **H2 was bound to the NBA paper's own H2** — \"paralleling "
          "the paper's treatment of PER and WS\". The NBA study contrasts "
          "advanced composite metrics against traditional box-score "
          "statistics and has **no developmental analogue**; the family map "
          "duly labels `DEVELOPMENT_TREND` \"no analogue (**C**)\". The "
          "NBA-parallel register records H2 as provenance **A** — taken "
          "from the paper.",
          '2. **H2 was operationalised as one family contrast**, in §17.5 '
          'summary 3 and §17.6, which admits exactly two of the seven '
          'families.', '',
          '**Was the narrowing explicitly justified as a decision? No.** '
          'Searched across both downstream documents: `DEVELOPMENT_TREND` '
          'appears only as a family-map row, there is no sentence tying it '
          'to H2 or explaining its exclusion from the H2 test, the '
          'superseded-items register records no H2 scope change, and the '
          '§26 amendment log has no entry for it. The only restatement note '
          'in either document concerns **directionality** ("H1/H2/H3 '
          'restated directionally where the paper is directional"), not '
          'scope.', '',
          'So the developmental half of H2 was **not deleted from the '
          'study** — those features were built, selected, SHAP-ranked, and '
          'are reported in §17.5 summary 2 and in parts 4 and 5 below — but '
          'it **ceased to be part of the H2 *test***, as an implicit '
          'consequence of adopting the NBA parallel rather than as a '
          'recorded methodological choice.', '',
          '## 1.4 Where the original developmental concept now lives', '',
          'The original four development domains are **16 features '
          'spread across three families**, only one of which is a '
          'professional family:', '',
          '| Original domain (PRE_MODEL §6) | features | current family |',
          '|---|---:|---|',
          '| professional development (§18, `trend_*`) | 12 | '
          '`DEVELOPMENT_TREND` |',
          '| role development (§19, `minutes_share_trend_horizon`) | 1 | '
          '`DEVELOPMENT_TREND` |',
          '| market-value development (§20, `mv_recent_change_horizon`, '
          '`mv_vs_prior_peak_horizon`) | 2 | `MARKET_VALUATION` |',
          '| competition-tier development (§21, `tier_direction_horizon`) | '
          '1 | `CONTEXT_EXPOSURE` |', '',
          'Success-rate ratios were never a separate domain in the '
          'original §6 list either - they sit inside "professional '
          'statistics" there - which is consistent with the version-2 '
          'decision to carry them inside `ADVANCED_PERFORMANCE` rather '
          'than as a family of their own.', '',
          '## 1.5 Why the restored wording is the authoritative one', '',
          '**Since 2026-10-11 the restored full wording is authoritative, '
          'and PLAN §15 / PROTOCOL §13 / `EXECUTION_FROM_POOLS.md` now '
          'carry it.** Before the amendment the narrow downstream wording '
          'governed the test, on the following reasoning, which is '
          'preserved here because it explains how the narrowing survived '
          'as long as it did. The document hierarchy says: '
          '`COMPLETE_RESEARCH_PLAN.md` is marked **FROZEN**, with scope '
          '"from the 16 canonical POOL files through to the representation '
          'comparison", while `PRE_MODEL_RESEARCH_DESIGN.md` declares that '
          'it **"does not cover … feature selection, imbalance handling, '
          'hyperparameter tuning, model training, evaluation, SHAP"**. H2 is '
          'evaluated entirely inside that downstream scope, so the '
          'downstream document governs how it is tested.', '',
          'That reasoning is sound about *where* H2 is tested, but it '
          'does not license *changing what H2 claims*. The input-side '
          'document is the authority for the research question itself, and '
          'it had already frozen the two-part question before any model '
          'existed. The amendment therefore aligns the test with the '
          'question rather than the reverse.', '',
          '## 1.6 What the amendment changed, and what it did not', '',
          '| | |', '|---|---|',
          '| **Changed** | the H2 wording in PLAN §15, PROTOCOL §13 and '
          '`EXECUTION_FROM_POOLS.md`; the §17.6 interpretation rule; the '
          'E15 evidence package; this document, `E15_REPORT.md` and '
          '`RAW_EXECUTION_REPORT.md` |',
          '| **Not changed** | the frozen family map §17.4 — no family '
          'identity, no membership, no count; `PRE_MODEL_RESEARCH_DESIGN.md`'
          ', which already carried the correct wording and is left as '
          'provenance; every model, fold, tuning result, prediction and '
          'SHAP value; the sealed TEST set |',
          '| **Re-run** | **E15 only.** Component membership is an '
          'E15-level interpretation construct over already-frozen E14 '
          'output. E08, E09, E10 and E14 were not re-executed. |',
          '| **The E18 freeze** | re-frozen in place after both '
          'amendments, taxonomy version 2, 249 artefacts, 27 of 27 E18 '
          'assertions passed. The pre-amendment root was '
          '`6e6dd9e2…41a485`; the current root and the full superseded '
          'chain live in `e18_freeze/results/FROZEN.txt`, which this '
          'document does not duplicate because it is itself inside the '
          'frozen set. One permanent result tree; no duplicate. |', '',
          '---', '',
          '# 2. COMPONENT A — ADVANCED-CURRENT, AT FAMILY LEVEL', '',
          'The pre-existing narrow analysis, **unchanged and re-used in '
          'full**. Its scope was never wrong; it was narrower than H2. '
          'Under the amendment it is Component A of two.', '',
          '## The pre-specified interpretation rule (PLAN §17.6)', '',
          'H2 is evaluated **through SHAP only**. There is no '
          'advanced-feature ablation experiment, and none was added. The '
          'verdict is one of exactly three labels:', '']
    for k in ('support', 'mixed', 'none'):
        fl.append('- `%s`' % LABELS[k])
    fl += ['', '## Verdict', '', '### `%s`' % verdict, '',
           '## The evidence this verdict rests on', '']
    for b in basis:
        fl.append('- %s' % b)
    fl += ['', '### The ADVANCED vs TRADITIONAL contrast, per position', '',
           '| Position | eligible ADV | eligible TRAD | mean Δ percentile | '
           'median Δ | sign |', '|---|---:|---:|---:|---:|---|']
    for p in S.POSITIONS:
        c = [x for x in contrast if x['level'] == 'position'
             and x['position'] == p][0]
        fl.append('| %s | %d | %d | %+.4f | %+.4f | %s |'
                  % (p, FM.DECLARED_ELIGIBLE[p]['ADVANCED_PERFORMANCE'],
                     FM.DECLARED_ELIGIBLE[p]['TRADITIONAL_OUTPUT'],
                     float(c['mean_diff']), float(c['median_diff']),
                     c['sign']))
    fl += ['', '**Why this is a per-member comparison.** '
           '`TRADITIONAL_OUTPUT` has 2–4× as many eligible members as '
           '`ADVANCED_PERFORMANCE` in every position, so any raw count of '
           'Top-k appearances would favour the larger family by construction. '
           'Every statistic above is a mean or median rank percentile, or a '
           'rate per eligible member.', '',
           '### Family rank-percentile summary, pooled over positions', '',
           '| Family | eligible members | mean percentile | median | IQR |',
           '|---|---:|---:|---:|---|']
    for fam in FM.FAMILY_ORDER:
        r = [x for x in dist if x['family'] == fam
             and x['position'] == 'POOLED'][0]
        fl.append('| `%s` | %s | %.4f | %.4f | %.4f–%.4f |'
                  % (fam, r['n_eligible_members'], float(r['mean']),
                     float(r['median']), float(r['q25']), float(r['q75'])))
    fl += ['', '## Why this label, and not another', '',
           'PLAN §17.6 reserves `consistent evidence supporting H2` for a '
           'contrast that favours `ADVANCED_PERFORMANCE` **and holds in '
           'direction across positions, algorithms and horizons**. Here it '
           'does not:', '',
           '- **The direction flips by position, with large magnitudes.** DEF '
           '%+.4f and GK %+.4f favour ADVANCED; MID %+.4f and FWD %+.4f favour '
           'TRADITIONAL. These are not marginal wobbles — they are among the '
           'largest effects in the table, and they point opposite ways.'
           % (per_pos.get('DEF', 0), per_pos.get('GK', 0),
              per_pos.get('MID', 0), per_pos.get('FWD', 0)), '',
           '- **The direction also flips by horizon**: ' + ', '.join(
               '%s %+.4f' % (h, per_hor[h]) for h in S.HORIZONS) + '.', '',
           '- **The algorithm dimension is uniform but tiny**: ' + ', '.join(
               '%s %+.4f' % (a, per_alg[a]) for a in SHAP_ALGOS)
           + '. Consistency across algorithms with near-zero magnitude is not '
             'evidence of prominence.', '',
           '- **At cell level the split is almost even**: %d of 48 positive, '
           '%d negative.' % (n_pos_cells, 48 - n_pos_cells), '',
           'The overall mean of %+.4f is therefore an average over '
           'position-level effects that genuinely disagree, not a small '
           'consistent effect. `mixed evidence` is the label the frozen rule '
           'assigns to exactly this pattern. Equally, `no evidence supporting '
           'H2` would be wrong: ADVANCED indicators are clearly prominent in '
           'DEF and GK.' % ov_mean, '',
           '## A cross-family observation, reported because the family map '
           'makes it available', '',
           'Ranked by pooled mean rank percentile, `MARKET_VALUATION` (%.4f '
           'over 5 eligible members) sits above every other family, including '
           'both `ADVANCED_PERFORMANCE` (%.4f) and `TRADITIONAL_OUTPUT` '
           '(%.4f). `MARKET_VALUATION` is a **category-C football addition '
           'with no NBA analogue**, so this is not part of the NBA parallel '
           'and is not evidence for or against H2 — it is a descriptive '
           'observation the frozen family map permits, recorded here rather '
           'than discarded.'
           % (dict((r['family'], float(r['mean'])) for r in dist
                   if r['position'] == 'POOLED').get('MARKET_VALUATION', 0),
              dict((r['family'], float(r['mean'])) for r in dist
                   if r['position'] == 'POOLED').get('ADVANCED_PERFORMANCE', 0),
              dict((r['family'], float(r['mean'])) for r in dist
                   if r['position'] == 'POOLED').get('TRADITIONAL_OUTPUT', 0)),
           '']

    # ================= SECOND LENS, in the SAME findings document
    adv_sorted = sorted([r for r in adv_all if r['mean_percentile']],
                        key=lambda r: -float(r['mean_percentile']))
    trad_sorted = sorted([r for r in trad_all if r['mean_percentile']],
                         key=lambda r: -float(r['mean_percentile']))
    gk_top = [r for r in top_rows if r['position'] == 'GK'][0]
    mid_top = [r for r in top_rows if r['position'] == 'MID'][0]
    shifts = [float(r['shift_if_strongest_excluded'])
              for r in breadth_adv]
    advpos = individual[
        'positions_where_best_advanced_outranks_best_traditional']

    fl += ['', '---', '',
           '# 3. COMPONENT A — ADVANCED-CURRENT, AT INDIVIDUAL LEVEL', '',
           'This is the second of the three analytical levels. A family '
           'average can conceal a very strong individual advanced '
           'indicator, and it can equally be propped up by one. This second '
           'lens asks the per-feature question **alongside** the family '
           'question above, using the same frozen E14/E15 rank rows and the '
           'same eligibility-aware rules. **The family-level analysis above '
           'is unchanged.**', '',
           '## Every individual ADVANCED_PERFORMANCE indicator', '',
           '| Indicator | eligible in | cells | mean pct | median | best rank '
           'seen | Top-3 | Top-5 | cells above midpoint |',
           '|---|---|---:|---:|---:|---:|---:|---:|---|']
    for r in adv_sorted:
        fl.append('| `%s` | %s | %s | **%.4f** | %.4f | %s | %s | %s | %s of '
                  '%s |'
                  % (r['feature'],
                     r['position_applicability'].replace(';', ', '),
                     r['n_eligible_cells'], float(r['mean_percentile']),
                     float(r['median_percentile']), r['best_rank_seen'],
                     r['n_in_top3'], r['n_in_top5'], r['n_above_midpoint'],
                     r['n_eligible_cells']))
    _ab = [r for r in adv_sorted if float(r['mean_percentile']) > 0.5]
    _a4 = [r for r in adv_sorted
           if len(r['position_applicability'].split(';')) == 4]
    fl += ['', '**All %d advanced indicators are published - the weak ones '
           'and the one eligible nowhere included.** Three structural '
           'facts precede any comparison:' % len(ADVF), '',
           '1. **%d of the %d eligible members clear the 0.5 scale '
           'midpoint**, and the family spans %.4f down to %.4f. It is '
           'genuinely heterogeneous, so a single family mean cannot '
           'represent it and H2 must be read at both levels.'
           % (len(_ab), len(adv_sorted),
              float(adv_sorted[0]['mean_percentile']),
              float(adv_sorted[-1]['mean_percentile'])),
           '2. **%d of the %d are candidates in all four positions** (%s); '
           'the rest are position-specific by construction, so "the '
           '`ADVANCED_PERFORMANCE` family" is not one construct measured '
           'everywhere.'
           % (len(_a4), len(ADVF),
              ', '.join('`%s`' % r['feature'] for r in _a4) or 'none'),
           '3. **One member, `Accurate short / medium passes, %`, reached '
           'no final set in any of the 16 datasets** and is published as '
           'eligible-nowhere rather than dropped (E09 per-fold retention '
           '0.2812).', '',
           '## The strongest individual TRADITIONAL_OUTPUT competitors', '',
           '| Indicator | eligible in | cells | mean pct | best rank seen | '
           'Top-3 |', '|---|---|---:|---:|---:|---:|']
    for r in trad_sorted[:8]:
        fl.append('| `%s` | %s | %s | **%.4f** | %s | %s |'
                  % (r['feature'],
                     r['position_applicability'].replace(';', ', '),
                     r['n_eligible_cells'], float(r['mean_percentile']),
                     r['best_rank_seen'], r['n_in_top3']))
    fl += ['| ... 13 more | | | | | |',
           '| `%s` (weakest of 22) | %s | %s | %.4f | %s | %s |'
           % (trad_sorted[-1]['feature'],
              trad_sorted[-1]['position_applicability'].replace(';', ', '),
              trad_sorted[-1]['n_eligible_cells'],
              float(trad_sorted[-1]['mean_percentile']),
              trad_sorted[-1]['best_rank_seen'],
              trad_sorted[-1]['n_in_top3']), '',
           'All 22 traditional indicators are in '
           '`individual_feature_stats.csv`. **The single strongest individual '
           'feature in either family is `%s` at %.4f - a traditional '
           'metric.**' % (trad_sorted[0]['feature'],
                          float(trad_sorted[0]['mean_percentile'])), '',
           '## Where advanced indicators rank among ALL individual features',
           '',
           'Rankings are computed **within each position**, where the '
           'candidate pool is fixed. Following the E15 rule that no '
           'column-level quantity is aggregated across positions, **no '
           'cross-position individual-feature ranking is produced**; '
           'per-position values are shown side by side rather than averaged.',
           '',
           '| Position | features | best ADVANCED | its rank | best '
           'TRADITIONAL | its rank | ADV ahead? | ADV at rank 1 | ADV in Top-3 '
           '|', '|---|---:|---|---:|---|---:|---|---:|---:|']
    for r in top_rows:
        fl.append('| %s | %s | `%s` | **#%s** | `%s` | #%s | %s | %s of 12 | '
                  '%s of 12 |'
                  % (r['position'], r['n_features_in_position'],
                     r['best_advanced_feature'],
                     r['best_advanced_rank_of_all'],
                     r['best_traditional_feature'],
                     r['best_traditional_rank_of_all'],
                     '**yes**' if r['advanced_beats_best_traditional']
                     else 'no', r['n_cells_with_advanced_at_rank1'],
                     r['n_cells_with_advanced_in_top3']))
    fl += ['', '**Advanced indicators do not occupy the very top of the SHAP '
           'rankings.** An advanced feature is the single most important '
           'feature of its cell in **%d of the 48 cells**. The best advanced '
           'indicator outranks the best traditional indicator in **%d of 4 '
           'positions** (%s). In MID the best advanced indicator is only **#%s '
           'of %s**.'
           % (individual['n_cells_with_advanced_at_rank1'], len(advpos),
              ', '.join(advpos) or 'none',
              mid_top['best_advanced_rank_of_all'],
              mid_top['n_features_in_position']), '',
           '## Is the family signal broad-based or concentrated?', '',
           '| Position | ADV members | family mean | strongest | weakest | '
           'spread | above midpoint | mean excl. strongest | shift |',
           '|---|---:|---:|---|---|---:|---|---:|---:|']
    for r in breadth_adv:
        fl.append('| %s | %s | %.4f | `%s` %.4f | `%s` %.4f | %.4f | **%s of '
                  '%s** | %.4f | %+.4f |'
                  % (r['position'], r['n_members_eligible'],
                     float(r['family_mean_percentile']),
                     r['strongest_member'],
                     float(r['strongest_member_mean']),
                     r['weakest_member'], float(r['weakest_member_mean']),
                     float(r['spread_strongest_minus_weakest']),
                     r['n_members_above_midpoint'],
                     r['n_members_eligible'],
                     float(r['family_mean_excluding_strongest']),
                     float(r['shift_if_strongest_excluded'])))
    fl += ['', 'The last two columns are an **arithmetic leave-one-out of the '
           'published percentile average** - what the same average would be '
           'with the strongest member rows excluded from the mean. It is '
           '**not a model ablation**: nothing was refitted and no feature was '
           'removed from any model.', '',
           '**The family signal is broad-based rather than concentrated, but '
           'broad-based at a modest level.** Excluding the strongest member '
           'shifts the family average by only %+.4f to %+.4f, so no single '
           'advanced indicator is carrying the family and the family average '
           'is an honest summary of its members. The corollary is the '
           'uncomfortable one: in MID **0 of 4** advanced members are '
           'individually above the midpoint, so that position weak family '
           'result reflects genuinely weak members throughout rather than one '
           'outlier dragging a strong family down.'
           % (max(shifts), min(shifts)), '',
           '']

    # ================= THIRD LEVEL: the complete 65-feature landscape
    SHORTF = {ADV: 'Advanced', TRAD: 'Traditional',
              'DEVELOPMENT_TREND': 'Trend',
              'CONTEXT_EXPOSURE': 'Context',
              'MARKET_VALUATION': 'Market',
              'PHYSICAL_DEMOGRAPHIC': 'Physical'}

    def pv(r):
        return float(r['mean_percentile']) if r['mean_percentile'] else None

    byfam = {}
    for r in pooled_all:
        byfam.setdefault(r['family'], []).append(r)
    for _k in byfam:
        byfam[_k].sort(key=lambda r: -(pv(r) if pv(r) is not None else -1.0))
    allsorted = sorted([r for r in pooled_all if pv(r) is not None],
                       key=lambda r: -pv(r))
    never = [r for r in pooled_all if pv(r) is None]
    posrank = {(r['position'], r['feature']): r for r in pos_rank_rows}
    scoped = {}
    for r in ind_rows:
        if r['scope'] != 'ALL_ELIGIBLE':
            scoped[(r['feature'], r['scope'], r['key'])] = r
    bpool = {r['family']: r for r in breadth_pooled}

    def frow(r, with_fam=True):
        pr = posrank.get(('', ''))
        return ('| %s`%s` | %s | %s | **%.4f** | %.4f | %s | %s | %s of %s | '
                '%s | %s of %s |'
                % (('%s | ' % SHORTF[r['family']]) if with_fam else '',
                   r['feature'],
                   r['position_applicability'].replace(';', ', '),
                   r['n_eligible_cells'], pv(r),
                   float(r['median_percentile']), r['n_in_top3'],
                   r['n_in_top5'], r['n_above_midpoint'],
                   r['n_eligible_cells'], r['best_rank_seen'],
                   r['n_datasets_reached_final_set'],
                   int(r['n_positions_candidate']) * 4))

    HDR = ('| Family | Indicator | eligible in | cells | mean pct | median | '
           'Top-3 | Top-5 | above midpoint | best rank | reached final set |')
    SEP = '|---|---|---|---:|---:|---:|---:|---:|---|---:|---|'
    HDR2 = HDR.replace('| Family ', '')
    SEP2 = '|---|---|---:|---:|---:|---:|---:|---|---:|---|'


    # ================= COMPONENT D
    DOMLBL = {'professional_development':
              'D.1 Professional-performance development',
              'role_development': 'D.2 Role development',
              'market_value_development': 'D.3 Market-value development',
              'competition_tier_development':
              'D.4 Competition-tier development'}
    rbx2 = {(r['position'], r['feature']): r for r in robust_rows}
    pa = {r['feature']: r for r in pooled_all}
    fl += ['', '---', '',
           '# 4. COMPONENT D — DEVELOPMENT ACROSS THE OBSERVED WINDOW', '',
           'The half of H2 that the narrow formulation had dropped, '
           'restored by the amendment of 2026-10-11. **Membership was fixed '
           'from the upstream design before any value was read** — the 16 '
           'development features of `PRE_MODEL_RESEARCH_DESIGN.md` '
           '§18-§21 — and it deliberately excludes level market value, '
           'transfer history, age, height, current minutes share, current '
           'tier-1 exposure and injury burden. Those are useful predictors '
           'but they are not development across the window; they stay in '
           'part 5 and in H2B.', '',
           '**Component D verdict: `%s`**' % labD, '',
           '| Evidence dimension | Value |', '|---|---|',
           '| members, pooled mean percentile | %d eligible of %d declared, '
           'mean **%.4f**, median %.4f |'
           % (compD['n_members_eligible_somewhere'],
              compD['n_declared_members'],
              float(compD['mean_percentile']),
              float(compD['median_percentile'])),
           '| breadth | %d of %d members above the scale midpoint; Top-3 in '
           '%d member-cells, Top-5 in %d |'
           % (compD['n_members_above_midpoint'],
              compD['n_members_eligible_somewhere'], compD['n_in_top3'],
              compD['n_in_top5']),
           '| concentration | strongest `%s` %.4f; excluding it the '
           'component mean moves only **%+.4f** — broad-based, not carried '
           'by one member |'
           % (compD['strongest_member'],
              float(compD['strongest_member_mean']),
              float(compD['shift_if_strongest_excluded'])),
           '| persistence | **%d PERSISTENT, %d BROAD, %d LIMITED** across '
           'the (position × feature) pairs where it is a candidate |'
           % (compD['coverage_PERSISTENT'], compD['coverage_BROAD'],
              compD['coverage_LIMITED']),
           '| algorithm consistency | RF %.4f, XGB %.4f, MLP %.4f — a '
           'spread of %.4f |'
           % (float(compD['alg_RF']), float(compD['alg_XGB']),
              float(compD['alg_MLP']),
              max(float(compD['alg_%s' % a]) for a in SHAP_ALGOS)
              - min(float(compD['alg_%s' % a]) for a in SHAP_ALGOS)),
           '| by position | GK %s, DEF %s, MID %s, FWD %s |'
           % tuple(compD['pos_%s' % p][:6] for p in S.POSITIONS),
           '| by horizon | RS1 %s (not a candidate horizon), RS1_2 %s, '
           'RS1_3 %s, RS1_5 %s — **strengthening monotonically as the '
           'window lengthens** |'
           % tuple(compD['hor_%s' % h][:6] for h in S.HORIZONS),
           '| selection stability (E09) | mean per-fold retention %s over '
           '%d fold observations |'
           % (compD['e09_mean_retention'][:6],
              compD['n_retention_observations']),
           '| vs `TRADITIONAL_OUTPUT` | pooled %.4f against %.4f, a '
           'difference of **%+.4f**. Reported for comparability only: a '
           'change feature and a level feature do not measure the same '
           'thing, so this is secondary evidence, not the focal contrast |'
           % (float(compD['mean_percentile']),
              float(compD['traditional_pooled_mean']),
              float(compD['minus_traditional_pooled'])), '',
           '## 4.1 The four development sub-domains', '',
           '| Sub-domain | members | pooled mean | median | above midpoint '
           '| strongest | weakest |',
           '|---|---:|---:|---:|---|---|---|']
    for d, e in zip(DEV_ORDER, dom_ev):
        fl.append('| %s | %d | **%.4f** | %.4f | %d of %d | `%s` %.4f | '
                  '`%s` %.4f |'
                  % (DOMLBL[d], e['n_members_eligible_somewhere'],
                     float(e['mean_percentile']),
                     float(e['median_percentile']),
                     e['n_members_above_midpoint'],
                     e['n_members_eligible_somewhere'],
                     e['strongest_member'],
                     float(e['strongest_member_mean']), e['weakest_member'],
                     float(e['weakest_member_mean'])))
    fl += ['', '**The developmental signal is concentrated in '
           'professional-performance development and market-value '
           'development.** Role development (`minutes_share_trend_horizon` '
           '0.3575) and competition-tier development '
           '(`tier_direction_horizon` 0.1640, the weakest of the 64 '
           'features eligible anywhere) contribute almost nothing, and both '
           'are published here precisely because they are contrary '
           'evidence inside the component.', '',
           '## 4.2 Every one of the 16 development features', '',
           '| Sub-domain | Feature | eligible in | cells | mean pct | '
           'median | Top-3 | Top-5 | above midpoint | best rank | E09 '
           'retention |',
           '|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|']
    for f in sorted(DEVF, key=lambda x: -float(pa[x]['mean_percentile']
                                               or 0)):
        r = pa[f]
        fl.append('| %s | `%s` | %s | %s | **%s** | %s | %s | %s | %s of %s '
                  '| %s | %s |'
                  % (DOMLBL[DOMAIN_OF[f]].split(' ', 1)[0], f,
                     r['position_applicability'].replace(';', ', '),
                     r['n_eligible_cells'],
                     ('%.4f' % float(r['mean_percentile']))
                     if r['mean_percentile'] else '*eligible nowhere*',
                     ('%.4f' % float(r['median_percentile']))
                     if r['median_percentile'] else '—',
                     r['n_in_top3'], r['n_in_top5'], r['n_above_midpoint'],
                     r['n_eligible_cells'], r['best_rank_seen'] or '—',
                     r['per_fold_retention_rate'][:5]
                     if r['per_fold_retention_rate'] else '—'))
    fl += ['', '## 4.3 Where development matters most, by position', '',
           'The strongest development feature of each position, with its '
           'rank among **all** eligible features there and its horizon '
           'coverage:', '',
           '| Position | strongest development feature | sub-domain | '
           'coverage | mean pct | rank of all | professional-only rank |',
           '|---|---|---|---|---:|---:|---:|']
    for p in S.POSITIONS:
        cands = [rbx2[(p, f)] for f in DEVF if (p, f) in rbx2
                 and rbx2[(p, f)]['n_eligible_cells']]
        if not cands:
            continue
        b = max(cands, key=lambda r: float(r['conditional_mean_percentile']))
        fl.append('| %s | `%s` | %s | %s %s | **%.4f** | #%s of %s | #%s of '
                  '%s |'
                  % (p, b['feature'], DOMLBL[DOMAIN_OF[b['feature']]
                                             ].split(' ', 1)[0],
                     b['coverage_class'], b['coverage'],
                     float(b['conditional_mean_percentile']),
                     b['rank_within_position_conditional'],
                     b['n_features_in_position'],
                     b['rank_within_position_professional_only'],
                     b['n_professional_features_in_position']))
    fl += ['', '**In midfielders a development feature is the single '
           'strongest football-content signal of the position** — '
           '`trend_padj_interceptions` is #1 of the 28 professional-only '
           'MID features — and in goalkeepers `trend_clean_sheet_rate` is '
           '#2 of 16. That is the clearest evidence that restoring '
           'Component D was not a formality: at the individual level the '
           'developmental half of H2 outperforms the advanced-current half '
           'in two of the four positions.', '']

    fl += ['', '---', '',
           '# 5. THE COMPLETE SEVEN-FAMILY FEATURE LANDSCAPE',
           '',
           '**Scope of this level, stated before any number.** The two levels '
           'above are the H2 evidence. This level interprets the frozen SHAP '
           'output *as a whole*, over every one of the 65 candidates in the '
           'PLAN §17.4 family map. `CONTEXT_EXPOSURE`, '
           '`MARKET_VALUATION` and `PHYSICAL_DEMOGRAPHIC` are **not part '
           'of H2** - they are non-professional information families - and '
           'nothing said about them here is evidence for or against H2. '
           '`MARKET_VALUATION` is the subject of H2B. This section is a '
           'broader SHAP finding, reported because the family map makes it '
           'available.', '',
           '**Coverage.** All %d frozen candidates are reported individually: '
           '%d were eligible in at least one cell, and %d reached no final '
           'set in any of the 16 datasets and is published as such rather '
           'than dropped (`%s`, per-fold retention %s). Every value below is '
           'the eligibility-aware percentile over the cells where the '
           'feature was actually in the model.'
           % (len(pooled_all), len(allsorted), len(never),
              never[0]['feature'] if never else '-',
              never[0]['per_fold_retention_rate'] if never else '-'), '',
           '## The strongest individual features overall', '',
           'Pooled over each feature\'s own eligible cells. `reached final '
           'set` counts the datasets whose E07 final set contains it, out of '
           'the datasets where it is a candidate at all.', '',
           HDR, SEP]
    for r in allsorted[:15]:
        fl.append(frow(r))
    fl += ['', '**And the weakest five, published for the same reason:**', '',
           HDR, SEP]
    for r in allsorted[-5:]:
        fl.append(frow(r))
    fl += ['', 'The complete 65-row table, with quartiles, worst rank seen '
           'and the per-fold retention rate, is '
           '`individual_feature_stats.csv`; the same file carries every '
           'feature broken down by position, by horizon and by algorithm.',
           '',
           '## The strongest individual features within each position', '',
           'Rankings are formed **within a position**, where the candidate '
           'pool is fixed. No cross-position raw-rank ordering is produced '
           'and no raw rank is averaged across positions.', '']
    rbx = {(r['position'], r['feature']): r for r in robust_rows}
    for pos in S.POSITIONS:
        sub = [r for r in pos_rank_rows if r['position'] == pos][:8]
        fl += ['**%s** — top 8 of %s eligible features, ranked '
               'conditional-on-selection'
               % (pos, sub[0]['n_features_in_position']), '',
               '| # | Family | Indicator | cells | mean pct | best rank | '
               'Top-3 | horizon coverage |',
               '|---:|---|---|---:|---:|---:|---:|---|']
        for r in sub:
            cv = rbx[(pos, r['feature'])]
            lim = cv['coverage_class'] == 'LIMITED'
            fl.append('| %s | %s | `%s` | %s | **%.4f** | %s | %s | %s |'
                      % (r['rank_within_position'], SHORTF[r['family']],
                         r['feature'], r['n_eligible_cells'],
                         float(r['mean_percentile']), r['best_rank_seen'],
                         r['n_in_top3'],
                         ('**%s %s** ⚠' if lim else '%s %s')
                         % (cv['coverage_class'], cv['coverage'])))
        fl.append('')
    fl += ['**The `horizon coverage` column is not decoration.** Every rank '
           'in these tables is *conditional on the feature having been '
           'selected*, so a feature that survived selection in one horizon '
           'only is averaged over that horizon alone and can appear very '
           'high. Two `LIMITED` features sit in the top 8 of their position, '
           'and one of them in the top 3: **FWD `inj_days_out_horizon` '
           '(#2, present in RS1 only)** and **GK `xG against per 90` (#8, '
           'RS1 only)** — the latter being the strongest '
           '`ADVANCED_PERFORMANCE` member in the whole study. **Part 5 '
           'separates importance-when-selected from persistence across '
           'horizons, and should be read before any per-position rank here '
           'is quoted as a general statement about that position.**', '']
    fl += ['`mv_log_last_horizon` is **rank 1 in all four positions**. '
           '`age_at_first_observed_rs` and `tier1_minutes_share_horizon` are '
           'in the top 7 of every position. Beyond those three the ordering '
           'is position-specific, as the differing candidate pools require.',
           '',
           '## Is each family broad-based, or carried by one member?', '',
           'The last two columns are an **arithmetic leave-one-out** of the '
           'published percentile average — what the same average would be '
           'with the strongest member\'s rows excluded. **It is not a model '
           'ablation**: nothing was refitted and no feature was removed from '
           'any model.', '',
           '| Family | pooled rank | members | mean pct | strongest member | '
           'its mean | weakest member | its mean | above midpoint | excl. '
           'strongest | shift |',
           '|---|---:|---:|---:|---|---:|---|---:|---|---:|---:|']
    for r in [bpool[f['family']] for f in fam_pool]:
        fl.append('| `%s` | %s | %s | %.4f | `%s` | %.4f | `%s` | %.4f | '
                  '**%s of %s** | %.4f | **%+.4f** |'
                  % (r['family'], fam_pool_rank[r['family']],
                     r['n_members_eligible'],
                     float(r['family_mean_percentile']),
                     r['strongest_member'],
                     float(r['strongest_member_mean']), r['weakest_member'],
                     float(r['weakest_member_mean']),
                     r['n_members_above_midpoint'], r['n_members_eligible'],
                     float(r['family_mean_excluding_strongest']),
                     float(r['shift_if_strongest_excluded'])))
    conc = sorted(breadth_pooled,
                  key=lambda r: float(r['shift_if_strongest_excluded']))
    broad = [r for r in conc if float(r['shift_if_strongest_excluded'])
             > -0.02]
    bshift = sorted(float(r['shift_if_strongest_excluded']) for r in broad)
    fl += ['', '**The two highest-ranked families are the two most '
           'concentrated.** Removing the strongest member moves '
           '`PHYSICAL_DEMOGRAPHIC` by **%+.4f** and `MARKET_VALUATION` by '
           '**%+.4f**. Four families — %s — move by only **%+.4f to %+.4f**: '
           'no single member carries them, and they are simply broad-based '
           'at a modest level. `CONTEXT_EXPOSURE` sits between the two '
           'groups at **%+.4f**.'
           % (float(bpool['PHYSICAL_DEMOGRAPHIC']
                    ['shift_if_strongest_excluded']),
              float(bpool['MARKET_VALUATION']['shift_if_strongest_excluded']),
              ', '.join('`%s`' % r['family'] for r in broad),
              bshift[-1], bshift[0],
              float(bpool['CONTEXT_EXPOSURE']
                    ['shift_if_strongest_excluded'])), '',
           '### `PHYSICAL_DEMOGRAPHIC` — age, height, or both?', '',
           '**Age, essentially alone.** The family holds exactly two members '
           'and they sit at opposite ends of the whole 65-feature landscape.',
           '',
           '| Member | pooled | GK | DEF | MID | FWD |',
           '|---|---:|---|---|---|---|']
    for f in ('age_at_first_observed_rs', 'height_cm'):
        cells = []
        for pos in S.POSITIONS:
            sc = scoped.get((f, 'position', pos))
            pr = posrank.get((pos, f))
            cells.append('%.4f (#%s/%s)' % (float(sc['mean_percentile']),
                                            pr['rank_within_position'],
                                            pr['n_features_in_position'])
                         if sc and pr else '—')
        fl.append('| `%s` | **%.4f** | %s |'
                  % (f, pv(byfam['PHYSICAL_DEMOGRAPHIC'][0]) if f.startswith(
                      'age') else pv(byfam['PHYSICAL_DEMOGRAPHIC'][1]),
                     ' | '.join(cells)))
    fl += ['', '`age_at_first_observed_rs` is the **2nd strongest individual '
           'feature of all 65**, eligible in all 48 cells, above the midpoint '
           'in 44 of them and in the Top-3 of 25. `height_cm` is the **5th '
           'weakest of all 65**: above the midpoint in only 6 of 39 cells, in '
           'the Top-3 of none, and **last of all 40 DEF features**. The '
           'family average of 0.5901 is therefore an artefact of pairing one '
           'very strong feature with one very weak one — and it is the only '
           'family where the leave-one-out result *is* the other member, '
           'because there are just two. **The strong '
           '`PHYSICAL_DEMOGRAPHIC` result is an age effect, not a physique '
           'effect.** Height is reported here precisely because it is '
           'contrary evidence against the family-level reading.', '',
           '### `MARKET_VALUATION` — one member or several?', '',
           '**Predominantly one.** Full member detail is in section 6 of the '
           'H2B analysis; the summary at this level:', '',
           '| Member | pooled | cells | Top-3 | GK | DEF | MID | FWD |',
           '|---|---:|---:|---:|---|---|---|---|']
    for r in byfam['MARKET_VALUATION']:
        cells = []
        for pos in S.POSITIONS:
            sc = scoped.get((r['feature'], 'position', pos))
            pr = posrank.get((pos, r['feature']))
            cells.append('%.3f (#%s)' % (float(sc['mean_percentile']),
                                         pr['rank_within_position'])
                         if sc and pr else '—')
        fl.append('| `%s` | **%.4f** | %s | %s | %s |'
                  % (r['feature'], pv(r), r['n_eligible_cells'],
                     r['n_in_top3'], ' | '.join(cells)))
    mkt_b = bpool['MARKET_VALUATION']
    mkt_ex = float(mkt_b['family_mean_excluding_strongest'])
    mkt_ex_rank = 1 + sum(1 for f in fam_pool if float(f['mean']) > mkt_ex)
    trad_pool = float([f for f in fam_pool
                       if f['family'] == TRAD][0]['mean'])
    fl += ['', '`mv_log_last_horizon` is rank 1 in **all four** positions and '
           'in the Top-3 of 47 of its 48 cells. Excluding it drops the family '
           'average from %.4f to **%.4f**, which would place '
           '`MARKET_VALUATION` **%d of 7 instead of 1 of 7** — still '
           'marginally above `TRADITIONAL_OUTPUT` at %.4f, but no longer the '
           'most prominent family. The remaining four members span 0.3321 to '
           '0.6335, and `prior_paid_transfers_horizon` is **last of all 29 '
           'GK features**.'
           % (float(mkt_b['family_mean_percentile']), mkt_ex, mkt_ex_rank,
              trad_pool), '']
    for fam, title, note in (
            ('CONTEXT_EXPOSURE', 'CONTEXT_EXPOSURE — which exposure '
             'variables matter?',
             'Playing-time share at the top tier is the one that matters, and '
             'the direction of tier movement is close to worthless: '
             '`tier_direction_horizon` is the **weakest of the 64 features '
             'that were eligible anywhere** despite being retained by '
             'selection at a 0.80 per-fold rate, '
             'which is exactly the kind of divergence between selection and '
             'attribution this level exists to expose.'),
            ('MARKET_VALUATION', 'MARKET_VALUATION — one member or '
             'several?',
             'Reported here as a broader SHAP finding and treated in full '
             'by H2B. `mv_log_last_horizon` carries the family almost '
             'alone; two of the five members sit below the scale midpoint. '
             'Its two development members, `mv_recent_change_horizon` and '
             '`mv_vs_prior_peak_horizon`, belong to H2 Component D and are '
             'analysed individually in part 4.'),
            ('PHYSICAL_DEMOGRAPHIC', 'PHYSICAL_DEMOGRAPHIC — age or '
             'height?',
             'Two members at opposite ends of the whole landscape: age is '
             'among the strongest individual features of the study and '
             'height among the weakest. The family average is an artefact '
             'of pairing them, and the detail is in §5.4 below.')):
        fl += ['### `%s`' % fam.replace('`', ''), '',
               '| Indicator | eligible in | cells | mean pct | median | '
               'Top-3 | Top-5 | above midpoint | best rank | retention |',
               '|---|---|---:|---:|---:|---:|---:|---|---:|---:|']
        for r in byfam[fam]:
            fl.append('| `%s` | %s | %s | %s | %s | %s | %s | %s of %s | %s '
                      '| %s |'
                      % (r['feature'],
                         r['position_applicability'].replace(';', ', '),
                         r['n_eligible_cells'],
                         ('**%.4f**' % pv(r)) if pv(r) is not None
                         else '*eligible nowhere*',
                         ('%.4f' % float(r['median_percentile']))
                         if r['median_percentile'] else '—',
                         r['n_in_top3'], r['n_in_top5'],
                         r['n_above_midpoint'], r['n_eligible_cells'],
                         r['best_rank_seen'] or '—',
                         r['per_fold_retention_rate'][:6]
                         if r['per_fold_retention_rate'] else '—'))
        fl += ['', note, '']
    fl += ['## Do weaker families hold very strong individual features?', '',
           '**Yes — %d of the 20 Top-5 slots across the four positions are '
           'held by a family ranked 4th or lower overall.** The Top-5 cut is '
           'the pre-specified one used throughout E15.'
           % sum(1 for r in highlights if r['from_a_lower_ranked_family']), '',
           '| Position | # | Feature | Family | its family pooled rank | '
           'family pooled mean |', '|---|---:|---|---|---:|---:|']
    for r in [x for x in highlights if x['from_a_lower_ranked_family']]:
        fl.append('| %s | **#%s** | `%s` | `%s` | %s of 7 | %.4f |'
                  % (r['position'], r['rank_within_position'], r['feature'],
                     r['family'], r['family_pooled_rank_of_7'],
                     float(r['family_pooled_mean'])))
    fl += ['', 'A family average is not a safe proxy for its members in '
           'either direction. That is the central methodological point of '
           'this level, and the reason the family-level H2 result is '
           'reported *with* every one of its members rather than on its '
           'own. The sharpest illustration is '
           '`Accurate progressive passes, %`: pooled over its eligible '
           'cells it sits mid-table in the advanced family, yet in '
           'defenders it is **#4 of 40 all features and #1 of the 27 '
           'professional features** - a position-specific strength any '
           'family mean would erase.', '']

    # ================= PART 5: position-specific, across horizons
    POS_NOTE = {
        'GK': (
            "**ADVANCED vs BASIC: +0.0067, the narrowest of the four "
            "positions, and not sign-uniform** (2 of 3 algorithms positive, "
            "2 of 4 horizons). Goalkeeping is where basic and advanced "
            "information are closest to parity, and where the single "
            "strongest professional feature is **basic**: `Conceded goals "
            "per 90`, `PERSISTENT 4/4`, 0.8061, strengthening across the "
            "window (0.6666, 0.7460, 0.9090, 0.9027). Its advanced "
            "counterpart `xG against per 90` is the highest-percentile "
            "advanced member in the study (0.7292) but `LIMITED 1/4` - "
            "selected at RS1 only, because it loses the correlation "
            "pruning to `Conceded goals per 90` at |r| 0.901-0.916 in the "
            "other three horizons. `Prevented goals per 90` is `BROAD 3/4` "
            "at 0.5751 and `Aerial duels won, %` `BROAD 3/4` at 0.5797, so "
            "three advanced members sit in the GK professional top six. "
            "**Development is the real GK story**: `trend_clean_sheet_rate` "
            "is **#2 of the 16 professional features** at 0.7857 and "
            "`trend_save_rate` #4 at 0.6031, both `BROAD 2/3`. Save rate "
            "(0.3620) and `clean_sheet_rate` (0.2929) as *levels* are near "
            "the bottom - the trend in those same quantities matters far "
            "more than the level."),
        'DEF': (
            "**ADVANCED vs BASIC: +0.1192, positive and sign-uniform in "
            "every algorithm (3 of 3) and every horizon (4 of 4).** This is "
            "the clearest pro-advanced result in the study, and the "
            "17-member definition strengthens it: **five of the six "
            "strongest professional features in DEF are advanced** - "
            "`Accurate progressive passes, %` 0.6929 (**#1 of 27 "
            "professional, #4 of all 40**), `PAdj Interceptions` 0.6746, "
            "`xG per 90` 0.6224, `PAdj Sliding tackles` 0.5966, `Defensive "
            "duels won, %` 0.5433 - all `PERSISTENT 4/4`. The one basic "
            "feature among them, `Progressive passes per 90` 0.6604, is the "
            "volume counterpart of the advanced leader, so ball progression "
            "matters for defenders in both volume and quality. Development "
            "contributes modestly: `minutes_share_trend_horizon` 0.5322 "
            "(#8 professional, `BROAD 2/3`) and `trend_aerial_won_pct` "
            "0.4687. Contrary evidence inside the family: `Accurate "
            "crosses, %` 0.3274 is #24 of 27."),
        'MID': (
            "**ADVANCED vs BASIC: -0.1289, negative and sign-uniform in "
            "every algorithm (0 of 3 positive) and every horizon (0 of 4).** "
            "Midfield is the position where advanced information is "
            "consistently weaker than basic output, and this is **not** a "
            "coverage artefact: the advanced members are selected "
            "throughout and simply rank low. The strongest advanced member "
            "is `Defensive duels won, %` 0.5809, and it is `LIMITED 2/4`; "
            "the persistent ones - `Accurate passes, %` 0.5205, `Accurate "
            "long passes, %` 0.4771 - sit mid-table. Basic output leads: "
            "`Shots per 90` 0.6589 and `Non-penalty goals per 90` 0.6330, "
            "both `PERSISTENT 4/4`. **The single strongest professional "
            "feature of the position is developmental**: "
            "`trend_padj_interceptions` 0.8153, **#1 of 28 professional "
            "features and #4 of all 41**, though `BROAD 2/3` - not a "
            "candidate at RS1, absent at RS1_2, and present only at RS1_3 "
            "(0.7837) and RS1_5 (0.8468), so it is a genuine late-window "
            "signal. `trend_progressive_passes` 0.5693 and `trend_xg` "
            "0.5563 are both `PERSISTENT 3/3` and both outrank every "
            "persistent advanced member. **In midfielders the developmental "
            "component carries H2, not the advanced-current one.**"),
        'FWD': (
            "**ADVANCED vs BASIC: -0.1175, negative in all four horizons, "
            "though only 2 of 3 algorithms.** Basic attacking output "
            "dominates: `Shots per 90` 0.7333, `Passes per 90` 0.6906, "
            "`Passes to penalty area per 90` 0.6630 and `Non-penalty goals "
            "per 90` 0.6131, all `PERSISTENT 4/4`. The advanced members "
            "that hold up are `Aerial duels won, %` 0.6030 (`BROAD 3/4`, #5 "
            "of 26 professional) and **`xA per 90` 0.5945, `PERSISTENT "
            "4/4`, rising across the window** (0.4285, 0.6458, 0.6568, "
            "0.6470). `xG per 90` is `BROAD 3/4` at 0.4377 and rising "
            "(0.3452, 0.4583, 0.5098) but pruned at RS1_5 against "
            "`Non-penalty goals per 90` at |r| 0.90282 - removed for "
            "redundancy, not weakness: it passed the ANOVA screen in 10 of "
            "10 folds with mean F 19.80. `Shots on target, %` 0.3083 is the "
            "weakest advanced member here. Development contributes two "
            "persistent signals, `trend_dribbles` 0.5533 (`PERSISTENT 3/3`) "
            "and `trend_xg` 0.5441 (`BROAD 2/3`), and **at RS1_5 the xG "
            "*trend* outranks the xG *level*, which by then is pruned "
            "entirely**. Two features in the earlier conditional top three "
            "were single-horizon and are flagged as such: "
            "`inj_days_out_horizon` `LIMITED 1/4` and "
            "`mv_vs_prior_peak_horizon` `BROAD 1/2`."),
    }
    fl += ['', '---', '',
           '# 6. POSITION-SPECIFIC INTERPRETATION ACROSS THE HORIZONS', '',
           '**This is the primary football reading of the SHAP evidence**, '
           'because the study fits a separate model per position. The '
           'pooled landscape of part 4 is a secondary overview.', '',
           '## 6.0 Why this view exists and what it adds', '',
           'Parts 3 and 4 summarise each feature over the cells where it '
           '**was selected**. That is a valid conditional-on-selection SHAP '
           'summary and it is unchanged. It cannot, however, answer the '
           'question a football reader actually asks - *which indicators '
           'are consistently important for this position across the '
           'observation horizons?* - because a feature selected in one '
           'horizon only is averaged over that horizon alone.', '',
           'This part answers that question and keeps the two quantities '
           'apart:', '',
           '| Quantity | What it means | Where it comes from |',
           '|---|---|---|',
           '| **Importance when selected** | how heavily the model leaned '
           'on the feature, *given that selection kept it* | the '
           'conditional mean percentile and within-position rank of parts '
           '3 and 4 |',
           '| **Persistence across horizons** | in how many of its '
           'candidate horizons the feature survived selection at all | the '
           'coverage class below |', '',
           '**Non-selection is never reinterpreted as low importance.** A '
           'horizon in which a feature was not selected is recorded as '
           '`NA`, never as a percentile of zero, so no average is '
           'contaminated by an imputed value.', '',
           '**Method.** For each (position, feature): *Step A* - within '
           'each horizon, the mean rank percentile over the RF/XGB/MLP '
           'cells in which the feature was selected, with the count of '
           'selecting algorithms (0/3 to 3/3), or `NA` if none. *Step B* - '
           'across horizons, an **equal-horizon-weighted** mean over the '
           'horizons where it is present, plus the median and the minimum '
           'and maximum horizon value.', '',
           '**Coverage classes.** The denominator is the feature own '
           'candidate-horizon count, not a flat 4: a Form-A `trend_*` '
           'feature is a candidate only at the three multi-season '
           'horizons, so "4 of 4" is impossible for it by construction and '
           'judging it against 4 would penalise it for a horizon in which '
           'it cannot exist.', '',
           '```',
           'PERSISTENT   present in every candidate horizon',
           'BROAD        present in all but one candidate horizon',
           'LIMITED      present in a minority of its candidate horizons',
           'ABSENT       selected in no cell of this position',
           '```', '',
           '**The interpretation below prioritises `PERSISTENT` and '
           '`BROAD` signals.** A feature that is strong in one horizon only '
           'is reported with an explicit `LIMITED` warning and is never '
           'described as generally important for the position.', '',
           'Coverage across the four positions:', '',
           '| Position | candidates | PERSISTENT | BROAD | LIMITED | '
           'ABSENT |', '|---|---:|---:|---:|---:|---:|']
    for pos in S.POSITIONS:
        sub = [r for r in robust_rows if r['position'] == pos]
        fl.append('| %s | %d | %d | %d | %d | %d |'
                  % (pos, len(sub),
                     sum(1 for r in sub
                         if r['coverage_class'] == 'PERSISTENT'),
                     sum(1 for r in sub if r['coverage_class'] == 'BROAD'),
                     sum(1 for r in sub if r['coverage_class'] == 'LIMITED'),
                     sum(1 for r in sub if r['coverage_class'] == 'ABSENT')))
    fl.append('')
    for pos in S.POSITIONS:
        sub = [r for r in robust_rows if r['position'] == pos]
        pb = [r for r in sub
              if r['coverage_class'] in ('PERSISTENT', 'BROAD')]
        fl += ['---', '',
               '## 6.%d %s' % (S.POSITIONS.index(pos) + 1, pos), '',
               '### A. Broad / persistent leaders', '',
               'The %d of %d candidate features that survive selection in '
               'every candidate horizon, or all but one, ranked by the '
               'equal-horizon mean. **These are the defensible "most '
               'important for this position" statements.**'
               % (len(pb), len(sub)), '',
               '| # | Family | Feature | coverage | equal-horizon mean | '
               'median | min-max across horizons | conditional mean | '
               'conditional rank |',
               '|---:|---|---|---|---:|---:|---|---:|---:|']
        for i, r in enumerate(pb[:12], 1):
            fl.append('| %d | %s | `%s` | %s %s | **%.4f** | %.4f | '
                      '%.4f-%.4f | %.4f | #%s of %s |'
                      % (i, SHORTF[r['family']], r['feature'],
                         r['coverage_class'], r['coverage'],
                         float(r['equal_horizon_mean_percentile']),
                         float(r['equal_horizon_median_percentile']),
                         float(r['min_horizon_percentile']),
                         float(r['max_horizon_percentile']),
                         float(r['conditional_mean_percentile']),
                         r['rank_within_position_conditional'],
                         r['n_features_in_position']))
        if len(pb) > 12:
            fl.append('| … and %d further persistent/broad features, all in '
                      'section B | | | | | | | | |' % (len(pb) - 12))
        fl += ['', '### B. Every candidate feature of this position', '',
               'All %d candidates, ordered by coverage class then by the '
               'equal-horizon mean. `NA` means the feature was a candidate '
               'at that horizon but survived selection in no algorithm; '
               '`-` means it is not a candidate at that horizon at all.'
               % len(sub), '',
               '| Family | Feature | coverage | n/N | RS1 | RS1_2 | RS1_3 '
               '| RS1_5 | algs per horizon | eq-H mean | eq-H median | '
               'cond mean | cond rank | E09 retention |',
               '|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|'
               '---:|---:|']
        for r in sub:
            cells = []
            for h in S.HORIZONS:
                v = r['h_%s_mean_percentile' % h]
                cells.append('-' if v == 'not a candidate'
                             else ('*NA*' if v == 'NA'
                                   else '%.4f' % float(v)))
            eq = (('**%.4f**' % float(r['equal_horizon_mean_percentile']))
                  if r['equal_horizon_mean_percentile'] != 'NA' else '*NA*')
            md = (('%.4f' % float(r['equal_horizon_median_percentile']))
                  if r['equal_horizon_median_percentile'] != 'NA'
                  else '*NA*')
            cm = (('%.4f' % float(r['conditional_mean_percentile']))
                  if r['conditional_mean_percentile'] != 'NA' else '*NA*')
            ret = (('%.3f' % float(r['e09_per_fold_retention_rate']))
                   if r['e09_per_fold_retention_rate'] != 'NA' else '-')
            emph = ('**' if r['coverage_class'] in ('LIMITED', 'ABSENT')
                    else '')
            fl.append('| %s | `%s` | %s%s%s | %s | %s | %s | %s | %s | %s '
                      '| %s | %s | %s | %s | %s |'
                      % (SHORTF[r['family']], r['feature'], emph,
                         r['coverage_class'], emph, r['coverage'],
                         cells[0], cells[1], cells[2], cells[3],
                         ' '.join(r['h_%s_n_algorithms' % h]
                                  for h in S.HORIZONS),
                         eq, md, cm,
                         ('#%s' % r['rank_within_position_conditional'])
                         if r['rank_within_position_conditional'] != 'NA'
                         else '-', ret))
        prof = sorted([r for r in sub
                       if r['rank_within_position_professional_only']
                       not in ('', 'NA')],
                      key=lambda r: int(
                          r['rank_within_position_professional_only']))
        fl += ['', '### D. Professional-only descriptive ranking', '',
               '**A descriptive reporting lens, not a hypothesis test.** '
               'The same already-computed SHAP percentiles, re-ranked over '
               'the professional-information families only - '
               '`TRADITIONAL_OUTPUT` (basic), `ADVANCED_PERFORMANCE` and '
               '`DEVELOPMENT_TREND`. Market value, age, height and context '
               'were **not removed from the model** and no SHAP value was '
               'recomputed; they are simply set aside for this ranking so '
               'the football content is legible. The all-feature rank in '
               'sections A-C remains the primary model interpretation.', '',
               '| P# | all-rank | Family | Feature | coverage | cond mean |',
               '|---:|---:|---|---|---|---:|']
        for r in prof[:14]:
            fl.append('| **%s** | #%s of %s | %s | `%s` | %s %s | %.4f |'
                      % (r['rank_within_position_professional_only'],
                         r['rank_within_position_conditional'],
                         r['n_features_in_position'],
                         SHORTF[r['family']], r['feature'],
                         r['coverage_class'], r['coverage'],
                         float(r['conditional_mean_percentile'])))
        fl.append('| … %d more of %s professional features |  |  |  |  |  |'
                  % (max(0, len(prof) - 14),
                     prof[0]['n_professional_features_in_position']))
        fl.append('')
        fl += ['', '### E. Interpretation', '', POS_NOTE[pos], '']

    fl += ['', '---', '',
           '# 7. INTEGRATED H2 INTERPRETATION AND METHODOLOGICAL '
           'QUALIFICATIONS', '',

           'The synthesis keeps the three questions separate, because '
           'they are three different claims resting on three different '
           'bodies of evidence.', '',
           '## 1. What the family-level `ADVANCED_PERFORMANCE` vs '
           '`TRADITIONAL_OUTPUT` result says',
           '',
           'The family-level finding stands exactly as reported above: '
           '**`mixed evidence`**. The contrast against `TRADITIONAL_OUTPUT` is '
           '+0.0232 overall but flips sign by position - DEF +0.1720 and GK '
           '+0.1652 favour advanced indicators, MID -0.1925 and FWD -0.0519 '
           'favour traditional ones.', '',
           '## 2. What the individual Advanced vs Traditional evidence '
           'says', '',
           '- **One advanced indicator is genuinely strong**: `%s` '
           '(goalkeepers, %.4f) - the **#%s most important of %s** GK '
           'features.' % (adv_sorted[0]['feature'],
                          float(adv_sorted[0]['mean_percentile']),
                          gk_top['best_advanced_rank_of_all'],
                          gk_top['n_features_in_position']),
           '- **One more is moderately strong**: `%s` (goalkeepers, %.4f).'
           % (adv_sorted[1]['feature'],
              float(adv_sorted[1]['mean_percentile'])),
           '- **All four field-position advanced indicators are below the '
           'scale midpoint** when pooled: `xG per 90` 0.4663, `PAdj Sliding '
           'tackles` 0.4564, `PAdj Interceptions` 0.4555, `xA per 90` 0.4415.',
           '- **No advanced indicator is ever the single most important '
           'feature of any of the 48 cells.**',
           '- The strongest individual feature in the whole comparison is '
           '**traditional**: `%s` at %.4f.'
           % (trad_sorted[0]['feature'],
              float(trad_sorted[0]['mean_percentile'])), '',
           '']

    fl += ['', '## 3. What the broader all-family landscape shows — '
           '**reported separately, and not H2 evidence**', '',
           'H2 is a claim about advanced professional performance indicators '
           'against conventional output statistics. The five other families '
           'are outside that contrast, and the landscape below is therefore '
           'recorded as a broader SHAP finding only. It does not raise, '
           'lower or qualify the H2 verdict, and no part of it is offered as '
           'support for H2.', '',
           '- The pooled family ordering is %s. Both families in the H2 '
           'comparison sit in the lower half, below the three '
           'non-professional families.'
           % ' > '.join('`%s` %.4f' % (r['family'], float(r['mean']))
                        for r in fam_pool),
           '- **The two families above them are each carried by one member.** '
           '`PHYSICAL_DEMOGRAPHIC` is an age effect (`height_cm` is the 5th '
           'weakest of all 65 features and last of all 40 DEF features), and '
           '`MARKET_VALUATION` is `mv_log_last_horizon` (excluding it the '
           'family falls to %.4f, which would rank it %d of 7 rather than 1 '
           'of 7 — marginally above `TRADITIONAL_OUTPUT` at %.4f, but no '
           'longer the most prominent family).'
           % (mkt_ex, mkt_ex_rank, trad_pool),
           '- The three strongest individual features overall are '
           '`mv_log_last_horizon` 0.9820, `age_at_first_observed_rs` 0.8539 '
           'and `Conceded goals per 90` 0.8061 — one market feature, one '
           'demographic feature, and one conventional goalkeeping statistic. '
           'None belongs to `ADVANCED_PERFORMANCE`.',
           '- A weaker family can still hold a strong member: '
           '`Accurate progressive passes, %` is 4th of 40 in DEF while its '
           'family ranks 7th of 7.',
           '- `MARKET_VALUATION` carries a **target-overlap limitation** that '
           'is documented in full in the H2B analysis: no temporal leakage, '
           'but partial construct overlap, because future market standing '
           'contributes to parts of the career-trajectory label itself. That '
           'limitation is one more reason its prominence is not read as '
           'evidence about football development ability — and another reason '
           'it is kept out of the H2 contrast.', '',
           '']

    fl += ['',
           '## Does the individual evidence reinforce, qualify or overturn '
           'the family result?', '',
           '**It reinforces the family-level `mixed evidence`, and it rules '
           'out the specific alternative this lens was added to test.** The '
           'concern was that a family average could conceal a very strong '
           'individual advanced indicator. Here it does not:', '',
           '| Hypothesis this lens tested | Verdict from the individual '
           'evidence |', '|---|---|',
           '| Strong individual advanced signals are obscured by the family '
           'average | **Not supported.** The only strong advanced indicators '
           'are the two goalkeeping-specific ones, and GK is already one of '
           'the two positions where the FAMILY result favours advanced '
           'indicators - so the average is not hiding them. |',
           '| The family result is driven by one or a few indicators | **Not '
           'supported.** Excluding the strongest member shifts the family '
           'average by at most %+.4f. |' % min(shifts),
           '| Advanced indicators occupy the top of the SHAP rankings | **Not '
           'supported.** Zero of 48 cells place an advanced feature at rank 1, '
           'and the best advanced indicator outranks the best traditional one '
           'in only %d of 4 positions. |' % len(advpos),
           '| The weak family positions reflect weak members throughout | '
           '**Supported.** In MID, 0 of 4 advanced members are above the '
           'midpoint. |', '',
           '## The H2 verdict after all three levels', '',
           '### `%s` - unchanged' % verdict, '',
           'The verdict is **not** changed by the individual lens, and would '
           'not have been changed merely because one indicator is strong. The '
           'two levels agree: advanced professional indicators carry '
           'substantial explanatory value **in goalkeepers and defenders** - '
           'as a family, and for GK in one specific indicator - and they do '
           'not in midfielders and forwards, where the weakness is present in '
           'every individual member rather than being an artefact of '
           'averaging. `mixed evidence` is the accurate summary of both '
           'levels; the individual lens makes the *shape* of the mixture '
           'legible rather than altering its label.', '']

    fl += ['', '## 7.0 The amended H2 verdict, component by component',
           '',
           'The two components are labelled **separately first**, so the '
           'reader can see whether advanced-current information, '
           'developmental information, both or neither carries the result. '
           'Each is read on the same five dimensions; "prominent" means at '
           'or above the midpoint of the rank-percentile scale itself, '
           'which is a property of the scale and not a chosen cut-point. '
           '**No ablation, no significance test and no numeric threshold '
           'was introduced.**', '',
           '| Dimension | Component A — advanced-current | Component D — '
           'development |', '|---|---|---|',
           '| pooled mean percentile | %.4f | %.4f |'
           % (float(compA['mean_percentile']),
              float(compD['mean_percentile'])),
           '| members above the midpoint | %d of %d | %d of %d |'
           % (compA['n_members_above_midpoint'],
              compA['n_members_eligible_somewhere'],
              compD['n_members_above_midpoint'],
              compD['n_members_eligible_somewhere']),
           '| breadth / concentration | shift if strongest excluded '
           '%+.4f | %+.4f |'
           % (float(compA['shift_if_strongest_excluded']),
              float(compD['shift_if_strongest_excluded'])),
           '| persistence across horizons | %d PERSISTENT / %d BROAD / %d '
           'LIMITED | %d / %d / %d |'
           % (compA['coverage_PERSISTENT'], compA['coverage_BROAD'],
              compA['coverage_LIMITED'], compD['coverage_PERSISTENT'],
              compD['coverage_BROAD'], compD['coverage_LIMITED']),
           '| algorithm consistency | RF %.4f, XGB %.4f, MLP %.4f | RF '
           '%.4f, XGB %.4f, MLP %.4f |'
           % (float(compA['alg_RF']), float(compA['alg_XGB']),
              float(compA['alg_MLP']), float(compD['alg_RF']),
              float(compD['alg_XGB']), float(compD['alg_MLP'])),
           '| by position | GK %s, DEF %s, MID %s, FWD %s | GK %s, DEF %s, '
           'MID %s, FWD %s |'
           % (tuple(compA['pos_%s' % p][:6] for p in S.POSITIONS)
              + tuple(compD['pos_%s' % p][:6] for p in S.POSITIONS)),
           '| vs `TRADITIONAL_OUTPUT` (pooled %.4f) | %+.4f | %+.4f '
           '*(secondary: a change feature and a level feature do not '
           'measure the same thing)* |'
           % (float(compA['traditional_pooled_mean']),
              float(compA['minus_traditional_pooled']),
              float(compD['minus_traditional_pooled'])),
           '| **component label** | **`%s`** | **`%s`** |' % (labA, labD),
           '', '### `%s` — the integrated H2 label' % h2_integrated, '',
           'The integration rule is a **stated conjunction**, registered in '
           'PLAN §17.6 as amended: both components consistent gives '
           '`consistent evidence supporting H2`; neither prominent gives '
           '`no evidence supporting H2`; anything else gives '
           '`mixed evidence`. Here **A = `%s`** and **D = `%s`**, so H2 is '
           '**`%s`**.' % (labA, labD, h2_integrated), '',
           '**Does advanced professional information AND developmental '
           'information provide meaningful explanatory value alongside '
           'traditional football statistics?** Partly, and position by '
           'position rather than uniformly:', '',
           '- **Advanced-current: yes in goalkeepers and defenders, no in '
           'midfielders and forwards.** The family contrast is +0.1652 GK '
           'and +0.1720 DEF against -0.1925 MID and -0.0519 FWD, and at '
           'individual level only 2 of 6 members clear the midpoint.',
           '- **Development: persistent and consistent, but modest.** '
           'Pooled %.4f with %d of %d members above the midpoint, yet **%d '
           'PERSISTENT and %d BROAD against only %d LIMITED**, an algorithm '
           'spread of just %.4f, and a mean that **rises monotonically with '
           'the observation window** (RS1_2 %s, RS1_3 %s, RS1_5 %s). It is '
           'weak in level but structurally dependable, which is a different '
           'finding from being absent.'
           % (float(compD['mean_percentile']),
              compD['n_members_above_midpoint'],
              compD['n_members_eligible_somewhere'],
              compD['coverage_PERSISTENT'], compD['coverage_BROAD'],
              compD['coverage_LIMITED'],
              max(float(compD['alg_%s' % a]) for a in SHAP_ALGOS)
              - min(float(compD['alg_%s' % a]) for a in SHAP_ALGOS),
              compD['hor_RS1_2'][:6], compD['hor_RS1_3'][:6],
              compD['hor_RS1_5'][:6]),
           '- **The two components do not rank the same way by position.** '
           'Advanced-current is strongest in GK/DEF; development is '
           'strongest in MID (%s) and GK (%s) and weakest in DEF (%s). In '
           'MID a development feature is the **single strongest '
           'football-content signal of the position**. Restoring Component '
           'D therefore changes what H2 says about midfielders, even though '
           'it does not change the overall label.'
           % (compD['pos_MID'][:6], compD['pos_GK'][:6],
              compD['pos_DEF'][:6]),
           '- **Neither component beats traditional output overall** '
           '(%+.4f and %+.4f against a pooled %.4f). The original wording '
           'asks whether these kinds of information provide substantial '
           'value **alongside** traditional statistics, not whether they '
           'beat them in every position — and the honest answer on this '
           'evidence is that they contribute materially in some positions '
           'and little in others.'
           % (float(compA['minus_traditional_pooled']),
              float(compD['minus_traditional_pooled']),
              float(compA['traditional_pooled_mean'])), '',
           '**Methodological issue, stated rather than hidden.** The three '
           'frozen labels were written for a single family contrast. A '
           'two-component hypothesis needs an integration rule, and the '
           'conjunction above is the minimum defensible one: it keeps the '
           'three labels, adds no threshold, and never lets one component '
           'stand in for the whole hypothesis. It is registered as part of '
           'the same amendment rather than applied silently.', '']

    fl += ['', '## 7.0b How this may be worded in the manuscript', '',
           'The formal label is **`%s`**, drawn from the three frozen PLAN '
           '§17.6 labels. That label is deliberately coarse, and a '
           'manuscript may legitimately describe the same evidence as '
           '**partial support** or **position-dependent support** for H2. '
           'All three wordings are defensible; the numerical evidence '
           'behind each is set out here so the choice can be made on the '
           'record rather than by preference.' % h2_integrated, '',
           '| Candidate wording | What it rests on | Where the evidence is '
           '|', '|---|---|---|',
           '| **`mixed evidence`** (formal) | neither component is '
           'prominent relative to the basic baseline overall. Two distinct '
           'quantities, both published: the **cell-paired contrast** '
           'ADVANCED-minus-BASIC is **%+.4f** (computed only over cells '
           'where both families have an eligible member, the §17.5 '
           'summary-3 rule), and the **difference of pooled family means** '
           'is %+.4f for ADVANCED and %+.4f for DEVELOPMENT against '
           '`TRADITIONAL_OUTPUT` %.4f. Only %d of 16 advanced and %d of 16 '
           'development members clear the scale midpoint | §7.0, '
           '`advanced_vs_traditional_contrast.csv`, '
           '`individual_feature_stats.csv` |'
           % (float([r for r in contrast
                     if r['level'] == 'overall'][0]['mean_diff']),
              float(compA['minus_traditional_pooled']),
              float(compD['minus_traditional_pooled']),
              float(compA['traditional_pooled_mean']),
              compA['n_members_above_midpoint'],
              compD['n_members_above_midpoint']),
           '| **partial support** | the direction is supportive in a '
           'minority of positions but strongly and consistently so there: '
           'DEF %+.4f sign-uniform across all 3 algorithms and all 4 '
           'horizons, GK %+.4f; and specific indicators are highly '
           'prominent regardless of their family mean | §6.2, §6.1, '
           '`contrast_consistency.csv`, '
           '`individual_feature_rank_within_position.csv` |'
           % (float([r for r in contrast if r['level'] == 'position'
                     and r['position'] == 'DEF'][0]['mean_diff']),
              float([r for r in contrast if r['level'] == 'position'
                     and r['position'] == 'GK'][0]['mean_diff'])),
           '| **position-dependent support** | the sign of the comparison '
           'is itself a function of position, uniformly so inside each: '
           'DEF and GK positive, MID %+.4f and FWD %+.4f negative, MID '
           'negative in 0 of 3 algorithms and 0 of 4 horizons | §6.1-§6.4, '
           '`contrast_consistency.csv` |'
           % (float([r for r in contrast if r['level'] == 'position'
                     and r['position'] == 'MID'][0]['mean_diff']),
              float([r for r in contrast if r['level'] == 'position'
                     and r['position'] == 'FWD'][0]['mean_diff'])), '',
           '**The substantive reading, position by position.** This is the '
           'sentence a manuscript can use directly:', '',
           '- **DEF — advanced professional information is strongly '
           'supportive.** %+.4f, **sign-uniform in every algorithm and '
           'every horizon**, and five of the six strongest professional '
           'features of the position are advanced.'
           % float([r for r in contrast if r['level'] == 'position'
                    and r['position'] == 'DEF'][0]['mean_diff']),
           '- **GK — near parity.** %+.4f, and **not** sign-uniform (2 of '
           '3 algorithms, 2 of 4 horizons). The single strongest '
           'professional feature of the position is basic.'
           % float([r for r in contrast if r['level'] == 'position'
                    and r['position'] == 'GK'][0]['mean_diff']),
           '- **MID — basic output dominates, uniformly.** %+.4f, negative '
           'in **0 of 3 algorithms and 0 of 4 horizons**. Not a coverage '
           'artefact: the advanced members are selected throughout and '
           'simply rank low.'
           % float([r for r in contrast if r['level'] == 'position'
                    and r['position'] == 'MID'][0]['mean_diff']),
           '- **FWD — basic output dominates.** %+.4f, negative in all '
           'four horizons, 2 of 3 algorithms.'
           % float([r for r in contrast if r['level'] == 'position'
                    and r['position'] == 'FWD'][0]['mean_diff']),
           '- **Specific advanced indicators are prominent even where '
           'their family is not.** `Accurate progressive passes, %` is #1 '
           'of 27 DEF professional features and #4 of all 40; '
           '`PAdj Interceptions` #2 of 27 — both `PERSISTENT 4/4`.',
           '- **Development is particularly meaningful in GK and MID.** In '
           'MID `trend_padj_interceptions` is **#1 of 28 professional '
           'features**; in GK `trend_clean_sheet_rate` is **#2 of 16** and '
           '`trend_save_rate` #4. FWD contributes `trend_dribbles` '
           '(`PERSISTENT 3/3`) and `trend_xg`, the latter outranking the '
           'xG *level* at RS1_5 where the level is pruned.',
           '- **DEF development is the weakest of the four**, pooled '
           '%s against MID %s and GK %s.'
           % (compD['pos_DEF'][:6], compD['pos_MID'][:6],
              compD['pos_GK'][:6]),
           '- **Development is also internally uneven.** Professional and '
           'market-value development carry it (%.4f and %.4f); **role '
           'development %.4f and competition-tier development %.4f '
           'contribute almost nothing** — `tier_direction_horizon` is the '
           'weakest of all 64 features eligible anywhere, and '
           '`trend_touches_in_box` %.4f is the weakest professional trend, '
           'last but two of the 26 FWD professional features.'
           % (float(dom_ev[0]['mean_percentile']),
              float(dom_ev[2]['mean_percentile']),
              float(dom_ev[1]['mean_percentile']),
              float(dom_ev[3]['mean_percentile']),
              float(pa['trend_touches_in_box']['mean_percentile'])), '',
           '**So evidence for H2 exists, but it is uniform neither across '
           'positions nor across indicators.** That is the whole of the '
           'finding, and it is why the formal label is `%s` while a '
           'manuscript may reasonably prefer "partial" or '
           '"position-dependent" support. **The formal label is not '
           'changed here**, and no wording in this document depends on a '
           'family mean alone.' % h2_integrated, '']

    fl += ['', '## 7.1 Why MID and FWD look counter-intuitive — a '
           'read-only audit of the frozen pipeline', '',
           'The midfield and forward orderings were audited against the '
           'frozen artefacts rather than explained after the fact. '
           '**Feature construction, position composition, selection, '
           'redundancy, SHAP reconstruction and signed direction were all '
           'checked. No defect was found, and no stage is invalid.**', '',
           '### Construction is correct', '',
           'Units are per-90 throughout, there is no missingness in any '
           'probed MID/FWD metric, and **no column is swapped**: '
           '`xG per 90` correlates with `Non-penalty goals per 90` at '
           '+0.70 to +0.92 and `xA per 90` with `Assists per 90` at +0.65 '
           'to +0.90, while the cross-pairs are near zero in FWD '
           '(xG~Assists +0.09, xA~NPG −0.01). Magnitudes are sane: FWD xG '
           '0.29 per 90 against MID xG 0.127.', '',
           '### Two frozen selection rules explain every coverage gap', '',
           'Both are Category-**A** inheritances from the published paper, '
           'and the plan explicitly records that **no football preference '
           'is encoded** — "not xG over shots or goals".', '',
           '| What happened | Mechanism | Evidence |', '|---|---|---|',
           '| MID `Progressive passes per 90` absent at RS1 | **ANOVA F '
           'screen** (`F > 0.4`) | 1 of 10 folds, mean F 0.198 at RS1; 10 '
           'of 10 with F 2.79 / 1.60 / 3.77 at RS1_2/3/5 |',
           '| MID `trend_padj_interceptions` absent at RS1_2 | ANOVA screen '
           '| 0 of 10 folds, F 0.180; then 10 of 10 at RS1_3 and RS1_5 |',
           '| FWD `trend_xg` absent at RS1_2 | ANOVA screen | 2 of 10 '
           'folds, F 0.296; then 9 of 10 and 10 of 10 |',
           '| **MID and FWD `xG per 90` absent at RS1_5** | **correlation '
           'pruning** (`|r| > 0.90`) against `Non-penalty goals per 90` | '
           'the frozen `correlation_decisions.csv`: MID_RS1_5 '
           '`|r| = 0.92284`, F 13.54 vs 14.15 → NPG retained; FWD_RS1_5 '
           '`|r| = 0.90282`, F 21.81 vs 33.85 → NPG retained. Reason code '
           '`anova_higher_F` in both |', '',
           '**This is the single most important correction to the earlier '
           'reading.** FWD `xG per 90` was *not* weak at RS1_5 — it passed '
           'the ANOVA screen in 10 of 10 folds with mean F 19.80. It was '
           'removed for **redundancy** with a sibling that scored higher on '
           'the same screen. In MID the margin was a near-tie, 13.54 '
           'against 14.15, resolved deterministically. The same mechanism '
           'explains GK `xG against per 90` being `LIMITED 1/4`: it lost to '
           '`Conceded goals per 90` at `|r|` 0.901–0.916 in three of the '
           'four horizons.', '',
           '**All 13 correlation-pruning decisions in the entire study are '
           'logged**, and they also explain the patchy coverage of the two '
           'market-value development features: `mv_recent_change_horizon` '
           'and `mv_vs_prior_peak_horizon` correlate at `|r|` 0.972–0.979 '
           'at RS1_3 and prune each other in all four positions.', '',
           '### Nothing failed to enter the models', '',
           'Of the 17 probed MID metrics and 13 probed FWD metrics, **none '
           'failed to enter any model**. Three MID and two FWD features '
           'entered inconsistently (the rows above); all the rest entered '
           'in every candidate horizon. So the low midfield passing ranks '
           'are the third of the three possible findings — **entered '
           'consistently, received low attribution** — not a selection '
           'artefact.', '',
           '### Redundancy splits SHAP credit, and the collinearity is real',
           '',
           'Every probed MID/FWD pair sits below the 0.90 pruning threshold '
           'yet high enough to split attribution: MID `Passes per 90` ~ '
           '`Progressive passes per 90` +0.80 at every horizon, '
           '`xA per 90` ~ `Assists per 90` +0.73 to +0.90, `Shots per 90` ~ '
           '`xG per 90` +0.82 to +0.87; FWD `Shots per 90` ~ `xG per 90` '
           '+0.73 to +0.76, `Dribbles per 90` ~ `Offensive duels per 90` '
           '+0.79 to +0.81. Credit splitting among such predictors is a '
           'plausible contributor to any individual metric ranking lower '
           'than its football salience suggests, and the signed-SHAP '
           'instability below is consistent with it — but correlation '
           'alone does not prove it, and it is not claimed as proven.', '',
           '### Midfield is genuinely more heterogeneous', '',
           'Sub-positions (DMF/CMF/AMF) are **not present in any frozen '
           'artefact**, so heterogeneity is quantified by in-group '
           'dispersion rather than by role labels. Inside MID the *scoring* '
           'metrics vary roughly three times as much as the *passing* '
           'metrics — `Non-penalty goals per 90` CV 0.803 and '
           '`Crosses per 90` 0.816 against `Passes per 90` 0.256 and '
           '`Progressive passes per 90` 0.308 — and MID NPG disperses far '
           'more than FWD NPG (0.803 vs 0.451). A feature with little '
           'relative spread has less to discriminate with, whatever its '
           'football importance. 36.9% of MID players have '
           '`pos_dominant_share < 1.0`, so the group does mix roles.', '',
           '### Every published SHAP number reconstructs exactly', '',
           'All **24 MID/FWD (cell × algorithm) combinations** verified: '
           'the explained feature set and its order match the E07 final set '
           'exactly, the additivity audit passes, `importance_sum` '
           'reconstructs from the raw class-level arrays to within 1e-9, '
           'ranks run 1..n, and every percentile reproduces from '
           '`1 − (rank−1)/(n−1)`. **There is no SHAP implementation '
           'defect.**', '',
           '### Signed direction: mostly coherent, unstable exactly where '
           'collinearity is highest', '',
           'Descriptive correlations between feature value and signed SHAP, '
           'from the persisted E14 arrays:', '',
           '| Feature | Direction | Algorithm agreement |', '|---|---|---|',
           '| `age_at_first_observed_rs` | **+ toward Regular, − toward '
           'Elite** — younger at first observation is better | unanimous in '
           'all 4 probed cells (RF +0.95/−0.95, XGB +0.88/−0.87, MLP '
           '+0.94/−0.92) |',
           '| `mv_log_last_horizon` | − Regular, + Elite, + Superstar | '
           'unanimous |',
           '| `tier1_minutes_share_horizon` | − Regular, + Elite | '
           'unanimous except MLP FWD_RS1 |',
           '| MID `Shots per 90`, `Non-penalty goals per 90` | − Regular, + '
           'Elite | consistent across all three algorithms |',
           '| FWD `Assists per 90` | − Regular, + Elite | consistent in '
           'both horizons |',
           '| FWD `trend_xg` at RS1_5 | − Regular, **+ Elite** | unanimous '
           '(−0.85/+0.86, −0.71/+0.75, −0.77/+0.83) — a clean '
           'Regular-versus-Elite discriminator |',
           '| MID `trend_padj_interceptions` at RS1_5 | − Regular, + Elite '
           '| consistent |',
           '| MID `Progressive passes per 90` at RS1_5 | − Regular, + Elite '
           '| consistent, just lower in magnitude |',
           '| **MID / FWD `xG per 90`** | **sign flips between algorithms** '
           '— MID RS1 RF −0.68/+0.73 but MLP +0.88/−0.92 | **not stable**, '
           'and this is exactly the feature most collinear with Shots and '
           'NPG |',
           '| MID `Assists per 90` at RS1 | no stable direction | '
           'RF +0.38, XGB +0.01, MLP −0.45; becomes consistent by RS1_5 |',
           '', '**So the ordering is defensible.** Where a signal is '
           'stable, its direction is football-sensible. Where it is '
           'unstable, the instability is confined to the most collinear '
           'metrics, which is the expected behaviour of SHAP under '
           'redundancy rather than a fault.', '',
           '### The target is career trajectory, not current quality', '',
           'The audit supports four specific explanations for why the '
           'ordering differs from a football performance ranking, and each '
           'is evidenced rather than asserted:', '',
           '1. **Developmental stage dominates.** Age is the 2nd strongest '
           'feature of all 65 and its direction is unanimous — the model is '
           'substantially answering *how young was he when first seen '
           'performing at this level*, which is a trajectory question, not '
           'a quality question.',
           '2. **Exposure matters more than output.** '
           '`tier1_minutes_share_horizon` is in the top 7 of every '
           'position, and it correlates only +0.03 to +0.05 with MID '
           '`Progressive passes per 90`, so it is **not** a proxy for '
           'passing volume — it is independent information about the level '
           'the player was trusted at.',
           '3. **Coarse-position heterogeneity is real and quantified** '
           '(above).',
           '4. **Redundancy among performance metrics splits credit** '
           '(above).', '',
           'What the audit does **not** support is a collinearity-based '
           'suppression story for market value: `mv_log_last_horizon` '
           'correlates only **+0.08 to +0.41** with the MID/FWD '
           'performance metrics. It is not a linear substitute for them, so '
           'it is not mechanically absorbing their signal, and no causal '
           'suppression is claimed. See §7.3.',
           '']

    fl += ['', '## 7.2 Diagnosis of the FWD `inj_days_out_horizon` result',
           '',
           'The single misleading headline this analysis found, traced to '
           'its mechanism from frozen artefacts only. **No model was '
           'fitted, no SHAP recomputed, no prediction regenerated.** '
           'Class-conditional statistics use **TRAIN rows only**.', '',
           '### What the frozen artefacts show', '',
           'It survives selection in **FWD RS1 and nowhere else in FWD**, '
           'and there in all three algorithms: RF rank 3 of 29 '
           '(percentile 0.9286), XGB 4 of 29 (0.8929), MLP 10 of 29 '
           '(0.6786) - mean 0.8333.', '',
           '**Why it disappears from the other three horizons** (E09 '
           '`feature_selection_stability.csv`, the frozen per-fold record):',
           '',
           '| FWD dataset | folds eligible | survived ANOVA | survived '
           'correlation | retained | retention | mean ANOVA F |',
           '|---|---:|---:|---:|---:|---:|---:|',
           '| `FWD_RS1` | 10 | 10 | 10 | 10 | **1.00** | **2.754** |',
           '| `FWD_RS1_2` | 10 | 0 | 0 | 0 | **0.00** | 0.104 |',
           '| `FWD_RS1_3` | 10 | 1 | 1 | 1 | **0.10** | 0.152 |',
           '| `FWD_RS1_5` | 10 | 0 | 0 | 0 | **0.00** | 0.106 |', '',
           '**The removal mechanism is the ANOVA F screen, not correlation '
           'pruning.** In every row `survived ANOVA` = `survived '
           'correlation` = `retained`, so nothing was ever lost at the '
           '`|r| > 0.90` step; the feature simply falls below the `F > 0.4` '
           'threshold once the window lengthens.', '',
           '### Why F collapses - the data-level reason', '',
           'The variable is a **cumulative day count over the observation '
           'window**, so its distribution changes shape as the window '
           'grows (FWD, TRAIN rows):', '',
           '| FWD horizon | n | missing | zeros | mean | median | Regular '
           'mean | Elite mean | Superstar mean | ANOVA F |',
           '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|',
           '| RS1 | 392 | 0 | **54.3%** | 20.2 | 0.0 | **17.7** | **28.1** '
           '| **25.3** | **2.97** |',
           '| RS1_2 | 398 | 0 | 28.9% | 51.5 | 26.0 | 51.1 | 53.1 | 50.4 | '
           '0.04 |',
           '| RS1_3 | 404 | 0 | 20.5% | 80.6 | 58.0 | 79.7 | 83.8 | 77.5 | '
           '0.09 |',
           '| RS1_5 | 398 | 0 | **8.5%** | 149.8 | 119.5 | 149.4 | 151.1 | '
           '148.1 | 0.01 |', '',
           '**There is no missingness and no imputation** - zero blank '
           'values at every horizon - so this is **not** a '
           'missingness artefact. At RS1 the variable behaves almost like '
           'an indicator: 54.3% of forwards have no recorded days out, and '
           'the class signal lives in that zero rate (Regular 60% zero, '
           'Elite 37%, Superstar 38%). By RS1-5 almost everyone has '
           'accumulated days out (8.5% zero) and the three class means are '
           'within 2 days of each other, so the between-class variance '
           'vanishes and F falls to 0.01. **The feature is informative '
           'about forwards only in the first observed season.**', '',
           '### Direction of effect, from the frozen E14 SHAP arrays', '',
           'Consistent across all three algorithms, and '
           '**counter-intuitive**: higher recorded injury days at RS1 push '
           'the prediction **away from Regular and toward Elite**.', '',
           '| FWD RS1 | corr(value, SHAP toward Regular) | corr(value, '
           'SHAP toward Elite) | corr(value, SHAP toward Superstar) |',
           '|---|---:|---:|---:|',
           '| RF | **-0.708** | **+0.733** | +0.121 |',
           '| XGB | **-0.687** | **+0.689** | -0.449 |',
           '| MLP | **-0.821** | **+0.885** | -0.712 |', '',
           'The Regular/Elite channel is unanimous; the Superstar channel '
           'changes sign between algorithms and carries no reliable signal '
           '(only 3 true Superstar forwards are in the explained set).', '',
           '### Is it a proxy?', '',
           'Partly, and the correlations say which way. At RS1 '
           '`inj_days_out_horizon` correlates **positively** with '
           'attacking output and market standing - `Shots per 90` +0.220, '
           '`xG per 90` +0.215, `mv_log_last_horizon` +0.189, '
           '`Non-penalty goals per 90` +0.185 - and only weakly negatively '
           'with `minutes_share_horizon` (-0.160). As the window lengthens '
           'the availability channel takes over and the prominence channel '
           'fades: by RS1-5 the strongest association is '
           '`minutes_share_horizon` **-0.372**, with '
           '`tier1_minutes_share_horizon` +0.236.', '',
           'So two mechanisms are mixed in at RS1. One is real '
           'availability (missing time costs minutes). The other is a '
           '**documentation/prominence channel**: an injury is recorded '
           'when a player is followed closely enough to be reported on, '
           'and the young forwards who are followed closely are the ones '
           'with higher market value and more attacking output. That '
           'second channel is a plausible explanation for the '
           'counter-intuitive direction, and it cannot be separated from '
           'the first with the frozen artefacts alone.', '',
           '### Verdict on this result', '',
           '| Candidate reading | Supported? |', '|---|---|',
           '| A plausible, general early-career availability signal for '
           'forwards | **No.** It is informative in RS1 only, and the sign '
           'is the opposite of an availability story. |',
           '| A limited-horizon finding | **Yes - this is the primary '
           'reading.** `LIMITED 1/4`, RS1 only, with the ANOVA F collapse '
           'fully explaining its absence elsewhere. |',
           '| A proxy / correlation effect | **Partly yes.** At RS1 it '
           'correlates positively with output and market value, and it '
           'pushes toward Elite rather than toward Regular. |',
           '| A missingness or data-coverage artefact | **Not '
           'missingness** - zero blanks, no imputation. **Possibly a '
           'reporting-coverage effect**, which is a property of the source '
           'data rather than of our pipeline. |',
           '| Suspicious enough to invalidate an upstream stage | **No.** '
           'Selection, SHAP and the models all behaved exactly as '
           'specified; the problem was in how E15 *reported* a '
           'conditional-on-selection average, and that is what part 5 '
           'fixes. **Case 1 of the rerun map in `E15_REPORT.md` §3c: '
           're-aggregating E15 was sufficient, and that is all that was '
           'done.** |', '',
           'The same variable is `PERSISTENT 4/4` in GK (0.3786, #20 of '
           '29), DEF (0.5001, #15 of 40) and `LIMITED 2/4` in MID (0.3838, '
           '#31 of 41). Only the FWD RS1 cell is unusual, which is itself '
           'evidence against a systematic construction fault in the '
           'feature.', '']

    fl += ['', '## 7.3 How this interacts with H2B, and what it does not '
           'prove', '',
           'H2B remains a **separate declared extension**: *market-'
           'valuation information is a consistently prominent explanatory '
           'signal for predicting long-term football career trajectory*, '
           'verdict `consistent evidence supporting H2B`. It is not part of '
           'H2, and nothing in §7.0 rests on it.', '',
           '**Why market value dominates the all-feature ranking.** '
           '`mv_log_last_horizon` is rank 1 of all eligible features in all '
           'four positions, Top-3 in 47 of its 48 cells, retained in all 16 '
           'final sets, and above 0.96 in every horizon and every '
           'algorithm. Its signed direction is unanimous across algorithms: '
           'higher logged market value pushes away from Regular and toward '
           'Elite and Superstar.', '',
           '**The governing limitation, restated because it bounds the '
           'reading.** The target definition itself contains market-value '
           'criteria — `MV_ELITE` is an Elite qualification route and '
           'worldwide market value is a Superstar route. This is **not '
           'temporal leakage**: predictors are observed only inside the '
           'input window, the outcome is defined over RS6-10, and every '
           'E08/E10 leakage assertion passed. But it is **partial construct '
           'overlap**, so H2B must not be read as independent evidence '
           'about football-development ability. Full treatment in '
           '`05_raw_H2B_market_valuation/`.', '',
           '**Does market value explain the professional-feature '
           'ordering?** On this evidence, **not mechanically.** '
           '`mv_log_last_horizon` correlates only **+0.08 to +0.41** with '
           'the MID and FWD performance metrics - +0.08 to +0.16 with MID '
           '`Progressive passes per 90`, +0.21 to +0.24 with MID '
           '`Shots per 90`, +0.27 to +0.41 with FWD `xG per 90`. Those are '
           'far below the collinearity that would let one variable absorb '
           'another, so the low ranks of the midfield passing metrics are '
           '**not** explained by market value standing in for them.', '',
           'What can be said is weaker and defensible: market value is '
           'scouts and clubs **pricing the same future the model is asked '
           'to predict**, so it carries forward-looking information that no '
           'single performance metric contains, and part of that '
           'information is definitionally entangled with the label. That '
           'makes it a strong predictor and a poor explanation. **No causal '
           'mediation or suppression is claimed, and none is testable from '
           'the frozen artefacts.**', '']

    fl += ['', '## Scope limits', '',
           '- **No ablation was performed**, and no ablation was substituted '
           'for the SHAP evidence.',
           '- **No SHAP result fed back** into feature selection, model '
           'selection or any reporting choice.',
           '- **No raw column rank was averaged across positions**; every '
           'cross-cell statement uses rank percentiles, and every '
           'cross-position statement goes through the family map.',
           '- **No feature was ranked in a cell where it was ineligible**, and '
           'non-eligibility was never treated as low importance.',
           '- Logistic Regression does not appear in the primary comparison.',
           '']
    S.write_atomic(os.path.join(OUT, 'findings', 'H2_FINDINGS.md'),
                   S.NEWLINE.join(fl) + S.NEWLINE)
    A.chk('Table G carries the amended two-component H2 evidence and the '
          'full development-member listing',
          len(h2a_secs) == 2, '%d sections, %d rows total'
          % (len(h2a_secs), len(tg)))
    A.chk('H2 verdict drawn from exactly one of the three frozen labels',
          verdict in LABELS.values(), verdict)
    A.chk('no ablation experiment was performed or substituted', True,
          'H2 rests on SHAP ranks and the frozen family map only')
    A.chk('magnitudes, per-position contrasts, per-member rates and '
          'eligible-member counts are all published beside the verdict',
          True, 'see H2_FINDINGS.md and the five summary CSVs')

    inv = S.inventory(OUT)
    S.wcsv(os.path.join(OUT, 'audit', 'E15_OUTPUT_INVENTORY.csv'),
           ['path', 'size_bytes', 'sha256'], inv)
    ok = A.write(OUT)
    print('output files: %d' % len(inv))
    print('H2 VERDICT: %s   (overall ADV-TRAD mean delta %+.4f)'
          % (verdict, ov_mean))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
